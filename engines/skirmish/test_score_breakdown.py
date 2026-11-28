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
        live_path = f"/api/matches/{match.id}/decisions/2/breakdown"
        archive_path = "/api/replays/decisions/2/breakdown"
        legal = match.history[1]["legal"]
        i = next(i for i, a in enumerate(legal)
                 if a not in (result["alternative"]["action"], result["chosen"]["action"]))
        query = f"?alternative_slot={i}"
        custom, = request(live, live_path + query)
        self.assertEqual(custom, request(foreign, archive_path + query, match.replay())[0])
        self.assertEqual(custom["alternative"], match.history[1]["choices"][i])
        self.assertNotEqual(custom["gap"], result["gap"])
        selected = legal.index(result["chosen"]["action"])
        for raw in (str(selected), str(len(legal)), "-1", "1.5", "", "true", "1&alternative_slot=2", "%2B1"):
            with self.subTest(query=raw):
                bad = "?alternative_slot=" + raw
                for error, status in (request(live,live_path+bad), request(foreign,archive_path+bad,match.replay())):
                    self.assertEqual(status,400)
                    self.assertIn("slot",error["error"].lower())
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
        legacy_pair = replay_breakdown(old, 1, alternative_slot=1)
        self.assertEqual(legacy_pair["status"], "unknown_model")
        self.assertEqual(legacy_pair["alternative"], {"action": legal[1], "probability": None})
        with self.assertRaisesRegex(ValueError, "slot"):
            replay_breakdown(old, 1, alternative_slot=0)
        with self.assertRaisesRegex(ValueError, "slot"):
            match.breakdown(47, alternative_slot=0)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_verified_gym_contrast_agrees_with_integration_and_recorded_odds(self):
        import numpy as np
        from demo import replay_observation
        from pathlib import Path
        pack = Path(__file__).resolve().parent / "experiments/external_gym/results/actors.json"
        models, _ = lineup_for(5, "scales", reference_checkpoint=pack, reference_key="516101:trained")
        match = Match("scale_0", 131736972230440, models, rules_version=5)
        for _ in range(8):
            match.advance(None)
        replay = match.replay()
        before = json.dumps(replay)
        matrix, bias, output = map(np.asarray, replay["models"][0]["parameters"])
        points, weights = np.polynomial.legendre.leggauss(64)
        for seq, target, alt, expected in ((2,"west","north",.2840645653485194),
                                         (8,"ramp",None,-.6754315014939916)):
            result = match.breakdown(seq)
            self.assertEqual(result, replay_breakdown(replay, seq))
            self.assertEqual((result["status"],result["method"]), ("ok","integrated_gradients"))
            self.assertEqual(result["chosen"]["action"]["target"],target)
            self.assertEqual(result["alternative"]["action"]["target"],alt)
            self.assertAlmostEqual(result["gap"], expected, places=13)
            self.assertAlmostEqual(result["gap"], math.log(result["chosen"]["probability"]) -
                                   math.log(result["alternative"]["probability"]), places=13)
            obs = replay_observation(replay, seq)
            y, x = (np.asarray(obs["features"][obs["actions"].index(result[key]["action"])])
                    for key in ("alternative","chosen"))
            path = y + (points[:,None]+1)/2*(x-y)
            gradients = ((1-np.tanh(path @ matrix + bias)**2)*output) @ matrix.T
            numerical = (x-y)*(weights @ gradients)/2
            terms = {t["feature"]: t for t in result["terms"]}
            self.assertEqual(set(terms), {f for f,a,b in zip(obs["feature_names"],x,y) if a != b})
            for i, feature in enumerate(obs["feature_names"]):
                if feature in terms:
                    self.assertNotIn("weight",terms[feature])
                    self.assertAlmostEqual(terms[feature]["contribution"],numerical[i], places=13)
            self.assertTrue(any(t["contribution"] > 0 for t in terms.values()))
            self.assertTrue(any(t["contribution"] < 0 for t in terms.values()))
        legal = match.history[7]["legal"]
        slot = next(i for i,a in enumerate(legal) if a["kind"] == "hold")
        custom = match.breakdown(8, alternative_slot=slot)
        self.assertEqual(custom, replay_breakdown(replay, 8, alternative_slot=slot))
        self.assertEqual(custom["method"], "integrated_gradients")
        self.assertEqual(custom["alternative"]["action"], legal[slot])
        self.assertAlmostEqual(custom["gap"], math.log(custom["chosen"]["probability"] /
                                                       custom["alternative"]["probability"]), places=13)
        self.assertEqual(json.dumps(match.replay()),before)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_gym_identical_quantized_rows_zero_hidden_difference_and_numeric_limits(self):
        import numpy as np
        from experiments.external_gym.actor import MaskedActor
        from external_lineup import NetworkPolicy
        from engine import feature_names

        def compare(chosen, other, w, bias=0, out=1):
            rows = [chosen+[0.]*(32-len(chosen)), other+[0.]*(32-len(other))]
            actions = [dict(fighter=i,kind="hold",target=None) for i in (0,1)]
            class Position:
                turn, rules_version = 0,5
                feature_names = feature_names_list
                def legal_actions(self):
                    return actions
                def features(self, a):
                    return rows[a["fighter"]]
            matrix = np.zeros((32,16))
            matrix[:len(w),0] = w
            offsets = np.zeros(16)
            offsets[0] = bias
            outputs = np.zeros(16)
            outputs[0] = out
            actor = NetworkPolicy(np, MaskedActor((matrix,offsets,outputs)), 1, "trained", "0"*64,"1"*64)
            game = Position()
            return score_breakdown(game, actor, actions[0], actor.distribution(game), 1, 0, "test")

        feature_names_list = feature_names(5)
        same = compare([1+1e-9], [1.], [2.])
        self.assertEqual((same["status"],same["gap"],same["terms"]), ("ok",0,[]))
        # The path holds one hidden unit at z=1 while two opposing coordinates vary.
        tied = compare([1.,0.], [0.,1.], [1.,1.])
        self.assertEqual(tied["status"],"ok")
        expected = 1/math.cosh(1.)**2
        self.assertAlmostEqual(tied["terms"][0]["contribution"], expected)
        self.assertAlmostEqual(tied["terms"][1]["contribution"], -expected)
        # Close affine endpoints around z=1 retain the small coordinate's gradient.
        near = compare([1.,1e-12], [1.,0.], [1.,1.])
        self.assertEqual(near["status"], "ok")
        self.assertTrue(math.isclose(near["terms"][0]["contribution"],
                                    float(np.float32(1e-12))*expected, rel_tol=2e-12))
        # At saturation float64 tanh and softmax tie while true gradients are nonzero.
        for args in (([1.],[0.],[1.],25,1), ([1.],[-1.],[1.],0,1000), ([1.],[0.],[1e30]), ([1.,0.],[0.,1.],[1e6,1e6],-1e6,1e6)):
            limited = compare(*args)
            self.assertEqual((limited["status"],limited["gap"],limited["terms"]), ("numeric_limit",None,[]))
            self.assertNotIn("identical_inputs", limited)
            json.dumps(limited,allow_nan=False)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_exhibition_equal_inputs_and_recorded_probability_rounding(self):
        from pathlib import Path
        from demo import replay_observation
        pack = Path(__file__).resolve().parent / "experiments/external_gym/results/actors.json"
        models, _ = lineup_for(5, "scales", reference_checkpoint=pack, reference_key="516101:trained")
        match = Match("scale_50", 68985817261236, models, rules_version=5)
        for _ in range(8):
            match.advance(None)
        replay = match.replay()
        obs = replay_observation(replay, 8)
        self.assertEqual(obs["features"][1], obs["features"][2])
        result = match.breakdown(8, 1)
        self.assertEqual(result, replay_breakdown(replay, 8, 1))
        self.assertEqual(result["chosen"]["action"]["target"], "ramp")
        self.assertEqual(result["alternative"]["action"]["target"], "quay")
        p, q = (result[key]["probability"] for key in ("chosen", "alternative"))
        self.assertEqual(f"{100*p:.1f}", "35.4")
        self.assertEqual(f"{100*q:.1f}", "35.4")
        if p != q:  # BLAS kernels can round identical rows differently across slots.
            self.assertEqual(result["status"], "numeric_limit")
            self.assertIs(result.get("identical_inputs"), True)
            self.assertIsNone(result["gap"])
        else:
            self.assertEqual((result["status"], result["gap"]), ("ok", 0))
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

        # The requested pair can be numerically unexplainable even when the default is usable.
        game = Position([[0], [1], [-1000]])
        game.feature_names = ["value"]
        choices = distribution(game, [1.])
        chosen = choices[1]["action"]
        self.assertEqual(score_breakdown(game, [1.], chosen, choices, 1, 0, "test")["status"], "ok")
        requested = score_breakdown(game, [1.], chosen, choices, 1, 0, "test", alternative_slot=2)
        self.assertEqual(requested["status"], "numeric_limit")
        self.assertEqual(requested["alternative"], choices[2])
        for missing in (choices[:2], [choices[2], choices[1], choices[0]]):
            with self.assertRaisesRegex(ValueError, "unavailable"):
                score_breakdown(game, [1.], chosen, missing, 1, 0, "test", alternative_slot=2)
        with self.assertRaisesRegex(ValueError, "slot"):
            score_breakdown(game, [1.], chosen, choices, 1, 0, "test", alternative_slot=False)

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
