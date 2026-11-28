import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    from . import run
except ModuleNotFoundError as error:
    if error.name not in ("gymnasium", "numpy"):
        raise
    run = None


@unittest.skipIf(run is None, "optional Gymnasium learner dependencies")
class CustomReplicaTests(unittest.TestCase):
    def test_custom_fit_evaluation_and_repeatable_player_identity(self):
        from demo import lineup_for
        with tempfile.TemporaryDirectory() as folder, patch.multiple(run, UPDATES=2, BATCH=8,
                EVAL_MAPS=2, EVAL_SEEDS=1), contextlib.redirect_stdout(io.StringIO()):
            out = Path(folder)
            flags = ["--output", folder, "--workers", "1"]
            run.main(["run", "--replica-seed", "42", *flags])
            files = {name: (out/name).read_bytes() for name in ("fit.json", "actors.json", "evaluation.json")}
            self.assertEqual(json.loads(files["fit.json"])["replica_seeds"], [42])
            result = json.loads(files["evaluation.json"])
            self.assertEqual(result["replica_seeds"], [42])
            self.assertNotIn("primary_passed", result)
            self.assertIn("fixed", result["uncertainty_scope"])
            for opponent in result["metrics"].values():
                self.assertEqual(opponent["trained"]["games"], 4)
                self.assertEqual(len(opponent["trained_minus_initial"]["per_replica"]), 1)
            models, cat = lineup_for(5, "scales", reference_checkpoint=out/"actors.json", reference_key="42:trained")
            self.assertEqual(cat["reference"]["checkpoint"]["key"], "42:trained")
            stock, _ = lineup_for(5, "scales")
            self.assertEqual(models["scale_100"], stock["scale_100"])
            run.main(["fit", "--replica-seed", "42", *flags])
            run.main(["evaluate", *flags])
            for name, data in files.items():
                self.assertEqual(data, (out/name).read_bytes())
            for opts in (["fit"], ["fit", "--replica-seed", "43"]):
                with self.assertRaisesRegex(ValueError, "output directory"):
                    run.main([*opts, *flags])
            for name, data in files.items():
                self.assertEqual(data, (out/name).read_bytes())

    def test_cli_rejects_invalid_or_duplicate_seeds_before_training(self):
        with patch.object(run, "fit", side_effect=AssertionError("training started")), contextlib.redirect_stderr(io.StringIO()):
            for flags in (["fit","--replica-seed","-1"], ["fit","--replica-seed",str(2**53)],
                          ["fit","--replica-seed","5","--replica-seed","6"], ["evaluate","--replica-seed","5"],
                          ["fit","--replica-seed","123","--output",str(run.HERE/"results")]):
                with self.subTest(flags=flags), self.assertRaises(SystemExit):
                    run.main(flags)

    def test_safe_seed_boundaries_are_valid_actor_keys(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(run, "fit") as fit:
            for seed in (0, 2**53-1):
                run.main(["fit", "--replica-seed", str(seed), "--output", folder, "--workers", "1"])
                fit.assert_called_with(Path(folder), None, (seed,), None)

    def test_evaluation_rejects_unmatched_or_duplicate_recorded_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            for ids, keys in (([1,1], ["1"]), ([1], ["2"]), ([True],["1"])):
                (out/"fit.json").write_text(json.dumps({"replica_seeds":ids, "protocol_sha256":run.sha(run.HERE/"protocol.rst")}))
                (out/"actors.json").write_text(json.dumps({"fit_sha256":run.sha(out/"fit.json"), "actors":dict.fromkeys(keys)}))
                with self.subTest(ids=ids), self.assertRaisesRegex(ValueError, "replica"):
                    run.evaluate(out, None)

    def test_conflicting_fit_does_not_replace_previously_published_data(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fit.json"
            run.save(path, {"one": 1})
            original = path.read_bytes()
            run.save(path, {"one": 1})
            with self.assertRaisesRegex(ValueError, "output directory"):
                run.save(path, {"one": 2})
            self.assertEqual(path.read_bytes(), original)

    def test_second_cli_cannot_enter_during_failed_fit_and_next_cli_can_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            flags = ["fit", "--output", folder, "--workers", "1", "--replica-seed", "41"]
            def pause(*args):
                competing = subprocess.run([sys.executable, "-m", "experiments.external_gym.run",
                                            "evaluate", "--output", folder, "--workers", "1"],
                                           capture_output=True, text=True)
                self.assertNotEqual(competing.returncode, 0)
                self.assertIn("already in use", competing.stderr)
                self.assertNotIn("Traceback", competing.stderr)
                raise RuntimeError("simulated interruption")
            with patch.object(run, "fit", side_effect=pause), self.assertRaisesRegex(RuntimeError, "interruption"):
                run.main(flags)
            self.assertEqual(list(Path(folder).iterdir()), [])
            with patch.object(run, "fit") as retry:
                run.main(flags)
                retry.assert_called_once()
