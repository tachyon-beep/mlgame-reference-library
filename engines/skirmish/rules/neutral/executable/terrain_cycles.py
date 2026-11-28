"""Optional tabletop scenery. Positions, paths and control placement are observed on the board."""

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .dice import three
from .impact import UPRIGHT_ENGAGED, UPRIGHT_FREE


def zone_instability(*, activation_ended, feature_gap, resolve=None, faces=None):
    if not _flag(activation_ended) or _distance(feature_gap) > 6:
        return {"check_required": False, "apply_condition": False}
    if faces is None:
        return {"check_required": True, "request": "resolve_2d6"}
    check = characteristic("t.resolve", resolve, faces)
    result = {"check": check, "apply_condition": not check["passed"]}
    if not check["passed"]:
        result.update(condition="t.unstable", next_activation="m.unstable_activation")
    return result


def _control_present(board, control):
    """adjacent_substitute is the table's observation of a terminal replacing a missing console."""
    if board not in ("open", "walled") or control not in ("console", "adjacent_substitute", "none"):
        raise ValueError("Supply the board type and the observed control")
    return control == "console" or (board == "open" and control == "adjacent_substitute")


def compactor_cycle(*, posture, operator_inside, control_gap, board="walled", control="console",
                    reasoning=None, faces=None, occupants=None, campaign=False):
    if (posture != UPRIGHT_FREE or _flag(operator_inside) or not _control_present(board, control)
            or _distance(control_gap) > 1):
        return {"legal": False}
    if faces is None:
        return {"legal": True, "request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces)
    result = {"legal": True, "check": check}
    if not check["passed"]:
        return {**result, "removed": []}
    if occupants is None:
        return {**result, "request": "all_fighter_ids_inside"}
    casualties = list(_unit_ids(occupants))
    result["removed"] = casualties
    if _flag(campaign) and casualties:
        result.update(persistent_result_for_each="critical", persistent_dice=0, next="m.injury_critical_care")
    return result


def generator_switch(*, event, round_number, disabled_round=None, board="walled", control="console",
                     posture=None, control_gap=None, reasoning=None, faces=None, moved_between=False,
                     action_ended=False, nearest_gap=None, hit_count_face=None):
    """Supply disable/round_end in game order. Each exposure call represents a single board event."""
    if _count(round_number) == 0:
        raise ValueError("Rounds start at one")
    if disabled_round is not None:
        if not 1 <= _count(disabled_round) <= round_number:
            raise ValueError("The local deactivation must belong to an observed round")
        if disabled_round < round_number or event == "round_end":
            disabled_round = None
    present_control = _control_present(board, control)
    if event == "setup":
        return {"usable_control": present_control, "sight": "blocks" if board == "walled" else "use_board_geometry",
                "pairs_recommended": board == "open", "open_board_count_limit": None}
    result = {"disabled_round": disabled_round, "active": disabled_round is None}
    if event == "round_end":
        return result
    if event == "disable":
        if (not present_control or posture not in (UPRIGHT_FREE, UPRIGHT_ENGAGED)
                or _distance(control_gap) > 1):
            return {**result, "legal": False}
        if faces is None:
            return {**result, "legal": True, "request": "reasoning_2d6"}
        check = characteristic("t.reasoning", reasoning, faces)
        if check["passed"]:
            result = {"disabled_round": round_number, "active": False}
        return {**result, "legal": True, "check": check}
    if event != "exposure":
        raise ValueError("Choose setup, disable, exposure or round_end")
    if not result["active"]:
        return {**result, "triggered": False}
    if not _flag(moved_between) and not (_flag(action_ended) and _distance(nearest_gap) <= 1):
        return {**result, "triggered": False}
    result.update(triggered=True, apply_condition="t.suppressed", end_activation=True)
    if hit_count_face is None:
        return {**result, "request": "hit_count_d3_from_d6"}
    # The profile's natural-six property needs a hit roll; this effect already inflicts hits.
    return {**result, "hits": three(hit_count_face), "strength": 4, "penetration": 0, "damage": 1,
            "hit_dice": 0, "automatic_wounds": 0, "per_hit": ["m.impact_wound", "m.impact_save", "m.impact_damage"]}


RULES = {"m.zone_instability": zone_instability, "m.terrain_compactor_cycle": compactor_cycle,
         "m.terrain_generator_switch": generator_switch}
