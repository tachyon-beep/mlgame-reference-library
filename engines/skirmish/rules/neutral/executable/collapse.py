"""Structure attacks, board loss and escape credit on page 400."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3


def setup(crew_values):
    ratings = _counts(crew_values)
    return {"chosen_crew_size": 6, "structure_at_centre": True, "resistance": 9, "reserve_points": 10,
            "chosen_cards_max": [2] * len(ratings), "optional_random": [int(v == min(ratings)) for v in ratings]}


def damage(attack, reserve, damage_inflicted, gap=None, ranged_attack_hit=None):
    remaining = _count(reserve)
    if remaining > 10 or attack not in ("contact", "ranged"):
        raise ValueError("Supply the structure's current reserve and attack method")
    if not remaining or (attack == "ranged" and _distance(gap) > 12):
        return {"permitted": False}
    hit = attack == "contact" or _flag(ranged_attack_hit)
    loss = min(remaining, _count(damage_inflicted)) if hit else 0
    return {"hit": hit, "credit_damage": loss, "reserve": remaining - loss, "destroyed": loss == remaining,
            "trigger_shock": loss > 0}


def shock(reflex, face, ledge_distance=None, modifier=0):
    passed = characteristic("t.reflex", reflex, [face], roll_modifier=modifier)["passed"]
    suppressed = face == 1 or not passed
    return {"suppressed": suppressed, "hit_strength": 3 if face == 1 else None,
            "test_fall": suppressed and ledge_distance is not None and _distance(ledge_distance) <= 1}


def expand(destroyed, completed_expansions, distances, farthest_board_point):
    previous = _count(completed_expansions)
    if not _flag(destroyed):
        return {"active": False}
    radius = 6 * (previous + 1)
    covered = [unit for unit, gap in distances.items() if _distance(gap) <= radius]
    return {"radius": radius, "removed_roll_injury": covered, "full_board_lost": _distance(farthest_board_point) <= radius}


def escape(destroyed, moved_off_edge):
    legal = _flag(destroyed) and _flag(moved_off_edge)
    return {"escaped": legal, "counts_as_casualty": legal, "roll_lasting_injury": False}


def victory(escapes, structure_damage):
    counts = _counts(escapes)
    losses = _counts(structure_damage, sides=len(counts))
    leaders = [i for i, count in enumerate(counts) if count == max(counts)]
    highest_damage = max(losses[i] for i in leaders)
    winners = [i for i in leaders if losses[i] == highest_damage and highest_damage > 0]
    return {"winner": winners[0] if len(winners) == 1 else None}


def experience(participated, damaged_structure, escaped):
    return {"experience": sum(map(_flag, (participated, damaged_structure, escaped)))}


def standing(won, escaped_units, failed_morale, face=None):
    return {"standing": (_d3(face) if _flag(won) else 0) + int(_count(escaped_units) > 0) - int(_flag(failed_morale))}


RULES = {"m.collapse_setup": setup, "m.structure_damage": damage, "m.structure_shock": shock,
         "m.collapse_expand": expand, "m.collapse_escape": escape, "m.collapse_victory": victory,
         "m.collapse_experience": experience, "m.collapse_standing": standing}
