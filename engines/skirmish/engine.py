"""A two-player, seeded Stand-Off gym. All coordinates are demo board units."""

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import dist
from random import Random

from workshop import generate as generate_workshop

RULES_VERSION = 3
# Opt-in until a release validates the changed shooting lanes and retrained models.
CYLINDER_LOS_RULES_VERSION = 4
AMMO_RULES_VERSION = 5
AMMO_TARGET = 4
LEGACY_FEATURE_NAMES = ("bias", "shoot", "hold", "move", "hit_chance", "cover",
                        "height", "closing", "enemy_in_range", "incoming", "crossfire")
V2_FEATURE_NAMES = LEGACY_FEATURE_NAMES + ("aim", "stand_up", "blind_fire", "actor_pinned", "target_pinned")
FEATURE_NAMES = V2_FEATURE_NAMES + ("crawl", "actor_serious", "target_serious", "wound_chance",
                                    "recover", "assisted", "choose_injury", "recovery_survives",
                                    "recovery_mobile", "ally_aid_position", "aim_shot_opportunity",
                                    "move_shot_opportunity")
V5_FEATURE_NAMES = FEATURE_NAMES + ("reload", "actor_out_of_ammo", "target_out_of_ammo", "reload_shot_opportunity")
_FEATURE_SCHEMAS = {1: LEGACY_FEATURE_NAMES, 2: V2_FEATURE_NAMES, 3: FEATURE_NAMES,
                    CYLINDER_LOS_RULES_VERSION: FEATURE_NAMES, AMMO_RULES_VERSION: V5_FEATURE_NAMES}


def feature_names(rules_version):
    """Ordered checkpoint schema for the explicitly selected rules version."""
    if type(rules_version) is not int or rules_version not in _FEATURE_SCHEMAS:
        raise ValueError(f"Unknown rules version {rules_version!r}")
    return _FEATURE_SCHEMAS[rules_version]


TRAIN_ARENAS = ("foundry", "conduit", "switchyard")
EVAL_ARENAS = ("cistern", "hoist")
ROUND_LIMIT = 18


@dataclass
class Arena:
    name: str
    nodes: dict
    edges: list
    routes: dict
    distances: dict
    hit: dict
    long_range: set
    pillars: list
    starts: tuple
    crawl: dict
    aid: dict


# Each design specifies its own elevated and floor paths, cover and sight blockers.
# Connector names in the routes correspond to the station IDs in the floor plan.
_DESIGNS = {
    "demo": (
        "quay west pit east dock", "north loft bridge perch south",
        "west ramp loft", "east stair perch", "quay north", "dock south",
        "west east loft", ((5, 3, .62),)),
    "foundry": (
        "quay west pit east dock", "north loft bridge perch south",
        "west ramp loft", "dock stair perch", "quay north", "east south",
        "ramp pit perch", ((3.9, 3, .55),)),
    "conduit": (
        "quay west pit east dock", "north loft bridge perch south",
        "quay ramp loft", "east stair south", "west north", "east perch",
        "west south stair", ((4.1, 2.4, .65), (6.1, 3.6, .55))),
    "switchyard": (
        "quay west pit east dock", "north loft bridge perch south",
        "quay ramp loft", "pit stair perch", "west north", "dock south",
        "north east pit", ((5, 3.4, .65),)),
    "relay": (
        "quay west pit east dock", "north loft bridge perch south",
        "west ramp bridge", "dock stair perch", "quay north", "east south",
        "loft east ramp", ((4.7, 2.6, .60),)),
    "spillway": (
        "quay west pit east dock", "north loft bridge perch south",
        "pit ramp loft", "east stair south", "quay north", "dock perch",
        "north pit east", ((3.5, 3.3, .55), (6.5, 2.7, .55))),
    "cistern": (
        "quay west pit east dock", "north loft bridge perch south",
        "quay ramp bridge", "pit stair south", "west loft", "dock perch",
        "quay pit perch", ((4.3, 3.35, .7), (7.35, 2.9, .5))),
    "hoist": (
        "quay west pit east dock", "north loft bridge perch south",
        "west ramp north", "east stair bridge", "pit loft", "dock south",
        "stair bridge west", ((5, 3.6, .73), (2.7, 2.9, .42))),
}


def _blocks_sight(start, end, pillar):
    x, y, radius = pillar
    dx, dy = end["x"] - start["x"], end["y"] - start["y"]
    t = ((x - start["x"]) * dx + (y - start["y"]) * dy) / (dx * dx + dy * dy)
    if not 0 < t < 1:
        return False
    # A fighter above the low obstacle can see over it.
    if start["z"] + (end["z"] - start["z"]) * t > .48:
        return False
    return (start["x"] + t * dx - x) ** 2 + (start["y"] + t * dy - y) ** 2 <= radius ** 2


def _closest_horizontal_distance_sq(start, end, x, y, height):
    """Minimum squared horizontal distance on the ray clipped to the cylinder height."""
    dx, dy, dz = (end[k] - start[k] for k in "xyz")
    # Clip to the slab between the tank's floor and lid first. Only that portion
    # of the ray can be occluded. A tangent at the surface counts as contact.
    lo, hi = 0, 1
    if dz:
        floor = -start["z"] / dz
        lid = (height - start["z"]) / dz
        lo = max(lo, min(floor, lid))
        hi = min(hi, max(floor, lid))
        if lo > hi:
            return None
    elif not 0 <= start["z"] <= height:
        return None
    projection_length_sq = dx * dx + dy * dy
    if projection_length_sq:
        closest = ((x - start["x"]) * dx + (y - start["y"]) * dy) / projection_length_sq
        t = min(hi, max(lo, closest))
    else:
        t = lo
    return (start["x"] + t * dx - x) ** 2 + (start["y"] + t * dy - y) ** 2


def _intersects_pillar(start, end, pillar):
    x, y, radius = pillar
    squared = _closest_horizontal_distance_sq(start, end, x, y, .48)
    return squared is not None and squared <= radius ** 2


def _workshop_v2_intersects(start, end, pillar):
    x, y, radius = pillar
    squared = _closest_horizontal_distance_sq(start, end, x, y, .48)
    if squared is None:
        return False
    # Bounded hundredth-unit layouts fit within 10 units. Use the band only to
    # trigger exact decimal arithmetic; it does not enlarge the cylinder.
    if abs(squared - radius ** 2) > 1e-12:
        return squared <= radius ** 2
    a = {k: Fraction(str(start[k])) for k in "xyz"}
    b = {k: Fraction(str(end[k])) for k in "xyz"}
    x, y, radius = (Fraction(str(v)) for v in pillar)
    exact = _closest_horizontal_distance_sq(a, b, x, y, Fraction(12, 25))
    return exact is not None and exact <= radius ** 2


def _fixed_terrain(name):
    floor, catwalk, stairs_a, stairs_b, ladder_a, ladder_b, covers, obstacles = _DESIGNS[name]
    plan = [
        ("a0", 0, 2, 0, "West gate"), ("a1", 0, 4, 0, "West loading bay"),
        ("quay", 1.6, 3.9, 0, "West quay"), ("west", 3.1, 3.3, 0, "West barricade"),
        ("pit", 5, 4.6, 0, "Sump"), ("east", 6.9, 3.3, 0, "East barricade"),
        ("dock", 8.4, 3.9, 0, "East quay"),
        ("b0", 10, 2, 0, "East gate"), ("b1", 10, 4, 0, "East loading bay"),
        ("north", 1.8, 1.7, 1, "West gantry"), ("loft", 3.3, 1.1, 1, "West platform"),
        ("bridge", 5, 1.3, 1, "Skybridge"), ("perch", 6.7, 1.1, 1, "East platform"),
        ("south", 8.2, 1.7, 1, "East gantry"),
        ("ramp", 2.1, 2.55, 0, "West stairwell"), ("stair", 7.9, 2.55, 0, "East stairwell"),
    ]
    nodes = {k: dict(id=k, x=x, y=y, z=z, label=label, cover=k in covers.split())
             for k, x, y, z, label in plan}
    edges = []

    def connect(path, kind="walk"):
        seq = path.split()
        for a, b in zip(seq, seq[1:]):
            edge_kind = kind if nodes[a]["z"] != nodes[b]["z"] else "walk"
            edges.append(dict(a=a, b=b, kind=edge_kind))

    for path in ("a0 quay a1", "a0 ramp", "b0 dock b1", "b0 stair", floor, catwalk):
        connect(path)
    connect(stairs_a, "stairs")
    connect(stairs_b, "stairs")
    connect(ladder_a, "ladder")
    connect(ladder_b, "ladder")
    return nodes, edges, obstacles


@lru_cache(maxsize=64)
def _arena(name, geometry_revision=1):
    nodes, edges, obstacles = generate_workshop(name) if name.startswith("workshop-") else _fixed_terrain(name)
    routes = {k: {} for k in nodes}
    for edge in edges:
        a, b = edge["a"], edge["b"]
        routes[a][b] = routes[b][a] = edge["kind"]
    distances = {}
    hit = {}
    long_range = set()
    occluded = _intersects_pillar if geometry_revision == 2 else _blocks_sight
    if name.startswith("workshop-v2-"):
        if geometry_revision != 2:
            raise ValueError("Workshop v2 arenas require finite-cylinder rules (v4 or v5)")
        occluded = _workshop_v2_intersects
    for a, start in nodes.items():
        lengths = {a: 0}
        q = deque([a])
        while q:
            k = q.popleft()
            for neighbor in routes[k]:
                if neighbor not in lengths:
                    lengths[neighbor] = lengths[k] + 1
                    q.append(neighbor)
        distances[a] = lengths
        hit[a] = {}
        for b, end in nodes.items():
            if a == b:
                continue
            length = dist([start[c] for c in "xyz"], [end[c] for c in "xyz"])
            if length > 5 or any(occluded(start, end, wall) for wall in obstacles):
                continue
            # Demo rifle has BS 4+, +1 at short range, -1 vs partial cover.
            hit[a][b] = 4 - int(length <= 2.5) + int(end["cover"])
            if length > 2.5:
                long_range.add((a, b))
    pillars = [dict(x=x, y=y, radius=r) for x, y, r in obstacles]
    # Half the demo Movement allowance of 4 board units, stopping only on graph stations.
    crawl = {a: [b for b in routes[a] if dist(tuple(nodes[a][k] for k in "xyz"),
                                                tuple(nodes[b][k] for k in "xyz")) <= 2]
             for a in nodes}
    # Model tabletop assistance reach as connected stations on the same level.
    aid = {a: {b for b in routes[a] if nodes[a]["z"] == nodes[b]["z"]} for a in nodes}
    return Arena(name, nodes, edges, routes, distances, hit, long_range, pillars,
                 (("a0", "a1", "quay"), ("b0", "b1", "dock")), crawl, aid)


def _priority(rng, previous):
    attempts = []
    while True:
        a, b = rng.randint(1, 6), rng.randint(1, 6)
        attempts.append([a, b])
        if a != b:
            return int(b > a), attempts
        if previous is not None:
            return 1 - previous, attempts


class Game:
    """One policy decision per step. A fighter may spend two actions per activation."""

    def __init__(self, arena="demo", seed=0, rules_version=RULES_VERSION):
        self.feature_names = feature_names(rules_version)
        self.rules_version = rules_version
        self.map = _arena(arena, 2 if rules_version >= CYLINDER_LOS_RULES_VERSION else 1)
        self.rng = Random(seed)
        self.fighters = []
        for team, starts in enumerate(self.map.starts):
            # The live board has a fixed deployment; training and evaluation vary it.
            positions = starts[:2] if arena == "demo" else self.rng.sample(starts, 2)
            for index, node in enumerate(positions):
                fighter_id = team * 2 + index
                self.fighters.append(dict(id=fighter_id, team=team, name=("A" if team == 0 else "B") + str(index + 1),
                                          node=node, alive=True, ready=True, hp=1, max_hp=1))
                if rules_version >= 2:
                    self.fighters[-1]["pinned"] = False
                if rules_version >= 3:
                    self.fighters[-1].update(seriously_injured=False, toughness=3, flesh_wounds=0)
                if rules_version >= AMMO_RULES_VERSION:
                    self.fighters[-1]["out_of_ammo"] = False
        self.round = 1
        self.priority, self.priority_rolls = _priority(self.rng, None)
        self.turn = self.priority
        self.active = None
        self.actions_left = 0
        self.shot_used = False
        self.aimed = False
        self.recovery = None
        self._recovery_queue = []
        self._helpers_used = set()
        self.done = False
        self.winner = None
        self.reason = None
        self._actions = None
        self._position_features = {}

    def snapshot(self):
        return dict(arena=self.map.name, round=self.round, turn=self.turn,
                    phase="End" if self.done or self.recovery else "Action", priority=self.priority,
                    priority_rolls=[roll.copy() for roll in self.priority_rolls],
                    done=self.done, winner=self.winner, reason=self.reason,
                    active=self.active, actions_left=self.actions_left,
                    shot_used=self.shot_used, round_limit=ROUND_LIMIT,
                    nodes=[node.copy() for node in self.map.nodes.values()],
                    edges=[edge.copy() for edge in self.map.edges],
                    pillars=[p.copy() for p in self.map.pillars],
                    fighters=[f.copy() for f in self.fighters],
                    **({"recovery": {**self.recovery, "rolls": self.recovery["rolls"].copy()}
                        if self.recovery else None} if self.rules_version >= 3 else {}),
                    **({"rules_version": self.rules_version, "aimed": self.aimed}
                       if self.rules_version >= 2 else {}))

    def hidden(self, fighter):
        """Prone and in cover makes a living fighter ineligible as a ranged target."""
        return fighter["alive"] and self._prone(fighter) and self.map.nodes[fighter["node"]]["cover"]

    @staticmethod
    def _prone(fighter):
        return fighter.get("pinned", False) or fighter.get("seriously_injured", False)

    def _legal_actions(self):
        if self._actions is None:
            actions = []
            if self.recovery:
                actor = self.recovery["fighter"]
                patient = self.fighters[actor]
                if self.recovery["rolls"]:
                    actions = [dict(fighter=actor, kind="choose_injury", target=i)
                               for i in range(len(self.recovery["rolls"]))]
                else:
                    helpers = [f["id"] for f in self.fighters if f["team"] == patient["team"]
                               and f["alive"] and not self._prone(f) and f["id"] not in self._helpers_used
                               and f["node"] in self.map.aid[patient["node"]]]
                    actions = [dict(fighter=actor, kind="recover", target=i) for i in [None, *helpers]]
            elif not self.done:
                occupied = {f["node"] for f in self.fighters if f["alive"]}
                for f in self.fighters:
                    if not f["alive"] or f["team"] != self.turn:
                        continue
                    if self.active is not None:
                        if f["id"] != self.active:
                            continue
                    elif not f["ready"]:
                        continue
                    actor, start = f["id"], f["node"]
                    actions.append(dict(fighter=actor, kind="hold", target=None))
                    pinned = f.get("pinned", False)
                    if self.rules_version >= 3 and self._prone(f):
                        if self.active is None:
                            actions.extend(dict(fighter=actor, kind="crawl", target=b)
                                           for b in self.map.crawl[start] if b not in occupied)
                        if f["seriously_injured"]:
                            continue
                    if pinned:
                        actions.append(dict(fighter=actor, kind="stand_up", target=None))
                    else:
                        actions.extend(dict(fighter=actor, kind="move", target=b)
                                       for b in self.map.routes[start] if b not in occupied)
                        if self.rules_version >= 2 and not self.aimed:
                            actions.append(dict(fighter=actor, kind="aim", target=None))
                    # Blind Fire is Double and needs a full, unused activation.
                    if f.get("out_of_ammo"):
                        actions.append(dict(fighter=actor, kind="reload", target=None))
                    elif not self.shot_used and (not pinned or self.active is None):
                        shot = "blind_fire" if pinned else "shoot"
                        actions.extend(dict(fighter=actor, kind=shot, target=e["id"])
                                       for e in self.fighters if e["alive"] and e["team"] != self.turn
                                       and e["node"] in self.map.hit[start] and not self.hidden(e))
            self._actions = actions
        return self._actions

    def legal_actions(self):
        return [action.copy() for action in self._legal_actions()]

    @staticmethod
    def _wound_target(toughness):
        # S3 single-damage rifle against a fighter starting at T3.
        return {3: 4, 2: 3, 1: 2}[toughness]

    @staticmethod
    def _injury_face(roll):
        if roll <= 2:
            return "flesh_wound"
        return "out_of_action" if roll == 6 else "serious_injury"

    def _hit_target(self, start, target_node, target_pinned, blind=False, aimed=False):
        prone_at_long_range = target_pinned and (start, target_node) in self.map.long_range
        return self.map.hit[start][target_node] + int(prone_at_long_range) + 2 * int(blind) - int(aimed)

    def shot_hit_target(self, actor, target, kind, aimed):
        """Hit threshold for a legal shot using the fighter states at its declaration."""
        return self._hit_target(actor["node"], target["node"], self._prone(target), kind == "blind_fire", aimed)

    @staticmethod
    def hit_chance(threshold):
        # If a natural six is insufficient, roll a six followed by unmodified BS 4+.
        return 1 / 12 if threshold > 6 else (7 - threshold) / 6

    def _spatial_features(self, fighter, end, prone):
        """Observe relative positions once per candidate station and posture in a decision."""
        start = fighter["node"]
        node = self.map.nodes[end]
        start_distances = self.map.distances[start]
        end_distances = self.map.distances[end]
        nearest_before = nearest_after = None
        visible = []
        ally_sight = []
        incoming = 0
        can_assist = False
        for other in self.fighters:
            if not other["alive"] or other["id"] == fighter["id"]:
                continue
            station = other["node"]
            injured = other.get("seriously_injured", False)
            if other["team"] == self.turn:
                if not injured and not other.get("out_of_ammo"):
                    ally_sight.append(self.map.hit[station])
                if station in self.map.aid[end]:
                    if injured and not prone or fighter.get("seriously_injured", False) and not self._prone(other):
                        can_assist = True
                continue
            before, after = start_distances[station], end_distances[station]
            if nearest_before is None or before < nearest_before:
                nearest_before = before
            if nearest_after is None or after < nearest_after:
                nearest_after = after
            if station in self.map.hit[end] and not self.hidden(other):
                visible.append(station)
            if not injured and not other.get("out_of_ammo") and end in self.map.hit[station] and not (prone and node["cover"]):
                chance = self.hit_chance(self._hit_target(station, end, prone))
                if chance > incoming:
                    incoming = chance
        closing = nearest_before - nearest_after if nearest_before is not None else 0
        crossfire = bool(visible and any(enemy in sight for sight in ally_sight for enemy in visible))
        values = (int(node["cover"]), node["z"], closing, len(visible) / 2, incoming, int(crossfire))
        return values, int(can_assist)

    def features(self, action):
        actor, kind, target = action["fighter"], action["kind"], action["target"]
        f = self.fighters[actor]
        start = f["node"]
        end = target if kind in ("move", "crawl") else start
        actor_pinned = f.get("pinned", False)
        pinned_after = self._prone(f) and kind != "stand_up"
        key = actor, end, pinned_after
        placement = self._position_features.get(key)
        if placement is None:
            placement = self._spatial_features(f, end, pinned_after)
            self._position_features[key] = placement
        spatial, aid_position = placement
        ranged = kind in ("shoot", "blind_fire")
        enemy_pinned = ranged and self.fighters[target].get("pinned", False)
        chance = self.hit_chance(self.shot_hit_target(f, self.fighters[target], kind, self.aimed)) if ranged else 0
        result = [1, int(ranged), int(kind == "hold"), int(kind == "move"), chance, *spatial]
        if self.rules_version >= 2:
            result.extend((int(kind == "aim"), int(kind == "stand_up"), int(kind == "blind_fire"),
                           int(actor_pinned), int(enemy_pinned)))
        if self.rules_version >= 3:
            choosing = kind == "choose_injury"
            face = self._injury_face(self.recovery["rolls"][target]) if choosing else None
            mobile = face == "flesh_wound" and f["toughness"] > 1
            can_follow_shot = self.active is None and spatial[3] > 0
            rifle_ready = not f.get("out_of_ammo")
            result.extend((int(kind == "crawl"), int(f["seriously_injured"]),
                           int(ranged and self.fighters[target]["seriously_injured"]),
                           (7 - self._wound_target(self.fighters[target]["toughness"])) / 6 if ranged else 0,
                           int(kind == "recover"), int(kind == "recover" and target is not None or choosing),
                           int(choosing), int(mobile or face == "serious_injury"), int(mobile), int(aid_position),
                           int(kind == "aim" and can_follow_shot and rifle_ready),
                           int(kind == "move" and can_follow_shot and rifle_ready)))
            if self.rules_version >= AMMO_RULES_VERSION:
                result.extend((int(kind == "reload"), int(not rifle_ready),
                               int(ranged and self.fighters[target]["out_of_ammo"]),
                               int(kind == "reload" and can_follow_shot and not actor_pinned)))
        return result

    def step(self, action):
        if action not in self._legal_actions():
            raise ValueError("Action is not legal in the current game state")
        actor, kind, target = action["fighter"], action["kind"], action["target"]
        f = self.fighters[actor]
        start = f["node"]
        event = {"round": self.round, "kind": kind, "fighter": actor, "target": target,
                 "from": start, "to": start, "team": self.turn, "rolls": [], "removed": None,
                 "route": None, "new_round": None}
        if self.rules_version >= 3:
            event["injuries"] = []
        if self.recovery:
            self._recover(f, kind, target, event)
            self._actions = None
            self._position_features.clear()
            return event
        if self.active is None:
            self.active = actor
            f["ready"] = False
            self.actions_left = 2
        self.actions_left -= 1
        if kind == "hold":
            self.actions_left = 0
            event["text"] = f'{f["name"]} holds position.'
        elif kind in ("move", "crawl"):
            f["node"] = target
            route = self.map.routes[start][target]
            verb = "moves"
            if kind == "crawl":
                self.actions_left = 0
                verb = "crawls"
            event.update(to=target, route=route, text=f'{f["name"]} {verb} to {self.map.nodes[target]["label"]} via {route}.')
        elif kind == "stand_up":
            f["pinned"] = False
            event["text"] = f'{f["name"]} stands up.'
        elif kind == "aim":
            self.aimed = True
            event["text"] = f'{f["name"]} takes aim.'
        elif kind == "reload":
            event["ammo"] = self._ammunition(f, firepower=None)
            outcome = "reloads" if event["ammo"]["passed"] else "fails to reload"
            event["text"] = f'{f["name"]} {outcome}.'
        else:
            self._ranged_attack(f, event)
        if self.actions_left == 0:
            self.active = None
            self.shot_used = False
            self.aimed = False
            ready = {f["team"] for f in self.fighters if f["alive"] and f["ready"]}
            if 1 - self.turn in ready:
                self.turn = 1 - self.turn
            elif self.turn not in ready:
                self._end_round(event)
        self._actions = None
        self._position_features.clear()
        return event

    def _ammunition(self, fighter, firepower):
        """One check on a firepower ammo symbol or a voluntary Reload action."""
        check = passed = None
        if firepower == 1 or firepower is None:
            check = self.rng.randint(1, 6)
            passed = check >= AMMO_TARGET
            fighter["out_of_ammo"] = not passed
        return dict(firepower=firepower, check=check, target=AMMO_TARGET, passed=passed,
                    out_of_ammo=fighter["out_of_ammo"])

    def _ranged_attack(self, f, event):
        target, kind = event["target"], event["kind"]
        enemy = self.fighters[target]
        blind = kind == "blind_fire"
        if blind:
            self.actions_left = 0
        threshold = self.shot_hit_target(f, enemy, kind, self.aimed)
        roll = self.rng.randint(1, 6)
        if self.rules_version >= AMMO_RULES_VERSION:
            # Firepower is rolled alongside the initial hit die, once per attack.
            # Ammo state affects subsequent declarations; the current shot resolves in full.
            event["ammo"] = self._ammunition(f, self.rng.randint(1, 6))
        hit = roll >= threshold
        event.update(to=enemy["node"], hit_target=threshold, rolls=[roll])
        if threshold > 6 and roll == 6:
            confirm = self.rng.randint(1, 6)
            event["rolls"].append(confirm)
            hit = confirm >= 4
        if self.rules_version >= 2:
            event.update(hit=hit, pinned=None, improbable=threshold > 6, aimed_shot=self.aimed)
            if hit and not self._prone(enemy):
                enemy["pinned"] = True
                event["pinned"] = target
        self.shot_used = True
        outcome = "miss"
        if hit:
            wound = self.rng.randint(1, 6)
            event["rolls"].append(wound)
            outcome = "no wound"
            wound_target = 4
            if self.rules_version >= 3:
                wound_target = self._wound_target(enemy["toughness"])
                event["wound_target"] = wound_target
            if wound >= wound_target and self.rules_version >= 3:
                enemy["hp"] = max(0, enemy["hp"] - 1)
                if enemy["hp"] == 0:
                    record = self._resolve_injury(enemy, "shot", [self.rng.randint(1, 6)], 0, None)
                    event["injuries"].append(record)
                    if record["removed"]:
                        event["removed"] = target
                    outcome = self._describe_injury(record)
            elif wound >= wound_target:
                enemy.update(alive=False, ready=False, hp=0)
                if self.rules_version >= 2:
                    enemy["pinned"] = False
                event["removed"] = target
                outcome = "out of action"
            elif event.get("pinned") is not None:
                outcome = "pinned, no wound"
        verb = "blind fires" if blind else ("fires an aimed shot" if self.aimed else "fires")
        event["text"] = f'{f["name"]} {verb} at {enemy["name"]}: {outcome}.'
        if event.get("ammo", {}).get("out_of_ammo"):
            event["text"] += " Rifle out of ammo."

    def _end_round(self, event):
        if self.rules_version >= 3:
            self._helpers_used.clear()
            # Each gang resolves its casualties together, with Priority going first.
            self._recovery_queue = [f["id"] for team in (self.priority, 1 - self.priority) for f in self.fighters
                                    if f["team"] == team and f["alive"] and f["seriously_injured"]]
            if self._recovery_queue:
                self._next_recovery(event)
                return
        self._finish_round(event)

    @staticmethod
    def _describe_injury(record):
        outcome = record["result"].replace("_", " ")
        return outcome + (" (out of action)" if record["removed"] and outcome != "out of action" else "")

    def _resolve_injury(self, fighter, source, rolls, chosen, helper):
        before = fighter["toughness"]
        result = self._injury_face(rolls[chosen]) if chosen is not None else None
        if result == "flesh_wound":
            fighter["flesh_wounds"] += 1
            fighter["toughness"] -= 1
            if source == "recovery":
                fighter.update(seriously_injured=False, pinned=True)
        elif result == "serious_injury":
            fighter.update(seriously_injured=True, pinned=False)
        if result == "out_of_action" or fighter["toughness"] == 0:
            fighter.update(alive=False, ready=False, hp=0, pinned=False, seriously_injured=False)
        return dict(source=source, fighter=fighter["id"], rolls=rolls.copy(), chosen=chosen, result=result,
                    helper=helper, toughness_before=before, toughness_after=fighter["toughness"],
                    removed=not fighter["alive"])

    def _recover(self, patient, kind, target, event):
        if kind == "recover":
            helper = target
            rolls = [self.rng.randint(1, 6)]
            if helper is not None:
                self._helpers_used.add(helper)
                rolls.append(self.rng.randint(1, 6))
            if helper is not None and self._injury_face(rolls[0]) != self._injury_face(rolls[1]):
                self.recovery.update(helper=helper, rolls=rolls)
                event["injuries"].append(self._resolve_injury(patient, "recovery", rolls, None, helper))
                event["text"] = f'{self.fighters[helper]["name"]} assists {patient["name"]}. Choose a recovery die.'
                return
            chosen = 0
        else:
            helper, rolls, chosen = self.recovery["helper"], self.recovery["rolls"], target
        record = self._resolve_injury(patient, "recovery", rolls, chosen, helper)
        event["injuries"].append(record)
        if record["removed"]:
            event["removed"] = patient["id"]
        event["text"] = f'{patient["name"]} recovery: {self._describe_injury(record)}.'
        self._next_recovery(event)

    def _next_recovery(self, event):
        if self._recovery_queue:
            actor = self._recovery_queue.pop(0)
            self.recovery = dict(fighter=actor, helper=None, rolls=[])
            self.turn = self.fighters[actor]["team"]
        else:
            self.recovery = None
            self._finish_round(event)

    def _finish_round(self, event):
        live = {f["team"] for f in self.fighters if f["alive"]}
        if len(live) < 2:
            self.done, self.reason = True, "elimination"
            self.winner = next(iter(live), None)
        elif self.round == ROUND_LIMIT:
            self.done, self.reason = True, "round_limit"
        else:
            self.round += 1
            self.priority, self.priority_rolls = _priority(self.rng, self.priority)
            self.turn = self.priority
            for f in self.fighters:
                f["ready"] = f["alive"]
            event["new_round"] = self.round
            event["priority_rolls"] = [r.copy() for r in self.priority_rolls]
