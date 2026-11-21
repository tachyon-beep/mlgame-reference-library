"""Page 380 recruitment contest. Unit distances are supplied in inches."""
from .ambush import _count, _distance
from .checks import characteristic, _records
from .cachebattle import _flag
from .scenarios import _d3, _counts
from .walled import card_allowance


def setup(crew_values):
    profile = next(row["parameters"]["suggested_profile"] for row in _records() if row["id"] == "m.recruit_setup")
    return {"suggested_profile": profile, "chosen_crew_size": [4, 4], "population": 12,
            "cards": card_allowance(crew_values, "recruitment_contest")}


def placement(placed, priority_side, edge_distance, nearest_unit=None, reading=None):
    placed = _count(placed)
    if placed >= 12 or type(priority_side) is not int or priority_side not in (0, 1):
        raise ValueError("Supply the next placement index and the side with priority")
    far = _distance(edge_distance) > 12
    near = nearest_unit is not None and _distance(nearest_unit) <= 3
    options = {"literal_or": far or near, "avoid_both": far and not near}
    result = {"placer": (priority_side + placed) % 2}
    if reading is None and options["literal_or"] != options["avoid_both"]:
        return dict(result, unresolved="placement_connective", readings=options)
    if reading is not None and reading not in options:
        raise ValueError("Unknown placement reading")
    return dict(result, legal=options[reading or "literal_or"])


def recruit(allegiance, distance, command, command_faces, resolve=None, resolve_faces=None, friends=0):
    if allegiance not in ("neutral", "opposing") or _distance(distance) > 3:
        return {"permitted": False}
    if not characteristic("t.command", command, command_faces)["passed"]:
        return {"change_control": False}
    if allegiance == "opposing":
        if characteristic("t.resolve", resolve, resolve_faces, roll_modifier=_count(friends))["passed"]:
            return {"change_control": False, "free_shot_at_actor_offered": True}
    return {"change_control": True, "clear_readiness": allegiance == "opposing", "ready_next_round": True}


def result(present):
    left, right = _counts(present, sides=2)
    if left and right:
        return {"ended": False}
    return {"ended": True, "winner": 0 if left else 1 if right else None}


def resources(mode, controlled, casualties_inflicted, won, dice):
    count = _count(controlled)
    casualties = _count(casualties_inflicted)
    if mode not in ("ordinary", "early", "late") or len(dice) != (0 if mode == "late" else count):
        raise ValueError("Supply the campaign mode and one D3 per payable recruit")
    return {"currency": 10 * sum(_d3(d) for d in dice),
            "rations": casualties if mode == "late" else 0,
            "salvage_rolls_offered": int(mode == "late" and _flag(won))}


def experience(participated, converted_opponent):
    return {"experience": int(_flag(participated)) + int(_flag(converted_opponent))}


RULES = {"m.recruit_setup": setup, "m.recruit_placement": placement,
         "m.scenario_convert_bystander": recruit, "m.recruit_result": result,
         "m.recruit_resources": resources, "m.recruit_experience": experience}
