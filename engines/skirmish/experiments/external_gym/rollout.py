"""Run a saved external actor in Gymnasium or inspect its distribution on an exported observation."""

import argparse
import json
from pathlib import Path

import numpy as np

from . import parameter_digest
from .actor import load_actor


def fighter_label(fighter):
    # The v1 viewer uses the four fighter IDs in fixed deployment order.
    if type(fighter) is int and 0 <= fighter < 4:
        return ("A1", "A2", "B1", "B2")[fighter]
    return f"fighter {fighter}"


def action_label(action, nodes, recovery_dice=None):
    kind, target = action["kind"], action["target"]
    if kind in ("move", "crawl"):
        verb = f"{kind.capitalize()} to {nodes.get(target, f'node {target}')}"
    elif kind in ("shoot", "blind_fire"):
        verb = ("Shoot " if kind == "shoot" else "Blind fire at ") + fighter_label(target)
    elif kind == "recover":
        verb = "Recover alone" if target is None else f"Get assistance from {fighter_label(target)}"
    elif kind == "choose_injury":
        verb = f"Keep die {target + 1}"
        if recovery_dice is not None:
            if not isinstance(recovery_dice, list) or not 0 <= target < len(recovery_dice):
                raise ValueError("Missing die in recovery_dice")
            die = recovery_dice[target]
            verb += f" · rolled {die['roll']} ({die['status']})"
    else:
        verb = {"stand_up": "Stand up", "hold": "Hold position", "aim": "Aim", "reload": "Reload rifle"}[kind]
    return f"{fighter_label(action['fighter'])} · {verb}"


def describe_actions(observation, probabilities, slot, identity):
    if observation.get("format") != "underhive-observation-v1":
        raise ValueError("--show-actions requires a viewer decision observation with legal action labels")
    actions = observation.get("actions")
    mask = observation["action_mask"]
    if not isinstance(actions, list) or mask != [1] * len(actions) + [0] * (len(mask) - len(actions)):
        raise ValueError("Legal action list does not match the viewer observation mask")
    nodes = observation.get("node_labels", {})
    if not isinstance(nodes, dict):
        raise ValueError("Viewer node_labels must be an object")
    lines = [
        f"Decision {observation['decision']} · checkpoint {identity['replica']}:{identity['stage']}",
        f"Model SHA-256 {identity['model_sha256']}",
        f"Pack SHA-256 {identity['checkpoint_sha256']}",
        "Slot  Checkpoint probability  Legal action",
    ]
    for index, action in enumerate(actions):
        label = action_label(action, nodes, observation.get("recovery_dice"))
        mark = "  ← fresh checkpoint sample" if index == slot else ""
        lines.append(f"{index:>4}  {probabilities[index]:>22.3%}  {label}{mark}")
    lines.append("The pre-action observation does not include the recorded choice.")
    return "\n".join(lines)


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
    opponents = parser.add_mutually_exclusive_group()
    opponents.add_argument("--opponent", help="Named opponent (default: reference)")
    opponents.add_argument("--opponent-checkpoint", type=Path, help="Load the opposing team from a local pack")
    parser.add_argument("--opponent-key", help="Select a model from --opponent-checkpoint")
    parser.add_argument(
        "--observation", type=Path, help="Inspect raw features and action_mask JSON; requires only NumPy"
    )
    parser.add_argument("--show-actions", action="store_true",
                        help="With a viewer --observation, display legal actions and checkpoint probabilities")
    parser.add_argument(
        "--export-opening", type=Path, help="Write the opening Gymnasium observation as portable JSON"
    )
    args = parser.parse_args()
    if args.opponent_key is not None and args.opponent_checkpoint is None:
        parser.error("--opponent-key requires --opponent-checkpoint")
    if args.observation and args.opponent_checkpoint:
        parser.error("--opponent-checkpoint applies to a live rollout")
    if args.show_actions and not args.observation:
        parser.error("--show-actions requires --observation")
    actor = load_actor(args.checkpoint, args.replica, args.stage, expected_sha256=args.expected_sha256)
    rng = np.random.default_rng(args.seed * 8 + 1 + args.side)
    identity = {
        "checkpoint_sha256": actor.checkpoint_sha256,
        "model_sha256": parameter_digest(actor.export()),
        "replica": args.replica,
        "stage": args.stage,
    }
    if args.observation:
        if args.export_opening:
            parser.error("--export-opening applies to a live rollout")
        obs = json.loads(args.observation.read_text())
        slot = actor.draw(obs, rng)
        probabilities = actor.probabilities(obs).tolist()
        if args.show_actions:
            try:
                print(describe_actions(obs, probabilities, slot, identity))
            except (KeyError, TypeError, ValueError) as error:
                parser.error(str(error))
        else:
            print(json.dumps({**identity, "slot": slot, "probabilities": probabilities}))
        return
    import gymnasium as gym

    opponent = args.opponent
    if opponent is None and args.opponent_checkpoint is None:
        opponent = "reference"
    with gym.make(
        "gymnasium_env:Underhive/StandOff-v0",
        rules_version=5,
        opponent=opponent,
        opponent_checkpoint=args.opponent_checkpoint,
        opponent_key=args.opponent_key,
        arena=args.arena,
        side=args.side,
    ) as env:
        obs, info = env.reset(seed=args.seed)
        if args.export_opening:
            args.export_opening.write_text(json.dumps({k: v.tolist() for k, v in obs.items()}) + "\n")
        match_decisions = len(info["events"])
        reward_sum = 0
        while True:
            slot = actor.draw(obs, rng)
            obs, reward, terminated, truncated, info = env.step(slot)
            match_decisions += len(info["events"])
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
                "opponent": info["opponent"],
                **({"opponent_checkpoint": info["checkpoint"]} if "checkpoint" in info else {}),
                "learner_decisions": info["learner_decisions"],
                "match_decisions": match_decisions,
                "final_round": info["round"],
                "reason": info["reason"],
                "episode_return": reward_sum,
                "terminated": terminated,
                "truncated": truncated,
            }
        )
    )


if __name__ == "__main__":
    main()
