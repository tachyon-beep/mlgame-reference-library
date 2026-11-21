"""General tactical cards, pages 423–424. Measurements are in inches."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .scenarios import _d3
from .rounds import d6


def miss_redirect(missed, area, template, different_unit, gap):
    ok = _flag(missed) and not _flag(area) and not _flag(template) and _flag(different_unit) and _distance(gap) <= 5
    return {"new_hit_roll": ok, "new_supply_die": False}


def change_door(walled, open_now, occupied_upright):
    if not _flag(walled):
        return {"eligible": False}
    return {"open_after": not _flag(open_now), "test_occupants": open_now and _flag(occupied_upright)}


def group_line(ready_line_member, other_ready, gap):
    return {"additional_group_members": int(_flag(ready_line_member) and _flag(other_ready) and _distance(gap) <= 4)}


def intercept(friendly, gap):
    return {"replace_ranged_recipient": _flag(friendly) and _distance(gap) <= 2}


def supply_cache():
    return {"place_supply_cache": True, "instead_of_activation": True}


def immediate_priority():
    return {"award_priority": True, "roll": False}


def infiltrate(in_starting_crew):
    return {"grant": "m.skill_deferred_deployment" if _flag(in_starting_crew) else None}


def arc_save(save_target, in_assignee_arc, assignee_or_touching_ally, field=False):
    if _flag(in_assignee_arc) and _flag(assignee_or_touching_ally) and not _flag(field):
        base = 7 if save_target is None else _count(save_target)
        return {"save_target": max(2, base - 1)}
    return {"save_target": save_target}


def duct_cost():
    return {"actions": 1, "once_per_activation": True, "expires": "battle_end"}


def answer_shot(ready, item_category):
    ok = _flag(ready) and item_category in ("sidearm", "basic_ranged")
    return {"may_shoot_attacker": ok, "hit_modifier": -1 if ok else 0}


def retry_recovery(pool, index, new_outcome):
    if not isinstance(pool, list) or not 0 <= _count(index) < len(pool):
        raise ValueError("Select one recovery die")
    result = list(pool)
    result[index] = new_outcome
    return {"pool": result}


def crew_penalty():
    return {"target_number_changes": {"t.ranged_accuracy": 1, "t.contact_accuracy": 1,
                                      "t.reasoning": 1, "t.composure": -2}, "expires": "battle_end"}


def spread_fire(nearest_burning=None):
    return {"make_ignition_test": nearest_burning is not None and _distance(nearest_burning) <= 3}


def round_morale():
    return {"pass_side_morale": True, "expires": "round_end"}


def contact_repeat():
    return {"action": "contact_attack", "repeatable": True, "expires": "round_end"}


def rally(broken_units):
    return {"take_normal_rally_checks": _unit_ids(broken_units)}


def prevent_reactions(upright_engaged, making_contact_action):
    return {"block_reactions_against_actor_until_final_phase": _flag(upright_engaged) and _flag(making_contact_action)}


def remove_cover(face, chosen):
    count = _d3(face)
    selected = _unit_ids(chosen)
    if len(selected) != count:
        return {"unresolved": "insufficient_or_unselected_obstacles", "required": count}
    return {"remove": selected}


def suppress_miss(ranged_hit_failed):
    return {"suppress_target": _flag(ranged_hit_failed), "convert_to_hit": False}


def return_fire(friendly_removed_by_enemy_attack):
    return {"offer_free_shot_at_attacker": _flag(friendly_removed_by_enemy_attack)}


def redraw(random_selection, crew, returned, shuffled_pool):
    if not _flag(random_selection):
        return {"eligible": False}
    members, rejected, pool = map(_unit_ids, (crew, returned, shuffled_pool))
    kept = [u for u in members if u not in rejected]
    if not set(rejected) <= set(members) or not set(rejected) <= set(pool) or set(kept) & set(pool):
        raise ValueError("Shuffle returned cards together with undealt eligible units")
    return {"final_crew": kept + pool[:len(rejected)], "undealt": pool[len(rejected):]}


def priority(sides):
    players = _unit_ids(sides)
    if not players:
        raise ValueError("Identify the side playing the card")
    return {"priority": players[0]} if len(players) == 1 else {"roll_off": players}


def bypass(action, chosen_face=None):
    if action == "hazard_trigger":
        return {"use_face": d6(chosen_face)}
    if action not in ("use_terminal", "bypass_lock"):
        raise ValueError("Unsupported check")
    return {"pass_reasoning": True}


def surround(friendly_distances, composure=None, faces=None):
    if sum(_distance(d) <= 4 for d in friendly_distances) < 2:
        return {"test": False}
    return {"test": True, "suppress": not characteristic("t.composure", composure, faces)["passed"]}


def charge(allowance):
    return {"maximum_move": 2 * _distance(allowance), "add_d3": False}


def duct_redirect(shuffled_other_exits, gaps, absence_die=None):
    ordered = _unit_ids(shuffled_other_exits)
    legal = [uid for uid in ordered if _distance(gaps[uid]) <= 18]
    if legal:
        return {"exit": legal[0], "within": 1, "placer": "traveller_owner"}
    return {"absent_rounds": _d3(absence_die), "return_to_original_duct_within": 1}


def console_burst():
    return {"diameter": 3, "strength": 3, "penetration": 0, "damage": 1, "centre": "console_user"}


def spare_sidearm():
    return {"additional_sidearm": "m.temporary_arms_table", "profile_table_total": 7, "expires": "battle_end"}


def energy(attacking_family, affected_family, opposing, already_unstable):
    if attacking_family not in ("light", "plasma", "thermal") or affected_family != attacking_family or not _flag(opposing):
        return {"add_trait": None}
    return {"add_trait": "cannot_reload" if _flag(already_unstable) else "unstable"}


def pressure(walled, distance, face=None):
    applies = _flag(walled) and _distance(distance) <= 12
    return {"toward_door": d6(face) if applies else 0}


def aggressive_extra(actions, has_ranged_or_contact_action):
    return {"allowance": _count(actions) + int(_flag(has_ranged_or_contact_action))}


def ignore_minor(minor_injuries):
    return {"remaining_minor_injuries": max(0, _count(minor_injuries) - 1), "apply_other_effects": True}


def substitute(other_friendly, in_range, visible):
    return {"replace_target": all(map(_flag, (other_friendly, in_range, visible)))}


def challenge(enemy_saw_actor, nominated_is_casualty, attack_targets_nominee):
    if not _flag(enemy_saw_actor):
        return {"valid_nomination": False}
    return {"permitted": _flag(nominated_is_casualty) or _flag(attack_targets_nominee),
            "wound_modifier": int(attack_targets_nominee)}


def last_strike(contact_casualty):
    return {"single_contact_attack_at_remover": _flag(contact_casualty), "then_remove": True}


RULES = {
    "m.card_miss_redirect": miss_redirect, "m.card_remote_door": change_door,
    "m.card_line_group": group_line, "m.card_nearby_intercept": intercept, "m.card_add_supply_cache": supply_cache,
    "m.card_immediate_priority": immediate_priority, "m.card_temporary_infiltration": infiltrate,
    "m.card_arc_save": arc_save, "m.card_duct_discount": duct_cost, "m.card_answer_shot": answer_shot,
    "m.card_retry_recovery": retry_recovery, "m.card_crew_impairment": crew_penalty,
    "m.card_ignition_aura": spread_fire, "m.card_round_morale": round_morale, "m.card_repeat_contact": contact_repeat,
    "m.card_mass_rally": rally, "m.card_deny_reactions": prevent_reactions, "m.card_remove_barriers": remove_cover,
    "m.card_suppress_miss": suppress_miss, "m.card_return_fire": return_fire, "m.card_optional_redraw": redraw,
    "m.card_priority_override": priority, "m.card_control_test": bypass, "m.card_surround_check": surround,
    "m.card_double_charge": charge, "m.card_random_duct": duct_redirect, "m.card_console_burst": console_burst,
    "m.card_spare_sidearm": spare_sidearm, "m.card_energy_instability": energy, "m.card_door_pressure": pressure,
    "m.card_aggressive_extra": aggressive_extra, "m.card_ignore_minor": ignore_minor, "m.card_range_intercept": substitute,
    "m.card_single_challenge": challenge, "m.card_last_strike": last_strike,
}
