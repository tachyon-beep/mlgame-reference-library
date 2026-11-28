"""Finite linear checkpoint coefficients can produce unrepresentable absolute logits."""
import json
import math
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
import unittest

from demo import Match, inspect_replay
from engine import Game, feature_names
from gym_env import GangEnv
from policy import decision, distribution
from policy_packs import load_policies
from spectator_policies import local_checkpoint


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def legal_actions(self):
        return list(range(len(self.rows)))

    def features(self, action):
        return self.rows[action]


class ExtremeWeightsTests(unittest.TestCase):
    def test_overflowing_logit_preserves_small_relative_odds_and_rng(self):
        huge = sys.float_info.max
        for sign in (-1, 1):
            # Three indistinguishably overflowing raw logits have gaps log(2), log(2).
            weights = [sign * huge, math.log(2)]
            game = Rows([[2, 0], [2, 1], [2, 2]])
            probabilities = distribution(game, weights)
            for row, expected in zip(probabilities, (1/7, 2/7, 4/7)):
                self.assertAlmostEqual(row['probability'], expected)
            rng = Random(13)
            control = Random(13)
            uniform = control.random()
            expected = sum(uniform >= boundary for boundary in (1/7, 3/7))
            self.assertEqual(decision(game, weights, rng), (expected, probabilities))
            self.assertEqual(rng.getstate(), control.getstate())
        mixed = Rows([[2, 2], [0, 0], [2, -2], [-2, 2]])
        probabilities = distribution(mixed, [huge, -huge])
        self.assertEqual([r["probability"] for r in probabilities], [0, 0, 1, 0])

    def test_real_environment_local_file_and_replay(self):
        weights = [sys.float_info.max] * len(feature_names(5))
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "actor.json"
            pack = dict(format=1, rules_version=5, features=list(feature_names(5)), policies={"large":{"weights":weights}})
            source.write_text(json.dumps(pack))
            model, _ = local_checkpoint(source, None, 5)
            self.assertEqual(model, load_policies(source, rules_version=5)["large"])
            for side in (0, 1):
                direct = GangEnv(side=side, opponent_weights=weights, rules_version=5)
                restored = GangEnv(side=side, opponent_checkpoint=source, rules_version=5)
                self.assertEqual(direct.reset(seed=0)[0], restored.reset(seed=0)[0])
                while not direct.game.done:
                    # Public mask slot zero is always legal for a live learner decision.
                    self.assertEqual(direct.step(0)[:4], restored.step(0)[:4])
        match = Match("large", 0, {"reference":model, "large":model}, rules_version=5)
        while not match.game.done:
            frame = match.advance(None)
            self.assertAlmostEqual(sum(row["probability"] for row in frame["choices"]), 1)
        saved = json.loads(json.dumps(match.replay(), allow_nan=False))
        self.assertTrue(inspect_replay(saved)["complete"])

    def test_unrepresentable_integer_rejected_at_all_public_loaders(self):
        for version in (3, 5):
            schema = list(feature_names(version))
            with TemporaryDirectory() as tmp:
                source = Path(tmp)/"actor.json"
                invalid = [10**500] * len(schema)
                pack = dict(format=1, rules_version=version, features=schema, policies={"invalid":{"weights":invalid}})
                source.write_text(json.dumps(pack))
                calls = [lambda: local_checkpoint(source, None, version),
                         lambda: load_policies(source, rules_version=version),
                         lambda: GangEnv(opponent_weights=invalid, rules_version=version)]
                game = Game("demo", seed=5, rules_version=version)
                replay = dict(format=2, rules_version=version, arena="demo", seed=5, opponent="invalid",
                              weights=[invalid,invalid], features=schema, initial=game.snapshot(), decisions=[])
                calls.append(lambda: inspect_replay(replay))
                for check in calls:
                    with self.assertRaisesRegex(ValueError, "finite"):
                        check()
