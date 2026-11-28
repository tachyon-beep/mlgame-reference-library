"""Exercise the distribution using new Python processes in an extracted directory."""

import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from scripts.bundle_demo import CORE, FOLDER, GYM, ROOT, build_bundle


class OfflineBundleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)

    def unpack(self, guest):
        name = "guest" if guest else "tiers"
        first = self.temp / (name + ".zip")
        second = self.temp / (name + "-again.zip")
        build_bundle(first, include_gym=guest)
        build_bundle(second, include_gym=guest)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        shipped = ROOT / "dist" / ("stand-off-demo-gym.zip" if guest else "stand-off-demo.zip")
        self.assertTrue(first.read_bytes() == shipped.read_bytes(), f"Rebuild the published {shipped.name}")
        with ZipFile(first) as archive:
            expected = (*CORE, *(GYM if guest else ()), "START-HERE.txt")
            self.assertEqual(
                archive.namelist(), sorted(f"{FOLDER}/{path}" for path in expected)
            )
            for path in archive.namelist():
                self.assertNotIn(os.fsencode(ROOT), archive.read(path))
            archive.extractall(self.temp / name)
        return self.temp / name / FOLDER

    def run_demo(self, folder, *args, python=None, success=True):
        # Ignore PYTHONPATH and user packages. -S also excludes system packages
        # in core-only tests. Run from outside both the extraction and checkout.
        flags = ["-E", "-s"] if python else ["-E", "-s", "-S"]
        result = subprocess.run(
            [python or sys.executable, *flags, folder / "demo.py", *args],
            cwd=self.temp,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def verify_sizes(self, folder, replay, python=None):
        self.assertTrue(replay["decisions"][-1]["state"]["done"])
        original = len(replay["decisions"])
        for length in (original, 2):
            with self.subTest(decisions=length):
                sample = dict(replay, decisions=replay["decisions"][:length])
                path = self.temp / "verify.json"
                path.write_text(json.dumps(sample))
                out = self.run_demo(folder, "--verify", path, python=python)
                self.assertIn(f"Verified {length} decisions", out.stdout)

    def test_core_versions_and_default(self):
        core = self.unpack(False)
        for rules in (3, 4, 5):
            args = [] if rules == 5 else ["--rules-version", str(rules)]
            path = self.temp / f"v{rules}.json"
            self.run_demo(
                core, *args, "--play", "veteran", "--seed", "42", "--output", path
            )
            replay = json.loads(path.read_bytes())
            self.assertEqual(replay["rules_version"], rules)
            self.verify_sizes(core, replay)
        with gzip.open(ROOT / "testdata/v2-veteran-79.json.gz", "rt") as src:
            self.verify_sizes(core, json.load(src))

    def test_packaged_checkpoint_presentation_seeds(self):
        folder = self.unpack(False)
        candidate = folder / "experiments/local_checkpoint_v5/results/candidate.json"
        for seed, winners in (("3970000002", (1, None)), ("3970000000", (0, 1))):
            for opponent, winner in zip(("local", "veteran"), winners):
                with self.subTest(seed=seed, opponent=opponent):
                    path = self.temp / f"{opponent}-{seed}.json"
                    self.run_demo(folder, "--checkpoint", candidate, "--play", opponent,
                                  "--seed", seed, "--output", path)
                    replay = json.loads(path.read_bytes())
                    self.assertEqual(replay["decisions"][-1]["state"]["winner"], winner)
                    self.verify_sizes(folder, replay)

    def test_calibrated_tiers_legacy_and_observation(self):
        core = self.unpack(False)
        for lineup, opponents in [
            ("tiers", ("rookie", "regular", "veteran")),
            ("legacy", ("rookie", "veteran")),
        ]:
            for opponent in opponents:
                with self.subTest(lineup=lineup, opponent=opponent):
                    path = self.temp / f"{lineup}-{opponent}.json"
                    args = [] if lineup == "tiers" else ["--lineup", lineup]
                    self.run_demo(
                        core,
                        *args,
                        "--play",
                        opponent,
                        "--seed",
                        "41",
                        "--output",
                        path,
                    )
                    replay = json.loads(path.read_bytes())
                    self.assertEqual(replay["opponent"], opponent)
                    self.verify_sizes(core, replay)
                    record = self.run_demo(core, "--verify", path, "--observation", "1")
                    observation = json.loads(record.stdout)
                    self.assertEqual(
                        observation["actions"], replay["decisions"][0]["legal"]
                    )
                    self.assertEqual(
                        sum(observation["action_mask"]), len(observation["actions"])
                    )
                    self.assertEqual(len(observation["features"]), 48)
                    self.assertTrue(
                        all(len(row) == 32 for row in observation["features"])
                    )

    @unittest.skipUnless(
        os.environ.get("BUNDLE_NUMPY_PYTHON"),
        "set BUNDLE_NUMPY_PYTHON for optional lineup",
    )
    def test_network_both_stages_and_embedded_verification_in_core(self):
        python = os.environ["BUNDLE_NUMPY_PYTHON"]
        guest = self.unpack(True)
        core = self.unpack(False)
        for stage in ("initial", "trained"):
            path = self.temp / f"guest-{stage}.json"
            self.run_demo(
                guest,
                "--lineup",
                "gym",
                "--play",
                stage,
                "--seed",
                "41",
                "--output",
                path,
                python=python,
            )
            replay = json.loads(path.read_bytes())
            self.assertEqual(replay["opponent"], stage)
            self.verify_sizes(core, replay, python)
            out = self.run_demo(core, "--verify", path, success=False)
            self.assertIn("require NumPy", out.stderr)
            self.assertNotIn("Traceback", out.stderr)
        out = self.run_demo(
            core, "--lineup", "gym", "--play", "trained", python=python, success=False
        )
        self.assertNotIn("Traceback", out.stderr)
        self.assertIn("Gym", out.stderr)

    def test_extracted_gym_trainer_and_held_out_rollout(self):
        python = os.environ.get("BUNDLE_NUMPY_PYTHON", sys.executable)
        folder = self.unpack(True)
        command = [python, "-E", "-s", "-B", "-c"]
        installed = subprocess.run(command + [
            "from importlib.util import find_spec; import sys; "
            "sys.exit(0 if all(find_spec(p) for p in ('gymnasium', 'numpy')) else 1)"
        ], cwd=folder)
        if installed.returncode:
            self.skipTest("optional Gymnasium and NumPy are needed for the training rollout")
        # Exercise a registered training batch and one held-out fixture group.
        # The full 13,824-game reproduction is an explicit release rehearsal.
        smoke = """
import json
from pathlib import Path
from experiments.external_gym import run
import gymnasium_env

assert run.HERE == Path.cwd() / "experiments/external_gym"
assert Path(gymnasium_env.__file__).resolve().parent == Path.cwd()
learner = run.Learner(run.REPLICAS[0])
batch = learner.assignments(0, 1)[0]
gradients, outcomes, counts = run.batch_gradient(batch)
assert len(outcomes) == counts["complete_games"] == 8
assert any(g.any() for g in gradients)
records, counts = run.eval_group((learner.actor.params, 720000, 311000000, "reference"))
assert counts["complete_games"] == len(records) * 2 == 24
fit = json.loads((run.HERE / "results/fit.json").read_text())
assert run.sha(run.HERE / "protocol.rst") == fit["protocol_sha256"]
"""
        result = subprocess.run(command + [smoke], cwd=folder, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
