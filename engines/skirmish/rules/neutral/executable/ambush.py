"""Five-tile ambush adjudication with player choices and measured placements as inputs.

Distances are game measurements. Placement tests complement the board's normal
overlap and terrain checks. For score comparisons the first list element is
the attacking side. All callbacks return values without changing the inputs.
"""
from math import isfinite

from .checks import characteristic
from .rounds import d6
from .scenarios import container_end, tile_score, tile_score_end


def _distance(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("expected nonnegative measured inches")
    return value


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected a nonnegative count")
    return value


def _unit_ids(values):
    if (not isinstance(values, list) or not all(isinstance(value, str) and value for value in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected a list of distinct unit IDs")
    return values


def assign_roles(*, mode, chooser=None, roll_pairs=None, chosen_role=None):
    """Side 0 and side 1 here identify players before assigning encounter roles."""
    if mode == "campaign":
        if type(chooser) is not int or chooser not in (0, 1):
            raise ValueError("identify the participant who chose the encounter")
        return {"attacker": chooser, "defender": 1 - chooser, "pairs_used": 0}
    if mode != "standalone":
        raise ValueError("mode must be campaign or standalone")
    pairs = [] if roll_pairs is None else roll_pairs
    if not isinstance(pairs, list):
        raise ValueError("roll_pairs must be a list of pairs")
    for index, pair in enumerate(pairs, 1):
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("supply one D6 per side")
        first, second = (d6(face) for face in pair)
        if first == second:
            continue
        winner = 0 if first > second else 1
        if chosen_role is None:
            return {"request": "choose_role", "chooser": winner, "pairs_used": index}
        if chosen_role not in ("attacker", "defender"):
            raise ValueError("choose attacker or defender")
        attacker = winner if chosen_role == "attacker" else 1 - winner
        return {"attacker": attacker, "defender": 1 - attacker, "pairs_used": index}
    return {"request": "roll_off_pair", "pairs_used": len(pairs)}


def board_and_crew(*, defender_places_barricades):
    if type(defender_places_barricades) is not bool:
        raise ValueError("choose whether the defender places all barricades")
    return {"central_tile_placer": "defender", "outer_tiles_per_side": 2,
            "outer_tiles_alternate": True, "layout": "cross_adjacent_to_centre",
            "defender_places_all_barricades": defender_places_barricades,
            "crew_rule": "m.crew_choose", "chosen_units_per_side": 10}


def first_group(*, crew, groups, first_group_index, central_unit, distances_to_first):
    """The anchor is placed at the central tile's centre before measuring its group."""
    members = _unit_ids(crew)
    if not isinstance(groups, list) or not groups or any(len(_unit_ids(g)) < 2 for g in groups):
        raise ValueError("partition defenders into groups of at least two")
    assigned = _unit_ids([uid for group in groups for uid in group])
    if set(assigned) != set(members):
        raise ValueError("groups must partition the chosen defending crew")
    if type(first_group_index) is not int or not 0 <= first_group_index < len(groups):
        raise ValueError("unknown first group")
    group = groups[first_group_index]
    if central_unit not in group or set(distances_to_first) != set(group) - {central_unit}:
        raise ValueError("identify the central unit and each other member's distance")
    outside = [uid for uid in group if uid != central_unit and _distance(distances_to_first[uid]) > 2]
    return {"legal": not outside, "outside_radius": outside, "anchor": central_unit,
            "anchor_location": "centre_of_central_tile",
            "next": "deploy_attackers" if not outside else "revise_group_positions"}


def outer_deployment(*, on_outer_tile, distance_from_edge):
    return {"legal": bool(on_outer_tile and _distance(distance_from_edge) <= 6)}


def later_group(*, die, placements):
    """Nominate one group, then supply a single die and its members' placements.

    Each placement includes distance to its nearest already-deployed defender
    on the central tile, or to its nearest opponent, according to the die.
    A null distance denotes no legally measurable proximity.
    """
    dispersed = d6(die) == 6
    field = "nearest_enemy" if dispersed else "nearest_deployed_central_defender"
    if len(_unit_ids([p["unit"] for p in placements])) < 2:
        raise ValueError("nominated groups have at least two members")
    outside = []
    for placement in placements:
        distance = placement[field]
        close = distance is not None and _distance(distance) <= 2
        if close == dispersed:
            outside.append(placement["unit"])
    return {"legal": not outside, "invalid_units": outside,
            "placement": "outside_enemy_radius" if dispersed else "inside_friendly_radius"}


def opening_priority(*, die, outside_zone_count):
    total = d6(die) + _count(outside_zone_count)
    return {"total": total, "holder": "defender" if total >= 7 else "attacker"}


def opening_limit(*, round_number, composure, dice=None, modifier=0):
    """Return the scenario ceiling. Additional rules govern other action limits."""
    if type(round_number) is not int or round_number < 1:
        raise ValueError("round_number must start at one")
    if round_number != 1:
        return {"scenario_limit": None, "dice_used": 0}
    checked = characteristic("t.composure", composure, dice, roll_modifier=modifier)
    return {"scenario_limit": None if checked["passed"] else 1, "dice_used": checked["dice_used"]}


def casualty_points(*, current_score, opposing_rank, departure, counts_as_scenario_casualty=None):
    """Ordinary side-morale flight has casualty equivalence for scenario scoring (p20)."""
    _count(current_score)
    if departure not in ("casualty", "side_morale_flight", "other_flight", "scenario_exit"):
        raise ValueError("identify the specific departure event")
    if counts_as_scenario_casualty is None:
        counts_as_scenario_casualty = departure == "side_morale_flight"
    elif type(counts_as_scenario_casualty) is not bool:
        raise ValueError("casualty equivalence must be a boolean")
    event = "casualty" if departure == "casualty" or counts_as_scenario_casualty else "unscored"
    return tile_score(current_score=current_score, opposing_rank=opposing_rank, departure=event)


def ending(*, round_end, on_board, points, bonus_d3=None):
    """Apply the terminal D3 before comparing both sides' objective points."""
    result = container_end(round_end=round_end, on_board=on_board, points=points, bonus_d3=bonus_d3)
    updated = result["points"]
    if "unresolved" in result:
        return {"status": "unresolved", "winner": None, "unresolved": result["unresolved"], "points": updated}
    outcome = tile_score_end(round_end=round_end, on_board=on_board, points=updated)
    return {**outcome, "points": updated}


RULES = {
    "m.cross_ambush_roles": assign_roles, "m.cross_ambush_setup": board_and_crew,
    "m.cross_ambush_first_group": first_group, "m.cross_ambush_outer": outer_deployment,
    "m.cross_ambush_later_group": later_group, "m.cross_ambush_priority": opening_priority,
    "m.ambush_limit": opening_limit, "m.cross_ambush_points": casualty_points,
    "m.cross_ambush_end": ending,
}
