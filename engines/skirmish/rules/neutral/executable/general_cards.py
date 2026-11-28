"""General tactical card effects from the first two reference pages."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _d3


def deplete(opposing, ranged_attack_completed):
    return {"deplete_used_item": _flag(opposing) and _flag(ranged_attack_completed)}


def aura(rank, other_friendly, gap):
    return {"composure_modifier": 2 if rank in ("commander", "deputy") and _flag(other_friendly) and _distance(gap) <= 3 else 0}


def extra(actions):
    return {"actions": _count(actions) + 1}


def reassign(donor_ready, recipient_activated, distinct, own_activation_opportunity=True):
    ok = all(map(_flag, (donor_ready, recipient_activated, distinct, own_activation_opportunity)))
    return {"transfer": ok, "replaces_activation": ok}


def panic_attack(broken, in_contact, nearest_visible=None):
    if not _flag(broken):
        return {"eligible": False}
    if _flag(in_contact):
        return {"attack": "contact"}
    return {"attack": "ranged", "target": nearest_visible} if nearest_visible is not None else {"attack": None}


def lure(marker_gap, movement, face, final_gap):
    maximum = d6(face)
    if _distance(marker_gap) > 3 or _distance(movement) > maximum:
        return {"permitted": False}
    return {"place_marker": True, "movement": movement, "check_marker": _distance(final_gap) <= 6}


def repellent():
    return {"ignore_stationary_hazard_trigger": True, "expires": "activation_end"}


def darkness(gap, sight_attachment=False, vision_gear=False, target_burning=False, optic_rules=()):
    """The legacy flags denote the specified obscuration optic and low-light goggles."""
    distance = _distance(gap)
    exempt_optics = {"m.attachment_cover_optic", "m.equipment_low_light_goggles"}
    if any(map(_flag, (sight_attachment, vision_gear, target_burning))) or exempt_optics.intersection(optic_rules):
        return {"hit_modifier": 0}
    return {"hit_modifier": -2 if distance > 12 else -1 if distance >= 6 else 0}


def repeat_shot():
    return {"action": "ranged_attack", "cost": 1, "repeatable": True, "expires": "activation_end"}


def retaliation(ally_targeting_remover):
    return {"hit_modifier": int(_flag(ally_targeting_remover)), "expires": "battle_end"}


def door_shot(action, succeeded):
    return {"offer_free_shot": action == "operate" or (action == "force" and _flag(succeeded))}


def multiple_hits(multishot_item, rolled_hits):
    if not _flag(multishot_item):
        return {"eligible": False}
    return {"adjusted_per_die": [_count(n) + 1 for n in rolled_hits]}


def courage():
    return {"current_composure_pass": True, "automatic_composure_until": "round_end"}


def followup(melee_casualty, move_die=None):
    if not _flag(melee_casualty):
        return {"eligible": False}
    return {"move_max": d6(move_die), "contact_action": True, "end_activation_after": True}


def commander_doubt(commander_available):
    return {"discard": True} if not _flag(commander_available) else {"composure_modifier": -2, "expires": "final_phase"}


def contact_bonus(face):
    result = _d3(face)
    return {"extra_attacks": result, "activation_end_minor_injuries": int(result == 3)}


def reaction_bonus(disengaging):
    return {"reaction_hit_modifier": 1, "pass_reaction_reflex": _flag(disengaging)}


def prior_shot(previously_targeted_by_friendly):
    return {"automatic_ranged_hit": _flag(previously_targeted_by_friendly)}


def supply_restrict(opposing_item, carried=True, battle_start_after_deployment=True):
    if not all(map(_flag, (opposing_item, carried, battle_start_after_deployment))):
        return {"eligible": False}
    return {"automatic_reload_trait": False, "cannot_reload_trait": True, "expires": "battle_end"}


def pit(reflex, face):
    passed = characteristic("t.reflex", reflex, [face])["passed"]
    return {"pit_remains": True, "move_to_safety": passed, "activation_continues": passed, "casualty": not passed}


def lock(walled, closed):
    return {"prevent_all_opening_until_round_end": _flag(walled) and _flag(closed)}


def door_crush(walled, opponent_operating):
    return {"resolve_closure_hit_test": _flag(walled) and _flag(opponent_operating)}


def morale_pass(before_final_phase_check):
    return {"auto_pass_side_morale": _flag(before_final_phase_check)}


def after_exhaustion(ready_count):
    return {"grant_activation": False} if _count(ready_count) else {"grant_activation": True, "suppress_at_action_end": True}


def shadows(face, nominated):
    count = _d3(face)
    selected = _unit_ids(nominated)
    if len(selected) != count:
        return {"unresolved": "insufficient_or_unselected_nominees", "required": count}
    return {"targets": selected, "movement_delta": -1, "ranged_target_number_delta": 1, "expires": "round_end"}


def distract(resolve, faces):
    passed = characteristic("t.resolve", resolve, faces)["passed"]
    return {"actions_cap": None if passed else 1}


def free_move():
    return {"free_moves": 1, "normal_actions_spent": 0}


def paired_shots(first_item, second_item, same_target):
    if first_item == second_item or not _flag(same_target):
        return {"permitted": False}
    return {"full_attack_order": [first_item, second_item]}


def double_then_move(item_class, same_item, shots_resolved, face=None):
    if item_class not in ("basic_ranged", "sidearm") or not _flag(same_item):
        return {"permitted": False}
    return {"maximum_shoot_actions": 2, "move_max_after_shots": _d3(face) if _count(shots_resolved) == 2 else 0}


def seal(walled):
    return {"omit_all_ducts_until_round_end": _flag(walled)}


def retreat():
    return {"offer_immediate_retreat": True, "test_reflex": False, "enemy_reactions": False}


def intimidate(opposing, gap):
    return {"local_panic_modifier": -2 if _flag(opposing) and _distance(gap) <= 8 else 0}


def discipline(supply_symbol, hit):
    return {"trigger_supply_check": _flag(supply_symbol) and _flag(hit)}


def initial_moves(chosen):
    ids = _unit_ids(chosen)
    if len(ids) > 3:
        raise ValueError("Nominate at most three units")
    return {"offer_immediate_free_move_to": ids}


def carried_hazard(stage, kind, unused, upright_free=False, gap=None, face=None):
    profiles = {"area_impact": "m.profile_catalogue_marker_displacement",
                "area_gas": "m.profile_catalogue_marker_gas",
                "area_thermal": "m.profile_catalogue_marker_short_property"}
    if kind not in profiles:
        raise ValueError("Unknown marker profile")
    if not _flag(unused):
        return {"available": False}
    if stage == "assign_at_setup":
        return {"marker_kind": kind, "attack_profile": profiles[kind]}
    if stage == "place":
        if not _flag(upright_free) or _distance(gap) > 1:
            return {"permitted": False}
        return {"place_marker": kind, "optional_move_max": d6(face), "actions_spent": 2}
    if stage != "casualty_before_placement":
        raise ValueError("Unknown hazard timing")
    die = d6(face)
    return {"carrier_position": "trigger" if die == 1 else "place_marker" if die <= 3 else "discard", "profile": kind}


RULES = {
    "m.card_empty_weapon": deplete,
    "m.card_command_composure_aura": aura,
    "m.card_extra_action": extra,
    "m.card_readiness_transfer": reassign,
    "m.card_panic_attack": panic_attack,
    "m.card_marker_lure": lure,
    "m.card_marker_immunity": repellent,
    "m.card_darkness_range": darkness,
    "m.card_once_to_repeat": repeat_shot,
    "m.card_retaliation": retaliation,
    "m.card_door_shot": door_shot,
    "m.card_multishot_hits": multiple_hits,
    "m.card_composure_round": courage,
    "m.card_contact_followup": followup,
    "m.card_commander_doubt": commander_doubt,
    "m.card_contact_surge": contact_bonus,
    "m.card_reaction_bonus": reaction_bonus,
    "m.card_prior_shot": prior_shot,
    "m.card_supply_restriction": supply_restrict,
    "m.card_pit_under_unit": pit,
    "m.card_seal_access": lock,
    "m.card_doorway_test": door_crush,
    "m.card_automatic_morale": morale_pass,
    "m.card_exhausted_activation": after_exhaustion,
    "m.card_shadow_penalty": shadows,
    "m.card_distract": distract,
    "m.card_free_move": free_move,
    "m.card_paired_shots": paired_shots,
    "m.card_double_then_move": double_then_move,
    "m.card_close_ducts": seal,
    "m.card_escape_reactions": retreat,
    "m.card_casualty_aura": intimidate,
    "m.card_disciplined_supply": discipline,
    "m.card_initial_moves": initial_moves,
    "m.card_place_carried_hazard": carried_hazard,
}
