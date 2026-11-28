"""Exercise the headless series CLI against the viewer's portable result format."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import main, verify_series

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "experiments/local_checkpoint_v5/results/candidate.json"
PARENTS = ROOT / "experiments/middle_v5/results/policies.json"


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "demo.py"), *map(str, args)], capture_output=True)


class HeadlessSeriesTests(unittest.TestCase):
    def test_matches_actual_chromium_download(self):
        # Captured with Download results after a complete two-midpoint fixture.
        browser = (ROOT / "testdata/browser-midpoints-series-876430000.json").read_bytes()
        headless = cli("--lineup", "midpoints", "--series", "lower_midpoint", "upper_midpoint",
                       "--seed", 876430000)
        self.assertEqual(headless.returncode, 0, headless.stderr)
        self.assertEqual(headless.stdout, browser)
        self.assertEqual(verify_series(json.loads(headless.stdout))["completed_games"], 4)

    def test_both_custom_seats_and_multiple_seeds(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "series.json"
            opts = ["--checkpoint", PACK, "--reference-checkpoint", PARENTS, "--reference-key", "regular"]
            result = cli("--series", "rookie", "local", "--seed", 42, "--seeds", 2, "--output", output, *opts)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(output.read_bytes())
            local = report["opponents"][1]
            self.assertTrue(local.startswith("local-"))
            self.assertEqual(report["policies"][local]["key"], "candidate")
            self.assertEqual(report["policies"]["reference"]["key"], "regular")
            self.assertEqual([fixture["seed"] for fixture in report["fixtures"]], [42, 43])
            self.assertEqual([g["reference_side"] for g in report["fixtures"][1]["games"]], [0, 1, 0, 1])
            self.assertEqual(report["completed_games"], 8)
            verify = cli("--verify-series", output, *opts)
            self.assertEqual(verify.returncode, 0, verify.stderr)

    def test_omitted_seed_and_count_and_largest_legal_seed(self):
        for first in (None, 2**53-1):
            args = ["--series", "veteran", "rookie"]
            if first is not None:
                args.extend(["--seed", first])
            result = cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            document = json.loads(result.stdout)
            self.assertEqual(document["planned_seeds"], 1)
            self.assertEqual(document["fixtures"][0]["seed"], document["first_seed"])
            self.assertTrue(0 <= document["first_seed"] < 2**53)
            if first is not None:
                self.assertEqual(document["first_seed"], first)

    def test_rejects_invalid_plans_modes_and_existing_output_before_simulating(self):
        base = ["--series", "rookie", "veteran"]
        with TemporaryDirectory() as folder:
            existing = Path(folder) / "already-present.json"
            existing.write_bytes(b"keep")
            invalid = [
                [*base, "--seed", "-1"], [*base, "--seeds", "0"], [*base, "--seeds", "25"],
                [*base, "--seed", str(2**53-1), "--seeds", "2"], [*base, "--arena", "demo"],
                [*base, "--reference-side", "0"], [*base, "--port", "8000"], [*base, "--play", "rookie"],
                [*base, "--output", str(existing)], ["--series", "rookie", "rookie"],
                ["--series", "reference", "rookie"], ["--series", "rookie", "local"], ["--seeds", "2"],
            ]
            for flags in invalid:
                with (self.subTest(flags=flags), patch.object(sys, "argv", ["demo.py", *flags]),
                      patch("demo.play_fixture", side_effect=AssertionError("Simulation started")),
                      redirect_stderr(StringIO()), redirect_stdout(StringIO()),
                      self.assertRaises(SystemExit) as error):
                    main()
                self.assertNotEqual(error.exception.code, 0)
            self.assertEqual(existing.read_bytes(), b"keep")
