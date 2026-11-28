"""Two-side crossing with a rotating bridge. Distances are game-board inches."""
from .ambush import _distance
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3


def setup(board, corridor_width, terrain_in_corridor, crossing_count, opposite_banks,
          first_agrees_debris, second_agrees_debris):
    methods = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in methods or type(crossing_count) is not int or crossing_count < 0:
        raise ValueError("Supply a board format and a count of bridges")
    legal = (_distance(corridor_width) == 12 and not _flag(terrain_in_corridor)
             and crossing_count == 1 and _flag(opposite_banks))
    return {"layout_legal": legal, "ordinary_setup": methods[board], "chosen_per_side": 10,
            "initial_bridge_connected": True, "debris_enabled": _flag(first_agrees_debris) and _flag(second_agrees_debris)}


def debris(event, enabled=True, on_debris=True, strength=None, distance=None, slots=None,
           reflex=None, face=None):
    if event == "voluntary_entry":
        return {"permitted": False}
    if event == "fall_into_water":
        return {"casualty": True}
    if event not in ("row","leap","activation_end_after_crossing","became_prone_or_suppressed"):
        raise ValueError("Unknown river or floating-terrain event")
    if not _flag(enabled) or not _flag(on_debris):
        return {"applies": False}
    if event == "row":
        if any(type(v) is not int or v < 0 for v in (strength,slots)):
            raise ValueError("Supply strength and available action slots")
        legal = slots >= 2 and _distance(distance) <= strength
        return {"legal": legal, "slots_spent": 2 if legal else 0,
                "move_piece_inches": distance if legal else 0}
    if event == "leap":
        return {"permitted": True, "movement_rule": "m.cross_gap", "check_at_activation_end": True}
    if face is None:
        return {"request": "reflex_d6"}
    passed = characteristic("t.reflex", reflex, [face])["passed"]
    return {"passed": passed, "casualty": not passed}


def pivot(round_number, final_phase, connected_before, face=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Supply a positive round")
    before = _flag(connected_before)
    due = _flag(final_phase) and round_number >= 3
    if not due:
        if face is not None:
            raise ValueError("No pivot die is due")
        return {"degrees_right": 0, "connected_after": before}
    if face is None:
        return {"request": "pivot_d6"}
    rotation = {5:90, 6:-90}.get(d6(face),0)
    return {"degrees_right": rotation, "connected_after": not before if rotation else before}


def end_fall(pivoted, distance_to_nearest_end, connected_before, reflex=None, face=None):
    if not _flag(pivoted) or _distance(distance_to_nearest_end) > 1:
        return {"tested": False}
    if face is None:
        return {"request": "reflex_d6"}
    if characteristic("t.reflex",reflex,[face])["passed"]:
        return {"tested": True, "fell": False}
    shore = _flag(connected_before)
    return {"tested": True, "fell": True, "destination": "bank" if shore else "river",
            "prone": shore, "casualty": not shore}


def flight(on_bridge, connected_now, side_failed_morale):
    required = _flag(side_failed_morale) and not (_flag(on_bridge) and not _flag(connected_now))
    return {"ordinary_flight_check": required}


def moderated(enabled, reaches_far_bank, exits_enemy_edge, die=None):
    paid = _flag(enabled) and _flag(reaches_far_bank) and _flag(exits_enemy_edge)
    if paid and die is None:
        return {"request":"d6_exit_reward"}
    return {"escaped": paid, "currency": 10*d6(die) if paid else 0}


def result(round_end, third_round_completed, on_board, in_centre_radius):
    counts = _counts(on_board,sides=2)
    near = _counts(in_centre_radius,sides=2)
    if any(n>p for n,p in zip(near, counts)):
        raise ValueError("Only present units can control the bridge")
    central_side = (0 if near[0] else 1) if bool(near[0]) != bool(near[1]) else None
    if not ((_flag(round_end) and 0 in counts) or (_flag(third_round_completed) and central_side is not None)):
        return {"ended": False}
    remaining = (0 if counts[0] else 1) if bool(counts[0]) != bool(counts[1]) else None
    return {"ended": True, "winner": remaining if remaining is not None else central_side}


def income(won, dice):
    count = 3 if _flag(won) else 0
    if not isinstance(dice,list) or len(dice)!=count:
        raise ValueError("Only the winner rolls three D6")
    return {"currency": 10*sum(d6(f) for f in dice)}


def experience(participated, crossed, face=None):
    bonus = _d3(face) if _flag(crossed) else 0
    return {"experience": int(_flag(participated))+bonus}


def standing(participated, won, face=None):
    bonus = _d3(face) if _flag(won) else 0
    return {"standing_delta": int(_flag(participated))+bonus}


RULES = {"m.bridge_setup":setup, "m.scenario_debris_crossing":debris, "m.bridge_pivot":pivot,
         "m.bridge_end_fall":end_fall, "m.bridge_flight":flight, "m.bridge_moderated":moderated,
         "m.bridge_result":result, "m.bridge_income":income, "m.bridge_experience":experience,
         "m.bridge_standing":standing}
