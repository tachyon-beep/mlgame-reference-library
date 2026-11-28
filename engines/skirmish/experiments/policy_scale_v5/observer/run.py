"""Reproduce the registered first-choices study with one local sealed release and NumPy."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = "022dd864b3c2e50e7b5d5749ca9bb8923dc8d2eb26ad02aad1a982d70fa56e4d"
SEEDS = range(923690000, 923690512)
SCALES = (0, 25, 50, 75, 100)
HORIZONS = (1, 2, 4, 8)
ALL, ENDS = tuple(range(5)), (0, 4)


def winners(scores, candidates):
    peak = max(scores[i] for i in candidates)
    if peak == -math.inf:
        return candidates
    return tuple(i for i in candidates if peak - scores[i] <= 1e-12)


def score(previous, distributions, slot):
    return tuple(value + (math.log(probs[slot]) if probs[slot] else -math.inf)
                 for value, probs in zip(previous, distributions))


def observations(models, seed, reference_side, true_scale):
    from engine import Game
    from policy import choose, distribution
    from spectator_policies import sampler

    game = Game("demo", seed, rules_version=5)
    candidates = [models[f"scale_{s}"] for s in SCALES]
    team = [models["reference"] if s == reference_side else models[f"scale_{true_scale}"] for s in (0, 1)]
    rngs = [sampler(model, seed, s) for s, model in enumerate(team)]
    scores = (0.,)*5
    seen = [(scores, 0)]
    forced = 0
    while not game.done and len(seen) <= HORIZONS[-1]:
        side = game.turn
        chosen = choose(game, team[side], rngs[side])
        if side != reference_side:
            legal = game.legal_actions()
            forced += len(legal) == 1
            menu = []
            for candidate in candidates:
                entries = distribution(game, candidate)
                assert [entry["action"] for entry in entries] == legal
                menu.append([entry["probability"] for entry in entries])
            scores = score(scores, menu, legal.index(chosen))
            seen.append((scores, forced))
        game.step(chosen)
    for horizon in HORIZONS:
        n = min(horizon, len(seen)-1)
        likelihood, forced = seen[n]
        five = winners(likelihood, ALL)
        binary = winners(likelihood, ENDS) if true_scale in (0,100) else ()
        yield {"seed": seed, "reference_side": reference_side, "scale": true_scale, "horizon": horizon,
               "seen": n, "forced": forced, **{f"log_{s}": v for s,v in zip(SCALES, likelihood)},
               "five": " ".join(str(SCALES[i]) for i in five), "endpoints": " ".join(str(SCALES[i]) for i in binary)}


def summarize(rows):
    metrics = {}
    blocks = np.zeros((len(SEEDS), len(HORIZONS), 2))
    for col, h in enumerate(HORIZONS):
        metrics[h] = {}
        group = [r for r in rows if r["horizon"] == h]
        for family, labels, index in (("five", SCALES, 0), ("endpoints", (0,100), 1)):
            subset = [r for r in group if r["scale"] in labels]
            matrix = np.zeros((len(labels), len(labels)))
            ties = unsupported = 0
            for r in subset:
                top = tuple(map(int, r[family].split()))
                ties += len(top) > 1
                unsupported += all(r[f"log_{s}"] == -math.inf for s in labels)
                for pred in top:
                    matrix[labels.index(r["scale"]), labels.index(pred)] += 1/len(top)
                credit = (r["scale"] in top)/len(top)
                blocks[r["seed"]-SEEDS.start, col, index] += credit/(2*len(labels))
            assert np.allclose(matrix.sum(axis=1), 2*len(SEEDS))
            metrics[h][family] = dict(labels=list(labels), games=len(subset), confusion_counts=matrix.tolist(),
                    accuracy=float(blocks[:,col,index].mean()), tied_top=ties, unsupported=unsupported,
                    short_games=sum(r["seen"] < h for r in subset), prefix_opponent_decisions=sum(r["seen"] for r in subset),
                    forced_menus=sum(r["forced"] for r in subset))
    rng = np.random.default_rng(923691024)
    bootstrap = []
    for _ in range(100):
        indices = rng.integers(0, len(SEEDS), size=(200, len(SEEDS)))
        bootstrap.append(blocks[indices].mean(axis=1))
    draws = np.concatenate(bootstrap)
    for col,h in enumerate(HORIZONS):
        q = [.0125, .9875] if h == 4 else [.025, .975]
        for i, family in enumerate(("five","endpoints")):
            metrics[h][family]["interval"] = np.quantile(draws[:,col,i], q).tolist()
    return metrics


def verify(app, tmp, rows, models):
    from engine import Game
    seed = SEEDS.start
    replay_file = tmp / "match.json"
    proc = lambda *args: subprocess.run([sys.executable, "demo.py", *map(str,args)], cwd=app, check=True,
                                        capture_output=True, text=True).stdout
    proc("--lineup","scales","--play","scale_50","--seed",seed,"--reference-side",0,"--output",replay_file)
    verified = proc("--verify",replay_file).strip()
    replay = json.loads(replay_file.read_text())
    assert tuple(replay["weights"][1]) == models["scale_50"]
    game = Game("demo",seed,rules_version=5)
    samples = {r["horizon"]: r for r in rows if r["seed"]==seed and r["scale"]==50 and r["reference_side"]==0}
    sums = [0.]*5
    checks = []
    for n, rec in enumerate(replay["decisions"], 1):
        action = rec["action"]
        if game.turn == 1:
            legal = game.legal_actions()
            assert legal == rec["legal"] == [c["action"] for c in rec["choices"]]
            raw = [game.features(a) for a in legal]
            slot = legal.index(action)
            probabilities = []
            for j, scale in enumerate(SCALES):
                scores = [math.fsum(w*x for w,x in zip(models[f"scale_{scale}"], row)) for row in raw]
                peak = max(scores)
                weights = [math.exp(v-peak) for v in scores]
                probs = [w/math.fsum(weights) for w in weights]
                if scale == 50:
                    assert all(math.isclose(p, c["probability"], rel_tol=2e-14) for p,c in zip(probs, rec["choices"]))
                sums[j] += math.log(probs[slot])
                probabilities.append(probs[slot])
            top = [SCALES[i] for i in winners(sums, ALL)]
            checks.append(dict(decision=n, text=rec["event"]["text"], action=action, slot=slot,
                               chosen_probabilities=probabilities, top=top))
            if len(checks) in samples:
                row = samples[len(checks)]
                assert all(math.isclose(row[f"log_{s}"], v, rel_tol=2e-14, abs_tol=2e-14) for s,v in zip(SCALES,sums))
                assert top == list(map(int,row["five"].split()))
            if len(checks) == 8:
                break
        game.step(action)
    assert len(checks) == 8
    return dict(seed=seed, reference_side=0, scale=50, verified=verified, checks=checks,
                replay_sha256=hashlib.sha256(replay_file.read_bytes()).hexdigest())


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args = p.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE:
        p.error("Supply the standard sealed archive from cfb44b4")
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        with ZipFile(args.archive) as bundle:
            bundle.extractall(tmp)
        app = tmp/"stand-off-demo"
        sys.path.insert(0, str(app))
        from demo import lineup_for
        models,catalog = lineup_for(5,"scales")
        rows = [r for seed in SEEDS for scale in SCALES for side in (0,1)
                for r in observations(models,seed,side,scale)]
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (out/"prefixes.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(),mtime=0))
        summary = dict(archive_sha256=ARCHIVE,protocol_sha256=hashlib.sha256((HERE/"protocol.rst").read_bytes()).hexdigest(),
                       policies=catalog["policy_provenance"],horizons=summarize(rows))
        save(out/"summary.json",summary)
        save(out/"fixture.json",verify(app,tmp,rows,models))


if __name__ == "__main__":
    main()
