import hashlib
import json
import random
import unittest
from unittest.mock import Mock

from engine import EVAL_ARENAS, FEATURE_NAMES, ROUND_LIMIT, TRAIN_ARENAS, Game, _intersects_pillar, _priority


def choose(game, kind, actor=None, target=None):
    return next(a for a in game.legal_actions()
                if a["kind"] == kind and (actor is None or a["fighter"] == actor)
                and (target is None or a["target"] == target))


def duel(rules_version=2):
    game = Game(seed=7, rules_version=rules_version)
    game.turn = game.priority = 0
    game.fighters[0]["node"] = "quay"
    game.fighters[2]["node"] = "west"
    return game


class EngineTests(unittest.TestCase):
    def casualty(self, patient, partner, toughness=3):
        game = duel(3)
        game.fighters[2].update(node=patient, hp=0, seriously_injured=True, toughness=toughness,
                                flesh_wounds=3-toughness)
        game.fighters[3]["node"] = partner
        # Finish the Action phase by spending the only remaining ready activation.
        for fighter in game.fighters:
            fighter["ready"] = fighter["id"] == 0
        game.step(choose(game, "hold", 0))
        self.assertEqual(game.snapshot()["phase"], "End")
        self.assertEqual(game.turn, 1)
        self.assertEqual(game.snapshot()["recovery"]["fighter"], 2)
        return game

    def test_priority_tie_then_round_sequence_and_readiness(self):
        # R01 through R04 and R07. Priority roll is automatic before Action.
        rng = Mock()
        rng.randint.side_effect = [3, 3, 2, 6, 4, 4]
        self.assertEqual(_priority(rng, None), (1, [[3, 3], [2, 6]]))
        self.assertEqual(_priority(rng, 1), (0, [[4, 4]]))
        game = Game(seed=1)
        first = game.priority
        actors = []
        for i in range(4):
            action = choose(game, "hold")
            actor = game.fighters[action["fighter"]]
            position = actor["node"]
            self.assertTrue(actor["ready"])
            event = game.step(action)
            self.assertEqual(position, actor["node"])
            actors.append(actor["team"])
            if i < 3:
                self.assertFalse(actor["ready"])
                self.assertIsNone(event["new_round"])
        self.assertEqual([first, 1-first, first, 1-first], actors)
        self.assertEqual(event["new_round"], 2)
        self.assertEqual(game.round, 2)
        self.assertEqual(game.turn, game.priority)
        self.assertTrue(all(f["ready"] for f in game.fighters))

    def test_remaining_ready_gang_continues(self):
        game = duel()
        game.fighters[1].update(alive=False, ready=False)
        activation_order = []
        for i in range(3):
            event = game.step(choose(game, "hold"))
            activation_order.append(event["team"])
        self.assertEqual(activation_order, [0, 1, 1])
        self.assertEqual(game.round, 2)

    def test_actor_lock_action_budget_and_both_routes(self):
        # R08. Two actual routes from West gate to the same west platform.
        for path, route in [(("ramp", "loft"), "stairs"), (("quay", "north", "loft"), "ladder")]:
            game = Game(seed=7)
            game.turn = game.priority = 0
            seen = []
            for destination in path:
                while not any(a["fighter"] == 0 for a in game.legal_actions()):
                    game.step(choose(game, "hold"))
                event = game.step(choose(game, "move", 0, destination))
                seen.append(event["route"])
                if len(seen) == 1:
                    self.assertEqual(game.active, 0)
                    self.assertEqual(game.actions_left, 1)
                    self.assertTrue(all(a["fighter"] == 0 for a in game.legal_actions()))
                if len(seen) == 2:
                    self.assertIsNone(game.active)
            self.assertIn(route, seen)
            self.assertEqual(game.fighters[0]["node"], "loft")

    def test_shots_range_sight_cover_and_resolution(self):
        # R09. Compare the same central shooter against similar-distance targets.
        game = duel()
        geometry = game.map.hit
        self.assertEqual(geometry["bridge"]["west"], geometry["bridge"]["dock"] + 1)
        self.assertNotIn("b1", geometry["a1"])   # Range
        self.assertNotIn("east", geometry["west"])  # Low pillar blocks this shot
        for hit, wound, removed in [(3, None, None), (4, 3, None), (4, 4, 2)]:
            game = duel()
            rolls = [hit] if wound is None else [hit, wound]
            game.rng = Mock()
            game.rng.randint.side_effect = rolls
            event = game.step(choose(game, "shoot", 0, 2))
            self.assertEqual(event["rolls"], rolls)
            self.assertEqual(event["hit_target"], 4)
            self.assertEqual(event["removed"], removed)
            self.assertEqual(game.fighters[2]["alive"], removed is None)
            self.assertFalse(any(a["kind"] == "shoot" for a in game.legal_actions()))

    def test_end_round_elimination_and_empty_board(self):
        # R05 and R06. The elimination check belongs to the round boundary.
        game = duel()
        game.fighters[3].update(alive=False, ready=False)
        game.rng = Mock()
        game.rng.randint.side_effect = [6, 6]
        event = game.step(choose(game, "shoot", 0, 2))
        self.assertEqual(event["removed"], 2)
        self.assertFalse(game.done)
        game.step(choose(game, "hold", 0))
        game.step(choose(game, "hold", 1))
        self.assertEqual((game.done, game.reason, game.winner), (True, "elimination", 0))
        self.assertFalse(game.legal_actions())
        # Both absent is unreachable with sequential shots, but defined by the source.
        for fighter in game.fighters:
            fighter["alive"] = False
        game._end_round({})
        self.assertTrue(game.done)
        self.assertIsNone(game.winner)

    def test_hold_to_timeout_and_no_illegal_mutation(self):
        game = Game()
        action = game.legal_actions()[0]
        action["target"] = "nonexistent"
        before = game.snapshot()
        with self.assertRaises(ValueError):
            game.step(action)
        self.assertEqual(before, game.snapshot())
        while not game.done:
            game.step(choose(game, "hold"))
        self.assertEqual((game.reason, game.winner, game.round), ("round_limit", None, ROUND_LIMIT))

    def test_all_maps_deterministic_and_connected(self):
        designs = set()
        for name in ("demo", *TRAIN_ARENAS, *EVAL_ARENAS):
            g = Game(name, 31)
            twin = Game(name, 31)
            self.assertTrue(all(set(d) == set(g.map.nodes) for d in g.map.distances.values()))
            designs.add(tuple(sorted((min(e["a"],e["b"]), max(e["a"],e["b"]),e["kind"]) for e in g.map.edges)))
            rng = random.Random(12)
            while not g.done:
                actions = g.legal_actions()
                self.assertTrue(actions)
                a = rng.choice(actions)
                fs = g.features(a)
                self.assertEqual(len(fs), len(FEATURE_NAMES))
                self.assertTrue(all(-1 <= v <= 1 for v in fs))
                self.assertEqual(g.step(a), twin.step(a))
                self.assertEqual(g.snapshot(), twin.snapshot())
            self.assertLessEqual(g.round, ROUND_LIMIT)
        self.assertEqual(len(designs), 1 + len(TRAIN_ARENAS) + len(EVAL_ARENAS))
        def starts(name):
            return {tuple(f["node"] for f in Game(name, seed).fighters) for seed in range(12)}
        self.assertEqual(len(starts("demo")), 1)
        self.assertTrue(all(len(starts(a)) > 1 for a in TRAIN_ARENAS + EVAL_ARENAS))

    def original_trace_digest(self, version):
        # Digests captured from each shipping engine before the subsequent release.
        game = Game("demo", 7, rules_version=version)
        rng = random.Random(130)
        trace = [game.snapshot()]
        while not game.done:
            actions = game.legal_actions()
            features = [game.features(a) for a in actions]
            event = game.step(rng.choice(actions))
            trace.append([actions, features, event, game.snapshot()])
        digest = hashlib.sha256(json.dumps(trace, sort_keys=True).encode()).hexdigest()
        return digest

    def test_v1_trace_from_original_release(self):
        self.assertEqual(self.original_trace_digest(1), "cc583f9bc9f0c5e82c22442922e4ecaa4ecbd453fd8d84ad3bdc992d9f2756ba")
        for bad_version in (True, 0, 6):
            with self.assertRaises(ValueError):
                Game(rules_version=bad_version)

    def test_v2_trace_from_original_release(self):
        self.assertEqual(self.original_trace_digest(2), "7cdd5d9ee01adba312e194fc57e25beb3e326dd5e3f10ff03bf06c49520b6335")

    def test_v4_trace_before_ammunition(self):
        self.assertEqual(self.original_trace_digest(4), "aa5593175d5daecf0ebc80eb67e94145f03f61bca3221d8d9db4c999e9876a4c")

    def test_pin_hides_target_and_stand_up_restores_actions(self):
        game = duel()
        game.rng = Mock()
        game.rng.randint.side_effect = [4, 2]
        event = game.step(choose(game, "shoot", 0, 2))
        self.assertTrue(event["hit"])
        self.assertIsNone(event["removed"])
        self.assertEqual(event["pinned"], 2)
        self.assertTrue(game.hidden(game.fighters[2]))
        self.assertTrue(game.fighters[2]["ready"])
        game.step(choose(game, "hold", 0))
        pinned_actions = {a["kind"] for a in game.legal_actions() if a["fighter"] == 2}
        self.assertEqual(pinned_actions, {"hold", "stand_up", "blind_fire"})
        game.step(choose(game, "hold", 3))
        self.assertFalse(any(a["kind"] == "shoot" and a["target"] == 2 for a in game.legal_actions()))
        game.step(choose(game, "hold", 1))
        game.step(choose(game, "stand_up", 2))
        self.assertFalse(game.hidden(game.fighters[2]))
        self.assertEqual(game.actions_left, 1)
        self.assertTrue(all(a["fighter"] == 2 for a in game.legal_actions()))
        self.assertIn("shoot", {a["kind"] for a in game.legal_actions()})

    def test_aim_only_benefits_same_activation(self):
        game = duel()
        game.step(choose(game, "aim", 0))
        self.assertTrue(game.snapshot()["aimed"])
        self.assertFalse(any(a["kind"] == "aim" for a in game.legal_actions()))
        aimed_shot = choose(game, "shoot", 0, 2)
        self.assertEqual(game.features(aimed_shot)[FEATURE_NAMES.index("hit_chance")], 4 / 6)
        game.rng = Mock()
        game.rng.randint.side_effect = [3, 4]
        event = game.step(aimed_shot)
        self.assertTrue(event["aimed_shot"])
        self.assertEqual(event["hit_target"], 3)
        self.assertEqual(event["removed"], 2)
        self.assertEqual(event["pinned"], 2)
        self.assertFalse(game.snapshot()["aimed"])
        # Taking a different second action also expires the aim.
        game = duel()
        game.step(choose(game, "aim", 0))
        game.step(choose(game, "move", 0))
        self.assertFalse(game.snapshot()["aimed"])

    def test_blind_fire_improbable_gate_and_action_cost(self):
        for dice, hit in (([5], False), ([6, 3], False), ([6, 4, 2], True)):
            game = duel()
            game.fighters[0].update(node="bridge", pinned=True)
            shot = choose(game, "blind_fire", 0, 2)  # distant target in cover, needs 7+
            self.assertEqual(game.features(shot)[FEATURE_NAMES.index("hit_chance")], 1 / 12)
            game.rng = Mock()
            game.rng.randint.side_effect = dice
            event = game.step(shot)
            self.assertEqual((event["improbable"], event["hit_target"], event["hit"]), (True, 7, hit))
            self.assertEqual(event["rolls"], dice)
            self.assertFalse(event["aimed_shot"])
            self.assertTrue(game.fighters[0]["pinned"])
            self.assertFalse(game.fighters[0]["ready"])
            self.assertEqual(game.actions_left, 0)
            self.assertEqual(game.turn, 1)

    def test_open_prone_target_at_long_and_short_range(self):
        for attacker, defender, threshold in (("bridge", "dock", 5), ("west", "quay", 3)):
            game = duel()
            game.fighters[0]["node"] = attacker
            game.fighters[2].update(node=defender, pinned=True)
            self.assertFalse(game.hidden(game.fighters[2]))
            shot = choose(game, "shoot", 0, 2)
            game.rng = Mock()
            game.rng.randint.side_effect = [threshold, 2]
            event = game.step(shot)
            self.assertTrue(event["hit"])
            self.assertIsNone(event["pinned"])  # already prone, no new transition
            self.assertEqual(event["hit_target"], threshold)
            self.assertTrue(game.fighters[2]["pinned"])

    def test_opt_in_v4_pit_bridge_obstruction(self):
        legacy = Game()
        corrected = Game(rules_version=4)
        self.assertEqual(legacy.rules_version, 3)
        self.assertIs(legacy.map, Game(rules_version=1).map)
        self.assertIs(legacy.map, Game(rules_version=2).map)
        self.assertIsNot(legacy.map, corrected.map)
        self.assertIs(corrected.map, Game(rules_version=4).map)
        self.assertEqual(legacy.map.nodes, corrected.map.nodes)
        self.assertEqual(legacy.map.edges, corrected.map.edges)
        self.assertEqual(legacy.map.pillars, corrected.map.pillars)
        for start, end in (("pit", "bridge"), ("bridge", "pit")):
            for version in (1, 2, 3, 4):
                g = Game(rules_version=version)
                g.turn = 0
                g.fighters[0]["node"], g.fighters[2]["node"] = start, end
                shot = dict(fighter=0, kind="shoot", target=2)
                self.assertEqual(shot in g.legal_actions(), version < 4)
                if version == 4:
                    with self.assertRaises(ValueError):
                        g.step(shot)

    def test_opt_in_finite_cylinder_sight(self):
        tank = (0, 0, .5)
        cases = [
            ((-1, 0, 0), (1, 0, 0), True),         # through the body
            ((-1, .5, 0), (1, .5, 0), True),       # tangent to side
            ((-1, .501, 0), (1, .501, 0), False),  # just outside
            ((-1, 0, .48), (1, 0, .48), True),     # grazing lid
            ((-1, 0, .481), (1, 0, .481), False),  # passes overhead
            ((-1, 0, -.1), (1, 0, -.1), False),    # below floor
            ((0, 0, 1), (0, 0, 0), True),          # vertical through lid
            ((.6, 0, 1), (.6, 0, 0), False),       # vertical outside
            ((-.3, 0, .3), (.3, 0, .3), True),     # segment contained in solid
            ((.5, 0, .48), (1, 0, 1), True),       # touches only at endpoint
        ]
        for a, b, blocked in cases:
            p, q = (dict(zip("xyz", xyz)) for xyz in (a, b))
            with self.subTest(a=a, b=b):
                self.assertEqual(_intersects_pillar(p, q, tank), blocked)
                self.assertEqual(_intersects_pillar(q, p, tank), blocked)

    def test_v4_mirror_and_version_isolation_across_generated_maps(self):
        from workshop import MIRROR
        for seed in range(32):
            name = f"workshop-v1-{seed}"
            v3 = Game(name, seed).map
            v4 = Game(name, seed, rules_version=4).map
            self.assertIs(v3, Game(name, seed).map)
            for origin, hit in v4.hit.items():
                self.assertEqual(v4.hit[MIRROR[origin]], {MIRROR[k]: v for k, v in hit.items()})
                for target, threshold in hit.items():
                    self.assertEqual(v3.hit[origin][target], threshold)
        g = Game(rules_version=4)
        while not g.done:
            legal = g.legal_actions()
            for action in legal:
                self.assertEqual(len(g.features(action)), len(FEATURE_NAMES))
            g.step(legal[0])

    def test_v3_rifle_injury_faces_and_repeated_wounds(self):
        for die in range(1, 7):
            game = duel(3)
            game.rng = Mock()
            game.rng.randint.side_effect = [5, 4, die]
            event = game.step(choose(game, "shoot", 0, 2))
            fighter = game.fighters[2]
            self.assertEqual(fighter["hp"], 0)
            self.assertEqual(event["rolls"], [5, 4])
            record, = event["injuries"]
            self.assertEqual((record["rolls"], record["chosen"], record["source"]), ([die], 0, "shot"))
            self.assertEqual(record["result"], ("flesh_wound", "flesh_wound", "serious_injury",
                                                 "serious_injury", "serious_injury", "out_of_action")[die-1])
            self.assertEqual(fighter["pinned"], die <= 2)
            self.assertEqual(fighter["seriously_injured"], 3 <= die <= 5)
            self.assertEqual(fighter["alive"], die != 6)
            self.assertEqual(event["removed"], 2 if die == 6 else None)
            self.assertEqual(fighter["toughness"], 2 if die <= 2 else 3)
        # Wounds after hp has already reached zero still generate Injury dice.
        for toughness, required in [(3, 4), (2, 3), (1, 2)]:
            game = duel(3)
            fighter = game.fighters[2]
            fighter.update(hp=0, toughness=toughness, flesh_wounds=3-toughness,
                           seriously_injured=True, node="pit")  # visible and prone
            game.rng = Mock()
            game.rng.randint.side_effect = [6, required, 1]
            event = game.step(choose(game, "shoot", 0, 2))
            self.assertEqual(event["wound_target"], required)
            self.assertEqual(event["pinned"], None)
            self.assertEqual(fighter["toughness"], toughness-1)
            self.assertEqual(event["injuries"][0]["removed"], toughness == 1)
            self.assertEqual(fighter["seriously_injured"], toughness > 1)

    def test_v3_prone_crawl_and_hidden_status(self):
        for serious in (True, False):
            game = duel(3)
            f = game.fighters[0]
            f.update(seriously_injured=serious, pinned=not serious, node="west")
            game.fighters[2]["node"] = "loft"
            self.assertTrue(game.hidden(f))
            kinds = {a["kind"] for a in game.legal_actions() if a["fighter"] == 0}
            if serious:
                self.assertEqual(kinds, {"hold", "crawl"})
            else:
                self.assertEqual(kinds, {"hold", "crawl", "blind_fire", "stand_up"})
            legal = [a["target"] for a in game.legal_actions() if a["fighter"] == 0 and a["kind"] == "crawl"]
            self.assertNotIn("pit", legal)  # far end of this edge is >2 board units
            event = game.step(choose(game, "crawl", 0, "ramp"))
            self.assertEqual((event["from"], event["to"]), ("west", "ramp"))
            self.assertEqual(f["seriously_injured"], serious)
            self.assertFalse(game.hidden(f))
            self.assertEqual((game.turn, game.active), (1, None))

    def test_assisted_recovery_choice_uses_one_die(self):
        for keep in (0, 1):
            game = self.casualty("west", "ramp")
            self.assertEqual([a["target"] for a in game.legal_actions()], [None, 3])
            game.rng = Mock()
            game.rng.randint.side_effect = [1, 6, 1, 2]  # two injury then next priority
            rolled = game.step(choose(game, "recover", 2, 3))
            self.assertEqual(rolled["injuries"][0]["chosen"], None)
            self.assertTrue(game.fighters[2]["seriously_injured"])
            self.assertEqual(game.fighters[2]["toughness"], 3)
            self.assertEqual(game.snapshot()["recovery"], dict(fighter=2, helper=3, rolls=[1, 6]))
            self.assertEqual({(a["kind"], a["target"]) for a in game.legal_actions()},
                             {("choose_injury", 0), ("choose_injury", 1)})
            event = game.step(choose(game, "choose_injury", 2, keep))
            rec, = event["injuries"]
            self.assertEqual((rec["source"], rec["helper"], rec["chosen"], rec["rolls"]),
                             ("recovery", 3, keep, [1, 6]))
            self.assertEqual((game.fighters[2]["pinned"], game.fighters[2]["alive"]), (keep == 0, keep == 0))
            self.assertEqual(game.fighters[2]["toughness"], 2 if keep == 0 else 3)
            self.assertEqual((event["new_round"], game.snapshot()["recovery"]), (2, None))

    def test_recovery_die_without_help_and_automatic_equivalent_faces(self):
        for die, toughness, alive, pinned in [(2, 3, True, True), (2, 1, False, False),
                                               (4, 3, True, False), (6, 3, False, False)]:
            game = self.casualty("west", "b1", toughness=toughness)
            self.assertEqual([a["target"] for a in game.legal_actions()], [None])
            game.rng = Mock()
            game.rng.randint.side_effect = [die, 5, 2]
            event = game.step(choose(game, "recover", 2))
            self.assertEqual(event["injuries"][0]["rolls"], [die])
            self.assertEqual((game.fighters[2]["alive"], game.fighters[2]["pinned"]), (alive, pinned))
            self.assertEqual(game.fighters[2]["seriously_injured"], die == 4)
            self.assertEqual(game.fighters[2]["hp"], 0)
        game = self.casualty("west", "ramp")
        game.rng = Mock()
        game.rng.randint.side_effect = [1, 2, 5, 2]
        event = game.step(choose(game, "recover", 2, 3))
        self.assertEqual(game.fighters[2]["flesh_wounds"], 1)
        self.assertEqual((event["injuries"][0]["chosen"], game.round), (0, 2))

    def test_recovery_eligibility_and_all_recoveries_precede_victory(self):
        game = self.casualty("west", "ramp")
        game.fighters[3]["pinned"] = True
        self.assertEqual([a["target"] for a in game.legal_actions()], [None])
        game = self.casualty("west", "ramp")
        game._helpers_used.add(3)
        self.assertEqual([a["target"] for a in game.legal_actions()], [None])
        game = duel(3)
        game.turn = game.priority = 0
        for f in game.fighters:
            f.update(alive=f["id"] in (0,2), seriously_injured=f["id"] in (0,2), ready=f["id"] == 0, hp=0)
        game.step(choose(game, "hold", 0))
        game.rng = Mock()
        game.rng.randint.side_effect = [6, 6]
        game.step(choose(game, "recover", 0))
        self.assertFalse(game.done)
        self.assertEqual(game.turn, 1)
        game.step(choose(game, "recover", 2))
        self.assertEqual((game.done, game.reason, game.winner), (True, "elimination", None))


if __name__ == "__main__":
    unittest.main()
