"""Exercise the optional external API when Gymnasium is installed."""
import importlib.util
import unittest
from contextlib import closing
from pathlib import Path


@unittest.skipUnless(importlib.util.find_spec("gymnasium"), "optional Gymnasium dependency")
class GymnasiumTests(unittest.TestCase):
    def test_local_opponents_reproduce_spectator_trajectories(self):
        import gymnasium as gym
        from demo import Match, lineup_for

        studies = Path(__file__).parent / "experiments"
        packs = [(studies / "local_checkpoint_v5/results/candidate.json", None),
                 (studies / "external_gym/results/actors.json", "516103:trained")]
        for pack, key in packs:
            models, catalog = lineup_for(5, "tiers", pack, key)
            for side in (0, 1):
                with self.subTest(pack=pack.name, side=side), gym.make(
                    "gymnasium_env:Underhive/StandOff-v0", rules_version=5, side=side,
                    opponent_checkpoint=pack, opponent_key=key
                ) as env:
                    match = Match(catalog["local_opponent"], 42, models, reference_side=side, rules_version=5)
                    while not match.game.done:
                        match.advance(None)
                    _, info = env.reset(seed=42)
                    self.assertEqual(info["opponent"], catalog["local_opponent"])
                    cursor = 0
                    terminated, reward = False, 0
                    while True:
                        batch = info["events"]
                        self.assertEqual(batch, [r["event"] for r in match.history[cursor:cursor + len(batch)]])
                        cursor += len(batch)
                        if cursor == len(match.history):
                            self.assertTrue(terminated)
                            break
                        decision = match.history[cursor]
                        self.assertEqual(decision["side"], side)
                        slot = info["actions"].index(decision["action"])
                        _, reward, terminated, truncated, info = env.step(slot)
                        self.assertFalse(truncated)
                    winner = match.game.winner
                    self.assertEqual(reward, 0 if winner is None else 1 if winner == side else -1)

    def test_reset_options_select_a_repeatable_map_from_a_training_bank(self):
        import gymnasium as gym

        with gym.make("gymnasium_env:Underhive/StandOff-v0", arena=["foundry", "conduit"],
                      rules_version=5) as env:
            _, first = env.reset(seed=29, options={"layout_seed": 871})
            _, second = env.reset(seed=31, options={"layout_seed": 871})
            self.assertEqual((first["arena"], first["layout_seed"]), (second["arena"], 871))
            self.assertNotEqual(first["seed"], second["seed"])

    def test_numpy_integer_seeds_and_vector_lane_array(self):
        import gymnasium as gym
        import numpy as np

        def create():
            return gym.make("gymnasium_env:Underhive/StandOff-v0", rules_version=5,
                            arena=["demo", "workshop-v2-512056"])

        with create() as env:
            _, expected = env.reset(seed=17, options={"layout_seed": 41})
            _, actual = env.reset(seed=np.int64(17), options={"layout_seed": np.uint64(41)})
            self.assertEqual(actual, expected)
            for invalid in (True, np.bool_(True), 4.5, np.float64(4.5)):
                with self.subTest(invalid=invalid):
                    with self.assertRaises((ValueError, gym.error.Error)):
                        env.reset(seed=invalid)
                    with self.assertRaises(ValueError):
                        env.reset(seed=17, options={"layout_seed": invalid})
        with closing(gym.vector.SyncVectorEnv([create, create])) as vector:
            _, infos = vector.reset(seed=np.array([17, 18], dtype=np.int64),
                                    options={"layout_seed": np.uint64(41)})
            np.testing.assert_array_equal(infos["seed"], [17, 18])
            np.testing.assert_array_equal(infos["layout_seed"], [41, 41])

    def test_checker_and_native_equivalence(self):
        import gymnasium as gym
        import numpy as np
        from gymnasium.utils.env_checker import check_env
        from gym_env import GangEnv
        from gymnasium_env import StandOffEnv

        check_env(StandOffEnv(), skip_render_check=True)
        for side in (0, 1):
            with gym.make("gymnasium_env:Underhive/StandOff-v0", side=side, rules_version=4) as env:
                native = GangEnv(side=side, rules_version=4)
                observation, info = env.reset(seed=17)
                original, details = native.reset(seed=17)
                env.action_space.seed(73)
                while True:
                    self.assertEqual(info, {key: value for key, value in details.items() if value is not None})
                    self.assertTrue(env.observation_space.contains(observation))
                    np.testing.assert_allclose(observation["features"], original["features"])
                    np.testing.assert_array_equal(observation["action_mask"], original["action_mask"])
                    if native.game.done:
                        break
                    action = env.action_space.sample()
                    self.assertTrue(observation["action_mask"][action])
                    observation, reward, done, cut, info = env.step(action)
                    original, *result, details = native.step(int(action))
                    self.assertEqual([reward, done, cut], result)

    def test_vector_batch_across_multiple_episodes(self):
        import gymnasium as gym
        import numpy as np
        from gymnasium_env import StandOffEnv

        with closing(gym.vector.SyncVectorEnv([lambda: StandOffEnv(side=0, max_decisions=3),
                                               lambda: StandOffEnv(side=1, max_decisions=6)])) as env:
            observation, _ = env.reset(seed=121)
            cutoffs = np.zeros(2, dtype=int)
            for _ in range(16):
                self.assertTrue(env.observation_space.contains(observation))
                actions = np.argmax(observation["action_mask"], axis=1)
                observation, _, _, truncated, _ = env.step(actions)
                cutoffs += truncated
            self.assertTrue(np.all(cutoffs >= 2))

        rng = np.random.default_rng(211)
        with closing(gym.vector.SyncVectorEnv([lambda: StandOffEnv(rules_version=4)] * 12)) as env:
            observation, _ = env.reset(seed=10)
            outcomes = set()
            for _ in range(150):
                actions = [rng.choice(np.flatnonzero(mask)) if mask.any() else 0
                           for mask in observation["action_mask"]]
                observation, _, ended, _, info = env.step(actions)
                for lane in np.flatnonzero(ended):
                    outcomes.add(info["reason"][lane])
                    if info["reason"][lane] == "elimination":
                        self.assertTrue(info["_winner"][lane])
            self.assertEqual(outcomes, {"elimination", "round_limit"})
