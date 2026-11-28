"""Reproduce the descriptive deployment tables from the original match ledger."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

from experiments.midpoint_v5.run import ORDER, POINTS, fixtures
from experiments.workshop_v2_tiers.validate_tiers import percentile


HERE = Path(__file__).resolve().parent
LABELS = ("Rookie", "Lower midpoint", "Regular", "Upper midpoint", "Veteran")
SEATS = (0, 1)  # Reference west, then Reference east.


def load_rows():
    ledger = HERE / "results/matches.csv"
    summary = json.loads((HERE / "results/summary.json").read_text())
    if hashlib.sha256(ledger.read_bytes()).hexdigest() != summary["ledger_sha256"]:
        raise ValueError("The ledger differs from the published study")
    with ledger.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [(r["arena"], int(r["seed"])) for r in rows] != list(fixtures()):
        raise ValueError("Unexpected board, seed or fixture order")
    return rows


def analyze(rows, *, fixed):
    counts = {side: [Counter(row[f"{policy}_ref{side}"] for row in rows) for policy in ORDER]
              for side in SEATS}
    groups = defaultdict(list)
    for row in rows:
        scores = [[POINTS[row[f"{policy}_ref{side}"]] for policy in ORDER] for side in SEATS]
        adjacent = [higher - lower for seat in scores for lower, higher in zip(seat, seat[1:])]
        # Moving Reference east moves the measured opponent west on the same seed.
        deployment = [west - east for east, west in zip(*scores)]
        groups[row["seed"] if fixed else row["arena"]].append(adjacent + deployment)

    # All clusters within a family are equally sized. Keep all ten outcomes
    # of a seed together, and keep all sixteen seeds of a Workshop layout together.
    if {len(group) for group in groups.values()} != ({1} if fixed else {16}):
        raise ValueError("Unexpected number of matched seeds per resampling unit")
    vectors = [tuple(map(sum, zip(*group))) for group in groups.values()]
    scale = 100 / (2 * len(rows))  # POINTS uses two units for a win.
    totals = list(map(sum, zip(*vectors)))
    samples = [[] for _ in totals]
    rng = Random(73421293 if fixed else 73421294)
    for _ in range(10_000):
        draw = rng.choices(vectors, k=len(vectors))
        for column, sample in zip(zip(*draw), samples):
            sample.append(sum(column) * scale)

    effects = []
    for total, sample in zip(totals, samples):
        sample.sort()
        effects.append((total * scale, percentile(sample, 0.025), percentile(sample, 0.975)))
    return counts, effects


def interval(effect):
    point, lower, upper = effect
    return f"{point:+.2f} [{lower:.2f}, {upper:.2f}]"


def table(header, rows):
    def quoted(cells):
        return ", ".join('"' + str(cell) + '"' for cell in cells)
    return "\n".join([".. csv-table::", "   :header: " + quoted(header), "",
                      *("   " + quoted(row) for row in rows)])


def report_tables():
    rows = load_rows()
    fixed = analyze([r for r in rows if r["arena"] == "demo"], fixed=True)
    workshop = analyze([r for r in rows if r["arena"] != "demo"], fixed=False)
    families = (fixed, workshop)
    seats = ("Fixed Ref west", "Fixed Ref east", "Workshop Ref west", "Workshop Ref east")
    outcome_rows = []
    for i, label in enumerate(LABELS):
        cells = [label]
        for counts, _ in families:
            for side in SEATS:
                record = counts[side][i]
                w, d, l = (record[k] for k in "WDL")
                cells.append(f"{w}/{d}/{l} ({100 * (w + d / 2) / (w + d + l):.2f}%)")
        outcome_rows.append(cells)
    gap_rows = [[f"{LABELS[i+1]} over {LABELS[i]}",
                 *(interval(effects[side * 4 + i]) for _, effects in families for side in SEATS)]
                for i in range(4)]
    seat_rows = [[label, *(interval(effects[8+i]) for _, effects in families)] for i, label in enumerate(LABELS)]
    return [table(["Opponent W/D/L (score)", *seats], outcome_rows),
            table(["Adjacent score gap (pp)", *seats], gap_rows),
            table(["Opponent west minus east (pp)", "Fixed", "Workshop"], seat_rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify every table in deployment.rst")
    args = parser.parse_args()
    tables = report_tables()
    if args.check:
        report = (HERE / "deployment.rst").read_text()
        if report.count(".. csv-table::") != len(tables) or not all(t in report for t in tables):
            parser.exit(1, "Published deployment tables differ from the ledger\n")
        print("All three deployment tables match the original ledger.")
    else:
        print("\n\n".join(tables))


if __name__ == "__main__":
    main()
