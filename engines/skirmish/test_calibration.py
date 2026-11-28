"""Regression checks for fixed-policy calibration on paired match seeds."""
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from demo import lineup_for, play_fixture
from importlib.util import find_spec
from test_headless_series import cli, PACK


class CalibrationTests(unittest.TestCase):
    def test_custom_checkpoint_and_fixture_match_series(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "sample.json"
            result = cli("--checkpoint", PACK, "--calibrate", "local", "--seed", 17, "--seeds", 2,
                         "--target-band", ".21", ".29", "--output", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(output.read_bytes())
        models, catalog = lineup_for(5, "tiers", checkpoint=PACK)
        key = catalog["local_opponent"]
        results = [g for seed in (17, 18) for g in play_fixture(models, [key, "rookie"], seed, 5)["games"]
                   if g["opponent"] == key]
        for seat, name in enumerate(("west", "east")):
            counts = report["by_reference_seat"][name]
            for field, win in (("wins", "opponent"), ("draws", None), ("losses", "reference")):
                self.assertEqual(counts[field], sum(g["reference_side"] == seat and g["winner"] == win for g in results))
        self.assertEqual(report["pooled"]["outright_win_rate"], sum(g["winner"] == "opponent" for g in results) / 4)
        self.assertEqual(report["policies"][key], catalog["policy_provenance"][key])
        self.assertEqual(report["first_seed"], 17)
        self.assertEqual(report["last_seed"], 18)
        self.assertEqual(report["target_band"]["status"], "inconclusive")
        fixture = report["example"]
        self.assertEqual(fixture["decisions"], results[0]["decisions"])
        self.assertEqual(fixture["winner"], results[0]["winner"])
        self.assertEqual(parse_qs(urlsplit(fixture["viewer_path"]).query), {
            "opponent": [key], "seed": ["17"], "reference_side": ["0"], "series_identity": [catalog["series_identity"]]})

    def test_hoeffding_at_extremes_and_band_edges(self):
        from calibration import assess
        eps = math.sqrt(math.log(40) / (2 * 2048))
        for rate in (0., .25, 1.):
            ci, band = assess(rate, 2048, None)
            self.assertAlmostEqual(ci["lower"], max(0., rate-eps))
            self.assertAlmostEqual(ci["upper"], min(1., rate+eps))
            self.assertIsNone(band)
        for rate, band, status in ((.25,(.21,.29),"inside"), (0.,(.21,.29),"outside"),
                                   (.2,(.21,.29),"inconclusive"), (0.,(0.,eps),"inside"),
                                   (0.,(eps,.3),"inconclusive")):
            self.assertEqual(assess(rate, 2048, band)[1]["status"], status)
        interval, _ = assess(0., 1, None)
        self.assertEqual((interval["lower"], interval["upper"]), (0., 1.))

    def test_full_budget_counts_and_paired_radius(self):
        from calibration import evaluate
        models, catalog = lineup_for(5, "tiers")
        def fixture(models, opponent, seed, side, rules):
            winner = (None, "opponent")[side] if seed % 2 else "reference"
            return {"winner": winner, "rounds": 1, "decisions": 1, "reason": "fixture"}
        with patch("calibration._play", side_effect=fixture) as play:
            result = evaluate(models, catalog, "veteran", range(0, 2048), (.21, .29))
        self.assertEqual(play.call_count, 4096)
        self.assertEqual(result["pooled"], {"games": 4096, "wins": 1024, "losses": 2048,
                                           "draws": 1024, "outright_win_rate": .25})
        self.assertEqual(result["interval"]["seed_blocks"], 2048)
        self.assertEqual(result["target_band"]["status"], "inside")

    @unittest.skipUnless(find_spec("numpy"), "the optional Gym actor requires NumPy")
    def test_gym_actor_custom_reference_matches_viewer(self):
        from demo import Match
        pack = Path(__file__).resolve().parent / "experiments/external_gym/results/actors.json"
        result = cli("--lineup", "gym", "--reference-checkpoint", pack, "--reference-key", "516103:initial",
                     "--calibrate", "trained", "--seed", 731, "--seeds", 1)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        models, _ = lineup_for(5, "gym", reference_checkpoint=pack, reference_key="516103:initial")
        for side, name in enumerate(("west", "east")):
            match = Match("trained", 731, models, reference_side=side, rules_version=5)
            while not match.game.done:
                match.advance(None)
            field = "draws" if match.game.winner is None else ("losses" if side == match.game.winner else "wins")
            self.assertEqual(report["by_reference_seat"][name][field], 1)
        self.assertEqual(report["policies"]["reference"]["key"], "516103:initial")
        self.assertIsNone(report["target_band"])

    def test_invalid_inputs_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / "existing.json"
            existing.write_text("keep")
            args = ["--calibrate", "veteran", "--seed", 0, "--seeds", 1]
            for flags in (args[:-2], args[:2]+args[4:], [*args,"--target-band","nan",".29"],
                          [*args,"--target-band","1","0"], [*args,"--target-band","-0.01","0.2"],
                          [*args,"--seed",2**53-1,"--seeds",2], [*args,"--seeds",0], [*args,"--output",existing],
                          [*args,"--reference-side",0], [*args,"--arena","demo"], [*args,"--port",1],
                          ["--series","veteran","rookie","--target-band",0,1], ["--calibrate","reference",*args[2:]], ["--calibrate","",*args[2:]]):
                with self.subTest(flags=flags):
                    self.assertNotEqual(cli(*flags).returncode, 0)
            self.assertEqual(existing.read_text(), "keep")
