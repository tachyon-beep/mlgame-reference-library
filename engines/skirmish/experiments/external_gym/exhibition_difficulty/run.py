"""Run the registered matched scale comparison and verify the first seed through the viewer."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from demo import Match, lineup_for, play_series, verify_replay
from engine import Game
from spectator_policies import model_provenance, sampler, select

KEY = "516101:trained"
SEEDS = range(3417164000, 3417165024)
BOOTSTRAP_SEED = 3417166000
OPPONENTS = tuple(f"scale_{n}" for n in (0, 25, 50, 75, 100))
ACTOR_PACK = ROOT / "experiments/external_gym/results/actors.json"
VETERAN_PACK = ROOT / "experiments/policy_scale_v5/results/policies.json"
FILE_HASHES = {
    ACTOR_PACK: "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef",
    VETERAN_PACK: "77755cc94feea36dcdcdcb4f6fe326f87ca18cf93d4f49445aee9a255b9f9c9e",
    HERE / "protocol.rst": "1b2be93e606b9a614e6bd75980baba41d894d397cf5f49adbca6dd395b4756fa",
}
MODEL_HASHES = {
    "reference": "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3",
    "scale_0": "3cde888313ada27104fd8f84df2c43b5e20476dc4ca9e1402d93a4f75b13e6e4",
    "scale_25": "b2e8b8cce29fefd6d56a8152fa8a5b0b56b805c04ece2add98f2d71936575e7c",
    "scale_50": "6bffd01482230abb0a96407e062045e37e3ac464349f93a40b88d45f1087deb9",
    "scale_75": "dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28",
    "scale_100": "ee3d66efef3321cc4e7f5fc70c846d1222433612766a076e0c16ae86e8964683",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def load():
    for path, expected in FILE_HASHES.items():
        if digest(path) != expected:
            raise ValueError(f"Registered file differs: {path}")
    models, catalog = lineup_for(5, "scales", reference_checkpoint=ACTOR_PACK, reference_key=KEY)
    hashes = {name: model_provenance(model)["model_sha256"] for name, model in models.items()}
    if hashes != MODEL_HASHES:
        raise ValueError("Installed policies differ from the registered models")
    return models, catalog


def outcome(winner, reference_side):
    if winner is None:
        return "draw"
    return "reference_win" if winner == reference_side else "opponent_win"


def block(start):
    models, _ = load()
    rows = []
    for seed in range(start, min(start + 32, SEEDS.stop)):
        for opponent in OPPONENTS:
            for side in (0, 1):
                game = Game("demo", seed, rules_version=5)
                players = [models["reference" if seat == side else opponent] for seat in (0, 1)]
                rngs = [sampler(model, seed, seat) for seat, model in enumerate(players)]
                decisions = 0
                while not game.done:
                    active = game.turn
                    action, _ = select(game, players[active], rngs[active])
                    game.step(action)
                    decisions += 1
                rows.append(dict(seed=seed, reference_side=side, opponent=opponent,
                                 outcome=outcome(game.winner, side), decisions=decisions,
                                 rounds=game.round, reason=game.reason))
    return rows


def counts(rows):
    by_outcome = Counter(row["outcome"] for row in rows)
    return dict(opponent_wins=by_outcome["opponent_win"], draws=by_outcome["draw"],
                reference_wins=by_outcome["reference_win"])


def analyze(rows):
    expected = [(seed, name, seat) for seed in SEEDS for name in OPPONENTS for seat in (0, 1)]
    if [(r["seed"], r["opponent"], r["reference_side"]) for r in rows] != expected:
        raise ValueError("Incomplete or unordered schedule")
    seat_counts = {}
    benchmark = dict(rules_version=5, arena="demo", held_out_seeds=len(SEEDS),
                     reference_model_sha256=MODEL_HASHES["reference"], opponents={})
    for name in OPPONENTS:
        subset = [row for row in rows if row["opponent"] == name]
        benchmark["opponents"][name] = dict(model_sha256=MODEL_HASHES[name], **counts(subset))
        seat_counts[name] = {label: counts([r for r in subset if r["reference_side"] == i])
                             for i, label in enumerate(("west", "east"))}

    # Each seed contributes two games per scale. Indexing rows of this matrix
    # resamples all ten outcomes under that seed in one operation.
    won = np.array([int(r["outcome"] == "opponent_win") for r in rows], dtype=np.int8)
    by_seed = won.reshape(len(SEEDS), len(OPPONENTS), 2).sum(axis=2)
    pairs = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
    gaps = np.stack([by_seed[:, high] - by_seed[:, low] for low, high in pairs], axis=1)
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    batches = []
    for _ in range(100):
        indices = rng.integers(0, len(SEEDS), size=(200, len(SEEDS)))
        batches.append(gaps[indices].mean(axis=1) * 50)
    limits = np.quantile(np.concatenate(batches), [0.005, 0.995], axis=0, method="linear")
    contrasts = []
    for i, (low, high) in enumerate(pairs):
        contrasts.append(dict(lower_setting=OPPONENTS[low], higher_setting=OPPONENTS[high],
                              delta_pp=float(gaps[:, i].mean() * 50),
                              simultaneous_interval_pp=limits[:, i].tolist()))
    return benchmark, dict(by_reference_deployment=seat_counts, contrasts=contrasts,
                           all_four_adjacent_lower_bounds_positive=bool(np.all(limits[0, :4] > 0)))


def viewer_check(rows, models, catalog, out):
    checked = []
    for row in rows[:10]:
        seed, name, side = row["seed"], row["opponent"], row["reference_side"]
        match = Match(name, seed, models, reference_side=side, rules_version=5)
        while not match.game.done:
            match.advance(None)
        replay = match.replay()
        verified = verify_replay(replay)
        expected = (row["outcome"], row["decisions"], row["rounds"], row["reason"])
        if (outcome(verified.winner, side), len(replay["decisions"]), verified.round, verified.reason) != expected:
            raise ValueError(f"Viewer and ledger differ for {row}")
        expected_hashes = [MODEL_HASHES["reference" if seat == side else name] for seat in (0, 1)]
        stored_hashes = [model_provenance(model)["model_sha256"] for model in match.models]
        if expected_hashes != stored_hashes or verified.snapshot() != match.game.snapshot():
            raise ValueError("Unexpected viewer seating or replay snapshot")
        sha = hashlib.sha256(json.dumps(replay, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        checked.append(dict(**row, west_east_model_sha256=stored_hashes, replay_sha256=sha))
    save(out / "reconciliation.json", checked)
    save(out / "viewer.json", play_series(models, catalog, [OPPONENTS[0], OPPONENTS[-1]], SEEDS.start))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="An empty output directory")
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()):
        parser.error("Choose an empty output directory")
    models, catalog = load()
    starts = range(SEEDS.start, SEEDS.stop, 32)
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        for batch in pool.map(block, starts):
            rows.extend(batch)
            if len(rows) % 2560 == 0:
                print(f"Completed {len(rows)} of 10240 games", flush=True)
    ledger = out / "matches.csv"
    with ledger.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    benchmark, report = analyze(rows)
    viewer_check(rows, models, catalog, out)
    save(out / "benchmark.json", benchmark)
    report.update(games=len(rows), decision_count=sum(r["decisions"] for r in rows),
                  ledger_sha256=digest(ledger), viewer_verified_games=10,
                  registered_inputs={str(p.relative_to(ROOT)): h for p, h in FILE_HASHES.items()})
    save(out / "summary.json", report)
    print(json.dumps(report["contrasts"]))


if __name__ == "__main__":
    main()
