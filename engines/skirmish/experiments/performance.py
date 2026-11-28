"""Measure matched v5 battles through the simulator, spectator and public learner interfaces."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
import math
import multiprocessing
import os
from pathlib import Path
import platform
from random import Random
import statistics
from time import perf_counter

from demo import Match
from engine import Game
from gym_env import GangEnv
from policy import choose, sumprod
from policy_packs import load_policies, policy_path


MODELS = load_policies(rules_version=5)
ARENAS = ("demo", "foundry", "workshop-v1-402910", "workshop-v1-402911")


def fixtures(count, base):
    # Balanced blocks of 16: four arenas, two checkpoints, and both seats.
    return [
        (ARENAS[i % 4], base + i, ("rookie", "veteran")[(i // 4) % 2], (i // 8) % 2)
        for i in range(count)
    ]


def encode(value):
    return json.dumps(
        value, separators=(",", ":"), sort_keys=True, allow_nan=False
    ).encode()


def retained(events, trace):
    if trace is not None:
        for event in events:
            trace.update(encode(event))
            trace.update(b"\n")


def native(fixture, audit=False):
    arena, seed, opponent, seat = fixture
    game = Game(arena, seed, rules_version=5)
    rngs = [Random(seed * 8 + 1 + s) for s in (0, 1)]
    models = [MODELS["reference" if s == seat else opponent] for s in (0, 1)]
    total = learner = 0
    trace = sha256() if audit else None
    while not game.done:
        side = game.turn
        action = choose(game, models[side], rngs[side])
        event = game.step(action)
        if audit:
            retained((event,), trace)
        learner += side == seat
        total += 1
    return game.winner, total, learner, trace.hexdigest() if trace else None


def spectator(fixture, audit=False):
    arena, seed, opponent, seat = fixture
    match = Match(
        opponent, seed, MODELS, arena=arena, reference_side=seat, rules_version=5
    )
    learner = 0
    trace = sha256() if audit else None
    while not match.game.done:
        learner += match.game.turn == seat
        frame = match.advance(None)
        if audit:
            retained((frame["event"],), trace)
    return (
        match.game.winner,
        len(match.history),
        learner,
        trace.hexdigest() if trace else None,
    )


@lru_cache(maxsize=32)
def learner_env(mode, arena, opponent, seat):
    options = dict(
        arena=arena,
        opponent=opponent,
        side=seat,
        rules_version=5,
        opponent_weights=MODELS[opponent],
    )
    if mode == "gymnasium":
        import gymnasium as gym

        return gym.make("gymnasium_env:Underhive/StandOff-v0", **options)
    return GangEnv(**options)


def slot(obs, size, rng, use_numpy):
    if size == 1:
        return 0
    features = obs["features"][:size]
    if use_numpy:
        # Float32 Gym observations, float64 checkpoint + batched dot, then the same inverse CDF.
        scores = (features @ numpy_weights()).tolist()
    else:
        scores = [sumprod(row, MODELS["reference"]) for row in features]
    peak = max(scores)
    weights = [math.exp(s - peak) for s in scores]
    threshold = rng.random() * sum(weights)
    for i, w in enumerate(weights):
        threshold -= w
        if threshold < 0:
            return i
    return size - 1


@lru_cache(maxsize=1)
def numpy_weights():
    import numpy as np

    return np.asarray(MODELS["reference"], dtype=np.float64)


def learner_run(mode, fixture, audit=False):
    arena, seed, opponent, seat = fixture
    env = learner_env(mode, arena, opponent, seat)
    obs, info = env.reset(seed=seed)
    trace = sha256() if audit else None
    total = len(info["events"])
    steps = 0
    if audit:
        retained(info["events"], trace)
    rng = Random(seed * 8 + 1 + seat)
    while True:
        i = slot(obs, len(info["actions"]), rng, mode == "gymnasium")
        obs, _, terminal, cut, info = env.step(i)
        steps += 1
        total += len(info["events"])
        if audit:
            retained(info["events"], trace)
        if cut:
            raise ValueError("Unexpected training cutoff")
        if terminal:
            return (
                info.get("winner"),
                total,
                steps,
                trace.hexdigest() if trace else None,
            )


def run(mode, schedule, audit=False):
    if mode in ("native", "spectator"):
        runner = native if mode == "native" else spectator
        return [runner(f, audit) for f in schedule]
    return [learner_run(mode, f, audit) for f in schedule]


def metadata():
    affinity = (
        len(os.sched_getaffinity(0))
        if hasattr(os, "sched_getaffinity")
        else os.cpu_count()
    )
    result = {
        "architecture": platform.machine(),
        "os": platform.system(),
        "python": platform.python_version(),
        "logical_cpus_visible": os.cpu_count(),
        "affinity_logical_cpus": affinity,
        "worker_cap": 3,
        "numeric_threads_requested": os.environ.get("OPENBLAS_NUM_THREADS"),
    }
    if platform.system() == "Linux":
        cpuinfo = Path("/proc/cpuinfo").read_text().split("\n\n")[0].splitlines()
        fields = {
            k.strip(): v.strip()
            for line in cpuinfo
            if ":" in line
            for k, v in [line.split(":", 1)]
        }
        for key in ("model name", "siblings", "cpu cores"):
            if key in fields:
                result[key] = fields[key]
        # Include ancestor restrictions. Do not publish cgroup names or host identifiers.
        root = Path("/sys/fs/cgroup")
        for line in Path("/proc/self/cgroup").read_text().splitlines():
            if line.startswith("0::"):
                node = root / line[3:].lstrip("/")
                quotas, pids = [], []
                for parent in (node, *node.parents):
                    if root not in (parent, *parent.parents):
                        break
                    for file in ["cpu.max", "pids.max"]:
                        path = parent / file
                        if path.exists():
                            values = path.read_text().split()
                            if values[0] != "max":
                                if file == "cpu.max":
                                    quotas.append(int(values[0]) / int(values[1]))
                                else:
                                    pids.append(int(values[0]))
                result.update(
                    cgroup_cpu_quota=min(quotas) if quotas else "unlimited",
                    cgroup_pid_limit=min(pids) if pids else "unlimited",
                )
    return result


def measure(runner, expected, output):
    start = perf_counter()
    result = runner()
    elapsed = perf_counter() - start
    if result != expected:
        raise ValueError(
            "Timed schedule disagrees with the preflight outcomes or decision counts"
        )
    output.append(elapsed)


def summarize(times, count, total, steps, learner=False):
    median = statistics.median(times)
    result = {
        "seconds": times,
        "median_seconds": median,
        "games_per_second": count / median,
        "engine_decisions_per_second": total / median,
    }
    if learner:
        result["learner_steps_per_second"] = steps / median
    return result


def benchmark(count, repeats, include_gym):
    if count % 16 or count <= 0 or repeats < 3:
        raise ValueError(
            "Use a positive multiple of 16 fixtures and at least three repetitions"
        )
    modes = ["native", "spectator", "gang"] + (["gymnasium"] if include_gym else [])
    schedule = fixtures(count, 402_000_000)
    warmup = fixtures(32, 403_000_000)
    checked = run("native", schedule, True)
    expected = [(*r[:3], None) for r in checked]
    for mode in modes[1:]:
        if run(mode, schedule, True) != checked:
            raise ValueError(
                f"{mode} failed the full ordered event-stream parity check"
            )
    total = sum(row[1] for row in checked)
    steps = sum(row[2] for row in checked)
    meta = metadata()
    if include_gym:
        import gymnasium
        import numpy

        meta.update(gymnasium=gymnasium.__version__, numpy=numpy.__version__)
    result = {
        "environment": meta,
        "policy_sha256": sha256(policy_path(5).read_bytes()).hexdigest(),
        "games_per_schedule": count,
        "warmup_games": len(warmup),
        "repeats": repeats,
        "engine_decisions": total,
        "reference_steps": steps,
        "outcomes_reference": dict(
            Counter(
                "D" if row[0] is None else "W" if row[0] == f[3] else "L"
                for f, row in zip(schedule, checked)
            )
        ),
        "event_streams_sha256": sha256(
            encode(list(zip(schedule, checked)))
        ).hexdigest(),
        "timings": {},
    }
    times = {m: [] for m in modes}
    for m in modes:
        run(m, warmup)
    for rep in range(repeats):
        for m in modes[rep % len(modes) :] + modes[: rep % len(modes)]:
            measure(lambda: run(m, schedule), expected, times[m])
    for m in modes:
        result["timings"][m] = summarize(
            times[m], count, total, steps, m in ("gymnasium", "gang")
        )
    for workers in (2, 3):
        with ProcessPoolExecutor(
            max_workers=workers, mp_context=multiprocessing.get_context("spawn")
        ) as pool:
            list(pool.map(native, warmup, chunksize=2))
            samples = []
            for _ in range(repeats):
                measure(
                    lambda: list(pool.map(native, schedule, chunksize=8)),
                    expected,
                    samples,
                )
            result["timings"][f"native_{workers}_workers"] = summarize(
                samples, count, total, steps
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=256)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--gymnasium", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = benchmark(args.games, args.repeats, args.gymnasium)
    args.output.write_text(json.dumps(data, indent=2) + "\n")
