import importlib.util
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from demo import main


ROOT = Path(__file__).resolve().parent
ACTORS = ROOT / "experiments/external_gym/results/actors.json"


class ExhibitionLauncherTests(unittest.TestCase):
    def cli(self, cwd, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "demo.py"), *map(str, args)],
                              cwd=cwd, capture_output=True)

    def test_conflicting_player_and_rules_are_explained(self):
        with tempfile.TemporaryDirectory() as tmp:
            for extra, message in ((["--reference-checkpoint", ACTORS], "fixed player"),
                                   (["--reference-key", "516101:trained"], "fixed player"),
                                   (["--rules-version", "4"], "rules v5")):
                with self.subTest(extra=extra):
                    result = self.cli(tmp, "--lineup", "exhibition", "--play", "scale_0", *extra)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(message, result.stderr.decode())
                    self.assertNotIn(b"Traceback", result.stderr)

    def test_missing_or_different_pack_has_a_release_specific_error(self):
        with tempfile.TemporaryDirectory() as tmp, patch("external_lineup.RESULTS", Path(tmp)):
            for message in ("use --lineup scales", "differs from the release"):
                with (self.subTest(message=message), patch.object(sys, "argv", ["demo.py", "--lineup", "exhibition"]),
                      redirect_stderr(StringIO()) as errors, self.assertRaises(SystemExit)):
                    main()
                self.assertIn("stand-off-demo-gym.zip", errors.getvalue())
                self.assertIn(message, errors.getvalue())
                (Path(tmp) / "actors.json").write_text("{}")

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "Gym inference requires NumPy")
    def test_canonical_replay_and_series_with_a_comparison_from_other_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            explicit = ["--lineup", "scales", "--reference-checkpoint", ACTORS, "--reference-key", "516101:trained"]
            shortcut = ["--lineup", "exhibition"]
            extra = ["--add-opponent", "NoHeight",
                     ROOT / "experiments/external_gym/height_input/results/ablated.json", "516101:trained"]
            for mode, args in (("play", ["--play", "scale_0", "--reference-side", "1"]),
                               ("series", ["--series", "scale_0", "NoHeight"])):
                files = []
                for name, options in (("explicit", explicit), ("shortcut", shortcut)):
                    output = folder / f"{mode}-{name}.json"
                    result = self.cli(tmp, *options, *extra, *args, "--seed", "974830023", "--output", output)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    files.append(output)
                self.assertEqual(files[0].read_bytes(), files[1].read_bytes())
            self.assertEqual(json.loads(files[1].read_bytes())["lineup"], "scales")
            result = self.cli(tmp, *shortcut, *extra, "--verify-series", files[1])
            self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "Gym inference requires NumPy")
    def test_training_stages_reproduce_explicit_fixture_from_other_directory(self):
        midpoint = ACTORS.parents[1] / "training_stages/results/midpoint.json"
        explicit = ["--lineup", "gym", "--reference-checkpoint", ACTORS, "--reference-key", "516101:trained",
                    "--add-opponent", "Halfway", midpoint, "516101:trained"]
        with tempfile.TemporaryDirectory() as tmp:
            reports = []
            for name, options in (("preset", ["--lineup", "training-stages"]), ("explicit", explicit)):
                output = Path(tmp) / (name + ".json")
                result = self.cli(tmp, *options, "--series", "initial", "Halfway", "--seed", "579140", "--output", output)
                self.assertEqual(result.returncode, 0, result.stderr)
                reports.append(output.read_bytes())
            self.assertEqual(reports[0], reports[1])
