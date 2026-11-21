"""Replay a sample of frozen outcomes using only the registered Gymnasium observation for decisions."""
import argparse
import json
from math import exp, sumprod
from pathlib import Path
from random import Random

import gymnasium as gym
import numpy as np


def slot(weights, obs, rng):
    legal = np.flatnonzero(obs["action_mask"]).tolist()
    if len(legal) == 1:
        return legal[0]
    scores = [sumprod(weights, obs["features"][i].tolist()) for i in legal]
    high = max(scores)
    mass = [exp(score - high) for score in scores]
    threshold = rng.random() * sum(mass)
    for index, probability_weight in zip(legal, mass, strict=True):
        threshold -= probability_weight
        if threshold < 0:
            return index
    return legal[-1]


def verify(output):
    training = json.loads((output / "training.json").read_text())
    outcomes = json.loads((output / "evaluation.json").read_text())["outcomes"]
    games = decisions = 0
    for run in training["runs"]:
        for name, first_seed, last_offset in (
            ("workshop-v2-14773000", 2_836_000_000, 11),
            ("workshop-v2-14773039", 2_836_003_900, 11),
            ("demo", 2_837_000_000, 63),
        ):
            expected = outcomes[str(run["pair"])][run["arm"]][name]
            for side in (0, 1):
                with gym.make("gymnasium_env:Underhive/StandOff-v0", arena=name, opponent="reference",
                              rules_version=5, side=side) as env:
                    for offset in (0, last_offset):
                        seed = first_seed + offset
                        rng = Random(seed * 8 + 1 + side)
                        obs, _ = env.reset(seed=seed)
                        while True:
                            obs, reward, done, truncated, _ = env.step(slot(run["final"], obs, rng))
                            decisions += 1
                            if truncated:
                                raise AssertionError("Unexpected training cutoff")
                            if done:
                                break
                        result = {1: "W", 0: "D", -1: "L"}[reward]
                        if result != expected[2 * offset + side]:
                            raise AssertionError((run["seed"], run["arm"], name, seed, side, result))
                        games += 1
    return dict(registry="gymnasium_env:Underhive/StandOff-v0", public_dtype="float32",
                games_checked=games, learner_decisions_checked=decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results"))
    args = parser.parse_args()
    print(json.dumps(verify(args.output)))
