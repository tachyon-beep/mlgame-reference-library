"""Resolve three optional tabletop fixtures. The board supplies measured paths and footprints."""

from .ambush import _distance
from .burning import burn_apply
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _ordinary_impacts
from .rounds import d6
from .supply import supply_reload


def fuel_supply(*, gap, burning_profile, scarce, plentiful=False, feature_available=True,
                nonburning_receives_plentiful=None, reload_action=None):
    """Start from the profile's printed traits on each lookup; the effect is local."""
    burning, restricted, abundant = map(_flag, (burning_profile, scarce, plentiful))
    near = _flag(feature_available) and _distance(gap) <= 3
    ignore_restriction = near and burning and restricted
    if near and not burning and not restricted and not abundant:
        if nonburning_receives_plentiful is None:
            return {"unresolved": "whether_second_sentence_includes_nonburning_profiles"}
        abundant = _flag(nonburning_receives_plentiful)
    if near and burning and not restricted:
        abundant = True
    restricted = restricted and not ignore_restriction
    result = {"scarce": restricted, "plentiful": abundant, "ignore_restriction": ignore_restriction}
    if reload_action is not None:
        stock = "restricted" if restricted else ("abundant" if abundant else "ordinary")
        result["reload"] = supply_reload(**reload_action, stock=stock, ignore_restriction=ignore_restriction)
    return result


def fuel_slick(*, event, slick=False, feature_available=True, industrial=False, face=None,
               retain_after_failed_roll=None, panel_triggered=False, action=None,
               movement_complete=False, minimum_path_gap=None, reflex=None, reflex_die=None):
    """Each call operates on one pipe or reservoir. A panel event follows m.panel_use."""
    slick = _flag(slick)
    if not _flag(feature_available):
        return {"slick": slick, "effect_available": False}
    if event == "panel":
        triggered = _flag(panel_triggered)
        return {"triggered": triggered, "slick": slick or triggered}
    if event == "end_phase":
        threshold = 4 if _flag(industrial) else 6
        if face is None:
            return {"request": "one_d6_for_this_feature", "required": threshold}
        if d6(face) >= threshold:
            return {"triggered": True, "slick": True}
        if slick and retain_after_failed_roll is None:
            return {"triggered": False, "unresolved": "duration_of_preexisting_slick"}
        return {"triggered": False, "slick": slick and _flag(retain_after_failed_roll)}
    if event != "movement":
        raise ValueError("Choose end_phase, panel or movement")
    if (not slick or action not in ("move", "charge") or not _flag(movement_complete)
            or _distance(minimum_path_gap) > 3):
        return {"check_due": False}
    if reflex_die is None:
        return {"check_due": True, "request": "reflex_d6"}
    check = characteristic("t.reflex", reflex, [reflex_die])
    result = {"check": check}
    if not check["passed"]:
        result["posture"] = "t.suppressed"
        if action == "charge":
            result.update(end_gap_from_enemies=1, engaged=False)
    return result


def storage_afterburn(*, detonated, battle_ongoing, entered_footprint, recipient=None, wound_die=None,
                      save_die=None, injury_dice=None, burning_die=None, already_burning=False,
                      coated=False):
    """The defined footprint includes the former vessels and spill. Entry may occur mid-path."""
    active = _flag(detonated) and _flag(battle_ongoing)
    if not active or not _flag(entered_footprint):
        return {"active": active, "hits": 0}
    profile = {"strength": 5, "penetration": 0, "damage": 2}
    result = {"active": True, "hits": 1, "profile": {**profile, "burning": True}}
    if recipient is None:
        return {**result, "resolve": ["m.impact_wound", "m.impact_save", "m.impact_damage", "m.burn_condition_apply"]}
    if wound_die is None:
        return {**result, "request": "wound_d6"}
    hit = {**profile, "target": recipient["id"], "wound_die": wound_die, "save_die": save_die,
           "injury_dice": [] if injury_dice is None else injury_dice}
    impact = _ordinary_impacts([recipient], [hit], ranged=False)
    result["impact"] = impact
    on_board = impact["recipients"][0]["posture"] is not None
    if on_board and burning_die is None:
        return {**result, "request": "burning_d6", "required": 2 if _flag(coated) else 4}
    if on_board and _flag(coated):
        ignited = d6(burning_die) >= 2
        result["condition"] = {"tested": True, "applied": ignited, "burning": ignited or _flag(already_burning),
                               "clear_coating": ignited}
    else:
        result["condition"] = burn_apply(hit=True, on_board=on_board, die=burning_die, already_burning=already_burning)
    return result


RULES = {"m.terrain_fuel_supply": fuel_supply, "m.terrain_fuel_slick": fuel_slick,
         "m.terrain_fuel_storage_afterburn": storage_afterburn}
