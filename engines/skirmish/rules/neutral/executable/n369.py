"""Spreading-area encounter, pp38–39, 85, 356, 369.

The caller supplies directional measurements from the random bearing and
current board. Count the phase-opening markers before rolling for spread.
Sight across mixed terrain reports the outcome only when the competing
interpretations of the six-inch limit agree.
"""
from .ambush import _count, _distance, _unit_ids
from .burning import burn_apply
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts, _d3


def setup(*, board, pools, selected, starting_values):
    formats = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in formats or len(selected) != 2 or len(pools) != 2:
        raise ValueError("Supply one board format and two pools and crews")
    values = _counts(starting_values, sides=2)
    decks = [_unit_ids(crew) for crew in pools]
    if any(len(deck) < 10 for deck in decks):
        return {"unresolved": "short_starting_crew", "required": 10}
    crews = [_unit_ids(crew) for crew in selected]
    if any(len(crew) != 10 or not set(crew) <= set(deck) for crew, deck in zip(crews, decks)):
        raise ValueError("Choose ten eligible members per side")
    return {"board_and_deployment": formats[board], "crews": [crew.copy() for crew in crews],
            "initial_site": "central_tile" if board == "tile" else "board_centre",
            "opening_random": [2, 2], "optional_extra_random": [max(0, values[1-i]-v)//100 for i,v in enumerate(values)]}


def coverage(*, board, unit_tile=None, marked_tiles=None, marker_gaps=None):
    if board == "tile":
        _unit_ids([unit_tile])
        return {"covered": unit_tile in _unit_ids(marked_tiles)}
    if board == "open":
        if not isinstance(marker_gaps, list):
            raise ValueError("Supply measured distances to the existing markers")
        gaps = [_distance(gap) for gap in marker_gaps]
        return {"covered": any(gap <= 12 for gap in gaps)}
    raise ValueError("Choose tile or open")


def exposure(*, covered, activation_boundary, on_board, already_burning=False, die=None):
    if activation_boundary not in ("start", "end", "other"):
        raise ValueError("Supply an activation boundary")
    return burn_apply(hit=_flag(covered) and activation_boundary != "other", on_board=on_board,
                      already_burning=already_burning, die=die)


def restriction(*, covered, respirator, move_actions_already, severely_injured):
    """Evaluate the named Move action and the immediate casualty clause independently."""
    inside, protected, severe = map(_flag, (covered, respirator, severely_injured))
    count = _count(move_actions_already)
    return {"removed": inside and severe,
            "move_permitted_by_area": not inside or protected or count == 0}


def sight(*, whole_line_inches, covered_path_inches):
    total, inside = _distance(whole_line_inches), _distance(covered_path_inches)
    if inside > total:
        raise ValueError("The affected part cannot exceed the length of the line")
    if inside == 0 or total <= 6:
        return {"blocked_by_area": False}
    if inside > 6:
        return {"blocked_by_area": True}
    return {"unresolved": "partial_crossing_measurement"}


def spread(*, starting_markers, spread_dice):
    markers = _unit_ids(starting_markers)
    if len(markers) >= 9:
        if spread_dice:
            raise ValueError("Test the nine-marker ending before resolving spread")
        return {"stop_before_spread": True, "roll_direction_for": []}
    if len(markers) != len(spread_dice):
        raise ValueError("Supply one die per marker present at the beginning of this final phase")
    qualifying = [marker for marker, die in zip(markers,spread_dice) if d6(die) >= 4]
    return {"stop_before_spread": False, "roll_direction_for": qualifying}


def placement(*, board, edge_gap_inches, directional_tile_gaps=None):
    """Measurements follow the arrow, including the small arrow on a hit face."""
    edge = _distance(edge_gap_inches)
    if board == "open":
        return {"distance_inches": min(12, edge), "touches_edge": edge <= 12}
    if board != "tile" or not isinstance(directional_tile_gaps, dict):
        raise ValueError("Supply the other tile candidates along the rolled direction")
    gaps = {tile: _distance(gap) for tile, gap in directional_tile_gaps.items()}
    if not gaps:
        return {"touches_edge": True, "unresolved": "tile_assignment_at_edge"}
    shortest = min(gaps.values())
    nearest = [tile for tile,gap in gaps.items() if gap == shortest]
    if len(nearest) > 1:
        return {"unresolved": "equidistant_tiles", "eligible_tiles": nearest}
    return {"tile": nearest[0]}


def moderator(*, added_sites, extra_units=False, dice=None, distances_by_site=None):
    """Call on new hazard terrain pieces. Opposing units use the p356 profile."""
    sites = _unit_ids(added_sites)
    enabled = _flag(extra_units)
    if not enabled:
        if dice or distances_by_site:
            raise ValueError("No additional units are drawn unless the challenge is enabled")
        return {"sites": sites.copy(), "destruction_rule": "m.terrain_grove_clearance", "added_units": []}
    if not isinstance(dice, list) or len(dice) != len(sites) or set(distances_by_site or {}) != set(sites):
        raise ValueError("Supply a die and the placement distances for each new site")
    entries = []
    for site, die in zip(sites,dice):
        number = d6(die)
        gaps = distances_by_site[site]
        if len(gaps) != number:
            raise ValueError("Supply one placement per rolled independent unit")
        entries.append({"site": site, "count": number, "legal": [_distance(gap) <= 6 for gap in gaps]})
    return {"sites": sites.copy(), "destruction_rule": "m.terrain_grove_clearance",
            "unit_profile": "m.injured_search_profile", "added_units": entries}


def clear_site(*, optional_destruction, previous_damage, hit, tapered, burning_trait, gas_trait, die=None):
    enabled, struck, template, burning, gas = map(_flag, (optional_destruction, hit, tapered, burning_trait, gas_trait))
    before = _count(previous_damage)
    if before >= 5:
        raise ValueError("This site is already destroyed")
    qualifies = enabled and struck and template and (burning or gas)
    if not qualifies and die is not None:
        raise ValueError("No damage roll is due for this ordinary attack")
    face = d6(die) if qualifies else 0
    gain = 2 if face == 6 else int(face >= 3)
    return {"added_damage": gain, "damage": before + gain, "remove_site": before + gain >= 5}


def result(*, final_phase_start, round_end, marker_count, on_board):
    start, end = _flag(final_phase_start), _flag(round_end)
    count = _count(marker_count)
    present = _counts(on_board,sides=2)
    if start and end:
        raise ValueError("Use one time window per call")
    if not ((start and count >= 9) or (end and 0 in present)):
        return {"status": "ongoing", "winner": None}
    if bool(present[0]) != bool(present[1]):
        return {"status": "win", "winner": int(present[1] > 0)}
    return {"status": "draw", "winner": None}


def experience(*, participated):
    return {"experience": int(_flag(participated))}


def standing(*, on_board_at_end, failed_morale, die=None):
    counts = _counts(on_board_at_end,sides=2)
    if len(failed_morale) != 2:
        raise ValueError("Supply two side-morale histories")
    changes = [-int(_flag(flag)) for flag in failed_morale]
    sole = bool(counts[0]) != bool(counts[1])
    if sole:
        changes[int(counts[1] > 0)] += _d3(die)
    elif die is not None:
        raise ValueError("No sole remaining side qualifies")
    return {"standing_change": changes}


RULES = {
    "m.spreading_area_setup": setup, "m.spreading_area_coverage": coverage,
    "m.spreading_area_exposure": exposure, "m.spreading_area_restriction": restriction,
    "m.spreading_area_sight": sight, "m.spreading_area_spread": spread,
    "m.spreading_area_placement": placement, "m.spreading_area_moderator": moderator,
    "m.terrain_grove_clearance": clear_site, "m.spreading_area_result": result,
    "m.spreading_area_experience": experience, "m.spreading_area_standing": standing,
}
