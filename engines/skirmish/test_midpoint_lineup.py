import csv
from collections import Counter
from pathlib import Path
import unittest

import calibrated_lineup
from demo import lineup_for
import midpoint_lineup
from spectator_policies import model_provenance


class MidpointLineupTests(unittest.TestCase):
    def test_models_labels_and_provenance(self):
        parents, original = lineup_for(5, "tiers")
        models, catalog = lineup_for(5, "midpoints")
        self.assertEqual(original["series_identity"], "72d3bdce99e0f7b4459ffda3292158997f0781672716c23ebb19a39aa460321d")
        self.assertNotEqual(original["series_identity"], catalog["series_identity"])
        self.assertEqual({k: models[k] for k in parents}, parents)
        self.assertEqual([r["label"] for r in catalog["opponents"]],
                         ["Rookie", "Lower midpoint", "Regular", "Upper midpoint", "Veteran"])
        for name, (left, right) in midpoint_lineup.PARENTS.items():
            self.assertEqual(models[name], tuple((a+b)/2 for a,b in zip(parents[left], parents[right])))
        for key, metadata in catalog["policy_provenance"].items():
            self.assertEqual(metadata["model_sha256"], model_provenance(models[key])["model_sha256"])
            expected = midpoint_lineup.MIDPOINTS_SHA256 if key in midpoint_lineup.PARENTS else calibrated_lineup.POLICIES_SHA256
            self.assertEqual(metadata["checkpoint_sha256"], expected)
        with self.assertRaisesRegex(ValueError, "requires rules v5"):
            lineup_for(4, "midpoints")

    def test_workshop_counts_match_all_recorded_seats(self):
        _, catalog = lineup_for(5, "midpoints")
        with (midpoint_lineup.STUDY / "results" / "matches.csv").open() as file:
            rows = [row for row in csv.DictReader(file) if row["arena"].startswith("workshop-v2-")]
        per_layout = Counter(r["arena"] for r in rows)
        self.assertEqual(len(per_layout), catalog["study"]["held_out_layouts"])
        self.assertEqual(len(per_layout), 24)
        self.assertEqual(set(per_layout.values()), {16})
        for policy in catalog["opponents"]:
            outcomes = Counter(row[f"{policy['id']}_ref{side}"] for row in rows for side in (0, 1))
            self.assertEqual((policy["losses"], policy["draws"], policy["wins"], policy["games"]),
                             (outcomes["W"], outcomes["D"], outcomes["L"], 768))

    def test_custom_reference_clears_all_five_pairings(self):
        checkpoint = Path(__file__).parent / "experiments/local_checkpoint_v5/results/candidate.json"
        _, catalog = lineup_for(5, "midpoints", reference_checkpoint=checkpoint)
        self.assertNotIn("study", catalog)
        self.assertEqual(len(catalog["opponents"]), 5)
        for row in catalog["opponents"]:
            self.assertTrue({"wins", "draws", "losses", "games"}.isdisjoint(row))
        self.assertEqual(catalog["policy_provenance"]["reference"]["checkpoint_sha256"],
                         catalog["reference"]["checkpoint"]["file_sha256"])
