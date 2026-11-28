"""Central-exit encounter on printed pp345–346.

The caller provides separate shuffled crew decks and actual random selections.
Tile geometry, distances to edges or candidate destinations, and ordinary
placement legality are measured on the board. Distinguish objects physically
carried through the exit from objects claimed by a withdrawal winner.
"""
from math import isfinite

from .ambush import _count, _distance, _unit_ids
from .checks import characteristic
from .impact import POSTURES
from .rounds import d6, priority
from .scenarios import _counts, _d3
from .walled import card_allowance


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected true or false")
    return value


def _first_side(roll_pairs):
    roll = priority(previous_holder=None, pairs=roll_pairs)
    if "holder" in roll:
        return {"winner": ("A", "B").index(roll["holder"]), "pairs_used": roll["pairs_used"]}
    return {"request": "rolloff_pair", "pairs_used": roll["pairs_used"]}


def setup(*, board_format, elevated_site_available, shuffled_crews, size_d3, starting_crew_values):
    if board_format not in ("tile", "open"):
        raise ValueError("Board format must be tile or open")
    _flag(elevated_site_available)
    if len(shuffled_crews) != 2 or len(size_d3) != 2:
        raise ValueError("Supply one deck and one size roll for each side")
    crews = []
    for deck, die in zip(shuffled_crews, size_d3):
        count = _d3(die) + 4
        if len(_unit_ids(deck)) < count:
            raise ValueError("Each deck must support its required random draw")
        crews.append(deck[:count])
    return {"board_rule": "m.tile_place" if board_format == "tile" else "m.terrain_open_board",
            "exit_location": "board_centre", "prefer_elevated": board_format == "open" and elevated_site_available,
            "crews": crews, "cards": card_allowance(starting_crew_values, "central_exit")}


def place_container(*, placement_roll_pairs, existing_count, nearest_edge_in, nearest_container_in,
                    exit_distance_in, ordinary_position_legal=True):
    first = _first_side(placement_roll_pairs)
    if "request" in first:
        return first
    _count(existing_count)
    if (existing_count == 0) != (nearest_container_in is None):
        raise ValueError("Supply nearest-container distance only after the first placement")
    near_other = nearest_container_in is not None and _distance(nearest_container_in) < 8
    legal = (_distance(nearest_edge_in) >= 8 and not near_other and _distance(exit_distance_in) >= 12
             and _flag(ordinary_position_legal))
    return {"placer": (first["winner"] + existing_count) % 2, "legal": legal}


def deploy(*, deployment_roll_pairs, chosen_edge, other_chosen_edge,
           chosen_side_gaps, other_side_gaps):
    """Use a fresh roll-off after all containers. Each list gives gaps to that side's assigned edge."""
    first = _first_side(deployment_roll_pairs)
    if "request" in first:
        return first
    opposite = {"north": "south", "south": "north", "east": "west", "west": "east"}
    if chosen_edge not in opposite:
        raise ValueError("Choose a named board edge")
    legal = (other_chosen_edge == opposite[chosen_edge]
             and all(gap <= 6 for gap in map(_distance, [*chosen_side_gaps, *other_side_gaps])))
    return {"first_side": first["winner"], "first_edge": chosen_edge, "other_edge": opposite[chosen_edge],
            "legal": legal}


def closure_check(*, round_number, die=None, moderator_closes=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbers start at 1")
    if moderator_closes is not None:
        _flag(moderator_closes)
        if die is not None:
            raise ValueError("Moderator timing replaces the random check")
        if moderator_closes and round_number < 3:
            return {"unresolved": "moderated_contraction_before_round_three"}
        return {"closes": moderator_closes, "dice_used": 0}
    if round_number < 3:
        if die is not None:
            raise ValueError("No ordinary contraction roll before round 3")
        return {"closes": False, "dice_used": 0}
    return {"closes": d6(die) >= 3, "dice_used": 1}


def tile_loss(*, surviving_tiles, perimeter_tiles, exit_tile, sampled_tile=None):
    remaining = _unit_ids(surviving_tiles)
    perimeter = _unit_ids(perimeter_tiles)
    if exit_tile not in remaining or not set(perimeter) <= set(remaining):
        raise ValueError("The exit and all perimeter tiles must belong to the surviving board")
    candidates = [tile for tile in perimeter if tile != exit_tile or len(remaining) == 1]
    if not candidates:
        raise ValueError("Supply the eligible outer tiles of this layout")
    if sampled_tile is None:
        return {"request": "random_perimeter_tile", "eligible": candidates}
    if sampled_tile not in candidates:
        raise ValueError("Sample from the eligible outer tiles; preserve the exit until last")
    left = [tile for tile in remaining if tile != sampled_tile]
    return {"removed_tile": sampled_tile, "surviving_tiles": left, "board_empty": not left}


def open_loss(*, width_in, depth_in, sampled_edge, distances_to_edge_pair):
    """The two gaps for each supplied unit or feature are to the selected edge and its opposite."""
    for dimension in (width_in, depth_in):
        if type(dimension) not in (int, float) or not isfinite(dimension) or dimension <= 0:
            raise ValueError("The board must have positive finite dimensions before contraction")
    if sampled_edge not in ("north", "south", "east", "west"):
        raise ValueError("Supply the random edge drawn for this contraction")
    vertical_edges = sampled_edge in ("east", "west")
    width = max(0, width_in - 12) if vertical_edges else width_in
    depth = depth_in if vertical_edges else max(0, depth_in - 12)
    empty = width == 0 or depth == 0
    affected = []
    for key, gaps in distances_to_edge_pair.items():
        if len(gaps) != 2:
            raise ValueError("One measured gap is required for each edge in the pair")
        closest = min(map(_distance, gaps))
        if empty or closest <= 6:
            affected.append(key)
    return {"width_in": width, "depth_in": depth, "strip_each_edge_in": 6, "affected": affected,
            "board_empty": empty}


def caught_unit(*, caught, reflex=None, die=None, surviving_destination_gaps=None):
    """A tied nearest distance is represented by the set of valid destinations, without a tie winner."""
    if not _flag(caught):
        if die is not None:
            raise ValueError("Only a caught unit tests")
        return {"tested": False, "removed": False}
    result = characteristic("t.reflex", reflex, [die])
    if not result["passed"]:
        return {"tested": True, "passed": False, "removed": True}
    if surviving_destination_gaps is None:
        return {"tested": True, "passed": True, "request": "nearest_surviving_position"}
    gaps = {key: _distance(value) for key, value in surviving_destination_gaps.items()}
    if not gaps:
        return {"tested": True, "passed": True, "unresolved": "no_surviving_destination"}
    nearest = min(gaps.values())
    return {"tested": True, "passed": True, "removed": False,
            "possible_destinations": [key for key, value in gaps.items() if value == nearest]}


def moderated_entities(*, at_round_start, place_stationary_marker, add_mobile_units):
    """Optional additions only. Assign any additional mobile entities their own supplied profiles."""
    for flag in (at_round_start, place_stationary_marker, add_mobile_units):
        _flag(flag)
    if place_stationary_marker and not at_round_start:
        raise ValueError("The moderator's stationary placement window is round start")
    return {"placed_marker": place_stationary_marker, "marker_location": "anywhere" if place_stationary_marker else None,
            "marker_trigger": "m.proximity_trigger" if place_stationary_marker else None,
            "introduce_profiled_units_toward_exit": add_mobile_units}


def escape(*, posture, distance_to_exit_in, take_exit, carrying_container=False):
    """Call at the start of the final phase on an on-board unit of either side."""
    if posture not in POSTURES:
        raise ValueError("Supply an on-board posture")
    _flag(carrying_container)
    eligible = _distance(distance_to_exit_in) <= 1
    exited = _flag(take_exit) and eligible
    return {"eligible": eligible, "escaped": exited, "count_as_morale_casualty": exited,
            "units_through_exit": int(exited), "containers_through_exit": int(exited and carrying_container)}


def result(*, round_start, round_end, contracted_to_empty, on_board, carried_out, units_through_exit,
           withdrawing_side=None, remaining_containers=0):
    present = _counts(on_board, sides=2)
    carried = _counts(carried_out, sides=2)
    escaped = _counts(units_through_exit, sides=2)
    _count(remaining_containers)
    for value in (round_start, round_end, contracted_to_empty):
        _flag(value)
    if round_start and round_end:
        raise ValueError("Choose a single round boundary")
    if withdrawing_side is not None:
        if type(withdrawing_side) is not int or withdrawing_side not in (0, 1):
            raise ValueError("Identify the side that voluntarily withdrew and fled")
        return {"status": "win", "winner": 1-withdrawing_side, "claimed_remaining": remaining_containers}
    if not ((round_start and contracted_to_empty) or (round_end and 0 in present)):
        return {"status": "ongoing", "winner": None}
    totals = list(zip(carried, escaped))
    if totals[0] == totals[1]:
        return {"status": "draw", "winner": None}
    return {"status": "win", "winner": int(totals[1] > totals[0])}


def income(*, physically_carried, payment_d3):
    _count(physically_carried)
    if not isinstance(payment_d3, list) or len(payment_d3) != physically_carried:
        raise ValueError("Supply one D3 per container carried through the central exit")
    return {"currency": 10 * sum(map(_d3, payment_d3))}


def experience(*, participated, used_exit, carried_container_through_exit):
    for flag in (participated, used_exit, carried_container_through_exit):
        _flag(flag)
    if (used_exit and not participated) or (carried_container_through_exit and not used_exit):
        raise ValueError("Escape requires participation, and a carrier must have escaped")
    return {"experience": int(participated) + used_exit + carried_container_through_exit}


def standing(*, units_through_exit, containers_carried_out):
    _count(units_through_exit)
    _count(containers_carried_out)
    return {"standing": int(units_through_exit > 0) + containers_carried_out}


RULES = {
    "m.central_exit_setup": setup, "m.central_exit_container_place": place_container,
    "m.central_exit_deploy": deploy, "m.central_exit_contraction": closure_check,
    "m.central_exit_tile_loss": tile_loss, "m.central_exit_strip_loss": open_loss,
    "m.central_exit_displacement": caught_unit, "m.central_exit_moderator_entities": moderated_entities,
    "m.central_exit_departure": escape, "m.central_exit_result": result,
    "m.central_exit_income": income, "m.central_exit_experience": experience,
    "m.central_exit_standing": standing,
}
