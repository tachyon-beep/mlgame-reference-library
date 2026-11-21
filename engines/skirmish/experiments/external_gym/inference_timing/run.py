"""Benchmark three released single-decision paths on five recorded exhibition games."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory
from time import get_clock_info, perf_counter_ns, thread_time_ns
from zipfile import ZipFile

# Configure the numerical library before its first import in this standalone process.
THREAD_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS")
for var in THREAD_VARS:
    os.environ[var] = "1"

import gymnasium as gym
import numpy as np

ZIP_SHA = "ddf9784d56002162f2e85a00382bee66b4d35ee62d293455abe2aee54f448c6d"
PACK_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
MODEL_SHA = "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3"
# Chronological first complete five-scale projector cycle, before inspecting timings.
FIXTURES = [
    (216249992380840, 0, "scale_0", "8fb98e6241ca569686fcc7ced0235b4393f267b2200d6361fb21970986511dd8"),
    (28088854854744, 0, "scale_25", "702003852d72018c08fedbe48c4a0051a227951c39cdeb2e7b741bc0914fdb0c"),
    (68985817261236, 0, "scale_50", "f707a9dfb6efe5d7a9c522e8eaec8af77956a6074e599589d3a186514a2ca63a"),
    (64269450532251, 0, "scale_75", "9a1491cab5f720935c21f024834571e1ffd9b132a895a2a11db3a241518dc98c"),
    (202494607406293, 0, "scale_100", "4f7aaa6279b22543f73ec8aa3a079c0fc5c756175fcd82ad30753f475c9214ef"),
]
MODES = ("tensor_draw", "spectator_decision", "gym_interaction")


def env_for(replay):
    return gym.make("gymnasium_env:Underhive/StandOff-v0", rules_version=5, arena="demo",
                    side=replay["reference_side"], opponent=replay["opponent"])


def recorded_inputs(replay, actor):
    side, seed = replay["reference_side"], replay["seed"]
    rng = np.random.default_rng(seed * 8 + 1 + side)
    records = [r for r in replay["decisions"] if r["side"] == side]
    steps = []
    events = []
    with env_for(replay) as env:
        obs, info = env.reset(seed=seed)
        events.extend(info["events"])
        for i, r in enumerate(records):
            legal = len(r["legal"])
            assert info["actions"] == r["legal"] and list(np.flatnonzero(obs["action_mask"])) == list(range(legal))
            assert obs["features"].shape == (48, 32) and obs["features"].dtype == np.float32
            p = actor.probabilities(obs)
            np.testing.assert_allclose(p[:legal], [c["probability"] for c in r["choices"]], rtol=1e-12)
            assert not p[legal:].any()
            slot = actor.draw(obs, rng)
            assert r["legal"][slot] == r["action"]
            steps.append((obs, slot, legal))
            obs, reward, done, cut, info = env.step(slot)
            events.extend(info["events"])
            assert not cut and done == (i == len(records) - 1)
    assert events == [r["event"] for r in replay["decisions"]]
    assert reward == {side: 1, 1-side: -1, None: 0}[replay["decisions"][-1]["state"]["winner"]]
    return steps


def measure(samples, legal, fn, *args):
    wall0 = perf_counter_ns()
    cpu0 = thread_time_ns()
    val = fn(*args)
    cpu = thread_time_ns() - cpu0
    wall = perf_counter_ns() - wall0
    samples.append((legal, cpu, wall))
    return val


def run_mode(mode, fixtures, actor, network):
    from engine import Game

    samples = []
    for replay, inputs in fixtures:
        side, seed = replay["reference_side"], replay["seed"]
        rng = np.random.default_rng(seed * 8 + 1 + side)
        if mode == "tensor_draw":
            for obs, slot, legal in inputs:
                played = measure(samples, legal, actor.draw, obs, rng)
                assert played == slot
        elif mode == "spectator_decision":
            game = Game(arena="demo", seed=seed, rules_version=5)
            for record in replay["decisions"]:
                if game.turn == side:
                    act, _ = measure(samples, len(record["legal"]), network.decision, game, rng)
                    assert act == record["action"]
                game.step(record["action"])
        else:
            with env_for(replay) as env:
                obs, _ = env.reset(seed=seed)
                def interact(observation):
                    slot = actor.draw(observation, rng)
                    return slot, env.step(slot)

                for i, (_, expected, legal) in enumerate(inputs):
                    slot, (obs, _, done, cut, _) = measure(samples, legal, interact, obs)
                    assert slot == expected and not cut and done == (i + 1 == len(inputs))
    return samples


def quantiles(samples):
    reports = {}
    for name, rows in (("all", samples), ("forced", [s for s in samples if s[0] == 1]),
                       ("unforced", [s for s in samples if s[0] > 1])):
        if not rows:
            continue
        reports[name] = {column: (np.percentile([s[j] for s in rows], [50, 95]) / 1000).tolist()
                         for j, column in ((1, "thread_cpu_us"), (2, "wall_us"))}
    return reports


def host():
    blas = np.__config__.show("dicts")["Build Dependencies"]["blas"]
    cpu_name = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                    if line.startswith("model name"))
    return {"platform": platform.platform(), "cpu": cpu_name, "python": sys.version,
            "numpy": np.__version__, "gymnasium": gym.__version__, "blas": [blas["name"], blas["version"]],
            "affinity_logical_cpus": len(os.sched_getaffinity(0)), "linux_task_threads": len(list(Path("/proc/self/task").iterdir())),
            "numerical_thread_limits": {v: os.environ[v] for v in THREAD_VARS},
            "clock_resolution_ns": {c: get_clock_info(c).resolution*1e9 for c in ("thread_time", "perf_counter")}}


def benchmark(root):
    sys.path.insert(0, str(root))
    import demo
    from experiments.external_gym.actor import load_actor
    assert Path(demo.__file__).parent == root
    pack = root / "experiments/external_gym/results/actors.json"
    actor = load_actor(pack, 516101, "trained", expected_sha256=PACK_SHA)
    models, _ = demo.lineup_for(5, "scales", reference_checkpoint=pack, reference_key="516101:trained")
    network = models["reference"]
    assert network.descriptor()["parameters_sha256"] == MODEL_SHA
    fixtures = []
    inventory = []
    for seed, side, opponent, digest in FIXTURES:
        m = demo.Match(opponent, seed, models, reference_side=side, rules_version=5)
        while not m.game.done:
            m.advance(len(m.history))
        r = m.replay()
        payload = json.dumps(r, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(payload).hexdigest() == digest
        assert demo.verify_replay(r).done
        inputs = recorded_inputs(r, actor)
        fixtures.append((r, inputs))
        inventory.append({"seed": seed, "side": side, "opponent": opponent, "replay_sha256": digest,
                          "total_decisions": len(r["decisions"]), "player_decisions": len(inputs),
                          "legal_counts": dict(sorted(Counter(legal for _, _, legal in inputs).items()))})
    for mode in MODES:
        run_mode(mode, fixtures, actor, network)
    passes = []
    for i in range(7):
        order = MODES[i % 3:] + MODES[:i % 3]
        passes.append({mode: quantiles(run_mode(mode, fixtures, actor, network)) for mode in order})
    overhead = []
    def noop():
        pass
    for _ in range(10000):
        measure(overhead, 1, noop)
    return {"zip_sha256": ZIP_SHA, "model_sha256": MODEL_SHA, "pack_sha256": PACK_SHA,
            "host": host(), "fixtures": inventory, "passes": passes, "noop": quantiles(overhead)["all"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so verification executes")
    if args.output.exists():
        parser.error("Choose a new output file")
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != ZIP_SHA:
        parser.error("Expected the pinned Gym ZIP from release 9c9bff4")
    with TemporaryDirectory() as temp:
        with ZipFile(args.archive) as z:
            z.extractall(temp)
        result = benchmark(Path(temp) / "stand-off-demo")
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
