"""Single-use board objectives and campaign payouts on page 382."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


def setup(crew_d3, object_dice, crew_values):
    if len(crew_d3) != 2 or len(object_dice) != 2:
        raise ValueError("Supply two crew rolls and two population dice")
    return {"chosen_sizes": [7 + _d3(d) for d in crew_d3],
            "objects": sum(d6(d) for d in object_dice),
            "cards": card_allowance(crew_values, "ranked_departures")}


def placement(priority_side, placed, total, edge_distance, other_distance=None):
    if type(priority_side) is not int or priority_side not in (0, 1) or not 2 <= _count(total) <= 12 or _count(placed) >= total:
        raise ValueError("Invalid placement turn")
    return {"placer": (priority_side + placed) % 2,
            "legal": _distance(edge_distance) >= 6 and (other_distance is None or _distance(other_distance) >= 3)}


def search(distance, available, face=None):
    if _distance(distance) > 1 or not _flag(available):
        return {"permitted": False}
    face = d6(face)
    return {"remove_object": True, "points": int(face >= 4), "trigger_area_device": face == 1}


def result(objects, present, scores, series_campaign, advantaged):
    a, b = _counts(present, sides=2)
    if _count(objects) and bool(a) == bool(b):
        return {"ended": False} if a else {"unresolved": "no_sole_remaining_side"}
    x, y = _counts(scores, sides=2)
    if x != y:
        return {"ended": True, "winner": int(y > x)}
    if len(advantaged) != 2:
        raise ValueError("Supply both affiliation flags")
    left, right = map(_flag, advantaged)
    if _flag(series_campaign) and left and right:
        return {"ended": True, "unresolved": "both_sides_qualify"}
    return {"ended": True, "winner": int(right) if series_campaign and left != right else None}


def settlement(mode, points, casualties, dice):
    points, casualties = _count(points), _count(casualties)
    if mode not in ("ordinary", "early", "late") or len(dice) != (0 if mode == "late" else points):
        raise ValueError("Supply campaign mode and one D3 per payable point")
    return {"currency": 10 * sum(_d3(d) for d in dice), "rations": casualties if mode == "late" else 0,
            "salvage_rolls": points if mode == "late" else 0}


RULES = {"m.supply_search_setup": setup, "m.supply_search_placement": placement,
         "m.supply_search_action": search, "m.supply_search_result": result,
         "m.supply_search_settlement": settlement}
