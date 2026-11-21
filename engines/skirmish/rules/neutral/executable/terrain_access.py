"""Access, elevation and connector actions measured between pieces on the tabletop."""

from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _indexed, area_circle_scatter
from .doors import door_remote, state
from .impact import UPRIGHT_ENGAGED, UPRIGHT_FREE, impact_wound
from .rounds import d6


def restricted_access(*, event, door=None, door_at_entrance=None, exterior_terminal=None,
                      duct_into_room=None, board="walled", posture=None, base_contact=None,
                      strength=None, other_friendly_contacts=0, face=None, terminal_gap=None,
                      linked=None, reasoning=None, faces=None, damage=None):
    if event == "setup":
        if board not in ("walled", "open"):
            raise ValueError("Choose walled tiles or open terrain")
        conditions = [_flag(door_at_entrance), _flag(exterior_terminal), not _flag(duct_into_room)]
        return {"legal": all(conditions), "resistance": 8, "starting_wounds": 4,
                "may_use_separate_interior_board": board == "open"}
    before = state(**door)
    blocked = {"legal": False, "door": before}
    if not before["wounds"]:
        return blocked
    if event == "attack":
        if before["opened"]:
            return blocked
        if face is None:
            return {"legal": True, "automatic_hit": True, "request": "wound_d6"}
        check = impact_wound(strength, 8, face)
        remaining = max(0, before["wounds"] - _count(damage)) if check["wounded"] else before["wounds"]
        return {"legal": True, "automatic_hit": True, **check, "door": {**before, "wounds": remaining},
                "removed": remaining == 0}
    if posture != UPRIGHT_FREE:
        return blocked
    if event == "force":
        if before["opened"] or not before["locked"] or not _flag(base_contact):
            return blocked
        if face is None:
            return {"legal": True, "request": "force_d6"}
        total = d6(face) + _count(strength) + 2 * _count(other_friendly_contacts)
        after = {**before, "opened": True, "locked": False} if total >= 11 else before
        return {"legal": True, "total": total, "door": after}
    if event == "terminal":
        if not _flag(linked) or _distance(terminal_gap) > 1:
            return blocked
        modifier = -2 if before["opened"] else -4
        if faces is None:
            return {"legal": True, "modifier": modifier, "request": "reasoning_2d6"}
        if before["opened"]:
            ordinary = door_remote(door=before, posture=posture, linked=linked,
                                   terminal_gap=terminal_gap, reasoning=reasoning, faces=faces)
            return {**ordinary, "modifier": modifier}
        passed = characteristic("t.reasoning", reasoning, faces, roll_modifier=modifier)["passed"]
        after = {**before, "opened": True, "locked": False} if passed else before
        return {"legal": True, "modifier": modifier, "passed": passed, "door": after}
    raise ValueError("Choose setup, attack, force or terminal")


def scale_wall(*, encounter, board, attacker, posture, contact_at_activation_start,
               slots=2, prior_own_action=None):
    """Read the previous action of this same fighter, regardless of other fighters' activations."""
    if board not in ("walled", "open"):
        raise ValueError("Choose walled tiles or open terrain")
    if not _flag(encounter):
        return {"legal": False}
    if board == "walled":
        return {"legal": False, "routes": ["two_locked_doors", "passage_card"]}
    if (not _flag(attacker) or posture not in (UPRIGHT_FREE, UPRIGHT_ENGAGED)
            or not _flag(contact_at_activation_start) or _count(slots) < 2):
        return {"legal": False}
    return {"legal": True, "slots_used": 2, "place_on_top": prior_own_action == "m.scenario_scale_wall"}


def attack_connector(*, posture, near_gap, profile, target_gap=None, opposing=None, face=None,
                     far_units=None, use_community_ruling=False, aim_at=None, scatter=None):
    """Both gaps are measured to opposite ends of the same connector; resolve an available action."""
    if posture != UPRIGHT_FREE or _distance(near_gap) > 1:
        return {"legal": False}
    if profile == "direct":
        if not _flag(opposing) or _distance(target_gap) > 1:
            return {"legal": False}
        if face is None:
            return {"legal": True, "request": "hit_d6", "required": 5}
        hit = d6(face) >= 5
        return {"legal": True, "hit": hit, "next": ["m.shot_supply", "m.shot_pin", "m.impact_wound"]
                if hit else ["m.shot_supply"]}
    if profile == "taper":
        if far_units is None:
            return {"legal": True, "request": "fighter_distances_to_far_end"}
        _indexed(far_units)
        hit = [row["id"] for row in far_units if _distance(row["gap"]) <= 2]
        return {"legal": True, "hit_units": hit, "supply": "m.shot_supply",
                "per_recipient": ["m.shot_pin", "m.impact_wound"]}
    if profile != "circle":
        raise ValueError("Choose direct, taper or circle")
    if not _flag(use_community_ruling):
        return {"unresolved": "base_text_has_no_circular_marker_procedure"}
    if aim_at not in ("fighter", "point") or _distance(target_gap) > 1:
        return {"legal": False, "source": "community_ruling"}
    output = {"legal": True, "source": "community_ruling", "aim_at": aim_at}
    if face is None:
        return {**output, "request": "marker_d6"}
    stay = d6(face) >= 5
    if not stay and scatter is None:
        return {**output, "request": "ordinary_scatter", "next": "m.area_circle_scatter"}
    marker = area_circle_scatter(stay, **(scatter or {}))
    return {**output, "marker": marker, "supply": "m.shot_supply",
            "next": "m.area_circle_misfire" if marker["result"] == "m.area_circle_misfire"
            else "m.area_recipients"}


RULES = {"m.restricted_access": restricted_access, "m.scenario_scale_wall": scale_wall,
         "m.attack_connector": attack_connector}
