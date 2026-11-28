"""Counterfactual samples reuse the recorded seat's native draw, without advancing a game."""
import copy
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from demo import Handler, Match, Server, compare_same_draw, dynamic_state, lineup_for
from engine import Game
from spectator_policies import probabilities, select


ROOT = Path(__file__).resolve().parent
HALVES = [("linear-half", ROOT / "experiments/policy_scale_v5/results/policies.json", "0.5"),
          ("gym-half", ROOT / "experiments/gym_scale_v5/results/checkpoints/gym-scale-0.5.json")]


class ObservedRNG:
    """Spy on the independent live selector to record its real draws."""
    def __init__(self, rng):
        self.rng = rng
        self.draws = []

    def random(self):
        value = self.rng.random()
        self.draws.append(float(value))
        return value


def server(**kwargs):
    with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
        return Server(("127.0.0.1", 0), **kwargs)


class SameDrawTests(unittest.TestCase):
    def test_live_recorded_and_alternate_linear_after_forced_decisions_on_both_seats(self):
        models, _ = lineup_for(5, "scales")
        for seat in (0, 1):
            match = Match("scale_100", 11, models, rules_version=5, reference_side=seat)
            spies = [ObservedRNG(rng) for rng in match.rngs]
            match.rngs = spies
            forced_seen = set()
            draws_after_forced = []
            while not match.game.done:
                side = match.game.turn
                before = len(spies[side].draws)
                frame = match.advance(None)
                forced = len(frame["legal"]) == 1
                self.assertEqual(len(spies[side].draws)-before, 0 if forced else 1)
                if forced:
                    forced_seen.add(side)
                elif side in forced_seen:
                    draws_after_forced.append(side)
                record = match.history[-1]
                result = match.compare(frame["sequence"], "scale_0", models)
                data = result["same_draw"]
                self.assertEqual(data["status"], "forced" if forced else "sampled")
                value = None if forced else spies[side].draws[-1]
                self.assertEqual(data["uniform"], value)
                self.assertEqual(data["original_action"], record["action"])
                source = Mock()
                source.random.side_effect = () if forced else [value]
                alternative, menu = select(match.before_decision(frame["sequence"]), models["scale_0"], source)
                self.assertEqual(result["choices"], menu)
                self.assertEqual(data["alternative_action"], alternative)
                self.assertEqual(source.random.call_count, 0 if forced else 1)
            self.assertTrue(draws_after_forced)
            baseline = Match("scale_100", 11, models, rules_version=5, reference_side=seat)
            while not baseline.game.done:
                baseline.advance(None)
            self.assertEqual(baseline.replay(), match.replay())
            self.assertEqual([s.rng.getstate() for s in spies], [r.getstate() for r in baseline.rngs])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for native mixed-actor sampling")
    def test_mixed_halves_at_the_first_decision(self):
        host = server(add_opponents=HALVES)
        foreign = server(lineup="legacy", add_opponents=HALVES)
        fixtures = [
            (11, "linear-half", "gym-half", 0.20367044742105156, ("move", "dock"), ("move", "dock")),
            (11, "gym-half", "linear-half", 0.3723327798432471, ("move", "stair"), ("move", "stair")),
            (1024, "linear-half", "gym-half", 0.10204894199809655, ("move", "dock"), ("hold", None)),
            (1024, "gym-half", "linear-half", 0.12060069534742024, ("hold", None), ("move", "dock")),
        ]
        for seed, original, other, uniform, actual, alt in fixtures:
            with self.subTest(seed=seed, original=original):
                m = host.add_match({"opponent": original, "seed": seed, "reference_side": 0})
                for step in range(3):
                    m.advance(step)
                archive = m.replay()
                original_bytes = json.dumps(archive)
                live = m.compare(1, other, host.models)
                sha = foreign.catalog["policy_provenance"][other]["model_sha256"]
                imported = foreign.replay_comparison(archive, 1, other, sha)
                self.assertEqual((live["choices"], live["same_draw"]), (imported["choices"], imported["same_draw"]))
                data = live["same_draw"]
                self.assertEqual(data, {"status": "sampled", "uniform": uniform,
                                        "original_action": {"fighter": 2, "kind": actual[0], "target": actual[1]},
                                        "alternative_action": {"fighter": 2, "kind": alt[0], "target": alt[1]}})
                self.assertEqual(live["choices"], probabilities(m.before_decision(1), host.models[other]))
                self.assertEqual(original_bytes, json.dumps(m.replay()))
                corrupted = copy.deepcopy(archive)
                corrupted["decisions"][-1]["state"]["round"] += 1
                with self.assertRaisesRegex(ValueError, "Decision 3: different state"):
                    foreign.replay_comparison(corrupted, 1, other, sha)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_network_pair_uses_original_seat_stream_across_alternations(self):
        models, _ = lineup_for(5, "gym")
        for reference_side in (0, 1):
            m = Match("trained", 11, models, reference_side=reference_side, rules_version=5)
            side = 1 - reference_side
            spy = ObservedRNG(m.rngs[side])
            m.rngs[side] = spy
            for _ in range(16):
                prev = len(spy.draws)
                actor = m.game.turn
                frame = m.advance(None)
                if actor != side:
                    continue
                result = m.compare(frame["sequence"], "initial", models)
                value = spy.draws[-1] if len(spy.draws) > prev else None
                self.assertEqual(result["same_draw"]["uniform"], value)
                draw = Mock()
                draw.random.side_effect = () if value is None else [value]
                action, choices = select(m.before_decision(frame["sequence"]), models["initial"], draw)
                self.assertEqual(result["same_draw"]["alternative_action"], action)
                self.assertEqual(result["choices"], choices)

    def test_reconstructed_original_action_must_match(self):
        models, _ = lineup_for(5, "scales")
        g = Game(seed=11, rules_version=5)
        with self.assertRaisesRegex(ValueError, "differs from the recorded decision"):
            compare_same_draw(g, models["scale_0"], models["scale_100"], 11, [], {"kind": "absent"})

    def test_fixed_draw_uses_native_linear_rounding_at_a_cdf_boundary(self):
        models, _ = lineup_for(5, "scales")
        g = Game(seed=11, rules_version=5)
        choices = probabilities(g, models["scale_0"])
        # Adding five rounded 1/7 probabilities gives the CDF boundary.
        # The native selector multiplies by seven first, just below slot five.
        uniform = sum(c["probability"] for c in choices[:5])
        rng = Mock()
        rng.random.return_value = uniform
        original, _ = select(g, models["scale_100"], rng)
        with patch("demo.sampler", return_value=rng):
            reply = compare_same_draw(g, models["scale_100"], models["scale_0"], 11, [], original)
        self.assertEqual(reply["same_draw"]["alternative_action"], choices[4]["action"])
        self.assertEqual(choices[4]["action"], {"fighter":3, "kind":"hold", "target":None})

    def test_format_one_reports_unknown_only_after_entire_archive_verifies(self):
        host = server()
        g = Game(seed=42, rules_version=1)
        doc = dict(format=1, seed=42, opponent="veteran", arena="demo", initial=g.snapshot(), decisions=[])
        for _ in range(2):
            side, legal = g.turn, g.legal_actions()
            action = legal[0]
            event = g.step(action)
            doc["decisions"].append(dict(side=side, legal=legal, action=action, event=event, state=dynamic_state(g.snapshot())))
        sha = host.catalog["policy_provenance"]["reference"]["model_sha256"]
        path = "/api/replays/decisions/1/compare?policy=reference&model_sha256="+sha
        def post():
            handler = object.__new__(Handler)
            handler.server, handler.command, handler.path = host, "POST", path
            data = json.dumps(doc).encode()
            handler.headers, handler.rfile = {"Content-Length": str(len(data))}, BytesIO(data)
            handler.respond = Mock()
            handler.handle_request()
            return handler.respond.call_args.args
        result, status = post()
        self.assertEqual(status, 400)
        self.assertIn("no recorded policy identity", result["error"])
        self.assertEqual(result["same_draw"], {"status": "unknown", "uniform": None,
                                               "original_action": doc["decisions"][0]["action"], "alternative_action": None})
        doc["decisions"][-1]["event"]["round"] += 1
        bad, code = post()
        self.assertEqual(code, 400)
        self.assertNotIn("same_draw", bad)
        self.assertIn("Decision 2", bad["error"])


if __name__ == "__main__":
    unittest.main()
