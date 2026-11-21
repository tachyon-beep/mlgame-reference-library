import csv
import importlib.util
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from demo import lineup_for
from scale_lineup import PACK_SHA256, STUDY
from spectator_policies import local_checkpoint


class ScaleLineupTests(unittest.TestCase):
    def test_scorecard_and_model_match_the_fixed_board_ledger_and_external_pack(self):
        models, catalog = lineup_for(5, "scales")
        parents, baseline = lineup_for(5, "tiers")
        self.assertEqual(catalog["study"]["held_out_seeds"], 512)
        self.assertEqual(models["reference"], parents["reference"])
        self.assertEqual(models["scale_100"], parents["veteran"])
        self.assertEqual(catalog["policy_provenance"]["reference"], baseline["policy_provenance"]["reference"])
        with (STUDY / "results/matches.csv").open(newline="") as stream:
            totals = Counter((r["scale"], r["outcome"]) for r in csv.DictReader(stream) if r["arena"] == "demo")
        self.assertEqual([row["weight_scale"] for row in catalog["opponents"]], [0, 0.25, 0.5, 0.75, 1])
        for opponent in catalog["opponents"]:
            key = f'{opponent["weight_scale"]:g}'
            model, entry = local_checkpoint(STUDY / "results/policies.json", key, 5)
            self.assertEqual(model, models[opponent["id"]])
            provenance = catalog["policy_provenance"][opponent["id"]]
            self.assertEqual(provenance["checkpoint_sha256"], PACK_SHA256)
            self.assertEqual(provenance["model_sha256"], entry["checkpoint"]["model_sha256"])
            self.assertEqual((opponent["losses"], opponent["draws"], opponent["wins"]),
                             tuple(totals[key, code] for code in "WDL"))
            self.assertEqual(opponent["games"], 1024)

    def test_custom_reference_has_no_fixed_board_rates(self):
        _, catalog = lineup_for(5, "scales", reference_checkpoint=STUDY / "results/policies.json",
                                reference_key="0.25")
        self.assertNotIn("study", catalog)
        for row in catalog["opponents"]:
            self.assertTrue({"wins", "draws", "losses", "games"}.isdisjoint(row))
        with self.assertRaisesRegex(ValueError, "requires rules v5"):
            lineup_for(4, "scales")

@unittest.skipUnless(importlib.util.find_spec("numpy"), "Gym actor loading requires NumPy")
class ExhibitionScorecardTests(unittest.TestCase):
    study = STUDY.parent / "external_gym"
    actors = study / "results/actors.json"
    key = "516101:trained"

    def test_all_five_counts_match_the_frozen_manifest_with_reference_perspective(self):
        _, catalog = lineup_for(5, "scales", reference_checkpoint=self.actors, reference_key=self.key)
        self.assertIn("games", catalog["opponents"][0])
        self.assertEqual(catalog["series_identity"], "080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a")
        report = json.loads((self.study / "exhibition_difficulty/results/benchmark.json").read_text())
        self.assertEqual(catalog["study"]["held_out_seeds"], report["held_out_seeds"])
        for row in catalog["opponents"]:
            measured = report["opponents"][row["id"]]
            self.assertEqual(measured["model_sha256"], catalog["policy_provenance"][row["id"]]["model_sha256"])
            self.assertEqual((row["wins"], row["draws"], row["losses"]),
                             (measured["reference_wins"], measured["draws"], measured["opponent_wins"]))
            self.assertEqual(row["games"], 2 * report["held_out_seeds"])

    def test_parameter_identity_survives_repack_and_extra_opponents(self):
        pack = json.loads(self.actors.read_text())
        pack["actors"] = {"123": {"initial": pack["actors"]["516101"]["trained"]}}
        with tempfile.TemporaryDirectory() as directory:
            renamed = Path(directory) / "renamed.json"
            renamed.write_text(json.dumps(pack))
            _, catalog = lineup_for(5, "scales", reference_checkpoint=renamed, reference_key="123:initial",
                                    add_opponents=[("Extra", STUDY / "results/policies.json", "0")])
        stock, extra = catalog["opponents"][:-1], catalog["opponents"][-1]
        self.assertTrue(all("games" in r for r in stock))
        self.assertEqual(extra["id"], "Extra")
        self.assertNotIn("games", extra)

    def test_changed_parameters_under_same_key_do_not_get_rates(self):
        pack = json.loads(self.actors.read_text())
        pack["actors"]["516101"]["trained"][0][0][0] += 0.01
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / self.actors.name
            changed.write_text(json.dumps(pack))
            _, catalog = lineup_for(5, "scales", reference_checkpoint=changed, reference_key=self.key)
        self.assertNotIn("study", catalog)
        self.assertTrue(all("games" not in row for row in catalog["opponents"]))

    def test_mismatching_opponent_with_same_id_does_not_get_rates(self):
        from scale_lineup import load_lineup
        models, catalog = load_lineup()
        models["scale_25"] = models["scale_50"]
        with patch("demo._installed_lineup", return_value=(models, catalog)):
            _, catalog = lineup_for(5, "scales", reference_checkpoint=self.actors, reference_key=self.key)
        rows = {r["id"]: r for r in catalog["opponents"]}
        self.assertNotIn("games", rows["scale_25"])
        self.assertIn("games", rows["scale_50"])
