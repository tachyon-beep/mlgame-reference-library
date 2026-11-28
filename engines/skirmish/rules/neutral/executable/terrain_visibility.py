"""Optional terrain visibility and movement. All distances are measured on the board.

Keep one emission expiry and one shutdown expiry per fixture. In its expiry
round, `state` and `sight` describe the period before the final-phase check.
Call `automatic` for that phase and carry its returned expiry forward. Panel
use is immediate and does not consume a second emission die.
"""
from .ambush import _count, _distance
from .cachebattle import _flag
from .darkness import conceal, restore, reveal, target_range
from .field_events import industry
from .n367 import terrain as encounter_activation
from .panel_controls import panel_use
from .rounds import d6


VENT = "m.terrain_smoke_vent"


def smoke_vent(*, stage, round_number, emits_until=None, shutdown_until=None, module_enabled=True,
              die=None, activation_context="ordinary", threshold_ruling=None, expiry_order=None, panel=None,
              minimum_sight_gap=None, attacking_with_smoke_optic=False,
              optic_applies_to_vent=None, prior_smoke_persists=None):
    """Sight takes minimum separation of the actual sight segment from the fixture.

    A smoke optic means an otherwise eligible attack through smoke clouds.
    The vent is described as sight-blocking terrain. The source does not state
    whether that gear treats the vent region as a cloud. Its ordinary sight
    test and all other obstructions still apply separately.
    """
    if emits_until is not None and _count(emits_until) < 1:
        raise ValueError("Use a positive final-phase expiry")
    config = dict(round_number=round_number, effects=[VENT], shutdown_until=shutdown_until,
                  module_enabled=module_enabled)
    state = panel_use(stage="effects", **config)
    if emits_until is not None and emits_until < round_number:
        emits_until = None
    available = VENT in state["available_effects"]
    if stage == "panel":
        if not available:
            return {"emits_until": emits_until, "triggered": False}
        if panel is None:
            return {"emits_until": emits_until, "request": "linked_panel_access"}
        control = panel_use(stage="access", choice="trigger", effect=VENT, **config, **panel)
        triggered = control.get("trigger_now") == VENT
        return {"panel": control, "triggered": triggered,
                "emits_until": round_number + 1 if triggered else emits_until}
    if stage == "automatic":
        if emits_until == round_number:
            emits_until = None
        if shutdown_until == round_number and module_enabled:
            if expiry_order is None:
                return {"emits_until": emits_until, "request": "order_restart_and_stack_check"}
            if expiry_order not in ("restart_first", "check_first"):
                raise ValueError("Choose restart_first or check_first for simultaneous deadlines")
            available = expiry_order == "restart_first"
        if not available:
            return {"emits_until": emits_until, "triggered": False}
        if activation_context not in ("ordinary", "industrial_environment", "three_site_encounter",
                                       "both_overrides"):
            raise ValueError("Unknown automatic activation context")
        if activation_context == "both_overrides":
            if threshold_ruling is None:
                if die is None or d6(die) == 3:
                    return {"emits_until": emits_until, "request": "table_choice_of_replacement_threshold"}
                triggered = die >= 4
                return {"possible_thresholds": [3, 4], "triggered": triggered,
                        "emits_until": round_number + 1 if triggered else emits_until}
            if threshold_ruling not in ("industrial_environment", "three_site_encounter"):
                raise ValueError("Choose which printed replacement threshold the table applies")
            activation_context = threshold_ruling
        thresholds = {"ordinary": 6, "industrial_environment": 4, "three_site_encounter": 3}
        threshold = thresholds[activation_context]
        if die is None:
            return {"emits_until": emits_until, "threshold": threshold, "request": "one_d6_for_this_stack"}
        if activation_context == "industrial_environment":
            triggered = industry(terrain_face=die)["trigger_industrial_feature"]
        elif activation_context == "three_site_encounter":
            triggered = encounter_activation(industrial_activation_check=True, ordinary_threshold=6,
                                             die=die)["passed"]
        else:
            triggered = d6(die) == 6
        return {"threshold": threshold, "triggered": triggered,
                "emits_until": round_number + 1 if triggered else emits_until}
    if stage not in ("state", "sight"):
        raise ValueError("Choose automatic, panel, state or sight")
    active = available and emits_until is not None
    result = {"stack_active": active, "emits_until": emits_until}
    if stage == "state":
        return result
    if not module_enabled or emits_until is None or _distance(minimum_sight_gap) > 6:
        return {**result, "blocks_this_line": False}
    if not active:
        if prior_smoke_persists is None:
            return {**result, "request": "whether_emitted_smoke_remains_during_shutdown"}
        if not _flag(prior_smoke_persists):
            return {**result, "blocks_this_line": False}
    if _flag(attacking_with_smoke_optic):
        if optic_applies_to_vent is None:
            return {**result, "request": "whether_cloud_optic_applies_to_vent_terrain"}
        return {**result, "blocks_this_line": not _flag(optic_applies_to_vent)}
    return {**result, "blocks_this_line": True}


def smoke_vent_move(*, stack_active, unit_gap, ordinary_move, moves_this_turn=0,
                    respirator=False, ignore_air_effect=False, enters_during_move=False):
    """Evaluate at action declaration. Count every earlier ordinary Move this turn.

    Page 34 caps this named action while inside. An action that crosses into
    the area during a second move has no expressly stated resolution.
    Return only this fixture's restriction, leaving general action costs intact.
    """
    subject = (_flag(stack_active) and _flag(ordinary_move) and _count(moves_this_turn) >= 1
               and not (_flag(respirator) or _flag(ignore_air_effect)))
    inside = _distance(unit_gap) <= 6
    if subject and not inside and _flag(enters_during_move):
        return {"request": "table_ruling_on_entry_during_second_move"}
    return {"blocked_by_vent": subject and inside}


def smoke_vent_hits(*, stack_active, target_gap, burning_property, strength,
                    additional_qualifying_stacks=0, overlap_ruling=None):
    """Resolve once per hit. The recipient's distance determines the bonus."""
    bonus = int(_flag(stack_active) and _distance(target_gap) <= 6 and _flag(burning_property))
    if bonus and _count(additional_qualifying_stacks):
        if overlap_ruling is None:
            return {"request": "table_ruling_for_overlapping_strength_bonuses"}
        if overlap_ruling not in ("once", "per_stack"):
            raise ValueError("Choose once or per_stack")
        if overlap_ruling == "per_stack":
            bonus += additional_qualifying_stacks
    return {"strength": _count(strength) + bonus, "modifier": bonus}


def local_darkness(*, stage, inside, revealed=False, burning=False, burnout_field=False,
                   constant_light=False, illuminated=False, action=None, inches=None,
                   ordinary_legal=None, enhanced_ranged_sight=False, attack=None,
                   silent=False, powered=False):
    """`inside` is the affected unit's board-defined occupancy, including for a target.

    Illumination comes from ordinary marker/gear procedures. For disputed
    edges the table supplies occupancy. A line crossing an unlit tile alone
    does not make its endpoints subject to the tile's darkness rules.
    """
    if inside is None:
        return {"request": "table_area_occupancy"}
    status = dict(darkness=_flag(inside), revealed=revealed, burning=burning,
                  burnout_field=burnout_field, constant_light=constant_light, illuminated=illuminated)
    hidden = conceal(**status)
    if stage == "condition":
        return hidden
    if stage == "target":
        return target_range(action, inches, hidden["concealed"], ordinary_legal, enhanced_ranged_sight)
    if stage == "attack":
        return reveal(hidden["concealed"], attack, silent, powered)
    if stage == "end_phase":
        return restore(**status)
    raise ValueError("Choose condition, target, attack or end_phase")


RULES = {VENT: smoke_vent, "m.terrain_smoke_vent_move": smoke_vent_move,
         "m.terrain_smoke_vent_hits": smoke_vent_hits, "m.terrain_local_darkness": local_darkness}
