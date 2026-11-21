import copy
import gzip
import hashlib
import importlib.util
import json
from io import BytesIO, StringIO
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from demo import (ApiError, LIVE_RULES_VERSION, Handler, Match, Server, dynamic_state, export_observation, inspect_replay, lineup_for,
                  play_fixture, policy_catalog, replay_observation, shot_previews, verify_replay)
from engine import Game
from policy import load_policies
from policy_packs import load_policies as load_pack


class DemoIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policies = load_policies()

    def test_saved_partial_continues_on_a_fresh_server_with_both_rngs_intact(self):
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            fresh = Server(("127.0.0.1", 0))
        for side in (0, 1):
            uninterrupted = Match("regular", 241000002, fresh.models, reference_side=side, rules_version=5)
            for _ in range(21):
                uninterrupted.advance(None)
            snapshot = uninterrupted.replay()
            available = fresh.replay_request(snapshot)
            self.assertTrue(available["can_continue"])
            size = len(fresh.matches)
            resumed = fresh.replay_request(snapshot, continue_live=True)
            self.assertEqual(len(fresh.matches), size+1)
            restored = fresh.match(resumed["id"])
            self.assertEqual(restored.replay(), snapshot)
            while not uninterrupted.game.done:
                self.assertEqual(uninterrupted.advance(None), restored.advance(None))
            self.assertEqual(restored.replay(), uninterrupted.replay())
            self.assertFalse(fresh.replay_request(restored.replay())["can_continue"])
            self.assertEqual(len(fresh.matches), size+1)

    def test_continuation_requires_verified_matching_checkpoints(self):
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0))
        partial = Match("regular", 11, server.models, rules_version=5).replay()
        partial["weights"][1][0] += 0.5
        self.assertFalse(server.replay_request(partial)["can_continue"])
        with self.assertRaisesRegex(ValueError, "same rules and installed checkpoints"):
            server.replay_request(partial, continue_live=True)
        old = Match("veteran", 11, self.policies, rules_version=4).replay()
        self.assertFalse(server.replay_request(old)["can_continue"])
        old["initial"]["round"] += 1
        with self.assertRaisesRegex(ValueError, "Initial state differs"):
            server.replay_request(old, continue_live=True)
        self.assertFalse(server.matches)

    def test_replay_endpoints_bound_requests_and_keep_failed_continuations_out_of_cache(self):
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0))
        original = Match("regular", 31, server.models, arena="workshop-v2-512056", rules_version=5)
        for _ in range(5):
            original.advance(None)
        replay = original.replay()

        def post(endpoint, upload):
            # Dispatch the same handler as a loopback POST using an in-memory body.
            handler = object.__new__(Handler)
            handler.server, handler.command, handler.path = server, "POST", "/api/replays/" + endpoint
            body = json.dumps(upload).encode()
            handler.headers, handler.rfile = {"Content-Length": str(len(body))}, BytesIO(body)
            handler.respond = Mock()
            handler.handle_request()
            return handler.respond.call_args.args

        with patch("demo.MAX_REPLAY_BYTES", 128):
            for endpoint in ("continue", "inspect", "decisions/2/observation"):
                _, status = post(endpoint, replay)
                self.assertEqual(status, 413)
        with patch("demo.MAX_REPLAY_DECISIONS", 4):
            for endpoint in ("continue", "inspect", "decisions/2/observation"):
                data, status = post(endpoint, replay)
                self.assertEqual(status, 400)
                self.assertIn("4 decisions", data["error"])
        label_mismatch = dict(replay, opponent="rookie")
        self.assertFalse(post("inspect", label_mismatch)[0]["can_continue"])
        self.assertEqual(post("continue", label_mismatch)[1], 400)
        malformed = copy.deepcopy(replay)
        malformed["initial"]["round"] = True
        self.assertEqual(post("continue", malformed)[1], 400)
        self.assertFalse(server.matches)
        for cursor in ("0", "6", "bad"):
            self.assertEqual(post(f"decisions/{cursor}/observation", replay)[1], 400)
        # Every record is verified, including those after the requested decision.
        malformed = copy.deepcopy(replay)
        malformed["decisions"][-1]["state"]["round"] += 1
        self.assertEqual(post("decisions/2/observation", malformed)[1], 400)
        self.assertEqual(post("decisions/2/observation", label_mismatch)[0],
                         export_observation(original.before_decision(2), 2))
        self.assertFalse(server.matches)
        with patch.object(Game, "step", autospec=True, side_effect=Game.step) as steps:
            data, status = post("continue", replay)
            self.assertEqual(status, 201)
            self.assertEqual(steps.call_count, 5)
        self.assertEqual(server.match(data["id"]).advance(5), original.advance(5))

    def test_file_verification_uses_same_replay_limits_as_the_server(self):
        from demo import main

        match = Match("rookie", 93, self.policies, rules_version=4)
        match.advance(None)
        with TemporaryDirectory() as temp:
            path = Path(temp) / "match.json"
            path.write_text(json.dumps(match.replay()))
            for key, limit, error in [("MAX_REPLAY_BYTES", 128, "byte limit"),
                                      ("MAX_REPLAY_DECISIONS", 0, "0 decisions")]:
                stderr = StringIO()
                with patch("demo."+key, limit), patch("sys.argv", ["demo.py", "--verify", str(path)]), \
                        patch("sys.stderr", stderr), self.assertRaises(SystemExit) as stopped:
                    main()
                self.assertEqual(stopped.exception.code, 1)
                self.assertIn(error, stderr.getvalue())
            path.write_text("[]")
            stderr = StringIO()
            with patch("sys.argv", ["demo.py", "--verify", str(path)]), patch("sys.stderr", stderr), \
                    self.assertRaises(SystemExit) as stopped:
                main()
            self.assertEqual(stopped.exception.code, 1)
            self.assertIn("Expected a replay object", stderr.getvalue())

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "optional external policy inference")
    def test_network_replay_continues_with_validated_rng_then_rejects_wrong_stage(self):
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0), lineup="gym")
        initial = Match("initial", 91, server.models, reference_side=1, rules_version=5)
        for _ in range(9):
            initial.advance(None)
        exported = initial.replay()
        self.assertFalse(server.replay_request(dict(exported, opponent="trained"))["can_continue"])
        with self.assertRaises(ValueError):
            server.replay_request(dict(exported, opponent="trained"), continue_live=True)
        self.assertFalse(server.matches)
        data = server.replay_request(exported, continue_live=True)
        restored = server.match(data["id"])
        self.assertEqual(data["next_legal"], initial.game.legal_actions())
        self.assertEqual(server.replay_request(exported)["next_legal"], data["next_legal"])
        while not initial.game.done:
            self.assertEqual(restored.advance(None), initial.advance(None))
        self.assertEqual(restored.replay(), initial.replay())

    def test_original_v5_pack_reproduces_presenter_example(self):
        models = load_pack(rules_version=LIVE_RULES_VERSION)
        catalog = policy_catalog(models, LIVE_RULES_VERSION)
        self.assertEqual([(p["id"], p["games"]) for p in catalog["opponents"]],
                         [("rookie", 1536), ("veteran", 1536)])
        match = Match("veteran", 241000002, models, rules_version=LIVE_RULES_VERSION)
        for _ in range(38):
            match.advance(None)
        reload, shot = match.history[-2:]
        self.assertTrue(reload["event"]["ammo"]["passed"])
        self.assertEqual((reload["action"]["kind"], shot["action"]["kind"]), ("reload", "shoot"))
        self.assertEqual(reload["action"]["fighter"], shot["action"]["fighter"])
        self.assertEqual(verify_replay(match.replay()).snapshot(), match.game.snapshot())

    def test_three_calibrated_tiers_all_play_the_same_reference(self):
        models, catalog = lineup_for(5, "tiers")
        original, old_catalog = lineup_for(5, "legacy")
        self.assertEqual([(p["id"], p["games"], p["losses"]) for p in catalog["opponents"]],
                         [("rookie", 3072, 220), ("regular", 3072, 807), ("veteran", 3072, 1267)])
        self.assertEqual([p["games"] for p in old_catalog["opponents"]], [1536, 1536])
        self.assertTrue(all(models[key] == old for key, old in original.items()))
        setup = [Match(p["id"], 361000000, models, rules_version=5).initial for p in catalog["opponents"]]
        self.assertTrue(all(state == setup[0] for state in setup))
        fixture = play_fixture(models, ["regular", "veteran"], 38, rules_version=5)
        self.assertEqual({(g["opponent"], g["reference_side"]) for g in fixture["games"]},
                         {("regular", 0), ("regular", 1), ("veteran", 0), ("veteran", 1)})
        from gym_env import GangEnv
        named = GangEnv("regular", rules_version=5)
        supplied = GangEnv("regular", rules_version=5, opponent_weights=models["regular"])
        self.assertEqual(named.reset(seed=17)[0], supplied.reset(seed=17)[0])
        self.assertEqual(named.model, supplied.model)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "optional external policy inference")
    def test_external_lineup_replay_and_inspection_match_live_sampler(self):
        models, _ = lineup_for(5, "gym")
        for stage, side in [("initial", 0), ("trained", 1)]:
            match = Match(stage, 4321, models, rules_version=5, reference_side=side)
            while not match.game.done:
                match.advance(None)
            export = json.loads(json.dumps(match.replay()))
            self.assertEqual(export["format"], 3)
            self.assertEqual(export["models"][side]["type"], "linear")
            self.assertEqual(export["models"][1-side]["stage"], stage)
            opened = inspect_replay(export)
            self.assertEqual(opened["decisions"], match.resume()["decisions"])
            sequence, record = next((i, r) for i, r in enumerate(match.history, 1) if r["side"] != side)
            self.assertEqual(match.compare(sequence, stage, models)["choices"], record["choices"])
            from experiments.external_gym.actor import MaskedActor
            actor = MaskedActor(export["models"][1-side]["parameters"])
            observation = replay_observation(export, sequence)
            self.assertEqual(observation, export_observation(match.before_decision(sequence), sequence))
            self.assertEqual(observation["actions"], record["legal"])
            self.assertEqual(actor.probabilities(observation)[:len(record["choices"])].tolist(),
                             [choice["probability"] for choice in record["choices"]])
            export["models"][1-side]["parameters"][1][0] += 1
            with self.assertRaises(ValueError):
                verify_replay(export)

    def test_observation_names_legal_destinations_from_current_arena(self):
        for arena, label in [("demo", "East barricade"), ("workshop-v2-27", "East floor station")]:
            game = Game(arena, 11, rules_version=5)
            game.step(next(a for a in game.legal_actions() if a["kind"] == "move" and a["target"] == "dock"))
            obs = export_observation(game, 2)
            self.assertEqual(obs["node_labels"]["east"], label)
            destinations = {a["target"] for a in obs["actions"] if a["kind"] in ("crawl", "move")}
            self.assertEqual(set(obs["node_labels"]), destinations)
            self.assertNotIn("recovery_dice", obs)

    def test_recovery_observation_shows_each_prechoice_roll_and_immediate_status(self):
        models, _ = lineup_for(5, "scales")
        match = Match("scale_75", 3568180008, models, rules_version=5, reference_side=1)
        for _ in range(74):
            match.advance(None)
        game = match.before_decision(74)
        obs = export_observation(game, 74)
        self.assertEqual(obs["recovery_dice"], [{"roll": 6, "status": "out of action"},
                                                {"roll": 3, "status": "seriously injured"}])
        self.assertEqual(obs, replay_observation(match.replay(), 74))
        self.assertNotIn("recovery_dice", export_observation(match.before_decision(73), 73))
        for toughness, expected in [(2, "pinned"), (1, "out of action after losing last Toughness")]:
            game = match.before_decision(74)
            game.recovery["rolls"][0] = 1
            game.fighters[game.recovery["fighter"]]["toughness"] = toughness
            before = game.snapshot()
            self.assertEqual(export_observation(game, 74)["recovery_dice"][0], {"roll": 1, "status": expected})
            self.assertEqual(game.snapshot(), before)

    def test_archive_comparison_uses_recorded_seat_and_installed_content(self):
        from spectator_policies import model_provenance
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0))
        installed = server.catalog["policy_provenance"]
        archive_models = {**server.models, "reference": server.models["rookie"]}
        for side in (0, 1):
            match = Match("veteran", 128, archive_models, reference_side=side, rules_version=5)
            for _ in range(12):
                match.advance(None)
            replay = match.replay()
            for team in (0, 1):
                seq = next(i for i, record in enumerate(match.history, 1) if record["side"] == team)
                comparison = server.replay_comparison(replay, seq, "reference", installed["reference"]["model_sha256"])
                self.assertEqual(comparison["side"], team)
                self.assertEqual(comparison["recorded"], model_provenance(match.models[team]))
                self.assertEqual(comparison["installed"], installed["reference"])
                self.assertEqual(comparison["choices"], match.compare(seq, "reference", server.models)["choices"])
                alias = "rookie" if side == team else "veteran"
                with self.assertRaisesRegex(ValueError, "different from the recorded"):
                    server.replay_comparison(replay, seq, alias, installed[alias]["model_sha256"])
            with self.assertRaises(ApiError) as changed:
                server.replay_comparison(replay, 1, "reference", installed["rookie"]["model_sha256"])
            self.assertEqual(changed.exception.status, 409)
            broken = copy.deepcopy(replay)
            broken["decisions"][-1]["state"]["round"] += 1
            with self.assertRaisesRegex(ValueError, "different state"):
                server.replay_comparison(broken, 1, "reference", installed["reference"]["model_sha256"])
            self.assertEqual(replay, match.replay())
        old = Match("veteran", 123, self.policies, rules_version=4)
        old.advance(None)
        with self.assertRaisesRegex(ValueError, "same rules version"):
            server.replay_comparison(old.replay(), 1, "reference", installed["reference"]["model_sha256"])
        broken_schema = copy.deepcopy(replay)
        broken_schema["features"].reverse()
        with self.assertRaisesRegex(ValueError, "schema differs"):
            server.replay_comparison(broken_schema, 1, "reference", installed["reference"]["model_sha256"])
        self.assertFalse(server.matches)

    def test_observation_reconstructs_precise_playhead_and_checks_entire_export(self):
        match = Match("rookie", 38, self.policies, rules_version=4)
        for _ in range(9):
            match.advance(None)
        exported = match.replay()
        observation = replay_observation(exported, 2)
        self.assertEqual(observation, export_observation(match.before_decision(2), 2))
        self.assertEqual(observation["actions"], match.history[1]["legal"])
        self.assertEqual(sum(observation["action_mask"]), len(observation["actions"]))
        self.assertEqual(len(observation["features"]), 48)
        self.assertEqual(observation["side"], match.history[1]["side"])
        for bad in (0, 10):
            with self.assertRaises(ValueError):
                replay_observation(exported, bad)
        broken = copy.deepcopy(exported)
        broken["decisions"][-1]["event"]["round"] += 1
        with self.assertRaises(ValueError):
            replay_observation(broken, 2)

    def test_resume_is_one_consistent_prefix_even_when_a_step_was_retried(self):
        match = Match("veteran", 17, self.policies, reference_side=1)
        self.assertEqual(match.resume()["decisions"], [])
        for cursor in range(12):
            frame = match.advance(cursor)
            self.assertEqual(frame, match.advance(cursor))
        partial = match.resume()
        self.assertFalse(partial["complete"])
        self.assertEqual((partial["id"], partial["reference_side"]), (match.id, 1))
        for index, record in enumerate(partial["decisions"]):
            frame = match.advance(index)
            self.assertEqual({**partial["initial"], **record["state"]}, frame["state"])
            for key in ("event", "legal", "choices"):
                self.assertEqual(record[key], frame[key])
        while not match.game.done:
            match.advance(None)
        self.assertEqual(len(partial["decisions"]), 12)
        resumed = match.resume()
        self.assertTrue(resumed["complete"])
        self.assertEqual(resumed["decisions"], inspect_replay(match.replay())["decisions"])

    def test_paused_legal_actions_follow_the_returned_cursor_without_changing_exports(self):
        models, _ = lineup_for(5, "scales")
        shot = {"fighter": 2, "kind": "shoot", "target": 0}
        expected_hashes = {"scale_0": "29cf7e876c9a33e6ae06b5081150efe4bbcb2a3129b54ca43f78858fd84ec219",
                           "scale_100": "3abdc6ead86ce13c64323b011b6db4d75ad9b50a29fcbedbae4cc7c0878d6ab7"}
        for opponent, expected_hash in expected_hashes.items():
            with self.subTest(opponent=opponent):
                match = Match(opponent, 11, models, rules_version=5)
                start = match.start()
                self.assertEqual(start["next_legal"], match.game.legal_actions())
                for cursor in range(9):
                    frame = match.advance(cursor)
                    self.assertEqual(frame["next_legal"], match.game.legal_actions())
                self.assertEqual(shot in frame["next_legal"], opponent == "scale_100")
                prefix = match.replay()
                self.assertEqual(inspect_replay(prefix)["next_legal"], frame["next_legal"])
                self.assertEqual(match.resume()["next_legal"], frame["next_legal"])
                while not match.game.done:
                    frame_after = match.advance(None)
                    self.assertEqual(frame_after["next_legal"], match.game.legal_actions())
                self.assertEqual(match.start(), start)
                self.assertEqual(match.advance(8), frame)
                self.assertEqual(match.history[9]["legal"], frame["next_legal"])
                self.assertEqual(match.advance(None)["next_legal"], [])
                self.assertEqual(match.resume()["next_legal"], [])
                self.assertEqual(inspect_replay(match.replay())["next_legal"], [])
                match.advance(8)["next_legal"][0]["kind"] = "changed"
                payload = json.dumps(match.replay(), sort_keys=True, separators=(",", ":")).encode()
                self.assertEqual(hashlib.sha256(payload).hexdigest(), expected_hash)

    def test_paused_shot_previews_use_verified_state_at_each_cursor(self):
        models, _ = lineup_for(5, "scales")
        match = Match("scale_100", 2170883519, models, rules_version=5)
        self.assertEqual(match.start()["next_shots"], [])
        for _ in range(47):
            frame = match.advance(None)
        expected = [{"fighter": 1, "kind": "shoot", "target": 2, "hit_target": 3, "hit_probability": 4 / 6},
                    {"fighter": 1, "kind": "shoot", "target": 3, "hit_target": 5, "hit_probability": 2 / 6}]
        self.assertEqual(frame["next_shots"], expected)
        self.assertEqual(match.resume()["next_shots"], expected)
        exported = match.replay()
        # An unsupported preview field in an imported file cannot override the verified reconstruction.
        self.assertEqual(inspect_replay({**exported, "next_shots": []})["next_shots"], expected)
        self.assertEqual(match.advance(None)["shots"], expected)
        while not match.game.done:
            match.advance(None)
        self.assertEqual(match.advance(46)["next_shots"], expected)
        self.assertEqual(match.advance(None)["next_shots"], [])
        inspected = inspect_replay(match.replay())
        self.assertEqual(inspected["next_shots"], [])
        self.assertEqual(inspected["decisions"][47]["shots"], expected)
        self.assertEqual(match.resume()["decisions"][47]["shots"], expected)
        self.assertFalse(any("shots" in entry for entry in match.replay()["decisions"]))

    def test_shot_preview_accounts_for_aim_posture_and_improbable_confirmation(self):
        for version in (1, 2, 3, 4, 5):
            for mode in ("shoot", "aim", "blind_fire"):
                if version == 1 and mode != "shoot":
                    continue
                with self.subTest(version=version, mode=mode):
                    game = Game(seed=7, rules_version=version)
                    game.turn = game.priority = 0
                    game.fighters[0]["node"] = "bridge"
                    game.fighters[2]["node"] = "west"
                    if mode == "aim":
                        game.step({"fighter": 0, "kind": "aim", "target": None})
                    elif mode == "blind_fire":
                        game.fighters[0]["pinned"] = True
                    action = {"fighter": 0, "kind": "blind_fire" if mode == "blind_fire" else "shoot", "target": 2}
                    state = game.rng.getstate()
                    previews = shot_previews(game, game.snapshot(), game.legal_actions())
                    row = next(row for row in previews if all(row[key] == value for key, value in action.items()))
                    self.assertEqual(game.rng.getstate(), state)
                    expected = {"shoot": (5, 2 / 6), "aim": (4, 3 / 6), "blind_fire": (7, 1 / 12)}
                    self.assertEqual((row["hit_target"], row["hit_probability"]), expected[mode])
                    self.assertEqual(row["hit_target"], game.step(action)["hit_target"])

    def test_model_swap_preserves_battle_setup(self):
        catalog = policy_catalog(self.policies)
        opponents = [row["id"] for row in catalog["opponents"]]
        self.assertGreaterEqual(len(opponents), 2)
        initial = []
        for key in opponents:
            match = Match(key, 441, self.policies)
            initial.append(match.initial)
            self.assertIs(match.models[0], self.policies["reference"])
            self.assertIs(match.models[1], self.policies[key])
        self.assertTrue(all(state == initial[0] for state in initial))

    def test_historical_policy_comparison_is_exact_and_read_only(self):
        match = Match("veteran", 79, self.policies)
        twin = Match("veteran", 79, self.policies)
        for cursor in range(6):
            match.advance(cursor)
            twin.advance(cursor)
        original = match.replay()
        for idx, record in enumerate(original["decisions"], 1):
            acting = "veteran" if record["side"] else "reference"
            result = match.compare(idx, acting, self.policies)
            self.assertEqual(result["choices"], record["choices"])
            other = match.compare(idx, "rookie", self.policies)
            self.assertEqual([c["action"] for c in other["choices"]], record["legal"])
            self.assertAlmostEqual(sum(c["probability"] for c in other["choices"]), 1.0)
        for index, policy in [(0, "rookie"), (7, "rookie"), (1, "absent")]:
            with self.assertRaises(ValueError):
                match.compare(index, policy, self.policies)
        self.assertEqual(original, match.replay())
        self.assertEqual(match.advance(6), twin.advance(6))

    def test_overlapping_steps_and_inspection_leave_one_deterministic_timeline(self):
        live = Match("veteran", 71000001, self.policies)
        twin = Match("veteran", 71000001, self.policies)
        live.advance(0)
        twin.advance(0)
        with ThreadPoolExecutor(max_workers=6) as workers:
            for cursor in range(1, 42):
                pending = [workers.submit(live.advance, cursor) for _ in range(3)]
                inspections = [workers.submit(live.compare, cursor, k, self.policies)
                               for k in ("reference", "rookie", "veteran")]
                expected = twin.advance(cursor)
                self.assertEqual([p.result() for p in pending], [expected] * len(pending))
                for result in inspections:
                    options = result.result()
                    self.assertEqual(options["sequence"], cursor)
                    self.assertEqual([c["action"] for c in options["choices"]], twin.history[cursor-1]["legal"])
        self.assertEqual(live.replay(), twin.replay())

    def test_series_fixture_matches_live_battles_in_both_seats(self):
        fixtures = play_fixture(self.policies, ["rookie", "veteran"], 417)["games"]
        self.assertEqual([(g["opponent"], g["reference_side"]) for g in fixtures],
                         [("rookie", 0), ("rookie", 1), ("veteran", 0), ("veteran", 1)])
        for result in fixtures:
            seat = result["reference_side"]
            match = Match(result["opponent"], 417, self.policies, reference_side=seat)
            self.assertIs(match.models[seat], self.policies["reference"])
            while not match.game.done:
                match.advance(None)
            winner = match.game.winner
            name = None if winner is None else ("reference" if seat == winner else "opponent")
            self.assertEqual((name, match.game.round, len(match.history)),
                             (result["winner"], result["rounds"], result["decisions"]))
            self.assertEqual(inspect_replay(match.replay())["reference_side"], seat)
        for bad in [["rookie", "rookie"], ["reference", "veteran"], None, [{"tier": 1}, "rookie"]]:
            with self.assertRaises(ValueError):
                play_fixture(self.policies, bad, 417)

    def test_series_reports_first_real_decision_difference_per_seat(self):
        models, _ = lineup_for(5, "tiers")
        fixture = play_fixture(models, ["rookie", "regular"], 641000021, 5)
        west, east = fixture["first_differences"]
        self.assertEqual(west, {"round": 1, "decision": 2,
                                "actions": [{"fighter": 2, "kind": "aim", "target": None, "actor_name": "B1"},
                                            {"fighter": 2, "kind": "move", "target": "perch", "actor_name": "B1",
                                             "target_name": "East platform", "route": "stairs"}],
                                "events": ["B1 takes aim.", "B1 moves to East platform via stairs."]})
        self.assertEqual(east["decision"], 10)
        identical = dict(models, clone=models["regular"])
        fixture = play_fixture(identical, ["regular", "clone"], 641000021, 5)
        self.assertEqual(fixture["first_differences"], [None, None])

    def test_series_distinguishes_assistance_when_injury_outcome_text_matches(self):
        from engine import feature_names
        models, _ = lineup_for(5, "tiers")
        for name, weight in (("unassisted", -100), ("assisted", 100)):
            models[name] = list(models["regular"])
            models[name][feature_names(5).index("assisted")] = weight
        pair = play_fixture(models, ["unassisted", "assisted"], 20, 5)["first_differences"][0]
        self.assertEqual((pair["round"], pair["decision"]), (8, 58))
        self.assertEqual(pair["events"], ["B1 recovery: flesh wound (out of action)."] * 2)
        self.assertEqual(pair["actions"], [
            {"fighter": 2, "kind": "recover", "target": None, "actor_name": "B1"},
            {"fighter": 2, "kind": "recover", "target": 3, "actor_name": "B1", "target_name": "B2"},
        ])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for cross-family sampling")
    def test_series_compares_samples_even_when_cross_family_probabilities_agree(self):
        from external_lineup import from_descriptor
        from spectator_policies import probabilities
        models, _ = lineup_for(5, "tiers")
        models["flat_linear"] = [0.] * 32
        zero = [[[0.] * 16 for _ in range(32)], [0.] * 16, [0.] * 16]
        digest = hashlib.sha256(json.dumps(zero, separators=(",", ":")).encode()).hexdigest()
        models["flat_network"] = from_descriptor({
            "type":"numpy_tanh_v1", "rules_version":5, "stage":"initial", "replica_seed":0,
            "checkpoint_sha256":"0"*64, "parameters_sha256":digest, "parameters":zero,
        })
        initial = Game("demo", 0, rules_version=5)
        self.assertEqual(probabilities(initial, models["flat_network"]), probabilities(initial, models["flat_linear"]))
        first = play_fixture(models, ["flat_linear","flat_network"], 0, 5)["first_differences"][0]
        self.assertEqual(first["decision"], 1)
        self.assertEqual([action["kind"] for action in first["actions"]], ["aim", "move"])

    def test_complete_live_matches_replay_and_retry(self):
        for opponent in policy_catalog(self.policies)["opponents"]:
            match = Match(opponent["id"], 552, self.policies)
            sequence = 0
            while not match.game.done:
                result = match.advance(sequence)
                self.assertEqual(result, match.advance(sequence))
                sequence += 1
                self.assertEqual(result["sequence"], sequence)
                self.assertIsNotNone(result["event"])
                self.assertEqual(len(match.history), sequence)
                self.assertEqual(result["legal"], [entry["action"] for entry in result["choices"]])
                self.assertAlmostEqual(sum(entry["probability"] for entry in result["choices"]), 1.0)
            self.assertTrue(match.advance(sequence)["state"]["done"])
            verify_replay(match.replay())
            second = Match(opponent["id"], 552, self.policies)
            while not second.game.done:
                second.advance(None)
            self.assertEqual(match.replay(), second.replay())
            corrupted = copy.deepcopy(match.replay())
            corrupted["decisions"][-1]["state"]["round"] = 100
            with self.assertRaisesRegex(ValueError, "different state"):
                verify_replay(corrupted)
            corrupted = copy.deepcopy(match.replay())
            corrupted["decisions"][0]["choices"][0]["probability"] = 0.0
            with self.assertRaisesRegex(ValueError, "different policy prediction"):
                verify_replay(corrupted)

    def test_original_export_still_verifies(self):
        # Legal-action offsets and the full document digest from a real v1 export.
        offsets = (1, 3, 1, 1, 0, 1, 3, 4, 4, 0, 2, 2, 1, 1, 3, 1, 9, 2, 2, 1, 3, 4,
                   1, 0, 0, 1, 1, 5, 1, 3, 0, 1, 4, 8, 1, 3, 2, 4, 0, 4, 2)
        game = Game(seed=42, rules_version=1)
        replay = dict(format=1, seed=42, opponent="veteran", arena="demo",
                      initial=game.snapshot(), decisions=[])
        for index in offsets:
            legal = game.legal_actions()
            action = legal[index]
            side = game.turn
            event = game.step(action)
            replay["decisions"].append(dict(side=side, legal=legal, action=action, event=event,
                                            state=dynamic_state(game.snapshot())))
        digest = hashlib.sha256(json.dumps(replay, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(digest, "f18c1bcbf056653c44b0e9e0f55ef7344df4aff90280aaa2a9f9084199bd1a94")
        verify_replay(replay)
        inspected = inspect_replay(replay)
        for decision in inspected["decisions"]:
            if decision["event"]["kind"] == "shoot":
                event = decision["event"]
                preview = next(row for row in decision["shots"] if row["fighter"] == event["fighter"]
                               and row["target"] == event["target"])
                self.assertEqual(preview["hit_target"], event["hit_target"])
        partial = {**replay, "decisions": replay["decisions"][:1], "next_legal": []}
        self.assertEqual(inspect_replay(partial)["next_legal"], replay["decisions"][1]["legal"])
        observation = replay_observation(replay, 1)
        initial = Game(seed=42, rules_version=1)
        self.assertEqual(observation, export_observation(initial, 1))
        self.assertEqual(observation["feature_names"], list(initial.feature_names))
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0))
        sha = server.catalog["policy_provenance"]["reference"]["model_sha256"]
        with self.assertRaisesRegex(ValueError, "no recorded policy identity"):
            server.replay_comparison(replay, 1, "reference", sha)

        unavailable = {"type": "unavailable", "model_sha256": None, "checkpoint_sha256": None}
        # Format 1 never embeds a verified model, even if a file carries an extra label.
        archived = inspect_replay(dict(replay, policy_provenance={"reference": {"model_sha256": "unknown"}}))
        self.assertEqual(archived["policy_provenance"], {"reference": {"seat": 0, **unavailable},
                                                        "opponent": {"seat": 1, **unavailable}})

    def test_linear_fingerprints_are_numeric_and_follow_replay_seats(self):
        from engine import feature_names
        from spectator_policies import local_checkpoint
        schema = list(feature_names(5))
        models = {"reference": [0] * len(schema), "rookie": [1] * len(schema)}
        with TemporaryDirectory() as temp:
            pack = Path(temp) / "integer-weights.json"
            pack.write_text(json.dumps({"format": 1, "rules_version": 5, "features": schema,
                                        "policies": {k: {"weights": weights} for k, weights in models.items()}}))
            hashes = {k: local_checkpoint(pack, k, 5)[1]["checkpoint"]["model_sha256"] for k in models}
        for side in (0, 1):
            match = Match("rookie", 4, models, reference_side=side, rules_version=5)
            match.advance(None)
            data = inspect_replay(match.replay())["policy_provenance"]
            self.assertEqual(data, {role: {"seat": seat, "type": "linear", "checkpoint_sha256": None,
                                          "model_sha256": hashes[key]}
                                    for role, seat, key in (("reference", side, "reference"),
                                                           ("opponent", 1-side, "rookie"))})

    def test_original_pinning_release_export_still_verifies(self):
        fixture = Path(__file__).parent / "testdata/v2-veteran-79.json.gz"
        with gzip.open(fixture, "rt") as src:
            replay = json.load(src)
        self.assertEqual((replay["rules_version"], len(replay["decisions"])), (2, 33))
        verify_replay(replay)

    def test_inspect_completed_partial_and_invalid_replays(self):
        match = Match("rookie", 417, self.policies)
        empty = inspect_replay(match.replay())
        self.assertEqual((empty["complete"], empty["decisions"]), (False, []))
        frame = match.advance(None)
        opened = inspect_replay(match.replay())
        self.assertFalse(opened["complete"])
        rebuilt = {**opened["initial"], **opened["decisions"][0]["state"]}
        self.assertEqual(rebuilt, frame["state"])
        self.assertEqual(opened["decisions"][0]["choices"], frame["choices"])
        corrupted = match.replay()
        corrupted["decisions"] = [{"state": []}]
        with self.assertRaises(ValueError):
            inspect_replay(corrupted)
        while not match.game.done:
            match.advance(None)
        completed = inspect_replay(match.replay())
        self.assertTrue(completed["complete"])
        self.assertEqual(completed["decisions"][-1]["state"]["winner"], match.game.winner)


if __name__ == "__main__":
    unittest.main()
