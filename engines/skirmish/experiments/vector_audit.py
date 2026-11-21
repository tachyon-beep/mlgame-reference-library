"""Compare registered Gymnasium vector environments to individually stepped v5 lanes."""

import argparse
from collections import Counter
from contextlib import ExitStack, closing
from functools import partial
from hashlib import sha256
import json
from pathlib import Path

import gymnasium as gym
from gymnasium.vector import AsyncVectorEnv, AutoresetMode, SyncVectorEnv
import numpy as np


ENV_ID = "gymnasium_env:Underhive/StandOff-v0"
BANK = ("foundry", "workshop-v1-183", "workshop-v2-512056")
LANES = ((0, "regular", 4), (1, "veteran", None), (0, "rookie", None))
SEEDS = (617000109, 617000213, 617000319)
TICKS = 200


def make_lane(side, opponent, cutoff):
    return gym.make(
        ENV_ID,
        side=side,
        opponent=opponent,
        max_decisions=cutoff,
        arena=BANK,
        rules_version=5,
    )


def lane_info(batch, index):
    lane = {}
    for k, v in batch.items():
        if k.startswith("_"):
            continue
        mask = batch["_" + k]
        assert mask.dtype == np.bool_ and len(mask) == len(LANES)
        if not mask[index]:
            continue
        if isinstance(v, dict):
            lane[k] = lane_info(v, index)
        else:
            item = v[index]
            lane[k] = item.item() if isinstance(item, np.generic) else item
    return lane


def same_obs(a, b):
    assert a.keys() == b.keys() == {"action_mask", "features"}
    for k, shape, dtype in (
        ("action_mask", (48,), np.int8),
        ("features", (48, 32), np.float32),
    ):
        assert a[k].shape == b[k].shape == shape
        assert a[k].dtype == b[k].dtype == dtype
        np.testing.assert_array_equal(a[k], b[k])


def check_lane(observation, details, expected_obs, expected_info, index):
    actual = {k: v[index] for k, v in observation.items()}
    same_obs(actual, expected_obs)
    assert details == expected_info
    assert int(actual["action_mask"].sum()) == len(details["actions"])
    assert np.all(actual["action_mask"][: len(details["actions"])] == 1)
    assert np.all(actual["features"][len(details["actions"]) :] == 0)


def run(backend, mode, ticks):
    makers = [partial(make_lane, *lane) for lane in LANES]
    rngs = [np.random.default_rng(9173 + i) for i in range(len(makers))]
    stats = Counter()
    boards = set()
    digest = sha256()
    with ExitStack() as stack:
        scalar = [stack.enter_context(make()) for make in makers]
        if backend == "sync":
            vector = SyncVectorEnv(makers, autoreset_mode=mode)
        else:
            vector = AsyncVectorEnv(
                makers,
                autoreset_mode=mode,
                context="spawn",
                shared_memory=backend == "spawn_shared",
            )
            assert len({p.pid for p in vector.processes}) == len(makers)
        stack.enter_context(closing(vector))
        options = {"layout_seed": np.uint64(12475)}
        obs, infos = vector.reset(
            seed=np.asarray(SEEDS, dtype=np.int64), options=options.copy()
        )
        expected = [
            s.reset(seed=seed, options=options.copy()) for s, seed in zip(scalar, SEEDS)
        ]
        for i, (o, info) in enumerate(expected):
            check_lane(obs, lane_info(infos, i), o, info, i)
        previous_ends = np.zeros(len(makers), dtype=bool)
        for tick in range(ticks):
            actions = []
            for i in range(len(makers)):
                if mode == AutoresetMode.NEXT_STEP and previous_ends[i]:
                    actions.append(
                        0
                    )  # This lane resets this tick; discard its placeholder transition.
                else:
                    mask = obs["action_mask"][i]
                    actions.append(rngs[i].choice(np.flatnonzero(mask)))
            obs, rewards, terms, cuts, infos = vector.step(
                np.asarray(actions, dtype=np.int64)
            )
            ends = terms | cuts
            for i, s in enumerate(scalar):
                details = lane_info(infos, i)
                if mode == AutoresetMode.NEXT_STEP and previous_ends[i]:
                    o, info = s.reset()
                    reward, term, cut = 0, False, False
                    stats["reset_only_transitions"] += 1
                else:
                    o, reward, term, cut, info = s.step(np.int64(actions[i]))
                    stats["learner_steps"] += 1
                    stats["game_events_on_steps"] += len(info["events"])
                    if term or cut:
                        expected_mask = o["action_mask"]
                        if cut:
                            assert (
                                not term
                                and expected_mask.any()
                                and info["reason"] == "training_cutoff"
                            )
                            stats["bootstrap_live_final_masks"] += 1
                        else:
                            assert not expected_mask.any() and info["reason"] in (
                                "round_limit",
                                "elimination",
                            )
                            stats["terminal_empty_masks"] += 1
                        stats[info["reason"]] += 1
                        if "winner" in info:
                            assert reward == (
                                1 if info["winner"] == LANES[i][0] else -1
                            )
                            stats["terminal_winner_fields"] += 1
                        else:
                            assert reward == 0
                        if mode == AutoresetMode.SAME_STEP:
                            same_obs(details.pop("final_obs"), o)
                            assert details.pop("final_info") == info
                            o, info = s.reset()
                            stats["final_info_and_obs_checked"] += 1
                assert (
                    bool(terms[i]) == term
                    and bool(cuts[i]) == cut
                    and rewards[i] == reward
                )
                check_lane(obs, details, o, info, i)
                boards.add(info["arena"])
                digest.update(obs["features"][i].tobytes())
                digest.update(obs["action_mask"][i].tobytes())
                digest.update(
                    json.dumps(
                        [
                            tick,
                            i,
                            actions[i].item()
                            if isinstance(actions[i], np.generic)
                            else actions[i],
                            float(reward),
                            bool(term),
                            bool(cut),
                            info,
                        ],
                        sort_keys=True,
                    ).encode()
                )
            if mode == AutoresetMode.DISABLED and ends.any():
                fresh, reset_infos = vector.reset(options={"reset_mask": ends.copy()})
                for i, s in enumerate(scalar):
                    if ends[i]:
                        o, info = s.reset()
                        check_lane(fresh, lane_info(reset_infos, i), o, info, i)
                        stats["explicit_lane_resets"] += 1
                    else:
                        same_obs(
                            {k: v[i] for k, v in fresh.items()},
                            {k: v[i] for k, v in obs.items()},
                        )
                        assert lane_info(reset_infos, i) == {}
                obs = fresh
            previous_ends = ends
    return {
        "counts": dict(stats),
        "layouts": sorted(boards),
        "trace_sha256": digest.hexdigest(),
    }


def manual_next_step_reset():
    # A control using Gymnasium's own CartPole isolates a 1.4.0 worker quirk.
    rows = {}
    for spec, options in (
        (ENV_ID, {"rules_version": 5, "max_decisions": 1}),
        ("CartPole-v1", {"max_episode_steps": 1}),
    ):
        rows[spec] = {}
        for shared in (True, False):
            make = partial(gym.make, spec, **options)
            with closing(
                AsyncVectorEnv(
                    [make],
                    context="spawn",
                    shared_memory=shared,
                    autoreset_mode=AutoresetMode.NEXT_STEP,
                )
            ) as vector:
                vector.reset(seed=145)
                assert vector.step(np.array([0]))[3][0]
                vector.reset(seed=224)
                _, _, _, cut, info = vector.step(np.array([0]))
                result = {"first_post_reset_action_truncated": bool(cut[0])}
                if "learner_decisions" in info:
                    result["learner_steps"] = int(info["learner_decisions"][0])
                rows[spec]["shared_memory_" + str(shared).lower()] = result
    return rows


def audit():
    rows = {}
    for mode in AutoresetMode:
        sync = run("sync", mode, TICKS)
        shared = run("spawn_shared", mode, TICKS)
        piped = run("spawn_piped", mode, TICKS)
        assert sync == shared == piped
        for key in ("elimination", "round_limit", "training_cutoff"):
            assert sync["counts"][key] > 0
        assert set(sync["layouts"]) == set(BANK)
        rows[mode.value] = sync
    return {
        "gymnasium": gym.__version__,
        "numpy": np.__version__,
        "id": ENV_ID,
        "lanes": LANES,
        "ticks_per_vector": TICKS,
        "backends": [
            "SyncVectorEnv",
            "AsyncVectorEnv (spawn, shared memory)",
            "AsyncVectorEnv (spawn, pipe observations)",
        ],
        "modes": rows,
        "explicit_reset_during_next_step": manual_next_step_reset(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).with_name("vector-audit-v5.json")
    )
    args = parser.parse_args()
    args.output.write_text(json.dumps(audit(), indent=2) + "\n")
