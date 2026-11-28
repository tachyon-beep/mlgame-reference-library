"""Reproduce the frozen v5 cross-play panel on the registered mirrored fixtures."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import hashlib
import json
import multiprocessing
import os
from pathlib import Path

# Set numeric-library thread limits before Gymnasium or the actor imports NumPy.
for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[variable] = "1"

import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402

from experiments.external_gym.actor import load_actor  # noqa: E402
from policy_packs import load_policies  # noqa: E402

HERE = Path(__file__).resolve().parent
PROTOCOL = "d6f4587d652ee714b3ba3459c63e38b323fa2f4442b44b57e0f40a05d26610be"
ACTORS = HERE.parent / "external_gym" / "results" / "actors.json"
ACTORS_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
POLICIES = HERE.parent / "middle_v5" / "results" / "policies.json"
POLICIES_SHA = "5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c"
SEEDS = (516101, 516103, 516107)
STAGES = ("trained", "initial")
ANCHORS = tuple(f"{stage}-{seed}" for stage in STAGES for seed in SEEDS)
TIERS = ("rookie", "regular", "veteran")
BANDS = {
    "workshop": (tuple(f"workshop-v1-{n}" for n in range(980100, 980120)), 421_000_000, 16),
    "demo": (("demo",), 431_000_000, 192),
}
CONTRASTS = ("regular_minus_rookie", "veteran_minus_regular")
METRICS = ("win_rate", "half_draw_score")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


@lru_cache
def models():
    if sha(HERE / "protocol.rst") != PROTOCOL or sha(POLICIES) != POLICIES_SHA or sha(ACTORS) != ACTORS_SHA:
        raise ValueError("The frozen cross-play protocol or checkpoints differ")
    return load_policies(POLICIES, rules_version=5), {
        f"{stage}-{seed}": load_actor(ACTORS, seed, stage, expected_sha256=ACTORS_SHA)
        for stage in STAGES
        for seed in SEEDS
    }


def play_group(job):
    family, layout, first, count, anchor, tier = job
    policies, networks = models()
    actor = networks[anchor]
    outcomes = np.empty((count, 2), dtype=np.int8)
    for side in (0, 1):
        with gym.make(
            "gymnasium_env:Underhive/StandOff-v0",
            rules_version=5,
            arena=layout,
            side=side,
            opponent=tier,
            opponent_weights=policies[tier],
        ) as env:
            for index, seed in enumerate(range(first, first + count)):
                observation, _ = env.reset(seed=seed)
                rng = np.random.default_rng(seed * 8 + 1 + side)
                while True:
                    slot = actor.draw(observation, rng)
                    observation, reward, ended, truncated, _ = env.step(slot)
                    if truncated or reward not in (-1, 0, 1) or (not ended and reward != 0):
                        raise ValueError("Unexpected Gymnasium termination or reward")
                    if ended:
                        outcomes[index, side] = -int(reward)
                        break
    return "".join({-1: "L", 0: "D", 1: "W"}[int(v)] for v in outcomes.flat)


def fixtures():
    for family, (layouts, base, nseeds) in BANDS.items():
        for i, layout in enumerate(layouts):
            for anchor in ANCHORS:
                for tier in TIERS:
                    for offset in range(0, nseeds, 16):
                        yield (
                            family,
                            layout,
                            base + 10000 * i + offset,
                            min(16, nseeds - offset),
                            anchor,
                            tier,
                        )


def collect(output, workers):
    models()
    tasks = list(fixtures())
    ledger = {f: {} for f in BANDS}
    with ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("fork")) as pool:
        for task, letters in zip(tasks, pool.map(play_group, tasks), strict=True):
            family, layout, _, _, anchor, tier = task
            cell = ledger[family].setdefault(layout, {}).setdefault(anchor, {})
            cell[tier] = cell.get(tier, "") + letters
    write(
        output,
        {
            "protocol_sha256": PROTOCOL,
            "tiers_sha256": POLICIES_SHA,
            "actors_sha256": ACTORS_SHA,
            "perspective": "tier",
            "outcomes": ledger,
        },
    )


def tensor(family, ledger):
    layouts, _, nseeds = BANDS[family]
    data = np.empty((len(layouts), nseeds, 2, len(ANCHORS), len(TIERS)), dtype=np.int8)
    for i, layout in enumerate(layouts):
        for j, anchor in enumerate(ANCHORS):
            for k, tier in enumerate(TIERS):
                values = [{"W": 1, "D": 0, "L": -1}[v] for v in ledger[family][layout][anchor][tier]]
                data[i, :, :, j, k] = np.array(values).reshape(nseeds, 2)
    return data


def rate_contrasts(data):
    # Input axes end in anchor and tier. Output adds a final metric axis (win, score).
    wins = (data == 1).astype(float)
    scores = (data + 1) / 2
    return np.diff(np.stack((wins, scores), axis=-1), axis=-2)


def intervals(grouped, is_workshop):
    # One vector per (map, matched seed): six anchors × two adjacent gaps × two metrics.
    layout_n, seed_n = grouped.shape[:2]
    point = grouped.mean(axis=(0, 1))
    samples = np.empty((8000, *point.shape), dtype=float)
    rng = np.random.default_rng(627101 if is_workshop else 627103)
    for i in range(len(samples)):
        ids = rng.integers(layout_n, size=layout_n) if is_workshop else np.zeros(1, dtype=int)
        seeds = rng.integers(seed_n, size=(layout_n, seed_n))
        samples[i] = grouped[ids[:, None], seeds].mean(axis=(0, 1))
    se = samples.std(axis=0, ddof=1)
    centered = np.divide(samples - point, se, where=se > 0, out=np.zeros_like(samples))
    maxima = np.abs(centered).reshape(len(samples), -1).max(axis=1)
    critical = float(np.quantile(maxima, 0.95, method="higher"))
    return point, point - critical * se, point + critical * se, critical


def wdl(values):
    return {
        "wins": int((values == 1).sum()),
        "draws": int((values == 0).sum()),
        "losses": int((values == -1).sum()),
        "games": int(values.size),
        "win_rate": float((values == 1).mean()),
        "half_draw_score": float((values + 1).mean() / 2),
    }


def ranks(gaps):
    # Rows may have both a tie and a reversal. All-strict-positive is disjoint from both.
    return {
        "rows": len(gaps),
        "strict_order": int((gaps > 0).all(axis=1).sum()),
        "any_tie": int((gaps == 0).any(axis=1).sum()),
        "any_reversal": int((gaps < 0).any(axis=1).sum()),
    }


def summarize(family, data):
    grouped = rate_contrasts(data).mean(axis=2)
    point, low, high, critical = intervals(grouped, family == "workshop")
    per_layout = grouped.mean(axis=1)
    report = {"anchors": {}, "panels": {}, "simultaneous_critical_value": critical}
    for a, anchor in enumerate(ANCHORS):
        row = {
            "tiers": {tier: wdl(data[:, :, :, a, t]) for t, tier in enumerate(TIERS)},
            "adjacent_gaps": {
                c: {
                    m: {
                        "estimate": float(point[a, i, j]),
                        "interval95": [float(low[a, i, j]), float(high[a, i, j])],
                    }
                    for j, m in enumerate(METRICS)
                }
                for i, c in enumerate(CONTRASTS)
            },
        }
        if family == "workshop":
            row["individual_layout_order"] = {m: ranks(per_layout[:, a, :, j]) for j, m in enumerate(METRICS)}
        else:
            row["anchor_west"] = {tier: wdl(data[:, :, 0, a, t]) for t, tier in enumerate(TIERS)}
        report["anchors"][anchor] = row
    for stage in STAGES:
        ix = [a for a, anchor in enumerate(ANCHORS) if anchor.startswith(stage + "-")]
        report["panels"][stage] = {
            "supports_order": bool((low[ix] > 0).all()),
            "by_metric": {
                m: {
                    **ranks(point[ix, :, j]),
                    "positive_lower_bounds": int((low[ix, :, j] > 0).sum()),
                    "adjacent_gaps_reaching_five_points": int((point[ix, :, j] >= 0.05).sum()),
                    "adjacent_gaps": len(ix) * 2,
                }
                for j, m in enumerate(METRICS)
            },
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    ledger_path = args.output / "games.json"
    if not args.summarize_only:
        collect(ledger_path, args.workers)
    source = json.loads(ledger_path.read_text())
    if (source["protocol_sha256"], source["tiers_sha256"], source["actors_sha256"]) != (
        PROTOCOL,
        POLICIES_SHA,
        ACTORS_SHA,
    ):
        raise ValueError("Outcome ledger describes a different protocol or policy panel")
    report = {
        "protocol_sha256": PROTOCOL,
        "ledger_sha256": sha(ledger_path),
        "numpy": np.__version__,
        "gymnasium": gym.__version__,
    }
    for family in BANDS:
        data = tensor(family, source["outcomes"])
        report[family] = summarize(family, data)
        print(family, json.dumps(report[family]["panels"]), flush=True)
    write(args.output / "summary.json", report)


if __name__ == "__main__":
    main()
