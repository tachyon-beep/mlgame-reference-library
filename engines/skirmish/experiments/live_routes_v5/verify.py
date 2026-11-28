"""Reconcile the baseline seed ledger using the spectator's ordinary match entry point."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
import multiprocessing
from pathlib import Path

from calibrated_lineup import load_lineup
from demo import Match

HERE = Path(__file__).resolve().parent


@lru_cache
def models():
    return load_lineup()[0]


def verify(row):
    seat = int(row["reference_seat"])
    match = Match(row["tier"], int(row["seed"]), models(), reference_side=seat, rules_version=5)
    first = "none"
    while not match.game.done:
        frame = match.advance(None)
        event = frame["event"]
        if event["team"] != seat and first == "none" and event["route"] in ("stairs", "ladder"):
            first = event["route"]
    winner = match.game.winner
    letter = "D" if winner is None else "L" if winner == seat else "W"
    if (first, letter) != (row["normal"], row["opponent_result"]):
        raise ValueError(f"Spectator disagrees with the fixture row {row}")
    return len(match.history)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger", type=Path, default=HERE / "results" / "fixtures.csv")
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    args = p.parse_args()
    with args.ledger.open(newline="") as f:
        rows = list(csv.DictReader(f))
    ctx = multiprocessing.get_context(
        "fork" if "fork" in multiprocessing.get_all_start_methods() else "spawn"
    )
    with ProcessPoolExecutor(args.workers, mp_context=ctx) as pool:
        decisions = sum(pool.map(verify, rows, chunksize=8))
    print(
        f"Reconciled {len(rows)} normal live fixtures, {decisions} decisions and every opposing gang's first vertical traversal."
    )


if __name__ == "__main__":
    main()
