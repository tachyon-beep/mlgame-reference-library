"""Mirrored workshop terrain shared by both sight compiler revisions, independent of match RNG."""

from itertools import combinations
from math import dist
from random import Random
import re


MAX_SEED = 2**32 - 1
_NAME = re.compile(r"workshop-v[12]-(0|[1-9][0-9]{0,9})\Z")
MIRROR = {"a0": "b0", "a1": "b1", "quay": "dock", "west": "east", "ramp": "stair",
          "north": "south", "loft": "perch", "bridge": "bridge", "pit": "pit", "hub": "hub"}
MIRROR.update({b: a for a, b in list(MIRROR.items())})


def workshop_seed(name):
    match = _NAME.fullmatch(name)
    if not match or int(match[1]) > MAX_SEED:
        raise ValueError(f"Expected workshop-v1- or workshop-v2- followed by a canonical decimal seed from 0 to {MAX_SEED}")
    return int(match[1])


def _xy(node):
    return node["x"], node["y"]


def _segment_clearance(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return dist(point, (a[0] + t * dx, a[1] + t * dy))


def _pillars(rng, nodes, edges):
    """Place tanks across real sight lines, with a clearance around every walkable segment."""
    ground = [n for n in nodes.values() if n["z"] == 0]
    walkways = [(_xy(nodes[e["a"]]), _xy(nodes[e["b"]])) for e in edges]
    chords = [(a, b) for a, b in combinations(ground, 2)
              if 1.8 <= dist(_xy(a), _xy(b)) <= 4.9]
    rng.shuffle(chords)
    tanks = []
    pairs = rng.choice((1, 2))
    for a, b in chords:
        t = rng.choice((.33, .42, .5, .58, .67))
        x = round(a["x"] + t * (b["x"] - a["x"]), 2)
        x = min(x, round(10-x, 2))
        y = round(a["y"] + t * (b["y"] - a["y"]), 2)
        radius = rng.choice((.23, .27, .31, .35))
        if x < .7 or x + radius + .15 >= 5:
            continue
        if any(_segment_clearance((x, y), p, q) < radius + .12 for p, q in walkways):
            continue
        if any(dist((x, y), (px, py)) < radius + pr + .2 for px, py, pr in tanks):
            continue
        tanks.extend(((x, y, radius), (round(10-x, 2), y, radius)))
        if len(tanks) == 2 * pairs:
            break
    if not tanks:
        # Starts have a clear, unconnected chord at the back wall on both sides.
        x = nodes["a0"]["x"]
        y = round((nodes["a0"]["y"] + nodes["a1"]["y"]) / 2, 2)
        tanks = [(x, y, .22), (round(10-x, 2), y, .22)]
    return tanks


def generate(name):
    """Return nodes, undirected typed edges and low sight blockers for a map identifier."""
    rng = Random(workshop_seed(name))
    nodes = {}
    # Coordinates stay on a .05-unit grid. Both teams get the same grades and angles.
    specs = [
        ("a0", .15, 1.85, 0, "gate"), ("a1", .15, 4.65, 0, "loading bay"),
        ("quay", 1.6, 3.65, 0, "quay"), ("ramp", 2.15, 2.35, 0, "stairwell"),
        ("west", 3.30, 4.50, 0, "floor station"), ("north", 1.85, 1.15, 1, "gantry"),
        ("loft", 3.65, 1.60, 1, "platform"), ("pit", 5, 4.60, 0, "Sump"),
        ("hub", 5, 2.95, 0, "Workshop hub"), ("bridge", 5, 1.10, 1, "Skybridge"),
    ]
    cover = set(rng.sample(("quay", "ramp", "west", "north", "loft"), rng.randint(1, 3)))
    cover.add(rng.choice(("pit", "hub", "bridge")))
    for key, x, y, z, label in specs:
        twin = MIRROR[key]
        if key not in ("a0", "a1") and twin != key:
            x = round(x + rng.randint(-3, 3) * .05, 2)
        y = round(y + rng.randint(-3, 3) * .05, 2)
        left = label if twin == key else "West " + label
        nodes[key] = dict(id=key, x=x, y=y, z=z, label=left, cover=key in cover)
        if twin != key:
            nodes[twin] = dict(id=twin, x=round(10-x, 2), y=y, z=z, label="East " + label, cover=key in cover)

    edges = []

    def link(a, b, kind="walk"):
        edges.append(dict(a=a, b=b, kind=kind))
        if {a, b} != {MIRROR[a], MIRROR[b]}:
            edges.append(dict(a=MIRROR[a], b=MIRROR[b], kind=kind))

    # The backbone connects both deployment areas on both levels. The input side
    # changes which junctions feed the central stations, with mirrored counterparts.
    link("a0", rng.choice(("quay", "ramp")))
    link("a1", rng.choice(("quay", "west")))
    link("quay", "ramp")
    link("quay", "west")
    link("west", "pit")
    link(rng.choice(("ramp", "west")), "hub")
    link("north", "loft")
    link("loft", "bridge")
    if rng.randrange(2):
        link("ramp", "west")
    if rng.randrange(2):
        link("hub", "pit")
    if rng.randrange(2):
        link("loft", "perch")
    # Distinct lower stations and distinct upper landings ensure two usable entries.
    for start, end, kind in ((rng.choice(("quay", "ramp")), "north", "ladder"),
                             (rng.choice(("ramp", "west")), "loft", "stairs")):
        link(start, end, kind)
    return nodes, edges, _pillars(rng, nodes, edges)
