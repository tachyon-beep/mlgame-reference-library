"""Acceptance checks for the workshop terrain family and historical map compatibility."""

import hashlib
import json
from math import dist
import os
import random
import subprocess
import sys
import unittest

from engine import Game, _arena, _workshop_v2_intersects
from workshop import MAX_SEED, MIRROR, workshop_seed


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def flat_component(arena, start):
    seen = {start}
    pending = [start]
    while pending:
        for neighbor, kind in arena.routes[pending.pop()].items():
            if kind == "walk" and neighbor not in seen:
                pending.append(neighbor)
                seen.add(neighbor)
    return seen


def distance_to_edge(tank, a, b):
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    t = ((tank["x"]-a["x"])*dx + (tank["y"]-a["y"])*dy) / (dx*dx + dy*dy)
    t = min(1, max(0, t))
    return dist((tank["x"], tank["y"]), (a["x"] + t*dx, a["y"] + t*dy))


class WorkshopTests(unittest.TestCase):
    def test_seed_grammar_bounds(self):
        for seed in (0, 1, 123456, MAX_SEED):
            self.assertEqual(workshop_seed(f"workshop-v1-{seed}"), seed)
            self.assertEqual(Game(f"workshop-v1-{seed}").map.name, f"workshop-v1-{seed}")
        for suffix in ("", "-1", "01", "+2", "0.5", "1e3", " 1", "1\n", "٢", str(MAX_SEED + 1), "9" * 128):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                Game("workshop-v1-" + suffix)
        with self.assertRaises(ValueError):
            Game("workshop-v2-5")

    def test_workshop_v2_geometry_and_seed_compatibility(self):
        for seed in (0, 512056, MAX_SEED):
            old_name, new_name = f"workshop-v1-{seed}", f"workshop-v2-{seed}"
            self.assertEqual(workshop_seed(new_name), seed)
            for rules in (4, 5):
                original = Game(old_name, 75, rules_version=rules)
                corrected = Game(new_name, 75, rules_version=rules)
                self.assertEqual(corrected.map.name, new_name)
                self.assertEqual(corrected.fighters, original.fighters)
                self.assertEqual(corrected.rng.getstate(), original.rng.getstate())
                for field in ("nodes", "edges", "pillars", "distances", "routes", "aid", "crawl", "starts"):
                    self.assertEqual(getattr(original.map, field), getattr(corrected.map, field))
            for rules in (1, 2, 3):
                with self.assertRaisesRegex(ValueError, "finite-cylinder rules"):
                    Game(new_name, rules_version=rules)
        for name in ("workshop-v2-01", "workshop-v2-4294967296", "workshop-v3-1"):
            with self.assertRaises(ValueError):
                Game(name, rules_version=5)
        original = Game("workshop-v1-512056", rules_version=5).map
        corrected = Game("workshop-v2-512056", rules_version=5).map
        self.assertEqual(original.hit["ramp"]["pit"], 5)
        self.assertNotIn("pit", original.hit["stair"])
        for start in ("ramp", "stair"):
            self.assertNotIn("pit", corrected.hit[start])
            self.assertNotIn(start, corrected.hit["pit"])
        # An actual near miss inside the floating verification band stays clear.
        start, end = dict(x=0., y=0., z=0), dict(x=1., y=0., z=0)
        self.assertTrue(_workshop_v2_intersects(start, end, (.5, .3, .3)))
        self.assertFalse(_workshop_v2_intersects(start, end, (.5, .3000000000001, .3)))

    def test_v1_tangent_map_prechange_trace(self):
        game = Game("workshop-v1-512056", seed=611512056, rules_version=5)
        pilot = random.Random(170)
        trace = [game.snapshot()]
        while not game.done:
            actions = game.legal_actions()
            features = [game.features(a) for a in actions]
            trace.append([actions, features, game.step(pilot.choice(actions)), game.snapshot()])
        self.assertEqual(len(trace)-1, 98)
        self.assertEqual(digest(trace), "3aa6a172e474cf62d25ad9d538d6489a3b687508ccb38b4b2272bb889752a1b8")

    def test_separate_map_and_match_randomness(self):
        a = Game("workshop-v1-7", 13)
        b = Game("workshop-v1-7", 20)
        c = Game("workshop-v1-8", 13)
        self.assertEqual((a.map.edges, a.map.nodes, a.map.pillars), (b.map.edges, b.map.nodes, b.map.pillars))
        self.assertNotEqual(a.map.nodes, c.map.nodes)
        self.assertNotEqual(a.rng.getstate(), b.rng.getstate())
        self.assertEqual(a.rng.getstate(), c.rng.getstate())
        self.assertEqual(a.fighters, c.fighters)
        twin = Game("workshop-v1-7", 13)
        pilot = random.Random(123)
        while not a.done:
            action = pilot.choice(a.legal_actions())
            self.assertEqual(a.step(action), twin.step(action))
            self.assertEqual(a.snapshot(), twin.snapshot())

    def test_process_independent_map_identifier(self):
        script = ('import json; from engine import Game; m = Game("workshop-v1-1742", seed=31); '
                  'print(json.dumps(m.snapshot(), sort_keys=True))')
        outputs = [subprocess.check_output([sys.executable, "-c", script], env={**os.environ, "PYTHONHASHSEED": s})
                   for s in ("91", "722")]
        self.assertEqual(outputs[0], outputs[1])
        terrain = json.loads(outputs[0])
        nodes = {node["id"]: node for node in terrain["nodes"]}
        self.assertEqual(digest([nodes, terrain["edges"], terrain["pillars"]]),
                         "67f9052d39b3782f01953a703ee6c990c1d4c561a2fcb95019b806f2a4aa23d8")

    def test_layout_quality_and_variety(self):
        signatures, cover_layouts, geometry, blocker_sets = set(), set(), set(), set()
        for seed in range(192):
            m = Game(f"workshop-v1-{seed}").map
            covered = {k for k, node in m.nodes.items() if node["cover"]}
            self.assertTrue(0 < len(covered) < len(m.nodes))
            self.assertEqual(covered, {MIRROR[k] for k in covered})
            self.assertTrue(all(set(d) == set(m.nodes) for d in m.distances.values()))
            floor = {k for k, node in m.nodes.items() if node["z"] == 0}
            high = set(m.nodes) - floor
            self.assertEqual(flat_component(m, "loft"), high)
            self.assertEqual(flat_component(m, "quay"), floor)
            edges = {(min(e["a"], e["b"]), max(e["a"], e["b"]), e["kind"]) for e in m.edges}
            self.assertEqual(len(edges), len(m.edges))
            self.assertGreaterEqual(len(m.pillars), 2)
            for a, node in m.nodes.items():
                b = MIRROR[a]
                self.assertAlmostEqual(node["x"] + m.nodes[b]["x"], 10)
                self.assertEqual((node["y"], node["z"]), (m.nodes[b]["y"], m.nodes[b]["z"]))
                self.assertEqual(m.hit[b], {MIRROR[k]: threshold for k, threshold in m.hit[a].items()})
                self.assertEqual(m.routes[b], {MIRROR[k]: kind for k, kind in m.routes[a].items()})
                self.assertEqual(set(m.crawl[b]), {MIRROR[k] for k in m.crawl[a]})
            for team, starts in enumerate(m.starts):
                half = {k for k in floor if (m.nodes[k]["x"] < 5 if team == 0 else m.nodes[k]["x"] > 5)}
                self.assertTrue(all(k in half for k in starts))
                for kind in ("stairs", "ladder"):
                    # Both teams have entry points on their own side to the connected catwalk.
                    self.assertTrue(any(k in high and edge_kind == kind for a in half for k, edge_kind in m.routes[a].items()))
            for tank in m.pillars:
                for edge in m.edges:
                    clearance = distance_to_edge(tank, m.nodes[edge["a"]], m.nodes[edge["b"]])
                    self.assertGreater(clearance, tank["radius"] + .11)
            # Towers physically obstruct some in-range ground-to-ground shot.
            self.assertTrue(any(dist([m.nodes[a][c] for c in "xyz"], [m.nodes[b][c] for c in "xyz"]) <= 5
                                and b not in m.hit[a] for a in floor for b in floor if a != b))
            signatures.add(tuple(sorted(edges)))
            cover_layouts.add(tuple(sorted(covered)))
            geometry.add(tuple((k, n["x"], n["y"]) for k, n in m.nodes.items()))
            blocker_sets.add(tuple((p["x"], p["y"], p["radius"]) for p in m.pillars))
        self.assertGreater(len(signatures), 100)
        self.assertGreater(len(cover_layouts), 40)
        self.assertEqual(len(geometry), 192)
        self.assertGreater(len(blocker_sets), 180)
        self.assertLessEqual(_arena.cache_info().currsize, 64)

    def test_existing_maps_and_v3_match_trace(self):
        # Fingerprints taken from the fixed-only engine before generation existed.
        maps = {"demo": "9aa6766608dbd822", "foundry": "23c05d2260f03e78",
                "conduit": "fa2bd3970125f010", "switchyard": "1ef75c0c0a6e4785", "cistern": "65a85f56cebb480d",
                "hoist": "006d4b7e8bd656ce", "relay": "0f6ee994a57dad0f", "spillway": "75405f58eaa973bf"}
        for name, expected in maps.items():
            arena = Game(name).map
            self.assertEqual(digest([arena.nodes, arena.edges, arena.hit, arena.pillars, arena.starts])[:16], expected, name)
        game = Game("demo", seed=7, rules_version=3)
        pilot = random.Random(130)
        trace = [game.snapshot()]
        while not game.done:
            actions = game.legal_actions()
            features = [game.features(a) for a in actions]
            trace.append([actions, features, game.step(pilot.choice(actions)), game.snapshot()])
        self.assertEqual(digest(trace), "188641e258990cb057b8968f7833db850ff8dc39a904f5f288d2eb3403f8b7ec")


if __name__ == "__main__":
    unittest.main()
