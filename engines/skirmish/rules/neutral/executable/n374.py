"""Centre deployment with ordered spotting and voluntary exits, PDF pp374–375.

Side 0 attacks and side 1 defends. State for spotting is evaluated one defender
at a time, in the controlling participant's order, after both crews deploy.
"""
from .ambush import _count, _unit_ids, assign_roles
from .cachebattle import _distance, _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _d3
from .walled import card_allowance


def setup(*, board, mode, crew_values, chooser=None, roll_pairs=None, chosen_role=None):
    if board not in ("walled", "open"):
        raise ValueError("Unknown board format")
    roles = assign_roles(mode=mode, chooser=chooser, roll_pairs=roll_pairs, chosen_role=chosen_role)
    if "request" in roles:
        return roles
    return {**roles, "board_rule": "m.tile_place" if board == "walled" else "m.terrain_open_board",
            "deployment_rule": "m.centre_spot_deploy", **card_allowance(crew_values, "ranked_departures")}


def crews(*, available_attackers, chosen_attackers, shuffled_defenders, attacker_d3, defender_d6):
    """Each eligible defender occurs once, with any loadout choice already randomized."""
    pool, chosen, deck = map(_unit_ids, (available_attackers, chosen_attackers, shuffled_defenders))
    attack_size = 7 + _d3(attacker_d3)
    defend_size = 7 + d6(defender_d6)
    if len(pool) < attack_size or len(deck) < defend_size:
        return {"unresolved": "insufficient_eligible_crew", "required": [attack_size, defend_size]}
    if len(chosen) != attack_size or not set(chosen) <= set(pool):
        raise ValueError("Choose the specified number of eligible attackers")
    return {"starting_crews": [list(chosen), deck[:defend_size]]}


def deploy(*, defender_centre_distances, attacker_nearest_enemy_distances):
    defenders = [uid for uid, gap in defender_centre_distances.items() if _distance(gap) > 6]
    attackers = [uid for uid, gap in attacker_nearest_enemy_distances.items() if _distance(gap) < 8]
    return {"deployment_order": ["all_defenders", "all_attackers"],
            "invalid_defenders": defenders, "invalid_attackers": attackers,
            "legal": not (defenders or attackers)}


def spot(*, observer, already_tested, visible_targets, reasoning, target=None, dice=None,
         choice=None, extra_roll_modifier=0):
    """visible_targets maps each visible attacker ID to cover and measured separation.

    Supply a target when different visible attackers could give different modifiers.
    For an immediate action the caller applies its ordinary legality and resolution.
    """
    used = _unit_ids(already_tested)
    if observer in used or not visible_targets:
        return {"test_available": False, "tested": list(used)}
    if target is None:
        if len(visible_targets) != 1:
            return {"request": "designate_one_visible_target", "visible_targets": list(visible_targets)}
        target = next(iter(visible_targets))
    if target not in visible_targets:
        raise ValueError("Select an attacker visible to this defender")
    observation = visible_targets[target]
    cover_modifiers = {"open": 0, "partial": -1, "full": -2}
    cover = observation["cover"]
    if cover not in cover_modifiers:
        raise ValueError("Unknown cover grade")
    modifier = cover_modifiers[cover] - 2 * (_distance(observation["distance"]) > 12)
    if dice is None:
        return {"request": "two_d6", "scenario_modifier": modifier}
    checked = characteristic("t.reasoning", reasoning, dice, roll_modifier=modifier+extra_roll_modifier)
    if choice not in (None, "shoot", "move", "decline"):
        raise ValueError("Only one shooting or movement action may be chosen")
    allowed = ["shoot", "move"] if checked["passed"] else []
    return {"tested": [*used, observer], "target": target, "scenario_modifier": modifier,
            "modified_total": checked["total"], "passed": checked["passed"], "available_actions": allowed,
            "immediate_action": choice if choice in allowed else None}


def vanish(*, is_attacker, available_slots, enemies, reasoning=None, dice=None, extra_roll_modifier=0):
    """Each opposing unit's status and sight to the acting unit are independent inputs."""
    statuses = {"t.upright_free", "t.upright_engaged", "t.suppressed", "t.incapacitated"}
    if any(enemy["status"] not in statuses for enemy in enemies):
        raise ValueError("Supply each enemy's canonical posture and engagement status")
    visible = any(_flag(enemy["sees_actor"]) for enemy in enemies)
    close = any(enemy["status"] == "t.upright_free" and _distance(enemy["distance"]) < 6 for enemy in enemies)
    eligible = _flag(is_attacker) and _count(available_slots) >= 2 and not visible and not close
    if not eligible:
        return {"eligible": False, "slots_spent": 0, "escaped": False}
    if dice is None or reasoning is None:
        return {"eligible": True, "request": "reasoning_check"}
    escaped = characteristic("t.reasoning", reasoning, dice, roll_modifier=extra_roll_modifier)["passed"]
    return {"eligible": True, "slots_spent": 2, "escaped": escaped,
            "added_casualties": 0, "crew_delta_for_morale": -int(escaped)}


def points(*, current_points, enemy_casualty, enemy_commander):
    old = _count(current_points)
    removed = _flag(enemy_casualty)
    bonus = 2 * int(removed and _flag(enemy_commander))
    return {"gained": int(removed) + bonus, "points": old + int(removed) + bonus}


def experience(*, participated, is_defender, personally_removed_enemy_commander):
    base = int(_flag(participated))
    bonus = int(_flag(is_defender) and _flag(personally_removed_enemy_commander))
    return {"participation": base, "defender_bonus": bonus, "experience": base+bonus}


RULES = {
    "m.centre_spot_setup": setup, "m.centre_spot_crews": crews, "m.centre_spot_deploy": deploy,
    "m.centre_spot_check": spot, "m.centre_spot_exit": vanish, "m.centre_spot_points": points,
    "m.centre_spot_experience": experience,
}
