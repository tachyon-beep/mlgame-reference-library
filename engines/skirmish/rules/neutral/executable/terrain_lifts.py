"""Optional lifting terrain. Supply measured base gaps and clear tabletop placements.

The climb gap is measured to the finite line from the fitting or attachment
to ground. Cargo operator and destination gaps are measured to the hook itself.
Movement routes come from the board. This module ends at a fall or a claw-use
handoff; ordinary fall resolution has its own procedure.
"""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .impact import UPRIGHT_ENGAGED, UPRIGHT_FREE
from .n008x import climb
from .panel_controls import panel_use


CARGO = "m.terrain_lift_cargo"
STANDING = (UPRIGHT_FREE, UPRIGHT_ENGAGED)


def claw_climb(*, line_origin, line_gap, active, action_available, vertical=None, upward=None,
               overhang=0, landing_fits_base=None, current_allowance=None, immediate_next_allowance=0):
    """P32 supplies access, p28 supplies ordinary climb cost and landing requirements."""
    if line_origin not in ("fitting", "attachment"):
        raise ValueError("Use the fitting or its attachment to the structure as the upper endpoint")
    if not _flag(active) or not _flag(action_available) or _distance(line_gap) > 3:
        return {"eligible": False}
    movement = climb(vertical=vertical, upward=upward, route="surface", overhang=overhang,
                     landing_fits_base=landing_fits_base, current_allowance=current_allowance,
                     immediate_next_allowance=immediate_next_allowance)
    return {"eligible": True, "action": "repeatable", "climb": movement}


def _operate(effect, direct_action, source, operator_gap, posture, action_available,
             active, panel, remote_range_ruling):
    if not _flag(active):
        return False, {"eligible": False}
    if source == "direct":
        if (posture not in STANDING or not _flag(action_available)
                or _distance(operator_gap) > 3):
            return False, {"eligible": False}
        activation = {"action": direct_action}
    elif source == "panel":
        state = panel_use(stage="effects", effects=[effect], round_number=panel["round_number"],
                          shutdown_until=panel.get("shutdown_until"), module_enabled=panel.get("module_enabled", True))
        if effect not in state["available_effects"]:
            return False, {"eligible": False, "panel": state}
        control = panel_use(stage="access", effects=[effect], choice="trigger", effect=effect, **panel)
        activation = {"panel": control}
        if control.get("trigger_now") != effect:
            return False, {**activation, "eligible": False}
        if _distance(operator_gap) > 3:
            if remote_range_ruling is None:
                return False, {**activation, "unresolved": "whether_panel_waives_direct_operator_range"}
            if not _flag(remote_range_ruling):
                return False, {**activation, "eligible": False}
    else:
        raise ValueError("Choose direct or panel operation")
    return True, activation


def lift_cargo(*, source, operator_gap, posture=None, action_available=True, active=True,
               panel=None, remote_range_ruling=None, cargo_kind=None, pickup_available=None,
               start_height=None, end_height=None, destination_gap=None, room=None):
    """Resolve direct operation or a linked panel's access and immediate effect.

    Pickup distance is unstated. The table supplies pickup availability.
    On remote use beyond direct range the printed clauses do not say whether
    the panel overrides the operator-to-hook restriction.
    """
    allowed, activation = _operate(CARGO, "repeatable", source, operator_gap, posture,
                                   action_available, active, panel, remote_range_ruling)
    if not allowed:
        return activation
    if cargo_kind not in ("incapacitated_unit", "container", "comparable_portable_item"):
        return {**activation, "eligible": False}
    if _distance(destination_gap) > 3 or not _flag(room) or _distance(start_height) == _distance(end_height):
        return {**activation, "eligible": False}
    if pickup_available is None:
        return {**activation, "request": "agreed_pickup_geometry"}
    if not _flag(pickup_available):
        return {**activation, "eligible": False}
    return {**activation, "eligible": True, "direction": "up" if end_height > start_height else "down",
            "new_height": end_height}


def lift_strike(*, source, operator_gap, posture=None, action_available=True, active=True,
                panel=None, remote_range_ruling=None, enemy, lower_level, line_gap,
                reflex=None, face=None):
    """Use the target base's measured gap to the finite vertical segment on the board."""
    allowed, activation = _operate("m.terrain_lift_strike", "once", source, operator_gap,
                                   posture, action_available, active, panel, remote_range_ruling)
    if not allowed:
        return activation
    if not _flag(enemy) or not _flag(lower_level) or _distance(line_gap) > 3:
        return {**activation, "eligible": False}
    result = {**activation, "eligible": True}
    if face is None:
        return {**result, "request": "target_reflex_d6"}
    check = characteristic("t.reflex", reflex, [face])
    hit = None if check["passed"] else {"strength": 5, "damage": 1, "next": "m.impact_wound"}
    return {**result, "check": check, "hit": hit}


def mobile_lift(*, device, posture, device_gap, available_actions, reasoning=None, faces=None,
                choice=None, fitted_claw=False, travel=None, route_kinds=(), accompany=False):
    """P23/36 operation. Travel is total measured path length on a proposed clear route."""
    if device not in ("crane", "hauler"):
        raise ValueError("Choose crane or hauler")
    if posture not in STANDING or _distance(device_gap) != 0 or _count(available_actions) < 2:
        return {"legal": False}
    if faces is None:
        return {"legal": True, "request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces)
    result = {"legal": True, "actions_spent": 2, "check": check}
    if not check["passed"]:
        return {**result, "device_moves": False}
    if choice is None:
        return {**result, "choices": ["decline", "move"] + (["use_claw"] if _flag(fitted_claw) else [])}
    if choice == "decline":
        return {**result, "device_moves": False}
    if choice == "use_claw":
        return {**result, "choice_legal": _flag(fitted_claw), "device_moves": False,
                "use_fitted_claw": fitted_claw}
    if choice != "move":
        raise ValueError("Choose move, decline or use_claw")
    if any(k not in ("ground", "ramp", "ladder", "off_ledge") for k in route_kinds):
        raise ValueError("Supply measured ground, ramp, ladder or off_ledge route segments")
    if _distance(travel) > 10 or (device == "hauler" and "ladder" in route_kinds):
        return {**result, "choice_legal": False}
    if device == "crane" and ("ladder" in route_kinds or "off_ledge" in route_kinds):
        return {**result, "unresolved": "special_ladder_and_ledge_rules_specify_haulers"}
    return {**result, "choice_legal": True, "distance": travel, "operator_accompanies": _flag(accompany),
            "resolve_fall": "m.fall" if "off_ledge" in route_kinds else None}


RULES = {"m.terrain_mobile_lift": mobile_lift, "m.terrain_lift_cargo": lift_cargo,
         "m.terrain_claw_climb": claw_climb, "m.terrain_lift_strike": lift_strike}
