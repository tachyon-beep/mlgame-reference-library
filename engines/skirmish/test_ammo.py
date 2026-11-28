"""Staged v5 ammunition acceptance fixtures, including one complete live-seeded match."""

import random
import unittest
from unittest.mock import Mock

from engine import AMMO_RULES_VERSION, FEATURE_NAMES, Game, feature_names
from test_engine import choose, duel


class AmmunitionTests(unittest.TestCase):
    def test_staged_rules_and_schema(self):
        self.assertEqual(Game().rules_version, 3)
        self.assertIs(Game(rules_version=5).map, Game(rules_version=4).map)
        self.assertIs(feature_names(3), FEATURE_NAMES)
        self.assertIs(feature_names(4), FEATURE_NAMES)
        self.assertEqual(feature_names(5)[:len(FEATURE_NAMES)], FEATURE_NAMES)
        for version in range(1, 6):
            game = Game(rules_version=version)
            self.assertEqual(len(game.features(game.legal_actions()[0])), len(feature_names(version)))
            self.assertEqual("out_of_ammo" in game.snapshot()["fighters"][0], version == 5)
        self.assertFalse(any(a["kind"] == "reload" for a in Game(rules_version=5).legal_actions()))

    def test_depletion_keeps_hit_wound_and_injury(self):
        game = duel(AMMO_RULES_VERSION)
        game.rng = Mock()
        game.rng.randint.side_effect = [4, 1, 3, 4, 6]  # hit; firepower; ammo; wound; injury
        event = game.step(choose(game, "shoot", 0, 2))
        self.assertEqual(event["ammo"], dict(firepower=1, check=3, target=4, passed=False, out_of_ammo=True))
        self.assertEqual(event["rolls"], [4, 4])
        self.assertEqual(event["removed"], 2)
        self.assertTrue(game.fighters[0]["out_of_ammo"])
        self.assertFalse(game.fighters[1]["out_of_ammo"])
        self.assertIn("reload", {a["kind"] for a in game.legal_actions()})

    def test_firepower_on_missed_shot_and_non_rapid_rifle(self):
        for hit, firepower, check in ((1, 1, 4), (1, 2, None), (4, 6, None)):
            game = duel(5)
            dice = [hit, firepower]
            if check is not None:
                dice.append(check)
            if hit == 4:
                dice.append(2)  # exactly one wound check, including on firepower face 6
            game.rng = Mock()
            game.rng.randint.side_effect = dice
            event = game.step(choose(game, "shoot", 0, 2))
            self.assertEqual(event["ammo"]["firepower"], firepower)
            self.assertEqual(event["ammo"]["check"], check)
            self.assertEqual(event["ammo"]["passed"], True if check is not None else None)
            self.assertFalse(event["ammo"]["out_of_ammo"])
            self.assertEqual(game.rng.randint.call_count, len(dice))

    def test_reload_retries_and_pinned_action_budget(self):
        game = duel(5)
        game.fighters[0].update(pinned=True, out_of_ammo=True)
        game.rng = Mock()
        game.rng.randint.side_effect = [3, 4]
        actions = game.legal_actions()
        self.assertFalse(any(a["kind"] in ("shoot", "blind_fire") and a["fighter"] == 0 for a in actions))
        first = game.step(choose(game, "reload", 0))
        self.assertEqual(first["rolls"], [])
        self.assertEqual(first["ammo"], dict(firepower=None, check=3, target=4, passed=False, out_of_ammo=True))
        self.assertTrue(game.fighters[0]["pinned"])
        self.assertEqual((game.active, game.actions_left), (0, 1))
        self.assertEqual({a["kind"] for a in game.legal_actions()}, {"hold", "stand_up", "reload"})
        second = game.step(choose(game, "reload", 0))
        self.assertEqual(second["ammo"]["check"], 4)
        self.assertTrue(second["ammo"]["passed"])
        self.assertTrue(game.fighters[0]["pinned"])
        self.assertEqual((game.active, game.actions_left, game.turn), (None, 0, 1))

        # A pinned fighter who succeeds on the first action cannot squeeze a Double
        # Blind Fire into the one remaining slot. Standing Up is still available.
        game = duel(5)
        game.fighters[0].update(pinned=True, out_of_ammo=True)
        game.rng = Mock()
        game.rng.randint.side_effect = [6]
        game.step(choose(game, "reload", 0))
        self.assertEqual({a["kind"] for a in game.legal_actions()}, {"hold", "stand_up"})
        before = game.snapshot()
        for kind, target in (("crawl", "a1"), ("blind_fire", 2)):
            with self.assertRaises(ValueError):
                game.step({"fighter": 0, "kind": kind, "target": target})
        self.assertEqual(before, game.snapshot())
        self.assertEqual(game.rng.randint.call_count, 1)
        game.step(choose(game, "stand_up", 0))
        self.assertFalse(game.fighters[0]["pinned"])

    def test_depleting_shot_then_reload_spends_exactly_one_activation(self):
        game = duel(5)
        game.rng = Mock()
        game.rng.randint.side_effect = [1, 1, 2, 6]  # missed shot, symbol, failed Ammo, successful Reload
        shot = game.step(choose(game, "shoot", 0, 2))
        self.assertFalse(shot["hit"])
        self.assertTrue(shot["ammo"]["out_of_ammo"])
        reload = game.step(choose(game, "reload", 0))
        self.assertTrue(reload["ammo"]["passed"])
        self.assertFalse(game.fighters[0]["pinned"] or game.fighters[0]["out_of_ammo"])
        self.assertEqual((game.actions_left, game.active, game.turn), (0, None, 1))
        self.assertNotIn(0, {a["fighter"] for a in game.legal_actions()})

    def test_reload_then_shoot_and_serious_injury_restrictions(self):
        game = duel(5)
        game.fighters[0]["out_of_ammo"] = True
        game.fighters[2]["out_of_ammo"] = True
        game.rng = Mock()
        game.rng.randint.side_effect = [4, 2, 3]
        reload_action = choose(game, "reload", 0)
        row = dict(zip(feature_names(5), game.features(reload_action), strict=True))
        self.assertEqual((row["reload"], row["actor_out_of_ammo"], row["reload_shot_opportunity"]), (1, 1, 1))
        game.step(reload_action)
        shot = choose(game, "shoot", 0, 2)
        self.assertFalse(any(a["kind"] == "reload" for a in game.legal_actions()))
        self.assertEqual(game.features(shot)[feature_names(5).index("target_out_of_ammo")], 1)
        self.assertFalse(game.step(shot)["hit"])

        game = duel(5)
        game.fighters[0].update(out_of_ammo=True, seriously_injured=True, hp=0)
        self.assertFalse(any(a["kind"] == "reload" for a in game.legal_actions()))
        with self.assertRaises(ValueError):
            game.step(dict(fighter=0, kind="reload", target=None))

    def test_blind_fire_depletion_and_hidden_targets(self):
        game = duel(5)
        game.fighters[0].update(node="bridge", pinned=True)
        game.rng = Mock()
        game.rng.randint.side_effect = [6, 1, 2, 4, 2]  # improbable gate; firepower; ammo; confirm; wound
        event = game.step(choose(game, "blind_fire", 0, 2))
        self.assertTrue(event["improbable"])
        self.assertTrue(event["hit"])
        self.assertEqual(event["rolls"], [6, 4, 2])
        self.assertTrue(event["ammo"]["out_of_ammo"])
        self.assertEqual((game.fighters[0]["pinned"], game.active), (True, None))
        self.assertTrue(game.hidden(game.fighters[2]))

    def test_seeded_match_reproduces_depletion_and_reload(self):
        games = [Game(seed=4, rules_version=5) for _ in range(2)]
        pilot = random.Random(1004)
        sequence = []
        while not games[0].done:
            current, replay = games
            legal = current.legal_actions()
            action = pilot.choice(legal)
            self.assertEqual(legal, replay.legal_actions())
            self.assertEqual(current.features(action), replay.features(action))
            event = current.step(action)
            self.assertEqual(event, replay.step(action))
            self.assertEqual(current.snapshot(), replay.snapshot())
            ammo = event.get("ammo")
            if ammo and ammo["check"] is not None and event["fighter"] == 2:
                sequence.append((event["round"], event["kind"], ammo["check"], ammo["out_of_ammo"]))
        self.assertEqual(sequence, [(3, "shoot", 1, True), (8, "reload", 2, True), (11, "reload", 4, False)])
        self.assertEqual(games[0].reason, "round_limit")


if __name__ == "__main__":
    unittest.main()
