"""Run the frozen, paired East-stairwell continuations using the specified release."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
import gzip
import hashlib
import io
import json
import multiprocessing
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
BUNDLE = "f536c49d626e742e2e813dc1c5bd1b0966bfb9ba073c379fbcf96cb5c84a6f92"
IDS = range(967150000, 967154096)
SEED = 974830023
ACTIONS = {"stairs": dict(fighter=2, kind="move", target="perch"),
           "barricade": dict(fighter=2, kind="move", target="east")}
NATIVE_PREFIX_RNG = ["629f3608cee5b69637eeaaecede3e46fddf7f54c09a20d81b1d1b2a1ad71d34a",
                     "887990fdee96a812e3b9786752e4f082b36953a348f1823c3686422cb2bf0b36",
                     "207767e838e8297afbbba43e3d76b545e34a87b73c7fde20b95a7a483879931d"]
CHECKPOINT = "experiments/external_gym/results/actors.json"
NOHEIGHT = "experiments/external_gym/height_input/results/ablated.json"


def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def rng_state(rng):
    return rng.getstate() if hasattr(rng, "getstate") else rng.bit_generator.state


def lineup(app):
    from demo import lineup_for
    return lineup_for(5, "scales", reference_checkpoint=app/CHECKPOINT, reference_key="516101:trained",
                      add_opponents=[["NoHeight",str(app/NOHEIGHT),"516101:trained"]])


def native_match(models):
    from demo import Match
    match = Match("scale_0",SEED,models,reference_side=1,rules_version=5)
    for _ in range(3):
        match.advance(None)
    return match


def branchpoint(match):
    from spectator_policies import select
    rngs = deepcopy(match.rngs)
    chosen, choices = select(match.game,match.models[1],rngs[1])
    assert chosen == ACTIONS["stairs"] and choices[2]["action"] == ACTIONS["barricade"]
    assert choices[3]["action"] == chosen
    return rngs, choices


def streams(models, block):
    from spectator_policies import sampler
    keys = [int.from_bytes(hashlib.sha256(f"route-v1/{block}/{label}".encode("ascii")).digest()[:16],"big")
            for label in ("dice","west","east")]
    return random.Random(keys[0]), [sampler(model,key,side) for side,(model,key) in enumerate(zip(models,keys[1:]))]


def simulate(match, arm, block, capture=False):
    from spectator_policies import select
    game = deepcopy(match.game,{id(match.game.map):match.game.map})
    if block is None:
        rngs, _ = branchpoint(match)
    else:
        game.rng, rngs = streams(match.models, block)
    action = ACTIONS[arm]
    n = 3
    trace = []
    while not game.done:
        if n != 3:
            side = game.turn
            action,_ = select(game,match.models[side],rngs[side])
        event = game.step(action)
        n += 1
        if capture:
            trace.append((action,event,game.snapshot(),[fingerprint(rng_state(x)) for x in (game.rng,*rngs)]))
    return dict(outcome={None:"D",0:"L",1:"W"}[game.winner], decisions=n, rounds=game.round, reason=game.reason), trace


def block_rows(job):
    app, ids = job
    models,_ = lineup(app)
    match = native_match(models)
    branchpoint(match)  # Verify/consume the genuine action draw before installing independent futures.
    rows = []
    for block in ids:
        row = {"continuation_id":block}
        for arm in ACTIONS:
            end,_ = simulate(match, arm, block)
            row.update({f"{arm}_{k}":v for k,v in end.items()})
        rows.append(row)
    return rows


def checked_trace(models, arm, block):
    from spectator_policies import select
    controller = native_match(models)
    reference = native_match(models)
    end,expected = simulate(reference,arm,block,capture=True)
    def override(game,model,rng):
        action,choices = select(game,model,rng)
        assert action == ACTIONS["stairs"]
        game.rng,controller.rngs = streams(controller.models,block)
        return ACTIONS[arm],choices
    for pos,(action,event,snapshot,rngs) in enumerate(expected):
        if pos == 0 and block is not None:
            with patch("demo.select",new=override):
                controller.advance(None)
        else:
            controller.advance(None)
        actual = controller.history[-1]
        assert action == actual["action"] and event == actual["event"] and snapshot == controller.game.snapshot()
        assert rngs == [fingerprint(rng_state(x)) for x in (controller.game.rng,*controller.rngs)]
    assert controller.game.done and end["decisions"] == len(controller.history)
    return {"outcome":end, "trace_sha256":fingerprint(expected)},controller


def verify(app, temporary):
    models,catalog = lineup(app)
    match = native_match(models)
    game = match.game
    rng_digests = [fingerprint(rng_state(x)) for x in (game.rng,*match.rngs)]
    assert rng_digests == NATIVE_PREFIX_RNG
    state,legal = fingerprint(game.snapshot()), fingerprint(game.legal_actions())
    assert state == "184f60f7ad2930fae061d03e6d7b7a6ae38f85a4907303c39aa685bfcc02db0f"
    assert legal == "c6939fdaed063fa06559428f8c668c7a5f41238eb1c2cbfa501df00942ae7bf4"
    assert (game.round,game.turn,game.active,game.actions_left)==(1,1,2,1)
    assert game.map.routes["stair"]["perch"]=="stairs" and game.map.routes["stair"]["east"]=="walk"
    rngs,choices=branchpoint(match)
    smoke,natural = checked_trace(models,"stairs",None)
    native_file = temporary/"native.json"
    native_file.write_text(json.dumps(natural.replay()))
    cli = subprocess.run([sys.executable,"demo.py","--verify",str(native_file)],cwd=app,check=True,
                         capture_output=True,text=True).stdout.strip()
    checks = {f"{block}/{arm}": checked_trace(models,arm,block)[0] for block in IDS[:2] for arm in ACTIONS}
    return dict(snapshot_sha256=state, menu_sha256=legal, model_provenance={
        role:catalog["policy_provenance"][role] for role in ("reference","scale_0")},
        prefix=[r["event"]["text"] for r in match.history], rng_state_sha256_before_choice=rng_digests,
        east_rng_sha256_after_native_choice=fingerprint(rng_state(rngs[1])), choices=choices,
        ordinary_fixture=smoke, native_replay_verification=cli, randomized_trace_checks=checks)


def analyze(rows):
    value = {"W":1., "D":.5, "L":0.}
    table = {a:dict.fromkeys("WDL",0) for a in "WDL"}
    pairs = []
    for r in rows:
        a,b = r["stairs_outcome"],r["barricade_outcome"]
        table[a][b] += 1
        pairs.append(value[a]-value[b])
    pairs = np.asarray(pairs)
    rng = np.random.default_rng(967158192)
    means = []
    for _ in range(100):
        indices = rng.integers(len(pairs),size=(200,len(pairs)))
        means.extend(pairs[indices].mean(axis=1))
    results = {}
    for arm in ACTIONS:
        count = Counter(r[f"{arm}_outcome"] for r in rows)
        results[arm] = dict(wins=count["W"],draws=count["D"],losses=count["L"],
                            score=(count["W"]+.5*count["D"])/len(rows))
    return dict(pairs=len(rows),arms=results,stairs_minus_barricade=float(pairs.mean()),
                paired_interval=np.quantile(means,[.025,.975]).tolist(), stairs_rows_barricade_columns=table)


def save(path, obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--workers",type=int,choices=(1,2),default=2)
    opts=parser.parse_args()
    if hashlib.sha256(opts.archive.read_bytes()).hexdigest() != BUNDLE:
        parser.error("Supply the pinned bca8213 Gym archive")
    out = opts.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        with ZipFile(opts.archive) as archive:
            archive.extractall(tmp)
        app=tmp/"stand-off-demo"
        sys.path.insert(0,str(app))
        checks=verify(app,tmp)
        jobs=[(app, IDS[i:i+64]) for i in range(0,len(IDS),64)]
        with ProcessPoolExecutor(opts.workers,mp_context=multiprocessing.get_context("spawn")) as pool:
            rows=[row for batch in pool.map(block_rows,jobs) for row in batch]
        assert [r["continuation_id"] for r in rows] == list(IDS)
        for row in rows[:2]:
            for arm in ACTIONS:
                checked=checks["randomized_trace_checks"][f"{row['continuation_id']}/{arm}"]["outcome"]
                assert all(row[f"{arm}_{k}"] == v for k,v in checked.items())
        csv_data=io.StringIO(newline="")
        writer=csv.DictWriter(csv_data,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (out/"paired.csv.gz").write_bytes(gzip.compress(csv_data.getvalue().encode(),mtime=0))
        save(out/"checks.json",checks)
        save(out/"summary.json",dict(**analyze(rows),archive_sha256=BUNDLE,
                                     protocol_sha256=hashlib.sha256((HERE/"protocol.rst").read_bytes()).hexdigest()))


if __name__ == "__main__":
    main()
