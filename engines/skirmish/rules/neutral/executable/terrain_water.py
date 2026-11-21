"""Optional terrain for individual tabletop units, using observed dice and board positions.

The flood check takes the current posture from normal end-phase procedures.
A null posture from recovery means the piece has already left play. A trap's
edge placement is a board input. The text supplies no distance or choice of side.
"""
from .ambush import _count
from .cachebattle import _flag
from .impact import INCAPACITATED, SUPPRESSED, _posture
from .lasting import persistent_roll
from .n008x import cross_pit, edge_test
from .rounds import d6


def _casualty(campaign, pairs, experience_faces):
    result = {"posture": None, "removed": True, "persistent_rolls": int(_flag(campaign))}
    if campaign:
        result["aftermath"] = persistent_roll(0, False, pairs, experience_faces)
    return result


def drain_current(*, event, posture, strength=None, die=None, campaign=False,
                  starter_ruling=None, pairs=None, experience_faces=None):
    """An entry includes involuntary movement. Movement wholly inside is not entry."""
    _posture(posture)
    if event not in ("enter", "start_inside", "other"):
        raise ValueError("Supply enter, start_inside or other")
    if starter_ruling not in (None, "unconditional_removal", "only_on_failed_test"):
        raise ValueError("Unknown table ruling for an already suppressed starter")
    if event == "other":
        return {"check_required": False}
    if die is None:
        return {"request": "footing_d6"}
    total = d6(die) + _count(strength)
    result = {"total": total, "footing_passed": total >= 7}
    if event == "start_inside" and posture == SUPPRESSED:
        if total >= 7 and starter_ruling is None:
            return {**result, "unresolved": "whether_passing_saves_an_already_suppressed_starter"}
        if total < 7 or starter_ruling == "unconditional_removal":
            return {**result, **_casualty(campaign, pairs, experience_faces)}
    return {**result, "removed": False, "posture": posture if total >= 7 else SUPPRESSED}


def trap_pit_escape(*, feature, stage, crossing=None, edge=None, available_actions=None,
                    completed_moves=None, edge_available=None, printed_flat_tile=False):
    """A failed ordinary crossing/edge test has the trapping fixture's replacement result.

    The next_activation step allocates both compulsory Moves. Its placement is
    deferred until end_activation. The separate vat salvage rule pays on exit.
    """
    if feature not in ("vat", "compactor"):
        raise ValueError("Choose vat or compactor")
    details = {}
    if stage == "cross":
        check = cross_pit(campaign=False, **crossing)
        if check["result"] != "removed":
            return check
        details["movement_spent"] = check["movement_spent"]
    elif stage == "edge":
        check = edge_test(edge="pit", campaign=False, **edge)
        if not check["fall"]:
            return check
        details["edge_check"] = {"fall": True, "roll_modifier": check["roll_modifier"]}
    elif stage == "next_activation":
        if _count(available_actions) < 2:
            return {"unresolved": "insufficient_actions_for_two_required_moves"}
        return {"location": "inside", "posture": SUPPRESSED, "mandatory_moves": 2,
                "placement_due": "end_of_activation"}
    elif stage == "end_activation":
        if _count(completed_moves) != 2:
            return {"unresolved": "two_required_moves_not_completed"}
        if edge_available is None:
            return {"request": "table_edge_placement"}
        if not _flag(edge_available):
            return {"unresolved": "no_available_edge_placement"}
        return {"location": "edge", "posture": SUPPRESSED,
                "on_exit": "m.terrain_vat_salvage" if feature == "vat" else None}
    elif stage == "sight":
        if feature == "vat" and _flag(printed_flat_tile):
            return {"blocks_sight": False}
        return {"request": "board_sight_geometry"}
    elif stage != "fall":
        raise ValueError("Choose cross, edge, fall, next_activation, end_activation or sight")
    return {**details, "location": "inside", "posture": SUPPRESSED, "removed": False,
            "end_activation": True, "persistent_rolls": 0,
            "on_fall": "m.terrain_vat_salvage" if feature == "vat" else None}


def water_casualty(*, end_of_final_phase, inside, posture, die=None, campaign=False,
                   pairs=None, experience_faces=None):
    """Call once per unit at the end of each end phase, after ordinary recovery."""
    if posture is not None:
        _posture(posture)
    if not _flag(end_of_final_phase) or not _flag(inside) or posture != INCAPACITATED:
        return {"check_required": False}
    if die is None:
        return {"request": "flood_d6"}
    if d6(die) == 1:
        return {"check_required": True, **_casualty(campaign, pairs, experience_faces)}
    return {"check_required": True, "posture": posture, "removed": False}


RULES = {"m.terrain_drain_current": drain_current, "m.terrain_trap_pit_escape": trap_pit_escape,
         "m.water_casualty": water_casualty}
