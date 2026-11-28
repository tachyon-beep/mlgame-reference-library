"""Reproduce the frozen board-transfer study with the sealed v5 viewer and NumPy."""
import argparse
import csv
import gzip
import io
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = "022dd864b3c2e50e7b5d5749ca9bb8923dc8d2eb26ad02aad1a982d70fa56e4d"
CALIBRATED = "0d4f5e86a750afc7929efb4a2370bdc48761a6e72f285983b1c903e360918f07"
BASE_SEED = 934800000
FAMILIES = ("workshop", "demo")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def csv_rows(path, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    content = stream.getvalue().encode()
    path.write_bytes(gzip.compress(content, mtime=0) if path.suffix == ".gz" else content)


def cli(cwd, *args):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def games(models, layouts):
    from engine import Game
    from policy import choose
    from spectator_policies import sampler
    for index, layout in enumerate(layouts):
        for seed in range(BASE_SEED + 24*index, BASE_SEED + 24*(index+1)):
            for side in (0, 1):
                seating = [models["reference" if s == side else "Target"] for s in (0, 1)]
                for family in FAMILIES:
                    arena = f"workshop-v2-{layout}" if family == "workshop" else "demo"
                    env = Game(arena, seed, rules_version=5)
                    rngs = [sampler(m, seed, s) for s, m in enumerate(seating)]
                    decisions = 0
                    while not env.done:
                        actor = env.turn
                        env.step(choose(env, seating[actor], rngs[actor]))
                        decisions += 1
                    outcome = "draw" if env.winner is None else ("loss" if env.winner == side else "win")
                    yield dict(cluster=index, layout_id=layout, family=family, arena=arena, seed=seed,
                               reference_side=side, target_outcome=outcome, decisions=decisions,
                               rounds=env.round, reason=env.reason)


def counts(rows):
    values = [r["target_outcome"] for r in rows]
    wins, draws, losses = (values.count(v) for v in ("win", "draw", "loss"))
    assert wins + draws + losses == len(values)
    return dict(games=len(values), wins=wins, draws=draws, losses=losses, outright_win_rate=wins/len(values))


def interval(draws):
    return np.quantile(draws, [.025, .975], axis=0).tolist()


def bootstrap_means(samples, rng_seed):
    values = np.asarray(samples)
    rng = np.random.default_rng(rng_seed)
    batches = []
    for _ in range(100):
        indices = rng.integers(0, len(values), (200, len(values)))
        batches.append(values[indices].mean(axis=1))
    return np.concatenate(batches)


def analyze(rows, layouts):
    cells = []
    for index, layout in enumerate(layouts):
        block = [r for r in rows if r["cluster"] == index]
        cell = dict(cluster=index, layout_id=layout)
        for family in FAMILIES:
            outcome = counts([r for r in block if r["family"] == family])
            assert outcome["games"] == 48
            cell.update({f"{family}_{key}": val for key,val in outcome.items()})
        cells.append(cell)
    columns = [[c[f"{f}_outright_win_rate"] for f in FAMILIES] for c in cells]
    layout_draws = bootstrap_means(columns, 934806144)
    report = {}
    for family in FAMILIES:
        played = [r for r in rows if r["family"] == family]
        report[family] = {**counts(played), "by_reference_seat": {
            seat: counts([r for r in played if r["reference_side"] == i]) for i, seat in enumerate(("west", "east"))}}
    ws = report["workshop"]
    lo, hi = interval(layout_draws[:, 0])
    ws["full_layout_interval"] = [lo, hi]
    ws["band_status"] = "inside" if .21 <= lo and hi <= .29 else "disjoint" if hi < .21 or lo > .29 else "overlapping"
    rates = np.array(columns)[:,0]
    ws["layout_rates_min_q1_median_q3_max"] = np.quantile(rates,[0,.25,.5,.75,1]).tolist()
    ws["layout_counts_below_inside_above"] = [int((rates < .21).sum()), int(((rates >= .21)&(rates <= .29)).sum()),
                                               int((rates > .29).sum())]
    pair_counts = {}
    for row in rows:
        if row["family"] == "demo":
            pair_counts.setdefault(row["seed"], []).append(int(row["target_outcome"] == "win"))
    assert len(pair_counts) == 1536 and all(len(values) == 2 for values in pair_counts.values())
    seed_scores = [sum(values)/2 for values in pair_counts.values()]
    report["demo"]["seed_pair_interval"] = interval(bootstrap_means(seed_scores,934806145))
    report["workshop_minus_demo"] = {"difference": ws["outright_win_rate"] - report["demo"]["outright_win_rate"],
                                     "paired_layout_interval": interval(layout_draws[:,0] - layout_draws[:,1])}
    return cells, report


def verify(app, target, rows, catalog, tmp):
    result = {}
    for row in rows:
        if row["seed"] != BASE_SEED or row["reference_side"] != 0:
            continue
        arena = row["arena"]
        replay_path = tmp / f"{arena}.json"
        cli(app,"demo.py","--add-opponent","Target",target,"--play","Target","--seed",BASE_SEED,
            "--arena",arena,"--reference-side",0,"--output",replay_path)
        verified = cli(app,"demo.py","--verify",replay_path).strip()
        replay = json.loads(replay_path.read_bytes())
        assert replay["arena"] == arena and replay["reference_side"] == 0 and replay["rules_version"] == 5
        digests = []
        for raw, role in zip(replay["weights"], ("reference", "Target")):
            descriptor = {"type":"linear","weights":list(map(float,raw))}
            model_sha = hashlib.sha256(json.dumps(descriptor,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            assert model_sha == catalog["policy_provenance"][role]["model_sha256"]
            digests.append(model_sha)
        decisions = replay["decisions"]
        final = decisions[-1]["state"]
        outcome = {None:"draw",0:"loss",1:"win"}[final["winner"]]
        assert (len(decisions), outcome, final["round"], final["reason"], final["done"]) == (
                row["decisions"],row["target_outcome"],row["rounds"],row["reason"],True)
        result[arena] = {"row":row,"west_east_model_digests":digests,"first_action":decisions[0]["event"]["text"],
                         "verified":verified,"replay_sha256":digest(replay_path)}
    assert len(result) == 2
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if digest(args.archive) != ARCHIVE:
        parser.error("Use the standard viewer from cfb44b4")
    out = args.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        with ZipFile(args.archive) as bundle:
            bundle.extractall(tmp)
        app = tmp / "stand-off-demo"
        sys.path.insert(0, str(app))
        from demo import lineup_for
        target = tmp / "veteran-0.35.json"
        scaler = json.loads(cli(app,"scale_checkpoint.py","experiments/middle_v5/results/policies.json",
                                "--policy-key","veteran","--scale","0.35","--output",target))
        assert digest(target) == scaler["output_file_sha256"] == CALIBRATED
        models,catalog = lineup_for(5, "tiers", add_opponents=[["Target",str(target)]])
        layouts = random.Random(934790001).sample(range(3600000000,3700000000),64)
        rows = list(games(models, layouts))
        cells, report = analyze(rows, layouts)
        csv_rows(out/"games.csv.gz", rows)
        csv_rows(out/"layouts.csv", cells)
        save(out/"summary.json", {**report, "archive_sha256": ARCHIVE,"target_file_sha256": CALIBRATED,
             "protocol_sha256": digest(HERE/"protocol.rst"),
             "policies": {k:catalog["policy_provenance"][k] for k in ("reference","Target")}})
        save(out/"fixture.json", verify(app,target,rows,catalog,tmp))


if __name__ == "__main__":
    main()
