"""Pair every fresh D23 row-I party with its own predecessor."""

import csv
import sys

from webgame.catalog import D23_RUNG1, ROOT
from .visit_pressure import alice_stock, enumerate_cases


def cases(path):
    aspects, doors = alice_stock(path)
    key = ("D23", "I")
    return {r["party"]: r for r in enumerate_cases(aspects, {key: doors[key]})}


def write(file):
    control = cases(ROOT / "webgame" / "data" / "stock.json")
    candidate = cases(ROOT / "webgame" / "data" / f"stock-{D23_RUNG1}.json")
    if control.keys() != candidate.keys() or len(control) != 41:
        raise ValueError("Each stock must contain the same 41 fresh parties")
    writer = csv.writer(file)
    writer.writerow(["party", "control_bare", "candidate_bare", "control_funded_begin",
                     "candidate_funded_begin"])
    for party, old in control.items():
        new = candidate[party]
        writer.writerow([party, old["bare"], new["bare"], old["with_reply"], new["with_reply"]])


if __name__ == "__main__":
    write(sys.stdout)
