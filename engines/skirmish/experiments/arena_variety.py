"""A matched 3-layout versus 96-layout training experiment under rules v3."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
from random import Random

from engine import FEATURE_NAMES, RULES_VERSION
from experiments.challenger import Replica, digest, gradient_batch, production, run_tasks, tournament
from policy import load_policies
from train import play, save

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "arena-variety-protocol.rst"
PAIRS = 6
POOL = 96
UPDATES = 64
ARMS = ("narrow", "broad")
TEST_MAPS = range(70000, 70048)
SEEDS_PER_TEST_MAP = 16
ROLES = ("rookie", "reference", "veteran")


def layout_bank(pair):
    base = 41000 + 1000 * pair
    bank = list(range(base, base + POOL))
    Random(940100 + pair).shuffle(bank)
    return bank


def model_name(pair, arm):
    return f"pair{pair}_{arm}"


def runtime():
    files = ("engine.py", "workshop.py", "policy.py", "artifacts/policies.json", "experiments/challenger.py")
    return {name: digest(HERE.parent / name) for name in files}


def fit(output, executor):
    models = production()
    provenance = runtime()
    learners = {}
    schedulers = [Random(950100 + pair) for pair in range(PAIRS)]
    banks = [layout_bank(pair) for pair in range(PAIRS)]
    for pair in range(PAIRS):
        for arm in ARMS:
            # All weights and Adam state begin equal in both arms.
            zero = [0.] * len(FEATURE_NAMES)
            learners[model_name(pair, arm)] = Replica(zero, Random(0), [zero.copy()])

    for epoch in range(1, UPDATES + 1):
        owners, jobs = [], []
        for pair in range(PAIRS):
            slots = list(range(POOL))
            schedulers[pair].shuffle(slots)
            for arm in ARMS:
                name = model_name(pair, arm)
                learner = learners[name]
                batch = []
                for j, slot in enumerate(slots):
                    map_seed = banks[pair][slot if arm == "broad" else slot % 3]
                    seed = 131_000_000 + pair * 1_000_000 + (epoch - 1) * POOL + j
                    side = j % 2
                    role = ROLES[(j // 2 + epoch) % len(ROLES)]
                    batch.append((map_seed, seed, side, role, models[role], learner.baseline.get((role, side), 0.)))
                for j in range(0, POOL, 8):
                    jobs.append((learner.weights, batch[j:j + 8]))
                    owners.append(name)
        gradients = defaultdict(list)
        outcomes = defaultdict(list)
        for owner, (gradient, results) in zip(owners, run_tasks(executor, gradient_batch, jobs)):
            gradients[owner].append(gradient)
            outcomes[owner].extend(results)
        for name, learner in learners.items():
            learner.update(epoch, gradients[name], outcomes[name])
        if epoch % 8 == 0:
            print(f"Finished update {epoch}/{UPDATES} for all {len(learners)} policies", flush=True)

    if provenance != runtime():
        raise ValueError("Runtime changed during fitting")
    report = {"protocol_sha256": digest(PROTOCOL), "runtime_sha256": provenance, "rules_version": RULES_VERSION,
              "replica_pairs": PAIRS, "updates": UPDATES, "games_per_update": POOL,
              "training_games_per_policy": UPDATES * POOL, "total_training_games": PAIRS * len(ARMS) * UPDATES * POOL,
              "narrow_training_maps": [bank[:3] for bank in banks], "broad_training_maps": banks,
              "training_traces": {name: learner.trace for name, learner in learners.items()}}
    save(output / "fit.json", report)
    save(output / "checkpoints.json", {"format": 1, "rules_version": RULES_VERSION, "features": list(FEATURE_NAMES),
                                       "protocol_sha256": digest(PROTOCOL), "fit_sha256": digest(output / "fit.json"),
                                       "policies": {name: {"weights": learner.weights} for name, learner in learners.items()}})
    print("Frozen all 12 policies", digest(output / "checkpoints.json"), flush=True)


def read_frozen(output):
    path = output / "checkpoints.json"
    doc = json.loads(path.read_text())
    report = json.loads((output / "fit.json").read_text())
    if doc["protocol_sha256"] != digest(PROTOCOL) or doc["fit_sha256"] != digest(output / "fit.json"):
        raise ValueError("Protocol or fit no longer matches these checkpoints")
    # engine.py also houses opt-in rules versions. Record its exact evaluation
    # hash, while enforcing the current v3 schema via production/load_policies.
    now = runtime()
    required = ("workshop.py", "policy.py", "artifacts/policies.json", "experiments/challenger.py")
    if any(now[k] != report["runtime_sha256"][k] for k in required):
        raise ValueError("Generator, policy, training code or opponents changed since fitting")
    return load_policies(path)


def fixture_tensor(rows):
    """One paired broad-minus-narrow score delta per [training pair][layout][match seed]."""
    tensor = []
    for pair in range(PAIRS):
        narrow = rows[model_name(pair, "narrow")]
        broad = rows[model_name(pair, "broad")]
        by_layout = defaultdict(list)
        for a, b in zip(broad, narrow, strict=True):
            if a[:2] != b[:2]:
                raise ValueError("Fixture mismatch")
            by_layout[a[0]].append((a[2] + a[3] - b[2] - b[3]) / 4)
        if list(by_layout) != list(TEST_MAPS) or any(len(seed_rows) != SEEDS_PER_TEST_MAP for seed_rows in by_layout.values()):
            raise ValueError("Incomplete test schedule")
        tensor.append(list(by_layout.values()))
    return tensor


def effect(tensor):
    def mean(values):
        values = list(values)
        return sum(values) / len(values)

    indices = range(len(tensor))
    layouts = range(len(tensor[0]))
    per_pair = [mean(x for layout in replica for x in layout) for replica in tensor]
    per_map = [mean(x for r in indices for x in tensor[r][m]) for m in layouts]
    rng = Random(701146)
    draws = []
    for _ in range(4000):
        # Pair resampling is crossed with layout resampling: the same training
        # draws and the same held-out side-swapped seeds are shared across arms.
        sampled = rng.choices(indices, k=len(indices))
        total = 0.
        for m in rng.choices(layouts, k=len(layouts)):
            seeds = rng.choices(range(SEEDS_PER_TEST_MAP), k=SEEDS_PER_TEST_MAP)
            for r in sampled:
                block = tensor[r][m]
                total += sum(block[s] for s in seeds)
        draws.append(total / (len(indices) * len(layouts) * SEEDS_PER_TEST_MAP))
    draws.sort()
    point = mean(per_pair)
    lower, upper = draws[99], draws[3899]
    if point >= .03 and lower > 0:
        verdict = "broad advantage"
    elif point <= -.03 and upper < 0:
        verdict = "narrow advantage"
    elif lower > -.03 and upper < .03:
        verdict = "practically equivalent"
    else:
        verdict = "inconclusive"
    return {"broad_minus_narrow": point, "ci95": [lower, upper], "criterion": verdict,
            "per_replica_pair": per_pair, "per_test_layout": dict(zip(TEST_MAPS, per_map)),
            "leave_one_pair_out": [mean(v for i, v in enumerate(per_pair) if i != omitted) for omitted in indices]}


def summary(rows):
    # The fixed demonstration always uses one starting side. Other fixtures include two.
    values = [outcome for row in rows for outcome in row[2:]]
    return {"games": len(values), "wins": values.count(1), "draws": values.count(0), "losses": values.count(-1),
            "score": .5 + sum(values) / (2 * len(values))}


def code_rows(rows):
    return "".join({1: "w", 0: "d", -1: "l"}[v] for row in rows for v in row[2:])


def arm_summaries(rows):
    return {arm: summary([row for pair in range(PAIRS) for row in rows[model_name(pair, arm)]]) for arm in ARMS}


def fixed_board_trial(task):
    model, reference, seeds = task
    return [("demo", s, play("demo", s, model, reference, 1)) for s in seeds]


def evaluate(output, pool):
    models = production()
    frozen = read_frozen(output)
    pairs = {name: (model, models["reference"]) for name, model in frozen.items()}
    rows, _ = tournament(pool, pairs, TEST_MAPS, 151_000_000, SEEDS_PER_TEST_MAP)
    primary = effect(fixture_tensor(rows))

    familiar = {}
    for pair in range(PAIRS):
        subset = {model_name(pair, arm): pairs[model_name(pair, arm)] for arm in ARMS}
        group, _ = tournament(pool, subset, layout_bank(pair)[:3], 161_000_000 + 100_000 * pair, 32)
        familiar.update(group)
    demo = defaultdict(list)
    jobs, labels = [], []
    for name, weights in frozen.items():
        for start in range(0, 128, 16):
            jobs.append((weights, models["reference"], range(171_000_000 + start, 171_000_000 + start + 16)))
            labels.append(name)
    for name, result in zip(labels, run_tasks(pool, fixed_board_trial, jobs)):
        demo[name].extend(result)
    report = {"checkpoint_sha256": digest(output / "checkpoints.json"), "protocol_sha256": digest(PROTOCOL),
              "evaluation_runtime_sha256": runtime(),
              "test_layouts": list(TEST_MAPS), "games_per_policy": len(TEST_MAPS) * SEEDS_PER_TEST_MAP * 2,
              "primary": primary, "reserved_by_arm": arm_summaries(rows), "familiar_by_arm": arm_summaries(familiar),
              "demo_by_arm": arm_summaries(demo), "replica_detail": {name: {
                  "reserved": summary(rows[name]), "familiar": summary(familiar[name]), "demo": summary(demo[name])
              } for name in pairs},
              "raw_outcome_order": "Within each named model, layout order then match seed then trained model side 0, 1; demo is side 1 only. Lowercase w/d/l from trained model's perspective.",
              "raw_outcomes": {label: {k: code_rows(v) for k, v in data.items()}
                               for label, data in (("reserved", rows), ("familiar", familiar), ("demo", demo))}}
    save(output / "evaluation.json", report)
    print(json.dumps({k: report[k] for k in ("reserved_by_arm", "familiar_by_arm", "demo_by_arm")}, indent=2))
    print("Broad minus narrow", primary["broad_minus_narrow"], primary["ci95"], primary["criterion"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "evaluate", "run"))
    parser.add_argument("--output", type=Path, default=HERE / "arena-variety-results")
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    def run(pool):
        if args.stage in ("fit", "run"):
            fit(args.output, pool)
        if args.stage in ("evaluate", "run"):
            evaluate(args.output, pool)
    if args.workers == 1:
        run(None)
    else:
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            run(pool)


if __name__ == "__main__":
    main()
