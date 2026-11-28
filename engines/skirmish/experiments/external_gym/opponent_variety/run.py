"""Reproduce the preregistered paired training comparison from a sealed Gym distribution."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import itertools
import json
import multiprocessing
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from zipfile import ZipFile

for _thread_setting in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                        "VECLIB_MAXIMUM_THREADS"):
    os.environ[_thread_setting] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
BUNDLE = "5371ffe20bc19ed4f76a04fd4ed1144246a2081a74479c814c7b220276a24d44"
ARMS = ("fixed", "varied")
PAIRS = 12
TEST_OPPONENTS = ("scale_25", "scale_75")
TEST_LAYOUTS = random.Random(956036001).sample(range(3710000000, 3720000000), 16)
GAME_REWARD = {"l": -1, "d": 0, "w": 1}


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def init_seed(pair):
    return 149930001 + 2*pair


def schedule(rng):
    slots = list(itertools.product(range(971100, 971104), (0, 1), (0, 1), range(4)))
    rng.shuffle(slots)
    return slots


def training_batch(learner, arm, pair, update, slots, batch_gradient):
    """Separate the public Gym opponent ID from the assigned baseline slot."""
    gradients, rewards, counts = [], [], Counter()
    first = 956010000 + 10000*pair + (update-1)*64
    for start in range(0, 64, 8):
        assignments = []
        chunk = slots[start:start+8]
        for j, (layout, side, slot, _) in enumerate(chunk):
            opponent = "scale_50" if arm == "fixed" else ("scale_0", "scale_100")[slot]
            baseline = learner.baseline.get((slot, side), 0.)
            assignments.append((layout, first+start+j, side, opponent, baseline))
        gradient, outcomes, events = batch_gradient((learner.actor.params, assignments))
        gradients.append(gradient)
        for assignment, (_, side, slot, _), (opponent, actual_side, reward) in zip(assignments, chunk, outcomes, strict=True):
            assert assignment[3] == opponent and actual_side == side
            rewards.append((slot, side, reward))
        counts.update(events)
    learner.update(update, gradients, rewards)
    return counts


def train_pair(pair):
    from experiments.external_gym.run import Learner, batch_gradient
    learners = {arm: Learner(init_seed(pair)) for arm in ARMS}
    assert learners["fixed"].initial == learners["varied"].initial
    rng = np.random.default_rng(149930101+pair)
    counts = {arm: Counter() for arm in ARMS}
    for update in range(1,25):
        slots = schedule(rng)
        for arm in ARMS:
            counts[arm].update(training_batch(learners[arm],arm,pair,update,slots,batch_gradient))
    for arm in ARMS:
        assert counts[arm]["complete_games"] == 1536 and len(learners[arm].baseline) == 4
    return {arm: (learners[arm].actor.export(), dict(counts[arm])) for arm in ARMS}


def evaluate_pair(job):
    from experiments.external_gym.actor import MaskedActor
    from experiments.external_gym.run import episode
    pair, params = job
    snapshots = []
    for arm in ARMS:
        actor = MaskedActor(params[arm])
        for opponent in TEST_OPPONENTS:
            counts = Counter()
            outcomes = []
            for index, layout in enumerate(TEST_LAYOUTS):
                for j in range(8):
                    for side in (0,1):
                        ret, events = episode(actor,layout,956040000 + 8*index + j,side,opponent)
                        outcomes.append({1:"w",0:"d",-1:"l"}[ret])
                        counts.update(events)
            assert counts["complete_games"] == 256
            snapshots.append(dict(pair=pair, arm=arm, opponent=opponent, outcomes="".join(outcomes), counts=counts))
    return snapshots


def analyze(ledger):
    reward = np.empty((2, PAIRS, 2, 16, 8, 2), dtype=np.int8)
    descriptives = {}
    for row in ledger:
        index = (ARMS.index(row["arm"]), row["pair"], TEST_OPPONENTS.index(row["opponent"]))
        reward[index] = np.array([GAME_REWARD[c] for c in row["outcomes"]]).reshape(16,8,2)
    for arm, outcomes in zip(ARMS, reward):
        per_opponent = {}
        for opponent, games in zip(TEST_OPPONENTS, outcomes.transpose(1,0,2,3,4)):
            per_opponent[opponent] = dict(wins=int((games==1).sum()),draws=int((games==0).sum()),
                                          losses=int((games==-1).sum()),score=float((games.mean()+1)/2))
        descriptives[arm] = per_opponent
    paired = (reward[1].astype(float) - reward[0])/2
    delta = paired.mean(axis=(1,4))  # [training pair, layout, match seed], averaged over opponent and seat
    rng = np.random.default_rng(956041024)
    draws = np.empty(20000)
    for b in range(len(draws)):
        reps = rng.integers(PAIRS,size=PAIRS)
        layouts = rng.integers(16,size=16)
        seeds = rng.integers(8,size=(16,8))
        draws[b] = delta[reps[:,None,None], layouts[None,:,None], seeds[None,:,:]].mean()
    ci = np.quantile(draws,[.025,.975]).tolist()
    return dict(wdl=descriptives, gain=float(delta.mean()), interval=ci,
                by_pair=delta.mean(axis=(1,2)).tolist(),
                by_opponent=dict(zip(TEST_OPPONENTS,paired.mean(axis=(0,2,3,4)).tolist())),
                lower_above_zero=ci[0]>0, lower_above_material=ci[0]>.03,
                inside_three_points=ci[0]>=-.03 and ci[1]<=.03)


def verify_cli(app, out, ledger, tmp):
    result = {}
    for arm in ARMS:
        filename = tmp / f"{arm}.json"
        opts = ["--lineup","scales","--reference-checkpoint",str(out/f"{arm}.json"),"--reference-key",
                f"{init_seed(0)}:trained","--play","scale_25","--arena",f"workshop-v1-{TEST_LAYOUTS[0]}",
                "--seed","956040000","--reference-side","0","--output",str(filename)]
        def cmd(args):
            return subprocess.run([sys.executable,"demo.py",*args],cwd=app,check=True,
                                  capture_output=True,text=True).stdout
        cmd(opts)
        verified = cmd(["--verify",str(filename)]).strip()
        replay = json.loads(filename.read_bytes())
        decisions = replay["decisions"]
        final = decisions[-1]["state"]
        outcome = {None:"d", 0:"w", 1:"l"}[final["winner"]]
        first = next(r for r in ledger if r["pair"]==0 and r["arm"]==arm and r["opponent"]=="scale_25")
        assert outcome == first["outcomes"][0] and replay["models"][0]["checkpoint_sha256"] == digest(out/f"{arm}.json")
        result[arm] = dict(outcome=outcome, decisions=len(decisions), rounds=final["round"],
                           first=decisions[0]["event"]["text"], verified=verified, replay_sha256=digest(filename),
                           actor_sha256=replay["models"][0]["parameters_sha256"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--workers", type=int, choices=(1,2), default=2)
    args = parser.parse_args()
    if digest(args.archive) != BUNDLE:
        parser.error("Supply the Gym release with SHA-256 " + BUNDLE)
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error("Use an empty output directory")
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        with ZipFile(args.archive) as z:
            z.extractall(tmp)
        app = tmp/"stand-off-demo"
        sys.path.insert(0,str(app))
        with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            jobs = list(pool.map(train_pair,range(PAIRS)))
            hashes, training = {}, []
            for arm in ARMS:
                pack = dict(format=1,rules_version=5,input_features=32,hidden_units=16,
                            registered_environment="gymnasium_env:Underhive/StandOff-v0",actors={})
                for pair, trained in enumerate(jobs):
                    parameters, counts = trained[arm]
                    pack["actors"][init_seed(pair)] = {"trained":parameters}
                    training.append(dict(arm=arm,pair=pair,counts=counts))
                path = out/f"{arm}.json"
                save(path,pack)
                hashes[arm] = digest(path)
            save(out/"training.json",training)
            print("Frozen all 24 trained checkpoints before evaluation.", flush=True)
            eval_jobs = [(p,{arm:trained[arm][0] for arm in ARMS}) for p,trained in enumerate(jobs)]
            ledger = list(itertools.chain.from_iterable(pool.map(evaluate_pair,eval_jobs)))
        save(out/"evaluation.json",dict(test_layouts=TEST_LAYOUTS, order="layout, match seed, learner side 0/1",rows=ledger))
        report = analyze(ledger)
        save(out/"summary.json",dict(**report,checkpoint_sha256=hashes,archive_sha256=BUNDLE,
                                     protocol_sha256=digest(HERE/"protocol.rst")))
        save(out/"fixtures.json",verify_cli(app,out,ledger,tmp))


if __name__ == "__main__":
    main()
