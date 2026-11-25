#!/usr/bin/env python3
"""Recover and validate the terminal witnesses from TLC's full state dump."""

import argparse
import gzip
from itertools import combinations
import json
from pathlib import Path
import re


GRIP = {3, 4, 5, 6}


def extract(pattern, state):
    match = re.search(pattern, state, flags=re.MULTILINE)
    if match is None:
        raise ValueError(f"Expected one terminal-state field matching {pattern!r}")
    return match.group(1)


def witnesses(dump):
    results = []
    for state in re.split(r"(?m)^State ", dump):
        if '  stage |-> "Returned",' not in state:
            continue
        used_shield = extract(r"^  shieldUsed \|-> (TRUE|FALSE),", state) == "TRUE"
        selected = {
            int(i)
            for i in extract(r"^        selected \|-> \{([\d, ]+)\},", state).split(",")
        }
        stack = state.partition("s = [ stack |->")[2].partition('  stage |-> "Returned",')[0]
        window = int(extract(r"^ {6}(?:<< \[ )? {0,5}id \|-> (\d+),", stack))
        damage = state.partition("  damage |->")[2].partition("  history |->")[0]
        packet = damage.partition("        packet |->")[2].partition("        grip |->")[0]
        amount = int(extract(r"^ {12}(?:  |\[ )amount \|-> (\d+)[ ,]", packet))
        results.append(
            {
                "state": int(state.partition(":")[0]),
                "used_shield": used_shield,
                "amount": amount,
                "action_window": window,
                "trashed_grip_objects": sorted(selected),
                "return_grip_objects": sorted(GRIP - selected),
            }
        )
    expected = {
        (shield, amount, 20, grip)
        for shield, amount in ((False, 3), (True, 2))
        for grip in combinations(sorted(GRIP), 4 - amount)
    }
    observed = {
        (row["used_shield"], row["amount"], row["action_window"], tuple(row["return_grip_objects"]))
        for row in results
    }
    if observed != expected or len(results) != len(expected):
        raise ValueError(f"Endpoint mismatch. Missing {expected - observed}, extra {observed - expected}, count {len(results)}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dump", type=Path)
    args = parser.parse_args()
    if args.dump.suffix == ".gz":
        with gzip.open(args.dump, "rt", encoding="utf-8") as stream:
            dump = stream.read()
    else:
        dump = args.dump.read_text(encoding="utf-8")
    print(json.dumps(witnesses(dump), indent=2))


if __name__ == "__main__":
    main()
