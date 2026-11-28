"""Run the registered weight-midpoint experiment with the released v5 simulator."""

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
from pathlib import Path
from random import Random

from calibrated_lineup import POLICIES_SHA256, load_lineup
from demo import Match
from engine import Game, feature_names
from experiments.challenger import average_weights, digest
from experiments.workshop_v2_tiers.validate_tiers import (
    percentile,
    score_char,
    state_digest,
    tally,
)
from policy import choose
from spectator_policies import sampler
from train import save

HERE = Path(__file__).resolve().parent
PROTOCOL = "bc59883352db233d40bea9cda79a8c4e6b5a115cae1c05b5374cdf870e882f60"
ORDER = ("rookie", "lower_midpoint", "regular", "upper_midpoint", "veteran")
FIRST_DEMO = 876430000
FIRST_WORKSHOP = 876431000
POINTS = {"W": 2, "D": 1, "L": 0}
ENDPOINTS = {FIRST_DEMO, FIRST_DEMO + 511, FIRST_WORKSHOP, FIRST_WORKSHOP + 383}


@lru_cache(maxsize=1)
def models():
    if digest(HERE / "protocol.rst") != PROTOCOL:
        raise ValueError("Registered protocol has changed")
    released, _ = load_lineup()
    return {
        **released,
        "lower_midpoint": average_weights([released["rookie"], released["regular"]]),
        "upper_midpoint": average_weights([released["regular"], released["veteran"]]),
    }


def fixtures():
    for i in range(512):
        yield "demo", FIRST_DEMO + i
    for i in range(24):
        for j in range(16):
            yield f"workshop-v2-{73421000 + i}", FIRST_WORKSHOP + 16 * i + j


def play_seed(fixture):
    arena, seed = fixture
    row = {"arena": arena, "seed": seed}
    checks = []
    for policy in ORDER:
        for ref in (0, 1):
            seats = [models()[policy], models()[policy]]
            seats[ref] = models()["reference"]
            rngs = [sampler(model, seed, side) for side, model in enumerate(seats)]
            game = Game(arena, seed, rules_version=5)
            while not game.done:
                side = game.turn
                game.step(choose(game, seats[side], rngs[side]))
            row[f"{policy}_ref{ref}"] = score_char(game.winner, ref)
            if seed in ENDPOINTS:
                live = Match(policy, seed, models(), arena, ref, rules_version=5)
                while not live.game.done:
                    live.advance(None)
                if game.snapshot() != live.game.snapshot():
                    raise RuntimeError(
                        f"Terminal state differs for {(arena, seed, policy, ref)}"
                    )
                checks.append(
                    {
                        "arena": arena,
                        "seed": seed,
                        "opponent": policy,
                        "reference_side": ref,
                        "terminal_sha256": state_digest(game),
                    }
                )
    return row, checks


def rates(rows, seats):
    summary = {}
    for tier in ORDER:
        record = tally(row[f"{tier}_ref{side}"] for row in rows for side in seats)
        summary[tier] = {**record, "draw_rate": record["draws"] / record["games"]}
    return summary


def analyze(rows, family):
    pooled = rates(rows, (0, 1))
    by_map = defaultdict(list)
    for row in rows:
        by_map[row["arena"]].append(row)
    by_seat = {str(side): rates(rows, [side]) for side in (0, 1)}
    layout_rates = {layout: rates(group, (0, 1)) for layout, group in by_map.items()}
    clusters = [[row] for row in rows] if family == "demo" else list(by_map.values())
    # Each seed has two seats; all layouts contain the same number of matched seeds.
    denominator = len(rows) * 4
    vectors = []
    for group in clusters:
        totals = [
            sum(POINTS[row[f"{tier}_ref{side}"]] for row in group for side in (0, 1))
            for tier in ORDER
        ]
        vectors.append([b - a for a, b in zip(totals, totals[1:])])
    samples = [[] for _ in range(4)]
    rng = Random(73421293 if family == "demo" else 73421294)
    for _ in range(10000):
        sample = rng.choices(vectors, k=len(vectors))
        for collector, column in zip(samples, zip(*sample)):
            collector.append(sum(column) / denominator)
    gaps = []
    for i, (lo, hi) in enumerate(zip(ORDER, ORDER[1:])):
        strata = {}
        for metric in ("score", "win_rate"):
            diffs = [r[hi][metric] - r[lo][metric] for r in layout_rates.values()]
            strata[metric] = {
                "ahead": sum(v > 0 for v in diffs),
                "tied": diffs.count(0),
                "reversed": sum(v < 0 for v in diffs),
            }
        gaps.append(
            {
                "lower": lo,
                "upper": hi,
                "score_difference": pooled[hi]["score"] - pooled[lo]["score"],
                "simultaneous_lower_95": percentile(sorted(samples[i]), 0.0125),
                "layout_comparisons": strata,
            }
        )
    mixture = {}
    for i in (1, 3):
        mean = 0.5 * (pooled[ORDER[i - 1]]["score"] + pooled[ORDER[i + 1]]["score"])
        mixture[ORDER[i]] = {
            "parent_mixture_score": mean,
            "weight_midpoint_minus_mixture": pooled[ORDER[i]]["score"] - mean,
        }
    return {
        "games": 10 * len(rows),
        "cluster_count": len(clusters),
        "order_supported": all(g["simultaneous_lower_95"] > 0 for g in gaps),
        "pooled": pooled,
        "reference_seats": by_seat,
        "score_contrasts": gaps,
        "parent_mix_comparison": mixture,
        "individual_layouts": layout_rates,
    }


def run(output, workers):
    output.mkdir(parents=True, exist_ok=True)
    policies = models()
    schedule = list(fixtures())
    if workers == 1:
        groups = [play_seed(fixture) for fixture in schedule]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            groups = list(pool.map(play_seed, schedule, chunksize=4))
    rows = [row for row, _ in groups]
    checks = [check for _, group in groups for check in group]
    if (
        [(row["arena"], row["seed"]) for row in rows] != schedule
        or len(set(schedule)) != 896
        or len(checks) != 40
    ):
        raise RuntimeError("Registered seed/seat/sample structure differs")
    path = output / "matches.csv"
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    save(
        output / "midpoints.json",
        {
            "format": 1,
            "rules_version": 5,
            "features": list(feature_names(5)),
            "policies": {
                key: {"weights": policies[key]} for key in (ORDER[1], ORDER[3])
            },
        },
    )
    families = {
        f: analyze([r for r in rows if (r["arena"] == "demo") == (f == "demo")], f)
        for f in ("demo", "workshop")
    }
    save(
        output / "summary.json",
        {
            "protocol_sha256": PROTOCOL,
            "source_pack_sha256": POLICIES_SHA256,
            "ledger_sha256": digest(path),
            "midpoints_sha256": digest(output / "midpoints.json"),
            "order": list(ORDER),
            "perspective": "opponent",
            **families,
        },
    )
    save(output / "reconciliation.json", checks)
    print("8960 games, 40 matched spectator terminal states", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.output, args.workers)
