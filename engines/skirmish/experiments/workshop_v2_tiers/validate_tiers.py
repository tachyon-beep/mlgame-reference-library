"""Run the frozen spectator audit or regenerate its analysis from paired outcomes."""

import argparse
from collections import Counter
import csv
from functools import lru_cache
import hashlib
import json
from math import ceil, floor
from pathlib import Path
from random import Random
from statistics import mean

from calibrated_lineup import load_lineup
from demo import Match
from engine import Game
from policy import choose

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROTOCOL_SHA256 = "71e3675c5fb9b789cdac5c176837d2c6687a2592179b94dd3c575276e73c8fc6"
MAP_BASE = 29471000
MATCH_BASE = 791410000
LAYOUTS = 64
SEEDS = 24
BOOTSTRAPS = 20000
TIERS = ("rookie", "regular", "veteran")
PAIRS = tuple(zip(TIERS, TIERS[1:]))
OUTCOMES = ("W", "D", "L")
COLUMNS = ["layout", "match_seed"] + [f"{t}_ref{s}" for t in TIERS for s in (0, 1)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def state_digest(game):
    encoded = json.dumps(game.snapshot(), sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


@lru_cache(maxsize=1)
def models():
    return load_lineup()[0]


def score_char(winner, reference_side):
    if winner is None:
        return "D"
    return "L" if winner == reference_side else "W"


def play_layout(index):
    layout = MAP_BASE + index
    arena = f"workshop-v2-{layout}"
    rows, samples = [], []
    for j in range(SEEDS):
        seed = MATCH_BASE + SEEDS * index + j
        row = {"layout": layout, "match_seed": seed}
        for tier in TIERS:
            for reference_side in (0, 1):
                match = Match(tier, seed, models(), arena, reference_side, rules_version=5)
                while not match.game.done:
                    match.advance(len(match.history))
                row[f"{tier}_ref{reference_side}"] = score_char(match.game.winner, reference_side)
                if index in (0, LAYOUTS - 1) and j in (0, SEEDS - 1):
                    samples.append((arena, seed, tier, reference_side, state_digest(match.game)))
        rows.append(row)
    return rows, samples


def verify_sample(sample):
    arena, seed, tier, reference_side, expected = sample
    game = Game(arena=arena, seed=seed, rules_version=5)
    weights = [models()[tier], models()[tier]]
    weights[reference_side] = models()["reference"]
    rngs = [Random(8 * seed + 1 + side) for side in (0, 1)]
    while not game.done:
        side = game.turn
        game.step(choose(game, weights[side], rngs[side]))
    if state_digest(game) != expected:
        raise RuntimeError(f"Spectator discrepancy on {sample[:4]}")
    return {"arena": arena, "seed": seed, "tier": tier, "reference_side": reference_side,
            "terminal_state_sha256": expected}


def write_csv(path, rows, fields):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_games(output):
    groups = [play_layout(index) for index in range(LAYOUTS)]
    rows = [row for group, _ in groups for row in group]
    verified = [verify_sample(sample) for _, samples in groups for sample in samples]
    write_csv(output / "matches.csv", rows, COLUMNS)
    (output / "reconciliation.json").write_text(json.dumps(verified, indent=2) + "\n")


def tally(outcomes):
    count = Counter(outcomes)
    games = count.total()
    if not games or set(count) - set(OUTCOMES):
        raise ValueError("Missing games or invalid outcome code")
    return {"games": games, "wins": count["W"], "draws": count["D"], "losses": count["L"],
            "score": (count["W"] + .5 * count["D"]) / games, "win_rate": count["W"] / games}


def summarize(rows, tier, seats=(0, 1)):
    return tally(row[f"{tier}_ref{s}"] for row in rows for s in seats)


def percentile(ordered, fraction):
    position = (len(ordered) - 1) * fraction
    low, high = floor(position), ceil(position)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def direction_counts(values):
    return {"ahead": sum(x > 0 for x in values), "tied": values.count(0),
            "behind": sum(x < 0 for x in values)}


def analyze(output):
    with (output / "matches.csv").open(newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != COLUMNS:
            raise ValueError("Unexpected input columns")
        rows = list(reader)
    expected = [(MAP_BASE + i, MATCH_BASE + SEEDS * i + j)
                for i in range(LAYOUTS) for j in range(SEEDS)]
    if [(int(r["layout"]), int(r["match_seed"])) for r in rows] != expected:
        raise ValueError("Fixture index, ordering or sample size differs from protocol")
    summaries = []
    map_rows = []
    for index in range(LAYOUTS):
        group = rows[index * SEEDS:(index + 1) * SEEDS]
        per_tier = {t: summarize(group, t) for t in TIERS}
        summaries.append(per_tier)
        flat = {"layout": MAP_BASE + index}
        for t, counts in per_tier.items():
            flat.update({f"{t}_{k}": v for k, v in counts.items() if k != "games"})
        for low, high in PAIRS:
            for metric in ("score", "win_rate"):
                flat[f"{high}_minus_{low}_{metric}"] = per_tier[high][metric] - per_tier[low][metric]
        map_rows.append(flat)
    write_csv(output / "per_layout.csv", map_rows, list(map_rows[0]))
    overall = {t: summarize(rows, t) for t in TIERS}
    by_seat = {s: {t: summarize(rows, t, (s,)) for t in TIERS} for s in (0, 1)}
    metrics = ("score", "win_rate")
    values = {(low, high, metric): [r[high][metric] - r[low][metric] for r in summaries]
              for low, high in PAIRS for metric in metrics}
    draws = {k: [] for k in values}
    rng = Random(29641771)
    for _ in range(BOOTSTRAPS):
        indices = [rng.randrange(LAYOUTS) for _ in range(LAYOUTS)]
        for k, vector in values.items():
            draws[k].append(sum(vector[i] for i in indices) / LAYOUTS)
    contrasts = {}
    for (low, high, metric), vector in values.items():
        name = f"{high}_minus_{low}"
        sample = sorted(draws[low, high, metric])
        result = {"estimate": mean(vector),
                  "ci95": [percentile(sample, q) for q in (.025, .975)],
                  "layout_directions": direction_counts(vector)}
        if metric == "score":
            result["ci97_5"] = [percentile(sample, q) for q in (.0125, .9875)]
        contrasts.setdefault(name, {})[metric] = result
    orders = {}
    for metric in metrics:
        directions = [(r["regular"][metric] - r["rookie"][metric],
                       r["veteran"][metric] - r["regular"][metric]) for r in summaries]
        orders[metric] = {"strict_order": sum(min(v) > 0 for v in directions),
                          "nondecreasing_with_tie": sum(min(v) == 0 for v in directions),
                          "any_adjacent_reversal": sum(min(v) < 0 for v in directions)}
    scores = [result["score"] for result in contrasts.values()]
    supported = all(s["ci97_5"][0] > 0 for s in scores)
    fingerprints = {str(path): digest(ROOT / path) for path in
                    ("engine.py", "workshop.py", "policy.py", "policy_packs.py",
                     "spectator_policies.py", "demo.py", "calibrated_lineup.py",
                     "artifacts/v5/policies.json", "experiments/middle_v5/results/policies.json")}
    report = {"perspective": "named tier against fixed Reference", "rules_version": 5,
              "generator": "workshop-v2", "layouts": LAYOUTS, "paired_seeds_per_layout": SEEDS,
              "games": sum(b["games"] for b in overall.values()), "tiers": overall,
              "by_reference_seat": by_seat, "contrasts": contrasts, "ordering_by_layout": orders,
              "bootstrap": {"replicates": BOOTSTRAPS, "seed": 29641771,
                            "cluster": "layout", "quantiles": "linear", "adjacent_primary_comparisons": 2},
              "joint_positive": supported,
              "joint_practical_separation": supported and all(s["estimate"] > .05 for s in scores),
              "paired_outcomes_sha256": digest(output / "matches.csv"),
              "protocol_sha256": PROTOCOL_SHA256, "source_fingerprints": fingerprints}
    (output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analyze-only", action="store_true", help="reuse already generated matches.csv")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA256:
        raise RuntimeError("Protocol differs from the version frozen before evaluation")
    args.output.mkdir(parents=True, exist_ok=True)
    if not args.analyze_only:
        run_games(args.output)
    print(json.dumps(analyze(args.output)["tiers"], indent=2))


if __name__ == "__main__":
    main()
