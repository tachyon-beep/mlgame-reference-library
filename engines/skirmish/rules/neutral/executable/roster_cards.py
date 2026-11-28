"""Three restricted tactical lists printed on pages 432–433."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic


def command(rank, ready, chosen_gaps):
    eligible = rank in ("trainee", "line_member") and _flag(ready)
    return {"legal_group": eligible and len(chosen_gaps) <= 2 and all(_distance(g) <= 4 for g in chosen_gaps)}


def unarmed(unarmed_contact_hit, saved):
    if not _flag(unarmed_contact_hit):
        return {"ordinary_resolution": True}
    return {"minor_injuries": int(not _flag(saved)), "roll_wound": False, "roll_injury": False}


def aid(gap_to_incapacitated=None, chosen=None):
    if chosen not in (None, "contact_attack", "ranged_attack"):
        raise ValueError("Choose one free attack or decline")
    ok = gap_to_incapacitated is not None and _distance(gap_to_incapacitated) <= 3
    return {"extra_action": chosen if ok else None}


def support(incapacitated):
    return {"count_as_standing_for_contact_support": _flag(incapacitated)}


def scatter_item():
    return {"item_category": "basic_ranged", "ranges": [4, 8], "hit_modifiers": [2, 0], "strength": 3, "penetration": 0, "damage": 1,
            "supply_target": 6, "automatic_reload": True, "scatter_hits": True, "expires": "battle_end"}


def intimidate(actor_active, target_active, gap, nerve_check_passed=None):
    if not (_flag(actor_active) and _flag(target_active) and _distance(gap) <= 9):
        return {"test": False}
    if nerve_check_passed is None:
        return {"test": True, "request": "local_panic_check"}
    return {"test": True, "run_for_cover": not _flag(nerve_check_passed), "apply_broken": False}


def final_activation(incapacitated):
    ok = _flag(incapacitated)
    return {"stand_and_activate": ok, "remove_as_casualty_at_activation_end": ok}


def command_recovery(rank, caused_contact_casualty, friendly_broken, suppressed_distances):
    if rank not in ("commander", "deputy") or not _flag(caused_contact_casualty):
        return {"eligible": False}
    return {"rally": _unit_ids(friendly_broken), "may_stand": [u for u, g in suppressed_distances.items() if _distance(g) <= 6]}


def nearby_ally(nearest_other_friendly=None):
    return {"automatic_composure_pass": nearest_other_friendly is not None and _distance(nearest_other_friendly) <= 6}


def fixed_recovery(elect, resistance):
    if not _flag(elect):
        return {"roll_normally": True}
    new_value = max(0, _count(resistance) - 1)
    return {"minor_injuries": 1, "resistance": new_value, "posture": "suppressed" if new_value else "removed"}


def chemical_defence(resistance, poison_trait, gas_trait):
    return {"effective_resistance": _count(resistance) + int(_flag(poison_trait) or _flag(gas_trait))}


def rally_network(rank):
    return {"unlimited_rally_action_range": rank == "commander",
            "command_example_range": {"commander": 18, "deputy": 12}.get(rank)}


def prepared_reasoning(check_on_assignee):
    return {"automatic_reasoning_pass": _flag(check_on_assignee)}


def obscured_shot(blocks_sight, impassable):
    if _flag(impassable) or not _flag(blocks_sight):
        return {"special_shot_permitted": False}
    return {"special_shot_permitted": True, "hit_modifier": -2, "target_armour_improvement": 1}


def extended_item(long_range, strength):
    return {"long_range": _distance(long_range) + 6, "strength": _count(strength) + 1,
            "automatic_reload": False, "cannot_reload": True}


def overfeed(multi_hit, elect):
    boost = _flag(multi_hit) and _flag(elect)
    return {"extra_supply_dice": 2 if boost else 0, "fail_supply_after_attack": boost}


def assist(original_pool_size, rolled, keep_index):
    if len(rolled) != _count(original_pool_size) + 1 or not 0 <= _count(keep_index) < len(rolled):
        raise ValueError("Add one injury die and keep one result")
    return {"retained": rolled[keep_index]}


def ap_guard(ranged):
    return {"ignore_penetration_for_armour": _flag(ranged)}


def ranged_boost(item_family, strength):
    return {"strength": _count(strength) + (2 if item_family in ("light", "plasma") else 0)}


def contact_boost(contact_item, strength):
    return {"strength": _count(strength) + 2 * int(_flag(contact_item))}


def free_shot():
    return {"extra_standard_shoot_actions": 1, "normal_slots_spent": 0}


def supply_bonus():
    return {"supply_check_modifier": 1, "expires": "battle_end"}


def half_cost(opposing_rank, cost):
    return {"currency": (_count(cost) + 1) // 2 if opposing_rank in ("deputy", "commander") else 0}


RULES = {
    "m.card_temporary_command": command, "m.card_unarmed_minor": unarmed, "m.card_aid_attack": aid,
    "m.card_prone_support": support, "m.card_scatter_item": scatter_item, "m.card_cover_flight": intimidate,
    "m.card_last_activation": final_activation, "m.card_command_recovery": command_recovery,
    "m.card_neighbor_composure": nearby_ally, "m.card_replace_recovery": fixed_recovery,
    "m.card_chemical_resistance": chemical_defence, "m.card_extended_rally": rally_network,
    "m.card_prepared_reasoning": prepared_reasoning, "m.card_obscured_shot": obscured_shot,
    "m.card_extend_item": extended_item, "m.card_extra_supply_dice": overfeed, "m.card_assist_recovery": assist,
    "m.card_ignore_ranged_penetration": ap_guard, "m.card_energy_strength": ranged_boost,
    "m.card_contact_strength": contact_boost, "m.card_free_shot": free_shot, "m.card_supply_bonus": supply_bonus,
    "m.card_half_command_cost": half_cost,
}
