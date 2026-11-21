"""A standalone NumPy learner consuming only the public Gymnasium API."""

import os

import argparse
import atexit
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import hashlib
import json
import multiprocessing
from pathlib import Path

# Bound nested numeric-library parallelism before importing NumPy in each worker.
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

from .actor import MaskedActor, load_actor  # noqa: E402


HERE = Path(__file__).resolve().parent
ENV_ID = "gymnasium_env:Underhive/StandOff-v0"
REPLICAS = (516101, 516103, 516107)
UPDATES, BATCH = 48, 64
EVAL_MAPS = 16
FIRST_EVAL_LAYOUT = 720000
EVAL_SEEDS = 12
ENVS = {}


def check_training_layouts(layouts):
    if (not isinstance(layouts, (list, tuple)) or not layouts or
            any(type(seed) is not int or not 0 <= seed < 2**32 for seed in layouts)):
        raise ValueError("Supply workshop-v1 training layout seeds from 0 to 4294967295")
    if len(set(layouts)) != len(layouts):
        raise ValueError("Training layout seeds must be unique")
    if any(FIRST_EVAL_LAYOUT <= seed < FIRST_EVAL_LAYOUT + EVAL_MAPS for seed in layouts):
        raise ValueError("Training layouts overlap the held-out evaluation layout IDs")


def environment(layout, side, opponent):
    key = (layout, side, opponent)
    if key not in ENVS:
        ENVS[key] = gym.make(
            ENV_ID, rules_version=5, arena=f"workshop-v1-{layout}", side=side, opponent=opponent
        )
    return ENVS[key]


@atexit.register
def close_envs():
    for env in ENVS.values():
        env.close()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f"Choose a new output directory; {path.name} contains different results")
        return
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(payload)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def episode(actor, layout, seed, side, opponent, eligibility=None):
    env = environment(layout, side, opponent)
    observation, _ = env.reset(seed=seed)
    rng = np.random.default_rng(seed * 8 + 1 + side)
    counts = Counter()
    game_return = 0.0
    while True:
        mask = np.asarray(observation["action_mask"])
        legal = int(mask.sum())
        counts["learner_decisions"] += 1
        counts["forced_decisions"] += legal == 1
        counts["discretionary_decisions"] += legal > 1
        counts["decisions_with_padding_masked_out"] += legal < mask.size
        slot = actor.draw(observation, rng, eligibility)
        if not mask[slot] or not env.action_space.contains(slot):
            raise RuntimeError("Masked actor selected an invalid slot")
        counts["invalid_actions"] += 0
        observation, reward, terminated, truncated, _ = env.step(slot)
        game_return += reward
        if truncated:
            raise RuntimeError("Unexpected external truncation in a complete-game protocol")
        if terminated:
            counts["external_truncations"] += 0
            counts["complete_games"] += 1
            if game_return not in (-1, 0, 1):
                raise ValueError("Unexpected terminal return")
            return int(game_return), counts


def batch_gradient(job):
    params, assignments = job
    actor = MaskedActor(params)
    total = [np.zeros_like(a) for a in params]
    outcomes = []
    counters = Counter()
    for layout, seed, side, opponent, baseline in assignments:
        grad = [np.zeros_like(a) for a in params]
        reward, events = episode(actor, layout, seed, side, opponent, grad)
        for t, g in zip(total, grad):
            t += (reward - baseline) * g
        outcomes.append((opponent, side, reward))
        counters.update(events)
    return total, outcomes, counters


class Learner:
    def __init__(self, seed):
        self.actor = MaskedActor.initialize(seed)
        self.initial = self.actor.export()
        self.m = [np.zeros_like(a) for a in self.actor.params]
        self.v = [np.zeros_like(a) for a in self.actor.params]
        self.baseline = {}
        self.rng = np.random.default_rng(seed + 1)
        self.trace = []

    def assignments(self, replica, update, training_layouts=None):
        if training_layouts is None:
            layouts = np.array([710000 + 3 * replica + (i + update) % 3 for i in range(BATCH)])
        else:
            start = (update - 1) * BATCH
            layouts = np.array([training_layouts[(start + i) % len(training_layouts)] for i in range(BATCH)])
        self.rng.shuffle(layouts)
        batches = []
        for i, layout in enumerate(layouts):
            side = i % 2
            opponent = ("rookie", "reference")[(i // 2 + update) % 2]
            seed = 301_000_000 + replica * 1_000_000 + (update - 1) * BATCH + i
            batches.append((int(layout), seed, side, opponent, self.baseline.get((opponent, side), 0.0)))
        return [(self.actor.params, batches[i : i + 8]) for i in range(0, BATCH, 8)]

    def update(self, iteration, gradients, rollouts):
        g = [sum(column) / len(rollouts) for column in zip(*gradients)]
        norm = sum(np.sum(x * x) for x in g) ** 0.5
        scale = min(1.0, 2 / max(norm, 1e-12))
        rate = 0.008 + (0.003 - 0.008) * (iteration - 1) / (UPDATES - 1)
        for i, (grad, parameter) in enumerate(zip(g, self.actor.params)):
            grad *= scale
            self.m[i] = 0.9 * self.m[i] + 0.1 * grad
            self.v[i] = 0.99 * self.v[i] + 0.01 * grad**2
            m = self.m[i] / (1 - 0.9**iteration)
            v = self.v[i] / (1 - 0.99**iteration)
            parameter += rate * m / (np.sqrt(v) + 1e-8)
        groups = defaultdict(list)
        for opponent, side, r in rollouts:
            groups[opponent, side].append(r)
        for group, values in groups.items():
            self.baseline[group] = 0.9 * self.baseline.get(group, 0.0) + 0.1 * float(np.mean(values))
        self.trace.append(
            {
                "update": iteration,
                "mean_terminal_reward": float(np.mean([x[2] for x in rollouts])),
                "gradient_norm_before_clip": float(norm),
            }
        )


def jobs(pool, fn, inputs):
    return map(fn, inputs) if pool is None else pool.map(fn, inputs)


def fit(out, pool, replicas=REPLICAS, training_layouts=None):
    if training_layouts is not None:
        check_training_layouts(training_layouts)
        training_layouts = list(training_layouts)
        if out.resolve() == (HERE / "results").resolve():
            raise ValueError("Choose a separate output directory for custom training layouts")
    fit_path = out / "fit.json"
    if fit_path.exists():
        previous = json.loads(fit_path.read_text())
        if previous.get("replica_seeds") != list(replicas):
            raise ValueError("Choose a new output directory for a different set of replica seeds")
        if "training_layouts" in previous:
            check_training_layouts(previous["training_layouts"])
        if previous.get("training_layouts") != training_layouts:
            raise ValueError("Choose a new output directory for a different training layout schedule")
    elif any((out / name).exists() for name in ("actors.json", "evaluation.json")):
        raise ValueError("Choose a new output directory or restore the matching fit.json")
    runs = [Learner(seed) for seed in replicas]
    all_counts = Counter()
    for update in range(1, UPDATES + 1):
        batches, owners = [], []
        for i, run in enumerate(runs):
            run_jobs = run.assignments(i, update, training_layouts)
            batches.extend(run_jobs)
            owners.extend([i] * len(run_jobs))
        gradients = [[] for _ in runs]
        rollouts = [[] for _ in runs]
        for owner, (grad, outcomes, counts) in zip(owners, jobs(pool, batch_gradient, batches)):
            gradients[owner].append(grad)
            rollouts[owner].extend(outcomes)
            all_counts.update(counts)
        for i, run in enumerate(runs):
            run.update(update, gradients[i], rollouts[i])
        if update % 8 == 0:
            print(f"Gymnasium fit update {update}/{UPDATES} (replicas: {len(replicas)})", flush=True)
    save(
        out / "fit.json",
        {
            "environment": ENV_ID,
            "rules_version": 5,
            "gymnasium_version": gym.__version__,
            "numpy_version": np.__version__,
            "protocol_sha256": sha(HERE / "protocol.rst"),
            "training_counts": dict(all_counts),
            "replica_seeds": replicas,
            **({"training_layouts": training_layouts} if training_layouts is not None else {}),
            "trace": {seed: run.trace for seed, run in zip(replicas, runs)},
        },
    )
    save(
        out / "actors.json",
        {
            "format": 1,
            "rules_version": 5,
            "input_features": 32,
            "hidden_units": 16,
            "registered_environment": ENV_ID,
            "fit_sha256": sha(out / "fit.json"),
            "actors": {
                s: {"initial": r.initial, "trained": r.actor.export()} for s, r in zip(replicas, runs)
            },
        },
    )
    print("Frozen external actors:", sha(out / "actors.json"), flush=True)


def eval_group(task):
    params, layout, seed_base, opponent = task
    actor = MaskedActor(params)
    records = []
    metrics = Counter()
    for seed in range(seed_base, seed_base + EVAL_SEEDS):
        sides = []
        for side in (0, 1):
            reward, counts = episode(actor, layout, seed, side, opponent)
            sides.append(reward)
            metrics.update(counts)
        records.append(sides)
    return records, metrics


def summary(t):
    a = np.asarray(t)
    return {
        "games": int(a.size),
        "wins": int((a == 1).sum()),
        "draws": int((a == 0).sum()),
        "losses": int((a == -1).sum()),
        "score": float(0.5 + a.mean() / 2),
    }


def paired_effect(delta):
    rng = np.random.default_rng(516007)
    reps, nmaps, nseeds = delta.shape
    draws = []
    for _ in range(4000):
        selected_reps = rng.integers(reps, size=reps)
        maps = rng.integers(nmaps, size=nmaps)
        seeds = rng.integers(nseeds, size=(nmaps, nseeds))
        sampled = delta[selected_reps[:, None, None], maps[None, :, None], seeds[None, :, :]]
        draws.append(float(sampled.mean()))
    draws.sort()
    return {
        "gain": float(delta.mean()),
        "ci95": [draws[99], draws[3899]],
        "per_replica": delta.mean(axis=(1, 2)).tolist(),
        "per_layout": delta.mean(axis=(0, 2)).tolist(),
    }


def evaluate(out, pool):
    doc = json.loads((out / "actors.json").read_text())
    fit_record = json.loads((out / "fit.json").read_text())
    if doc["fit_sha256"] != sha(out / "fit.json") or fit_record["protocol_sha256"] != sha(HERE / "protocol.rst"):
        raise ValueError("Checkpoint, protocol and fit provenance differ")
    replicas = fit_record.get("replica_seeds")
    if (not isinstance(replicas, list) or not replicas or
            any(type(seed) is not int or not 0 <= seed < 2**53 for seed in replicas) or
            len(set(replicas)) != len(replicas) or set(map(str, replicas)) != set(doc["actors"])):
        raise ValueError("Recorded replica seeds must be unique, valid, and match the actor pack")
    if tuple(replicas) != REPLICAS and len(replicas) != 1:
        raise ValueError("Expected the registered replica cohort or a single custom replica")
    training_layouts = fit_record.get("training_layouts")
    if "training_layouts" in fit_record:
        check_training_layouts(training_layouts)
    registered = tuple(replicas) == REPLICAS and training_layouts is None
    tasks, keys = [], []
    for opp in ("reference", "veteran"):
        for ri, seed in enumerate(replicas):
            for si, stage in enumerate(("initial", "trained")):
                model = load_actor(out / "actors.json", seed, stage)
                for i in range(EVAL_MAPS):
                    tasks.append((model.params, FIRST_EVAL_LAYOUT + i, 311_000_000 + 1000 * i, opp))
                    keys.append((opp, ri, si, i))
    outcomes = {
        opp: np.zeros((len(replicas), 2, EVAL_MAPS, EVAL_SEEDS, 2), dtype=np.int8)
        for opp in ("reference", "veteran")
    }
    counts = defaultdict(Counter)
    for (opp, ri, si, i), (records, tallies) in zip(keys, jobs(pool, eval_group, tasks)):
        outcomes[opp][ri, si, i] = records
        counts[(opp, si)].update(tallies)
    report = {
        "checkpoint_sha256": sha(out / "actors.json"),
        "rules_version": 5,
        "layouts": [FIRST_EVAL_LAYOUT + i for i in range(EVAL_MAPS)],
        "match_seed_base": 311000000,
        "stride_per_layout": 1000,
        "pairs_per_layout": EVAL_SEEDS,
        "replica_seeds": replicas,
        "raw_order": "Within each replica/stage string: layout then match seed then learner side 0,1. w,d,l from learner perspective.",
        "metrics": {},
    }
    for opp, tensor in outcomes.items():
        change = (tensor[:, 1].astype(float) - tensor[:, 0].astype(float)).mean(axis=-1) / 2
        report["metrics"][opp] = {"trained_minus_initial": paired_effect(change)}
        for si, stage in enumerate(("initial", "trained")):
            subset = tensor[:, si]
            report["metrics"][opp][stage] = {
                **summary(subset),
                "interaction_counts": counts[opp, si],
                "per_replica": [summary(row) for row in subset],
                "coded_outcomes": [
                    "".join({1: "w", 0: "d", -1: "l"}[int(x)] for x in row.flat) for row in subset
                ],
            }
    effect = report["metrics"]["reference"]["trained_minus_initial"]
    if registered:
        report["primary_passed"] = effect["gain"] >= 0.10 and effect["ci95"][0] > 0
    elif training_layouts is not None:
        report["training_layouts"] = training_layouts
        scope = ("conditions on this fixed trained/initial replica pair and resamples"
                 if len(replicas) == 1 else "resamples the three trained/initial replica pairs and")
        report["uncertainty_scope"] = (f"The paired 95% interval {scope} evaluation layout IDs and match seeds, "
                                       "keeping both seats. Workshop-v1 evaluation layout IDs are held out. "
                                       "Board geometry may recur across distinct IDs.")
    else:
        report["uncertainty_scope"] = ("The paired 95% interval conditions on this fixed trained/initial replica "
                                       "pair and resamples held-out layouts and match seeds, keeping both seats.")
    save(out / "evaluation.json", report)
    for opp, stats in report["metrics"].items():
        print(opp, stats["trained_minus_initial"], flush=True)
    if registered:
        print("Primary passed:", report["primary_passed"])
    else:
        print(report["uncertainty_scope"])


@contextmanager
def output_run(out):
    """Give one fit/evaluation command exclusive use of this result directory."""
    out.mkdir(parents=True, exist_ok=True)
    marker = out / ".gym-run.lock"
    try:
        owner = marker.open("x")
    except FileExistsError:
        raise ValueError(f"Output directory already in use: {out}. Check the process ID in {marker.name}; "
                         "remove the marker only if that process has stopped.") from None
    try:
        with owner:
            owner.write(f"{os.getpid()}\n")
        yield
    finally:
        marker.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "evaluate", "run"))
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--replica-seed", type=int, action="append", metavar="N",
                        help="fit or run one team with this initialization seed (default: registered three replicas)")
    parser.add_argument("--training-layout", type=int, action="append", metavar="SEED",
                        help="fit or run on this workshop-v1 layout; repeat to cycle through an ordered bank "
                             "(default: registered layout schedule)")
    args = parser.parse_args(argv)
    replicas = REPLICAS
    if args.replica_seed is not None:
        if args.stage == "evaluate":
            parser.error("evaluate reads the replica seeds from fit.json")
        if len(args.replica_seed) != 1 or not 0 <= args.replica_seed[0] < 2**53:
            parser.error("Specify one --replica-seed between 0 and 9007199254740991")
        if args.output.resolve() == (HERE / "results").resolve():
            parser.error("Choose a separate --output directory for a custom replica")
        replicas = tuple(args.replica_seed)
    if args.training_layout is not None:
        if args.stage == "evaluate":
            parser.error("evaluate reads training layouts from fit.json")
        try:
            check_training_layouts(args.training_layout)
        except ValueError as exc:
            parser.error(str(exc))
        if args.output.resolve() == (HERE / "results").resolve():
            parser.error("Choose a separate --output directory for custom training layouts")

    def run(pool):
        if args.stage in ("fit", "run"):
            fit(args.output, pool, replicas, args.training_layout)
        if args.stage in ("evaluate", "run"):
            evaluate(args.output, pool)

    with output_run(args.output):
        if args.workers == 1:
            run(None)
        else:
            with ProcessPoolExecutor(
                max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")
            ) as p:
                run(p)


if __name__ == "__main__":
    try:
        main()
    except ValueError as problem:
        raise SystemExit(str(problem)) from None
