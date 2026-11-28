"""Regression checks for the research sampler's RNG use, support and baseline."""
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from demo import Match
from engine import Game
from experiments.aim_counterfactual import excluded_aims, sample
from policy import choose
from policy_packs import load_policies
from spectator_policies import sampler


def action(fighter, kind):
    return {"fighter":fighter, "kind":kind, "target":None}


class AimControlTests(unittest.TestCase):
    def test_collapsed_support_consumes_one_draw(self):
        hold, aim = action(0, "hold"), action(0, "aim")
        g = SimpleNamespace(active=0)
        rng = Mock()
        rng.random.return_value = .8
        with patch("experiments.aim_counterfactual._weights", return_value=([hold, aim], [1., 1.], 2.)):
            stats = Counter()
            self.assertEqual(sample(g, (), rng, True, stats), hold)
            rng.random.assert_called_once_with()
            self.assertEqual(stats["replacement_hold"], 1)
        rng.reset_mock()
        with patch("experiments.aim_counterfactual._weights", return_value=([hold], [1.], 1.)):
            self.assertEqual(sample(g, (), rng, True, Counter()), hold)
            rng.random.assert_not_called()

    def test_actor_specificity_and_end_of_activation(self):
        actions = [action(0, "aim"), action(1, "shoot"), action(1, "aim")]
        self.assertEqual(excluded_aims(SimpleNamespace(active=None), actions), [True, False, False])
        self.assertEqual(excluded_aims(SimpleNamespace(active=1), actions), [True, False, True])

    def test_baseline_matches_live_and_excluded_aims_match_successor_game(self):
        models = load_policies(rules_version=5)
        opportunities = Counter()
        for arena,seed in [("demo",10), ("workshop-v1-900",11), ("demo",12)]:
            for seat in range(2):
                live = Match("veteran",seed,models,arena=arena,reference_side=1-seat,rules_version=5)
                g = Game(arena=arena,seed=seed,rules_version=5)
                names = ["veteran" if i == seat else "reference" for i in range(2)]
                rngs = [sampler(models[n],seed,i) for i,n in enumerate(names)]
                while not g.done:
                    side = g.turn
                    if side == seat:
                        legal = g.legal_actions()
                        for a, excluded in zip(legal, excluded_aims(g, legal)):
                            if a["kind"] != "aim":
                                continue
                            # Map is immutable for a match and irrelevant to making the clone independent.
                            after = deepcopy(g, {id(g.map):g.map})
                            after.step(a)
                            allows = (after.active == a["fighter"] and
                                      any(o["kind"]=="shoot" and o["fighter"]==a["fighter"] for o in after.legal_actions()))
                            self.assertEqual(excluded, not allows)
                            opportunities[allows] += 1
                        chosen = sample(g,models["veteran"],rngs[side],False,Counter())
                    else:
                        chosen = choose(g,models["reference"],rngs[side])
                    event = g.step(chosen)
                    frame = live.advance(None)
                    self.assertEqual(live.history[-1]["action"],chosen)
                    self.assertEqual(frame["event"],event)
                    self.assertEqual(live.rngs[side].getstate(),rngs[side].getstate())
                self.assertEqual(live.game.snapshot(),g.snapshot())
        self.assertTrue(opportunities[True] and opportunities[False])
