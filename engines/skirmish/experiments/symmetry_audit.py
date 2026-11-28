"""Audit conditional team-swap symmetry of released v5, including a reproduced sight-line exception."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import isclose
from pathlib import Path
from random import Random

from calibrated_lineup import load_lineup
from engine import Game
from policy import choose, distribution
from workshop import MIRROR


GEO_BASE, MAPS = 511000, 4096
MATCH_BASE, TRACE_MAPS, MATCHES_PER_MAP = 511_000_000, 32, 4
TOL = 1e-12


def fighter(value):
    return None if value is None else value ^ 2


def side(value):
    return None if value is None else 1 - value


def action_key(action, mirrored=False):
    who, kind, target = action["fighter"], action["kind"], action["target"]
    if mirrored:
        who = fighter(who)
        if kind in ("move", "crawl"):
            target = MIRROR[target]
        elif kind in ("shoot", "blind_fire", "recover"):
            target = fighter(target)
        # choose_injury's target is a die index.
    return who, kind, target


def actors(g):
    rows = []
    for f in g.fighters:
        rows.append(
            {
                **f,
                "id": fighter(f["id"]),
                "team": side(f["team"]),
                "node": MIRROR[f["node"]],
                "name": ("B" if f["team"] == 0 else "A") + f["name"][1:],
            }
        )
    return sorted(rows, key=lambda r: r["id"])


def mirrored_state(g):
    recovery = None
    if g.recovery:
        r = g.recovery
        recovery = {
            **r,
            "fighter": fighter(r["fighter"]),
            "helper": fighter(r["helper"]),
            "rolls": r["rolls"].copy(),
        }
    return dict(
        fighters=actors(g),
        turn=side(g.turn),
        priority=side(g.priority),
        priority_rolls=[r[::-1] for r in g.priority_rolls],
        active=fighter(g.active),
        winner=side(g.winner),
        round=g.round,
        actions_left=g.actions_left,
        shot_used=g.shot_used,
        aimed=g.aimed,
        done=g.done,
        reason=g.reason,
        recovery=recovery,
        _recovery_queue=[fighter(f) for f in g._recovery_queue],
        _helpers_used={fighter(f) for f in g._helpers_used},
    )


def mirror(g):
    twin = Game(g.map.name, 0, rules_version=5)
    vars(twin).update(mirrored_state(g))
    return twin


def mirror_event(event):
    original = dict(event)
    original.pop(
        "text"
    )  # Human-readable names of fighters and destination stations change.
    result = {
        **original,
        "team": side(event["team"]),
        "fighter": fighter(event["fighter"]),
        "target": action_key(event, True)[2],
        "from": MIRROR[event["from"]],
        "to": MIRROR[event["to"]],
        "removed": fighter(event["removed"]),
    }
    if "pinned" in result:
        result["pinned"] = fighter(result["pinned"])
    if "priority_rolls" in result:
        result["priority_rolls"] = [r[::-1] for r in result["priority_rolls"]]
    result["injuries"] = [
        {**r, "fighter": fighter(r["fighter"]), "helper": fighter(r["helper"])}
        for r in result["injuries"]
    ]
    return result


class Dice:
    def __init__(self, rng=None, rolls=()):
        self.rng = rng
        self.rolls = list(rolls)
        self.draws = []

    def randint(self, low, high):
        assert (low, high) == (1, 6)
        roll = self.rng.randint(1, 6) if self.rng else self.rolls.pop(0)
        self.draws.append(roll)
        return roll


def terrain(g):
    m = g.map
    counts = Counter()
    for a, n in m.nodes.items():
        c = MIRROR[a]
        twin = m.nodes[c]
        counts["coordinates"] += int(
            not (
                isclose(n["x"] + twin["x"], 10, abs_tol=1e-12, rel_tol=0)
                and n["y"] == twin["y"]
                and n["z"] == twin["z"]
            )
        )
        counts["cover"] += n["cover"] != twin["cover"]
        for b in m.nodes:
            d = MIRROR[b]
            counts["route"] += m.routes[a].get(b) != m.routes[c].get(d)
            counts["distance"] += m.distances[a][b] != m.distances[c][d]
            counts["crawl"] += (b in m.crawl[a]) != (d in m.crawl[c])
            counts["assistance"] += (b in m.aid[a]) != (d in m.aid[c])
            counts["hit_threshold_or_visibility"] += m.hit[a].get(b) != m.hit[c].get(d)
            counts["legal_long_range_pair"] += ((a, b) in m.long_range) != (
                (c, d) in m.long_range
            )
    counts["pillars"] += sum(
        not any(
            isclose(10 - p["x"], q["x"], abs_tol=1e-12, rel_tol=0)
            and p["y"] == q["y"]
            and p["radius"] == q["radius"]
            for q in m.pillars
        )
        for p in m.pillars
    )
    return {k: n for k, n in counts.items() if n}


def inspect(g, twin, models, stats, chosen_model=None, sampler=None):
    left = {action_key(a): a for a in g.legal_actions()}
    right = {action_key(a, True): a for a in twin.legal_actions()}
    stats["states"] += 1
    stats["legal_pairs"] += len(left)
    stats["reordered_states"] += list(left) != list(right)
    stats["states_with_pinned"] += any(f["pinned"] for f in g.fighters)
    stats["states_with_serious_injury"] += any(
        f["seriously_injured"] for f in g.fighters
    )
    stats["states_with_out_of_ammo"] += any(f["out_of_ammo"] for f in g.fighters)
    stats["states_with_helper_option"] += any(
        k == "recover" and t is not None for who, k, t in left
    )
    stats["states_with_injury_choice"] += any(
        k == "choose_injury" for who, k, t in left
    )
    if left.keys() != right.keys():
        raise AssertionError(
            f"Different legal actions at {g.map.name}, round {g.round}: {left.keys() ^ right.keys()}"
        )
    for k, a in left.items():
        if g.features(a) != twin.features(right[k]):
            raise AssertionError(
                f"Unequal features at {g.map.name}, round {g.round}, {k}"
            )
    for model in models.values():
        d = distribution(g, model)
        other = {
            action_key(row["action"], True): row["probability"]
            for row in distribution(twin, model)
        }
        err = max(
            abs(row["probability"] - other[action_key(row["action"])]) for row in d
        )
        stats["max_probability_delta"] = max(stats["max_probability_delta"], err)
        stats["mapped_probabilities"] += len(d)
        if err > TOL:
            raise AssertionError(f"Probability delta {err}")
    if chosen_model is not None:
        state = sampler.getstate()
        choice = choose(g, chosen_model, sampler)
        secondary = Random(0)
        secondary.setstate(state)
        unforced = choose(twin, chosen_model, secondary)
        stats["same_uniform_different_action"] += action_key(choice) != action_key(
            unforced, True
        )
        return choice, right[action_key(choice)]


def verify_step(g, twin, choice, twin_choice, stats):
    g.rng.draws.clear()
    event = g.step(choice)
    rolls = g.rng.draws.copy()
    if "priority_rolls" in event:
        # The engine assigns the first roll in each priority pair to gang zero.
        # Swap these rolls only so each logical gang receives the same value.
        priority = event["priority_rolls"]
        n = 2 * len(priority)
        assert rolls[-n:] == [die for pair in priority for die in pair]
        rolls[-n:] = [die for pair in priority for die in reversed(pair)]
        stats["priority_pairs_swapped"] += len(priority)
    twin.rng = Dice(rolls=rolls)
    twin_event = twin.step(twin_choice)
    assert not twin.rng.rolls, "Mirror consumed fewer dice"
    twin_event.pop("text")
    assert mirror_event(event) == twin_event, "Mapped mechanics event differs"
    state = mirrored_state(g)
    assert all(value == getattr(twin, key) for key, value in state.items()), (
        "Mirrored successor state differs"
    )
    stats["transition_" + choice["kind"]] += 1
    stats["d6_draws"] += len(rolls)


def trajectory(name, seed, tier, ref_side, models, stats):
    g = Game(name, seed, rules_version=5)
    stats["naturally_mirrored_deployments"] += all(
        MIRROR[g.fighters[i]["node"]] == g.fighters[i + 2]["node"] for i in (0, 1)
    )
    twin = mirror(g)
    g.rng = Dice(g.rng)
    rngs = [Random(seed * 8 + 1 + s) for s in (0, 1)]
    while not g.done:
        weight = models["reference" if g.turn == ref_side else tier]
        choice, mapped = inspect(g, twin, models, stats, weight, rngs[g.turn])
        verify_step(g, twin, choice, mapped, stats)
    stats["complete_games"] += 1


def clearance(start, end, pillar, convert):
    x, y, r = [convert(str(pillar[k])) for k in ("x", "y", "radius")]
    a, b = [convert(str(start[k])) for k in ("x", "y")]
    dx, dy = convert(str(end["x"])) - a, convert(str(end["y"])) - b
    t = ((x - a) * dx + (y - b) * dy) / (dx * dx + dy * dy)
    assert 0 <= t <= 1
    return (a + t * dx - x) ** 2 + (b + t * dy - y) ** 2 - r * r


def repro(models, workshop_version):
    g = Game(f"workshop-v{workshop_version}-512056", seed=511090000, rules_version=5)
    g.turn = g.priority = 0
    for f, node in zip(g.fighters, ("ramp", "a1", "pit", "b1")):
        f["node"] = node
    twin = mirror(g)
    shot = (0, "shoot", 2)
    probabilities = {}
    for name, model in models.items():
        west = {
            action_key(r["action"]): r["probability"] for r in distribution(g, model)
        }
        east = {
            action_key(r["action"], True): r["probability"]
            for r in distribution(twin, model)
        }
        probabilities[name] = {"west": west.get(shot, 0.0), "east": east.get(shot, 0.0)}
    pairs = []
    for start, p in (("ramp", g.map.pillars[2]), ("stair", g.map.pillars[3])):
        a, b = g.map.nodes[start], g.map.nodes["pit"]
        pairs.append(
            {
                "from": start,
                "to": "pit",
                "threshold": g.map.hit[start].get("pit"),
                "exact_clearance_squared_minus_radius_squared": str(
                    clearance(a, b, p, Fraction)
                ),
                "float_clearance_squared_minus_radius_squared": clearance(
                    a, b, p, float
                ),
            }
        )
    shared = {(action_key(a)): g.features(a) for a in g.legal_actions()}
    changed = set()
    for action in twin.legal_actions():
        key = action_key(action, True)
        if key in shared:
            changed.update(
                n
                for n, west, east in zip(
                    g.feature_names, shared[key], twin.features(action)
                )
                if west != east
            )
    return {
        "map": g.map.name,
        "nodes_in_fighter_order": [f["node"] for f in g.fighters],
        "rays": pairs,
        "shoot_probabilities": probabilities,
        "differing_shared_features": sorted(changed),
    }


def audit(workshop_version=1):
    models, _ = load_lineup()
    mismatch = {}
    for i in range(GEO_BASE, GEO_BASE + MAPS):
        name = f"workshop-v{workshop_version}-{i}"
        diff = terrain(Game(name, seed=511000000, rules_version=5))
        if diff:
            mismatch[name] = diff
    stats = Counter()
    for i in range(TRACE_MAPS):
        for j in range(MATCHES_PER_MAP):
            tier = ("rookie", "regular", "veteran")[(i + j) % 3]
            trajectory(
                f"workshop-v{workshop_version}-{GEO_BASE + i}",
                MATCH_BASE + 1000 * i + j,
                tier,
                j % 2,
                models,
                stats,
            )
    return {
        "rules_version": 5,
        "checkpoints": list(models),
        "maps_scanned": MAPS,
        "first_map": GEO_BASE,
        "geometry_discrepancies": mismatch,
        "fixed_demo_comparison": terrain(Game("demo", rules_version=5)),
        "trajectory_maps": TRACE_MAPS,
        "full_matches_per_map": MATCHES_PER_MAP,
        "seed_base": MATCH_BASE,
        "observations_and_transitions": dict(stats),
        "absolute_probability_tolerance": TOL,
        "reproduction": repro(models, workshop_version),
        "workshop_version": workshop_version,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).with_name("symmetry-v5.json")
    )
    parser.add_argument("--workshop-version", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(audit(args.workshop_version), indent=2, sort_keys=True) + "\n"
    )
