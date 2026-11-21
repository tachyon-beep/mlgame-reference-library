import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from engine import FEATURE_NAMES, Game, feature_names
from gym_env import ACTION_SLOTS, GangEnv
from policy import choose, load_policies


class SingleGangTests(unittest.TestCase):
    def test_v5_viewer_scale_ids_select_the_same_gym_weights(self):
        from scale_lineup import load_lineup
        policies, catalog = load_lineup()
        for entry in catalog["opponents"]:
            name = entry["id"]
            with self.subTest(opponent=name):
                env = GangEnv(name, rules_version=5)
                self.assertEqual(env.model, policies[name])
                self.assertEqual(env.reset(seed=19)[1]["opponent"], name)
        for name, version in (("scale_35", 5), ("scale_25", 4)):
            with self.assertRaisesRegex(ValueError, "Unknown opponent"):
                GangEnv(name, rules_version=version)

    def test_checkpoint_path_validates_opponent_source_and_copies_metadata(self):
        path = Path(__file__).parent / "experiments/local_checkpoint_v5/results/candidate.json"
        for conflict in ({"opponent": "veteran"}, {"opponent_weights": [0] * 32}):
            with self.assertRaisesRegex(ValueError, "one opponent source"):
                GangEnv(opponent_checkpoint=path, rules_version=5, **conflict)
        with self.assertRaisesRegex(ValueError, "opponent_checkpoint"):
            GangEnv(opponent_key="candidate")
        env = GangEnv(opponent_checkpoint=path, rules_version=5)
        _, first = env.reset(seed=0)
        self.assertEqual(first["opponent_source"], "local_checkpoint")
        first["checkpoint"].clear()
        self.assertEqual(env.reset(seed=0)[1]["checkpoint"]["key"], "candidate")

    def test_training_pool_selects_maps_on_an_independent_seed_stream(self):
        bank = ["foundry", "conduit", "workshop-v1-27"]
        env = GangEnv("rookie", 1, bank, rules_version=5)
        bank.clear()
        seen = set()
        for layout_seed in range(32):
            observation, info = env.reset(seed=27, layout_seed=layout_seed)
            seen.add(info["arena"])
            self.assertEqual(info["layout_seed"], layout_seed)
            fixed = GangEnv("rookie", 1, info["arena"], rules_version=5)
            direct, details = fixed.reset(seed=27)
            self.assertEqual(observation, direct)
            self.assertEqual(info["events"], details["events"])
            self.assertEqual(env.step(0)[:4], fixed.step(0)[:4])
            self.assertEqual(env.reset(seed=9182, layout_seed=layout_seed)[1]["arena"], info["arena"])
        self.assertEqual(seen, {"foundry", "conduit", "workshop-v1-27"})
        self.assertEqual(env.reset(seed=29), env.reset(seed=29, layout_seed=29))
        for bad in (True, -1, 2**53):
            with self.assertRaises(ValueError):
                env.reset(seed=2, layout_seed=bad)
        for bank in ([], ["foundry", "missing"], ["workshop-v1-09"], [None]):
            with self.assertRaises(ValueError):
                GangEnv(arena=bank)
        with self.assertRaisesRegex(ValueError, "finite-cylinder"):
            GangEnv(arena=["workshop-v1-27", "workshop-v2-27"], rules_version=3)
        modern = GangEnv(arena=["workshop-v2-512056"], rules_version=5)
        self.assertEqual(modern.reset(seed=27)[1]["arena"], "workshop-v2-512056")

    def assert_schema(self, env, obs, info):
        legal = info["actions"]
        self.assertEqual(info["rules_version"], env.game.rules_version)
        self.assertEqual(env.feature_names, feature_names(info["rules_version"]))
        self.assertEqual(obs["action_mask"], [1] * len(legal) + [0] * (ACTION_SLOTS - len(legal)))
        self.assertEqual(len(obs["features"]), ACTION_SLOTS)
        self.assertTrue(all(len(row) == len(env.feature_names) for row in obs["features"]))
        self.assertEqual(obs["features"][:len(legal)], [env.game.features(action) for action in legal])
        self.assertTrue(all(not any(row) for row in obs["features"][len(legal):]))

    def test_staged_v4_with_published_v3_weights(self):
        env = GangEnv(rules_version=4)
        self.assertEqual(env.model, GangEnv().model)
        obs, info = env.reset(seed=18)
        self.assertEqual(info["rules_version"], 4)
        self.assertEqual(info["opponent_source"], "checkpoint")
        self.assert_schema(env, obs, info)
        self.assertNotIn("bridge", env.game.map.hit["pit"])
        self.assertEqual(env.feature_names, FEATURE_NAMES)

    def test_v5_named_pack_matches_requested_rules_and_column_order(self):
        features = list(feature_names(5))
        weights = [0.25] * len(features)
        pack = {"rules_version": 5, "format": 1, "features": features, "policies": {"trained": {"weights": weights}}}
        with TemporaryDirectory() as folder, patch("policy_packs.ARTIFACTS", Path(folder)):
            target = Path(folder) / "v5" / "policies.json"
            with self.assertRaisesRegex(ValueError, "Missing checkpoint"):
                GangEnv("trained", rules_version=5)
            target.parent.mkdir()
            target.write_text(json.dumps(pack))
            env = GangEnv("trained", rules_version=5)
            self.assertEqual(env.model, tuple(weights))
            obs, info = env.reset(seed=7)
            self.assert_schema(env, obs, info)
            self.assertEqual(info["opponent_source"], "checkpoint")
            with self.assertRaisesRegex(ValueError, "Unknown opponent"):
                GangEnv("absent", rules_version=5)
            pack["features"] = features[::-1]
            target.write_text(json.dumps(pack))
            with self.assertRaisesRegex(ValueError, "schema"):
                GangEnv("trained", rules_version=5)

    def test_custom_opponent_and_env_match_v5_through_ammo_events(self):
        weights = [0.0] * len(feature_names(5))
        env = GangEnv("uniform", rules_version=5, opponent_weights=weights)
        weights[0] = 100  # caller's model can subsequently be edited independently
        self.assertEqual(env.model[0], 0)
        game = Game(seed=0, rules_version=5)
        opponent_rng = random.Random(2)
        pilot = random.Random(910)
        def oppose():
            events = []
            while not game.done and game.turn == 1:
                events.append(game.step(choose(game, env.model, opponent_rng)))
            return events
        obs, info = env.reset(seed=0)
        self.assertEqual(info["opponent_source"], "supplied")
        self.assertEqual(info["events"], oppose())
        saw_empty = saw_reload = False
        while not game.done:
            self.assert_schema(env, obs, info)
            self.assertEqual(info["actions"], game.legal_actions())
            slot = pilot.randrange(len(info["actions"]))
            expected = [game.step(info["actions"][slot])] + oppose()
            obs, reward, terminal, cut, info = env.step(slot)
            self.assertEqual(info["events"], expected)
            saw_reload |= any(e["kind"] == "reload" for e in expected)
            saw_empty |= any(e.get("ammo", {}).get("out_of_ammo") is True for e in expected)
            self.assertEqual((terminal, cut), (game.done, False))
        self.assertTrue(saw_empty and saw_reload)
        self.assertEqual((reward, terminal, cut, info["reason"]), (0, True, False, "round_limit"))
        self.assert_schema(env, obs, info)
        self.assertFalse(any(obs["action_mask"]))

    def test_rules_schemas_and_cutoff_with_supplied_vectors(self):
        for version in range(1, 6):
            weights = [0] * len(feature_names(version))
            env = GangEnv("custom", 1, "demo", 1, rules_version=version, opponent_weights=weights)
            obs, info = env.reset(seed=3)
            self.assert_schema(env, obs, info)
            obs, reward, terminal, cut, info = env.step(0)
            self.assertEqual((reward, terminal, cut), (0, False, True))
            self.assert_schema(env, obs, info)
            self.assertTrue(any(obs["action_mask"]))
        for version in (1, 2):
            with self.assertRaisesRegex(ValueError, "opponent_weights"):
                GangEnv(rules_version=version)
        with self.assertRaises(ValueError):
            GangEnv(rules_version=True)
        for bad in ([0] * len(FEATURE_NAMES), [False], [float("inf")], [float("nan")], ["1"]):
            values = bad * len(feature_names(5)) if len(bad) == 1 else bad
            with self.assertRaisesRegex(ValueError, "finite numeric"):
                GangEnv(rules_version=5, opponent_weights=values)

    def test_both_sides_match_the_native_gym(self):
        models = load_policies()
        endings = set()
        for arena, seed, side in [('demo', 71000001, 0), ('hoist', 6, 1), ('demo', 17, 1), ('cistern', 4, 0)]:
            env = GangEnv('veteran', side, arena)
            obs, info = env.reset(seed=seed)
            game = Game(arena, seed)
            rngs = [random.Random(seed * 8 + 1 + i) for i in range(2)]
            def opposition():
                events = []
                while not game.done and game.turn != side:
                    events.append(game.step(choose(game, models['veteran'], rngs[1-side])))
                return events
            self.assertEqual(info['events'], opposition())
            while not game.done:
                legal = game.legal_actions()
                self.assertEqual(obs['action_mask'], [1] * len(legal) + [0] * (ACTION_SLOTS-len(legal)))
                self.assertEqual(len(obs['features']), ACTION_SLOTS)
                self.assertTrue(all(len(row) == len(FEATURE_NAMES) for row in obs['features']))
                self.assertEqual(obs['features'][:len(legal)], [game.features(a) for a in legal])
                a = choose(game, models['reference'], rngs[side])
                slot = legal.index(a)
                expected = [game.step(a)] + opposition()
                obs, reward, done, cut, info = env.step(slot)
                self.assertEqual(info['events'], expected)
                self.assertEqual((done, cut), (game.done, False))
                self.assertEqual(reward, 0 if game.winner is None else 1 if game.winner == side else -1)
            endings.add(game.reason)
            self.assertFalse(any(obs['action_mask']))
        self.assertEqual(endings, {'round_limit', 'elimination'})

    def test_reset_repeatability_and_invalid_action_atomicity(self):
        env = GangEnv()
        with self.assertRaises(RuntimeError):
            env.step(0)
        first = env.reset(seed=61)
        state = env.game.snapshot()
        for bad in (-1, True, ACTION_SLOTS):
            with self.assertRaises(ValueError):
                env.step(bad)
        self.assertEqual(state, env.game.snapshot())
        env.step(0)
        self.assertEqual(first, env.reset(seed=61))

    def test_external_cutoff_preserves_the_next_state_for_bootstrapping(self):
        env = GangEnv(max_decisions=1)
        unlimited = GangEnv()
        self.assertEqual(env.reset(seed=9), unlimited.reset(seed=9))
        obs, reward, terminated, truncated, info = env.step(0)
        self.assertEqual((reward, terminated, truncated, info['reason']), (0, False, True, 'training_cutoff'))
        self.assertTrue(info['actions'])
        self.assertTrue(any(obs['action_mask']))
        self.assertEqual(obs, unlimited.step(0)[0])
        with self.assertRaises(RuntimeError):
            env.step(0)
        self.assertEqual(env.reset(seed=9), unlimited.reset(seed=9))
