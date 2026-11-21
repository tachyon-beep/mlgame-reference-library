"""Restricted tactical cards on pp429–431. Call at the indicated card timing.

Zone distances and terrain categories are supplied by the board. Equipment tags
and the appropriate affiliation are supplied by the roster and card inventory.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .impact import recovery_outcome
from .lasting import wrap_check
from .rounds import d6
from .scenarios import _d3


def sidearm_attachment(*, designated_sidearm, attached, supply_symbol):
    active = _flag(attached)
    return {"repeatable_shot": active and _flag(designated_sidearm),
            "ordinary_other_shot_available": True,
            "attached_after_roll": active and not _flag(supply_symbol)}


def bonus_contact(*, ordinary_contact_action, contact_item, sidearm_item, hit):
    eligible = _flag(ordinary_contact_action) and _flag(contact_item) and not _flag(sidearm_item)
    return {"separate_attack_dice": int(eligible), "damage_modifier": int(eligible and _flag(hit))}


def forced_passage(*, friendly, forcing_door):
    return {"automatic_success": _flag(friendly) and _flag(forcing_door)}


def reflex_contact(*, friendly_user, contact_item):
    return {"grant_reflex_reduction_property": _flag(friendly_user) and _flag(contact_item)}


def climb_return(*, rating, face, ladder_or_stairs):
    check = characteristic("t.reflex", rating, [face], roll_modifier=2 * _flag(ladder_or_stairs))
    return {"check_total": check["total"], "fall": not check["passed"],
            "return_to_climb_start": not check["passed"]}


def rescue_save(*, face):
    return {"save_passed": d6(face) == 6}


def branch_deploy(*, eligible_branch, units_already_placed):
    return {"grant_deferred_deployment": _flag(eligible_branch) and _count(units_already_placed) == 0}


def relocate_enemy(*, enemy_starting_crew_member, choose_redeploy, legal_for_scenario):
    return {"redeploy": _flag(enemy_starting_crew_member) and _flag(choose_redeploy) and _flag(legal_for_scenario)}


def prevent_panic(*, units_already_placed):
    return {"immune_to_panic_for_battle": _count(units_already_placed) == 0}


def lock_passage(*, open_before, locked_before, terminal, lock_newly_closed=None):
    opened, locked = _flag(open_before), _flag(locked_before)
    if opened and locked:
        raise ValueError("an open passage cannot already be locked")
    if _flag(terminal):
        return {"open": opened, "locked": locked, "force_only_from_card": False}
    if opened and lock_newly_closed is None:
        return {"open": False, "request": "lock_newly_closed_interpretation"}
    final_lock = not opened or _flag(lock_newly_closed)
    return {"open": False, "locked": final_lock, "force_only_from_card": final_lock}


def charge_gate(*, d3, selected):
    limit = _d3(d3) + 1
    if len(_unit_ids(selected)) != limit:
        raise ValueError("select D3+1 units")
    return {"grant_charge_gate_this_round": list(selected)}


def restraint_income(*, friendly_actor, action, face=None):
    applies = _flag(friendly_actor) and action in ("finishing", "restraining")
    return {"reserve_delta": 10 * d6(face) if applies else 0}


def gas_bonus(*, susceptibility_face, resistance):
    face = d6(susceptibility_face)
    total = face + 2
    return {"susceptibility_total": total, "direct_injury": face == 6 or total >= _count(resistance)}


def intercept(*, friendly_ready, movement, d3=None):
    if not _flag(friendly_ready):
        return {"eligible": False}
    return {"eligible": True, "move_towards_charger_max": _distance(movement) + _d3(d3),
            "initiating_attacks": 0, "ordinary_reactions_and_support": True}


def flight_penalty(*, failed_side_morale, checking_enemy_flight, nearest_friendly_gap, total):
    if type(total) is not int:
        raise ValueError("expected a check total")
    applies = _flag(failed_side_morale) and _flag(checking_enemy_flight) and nearest_friendly_gap is not None and _distance(nearest_friendly_gap) <= 3
    return {"adjusted_total": total - (2 if applies else 0)}


def close_removal(*, enemy_incapacitated, nearest_friendly_upright_free_gap=None):
    return {"casualty": _flag(enemy_incapacitated) and nearest_friendly_upright_free_gap is not None
            and _distance(nearest_friendly_upright_free_gap) <= 2}


def wider_panic(*, enemy_witness, visible, distance_to_casualty):
    gap = _distance(distance_to_casualty)
    trigger = _flag(enemy_witness) and _flag(visible) and gap <= 9
    return {"panic_test": trigger, "roll_modifier": -2 if trigger and gap <= 3 else 0}


def stronger_assist(*, ordinary_assist_granted, friendly_helper):
    return {"assist_hit_bonus": (2 if _flag(friendly_helper) else 1) if _flag(ordinary_assist_granted) else 0}


def morale_window(*, enemy, collective_test_total, panicked):
    if type(collective_test_total) is not int:
        raise ValueError("expected a check total")
    return {"collective_total": collective_test_total + int(_flag(enemy)),
            "rally_blocked": enemy and _flag(panicked)}


def opening_half_move(*, crew, selected):
    crew_ids, chosen = _unit_ids(crew), _unit_ids(selected)
    if not set(chosen) <= set(crew_ids) or len(chosen) > (len(crew_ids) + 1) // 2:
        raise ValueError("select at most half the crew, rounded up")
    return {"offer_standard_move": list(chosen)}


def shared_move(*, friendly_present, d3):
    return {"offer_move_to": list(_unit_ids(friendly_present)), "max_inches_each": _d3(d3)}


def safe_landing(*, open_board, remaining_actions):
    return {"prevent_fall_hit_and_pin": _flag(open_board),
            "remaining_actions_usable_under_card": _count(remaining_actions) if open_board else 0}


def traverse_hazard(*, walled_board, friendly, terrain, ending_turn):
    applies = _flag(walled_board) and _flag(friendly) and terrain in ("pit", "duct")
    return {"treat_as_clear": applies, "card_forbids_endpoint": applies and _flag(ending_turn)}


def contact_deflect(*, contact_item, parry, penetration):
    if type(penetration) is not int:
        raise ValueError("expected signed protection modifier")
    eligible = _flag(contact_item)
    return {"parry": _flag(parry) or eligible, "penetration": penetration - int(eligible)}


def expand_zone(*, distance_to_own_zone, overlaps_enemy_zone):
    return {"in_expanded_zone": _distance(distance_to_own_zone) <= 3 and not _flag(overlaps_enemy_zone)}


def improvised_contact(*, card_attached, unarmed, strength, penetration):
    if type(penetration) is not int:
        raise ValueError("expected signed protection modifier")
    applies = _flag(card_attached) and _flag(unarmed)
    return {"strength": _count(strength) + int(applies),
            "penetration": -1 if applies else penetration}


def disable_item(*, hit_without_wound_contact_nonpowered_items, chosen):
    eligible = _unit_ids(hit_without_wound_contact_nonpowered_items)
    if chosen not in eligible:
        raise ValueError("choose one qualifying contact item")
    return {"unusable_until_battle_end": chosen}


def enhanced_charge(*, movement, attacks):
    return {"charge_movement_rating": _distance(movement) + 2,
            "charge_attack_rating": _count(attacks) + 1, "attacks_gain_displacement": True}


def resist_burning_hit(*, burning_property):
    return {"prevent_pin": _flag(burning_property), "cancel_damage": burning_property}


def stand_and_recover(*, friendly_suppressed, friendly_incapacitated):
    stood = list(_unit_ids(friendly_suppressed))
    patients = _unit_ids([row["unit"] for row in friendly_incapacitated])
    if set(stood) & set(patients):
        raise ValueError("a unit cannot have both postures")
    outcomes = {}
    for row in friendly_incapacitated:
        face = d6(row["selected_face"])
        outcomes[row["unit"]] = recovery_outcome(row["resistance"], 5 if face == 6 else face)
    return {"stood_first": stood, "recovered_after_stand": outcomes}


def limit_damage(*, damage, pinned_after_resolution):
    old = _count(damage)
    return {"damage": 1 if old > 1 else old, "stand": old > 1 and _flag(pinned_after_resolution)}


def automatic_wounds(*, contact_hits):
    return {"successful_wounds_without_rolls": _count(contact_hits)}


def delay_removal(*, stage, prone=False, next_turn_completed=False, another_unsaved_wound=False):
    if stage == "initial_casualty":
        return {"remove": False, "stand": _flag(prone), "attached": True}
    if stage != "attached":
        raise ValueError("unknown card stage")
    remove = _flag(next_turn_completed) or _flag(another_unsaved_wound)
    return {"remove": remove, "stand": False, "attached": not remove}


def remove_minor(*, minor_injuries):
    count = _count(minor_injuries)
    return {"eligible": count > 0, "remaining_minor_injuries": max(0, count - 1)}


def unmodified_profile(*, full_strength, full_resistance, gas, toxin):
    return {"strength": _count(full_strength), "resistance": _count(full_resistance),
            "immune_to_item": _flag(gas) or _flag(toxin)}


def short_charge():
    return {"charge_action_cost": 1, "repeatable": False, "expires": "turn_end"}


def unstable_boost(*, stage, movement=None, strength=None, resistance=None, face=None):
    if stage == "attached_ratings":
        return {"movement": _distance(movement) + 1, "strength": _count(strength) + 1,
                "resistance": _count(resistance) + 1}
    if stage != "final_phase":
        raise ValueError("unknown card stage")
    result = d6(face)
    return {"attached": result >= 3, "injury_roll_damage": 2 if result == 1 else None,
            "minor_injuries_added": int(result == 3)}


def halt_attack(*, pinned):
    return {"resolve_remaining_effects": False, "make_injury_roll": False, "stand": _flag(pinned)}


def commander_substitute(*, stage, resolve=None, faces=None, wrap_face=None):
    if stage == "before_removal":
        passed = characteristic("t.resolve", resolve, faces)["passed"]
        return {"replace_with_random_profile_unit": passed, "continue_original_outcome": not passed}
    if stage == "wrap_with_substitute":
        return {"remove_substitute": True, "original_unit": wrap_check(True, wrap_face)}
    raise ValueError("unknown card stage")


RULES = {
    "m.card_designated_sidearm": sidearm_attachment,
    "m.card_bonus_contact_die": bonus_contact,
    "m.card_force_passage_round": forced_passage,
    "m.card_contact_reflex_property": reflex_contact,
    "m.card_enemy_climb_return": climb_return,
    "m.card_convert_failed_save": rescue_save,
    "m.card_branch_deployment": branch_deploy,
    "m.card_relocate_enemy": relocate_enemy,
    "m.card_deployment_panic_immunity": prevent_panic,
    "m.card_lock_uncontrolled_passages": lock_passage,
    "m.card_distribute_charge_gate": charge_gate,
    "m.card_restraint_income": restraint_income,
    "m.card_gas_roll_bonus": gas_bonus,
    "m.card_intercept_charge": intercept,
    "m.card_proximate_flight_penalty": flight_penalty,
    "m.card_proximate_incapacitated_removal": close_removal,
    "m.card_contact_witness_radius": wider_panic,
    "m.card_double_assist_bonus": stronger_assist,
    "m.card_morale_and_rally_window": morale_window,
    "m.card_opening_half_move": opening_half_move,
    "m.card_shared_move_distance": shared_move,
    "m.card_open_board_fall": safe_landing,
    "m.card_walled_terrain_passage": traverse_hazard,
    "m.card_contact_deflection_penetration": contact_deflect,
    "m.card_expand_zone": expand_zone,
    "m.card_unarmed_profile": improvised_contact,
    "m.card_disable_contact_item": disable_item,
    "m.card_enhanced_charge_profile": enhanced_charge,
    "m.card_cancel_burning_hit": resist_burning_hit,
    "m.card_stand_then_recover": stand_and_recover,
    "m.card_cap_incoming_damage": limit_damage,
    "m.card_automatic_contact_wounds": automatic_wounds,
    "m.card_defer_casualty_removal": delay_removal,
    "m.card_remove_existing_minor": remove_minor,
    "m.card_full_physical_ratings": unmodified_profile,
    "m.card_single_slot_charge": short_charge,
    "m.card_unstable_three_rating_boost": unstable_boost,
    "m.card_stop_attack_before_injury": halt_attack,
    "m.card_temporary_commander_substitute": commander_substitute,
}
