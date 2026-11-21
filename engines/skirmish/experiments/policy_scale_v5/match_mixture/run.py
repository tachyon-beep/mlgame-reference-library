"""Run the registered endpoint lottery from the sealed standard viewer."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = "1a3f52ada355f3e261a5f9274113b94c9dd433e70abe08705ec31e5567124dc2"
SCALED = "0d4f5e86a750afc7929efb4a2370bdc48761a6e72f285983b1c903e360918f07"
SEEDS = range(978260000,978262048)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def entropy(probs):
    return -math.fsum(p*math.log(p) for p in probs if p) / math.log(len(probs))


def play(models, opponent, seed, seat):
    from engine import Game
    from policy import choose, decision
    from spectator_policies import sampler
    game = Game("demo",seed,rules_version=5)
    players = [models["reference" if s == seat else opponent] for s in (0,1)]
    rngs = [sampler(model,seed,s) for s,model in enumerate(players)]
    opening = None
    n = 0
    while not game.done:
        side = game.turn
        n += 1
        legal = game.legal_actions()
        if opening is None and side != seat and len(legal) >= 2:
            action, choices = decision(game,players[side],rngs[side])
            assert [c["action"] for c in choices] == legal
            probs = [c["probability"] for c in choices]
            opening = dict(decision=n, state=game.snapshot(), legal=legal, probabilities=probs, entropy=entropy(probs))
        else:
            action = choose(game,players[side],rngs[side])
        game.step(action)
    winner = "D" if game.winner is None else ("L" if game.winner == seat else "W")
    return {"outcome":winner, "decisions":n, "rounds":game.round, "reason":game.reason}, opening


def paired(models, seed, seat, draw):
    key = "scale_100" if draw < 214 else "scale_0"
    row = dict(seed=seed,reference_side=seat,draw=draw,A_policy="Calibrated",B_policy=key)
    inputs = []
    for arm, opponent in (("A","Calibrated"),("B",key)):
        end, first = play(models,opponent,seed,seat)
        row.update({f"{arm}_{k}":v for k,v in end.items()})
        row[f"{arm}_entropy"] = None if first is None else first["entropy"]
        inputs.append(first)
    a,b = inputs
    assert (a is None) == (b is None)
    if a is not None:
        for field in ("decision","state","legal"):
            assert a[field] == b[field]
    row["opening_decision"] = a["decision"] if a else None
    row["legal_count"] = len(a["legal"]) if a else None
    row["state_and_menu_sha256"] = identity([a["state"],a["legal"]]) if a else None
    return row, inputs


def totals(rows, arm):
    counts = Counter(r[arm+"_outcome"] for r in rows)
    return dict(games=len(rows),wins=counts["W"],draws=counts["D"],losses=counts["L"],
                outright_win_rate=counts["W"]/len(rows) if rows else None)


def mean_entropy(rows, arm):
    vals = [r[arm+"_entropy"] for r in rows if r[arm+"_entropy"] is not None]
    return math.fsum(vals)/len(vals) if vals else None


def analyze(rows):
    strata = {}
    for arm in ("A","B"):
        strata[arm] = {**totals(rows,arm), "mean_opening_entropy":mean_entropy(rows,arm),
                       "by_reference_seat":{seat:totals([r for r in rows if r["reference_side"]==i],arm)
                                            for i,seat in enumerate(("west","east"))}}
    subsets = {k:[r for r in rows if r["B_policy"]==k] for k in ("scale_0","scale_100")}
    by_endpoint = {k:{**totals(rs,"B"),"mean_opening_entropy":mean_entropy(rs,"B")} for k,rs in subsets.items()}
    blocks=np.zeros((len(SEEDS),4))
    for r in rows:
        a,b=(int(r[k+"_outcome"]=="W") for k in ("A","B"))
        present=r["opening_decision"] is not None
        ent=(r["B_entropy"]-r["A_entropy"]) if present else 0.
        blocks[r["seed"]-SEEDS.start] += [b/2,(b-a)/2,ent,present]
    rng=np.random.default_rng(978266144)
    means=[]
    for _ in range(100):
        indices=rng.integers(len(SEEDS),size=(200,len(SEEDS)))
        means.append(blocks[indices].mean(axis=1))
    draws=np.concatenate(means)
    lo,hi=np.quantile(draws[:,0],[.025,.975]).tolist()
    has=draws[:,3]>0
    ci_entropy=np.quantile(draws[has,2]/draws[has,3],[.025,.975]).tolist() if has.any() else None
    return dict(arms=strata,B_by_selected_endpoint=by_endpoint,B_interval=[lo,hi],
                B_status="inside" if .21<=lo and hi<=.29 else "disjoint" if hi<.21 or lo>.29 else "overlapping",
                secondary_B_minus_A=dict(outright_win_rate=float(blocks[:,1].mean()),
                                         interval=np.quantile(draws[:,1],[.025,.975]).tolist()),
                descriptive_entropy=dict(B_minus_A=float(blocks[:,2].sum()/blocks[:,3].sum()) if blocks[:,3].sum() else None,
                                         interval=ci_entropy,absent=len(rows)-int(blocks[:,3].sum()),
                                         empty_bootstrap_draws=int((~has).sum())))


def cli(app,*args):
    return subprocess.run([sys.executable,*map(str,args)],cwd=app,check=True,capture_output=True,text=True).stdout


def fixture(app, tmp, target, row, inputs, catalog):
    result={}
    for arm, opening in zip(("A","B"),inputs):
        opponent=row[f"{arm}_policy"]
        replay_path=tmp/f"{arm}.json"
        cli(app,"demo.py","--lineup","scales","--add-opponent","Calibrated",target,
            "--play",opponent,"--seed",row["seed"],"--reference-side",0,"--output",replay_path)
        verified=cli(app,"demo.py","--verify",replay_path).strip()
        doc=json.loads(replay_path.read_bytes())
        digests=[]
        for role,w in zip(("reference",opponent),doc["weights"]):
            found=identity({"type":"linear","weights":list(map(float,w))})
            assert found==catalog["policy_provenance"][role]["model_sha256"]
            digests.append(found)
        history=doc["decisions"]
        final=history[-1]["state"]
        assert doc["opponent"]==opponent and doc["seed"]==row["seed"] and doc["reference_side"]==0
        assert {None:"D",0:"L",1:"W"}[final["winner"]]==row[arm+"_outcome"] and final["done"]
        assert (len(history),final["round"],final["reason"])==(row[arm+"_decisions"],row[arm+"_rounds"],row[arm+"_reason"])
        first=next((r for r in history if r["side"]==1 and len(r["legal"])>=2),None)
        assert first is history[opening["decision"]-1] and first["legal"]==opening["legal"]
        assert [c["probability"] for c in first["choices"]]==opening["probabilities"]
        result[arm]=dict(policy=opponent,seed=row["seed"],reference_side=0,selected_action=first["event"]["text"],
                         legal=first["choices"],entropy=opening["entropy"],outcome=row[arm+"_outcome"],verified=verified,
                         west_east_model_sha256=digests,replay_sha256=digest(replay_path))
    return result


def save(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    opts=p.parse_args()
    if digest(opts.archive)!=ARCHIVE:
        p.error("Use the standard viewer from f33430c")
    out=opts.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as directory:
        tmp=Path(directory)
        with ZipFile(opts.archive) as bundle:
            bundle.extractall(tmp)
        app=tmp/"stand-off-demo"
        sys.path.insert(0,str(app))
        from demo import lineup_for
        target=tmp/"veteran-0.35.json"
        cli(app,"scale_checkpoint.py","experiments/middle_v5/results/policies.json","--policy-key","veteran",
            "--scale","0.35","--output",target)
        assert digest(target)==SCALED
        models,catalog=lineup_for(5,"scales",add_opponents=[["Calibrated",str(target)]])
        rng=random.Random(978265001)
        schedule=[(seed,seat,rng.randrange(397)) for seed in SEEDS for seat in (0,1)]
        rows=[]
        for seed,seat,draw in schedule:
            row,inputs=paired(models,seed,seat,draw)
            if not rows:
                examples=fixture(app,tmp,target,row,inputs,catalog)
            rows.append(row)
        buffer=io.StringIO(newline="")
        writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (out/"fixtures.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(),mtime=0))
        save(out/"viewer.json",examples)
        save(out/"summary.json",dict(**analyze(rows),archive_sha256=ARCHIVE,
            protocol_sha256=digest(HERE/"protocol.rst"),policies={k:catalog["policy_provenance"][k]
            for k in ("reference","scale_0","scale_100","Calibrated")}))


if __name__=="__main__":
    main()
