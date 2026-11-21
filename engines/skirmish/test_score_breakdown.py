"""Retrospective explanations of a recorded linear-policy decision."""
import copy
import importlib.util
from io import BytesIO
import json
import math
import sys
import unittest
from unittest.mock import Mock, patch

from demo import Handler, Match, Server, dynamic_state, lineup_for, replay_breakdown, score_breakdown
from engine import Game
from policy import distribution
from spectator_policies import model_provenance


class ScoreBreakdownTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, _ = lineup_for(5, "scales")

    def match(self, opponent, count, side=0):
        match = Match(opponent, 11, self.models, rules_version=5, reference_side=side)
        for _ in range(count):
            match.advance(None)
        return match

    def test_seed_11_exact_recorded_actions_features_terms_and_identity(self):
        match = self.match("scale_100", 4)
        before = json.dumps(match.replay())
        rngs = [r.getstate() for r in [match.game.rng, *match.rngs]]
        result = match.breakdown(2)
        self.assertEqual(result, replay_breakdown(match.replay(), 2))
        self.assertEqual((result["status"], result["side"], result["policy"]), ("ok", 1, "scale_100"))
        self.assertEqual(result["model"], model_provenance(self.models["scale_100"]))
        chosen, alt = result["chosen"], result["alternative"]
        self.assertEqual([c["action"]["target"] for c in (chosen, alt)], ["east", "south"])
        self.assertAlmostEqual(chosen["probability"], 0.8142389449783607)
        self.assertAlmostEqual(alt["probability"], 0.08973431539403175)
        expected = {"cover": (1, 0, 2.221727977971897), "height": (0, 1, -0.5134595227423385),
                    "closing": (1, 0, 0.4971321586413627)}
        self.assertEqual({term["feature"] for term in result["terms"]}, set(expected))
        for term in result["terms"]:
            a, b, difference = expected[term["feature"]]
            self.assertEqual((term["chosen_value"], term["alternative_value"]), (a, b))
            self.assertEqual(term["weight"] * (a-b), term["contribution"])
            self.assertAlmostEqual(term["contribution"], difference)
        self.assertAlmostEqual(result["gap"], math.log(chosen["probability"]/alt["probability"]))
        self.assertAlmostEqual(result["gap"], 2.205400613870921)
        self.assertEqual(json.dumps(match.replay()), before)
        self.assertEqual([r.getstate() for r in [match.game.rng, *match.rngs]], rngs)
        damaged = copy.deepcopy(match.replay())
        damaged["decisions"][-1]["state"]["round"] += 1
        with self.assertRaisesRegex(ValueError, "different state"):
            replay_breakdown(damaged, 2)
        with self.assertRaisesRegex(ValueError, "already played"):
            match.breakdown(5)
        with self.assertRaisesRegex(ValueError, "recorded in the replay"):
            replay_breakdown(match.replay(), 0)

    def test_uniform_ties_both_seats_and_lower_probability_pick(self):
        match = self.match("scale_0", 2)
        result = match.breakdown(2)
        choices = match.history[1]["choices"]
        self.assertEqual((result["chosen"], result["alternative"]), (choices[0], choices[1]))
        self.assertEqual((result["status"], result["gap"]), ("ok", 0))
        self.assertTrue(all(term["contribution"] == 0 for term in result["terms"]))
        self.assertTrue(result["terms"])
        west = self.match("scale_100", 10, side=1)
        for i, record in enumerate(west.history, 1):
            result = west.breakdown(i)
            self.assertEqual(result, replay_breakdown(west.replay(), i))
            self.assertEqual(result["policy"], "reference" if record["side"] == 1 else "scale_100")
            if result["alternative"] and result["chosen"]["probability"] < result["alternative"]["probability"]:
                self.assertLess(result["gap"], 0)
                break
        else:
            self.fail("fixture did not sample a lower-probability action")

    def test_live_get_and_foreign_archive_post(self):
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            live = Server(("127.0.0.1", 0), lineup="scales")
            foreign = Server(("127.0.0.1", 0), lineup="tiers")
        match = live.add_match({"seed": 11, "opponent": "scale_100"})
        for i in range(4):
            match.advance(i)

        def request(server, path, document=None):
            handler = object.__new__(Handler)
            handler.server, handler.path = server, path
            handler.command = "GET" if document is None else "POST"
            data = json.dumps(document).encode()
            handler.headers, handler.rfile = {"Content-Length": str(len(data))}, BytesIO(data)
            handler.respond = Mock()
            handler.handle_request()
            return handler.respond.call_args.args

        result, = request(live, f"/api/matches/{match.id}/decisions/2/breakdown")
        archive_path = "/api/replays/decisions/2/breakdown"
        self.assertEqual(request(foreign, archive_path, match.replay()), (result,))
        damaged = copy.deepcopy(match.replay())
        damaged["decisions"][-1]["event"]["round"] += 1
        error, status = request(foreign, archive_path, damaged)
        self.assertEqual(status, 400)
        self.assertIn("Decision 4", error["error"])

    def test_only_action_and_legacy_missing_actor(self):
        match = self.match("scale_100", 47)
        result = replay_breakdown(match.replay(), 47)
        self.assertEqual(result["status"], "only_action")
        self.assertEqual(result["chosen"]["probability"], 1)
        self.assertIsNone(result["alternative"])
        self.assertIsNone(result["gap"])
        game = Game(seed=42, rules_version=1)
        initial, side, legal = game.snapshot(), game.turn, game.legal_actions()
        event = game.step(legal[0])
        old = dict(format=1, seed=42, opponent="legacy", arena="demo", initial=initial,
                   decisions=[dict(side=side, legal=legal, action=legal[0], event=event,
                                   state=dynamic_state(game.snapshot()))])
        old_result = replay_breakdown(old, 1)
        self.assertEqual(old_result["status"], "unknown_model")
        self.assertEqual(old_result["chosen"], {"action": legal[0], "probability": None})
        self.assertIsNone(old_result["alternative"])
        self.assertEqual(old_result["terms"], [])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_nonlinear_actor_retains_probabilities_without_a_linear_breakdown(self):
        gym, _ = lineup_for(5, "gym")
        match = Match("trained", 11, gym, rules_version=5)
        frame = match.advance(None)
        result = match.breakdown(1)
        self.assertEqual(result, replay_breakdown(match.replay(), 1))
        self.assertEqual(result["model"]["type"], "numpy_tanh_v1")
        self.assertEqual(result["status"], "nonlinear")
        self.assertIn(result["chosen"], frame["choices"])
        self.assertIn(result["alternative"], frame["choices"])
        self.assertIsNone(result["gap"])
        self.assertEqual(result["terms"], [])

    def test_extreme_finite_weights_and_numerically_lost_or_saturated_differences(self):
        class Position:
            turn = 0
            feature_names = ["bias", "distinction"]

            def __init__(self, rows):
                self.rows = rows

            def legal_actions(self):
                return [dict(fighter=0, kind="move", target=i) for i in range(len(self.rows))]

            def features(self, action):
                return self.rows[action["target"]]

        huge = sys.float_info.max
        for rows, weights, status in (
            ([[1, 1], [1, 0]], [1e300, 2], "numeric_limit"),      # rounded dot products tie
            ([[0, 2], [0, 0]], [1, huge], "numeric_limit"),       # feature product overflows
            ([[0, 1], [0, 0]], [1, 1000], "numeric_limit"),       # second probability rounds to zero
            ([[2, 1], [2, 0]], [huge, 2], "ok"),                 # exact overflow fallback recovers gap
        ):
            with self.subTest(rows=rows, weights=weights):
                game = Position(rows)
                choices = distribution(game, weights)
                result = score_breakdown(game, weights, choices[0]["action"], choices, 1, 0, "test")
                self.assertEqual(result["status"], status)
                self.assertEqual(result["gap"], 2 if status == "ok" else None)
                json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
