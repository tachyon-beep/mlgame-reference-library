"""Reproduce and test a middle v5 checkpoint using the frozen prospective protocol."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
from random import Random

from experiments import ammo_v5
from experiments.challenger import average_weights, digest
from policy import ARTIFACTS
from train import save

HERE = Path(__file__).resolve().parent
V5 = ARTIFACTS / "v5"
PROTOCOL_SHA = "5705ebf973cc8d0e56f67071ac8d5af3672a250d31ae725b0cddeeba75383c40"
SOURCE_SHA = {
    "policies": "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af",
    "training": "5b313506008d0221b382ff8780d75df7e9cb3bfbb9498893dedf06b9b87f06e8",
}
CANDIDATES = (6, 7, 9, 10, 11)
TIERS = ("rookie", "regular", "veteran")
COMPARISONS = (
    "regular_minus_rookie_win",
    "regular_minus_rookie_score",
    "veteran_minus_regular_win",
    "veteran_minus_regular_score",
)


def registered_inputs():
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA:
        raise ValueError("Protocol differs from the registered design")
    for key, checksum in SOURCE_SHA.items():
        if digest(V5 / f"{key}.json") != checksum:
            raise ValueError(f"Registered v5 {key} changed")
    return json.loads((V5 / "policies.json").read_text())


def maps(first, count):
    return [f"workshop-v1-{i}" for i in range(first, first + count)]


def results(games):
    # Existing v5 tournament records outcomes from Reference's perspective.
    wins, draws, losses = games.count(-1), games.count(0), games.count(1)
    return {
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "games": len(games),
        "win_rate": wins / len(games),
        "score": (wins + 0.5 * draws) / len(games),
    }


def totals(rows):
    return results([v for _, _, *seats in rows for v in seats])


def gaps(low, middle, high):
    # Work in integer half-points to preserve exact ties at model selection.
    def units(lower, upper):
        wins = upper["wins"] - lower["wins"]
        return (2 * wins, 2 * wins + upper["draws"] - lower["draws"])

    return dict(zip(COMPARISONS, (*units(low, middle), *units(middle, high))))


def fit(output, pool):
    source = registered_inputs()
    old = json.loads((V5 / "training.json").read_text())
    runs = ammo_v5.learn(pool)
    checkpoint_count = 0
    for run, record in zip(runs, old["replicas"], strict=True):
        if run.trace != record["trace"]:
            raise ValueError("Reconstructed training trajectory differs")
        for epoch, weights in record["candidate_weights"].items():
            if run.history[int(epoch)] != weights:
                raise ValueError(f"Reconstructed update {epoch} differs")
            checkpoint_count += 1
    averaged = {epoch: average_weights([r.history[epoch] for r in runs]) for epoch in (*CANDIDATES, 1, 8, 64)}
    for row in source["policies"].values():
        if averaged[row["generation"]] != row["weights"]:
            raise ValueError("Reconstructed production weights differ")
    opponents = {key: row["weights"] for key, row in source["policies"].items() if key != "reference"}
    opponents.update({str(epoch): averaged[epoch] for epoch in CANDIDATES})
    records, _, _ = ammo_v5.tournament(
        pool, averaged[8], opponents, maps(880000, 24), 341_000_000, 32, (0, 1)
    )
    summaries = {name: totals(rows) for name, rows in records.items()}
    margins = {str(g): gaps(summaries["rookie"], summaries[str(g)], summaries["veteran"]) for g in CANDIDATES}
    best = max(CANDIDATES, key=lambda g: (min(margins[str(g)].values()), -g))
    denom = 2 * summaries["rookie"]["games"]
    selected = best if 10 * min(margins[str(best)].values()) >= denom else None
    save(
        output / "calibration.json",
        {
            "rules_version": 5,
            "protocol_sha256": PROTOCOL_SHA,
            "source_sha256": SOURCE_SHA,
            "training_games_reconstructed": len(runs) * ammo_v5.BATCH * 64,
            "verified_old_replica_checkpoints": checkpoint_count,
            "verified_old_training_traces": len(runs),
            "verified_original_pack": True,
            "dense_replica_checkpoints": {str(g): [r.history[g] for r in runs] for g in CANDIDATES},
            "opponents": summaries,
            "adjacent_differences": {
                g: {key: v / denom for key, v in values.items()} for g, values in margins.items()
            },
            "best_update": best,
            "selected_update": selected,
            "eligible": selected is not None,
        },
    )
    if selected is not None:
        policies = {**source["policies"], "regular": {"generation": selected, "weights": averaged[selected]}}
        save(
            output / "policies.json",
            {
                **source,
                "policies": policies,
                "protocol_sha256": PROTOCOL_SHA,
                "training_sha256": SOURCE_SHA["training"],
                "source_policy_sha256": SOURCE_SHA["policies"],
                "calibration_sha256": digest(output / "calibration.json"),
            },
        )
    print(
        f"Calibration best={best}, selected={selected}, margins={margins[str(best)]}, denominator={denom}",
        flush=True,
    )


def confirm(records, fixed):
    summaries = {key: totals(records[key]) for key in TIERS}
    layouts = {}
    examples = {key: {} for key in TIERS}
    for rows in zip(*(records[key] for key in TIERS), strict=True):
        arena, seed = rows[0][:2]
        if any(row[:2] != (arena, seed) for row in rows):
            raise ValueError("Matched-seed alignment failed")
        group = layouts.setdefault(arena, {"vectors": [], "outcomes": {k: [] for k in TIERS}})
        for key, (_, _, *seats) in zip(TIERS, rows):
            group["outcomes"][key].extend(seats)
            if fixed:
                label = {-1: "win", 0: "draw", 1: "loss"}[seats[0]]
                examples[key].setdefault(label, seed)
        measures = [results(list(row[2:])) for row in rows]
        group["vectors"].append(tuple(gaps(*measures).values()))

    # Each vector holds four contrasts in integer half-points; all use the same bootstrap draw.
    groups = [data["vectors"] for data in layouts.values()]
    maps_count, seeds_count, seat_count = len(groups), len(groups[0]), len(records["rookie"][0]) - 2
    denominator = 2 * maps_count * seeds_count * seat_count
    draws = [[] for _ in COMPARISONS]
    rng = Random(554093)
    for _ in range(4000):
        sampled = groups if fixed else rng.choices(groups, k=maps_count)
        a = b = c = d = 0
        for group in sampled:
            for row in rng.choices(group, k=seeds_count):
                a += row[0]
                b += row[1]
                c += row[2]
                d += row[3]
        for column, value in zip(draws, (a, b, c, d)):
            column.append(value)
    point = gaps(*(summaries[k] for k in TIERS))
    contrasts = {}
    for name, population in zip(COMPARISONS, draws):
        lower = sorted(population)[49] / denominator
        estimate = point[name] / denominator
        passed = (estimate >= 0.05 and lower > 0) if fixed else (estimate >= 0.08 and lower >= 0.04)
        contrasts[name] = {"estimate": estimate, "simultaneous_lower95": lower, "passed": passed}
    report = {
        "opponents": summaries,
        "contrasts": contrasts,
        "passed": all(c["passed"] for c in contrasts.values()),
        "per_layout": {
            layout: {key: results(outcomes) for key, outcomes in data["outcomes"].items()}
            for layout, data in layouts.items()
        },
        # Compact complete outcome ledger. Entries alternate reference seats on workshop fixtures.
        "opponent_outcomes": {
            arena: {
                key: "".join({-1: "W", 0: "D", 1: "L"}[v] for v in outcomes)
                for key, outcomes in data["outcomes"].items()
            }
            for arena, data in layouts.items()
        },
    }
    if fixed:
        report["first_examples"] = examples
    return report


def evaluate(output, pool):
    original = registered_inputs()
    calibration = json.loads((output / "calibration.json").read_text())
    epoch = calibration["selected_update"]
    if epoch is None:
        print("Calibration did not qualify a candidate. No reserved fixtures opened.")
        return
    if calibration["protocol_sha256"] != PROTOCOL_SHA or epoch not in CANDIDATES:
        raise ValueError("Invalid candidate selection")
    pack_path = output / "policies.json"
    pack = json.loads(pack_path.read_text())
    expected = {
        **original["policies"],
        "regular": {
            "generation": epoch,
            "weights": average_weights(calibration["dense_replica_checkpoints"][str(epoch)]),
        },
    }
    if (
        pack["policies"] != expected
        or pack["calibration_sha256"] != digest(output / "calibration.json")
        or pack["protocol_sha256"] != PROTOCOL_SHA
        or pack["source_policy_sha256"] != SOURCE_SHA["policies"]
    ):
        raise ValueError("Frozen candidate pack differs from the registered calibration artifact")
    opponents = {key: expected[key]["weights"] for key in TIERS}
    report = {
        "rules_version": 5,
        "policy_file_sha256": digest(pack_path),
        "protocol_sha256": PROTOCOL_SHA,
        "selected_update": epoch,
        "opponent": "reference",
    }
    for label, arenas, base, count, sides in (
        ("workshop", maps(890000, 48), 351_000_000, 32, (0, 1)),
        ("demo", ["demo"], 361_000_000, 768, (0,)),
    ):
        records, _, _ = ammo_v5.tournament(
            pool, expected["reference"]["weights"], opponents, arenas, base, count, sides
        )
        report[label] = confirm(records, label == "demo")
    report["passed"] = report["workshop"]["passed"] and report["demo"]["passed"]
    save(output / "evaluation.json", report)
    print(
        f"Reserved workshop passed={report['workshop']['passed']}, demo passed={report['demo']['passed']}",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "evaluate"))
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = parser.parse_args()
    if args.output.resolve() == V5.resolve():
        parser.error("Choose a separate experimental output directory")
    if args.stage == "fit" and any(
        (args.output / n).exists() for n in ("calibration.json", "policies.json", "evaluation.json")
    ):
        parser.error("Choose an empty output directory for a new fit")
    with ProcessPoolExecutor(
        max_workers=args.workers, mp_context=multiprocessing.get_context("fork")
    ) as pool:
        if args.stage == "fit":
            fit(args.output, pool)
        else:
            evaluate(args.output, pool)


if __name__ == "__main__":
    main()
