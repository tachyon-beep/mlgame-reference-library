"""Analyze the registered scale study using the saved opponent-perspective W/D/L ledger."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from random import Random

from experiments.workshop_v2_tiers.validate_tiers import direction_counts, percentile, tally


HERE = Path(__file__).resolve().parent
PROTOCOL_SHA256 = "0ccd82892d9611bc115237676582627e4f8b8e0403aff2b0afc4ede15e76653d"
SCALES = ("0", "0.25", "0.5", "0.75", "1")
SEATS = (0, 1)
POINTS = {"L": 0, "D": 1, "W": 2}  # Integer half-points.
BOOTSTRAP = {"demo": 913762000, "workshop": 913762001}


def schedule(family, *, demo_first=913760000, workshop_first=913761000):
    if family == "demo":
        return [("demo", demo_first+i) for i in range(512)]
    return [(f"workshop-v2-{73421000+layout}", workshop_first+16*layout+i)
            for layout in range(24) for i in range(16)]


def load_ledger(path, *, registered_schedule=schedule):
    fixtures = {key: {} for family in BOOTSTRAP for key in registered_schedule(family)}
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["arena", "seed", "scale", "reference_side", "outcome"]:
            raise ValueError("Unexpected match ledger header")
        for row in reader:
            key = (row["arena"], int(row["seed"]))
            if (key not in fixtures or row["scale"] not in SCALES or row["reference_side"] not in ("0", "1")
                    or row["outcome"] not in POINTS or None in row):
                raise ValueError(f"Unregistered game or invalid outcome at CSV line {reader.line_num}")
            cell = (row["scale"], int(row["reference_side"]))
            if cell in fixtures[key]:
                raise ValueError(f"Duplicate outcome for {key} and {cell}")
            fixtures[key][cell] = row["outcome"]
    if any(len(cells) != len(SCALES)*len(SEATS) for cells in fixtures.values()):
        raise ValueError("Every registered board and seed needs five scales and both seats")
    return fixtures


def outcome_summary(fixtures, seats):
    return {scale: tally(fixture[scale, side] for fixture in fixtures for side in seats) for scale in SCALES}


def family_analysis(ledger, family, *, registered_schedule=schedule, bootstrap_seed=None):
    keys = registered_schedule(family)
    if bootstrap_seed is None:
        bootstrap_seed = BOOTSTRAP[family]
    fixtures = [ledger[k] for k in keys]
    overall = outcome_summary(fixtures, SEATS)
    clusters = defaultdict(list)
    for (arena, seed), fixture in zip(keys, fixtures):
        points = [sum(POINTS[fixture[scale, side]] for side in SEATS) for scale in SCALES]
        gaps = [hi-lo for lo, hi in zip(points, points[1:])]
        clusters[seed if family == "demo" else arena].append(gaps)
    expected = (512, 1) if family == "demo" else (24, 16)
    if len(clusters) != expected[0] or any(len(c) != expected[1] for c in clusters.values()):
        raise ValueError("Incorrect resampling units for this family")
    # A complete cluster contains all five scales, both seats and every seed on its board.
    vectors = [tuple(map(sum, zip(*cluster))) for cluster in clusters.values()]
    denominator = len(fixtures)*len(SEATS)*2  # Two half-points are one full point.
    observed = [sum(column)/denominator for column in zip(*vectors)]
    samples = [[] for _ in observed]
    rng = Random(bootstrap_seed)
    for _ in range(10_000):
        selected = rng.choices(vectors, k=len(vectors))
        for collector, column in zip(samples, zip(*selected)):
            collector.append(sum(column)/denominator)
    contrasts = []
    for i, (weaker, stronger) in enumerate(zip(SCALES, SCALES[1:])):
        low = percentile(sorted(samples[i]), 0.0125)
        row = {"from_scale": weaker, "to_scale": stronger, "score_difference": observed[i],
               "one_sided_simultaneous_lower_95": low, "clears_zero": low > 0}
        if family == "workshop":
            row["layout_directions"] = direction_counts([v[i] for v in vectors])
        contrasts.append(row)
    return {"games": len(fixtures)*len(SCALES)*len(SEATS), "matched_seeds": len(fixtures),
            "resampling_unit": "seed" if family == "demo" else "layout", "clusters": len(clusters),
            "bootstrap_seed": bootstrap_seed, "pooled": overall, "adjacent_contrasts": contrasts,
            "five_step_order_supported": all(c["clears_zero"] for c in contrasts),
            "by_reference_seat": {str(s): outcome_summary(fixtures, [s]) for s in SEATS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=HERE / "results/matches.csv")
    parser.add_argument("--output", type=Path, default=HERE / "results/summary.json")
    parser.add_argument("--check", action="store_true", help="compare to the existing summary without writing")
    args = parser.parse_args()
    if hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest() != PROTOCOL_SHA256:
        parser.error("Registered protocol has changed")
    ledger = load_ledger(args.ledger)
    summary = {"protocol_sha256": PROTOCOL_SHA256, "ledger_sha256": hashlib.sha256(args.ledger.read_bytes()).hexdigest(),
               "perspective": "scaled opponent", "scales": list(SCALES), "bootstrap_replicates": 10000,
               "lower_quantile": 0.0125, **{f: family_analysis(ledger, f) for f in BOOTSTRAP}}
    encoded = json.dumps(summary, indent=2, allow_nan=False) + "\n"
    if args.check:
        if args.output.read_text() != encoded:
            parser.exit(1, "Saved scale summary differs from the analysis\n")
        print("Scale summary matches the registered analysis.")
    else:
        args.output.write_text(encoded)
        print(args.output)


if __name__ == "__main__":
    main()
