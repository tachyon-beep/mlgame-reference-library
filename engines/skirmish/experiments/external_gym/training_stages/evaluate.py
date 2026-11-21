"""Evaluate the three frozen checkpoints from one validated training run."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import io
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS"):
    os.environ[var] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = "2f7f4d84b128ae3470dc28a9de52e903a068cbe3673739ed9fd129328bb6ed56"
ACTORS = "experiments/external_gym/results/actors.json"
SEEDS = range(3678500000,3678502048)
STAGES = {"initial":"initial", "midpoint":"Halfway", "final":"trained"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


def lineup(app, midpoint):
    from demo import lineup_for
    return lineup_for(5, "gym", reference_checkpoint=app/ACTORS, reference_key="516101:trained",
                      add_opponents=[["Halfway",str(midpoint),"516101:trained"]])


def encode_step(action, event):
    return json.dumps([action,event],sort_keys=True,separators=(",",":")).encode()+b"\n"


def seed_games(models, seed, stage):
    from engine import Game
    from spectator_policies import sampler, select
    # Play both deployments independently. Compare every physical action and event for the mirror.
    key = STAGES[stage]
    games = [Game("demo",seed,rules_version=5) for _ in (0,1)]
    seating = [(models["reference"],models[key]), (models[key],models["reference"])]
    rngs = [[sampler(m,seed,s) for s,m in enumerate(seats)] for seats in seating]
    n = [0,0]
    traces = [hashlib.sha256(),hashlib.sha256()] if seed == SEEDS.start else None
    while not all(g.done for g in games):
        steps = []
        for seat, game in enumerate(games):
            if game.done:
                continue
            actor = game.turn
            action,_ = select(game,seating[seat][actor],rngs[seat][actor])
            event = game.step(action)
            n[seat] += 1
            if traces is not None:
                traces[seat].update(encode_step(action,event))
            if stage == "final":
                steps.append((action,event))
        if stage == "final":
            assert len(steps)==2 and steps[0] == steps[1], "Mirror physical action or event differed"
    if stage == "final":
        assert games[0].snapshot() == games[1].snapshot() and n[0] == n[1]
    for seat,game in enumerate(games):
        outcome = "D" if game.winner is None else ("L" if game.winner == seat else "W")
        yield dict(seed=seed,reference_side=seat,stage=stage,opponent=key,outcome=outcome,
                   decisions=n[seat],rounds=game.round,reason=game.reason,
                   trace_sha256=traces[seat].hexdigest() if traces is not None else "")


def block(job):
    app,midpoint,seeds = job
    models,_ = lineup(app,midpoint)
    return [r for seed in seeds for stage in STAGES for r in seed_games(models,seed,stage)]


def counts(rows):
    c = Counter(r["outcome"] for r in rows)
    return dict(games=len(rows),wins=c["W"],draws=c["D"],losses=c["L"],
                outright_win_rate=c["W"]/len(rows),score=(c["W"]+.5*c["D"])/len(rows))


def analyze(rows):
    assert len(rows)==12288 and len({(r["seed"],r["stage"],r["reference_side"]) for r in rows})==12288
    stages = {}
    wins = np.zeros((len(SEEDS),3))
    for i,stage in enumerate(STAGES):
        group=[r for r in rows if r["stage"]==stage]
        stages[stage]={**counts(group),"by_reference_seat":{
            label:counts([r for r in group if r["reference_side"]==s]) for s,label in enumerate(("west","east"))}}
        for row in group:
            wins[row["seed"]-SEEDS.start,i] += (row["outcome"]=="W")/2
    assert stages["final"]["wins"] == stages["final"]["losses"] and stages["final"]["score"]==.5
    diffs=np.diff(wins,axis=1)
    rng=np.random.Generator(np.random.PCG64(36785031))
    bootstrap=[]
    for _ in range(100):
        indices=rng.integers(len(SEEDS),size=(100,len(SEEDS)))
        bootstrap.append(diffs[indices].mean(axis=1))
    bounds=np.quantile(np.concatenate(bootstrap),[.0125,.9875],axis=0)
    contrasts={name:dict(difference=float(diffs[:,i].mean()),simultaneous_interval=bounds[:,i].tolist())
               for i,name in enumerate(("midpoint_minus_initial","final_minus_midpoint"))}
    return dict(stages=stages,adjacent_contrasts=contrasts,both_lower_bounds_above_three_points=bool((bounds[0]>.03).all()),
                verified_mirror_pairs=len(SEEDS))


def cli_check(app, midpoint, row, temp):
    path=temp / (row["stage"]+"-replay.json")
    args=["--lineup","gym","--reference-checkpoint",ACTORS,"--reference-key","516101:trained",
          "--add-opponent","Halfway",str(midpoint),"516101:trained","--play",row["opponent"],"--seed",str(row["seed"]),
          "--reference-side","0","--output",str(path)]
    def cmd(args):
        return subprocess.run([sys.executable,"demo.py",*args],cwd=app,check=True,capture_output=True,text=True).stdout
    cmd(args)
    check=cmd(["--verify",str(path)]).strip()
    replay=json.loads(path.read_bytes())
    assert replay["seed"]==row["seed"] and replay["reference_side"]==row["reference_side"] and replay["opponent"]==row["opponent"]
    records=replay["decisions"]
    physical=hashlib.sha256()
    for d in records:
        physical.update(encode_step(d["action"],d["event"]))
    final=records[-1]["state"]
    assert final["done"] and physical.hexdigest()==row["trace_sha256"]
    assert (len(records),final["round"],final["reason"],{None:"D",0:"L",1:"W"}[final["winner"]])==(
            row["decisions"],row["rounds"],row["reason"],row["outcome"])
    return {**row,"verified":check,"replay_sha256":digest(path),
            "model_sha256_by_seat":[m["parameters_sha256"] for m in replay["models"]]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--fit-dir",type=Path,default=HERE/"results")
    parser.add_argument("--output",type=Path,default=HERE/"results/evaluation")
    parser.add_argument("--workers",type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    if digest(args.archive)!=ARCHIVE:
        parser.error("Supply the Gym archive from 8898b2a")
    midpoint=(args.fit_dir/"midpoint.json").resolve()
    fit=json.loads((args.fit_dir/"fit.json").read_bytes())
    assert (fit["source_update"], fit["replica_seed"], fit["training_slot"], fit["games_at_capture"],
            fit["full_run_games"], fit["verified_trace_rows"], fit["endpoints_match"]) == (24,516101,0,1536,3072,48,True)
    assert fit["source_commit"] == "8898b2a" and fit["archive_sha256"] == ARCHIVE
    assert fit["protocol_sha256"] == digest(HERE/"protocol.rst")
    assert fit["midpoint_pack_sha256"] == digest(midpoint)
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as directory:
        temp=Path(directory)
        with ZipFile(args.archive) as bundle:
            bundle.extractall(temp)
        app=temp/"stand-off-demo"
        sys.path.insert(0,str(app))
        models,catalog=lineup(app,midpoint)
        hashes={stage:catalog["policy_provenance"][key]["model_sha256"] for stage,key in STAGES.items()}
        assert hashes==fit["model_sha256"] and hashes["final"]==catalog["policy_provenance"]["reference"]["model_sha256"]
        jobs=[(app,midpoint,SEEDS[i:i+32]) for i in range(0,len(SEEDS),32)]
        with ProcessPoolExecutor(args.workers,mp_context=multiprocessing.get_context("spawn")) as pool:
            rows=[r for group in pool.map(block,jobs) for r in group]
        csv_data=io.StringIO(newline="")
        writer=csv.DictWriter(csv_data,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (out/"games.csv.gz").write_bytes(gzip.compress(csv_data.getvalue().encode(),mtime=0))
        fixtures={r["stage"]:cli_check(app,midpoint,r,temp) for r in rows[:6] if r["reference_side"]==0}
        save(out/"fixtures.json",fixtures)
        save(out/"summary.json",dict(**analyze(rows),model_sha256=hashes,archive_sha256=ARCHIVE,
                                     protocol_sha256=digest(HERE/"protocol.rst"),ledger_sha256=digest(out/"games.csv.gz")))


if __name__=="__main__":
    main()
