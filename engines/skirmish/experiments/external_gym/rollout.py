"""Run a saved external actor in Gymnasium or inspect its distribution on an exported observation."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from .actor import load_actor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--checkpoint", type=Path, default=Path(__file__).with_name("results") / "actors.json"
    )
    parser.add_argument("--replica", type=int, default=516101)
    parser.add_argument("--stage", choices=("initial", "trained"), default="trained")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--seed", type=int, default=4321)
    parser.add_argument("--side", type=int, choices=(0, 1), default=0)
    parser.add_argument("--arena", default="demo")
    parser.add_argument("--opponent", default="reference")
    parser.add_argument(
        "--observation", type=Path, help="Inspect raw features and action_mask JSON; requires only NumPy"
    )
    parser.add_argument(
        "--export-opening", type=Path, help="Write the opening Gymnasium observation as portable JSON"
    )
    args = parser.parse_args()
    actor = load_actor(args.checkpoint, args.replica, args.stage, expected_sha256=args.expected_sha256)
    rng = np.random.default_rng(args.seed * 8 + 1 + args.side)
    identity = {
        "checkpoint_sha256": hashlib.sha256(args.checkpoint.read_bytes()).hexdigest(),
        "replica": args.replica,
        "stage": args.stage,
    }
    if args.observation:
        if args.export_opening:
            parser.error("--export-opening applies to a live rollout")
        obs = json.loads(args.observation.read_text())
        print(
            json.dumps(
                {**identity, "slot": actor.draw(obs, rng), "probabilities": actor.probabilities(obs).tolist()}
            )
        )
        return
    import gymnasium as gym

    with gym.make(
        "gymnasium_env:Underhive/StandOff-v0",
        rules_version=5,
        opponent=args.opponent,
        arena=args.arena,
        side=args.side,
    ) as env:
        obs, _ = env.reset(seed=args.seed)
        if args.export_opening:
            args.export_opening.write_text(json.dumps({k: v.tolist() for k, v in obs.items()}) + "\n")
        decisions = 0
        reward_sum = 0
        while True:
            slot = actor.draw(obs, rng)
            obs, reward, terminated, truncated, _ = env.step(slot)
            decisions += 1
            reward_sum += reward
            if terminated or truncated:
                break
    print(
        json.dumps(
            {
                **identity,
                "seed": args.seed,
                "arena": args.arena,
                "side": args.side,
                "opponent": args.opponent,
                "learner_decisions": decisions,
                "episode_return": reward_sum,
                "terminated": terminated,
                "truncated": truncated,
            }
        )
    )


if __name__ == "__main__":
    main()
