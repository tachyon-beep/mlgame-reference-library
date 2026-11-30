"""Enumerate fresh, unopposed three-stage row/party visits from the two printed games.

Each game compares a bare party with one already affordable clause-satisfying Reply.
No seals, actions between stages, defender interventions or other external sources.
Run with --help to compare the manuscript embedded in the supplied TOWS edition.
"""

import argparse
from collections import Counter
import csv
from functools import cache
from hashlib import sha256
from io import TextIOWrapper
from itertools import combinations, product
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ROMAN = ("I", "II", "III", "IV")
SOURCES = {
    "TOWS-programmes.md": "750ff5bdea2559d50db715bdc046474115a90bee352b08cfd8f49810007658b4",
    "TOWS-directory.md": "7d7dabc3f91f18fbfec95b1813b062700f8fa598ad5cd6a293b3e71b8f1c5039",
    "TOWS-decks.md": "8d9e02f84562fec5103c4f41706ca53a2221386be14b1e6090c7951a65a88326",
}


def manuscript_files(path):
    """Read PDF attachments directly or accept their byte-identical extracted files."""
    if path.is_dir():
        files = {k: (path / k).read_bytes() for k in SOURCES}
    else:
        import pymupdf

        with pymupdf.open(path) as document:
            files = {k: document.embfile_get(k) for k in SOURCES}
    for name, expected in SOURCES.items():
        if sha256(files[name]).hexdigest() != expected:
            raise ValueError(f"{name} differs from the supplied TOWS 1434Z edition")
    return {k: b.decode() for k, b in files.items()}


def vector(text, delimiter):
    clauses = []
    for term in text.split(delimiter):
        match = re.fullmatch(r"([A-Za-z]+) ([1-3])", term)
        if match is None:
            raise ValueError(f"Unrecognised capability clause: {term!r}")
        clauses.append((match[1], int(match[2])))
    if len(dict(clauses)) != len(clauses):
        raise ValueError(f"Duplicate capability in {text}")
    return tuple(sorted(clauses))


def tows_stock(path):
    files = manuscript_files(path)
    friends = files["TOWS-directory.md"].split("## The six friends\n", 1)[1]
    friends = friends.split("Each has printed effort 3.", 1)[0]
    profiles = {
        name: vector(caps, ", ")
        for name, caps in re.findall(r"^\| (\w+) \| (\w+ \d, \w+ \d) \|", friends, re.M)
    }
    if len(profiles) != 6:
        raise ValueError("Expected the six printed friend profiles")
    card = next(
        line
        for line in files["TOWS-decks.md"].splitlines()
        if line.startswith("| C17 |")
    )
    if (
        " | 2 | 3 | Reply on a stage. Uses the external slot." not in card
        or "its clause counts as met." not in card
    ):
        raise ValueError("C17 does not match the implemented one-clause satisfaction")
    rows = {}
    for line in files["TOWS-programmes.md"].splitlines():
        if line.startswith("## P"):
            program = line.split()[1]
        if not re.match(r"^\| [IV]+[ (]", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        position = cells[0].split()[0]
        stages = []
        for cell in cells[1:4]:
            routes = []
            for route in cell.split("<br>"):
                if route.startswith("~~") and route.endswith("~~"):
                    continue
                text = re.fullmatch(r"(?:◆ )?[AB]: (.+)", route)
                if text is None:
                    raise ValueError(f"Unknown route at {program} {position}: {route}")
                routes.append(vector(text[1], " AND "))
            if not routes:
                raise ValueError(f"Stage closed at {program} {position}")
            stages.append(tuple(routes))
        if (program, position) in rows or len(stages) != 3:
            raise ValueError(f"Invalid row at {program} {position}")
        rows[program, position] = tuple(stages)
    if len({program for program, _ in rows}) != 30 or len(rows) != 116:
        raise ValueError("Incomplete TOWS program pool")
    return profiles, rows


def alice_stock(path):
    data = json.loads(path.read_text())
    profiles = {
        name: tuple(sorted(caps.items())) for name, caps in data["aspects"].items()
    }
    begin = [
        v for v in data["cards"].values() if v["name"] == "“Begin at the Beginning”"
    ]
    if len(begin) != 2 or any(
        v["price"] != 3
        or v["kind"] != "retort"
        or "one current requirement" not in v["text"]
        or "count it as met if it is still required" not in v["text"]
        for v in begin
    ):
        raise ValueError("Alice card does not match the funded one-clause model")
    rows = {}
    for door in data["doors"].values():
        if door["pool"] == "opener":
            continue
        for position, printed in door["rows"].items():
            tight = door["tight_from"] and ROMAN.index(position) >= ROMAN.index(
                door["tight_from"]
            )
            rows[door["id"], position] = tuple(
                tuple(
                    tuple(sorted(stages[i].items()))
                    for route, stages in printed.items()
                    if not tight or route == door["tight_pattern"][i]
                )
                for i in range(3)
            )
    if len(profiles) != 6 or len(rows) != 117:
        raise ValueError("Incomplete Alice stock")
    return profiles, rows


@cache
def route_options(required, party):
    """Return all reachable (paid effort, boosted member bit, Reply used) combinations."""
    options = set()
    # A funded satisfaction Reply may declare any one printed clause at allocation. Removing it
    # expresses satisfaction only. It neither adds a contributor nor creates a boost.
    for fixed in (None, *(cap for cap, _ in required)):
        remaining = {cap: level for cap, level in required if cap != fixed}
        if not remaining:
            options.add((1, 0, True))  # A leader still has to pay.
            continue
        for count in (1, 2):
            for payers in combinations(range(len(party)), count):
                choices = [
                    [(cap, value) for cap, value in party[i] if cap in remaining]
                    for i in payers
                ]
                for contributions in product(*choices):
                    actual = Counter()
                    for cap, value in contributions:
                        actual[cap] += value
                    missing = [
                        (cap, level - actual[cap])
                        for cap, level in remaining.items()
                        if actual[cap] < level
                    ]
                    if not missing:
                        options.add((count, 0, fixed is not None))
                    elif len(missing) == 1 and missing[0][1] == 1:
                        for i, (cap, _) in zip(payers, contributions):
                            if cap == missing[0][0]:
                                options.add((count, 1 << i, fixed is not None))
    return frozenset(options)


def minimum_spend(stages, party, *, unassisted_stage=None):
    """Three checks. Boosts persist across stages and one funded satisfaction Reply can be spent once."""
    # No friend can pay twice at a stage. Across three successful stages nobody
    # can exceed their three starting effort. A paid miss offers no benefit here.
    frontier = {(0, False): 0}
    for stage_index, stage in enumerate(stages):
        actions = set().union(*(route_options(route, party) for route in stage))
        if stage_index == unassisted_stage:
            actions = {action for action in actions if action[0] == 1}
        following = {}
        for (fatigued, played), total in frontier.items():
            for cost, boost, use_card in actions:
                if fatigued & boost or (played and use_card):
                    continue
                state = (fatigued | boost, played or use_card)
                following[state] = min(total + cost, following.get(state, 7))
        frontier = following
    bare = min((n for (_, card), n in frontier.items() if not card), default=None)
    funded = min(frontier.values(), default=None)
    return bare, funded


def enumerate_cases(profiles, rows):
    for (target, position), stages in rows.items():
        for size in range(1, 4):
            for party in combinations(profiles, size):
                bare, with_card = minimum_spend(
                    stages, tuple(profiles[p] for p in party)
                )
                yield {
                    "target": target,
                    "position": position,
                    "party": " + ".join(party),
                    "size": size,
                    "bare": bare,
                    "with_reply": with_card,
                }


def counts(cases, key):
    return {cost: sum(c[key] == cost for c in cases) for cost in range(3, 7)}


def summarize(cases):
    return {
        "cases": len(cases),
        "bare_clean": sum(r["bare"] is not None for r in cases),
        "minimum_bare_effort": counts(cases, "bare"),
        "with_one_funded_reply": counts(cases, "with_reply"),
        "converted": sum(
            r["with_reply"] is not None and r["bare"] is None for r in cases
        ),
        "cheaper_existing": sum(
            r["bare"] is not None and r["with_reply"] < r["bare"] for r in cases
        ),
        "still_unreachable": sum(r["with_reply"] is None for r in cases),
    }


def report(cases, rows):
    result = summarize(cases)
    stages = [stage for row in rows.values() for stage in row]
    result["printed_rows"] = len(rows)
    result["stage_positions"] = len(stages)
    result["stages_with_no_single_clause_route"] = sum(
        all(len(route) > 1 for route in stage) for stage in stages
    )
    result["by_party_size"] = {
        i: summarize([r for r in cases if r["size"] == i]) for i in range(1, 4)
    }
    finales = {"P10", "P28", "P30", "T1", "T2", "T3"}
    result["by_pool"] = {
        "ordinary": summarize([r for r in cases if r["target"] not in finales]),
        "finale_or_trial": summarize([r for r in cases if r["target"] in finales]),
    }
    return result


def verify_alice_archive(cases, path):
    short_names = {
        "Ten Inches": "Alice, Ten Inches High",
        "Curious": "Curious Alice",
        "Lessons": "Alice at Her Lessons",
        "Nine Feet": "Alice, Nine Feet High",
        "Out of Patience": "Alice Out of Patience",
        "Polite": "Polite Alice",
    }

    def archived_key(row):
        return (
            row["id"],
            row["row"],
            frozenset(short_names[n] for n in row["party"].split(" + ")),
        )

    with ZipFile(path) as archive:
        with archive.open("data/visit_cases.csv") as handle:
            source = list(csv.DictReader(TextIOWrapper(handle, encoding="utf-8")))
            historical = {archived_key(r): None for r in source}
            feasible = {archived_key(r) for r in source if r["fresh"] == "1"}
            with_begin = {archived_key(r) for r in source if r["begin"] == "1"}
        with archive.open("data/visit_cost_frontiers.csv") as handle:
            for r in csv.DictReader(TextIOWrapper(handle, encoding="utf-8")):
                key = archived_key(r)
                historical[key] = min(historical[key] or 7, int(r["composure_spent"]))
    current = {
        (r["target"], r["position"], frozenset(r["party"].split(" + "))): r["bare"]
        for r in cases
    }
    with_reply = {
        (r["target"], r["position"], frozenset(r["party"].split(" + ")))
        for r in cases
        if r["with_reply"] is not None
    }
    if (
        current != historical
        or feasible != {key for key, cost in current.items() if cost is not None}
        or with_reply != with_begin
    ):
        raise ValueError(
            "Archived Alice feasibility or minimum cost differs from the current result"
        )
    return len(current)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "tows",
        type=Path,
        help="supplied TOWS PDF or folder containing its embedded Markdown",
    )
    parser.add_argument(
        "--alice",
        type=Path,
        default=ROOT / "webgame/data/stock.json",
        help="Alice stock JSON",
    )
    parser.add_argument(
        "--cases",
        type=Path,
        help="optional CSV containing the exact row/party comparison",
    )
    parser.add_argument(
        "--alice-evidence",
        type=Path,
        help="optional Sentence-First-Evidence.zip for case-by-case validation",
    )
    args = parser.parse_args()
    totals = {
        "source_digests": {
            "Alice stock": sha256(args.alice.read_bytes()).hexdigest(),
            **SOURCES,
        }
    }
    rows = []
    for name, stock in (
        ("TOWS", tows_stock(args.tows)),
        ("Alice", alice_stock(args.alice)),
    ):
        cases = list(enumerate_cases(*stock))
        totals[name] = report(cases, stock[1])
        if name == "Alice" and args.alice_evidence:
            totals[name]["archive_case_matches"] = verify_alice_archive(
                cases, args.alice_evidence
            )
        rows.extend({"game": name, **c} for c in cases)
    print(json.dumps(totals, indent=2))
    if args.cases:
        with args.cases.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
