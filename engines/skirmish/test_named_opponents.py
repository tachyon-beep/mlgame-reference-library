"""Named local checkpoints in the play, comparison, replay and series interfaces."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import Server, lineup_for, verify_replay
from spectator_policies import local_checkpoint

ROOT = Path(__file__).resolve().parent
LINEAR = ROOT / "experiments/policy_scale_v5/results/policies.json"
SINGLE = ROOT / "experiments/local_checkpoint_v5/results/candidate.json"
ACTORS = ROOT / "experiments/external_gym/results/actors.json"
NAMED = [("Quarter pace", LINEAR, "0.25"), ("Full-pace", LINEAR, "1")]


def server(**options):
    with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
        return Server(("127.0.0.1", 0), **options)


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "demo.py"), *map(str, args)], text=True, capture_output=True)


class NamedOpponentTests(unittest.TestCase):
    def test_order_and_identity_are_independent_of_display_order(self):
        original, baseline = lineup_for(5, "tiers")
        self.assertNotIn("named_opponents", baseline)
        self.assertEqual(baseline["series_identity"], "72d3bdce99e0f7b4459ffda3292158997f0781672716c23ebb19a39aa460321d")
        models, catalog = lineup_for(5, "tiers", checkpoint=SINGLE, add_opponents=NAMED)
        self.assertEqual(catalog["named_opponents"], ["Quarter pace", "Full-pace"])
        self.assertEqual(catalog["opponents"][:3], baseline["opponents"])
        self.assertEqual(catalog["opponents"][3]["id"], catalog["local_opponent"])
        self.assertEqual({k: models[k] for k in original}, original)
        for (name, path, key), row in zip(NAMED, catalog["opponents"][-2:]):
            weights, selected = local_checkpoint(path, key, 5)
            self.assertEqual(models[name], weights)
            self.assertEqual(row, {**selected, "id": name, "label": name})
            provenance = catalog["policy_provenance"][name]
            self.assertEqual(provenance["model_sha256"], selected["checkpoint"]["model_sha256"])
            self.assertEqual(provenance["checkpoint_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual((provenance["file"], provenance["key"]), (path.name, key))
        _, reverse = lineup_for(5, "tiers", checkpoint=SINGLE, add_opponents=NAMED[::-1])
        self.assertEqual(catalog["series_identity"], reverse["series_identity"])
        self.assertEqual(reverse["named_opponents"], catalog["named_opponents"][::-1])

    def test_invalid_names_collisions_and_checkpoint_selection(self):
        cases = [
            ([("One",)], "NAME PATH"), ([("One", LINEAR, "1", "other")], "NAME PATH"),
            ([("One", LINEAR)], "optional KEY"), ([("One", LINEAR, "absent")], "optional KEY"),
            ([("reference", SINGLE)], "reserved"), ([("LOCAL", SINGLE)], "reserved"),
            ([("Veteran", SINGLE)], "in use"), ([("constructor", SINGLE)], "reserved"),
            ([("Initial", SINGLE)], "reserved"), ([("Trained weights", SINGLE)], "reserved"),
            ([("Scale_100", SINGLE)], "reserved"), ([("lower_midpoint", SINGLE)], "reserved"),
            ([("local-" + "a" * 64, SINGLE)], "reserved"),
            ([("Quarter pace", SINGLE), ("Quarter Pace", SINGLE)], "in use"),
            ([("One/Two", SINGLE)], "NAME"), ([("trailing ", SINGLE)], "NAME"),
            ([("also  ambiguous", SINGLE)], "NAME"), ([("x" * 81, SINGLE)], "NAME"),
        ]
        for specs, message in cases:
            with self.subTest(specs=specs), self.assertRaisesRegex(ValueError, message):
                lineup_for(5, "tiers", add_opponents=specs)
        with self.assertRaisesRegex(ValueError, "already in use"):
            lineup_for(5, "tiers", checkpoint=SINGLE, add_opponents=[("Local checkpoint", SINGLE)])
        with self.assertRaisesRegex(ValueError, "rules version"):
            lineup_for(3, "legacy", add_opponents=[("One", SINGLE)])
        self.assertIn("NAME PATH", cli("--add-opponent", "Solo", "--play", "Solo").stderr)

    def test_restart_and_same_name_changed_weights(self):
        first = server(add_opponents=NAMED)
        changed = server(add_opponents=[("Quarter pace", LINEAR, "0.5"), NAMED[1]])
        match = first.add_match({"opponent": "Quarter pace", "seed": 17, "reference_side": 1})
        match.advance(0)
        replay = match.replay()
        self.assertTrue(first.replay_request(replay)["can_continue"])
        self.assertFalse(changed.replay_request(replay)["can_continue"])
        self.assertNotEqual(first.catalog["series_identity"], changed.catalog["series_identity"])
        compared = changed.replay_comparison(replay, 1, "Quarter pace",
                                               changed.catalog["policy_provenance"]["Quarter pace"]["model_sha256"])
        self.assertEqual(compared["policy"], "Quarter pace")
        self.assertEqual(compared["choices"], match.compare(1, "Quarter pace", changed.models)["choices"])
        restored = server(add_opponents=NAMED[::-1])
        resumed = restored.match(restored.replay_request(replay, continue_live=True)["id"])
        while not match.game.done:
            self.assertEqual(match.advance(None), resumed.advance(None))

    def test_cli_play_and_portable_series_with_named_and_singular_flags(self):
        options = ["--add-opponent", "Quarter pace", LINEAR, "0.25", "--add-opponent", "Sample", SINGLE]
        with TemporaryDirectory() as folder:
            replay_path, series_path = Path(folder) / "game.json", Path(folder) / "series.json"
            done = cli(*options, "--checkpoint", LINEAR, "--policy-key", "1", "--play", "Quarter pace",
                       "--reference-side", 1, "--seed", 17, "--output", replay_path)
            self.assertEqual(done.returncode, 0, done.stderr)
            replay = json.loads(replay_path.read_text())
            self.assertEqual(replay["opponent"], "Quarter pace")
            self.assertTrue(verify_replay(replay).done)
            self.assertEqual(cli("--verify", replay_path).returncode, 0)
            self.assertIn("weights embedded", cli("--verify", replay_path, *options).stderr)
            run = cli(*options, "--series", "Quarter pace", "Sample", "--seed", 17, "--output", series_path)
            self.assertEqual(run.returncode, 0, run.stderr)
            s = json.loads(series_path.read_text())
            self.assertEqual(s["opponents"], ["Quarter pace", "Sample"])
            self.assertEqual([(g["opponent"], g["reference_side"]) for g in s["fixtures"][0]["games"]],
                             [(name, side) for name in s["opponents"] for side in (0, 1)])
            self.assertIn("Verified 4 games", cli(*options, "--verify-series", series_path).stdout)
            self.assertNotEqual(cli("--verify-series", series_path).returncode, 0)
            self.assertNotEqual(cli(*options, "--checkpoint", SINGLE, "--verify-series", series_path).returncode, 0)
            self.assertIn("Verified 4 games", cli(*options, "--checkpoint", SINGLE, "--verify-series", series_path,
                                                   "--participants-only").stdout)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for the Gym actor")
    def test_mixed_network_linear_named_series_and_focal_override(self):
        options = ["--reference-checkpoint", LINEAR, "--reference-key", "0.75",
                   "--add-opponent", "Gym Model", ACTORS, "516101:trained",
                   "--add-opponent", "Linear Model", LINEAR, "0.25"]
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "mixed.json"
            run = cli(*options, "--series", "Gym Model", "Linear Model", "--seed", 88, "--output", dest)
            self.assertEqual(run.returncode, 0, run.stderr)
            policies = json.loads(dest.read_text())["policies"]
            self.assertEqual(policies["Gym Model"]["type"], "numpy_tanh_v1")
            self.assertEqual(policies["Gym Model"]["stage"], "trained")
            self.assertEqual(policies["Linear Model"]["type"], "linear")
            self.assertEqual(policies["reference"]["key"], "0.75")
            self.assertIn("Verified 4 games", cli(*options, "--verify-series", dest).stdout)


if __name__ == "__main__":
    unittest.main()
