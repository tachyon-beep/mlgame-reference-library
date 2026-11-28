import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import calibrated_lineup as release
from policy_packs import load_policies


class CalibratedLineupTests(unittest.TestCase):
    def test_unchanged_source_and_reference_perspective(self):
        models, catalog = release.load_lineup()
        original = load_policies(rules_version=5)
        self.assertEqual(set(original), {"rookie", "reference", "veteran"})
        self.assertEqual({k: models[k] for k in original}, original)
        self.assertNotIn(models["regular"], original.values())
        self.assertEqual(release.regular_policy(), models["regular"])
        self.assertEqual(catalog["study"]["counts_perspective"], "reference")
        expected = [("rookie", 946, 1906, 220), ("regular", 497, 1768, 807), ("veteran", 188, 1617, 1267)]
        self.assertEqual(
            [(r["id"], r["wins"], r["draws"], r["losses"]) for r in catalog["opponents"]], expected
        )
        self.assertEqual([r["games"] for r in catalog["opponents"]], [3072] * 3)

    def test_mismatched_evidence_fails(self):
        with TemporaryDirectory() as temporary:
            study = Path(temporary)
            (study / "results").mkdir()
            shutil.copy(release.STUDY / "protocol.rst", study / "protocol.rst")
            shutil.copy(release.STUDY / "results" / "policies.json", study / "results" / "policies.json")
            (study / "results" / "evaluation.json").write_text("{}")
            with (
                patch.object(release, "STUDY", study),
                self.assertRaisesRegex(ValueError, "checksum differs"),
            ):
                release.regular_policy()
