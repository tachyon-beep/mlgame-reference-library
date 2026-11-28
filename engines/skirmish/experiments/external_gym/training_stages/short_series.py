"""Summarize disjoint short series in the frozen training-stage evaluation."""
import csv
import gzip
import sys
from pathlib import Path

LEDGER = Path(__file__).parent / "results/evaluation/games.csv.gz"
STAGES = ("initial", "midpoint", "final")
SEEDS = range(3678500000, 3678502048)


def summarize():
    wins = {}
    with gzip.open(LEDGER, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["seed"]), int(row["reference_side"]), row["stage"]
            if key in wins or row["outcome"] not in {"W", "D", "L"}:
                raise ValueError(f"Invalid result at {key}")
            wins[key] = int(row["outcome"] == "W")
    if len(wins) != len(SEEDS) * len(STAGES) * 2:
        raise ValueError("Incomplete fixture ledger")
    for lower, higher in (("initial", "midpoint"), ("midpoint", "final"), ("initial", "final")):
        by_seed = [sum(wins[seed, side, higher] - wins[seed, side, lower] for side in (0, 1))
                   for seed in SEEDS]
        for size in (4, 16):
            gaps = [sum(by_seed[i:i + size]) for i in range(0, len(by_seed), size)]
            yield higher, lower, size, sum(g > 0 for g in gaps), gaps.count(0), sum(g < 0 for g in gaps)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("later", "earlier", "seeds", "more_wins", "equal_wins", "fewer_wins"))
    writer.writerows(summarize())
