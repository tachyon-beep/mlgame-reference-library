"""Check the registered Gymnasium observation from a second rules-v5 game's state."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import gymnasium as gym
import numpy as np

from engine import Game, feature_names
from gym_env import ACTION_SLOTS
from policy import choose
from policy_packs import load_policies, policy_path

from .actor import load_actor

ENVIRONMENT = "gymnasium_env:Underhive/StandOff-v0"
FEATURES = feature_names(5)
ARENAS = ("demo", "workshop-v2-101")
MATCH_SEEDS = range(64)
REPLICA = 516101
ACTOR_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
REFERENCE_PACK_SHA = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def prone(fighter):
    return fighter["pinned"] or fighter["seriously_injured"]


def accuracy(board, origin, destination, target_prone, modifier=0):
    threshold = board.hit[origin][destination] + modifier
    if target_prone and (origin, destination) in board.long_range:
        threshold += 1
    # When a natural six is insufficient, the second hit die must reach four.
    return 1 / 12 if threshold > 6 else (7 - threshold) / 6


def spatial_columns(board, fighter, destination, ends_prone, allies, enemies):
    """Recover each side's geography from the board's precomputed sight and distance tables."""
    origin = fighter["node"]
    node = board.nodes[destination]
    visible = [
        enemy for enemy in enemies
        if enemy["node"] in board.hit[destination]
        and not (prone(enemy) and board.nodes[enemy["node"]]["cover"])
    ]
    nearest_before = min((board.distances[origin][e["node"]] for e in enemies), default=0)
    nearest_after = min((board.distances[destination][e["node"]] for e in enemies), default=0)
    incoming = 0
    if not (ends_prone and node["cover"]):
        for enemy in enemies:
            source = enemy["node"]
            if not enemy["seriously_injured"] and not enemy["out_of_ammo"] and destination in board.hit[source]:
                incoming = max(incoming, accuracy(board, source, destination, ends_prone))

    return {
        "cover": node["cover"],
        "height": node["z"],
        "closing": nearest_before - nearest_after,
        "enemy_in_range": len(visible) / 2,
        "incoming": incoming,
        "crossfire": any(
            enemy["node"] in board.hit[ally["node"]]
            for ally in allies if not ally["seriously_injured"] and not ally["out_of_ammo"]
            for enemy in visible
        ),
        "ally_aid_position": any(
            ally["node"] in board.aid[destination]
            and ((ally["seriously_injured"] and not ends_prone)
                 or (fighter["seriously_injured"] and not prone(ally)))
            for ally in allies
        ),
    }


def expected_row(game, action, side):
    """Compute the public row without calling Game.features or reading the Gym wrapper's game."""
    actor = game.fighters[action["fighter"]]
    require(actor["alive"] and actor["team"] == side, f"Wrong acting fighter: {action}")
    allies = [f for f in game.fighters if f["alive"] and f["team"] == side and f["id"] != actor["id"]]
    enemies = [f for f in game.fighters if f["alive"] and f["team"] != side]
    kind, target = action["kind"], action["target"]
    destination = target if kind in ("move", "crawl") else actor["node"]
    columns = spatial_columns(game.map, actor, destination, prone(actor) and kind != "stand_up", allies, enemies)

    ranged = kind in ("shoot", "blind_fire")
    chance = wound_chance = 0
    target_pinned = target_serious = target_empty = False
    if ranged:
        enemy = game.fighters[target]
        require(enemy in enemies, f"A shot targets the wrong gang: {action}")
        require(enemy["node"] in game.map.hit[actor["node"]], f"Shot lacks line of sight: {action}")
        require(not (prone(enemy) and game.map.nodes[enemy["node"]]["cover"]), f"Target is hidden: {action}")
        modifier = (2 if kind == "blind_fire" else 0) - int(game.aimed)
        chance = accuracy(game.map, actor["node"], enemy["node"], prone(enemy), modifier)
        wound_chance = (6 - enemy["toughness"]) / 6
        target_pinned = enemy["pinned"]
        target_serious = enemy["seriously_injured"]
        target_empty = enemy["out_of_ammo"]

    assisted = kind == "recover" and target is not None
    choosing = kind == "choose_injury"
    die = 0
    if kind == "recover" or choosing:
        require(game.recovery["fighter"] == actor["id"], f"Recovery belongs to a different patient: {action}")
        if assisted or choosing:
            helper = game.recovery["helper"] if choosing else target
            require(game.fighters[helper] in allies, f"Helper is not an ally: {action}")
        if choosing:
            die = game.recovery["rolls"][target]

    mobile = die in (1, 2) and actor["toughness"] > 1
    follow = game.active is None and columns["enemy_in_range"] > 0
    rifle_ready = not actor["out_of_ammo"]
    columns.update(
        bias=1,
        shoot=ranged,
        hold=kind == "hold",
        move=kind == "move",
        hit_chance=chance,
        aim=kind == "aim",
        stand_up=kind == "stand_up",
        blind_fire=kind == "blind_fire",
        actor_pinned=actor["pinned"],
        target_pinned=target_pinned,
        crawl=kind == "crawl",
        actor_serious=actor["seriously_injured"],
        target_serious=target_serious,
        wound_chance=wound_chance,
        recover=kind == "recover",
        assisted=assisted or choosing,
        choose_injury=choosing,
        recovery_survives=mobile or die in (3, 4, 5),
        recovery_mobile=mobile,
        aim_shot_opportunity=kind == "aim" and follow and rifle_ready,
        move_shot_opportunity=kind == "move" and follow and rifle_ready,
        reload=kind == "reload",
        actor_out_of_ammo=actor["out_of_ammo"],
        target_out_of_ammo=target_empty,
        reload_shot_opportunity=kind == "reload" and follow and not actor["pinned"],
    )
    require(columns.keys() == set(FEATURES), "Audit and public feature schema differ")
    return [columns[name] for name in FEATURES]


def reference_turns(game, side, reference, rng):
    events = []
    while not game.done and game.turn != side:
        action = choose(game, reference, rng)
        require(game.fighters[action["fighter"]]["team"] == 1 - side, "Reference controls the learner")
        events.append(game.step(action))
    return events


def check_observation(game, side, observation, info):
    legal = game.legal_actions()
    size = len(legal)
    require(info["actions"] == legal and info["side"] == side, "Info exposes the wrong actions or seat")
    mask, features = observation["action_mask"], observation["features"]
    require(features.shape == (ACTION_SLOTS, len(FEATURES)) and features.dtype == np.float32,
            "Unexpected feature tensor")
    require(mask.shape == (ACTION_SLOTS,) and mask.dtype == np.int8, "Unexpected mask tensor")
    np.testing.assert_array_equal(mask, np.arange(ACTION_SLOTS) < size)
    require(not np.any(features[size:]), "Nonzero padding")
    if game.done:
        require(size == 0, "Terminal observation permits another action")
    else:
        require(size > 0 and game.turn == side, "Observation returned at another gang's decision")
        expected = np.asarray([expected_row(game, action, side) for action in legal], dtype=np.float32)
        np.testing.assert_array_equal(features[:size], expected)


def audit_match(actor, reference, arena, seed, side, cutoff=None):
    game = Game(arena, seed, rules_version=5)
    actor_rng = np.random.default_rng(seed * 8 + 1 + side)
    reference_rng = Random(seed * 8 + 1 + (1 - side))
    counts = Counter()
    with gym.make(ENVIRONMENT, rules_version=5, opponent="reference", arena=arena,
                  side=side, max_decisions=cutoff) as env:
        obs, info = env.reset(seed=seed)
        events = reference_turns(game, side, reference, reference_rng)
        counts["reference_openings"] += bool(events)
        reward = 0
        truncated = False
        while True:
            require(info["events"] == events, "Reference game and public events diverged")
            check_observation(game, side, obs, info)
            if game.done:
                require(cutoff is None and not truncated, "Unexpected termination on a cutoff fixture")
                return counts, {-1: "L", 0: "D", 1: "W"}[reward]
            if truncated:
                require(cutoff == counts["learner_decisions"], "Truncation on wrong decision")
                return counts, "T"
            counts["learner_decisions"] += 1
            counts["legal_rows"] += len(info["actions"])
            # Includes reset when Reference won opening priority and handed control to the learner.
            counts["handbacks"] += bool(events and events[-1]["team"] != side)
            if game.recovery:
                counts["choose_injury" if game.recovery["rolls"] else "recover"] += 1
            slot = actor.draw(obs, actor_rng)
            event = game.step(info["actions"][slot])
            events = [event, *reference_turns(game, side, reference, reference_rng)]
            obs, reward, terminated, truncated, info = env.step(slot)
            require(terminated == game.done and info.get("winner") == game.winner, "Wrong ending or winner")
            expected_reward = 0 if game.winner is None else (1 if game.winner == side else -1)
            require(reward == expected_reward, "Reward has the wrong value for the learner's seat")
            if not game.done:
                require(truncated == (counts["learner_decisions"] == cutoff), "Wrong cutoff flag")


def run():
    checkpoint = Path(__file__).with_name("results") / "actors.json"
    actor = load_actor(checkpoint, REPLICA, "trained", expected_sha256=ACTOR_SHA)
    require(sha256(policy_path(5).read_bytes()).hexdigest() == REFERENCE_PACK_SHA, "Reference pack changed")
    reference = load_policies(rules_version=5)["reference"]
    fixtures = {}
    counts = [Counter(), Counter()]
    outcomes = [Counter(), Counter()]
    examples = [{}, {}]
    for arena in ARENAS:
        fixture_rows = []
        for seed in MATCH_SEEDS:
            pair = ""
            for side in (0, 1):
                try:
                    metrics, result = audit_match(actor, reference, arena, seed, side)
                except AssertionError as error:
                    raise AssertionError(f"{arena}, seed {seed}, seat {side}: {error}") from error
                counts[side].update(metrics)
                outcomes[side][result] += 1
                for phase in ("recover", "choose_injury"):
                    if metrics[phase]:
                        examples[side].setdefault(phase, {"arena": arena, "match_seed": seed})
                pair += result
            fixture_rows.append(pair)
        fixtures[arena] = fixture_rows

    cutoffs = []
    for side in (0, 1):
        for seed in range(4):
            _, result = audit_match(actor, reference, "demo", seed, side, cutoff=3)
            require(result == "T", "Cutoff fixture did not truncate")
            cutoffs.append({"arena": "demo", "match_seed": seed, "learner_side": side, "learner_decisions": 3})
        require(set(examples[side]) == {"recover", "choose_injury"}, "Recovery role did not occur")
        require(set(outcomes[side]) == {"W", "D", "L"}, "One terminal reward did not occur")
    return {
        "rules_version": 5,
        "environment": ENVIRONMENT,
        "actor": {"replica_seed": REPLICA, "stage": "trained", "checkpoint_sha256": ACTOR_SHA},
        "reference_pack_sha256": REFERENCE_PACK_SHA,
        "gymnasium_version": gym.__version__,
        "numpy_version": np.__version__,
        "feature_columns": list(FEATURES),
        "match_seeds": [MATCH_SEEDS.start, MATCH_SEEDS.stop - 1],
        "complete_games": sum(sum(counter.values()) for counter in outcomes),
        "counts_by_learner_seat": counts,
        "outcomes_by_learner_seat": outcomes,
        "first_recovery_examples_by_learner_seat": examples,
        "outcome_key": "Each array index is a match seed. Each pair gives W/D/L for the learner in seats 0 and 1.",
        "outcomes_by_layout": fixtures,
        "checked_cutoffs": cutoffs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the JSON summary to this file. Defaults to stdout.")
    path = parser.parse_args().output
    report = json.dumps(run(), indent=2) + "\n"
    if path:
        path.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
