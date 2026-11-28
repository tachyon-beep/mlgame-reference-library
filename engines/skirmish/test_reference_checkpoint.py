"""A selected focal model keeps its role across seats, opponents and replay restarts."""
import hashlib
import importlib.util
import json
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from demo import Handler, Server, lineup_for, play_fixture, verify_replay
from spectator_policies import descriptor, local_checkpoint

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "experiments/middle_v5/results/policies.json"
ACTORS = ROOT / "experiments/external_gym/results/actors.json"
SINGLE_V3 = ROOT / "experiments/challenger-results/challenger.json"


def server(**options):
    with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
        return Server(("127.0.0.1", 0), **options)


class ReferenceCheckpointTests(unittest.TestCase):
    def test_custom_reference_catalog_and_selection(self):
        for release, lineup, pack, key in [(5, "tiers", PACK, "regular"), (5, "legacy", PACK, "rookie"),
                                           (3, "legacy", SINGLE_V3, None)]:
            with self.subTest(release=release, lineup=lineup):
                old_models, old_catalog = lineup_for(release, lineup)
                models, catalog = lineup_for(release, lineup, reference_checkpoint=pack, reference_key=key)
                model, row = local_checkpoint(pack, key, release)
                self.assertEqual(models, {**old_models, "reference": model})
                self.assertEqual(catalog["reference"], {"id": "reference", "label": "Reference",
                                                        "checkpoint": row["checkpoint"]})
                self.assertEqual(catalog["reference"]["checkpoint"]["file_sha256"],
                                 hashlib.sha256(pack.read_bytes()).hexdigest())
                self.assertNotIn("study", catalog)
                expected = [{k: v for k, v in row.items() if k not in ("games", "wins", "draws", "losses")}
                            for row in old_catalog["opponents"]]
                self.assertEqual(expected, catalog["opponents"])
                self.assertTrue(all(row["games"] > 0 for row in lineup_for(release, lineup)[1]["opponents"]))
        with self.assertRaisesRegex(ValueError, "--reference-key requires --reference-checkpoint"):
            lineup_for(5, "tiers", reference_key="regular")
        for path in (PACK, ACTORS):
            with self.assertRaisesRegex(ValueError, "--reference-key"):
                lineup_for(5, "tiers", reference_checkpoint=path)
        with self.assertRaisesRegex(ValueError, "rules version"):
            lineup_for(3, "legacy", reference_checkpoint=PACK, reference_key="regular")

    def test_series_match_identity_checked_before_game_creation(self):
        published = server()
        custom = server(reference_checkpoint=PACK, reference_key="rookie")

        def post(data):
            handler = object.__new__(Handler)
            handler.server, handler.command, handler.path = custom, "POST", "/api/matches"
            body = json.dumps({"opponent": "veteran", "seed": 1, **data}).encode()
            handler.headers, handler.rfile = {"Content-Length": str(len(body))}, BytesIO(body)
            handler.respond = Mock()
            handler.handle_request()
            return handler.respond.call_args.args

        for foreign in (published.catalog["series_identity"], None):
            with patch("demo.Match", side_effect=AssertionError("created a mismatched match")):
                error, status = post({"series_identity": foreign})
            self.assertEqual(status, 409)
            self.assertIn("different lineup", error["error"])
            self.assertFalse(custom.matches)
        for data in ({}, {"series_identity": custom.catalog["series_identity"]}):
            match, status = post(data)
            self.assertEqual(status, 201)
            self.assertIn(match["id"], custom.matches)

    def test_cli_and_series_with_both_custom_roles(self):
        custom = server(checkpoint=PACK, policy_key="veteran", reference_checkpoint=PACK, reference_key="rookie")
        key = custom.catalog["local_opponent"]
        series = play_fixture(custom.models, ["regular", key], 173, 5)
        with TemporaryDirectory() as directory:
            for side in (0, 1):
                out = Path(directory) / f"seat-{side}.json"
                cmd = [sys.executable, str(ROOT / "demo.py"), "--checkpoint", str(PACK), "--policy-key", "veteran",
                       "--reference-checkpoint", str(PACK), "--reference-key", "rookie", "--play", "local",
                       "--reference-side", str(side), "--seed", "173", "--output", str(out)]
                subprocess.run(cmd, check=True, capture_output=True)
                replay = json.loads(out.read_text())
                self.assertEqual(replay["weights"][side], list(custom.models["rookie"]))
                self.assertEqual(replay["weights"][1-side], list(custom.models["veteran"]))
                game = verify_replay(replay)
                self.assertTrue(game.done)
                result = next(g for g in series["games"] if g["reference_side"] == side and g["opponent"] == key)
                self.assertEqual(result["decisions"], len(replay["decisions"]))
                self.assertEqual(result["winner"], None if game.winner is None else
                                 ("reference" if game.winner == side else "opponent"))
            verify = subprocess.run([sys.executable, str(ROOT / "demo.py"), "--verify", str(out),
                                     "--reference-checkpoint", str(PACK)], capture_output=True, text=True)
            self.assertEqual(verify.returncode, 2)
            self.assertIn("weights embedded in the replay", verify.stderr)

    def check_continuation(self, path, key, alternate, lineup):
        args = dict(reference_checkpoint=path, reference_key=key, lineup=lineup)
        hosts = server(**args), server(**args), server(**{**args, "reference_key": alternate}), server(lineup=lineup)
        live, restart, foreign, published = hosts
        self.assertEqual(live.catalog["series_identity"], restart.catalog["series_identity"])
        self.assertEqual(len({h.catalog["series_identity"] for h in (live, foreign, published)}), 3)
        self.assertNotIn("study", live.catalog)
        self.assertTrue(all("games" not in row for row in live.catalog["opponents"]))
        opponent = live.catalog["opponents"][0]["id"]
        for side in (0, 1):
            match = live.add_match(dict(opponent=opponent, seed=118, reference_side=side))
            for _ in range(4):
                match.advance(None)
            partial = match.replay()
            packed = (partial["models"][side] if partial["format"] == 3 else
                      {"type": "linear", "weights": partial["weights"][side]})
            self.assertEqual(packed, descriptor(live.models["reference"]))
            for other in (foreign, published):
                archived = other.replay_request(partial)
                focal = archived["policy_provenance"]["reference"]
                self.assertEqual(focal["seat"], side)
                self.assertEqual(focal["model_sha256"], live.catalog["reference"]["checkpoint"]["model_sha256"])
                self.assertEqual(archived["policy_provenance"]["opponent"]["seat"], 1-side)
                if packed["type"] == "numpy_tanh_v1":
                    self.assertEqual(focal["checkpoint_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
                    self.assertEqual(focal["replica_seed"], int(key.split(":")[0]))
                    self.assertEqual(focal["stage"], key.split(":")[1])
                else:
                    self.assertIsNone(focal["checkpoint_sha256"])
                self.assertFalse(archived["can_continue"])
                self.assertEqual(archived["decisions"], match.resume()["decisions"])
                with self.assertRaisesRegex(ValueError, "same rules and installed checkpoints"):
                    other.replay_request(partial, continue_live=True)
            resumed = restart.match(restart.replay_request(partial, continue_live=True)["id"])
            while not match.game.done:
                self.assertEqual(resumed.advance(None), match.advance(None))
            self.assertEqual(resumed.replay(), match.replay())
            self.assertTrue(foreign.replay_request(match.replay())["complete"])
            self.assertFalse(restart.replay_request(match.replay())["can_continue"])

    def test_same_opponent_changed_reference_replay(self):
        self.check_continuation(PACK, "regular", "veteran", "tiers")

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "Gym actor replay requires NumPy")
    def test_network_reference_gym_lineup_restart_and_foreign_archive(self):
        self.check_continuation(ACTORS, "516103:trained", "516103:initial", "gym")
