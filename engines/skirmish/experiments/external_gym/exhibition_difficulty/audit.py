"""Audit the published matchup counts, five paired contrasts and portable viewer fixture."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from demo import verify_series


def audit(folder):
    def document(name):
        return json.loads((folder / name).read_bytes())

    ledger = folder / "matches.csv"
    summary = document("summary.json")
    benchmark = document("benchmark.json")
    assert hashlib.sha256(ledger.read_bytes()).hexdigest() == summary["ledger_sha256"]
    with ledger.open(newline="") as stream:
        all_rows = list(csv.DictReader(stream))
    by_key = {(int(r["seed"]), r["opponent"], int(r["reference_side"])): r for r in all_rows}
    seeds = range(3417164000, 3417165024)
    scales = [f"scale_{scale}" for scale in (0, 25, 50, 75, 100)]
    assert benchmark["rules_version"] == 5 and benchmark["arena"] == "demo"
    assert benchmark["held_out_seeds"] == len(seeds) and set(benchmark["opponents"]) == set(scales)
    assert len(all_rows) == len(by_key) == summary["games"] == 10240
    assert set(by_key) == {(seed, scale, side) for seed in seeds for scale in scales for side in (0, 1)}
    labels = {"opponent_win": "opponent_wins", "draw": "draws", "reference_win": "reference_wins"}
    assert all(row["outcome"] in labels and int(row["decisions"]) > 0 for row in all_rows)
    for scale in scales:
        for seats, expected in (
            ((0, 1), benchmark["opponents"][scale]),
            ((0,), summary["by_reference_deployment"][scale]["west"]),
            ((1,), summary["by_reference_deployment"][scale]["east"]),
        ):
            counts = Counter(labels[by_key[seed, scale, s]["outcome"]] for seed in seeds for s in seats)
            for key in labels.values():
                assert counts[key] == expected[key]

    pairs = list(zip(scales, scales[1:])) + [(scales[0], scales[-1])]
    # Count the sampled multiplicity of each complete seed block, then form
    # the rates using its two deployments and the five fixed opponents.
    rates = np.array([[50 * sum(by_key[seed, scale, side]["outcome"] == "opponent_win" for side in (0, 1))
                       for scale in scales] for seed in seeds])
    rng = np.random.default_rng(3417166000)
    estimates = []
    for _ in range(20000):
        weights = np.bincount(rng.integers(len(seeds), size=len(seeds)), minlength=len(seeds))
        estimates.append(weights @ rates / len(seeds))
    draws = np.array(estimates)
    positive = []
    for (low, high), recorded in zip(pairs, summary["contrasts"], strict=True):
        assert (recorded["lower_setting"], recorded["higher_setting"]) == (low, high)
        i, j = scales.index(low), scales.index(high)
        assert (rates[:, j] - rates[:, i]).mean() == recorded["delta_pp"]
        bounds = np.percentile(draws[:, j] - draws[:, i], [0.5, 99.5], method="linear")
        assert np.array_equal(bounds, recorded["simultaneous_interval_pp"])
        positive.append(bool(bounds[0] > 0))
    assert all(positive[:4]) == summary["all_four_adjacent_lower_bounds_positive"]

    replay_checks = document("reconciliation.json")
    assert {(r["seed"], r["opponent"], r["reference_side"]) for r in replay_checks} == {
        (seeds.start, scale, side) for scale in scales for side in (0, 1)
    }
    for row in replay_checks:
        s, name, seat = row["seed"], row["opponent"], row["reference_side"]
        source = by_key[s, name, seat]
        assert all(str(row[field]) == source[field] for field in source)
        expected = [benchmark["reference_model_sha256"] if side == seat else benchmark["opponents"][name]["model_sha256"]
                    for side in (0, 1)]
        assert row["west_east_model_sha256"] == expected
    fixture = document("viewer.json")
    assert fixture["first_seed"] == seeds.start and fixture["opponents"] == [scales[0], scales[-1]]
    verify_series(fixture, reference_checkpoint=ROOT / "experiments/external_gym/results/actors.json",
                  reference_key="516101:trained")
    print("Verified 10240 ledger entries, benchmark and seat counts, five simultaneous intervals and four viewer games.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    audit(parser.parse_args().results)
