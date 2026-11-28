import contextlib
import io
import json
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    from . import run
except ModuleNotFoundError as error:
    if error.name not in ("numpy", "gymnasium"):
        raise
    run = None


@unittest.skipIf(run is None, "optional Gymnasium learner dependencies")
class TrainingLayoutTests(unittest.TestCase):
    def test_only_layout_changes_in_the_existing_assignment_schedule(self):
        for bank in ([0], [27, 19, 35], [17, 19, 23, 27, 2**32 - 1]):
            with self.subTest(bank=bank):
                original = run.Learner(516101)
                custom = run.Learner(516101)
                counts = Counter()
                for update in range(1, run.UPDATES + 1):
                    old = [row for _, batch in original.assignments(2, update) for row in batch]
                    new = [row for _, batch in custom.assignments(2, update, bank) for row in batch]
                    self.assertEqual([r[1:] for r in old], [r[1:] for r in new])
                    counts.update(row[0] for row in new)
                self.assertEqual(set(counts), set(bank))
                self.assertLessEqual(max(counts.values()) - min(counts.values()), 1)
                self.assertEqual(sum(counts.values()), run.BATCH * run.UPDATES)

    def test_fit_records_bank_and_rejects_reuse_with_a_different_schedule(self):
        from demo import lineup_for
        schedule = patch.multiple(run, UPDATES=2, BATCH=8, EVAL_MAPS=2, EVAL_SEEDS=1)
        with tempfile.TemporaryDirectory() as tmp, schedule, contextlib.redirect_stdout(io.StringIO()):
            path = Path(tmp)
            args = ["--output", tmp, "--workers", "1"]
            bank = ["--training-layout", "19", "--training-layout", "27"]
            run.main(["run", *args, *bank])
            before = {p.name: p.read_bytes() for p in path.iterdir()}
            self.assertEqual(json.loads(before["fit.json"])["training_layouts"], [19, 27])
            self.assertEqual(json.loads(before["fit.json"])["training_counts"]["complete_games"], 48)
            report = json.loads(before["evaluation.json"])
            self.assertEqual(report["training_layouts"], [19, 27])
            self.assertEqual(report["layouts"], [720000, 720001])
            self.assertNotIn("primary_passed", report)
            self.assertIn("replica", report["uncertainty_scope"])
            self.assertIn("geometry may recur", report["uncertainty_scope"])
            lineup_for(5, "scales", reference_checkpoint=path / "actors.json", reference_key="516101:trained")
            run.main(["fit", *args, *bank])
            run.main(["evaluate", *args])
            with patch.object(run, "Learner", side_effect=AssertionError("training started")):
                for flags in ([], ["--training-layout", "27"], ["--training-layout", "27", "--training-layout", "19"]):
                    with self.assertRaisesRegex(ValueError, "output directory"):
                        run.main(["fit", *args, *flags])
            self.assertEqual(before, {p.name: p.read_bytes() for p in path.iterdir()})

    def test_evaluate_checks_recorded_layout_bank_before_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for bad in (None, [], [False], [17, 17], [720015]):
                with self.subTest(bad=bad):
                    fit = {"protocol_sha256": run.sha(run.HERE / "protocol.rst"), "replica_seeds": [42],
                           "training_layouts": bad}
                    (path / "fit.json").write_text(json.dumps(fit))
                    pack = {"fit_sha256": run.sha(path / "fit.json"), "actors": {"42": {}}}
                    (path / "actors.json").write_text(json.dumps(pack))
                    with self.assertRaisesRegex(ValueError, "layout"):
                        run.evaluate(path, None)
            self.assertFalse((path / "evaluation.json").exists())

    def test_invalid_flags_and_old_fit_are_rejected_before_training(self):
        no_training = patch.object(run, "Learner", side_effect=AssertionError("training started"))
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()), no_training:
            path = Path(tmp)
            with self.assertRaises(SystemExit):
                run.main(["fit", "--training-layout", "27"])
            for opts in (["fit", "--training-layout", "-1"], ["fit", "--training-layout", str(2**32)],
                         ["fit", "--training-layout", "720000"], ["run", "--training-layout", "720015"],
                         ["fit", "--training-layout", "3", "--training-layout", "3"],
                         ["evaluate", "--training-layout", "3"]):
                with self.subTest(opts=opts), self.assertRaises(SystemExit):
                    run.main([*opts, "--output", tmp, "--workers", "1"])
            self.assertEqual(list(path.iterdir()), [])
            (path / "fit.json").write_text(json.dumps({"replica_seeds": run.REPLICAS}))
            with self.assertRaisesRegex(ValueError, "output directory"):
                run.main(["fit", "--training-layout", "27", "--workers", "1", "--output", tmp])
