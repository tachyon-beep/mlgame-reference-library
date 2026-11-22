import contextlib
import io
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from .rollout import action_label, describe_actions, main
except ModuleNotFoundError as error:
    if error.name != "numpy":
        raise
    raise unittest.SkipTest("optional NumPy learner dependency") from error

from demo import export_observation
from engine import Game


class ObservationReportTests(unittest.TestCase):
    def test_cli_uses_legal_slots_and_preserves_default_json(self):
        observation = export_observation(Game(seed=11, rules_version=5), 1)
        nodes = {"dock": "East quay"}
        observation["node_labels"] = nodes
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "decision.json"

            def run(*args):
                output = io.StringIO()
                with patch.object(sys, "argv", ["rollout", "--observation", str(path), *args]):
                    with contextlib.redirect_stdout(output):
                        main()
                return output.getvalue()

            path.write_text(json.dumps(observation))
            result = json.loads(run())
            self.assertEqual(result["model_sha256"], "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3")
            self.assertEqual(result["checkpoint_sha256"], "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef")
            report = run("--show-actions")
            self.assertIn("Model SHA-256 " + result["model_sha256"], report)
            self.assertIn("Pack SHA-256 " + result["checkpoint_sha256"], report)
            self.assertIn("B1 · Move to East quay", report)
            self.assertIn("The pre-action observation does not include the recorded choice.", report)
            rows = [line.split() for line in report.splitlines() if line.strip()[:1].isdigit()]
            self.assertEqual(len(rows), len(observation["actions"]))
            for index, row in enumerate(rows):
                self.assertEqual(int(row[0]), index)
                self.assertEqual(row[1], format(result["probabilities"][index], ".3%"))
                self.assertEqual("←" in row, index == result["slot"])
            del observation["node_labels"]
            path.write_text(json.dumps(observation))
            self.assertIn("B1 · Move to node dock", run("--show-actions"))
            raw = {key: observation[key] for key in ("features", "action_mask")}
            path.write_text(json.dumps(raw))
            self.assertEqual(json.loads(run()), result)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                run("--show-actions")

    def test_targets_have_action_specific_meanings(self):
        def label(kind, target):
            return action_label({"fighter": 0, "kind": kind, "target": target}, {"west": "West floor station"})

        self.assertEqual(label("crawl", "west"), "A1 · Crawl to West floor station")
        self.assertEqual(label("shoot", 2), "A1 · Shoot B1")
        self.assertEqual(label("blind_fire", 3), "A1 · Blind fire at B2")
        self.assertEqual(label("recover", None), "A1 · Recover alone")
        self.assertEqual(label("recover", 1), "A1 · Get assistance from A2")
        self.assertEqual(label("choose_injury", 1), "A1 · Keep die 2")
        dice = [{"roll": 6, "status": "out of action"}, {"roll": 3, "status": "seriously injured"}]
        self.assertEqual(action_label({"fighter": 1, "kind": "choose_injury", "target": 1}, {}, dice),
                         "A2 · Keep die 2 · rolled 3 (seriously injured)")
        self.assertEqual(action_label({"fighter": 1, "kind": "hold", "target": None}, {}, dice),
                         "A2 · Hold position")

    def test_action_report_uses_optional_recovery_metadata_without_relabelling_slots(self):
        observation = {"format": "underhive-observation-v1", "decision": 74, "action_mask": [1, 1],
                       "actions": [{"fighter": 1, "kind": "choose_injury", "target": i} for i in (0, 1)]}
        identity = {"replica": 516101, "stage": "trained", "model_sha256": "model", "checkpoint_sha256": "pack"}
        old = describe_actions(observation, [0.4, 0.6], 0, identity)
        observation["recovery_dice"] = [{"roll": 6, "status": "out of action"},
                                        {"roll": 3, "status": "seriously injured"}]
        new = describe_actions(observation, [0.4, 0.6], 0, identity)
        self.assertEqual(new, old.replace("Keep die 1", "Keep die 1 · rolled 6 (out of action)")
                                 .replace("Keep die 2", "Keep die 2 · rolled 3 (seriously injured)"))


class OpponentCheckpointRolloutTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("gymnasium"), "requires Gymnasium")
    def test_midpoint_opposes_the_trained_player(self):
        pack = Path(__file__).parent / "training_stages/results/midpoint.json"
        args = ["rollout", "--side", "1", "--seed", "191961521175616",
                "--opponent-checkpoint", str(pack), "--opponent-key", "516101:trained"]
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()) as text:
            main()
        result = json.loads(text.getvalue())
        self.assertEqual(result["model_sha256"], "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3")
        self.assertEqual(result["opponent_checkpoint"]["model_sha256"], "423f20dd2305b3557ced36fcc8bddca992186e940d043e86ab9b65a44750717f")
        self.assertEqual((result["learner_decisions"], result["episode_return"]), (31, 1))
        self.assertEqual((result["match_decisions"], result["final_round"], result["reason"]), (66, 10, "elimination"))
        self.assertTrue(result["terminated"])
        self.assertFalse(result["truncated"])
        # This opening resolves two opponent decisions during reset, before the first learner action.
        args[4] = "36194106428857"
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()) as text:
            main()
        second = json.loads(text.getvalue())
        self.assertEqual((second["learner_decisions"], second["match_decisions"]), (44, 77))
