"""Evaluate frozen self-play checkpoints and compute paired learning contrasts."""

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
from random import Random

# Cap numeric work before any module importing NumPy runs.
for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[variable] = "1"

import numpy as np  # noqa: E402

from engine import Game  # noqa: E402
from experiments.selfplay_v5.fit import (  # noqa: E402
    ARMS,
    CHECKPOINTS,
    HERE,
    PROTOCOL_SHA,
    SEEDS,
    STATES,
    checked_design,
    executor,
    map_name,
    sha,
)
from policy import ARTIFACTS, choose  # noqa: E402
from policy_packs import load_policies  # noqa: E402
from train import save  # noqa: E402

ANCHORS = ("reference", "veteran", "external-516101")
LINEAR_SHA = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
ACTORS_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
CONTRASTS = ("selfplay_minus_initial", "selfplay_minus_fixed")
METRICS = ("score", "win_rate")


@lru_cache
def anchor_model(name):
    if name == "external-516101":
        from external_lineup import load_lineup

        models, _ = load_lineup()
        return models["trained"]
    return load_policies(rules_version=5)[name]


def battle_group(job):
    arena, start, count, train_seed, stage, anchor, weights = job
    opponent = anchor_model(anchor)
    network = hasattr(opponent, "rng")
    letters = []
    for seed in range(start, start + count):
        for side in (0, 1):
            game = Game(arena, seed, rules_version=5)
            learner_rng = Random(seed * 8 + 1 + side)
            foe_seed = seed * 8 + 1 + (1 - side)
            foe_rng = opponent.rng(foe_seed) if network else Random(foe_seed)
            while not game.done:
                if game.turn == side:
                    action = choose(game, weights, learner_rng)
                elif network:
                    action = opponent.decision(game, foe_rng)[0]
                else:
                    action = choose(game, opponent, foe_rng)
                game.step(action)
            letters.append("D" if game.winner is None else "W" if game.winner == side else "L")
    return arena, str(train_seed), stage, anchor, "".join(letters)


def schedule(records, validation):
    layouts = range(1090100, 1090106) if validation else range(1100100, 1100124)
    base, count = (541_000_000, 8) if validation else (561_000_000, 16)
    for i, layout in enumerate(layouts):
        for train_seed in SEEDS:
            arms = records[str(train_seed)]
            checkpoints = {"initial": arms["selfplay"]["weights"]["0"]}
            if validation:
                for arm in ARMS:
                    checkpoints.update({f"{arm}_{e}": arms[arm]["weights"][str(e)] for e in CHECKPOINTS[1:]})
            else:
                checkpoints.update({arm: arms[arm]["weights"]["64"] for arm in ARMS})
            for stage, w in checkpoints.items():
                for anchor in ("reference",) if validation else ANCHORS:
                    yield map_name(layout), base + 10000 * i, count, train_seed, stage, anchor, w


def collect(output, digest, workers):
    checked_design()
    if (
        sha(output / "training.json") != digest
        or sha(ARTIFACTS / "v5/policies.json") != LINEAR_SHA
        or sha(HERE.parent / "external_gym/results/actors.json") != ACTORS_SHA
    ):
        raise ValueError("An evaluation checkpoint differs from its frozen fingerprint")
    fitted = json.loads((output / "training.json").read_text())
    if fitted["protocol_sha256"] != PROTOCOL_SHA:
        raise ValueError("Checkpoint and fixture protocols differ")
    with executor(workers) as pool:
        for name in ("validation", "heldout"):
            rows = {}
            jobs = schedule(fitted["replicas"], name == "validation")
            for arena, run, stage, anchor, letters in pool.map(battle_group, jobs):
                rows.setdefault(arena, {}).setdefault(run, {}).setdefault(stage, {})[anchor] = letters
            save(
                output / f"{name}.json",
                {
                    "protocol_sha256": PROTOCOL_SHA,
                    "training_sha256": digest,
                    "anchor_sha256": {"linear": LINEAR_SHA, "external": ACTORS_SHA},
                    "games": rows,
                },
            )
            print(f"Recorded all {name} fixtures", flush=True)


def stats(values):
    games = int(values.size)
    wins, losses = int((values == 1).sum()), int((values == -1).sum())
    draws = games - wins - losses
    return {
        "games": games,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "win_rate": wins / games,
        "score": (wins + 0.5 * draws) / games,
    }


def read_values(text):
    return np.array([{"W": 1, "L": -1, "D": 0}[v] for v in text], dtype=np.int8)


def read_held(rows):
    # Axes are paired training replica, layout, match seed, learner seat, anchor, model state.
    data = np.empty((6, 24, 16, 2, 3, 3), dtype=np.int8)
    for i, replica in enumerate(SEEDS):
        for j, layout in enumerate(range(1100100, 1100124)):
            case = rows[map_name(layout)][str(replica)]
            for a, anchor in enumerate(ANCHORS):
                for s, stage in enumerate(STATES):
                    data[i, j, :, :, a, s] = read_values(case[stage][anchor]).reshape(16, 2)
    return data


def uncertainty(deltas):
    # Preserve crossing between shared layout/seed fixtures and paired training replications.
    point = deltas.mean(axis=(0, 1, 2))
    draws = np.empty((8000, *point.shape))
    rng = np.random.default_rng(733101)
    for b in range(len(draws)):
        replicas = rng.integers(6, size=6)
        layouts = rng.integers(24, size=24)
        seeds = rng.integers(16, size=(24, 16))
        cells = deltas[replicas[:, None, None], layouts[None, :, None], seeds[None, :, :]]
        draws[b] = cells.mean(axis=(0, 1, 2))
    se = draws.std(axis=0, ddof=1)
    z = np.divide(draws - point, se, where=se > 0, out=np.zeros_like(draws))
    primary = np.zeros(point.shape, dtype=bool)
    primary[0, :, 0] = True
    lo, hi = point.copy(), point.copy()
    crit = {}
    for label, indices in (("primary", primary), ("secondary", ~primary)):
        critical = float(np.quantile(np.abs(z[:, indices]).max(axis=1), 0.95, method="higher"))
        lo[indices] -= critical * se[indices]
        hi[indices] += critical * se[indices]
        crit[label] = critical
    return point, lo, hi, crit


def validation_curve(rows):
    curve = {}
    for epoch in CHECKPOINTS:
        by_arm = {}
        for arm in ARMS:
            key = f"{arm}_{epoch}" if epoch else "initial"
            per_replica = [
                read_values(
                    "".join(rows[map_name(m)][str(seed)][key]["reference"] for m in range(1090100, 1090106))
                )
                for seed in SEEDS
            ]
            by_arm[arm] = {
                "pooled": stats(np.array(per_replica)),
                "per_replica": {str(k): stats(v) for k, v in zip(SEEDS, per_replica)},
            }
        curve[str(epoch)] = by_arm
    return curve


def summarize(output, digest):
    checked_design()
    if sha(output / "training.json") != digest:
        raise ValueError("Unrecognized training digest")
    archives = {
        phase: json.loads((output / f"{phase}.json").read_text()) for phase in ("validation", "heldout")
    }
    if any(b["protocol_sha256"] != PROTOCOL_SHA or b["training_sha256"] != digest for b in archives.values()):
        raise ValueError("Fixtures and checkpoint provenance differ")
    data = read_held(archives["heldout"]["games"])
    scores = (data + 1) / 2
    wins = (data == 1).astype(float)
    metrics = np.stack((scores, wins), axis=-1).mean(axis=3)
    # Current final self-play vs its paired initial stage and paired final fixed-opponent control.
    delta = np.stack(
        (metrics[..., 1, :] - metrics[..., 0, :], metrics[..., 1, :] - metrics[..., 2, :]), axis=-2
    )
    mean, lo, hi, crit = uncertainty(delta)
    per_seed = delta.mean(axis=(1, 2))
    report = {
        "protocol_sha256": PROTOCOL_SHA,
        "training_sha256": digest,
        "archive_sha256": {k: sha(output / f"{k}.json") for k in archives},
        "numpy": np.__version__,
        "critical_values": crit,
        "validation_curve": validation_curve(archives["validation"]["games"]),
        "heldout": {},
        "primary": {},
    }
    for a, anchor in enumerate(ANCHORS):
        arm_stats = {}
        gaps = {}
        for s, stage in enumerate(STATES):
            arm_stats[stage] = {
                "pooled": stats(data[:, :, :, :, a, s]),
                "per_replica": {str(k): stats(data[i, :, :, :, a, s]) for i, k in enumerate(SEEDS)},
            }
        for c, name in enumerate(CONTRASTS):
            gaps[name] = {}
            for m, metric in enumerate(METRICS):
                pairs_positive = int((per_seed[:, a, c, m] > 0).sum())
                gaps[name][metric] = {
                    "estimate": float(mean[a, c, m]),
                    "interval95": [float(lo[a, c, m]), float(hi[a, c, m])],
                    "positive_pairs": pairs_positive,
                    "per_replica": {str(k): float(v) for k, v in zip(SEEDS, per_seed[:, a, c, m])},
                }
                if a == 0 and m == 0:
                    threshold = (0.10, 0.05)[c]
                    report["primary"][name] = {
                        "score_threshold": threshold,
                        "positive_pairs": pairs_positive,
                        "passed": bool(
                            mean[a, c, m] >= threshold and lo[a, c, m] > 0 and pairs_positive >= 5
                        ),
                    }
        report["heldout"][anchor] = {
            "conditions": arm_stats,
            "contrasts": gaps,
            "fixed_minus_initial_score": arm_stats["fixed"]["pooled"]["score"]
            - arm_stats["initial"]["pooled"]["score"],
        }
    save(output / "summary.json", report)
    print(json.dumps(report["primary"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "results")
    p.add_argument("--training-sha", required=True)
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    p.add_argument("--summarize-only", action="store_true")
    args = p.parse_args()
    if not args.summarize_only:
        collect(args.output, args.training_sha, args.workers)
    summarize(args.output, args.training_sha)
