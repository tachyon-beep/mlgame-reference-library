import csv
import unittest
from collections import Counter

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
