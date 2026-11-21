import hashlib
import importlib.util
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from engine import Game
from scale_checkpoint import scale_checkpoint
from spectator_policies import descriptor, local_checkpoint, model_provenance, probabilities


ROOT = Path(__file__).resolve().parent
LINEAR = ROOT / "artifacts/v5/policies.json"
ACTORS = ROOT / "experiments/external_gym/results/actors.json"


class CheckpointScaleTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.output = self.directory / "derived.json"

    def test_linear_source_hashes_bounds_and_single_entry_selection(self):
        source, original_info = local_checkpoint(LINEAR, "veteran", 5)
        for scale in (0, 0.25, 1):
            with self.subTest(scale=scale):
                path = self.directory / f"linear-{scale}.json"
                info = scale_checkpoint(LINEAR, path, scale=scale, policy_key="veteran")
                doc = json.loads(path.read_bytes())
                actual, actual_info = local_checkpoint(path, None, 5)
                self.assertEqual(set(doc["policies"]), {"veteran"})
                self.assertEqual(doc["policies"]["veteran"], {"weights": list(actual)})
                self.assertNotIn("training_sha256", doc)
                self.assertEqual(actual, tuple(float(scale) * w for w in source))
                self.assertEqual(doc["features"], json.loads(LINEAR.read_bytes())["features"])
                self.assertEqual(doc["derivation"]["source_file_sha256"], hashlib.sha256(LINEAR.read_bytes()).hexdigest())
                self.assertEqual(doc["derivation"]["source_model_sha256"], original_info["checkpoint"]["model_sha256"])
                self.assertEqual(doc["derivation"]["source_key"], info["key"])
                self.assertEqual(doc["derivation"]["scale"], scale)
                self.assertEqual(info["output_model_sha256"], actual_info["checkpoint"]["model_sha256"])
                self.assertEqual(info["output_file_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        # A second derivation identifies its immediate, already-scaled source.
        prior = self.directory / "linear-0.25.json"
        info = scale_checkpoint(prior, self.output, scale=0.5)
        self.assertEqual(info["source_file_sha256"], hashlib.sha256(prior.read_bytes()).hexdigest())
        self.assertEqual(local_checkpoint(self.output, None, 5)[0], tuple(0.125 * w for w in source))

    def test_standalone_cli_on_single_entry_v3_without_site_packages(self):
        src = ROOT / "experiments/challenger-results/challenger.json"
        run = subprocess.run([sys.executable, "-S", str(ROOT / "scale_checkpoint.py"), str(src),
                              "--scale", "1", "--output", str(self.output)], check=True, capture_output=True, text=True)
        info = json.loads(run.stdout)
        self.assertEqual(info["rules_version"], 3)
        self.assertEqual(info["source_model_sha256"], info["output_model_sha256"])
        old, _ = local_checkpoint(src, None, 3)
        new, _ = local_checkpoint(self.output, info["key"], 3)
        self.assertEqual(old, new)

    def test_invalid_scale_schema_selection_and_in_place_names(self):
        for value in (True, math.nan, math.inf, -math.inf, -0.001, 1.001, "0.5"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                scale_checkpoint(LINEAR, self.output, scale=value, policy_key="veteran")
        for key in (None, "missing"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Select a checkpoint"):
                scale_checkpoint(LINEAR, self.output, scale=1, policy_key=key)
        data = json.loads(LINEAR.read_bytes())
        data["features"].reverse()
        malformed = self.directory / "wrong-order.json"
        malformed.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "features"):
            scale_checkpoint(malformed, self.output, scale=0, policy_key="veteran")
        source = self.directory / "source.json"
        source.write_bytes(LINEAR.read_bytes())
        alias = self.directory / "second-name.json"
        alias.hardlink_to(source)
        for destination in (source, alias):
            with self.assertRaisesRegex(ValueError, "different files"):
                scale_checkpoint(source, destination, scale=0.5, policy_key="veteran")
        self.assertEqual(source.read_bytes(), LINEAR.read_bytes())
        self.assertFalse(self.output.exists())

    def test_one_atomic_publication_and_cleanup_after_failed_readback(self):
        with patch("scale_checkpoint.local_checkpoint", side_effect=[
                local_checkpoint(LINEAR, "veteran", 5), ValueError("failed readback")]):
            with self.assertRaisesRegex(ValueError, "readback"):
                scale_checkpoint(LINEAR, self.output, scale=0.5, policy_key="veteran")
        self.assertEqual(list(self.directory.iterdir()), [])

        def write(scale):
            try:
                return scale_checkpoint(LINEAR, self.output, scale=scale, policy_key="veteran")
            except FileExistsError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [r for r in pool.map(write, (0.25, 0.75)) if r is not None]
        self.assertEqual(len(results), 1)
        got, _ = local_checkpoint(self.output, None, 5)
        self.assertEqual(results[0]["output_model_sha256"], model_provenance(got)["model_sha256"])
        self.assertEqual(list(self.directory.iterdir()), [self.output])

    def test_idempotent_export_verifies_existing_output_without_replacing_it(self):
        expected = scale_checkpoint(LINEAR, self.output, scale=0.5, policy_key="veteran")
        original = self.output.read_bytes()
        timestamp = self.output.stat().st_mtime_ns
        # Identical reruns also work in a directory where new writes are unavailable.
        with patch("scale_checkpoint.NamedTemporaryFile", side_effect=AssertionError("unexpected write")):
            actual = scale_checkpoint(LINEAR, self.output, scale=0.5, policy_key="veteran")
        self.assertEqual(expected, actual)
        self.assertEqual(self.output.stat().st_mtime_ns, timestamp)
        with self.assertRaises(FileExistsError):
            scale_checkpoint(LINEAR, self.output, scale=0.25, policy_key="veteran")
        self.assertEqual(self.output.read_bytes(), original)
        alias = self.directory / "link.json"
        alias.symlink_to(self.output)
        with self.assertRaises(FileExistsError):
            scale_checkpoint(LINEAR, alias, scale=0.5, policy_key="veteran")
        self.assertTrue(alias.is_symlink())

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy required for Gym pack inference")
    def test_real_gym_stages_preserve_hidden_layers_and_temper_only_logits(self):
        game = Game(seed=3, rules_version=5)
        for seed, stage in ((516101, "trained"), (516103, "initial")):
            key = f"{seed}:{stage}"
            original, _ = local_checkpoint(ACTORS, key, 5)
            matrix, bias, output = descriptor(original)["parameters"]
            before = [r["probability"] for r in probabilities(game, original)]
            for scale in (0, 0.5, 1):
                with self.subTest(key=key, scale=scale):
                    path = self.directory / f"{seed}-{stage}-{scale}.json"
                    info = scale_checkpoint(ACTORS, path, scale=scale, policy_key=key)
                    pack = json.loads(path.read_bytes())
                    self.assertEqual(set(pack["actors"]), {str(seed)})
                    self.assertEqual(set(pack["actors"][str(seed)]), {stage})
                    self.assertNotIn("fit_sha256", pack)
                    loaded, _ = local_checkpoint(path, None, 5)
                    desc = descriptor(loaded)
                    self.assertEqual(info["key"], key)
                    self.assertEqual(desc["replica_seed"], seed)
                    self.assertEqual(desc["stage"], stage)
                    self.assertEqual(desc["parameters"], [matrix, bias, [w * scale for w in output]])
                    self.assertEqual(desc["parameters_sha256"], info["output_model_sha256"])
                    self.assertEqual(desc["checkpoint_sha256"], info["output_file_sha256"])
                    if scale == 1:
                        self.assertEqual(info["source_model_sha256"], info["output_model_sha256"])
                    expected = [p ** scale for p in before]
                    for result, weight in zip(probabilities(game, loaded), expected, strict=True):
                        self.assertAlmostEqual(result["probability"], weight / sum(expected), places=12)
