"""Train matched fresh v5 learners against a current self-copy or a fixed initial copy."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import multiprocessing
from pathlib import Path
from random import Random

from engine import Game, feature_names
from experiments.challenger import Replica, returns, sample_gradient
from policy import choose
from train import save

HERE = Path(__file__).resolve().parent
PROTOCOL_SHA = "485bf9d4454845c067156581f0c59cd4dad262659c530a2d7fb323f4a31029e8"
SEEDS = (731101, 731103, 731107, 731109, 731113, 731117)
ARMS = ("selfplay", "fixed")
CHECKPOINTS = (0, 8, 16, 32, 48, 64)
STATES = ("initial", "selfplay", "fixed")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_design():
    if sha(HERE / "protocol.rst") != PROTOCOL_SHA:
        raise ValueError("Training protocol differs from the frozen study design")


def executor(workers):
    methods = multiprocessing.get_all_start_methods()
    ctx = multiprocessing.get_context("fork" if "fork" in methods else "spawn")
    return ProcessPoolExecutor(workers, mp_context=ctx)


def map_name(n):
    return f"workshop-v2-{n}"


def train_one(job):
    index, condition = job
    init = Random(SEEDS[index])
    initial = [init.gauss(0, 0.05) for _ in feature_names(5)]
    schedule = Random(732101 + index)
    run = Replica(initial.copy(), schedule, [initial.copy()])
    arenas = [map_name(1080100 + 3 * index + i) for i in range(3)]
    for epoch in range(1, 65):
        opponent = run.weights if condition == "selfplay" else initial
        assignments = [(arena, seat) for arena in arenas for seat in (0, 1) for _ in range(16)]
        schedule.shuffle(assignments)
        gradient = [0.0] * len(initial)
        outcomes = []
        focal_steps = opponent_steps = 0
        for j, (arena, side) in enumerate(assignments):
            seed = 521_000_000 + 1_000_000 * index + 96 * (epoch - 1) + j
            game = Game(arena, seed, rules_version=5)
            streams = (Random(seed * 8 + 1), Random(seed * 8 + 2))
            eligible = [0.0] * len(initial)
            while not game.done:
                if game.turn == side:
                    action = sample_gradient(game, run.weights, streams[side], eligible)
                    focal_steps += 1
                else:
                    action = choose(game, opponent, streams[1 - side])
                    opponent_steps += 1
                game.step(action)
            reward = returns(game, side)
            advantage = reward - run.baseline.get(("opponent", side), 0.0)
            for k, component in enumerate(eligible):
                gradient[k] += advantage * component
            outcomes.append(("opponent", side, reward))
        run.update(epoch, [gradient], outcomes)
        run.trace[-1].update(
            {
                "focal_decisions": focal_steps,
                "opponent_decisions": opponent_steps,
                "wins": sum(r == 1 for _, _, r in outcomes),
                "draws": sum(r == 0 for _, _, r in outcomes),
                "losses": sum(r == -1 for _, _, r in outcomes),
            }
        )
    first_update = hashlib.sha256(json.dumps(run.history[1], separators=(",", ":")).encode()).hexdigest()
    return {
        "seed": SEEDS[index],
        "condition": condition,
        "train_layouts": arenas,
        "trace": run.trace,
        "first_update_sha256": first_update,
        "weights": {str(e): run.history[e] for e in CHECKPOINTS},
    }


def fit(output, workers):
    checked_design()
    if (output / "training.json").exists():
        raise ValueError("Choose a new output directory for a clean fit")
    results = {str(seed): {} for seed in SEEDS}
    with executor(workers) as pool:
        for row in pool.map(train_one, [(i, arm) for i in range(len(SEEDS)) for arm in ARMS]):
            results[str(row["seed"])][row["condition"]] = row
            print(f"Finished pair seed {row['seed']} / {row['condition']}", flush=True)
    for arms in results.values():
        a, b = arms.values()
        if (
            a["weights"]["0"] != b["weights"]["0"]
            or a["first_update_sha256"] != b["first_update_sha256"]
            or a["trace"][0] != b["trace"][0]
        ):
            raise ValueError("Paired arms diverged before their opponents changed")
    save(
        output / "training.json",
        {
            "rules_version": 5,
            "features": feature_names(5),
            "protocol_sha256": PROTOCOL_SHA,
            "training_games": 64 * 96 * len(ARMS) * len(SEEDS),
            "replicas": results,
        },
    )
    print("Frozen training artifact", sha(output / "training.json"), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "results")
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    args = p.parse_args()
    fit(args.output, args.workers)
