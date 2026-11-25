"""Compare TLC's completed breach traces with the fixture's legal orders."""

import argparse
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import re


REPORT = re.compile(r'^"CENTRAL (HQ|R&D|Archives) (Ordinary|Modified) (Retained|Trashed) <<([0-9, ]+)>>"$')
ROOT = 111
TRASHED_ROOT = 221
LATE_ARCHIVE = 214


def expected_orders():
    expected = {}
    for mode, limit in (("Ordinary", 1), ("Modified", 2)):
        hq_orders = {
            cards[:slot] + (ROOT,) + cards[slot:]
            for cards in permutations(range(14, 19), limit)
            for slot in range(limit + 1)
        }
        deck_cards = tuple(range(19, 19 + limit))
        deck_orders = {
            deck_cards[:slot] + (ROOT,) + deck_cards[slot:]
            for slot in range(limit + 1)
        }

        for disposition in ("Retained", "Trashed"):
            expected["HQ", mode, disposition] = hq_orders
            expected["R&D", mode, disposition] = deck_orders

        archive_cards = (12, 13, ROOT)
        if mode == "Modified":
            archive_cards += (LATE_ARCHIVE,)
        expected["Archives", mode, "Retained"] = {
            cards for cards in permutations(archive_cards)
            if cards[0] != LATE_ARCHIVE
        }
        expected["Archives", mode, "Trashed"] = {
            cards for cards in permutations(archive_cards + (TRASHED_ROOT,))
            if cards[0] != LATE_ARCHIVE and cards.index(ROOT) < cards.index(TRASHED_ROOT)
        }
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    observed = defaultdict(set)
    completed = False
    with args.log.open(encoding="utf-8") as log:
        for line in log:
            if line == "Model checking completed. No error has been found.\n":
                completed = True
            match = REPORT.fullmatch(line.strip())
            if match:
                target, mode, disposition, order = match.groups()
                observed[target, mode, disposition].add(tuple(map(int, order.split(","))))

    if not completed:
        parser.exit(1, "TLC completion message missing\n")

    expected = expected_orders()
    failed = False
    for case in sorted(observed.keys() | expected.keys()):
        actual_orders = observed[case]
        expected_case = expected.get(case, set())
        missing = expected_case - actual_orders
        extra = actual_orders - expected_case
        print(f"{' '.join(case)} {len(actual_orders)}/{len(expected_case)} orders")
        if missing or extra:
            failed = True
            print(f"  missing {sorted(missing)}")
            print(f"  extra {sorted(extra)}")

    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
