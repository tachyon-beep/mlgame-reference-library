"""Seven-tile collection encounter. Distances are measured in inches on the board;
participants provide their tile choices, measurements and explicit die faces.
"""

from math import isfinite

from .rounds import d6
from .scenarios import _counts


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")
    return value


def _distance(value):
    if type(value) not in (float, int) or not isfinite(value) or value < 0:
        raise ValueError("Expected a finite distance of at least zero")
    return value


def _side(index):
    if type(index) is not int or index not in (0, 1):
        raise ValueError("Expected side 0 or 1")
    return index


def layout(first_side, placed_tiles, proposed_tile, adjacent_to_centre=False, existing_edge_contact=0):
    """Check the next measured tile placement. The first ID represents the centre tile."""
    first = _side(first_side)
    if len(placed_tiles) != len(set(placed_tiles)) or len(placed_tiles) > 7:
        raise ValueError("Invalid list of placed tile IDs")
    if len(placed_tiles) == 7:
        return {"complete": True}
    actor = (first + len(placed_tiles)) % 2
    if proposed_tile in placed_tiles:
        return {"permitted": False, "actor": actor}
    if placed_tiles and (not _flag(adjacent_to_centre) or _distance(existing_edge_contact) < 6):
        return {"permitted": False, "actor": actor}
    return {"permitted": True, "actor": actor, "centre": placed_tiles[0] if placed_tiles else proposed_tile,
            "placed_tiles": [*placed_tiles, proposed_tile], "complete": len(placed_tiles) == 6}


def crew_cap(dice):
    if not isinstance(dice, list) or len(dice) != 2:
        raise ValueError("Supply two D6 faces")
    total = sum(d6(face) for face in dice)
    bands = [(3, 5), (5, 6), (8, 7), (10, 8), (12, 9)]
    return {"total": total, "chosen_crew_maximum": next(limit for end, limit in bands if total <= end)}


def cards(crew_values):
    a, b = _counts(crew_values, sides=2)
    return {"chosen_max": [3, 3], "optional_random_max": [max(0, b-a)//100, max(0, a-b)//100]}


def place_container(first_side, board_tiles, occupied_tiles, target_tile, reachable, nearest_existing=None):
    """board_tiles[0] is central. Supply nearest existing casket distance after the first placement."""
    first = _side(first_side)
    if len(board_tiles) != 7 or len(set(board_tiles)) != 7:
        raise ValueError("Expected the centre and six other distinct tile IDs")
    if len(set(occupied_tiles)) != len(occupied_tiles) or not set(occupied_tiles) <= set(board_tiles):
        raise ValueError("Bad list of occupied tiles")
    if len(occupied_tiles) > 5 or (occupied_tiles and occupied_tiles[0] != board_tiles[0]):
        raise ValueError("Invalid objective placement history")
    if len(occupied_tiles) == 5:
        return {"complete": True}
    actor = (first + len(occupied_tiles)) % 2
    legal = target_tile in board_tiles and target_tile not in occupied_tiles and _flag(reachable)
    if not occupied_tiles:
        legal = legal and target_tile == board_tiles[0]
    else:
        legal = legal and _distance(nearest_existing) >= 6
    if not legal:
        return {"permitted": False, "actor": actor}
    return {"permitted": True, "actor": actor, "occupied_tiles": [*occupied_tiles, target_tile],
            "complete": len(occupied_tiles) == 4}


def deploy(first_side, empty_numbered_tiles, first_choice, crews, unit_positions, adjacent,
           nearest_enemy_distance=None):
    """Validate a complete proposal. Position map is unit ID -> {tile, edge_distance}.
    If adjacent and both sides deploy, provide the closest cross-side distance.
    """
    first = _side(first_side)
    if len(empty_numbered_tiles) != 2 or len(set(empty_numbered_tiles)) != 2:
        raise ValueError("Supply the two available numbered tiles")
    if first_choice not in empty_numbered_tiles:
        return {"permitted": False, "reason": "invalid_tile"}
    if not isinstance(crews, list) or len(crews) != 2:
        raise ValueError("Supply the two selected crews")
    all_ids = crews[0] + crews[1]
    if len(all_ids) != len(set(all_ids)) or set(unit_positions) != set(all_ids):
        return {"permitted": False, "reason": "crew_membership"}
    other_tile = next(tile for tile in empty_numbered_tiles if tile != first_choice)
    starts = [None, None]
    starts[first] = first_choice
    starts[1 - first] = other_tile
    for side, members in enumerate(crews):
        for unit in members:
            pos = unit_positions[unit]
            if pos["tile"] != starts[side] or _distance(pos["edge_distance"]) > 3:
                return {"permitted": False, "reason": "outside_start_zone", "unit": unit}
    if _flag(adjacent) and all(crews) and _distance(nearest_enemy_distance) <= 6:
        return {"permitted": False, "reason": "enemy_too_close"}
    return {"permitted": True, "deployment_order": [first, 1 - first], "starting_tiles": starts}


def score(enemy_casualties, starting_tile, objects, battle_end):
    """Ordinary positional points before the separate round-end bonus and any withdrawal claim."""
    if type(enemy_casualties) is not int or enemy_casualties < 0:
        raise ValueError("Invalid casualty count")
    secured = 0
    if _flag(battle_end):
        for obj in objects:
            if obj["kind"] == "t.objective_container" and obj["tile"] == starting_tile:
                secured += int(_distance(obj["edge_distance"]) <= 3)
    return {"casualty_points": enemy_casualties, "secured": secured,
            "objective_points": enemy_casualties + 2 * secured}


def isolation(nearest_other_unit_distance, die=None, incapacitated_by_hit=None):
    """A null distance means no other unit on the board. Ordinary hit resolution is a separate call."""
    if nearest_other_unit_distance is not None and _distance(nearest_other_unit_distance) <= 8:
        return {"isolated": False, "activation": "ordinary"}
    if die is None:
        return {"isolated": True, "request": "d6"}
    face = d6(die)
    if face == 1:
        result = {"isolated": True, "hit": {"strength": 6, "penetration": -1, "damage": 2}}
        if incapacitated_by_hit is None:
            return {**result, "then_check": "incapacitated_by_hit"}
        return {**result, "convert_incapacitation_to_casualty": _flag(incapacitated_by_hit)}
    if face <= 5:
        return {"isolated": True, "maximum_actions": 0 if face <= 3 else 1}
    return {"isolated": True, "activation": "ordinary"}


def income(secured, dice):
    """Ordinary campaign award; m.scarcity_reward_override handles the late-phase substitution."""
    if type(secured) is not int or secured < 0 or not isinstance(dice, list) or len(dice) != secured:
        raise ValueError("Supply one D6 per secured container")
    return {"currency": 10 * sum(d6(face) for face in dice)}


def experience(own_points, opposing_points, participated, commander, scenario_draw):
    _counts([own_points, opposing_points], sides=2)
    base = int(_flag(participated))
    leads = _flag(commander) and own_points > opposing_points
    if _flag(scenario_draw) and leads:
        return {"participation_experience": base, "unresolved": "commander_bonus",
                "total_if_draw_means_scenario_tie": base, "total_if_draw_means_points_tie": base + 1}
    return {"experience": base + int(leads)}


def standing(own_secured, opposing_secured, first_meeting, failed_side_morale):
    _counts([own_secured, opposing_secured], sides=2)
    gained = 2 * (own_secured > opposing_secured) + int(_flag(first_meeting))
    lost = int(_flag(failed_side_morale))
    return {"gained": gained, "lost": lost, "net": gained - lost}


RULES = {
    "m.collection_layout": layout,
    "m.collection_crew_cap": crew_cap,
    "m.collection_cards": cards,
    "m.collection_place_containers": place_container,
    "m.collection_deploy": deploy,
    "m.container_score": score,
    "m.isolation_event": isolation,
    "m.collection_income": income,
    "m.collection_experience": experience,
    "m.collection_standing": standing,
}
