"""Regression tests for the live distribution inspector and the sampler used by replay."""
import math
from random import Random
from types import SimpleNamespace
import unittest

from policy import choose, decision, distribution


class ChoiceState:
    def __init__(self, logits):
        self.logits = logits
        self.scored = []

    def legal_actions(self):
        return [{"index": i} for i in range(len(self.logits))]

    def features(self, action):
        i = action["index"]
        self.scored.append(i)
        return (self.logits[i],)


class DistributionTests(unittest.TestCase):
    def test_inspection_does_not_sample_and_live_decision_scores_once(self):
        game = ChoiceState([700, 700 + math.log(2), 700 + math.log(4)])
        rng = Random(883)
        original = rng.getstate()
        choices = distribution(game, [1.0])
        self.assertEqual(game.scored, [0, 1, 2])
        self.assertEqual(rng.getstate(), original)
        self.assertEqual([row["action"] for row in choices], game.legal_actions())
        for row, expected in zip(choices, (1 / 7, 2 / 7, 4 / 7)):
            self.assertAlmostEqual(row["probability"], expected)
        game.scored.clear()
        selected, explained = decision(game, [1.0], rng)
        self.assertEqual(game.scored, [0, 1, 2])
        self.assertEqual(explained, choices)
        independent = Random(883)
        self.assertEqual(choose(game, [1.0], independent), selected)
        self.assertEqual(rng.getstate(), independent.getstate())

    def test_forced_action_preserves_replay_random_stream(self):
        game = ChoiceState([1])
        rng = Random(46)
        state = rng.getstate()
        selected, choices = decision(game, [1], rng)
        self.assertEqual(choices, [{"action": selected, "probability": 1.0}])
        self.assertEqual(choices, distribution(game, [1]))
        self.assertEqual(rng.getstate(), state)
        self.assertEqual(game.scored, [])


class BehaviourAuditTests(unittest.TestCase):
    def test_aim_and_move_denominators_require_an_immediate_legal_follow_up(self):
        from train import MatchAudit

        audit = MatchAudit(99)
        shot = {"fighter": 1, "kind": "shoot", "target": 2}
        game = SimpleNamespace(active=1, turn=0, legal_actions=lambda: [shot])
        event = {"round": 2, "team": 0, "route": None, "injuries": []}
        audit.record(game, {"fighter": 1, "kind": "aim", "target": None}, event, True)
        audit.record(game, shot, {**event, "aimed_shot": True}, False)
        game.active = None
        audit.record(game, {"fighter": 1, "kind": "move", "target": "bay"}, event, False)
        audit.record(game, shot, event, True)
        counts = audit.counts[0]
        self.assertEqual((counts["aim"], counts["aim_offering_shot"], counts["aim_followed_by_shot"]), (1, 1, 1))
        self.assertEqual((counts["move"], counts["move_offering_shot"], counts["move_followed_by_shot"]), (1, 0, 0))

    def test_recovery_dice_count_once_after_choice_and_follow_patient(self):
        from train import MatchAudit

        audit = MatchAudit(7)
        game = SimpleNamespace(active=None, turn=0, fighters=[{"team": 0}, {"team": 1}])
        injury = {"source": "recovery", "fighter": 0, "rolls": [1, 1], "chosen": None, "result": None,
                  "removed": False}
        event = {"round": 3, "team": 0, "route": None, "injuries": [injury]}
        audit.record(game, {"fighter": 0, "kind": "recover", "target": 1}, event, True)
        event["injuries"] = [{**injury, "result": "flesh_wound", "chosen": 0, "removed": True}]
        audit.record(game, {"fighter": 0, "kind": "choose_injury", "target": 0}, event, True)
        counts = audit.counts[0]
        self.assertEqual(counts["recover_assisted"], 1)
        self.assertEqual(counts["recovery_resolved"], 1)
        self.assertEqual(counts["recovery_flesh_wound"], 1)
        self.assertEqual(counts["recovery_removed"], 1)
        self.assertEqual(audit.examples[0]["recovery_flesh_wound"]["decision"], 2)


if __name__ == "__main__":
    unittest.main()
