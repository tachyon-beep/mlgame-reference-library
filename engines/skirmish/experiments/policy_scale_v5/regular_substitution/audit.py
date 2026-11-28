"""Independently recompute the registered contrasts and verify the portable example."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import random
from statistics import quantiles
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from demo import verify_series


def audit(folder):
    summary = json.loads((folder / "summary.json").read_bytes())
    ledger = folder / "matches.csv"
    assert hashlib.sha256(ledger.read_bytes()).hexdigest() == summary["ledger_sha256"]
    with ledger.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    games = {(int(r["seed"]), int(r["reference_side"]), r["opponent"]): r["outcome"] for r in rows}
    seeds = range(3409217000, 3409218024)
    arms = ("regular", "Scaled")
    outcomes = ("opponent_win", "draw", "reference_win")
    assert set(games) == {(seed, seat, arm) for seed in seeds for seat in (0, 1) for arm in arms}
    assert len(games) == len(rows) == 4096 and set(games.values()) == set(outcomes)
    for arm in arms:
        for seat_set, expected in (
            ((0, 1), summary["rates"][arm]["overall"]),
            ((0,), summary["rates"][arm]["by_reference_side"]["west"]),
            ((1,), summary["rates"][arm]["by_reference_side"]["east"]),
        ):
            counts = Counter(games[seed, seat, arm] for seed in seeds for seat in seat_set)
            for outcome in outcomes:
                assert counts[outcome] == expected[outcome]["count"]
                assert 100 * counts[outcome] / counts.total() == expected[outcome]["percent"]

    # Store differences by outcome for each seed. Re-index one joint bootstrap
    # sample at a time, assigning integer multiplicities to observed seed IDs.
    differences = {}
    for outcome in outcomes:
        differences[outcome] = [
            sum(int(games[seed, s, "Scaled"] == outcome) - int(games[seed, s, "regular"] == outcome)
                for s in (0, 1)) for seed in seeds
        ]
    rng = random.Random(3409216999)
    samples = {key: [] for key in outcomes}
    for _ in range(20000):
        counts = Counter(rng.randrange(1024) for _ in seeds)
        for key, values in differences.items():
            samples[key].append(sum(n * values[index] for index, n in counts.items()) * 100 / 2048)
    for key, sample in samples.items():
        expected = summary["scaled_minus_regular"][key]
        # The first and 119th of 120 equal divisions are 0.05/6 and 1-0.05/6.
        limits = quantiles(sample, n=120, method="inclusive")
        assert [limits[0], limits[-1]] == expected["simultaneous_interval_pp"]
        assert sum(differences[key]) * 100 / 2048 == expected["delta_pp"]

    example = json.loads((folder / "viewer.json").read_bytes())
    pack = HERE.parent / "target_win_rate/recalibration/results/veteran-0.35.json"
    verify_series(example, add_opponents=[["Scaled", str(pack)]])
    for game in example["fixtures"][0]["games"]:
        outcome = {"opponent": "opponent_win", "reference": "reference_win", None: "draw"}[game["winner"]]
        assert outcome == games[example["first_seed"], game["reference_side"], game["opponent"]]
    print("Verified 4,096 unique scheduled outcomes, both seat splits, three simultaneous intervals and four viewer games.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    audit(parser.parse_args().results)
