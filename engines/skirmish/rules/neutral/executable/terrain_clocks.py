"""Tabletop counters and measured paths. Each timer owns a separate state object.

Reuse the returned state when an action or phase ends. For an expired timer the
caller supplies all units on the board when resolving its local and board-wide
effects. A passing hazard uses the closest approach of the entire completed
move to any protrusion, regardless of its endpoint.
"""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _ordinary_impacts
from .impact import POSTURES, SUPPRESSED, UPRIGHT_FREE, injury_outcome
from .rounds import d6


def _timer(state):
    state = {} if state is None else state
    if not isinstance(state, dict):
        raise ValueError("Supply this timer's state object")
    clock = {"counters": _count(state.get("counters", 0)), "present": _flag(state.get("present", True)),
             "last_tick_round": _count(state.get("last_tick_round", 0)),
             "last_test_round": _count(state.get("last_test_round", 0))}
    if (clock["last_test_round"] > clock["last_tick_round"] or clock["last_tick_round"] == 1
            or clock["last_test_round"] in (1, 2)):
        raise ValueError("The timer history must have a tick from round two before a test from round three")
    return clock


def _round(clock, round_number):
    if _count(round_number) < 1 or round_number < clock["last_tick_round"]:
        raise ValueError("Supply a positive round at or after the timer's recorded history")
    return round_number


def tick(*, state=None, round_number=None, final_phase=True, setup=False, centre_gaps=None):
    """In setup report guidance only. In the end phase add at most one token per object/round."""
    if _flag(setup):
        result = {"recommended_count": [1, 2], "recommended_maximum_centre_gap": 12}
        if centre_gaps is not None:
            gaps = [_distance(x) for x in centre_gaps]
            result["within_guidance"] = 1 <= len(gaps) <= 2 and all(g <= 12 for g in gaps)
        return result
    clock = _timer(state)
    number = _round(clock, round_number)
    due_phase = _flag(final_phase) and clock["present"]
    if (due_phase and number > clock["last_tick_round"] >= 3
            and clock["last_test_round"] < clock["last_tick_round"]):
        return {"state": clock, "added": 0, "next": "m.timed_hazard_resolve",
                "pending_round": clock["last_tick_round"]}
    add = due_phase and number >= 2 and number > clock["last_tick_round"]
    if add:
        clock.update(counters=clock["counters"] + 1, last_tick_round=number)
    test_due = due_phase and number >= 3 and clock["last_test_round"] < number
    return {"state": clock, "added": int(add), "next": "m.timed_hazard_resolve" if test_due else None}


def reduce(*, posture, gap, slots, state=None, in_activation=True, choice=None, rating=None, faces=None):
    """The action is optional. Supply the chosen effective rating and its two faces on declaration."""
    clock = _timer(state)
    if posture not in POSTURES:
        raise ValueError("Supply the acting unit's on-board posture")
    eligible = (_flag(in_activation) and clock["present"] and posture == UPRIGHT_FREE
                and _distance(gap) <= 3 and _count(slots) >= 2)
    if not eligible:
        return {"eligible": False, "state": clock, "actions_spent": 0}
    if choice is None:
        return {"eligible": True, "choices": ["t.reasoning", "t.composure", "decline"], "state": clock}
    if choice == "decline":
        return {"eligible": True, "state": clock, "actions_spent": 0}
    if choice not in ("t.reasoning", "t.composure"):
        raise ValueError("Choose reasoning or composure")
    if faces is None:
        return {"eligible": True, "request": "2d6", "rating": choice, "state": clock}
    check = characteristic(choice, rating, faces)
    removed = int(check["passed"] and clock["counters"] > 0)
    clock["counters"] -= removed
    return {"eligible": True, "actions_spent": 2, "check": check, "removed_counters": removed, "state": clock}


def _recipient(unit):
    posture, resistance = unit["posture"], unit["resistance"]
    if posture not in POSTURES or _count(resistance) == 0:
        raise ValueError("Supply a unit on the board with positive resistance")
    local = _distance(unit["gap"]) <= 6
    if local:
        injury = injury_outcome(posture, resistance, [unit["injury_die"]])
        posture, resistance = injury["posture"], injury["resistance"]
    else:
        if unit.get("injury_die") is not None:
            raise ValueError("Only units within six inches take an injury die")
        injury = None
    result = {"injury": injury, "posture": posture, "resistance": resistance}
    if posture is None:
        if unit.get("reflex_die") is not None:
            raise ValueError("A unit already removed is no longer on the board for its reflex check")
        return {**result, "reflex_check": None, "suppression_triggered": False}
    check = characteristic("t.reflex", unit["reflex"], [unit["reflex_die"]])
    triggered = not check["passed"]
    # Report the trigger even for a unit already prone or engaged. Suppression
    # cannot restore a seriously injured unit or coexist with engagement.
    if triggered and posture == UPRIGHT_FREE:
        result["posture"] = SUPPRESSED
    return {**result, "reflex_check": check, "suppression_triggered": triggered}


def resolve(*, round_number, state=None, final_phase=True, face=None, units=None):
    """After the tick, test once. Supply all on-board units by ID for full effect resolution.

    Each local unit takes one injury face without a save. Each unit still on the
    board then supplies its reflex face, even if already prone. Omit units to
    hand off that same effect to the board.
    """
    clock = _timer(state)
    number = _round(clock, round_number)
    if (not _flag(final_phase) or not clock["present"] or number < 3
            or clock["last_test_round"] == number):
        return {"tested": False, "state": clock}
    if clock["last_tick_round"] != number:
        return {"tested": False, "state": clock, "next": "m.timed_hazard_tick"}
    if face is None:
        return {"request": "d6", "state": clock}
    triggered = d6(face) < clock["counters"]
    clock["last_test_round"] = number
    clock["present"] = not triggered
    result = {"tested": True, "triggered": triggered, "state": clock}
    if not triggered:
        return result
    result.update(injury_radius=6, injury_dice_per_local_unit=1, armour_save=False, reflex_area="whole_board")
    if units is not None:
        if not isinstance(units, dict):
            raise ValueError("Supply all on-board units keyed by unit ID")
        result["units"] = {key: _recipient(unit) for key, unit in units.items()}
    return result


def passing_hit(*, movement_complete, minimum_path_gap, reflex=None, reflex_die=None,
                recipient=None, wound_die=None, save_die=None, injury_dice=None):
    """Resolve once per completed move near the protrusions. The hit is not a ranged attack.

    Omit the recipient to hand off the printed profile. For ordinary numeric
    damage, supply the recipient in the shared impact format and the required rolls.
    """
    if not _flag(movement_complete) or _distance(minimum_path_gap) > 3:
        return {"check_due": False, "hits": 0}
    if reflex_die is None:
        return {"check_due": True, "request": "reflex_d6"}
    check = characteristic("t.reflex", reflex, [reflex_die])
    if check["passed"]:
        return {"check": check, "hits": 0}
    profile = {"strength": 2, "penetration": -3, "damage": 1}
    result = {"check": check, "hits": 1, "profile": profile}
    if recipient is not None:
        if wound_die is None:
            return {**result, "request": "wound_d6"}
        hit = {"target": recipient["id"], **profile, "wound_die": wound_die, "save_die": save_die,
               "injury_dice": [] if injury_dice is None else injury_dice}
        result["impact"] = _ordinary_impacts([recipient], [hit], ranged=False)
    return result


RULES = {"m.timed_hazard_reduce": reduce, "m.timed_hazard_resolve": resolve,
         "m.timed_hazard_tick": tick, "m.passing_hazard_hit": passing_hit}
