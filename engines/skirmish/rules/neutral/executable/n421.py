"""General tactical effects from pp421–422. Inputs are measured board state and supplied dice."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .impact import impact_save
from .rounds import d6
from .scenarios import _d3


def assist(*, before_final_phase, other_engagement_same_side, special_assists_already):
    return {"eligible_for_exception": _flag(before_final_phase) and _flag(other_engagement_same_side)
            and _count(special_assists_already) == 0}


def triple_scatter(*, thrown_item, circular):
    eligible = _flag(thrown_item) and _flag(circular)
    return {"eligible": eligible, "automatic_misses_to_scatter": 3 if eligible else 0,
            "deplete_type_after_all": eligible}


def group(*, own_turn, before_any_activation, selected, all_other_group_rules_met):
    n = len(_unit_ids(selected))
    return {"permitted": _flag(own_turn) and _flag(before_any_activation)
            and 1 <= n <= 3 and _flag(all_other_group_rules_met), "selected": selected.copy()}


def interrupt(*, enemy_charge, became_engaged):
    return {"free_contact_action_before_enemy_continues": _flag(enemy_charge) and _flag(became_engaged)}


def negative_aura(*, selected_enemy_rank, other_unit_same_side, distance):
    applies = (selected_enemy_rank in ("commander","deputy") and _flag(other_unit_same_side)
               and _distance(distance) <= 3)
    return {"composure_roll_modifier": -2 if applies else 0}


def all_around(*, activating):
    return {"vision_arc_degrees": 360 if _flag(activating) else None, "expires": "battle_end"}


def contact_rating(*, contact_action, attack_count, die=None):
    return {"attack_count_for_action": _count(attack_count) + (_d3(die) if _flag(contact_action) else 0)}


def passage(*, walled, before_own_activation, spare, ordinarily_legal):
    return {"place_connector": all(map(_flag,(walled,before_own_activation,spare,ordinarily_legal)))}


def exclude_unit(*, selection_method, selected_enemy, identified_unit=None):
    if selection_method not in ("chosen","random","special"):
        raise ValueError("supply the crew selection method already in use")
    if identified_unit is None:
        return {"unresolved":"target_not_identified_by_card_text"}
    if identified_unit not in _unit_ids(selected_enemy):
        return {"permitted":False}
    return {"exclude_for_battle":identified_unit, "replace_immediately_by":selection_method}


def tremor(*, board, active_units, checks, container_die, container_nearest_units, terrain_die, terrain_targets):
    ids = _unit_ids(active_units)
    if set(checks) != set(ids):
        raise ValueError("supply one reflex check per upright free unit")
    pinned = [uid for uid in ids if not characteristic("t.reflex", checks[uid]["reflex"],checks[uid]["dice"])["passed"]]
    containers = _d3(container_die)
    if len(container_nearest_units) != containers:
        raise ValueError("place the rolled number of containers")
    terrain = _d3(terrain_die)
    chosen = _unit_ids(terrain_targets)
    if board not in ("open","walled"):
        raise ValueError("supply the board type")
    return {"suppress":pinned,"container_count":containers,
            "invalid_container_indices":[i for i,d in enumerate(container_nearest_units) if d is not None and _distance(d)<=6],
            "terrain_change":"place_wall_connectors" if board=="walled" else "remove_ladders",
            "terrain_count":terrain,"terrain_selection_complete":len(chosen)==terrain}


def expand_area(*, specified_fragmentation_item, before_hit_roll, diameter):
    return {"diameter_in": 5 if _flag(specified_fragmentation_item) and _flag(before_hit_roll) and diameter==3 else diameter}


def final_attack(*, triggering_casualty, active_for_card, engaged, self_centred_circular_throw=False):
    if not _flag(triggering_casualty):
        return {"permitted":False}
    if active_for_card is None:
        return {"unresolved":"meaning_of_active_for_trigger"}
    if not _flag(active_for_card):
        return {"permitted":False}
    return {"attack":"contact" if _flag(engaged) else "ranged",
            "scatter_suppressed":_flag(self_centred_circular_throw),"remove_after_attack":True}


def empty_shot(*, activating, item_depleted, is_ranged):
    ok=all(map(_flag,(activating,item_depleted,is_ranged)))
    return {"permitted":ok,"automatic_hits":int(ok),"supply_die_rolled":False,"remains_depleted":item_depleted}


def throwing_strength(*, strength, friendly, before_final_phase, determining_long_throw_range):
    applies=all(map(_flag,(friendly,before_final_phase,determining_long_throw_range)))
    return {"strength_for_long_range":_count(strength)+int(applies)}


def guard(*, sentry_detected_attacker, facing):
    if not _flag(sentry_detected_attacker):
        return {"permitted":False}
    return {"gain_readiness":False,"chosen_facing":facing}


def rapid_penalty(*, before_final_phase, ranged_accuracy_target):
    applies=_flag(before_final_phase)
    return {"shot_action":"repeatable" if applies else "ordinary",
            "ranged_accuracy_target":_count(ranged_accuracy_target)+int(applies)}


def attach_throw(*, deployment_step, selected_unit, friendly=True):
    during_deployment = deployment_step == 8 if type(deployment_step) is int else _flag(deployment_step)
    if not during_deployment or not _flag(friendly):
        return {"permitted": False}
    return {"attached_to":selected_unit,"until":"battle_end","profile":{"long_range_strength_multiple":3,
            "strength":2,"penetration":-1,"damage":1,"supply_target":4,"concussive":True,"thrown":True}}


def paid_reload(*, activating, available_action_slots, depleted):
    ok=_flag(activating) and _count(available_action_slots)>=1 and _flag(depleted)
    return {"permitted":ok,"actions_spent":int(ok),"reloaded":ok,"supply_roll":False}


def armour_retry(*, friendly_failed_armour, armour_target, signed_modifiers, die=None):
    if not _flag(friendly_failed_armour):
        return {"eligible":False}
    bonus=sum(max(0,value) for value in signed_modifiers)
    return impact_save(armour_target=armour_target,bonus=bonus,die=die)


def reroll_pool(*, roll_type, original, replacement):
    if roll_type not in ("hit","wound","injury") or not original or len(original)!=len(replacement):
        raise ValueError("replace every die from exactly one eligible roll")
    return {"accepted":[d6(value) for value in replacement],"final":True}


def supply_drain(*, replaces_activation, enemy_ranged_items, check_results):
    ids=_unit_ids(enemy_ranged_items)
    if not _flag(replaces_activation):
        return {"permitted":False}
    if set(ids)!=set(check_results):
        raise ValueError("one resolved supply check per enemy ranged item")
    return {"checked":ids.copy(),"failed":[uid for uid in ids if not _flag(check_results[uid])]}


def temporary_armour(*, stage, attached=True, action_slots=0, raw_save_dice=None):
    if stage=="attach":
        ok=_count(action_slots)>=1
        return {"attached":ok,"slots_spent":int(ok)}
    if stage!="resolve":
        raise ValueError("choose attachment or protection resolution")
    if not _flag(attached):
        return {"armour_improvement":0,"discard_after_attacks":False}
    return {"armour_improvement":1,"discard_after_attacks":any(d6(v)==1 for v in raw_save_dice or [])}


def barricades(*, at_round_start, die, nearest_friendly):
    need=_d3(die)
    return {"permitted":_flag(at_round_start) and len(nearest_friendly)==need
            and all(d is not None and _distance(d)<=3 for d in nearest_friendly),"count":need}


def doors(*, walled, opens, doors_with_terminal, current_open):
    if not _flag(walled):
        return {"permitted":False}
    if set(doors_with_terminal)!=set(current_open):
        raise ValueError("identify all doors and their control fittings")
    return {"open_after":{key:(_flag(current_open[key]) if _flag(locked) else _flag(opens))
                          for key,locked in doors_with_terminal.items()}}


def bypass(*, ranged_attack, eligible_target):
    ok=_flag(ranged_attack) and _flag(eligible_target)
    return {"permitted":ok,"ordinary_priority_check_required":False if ok else None}


def opening_shots(*, both_deployed, selected_action_types):
    return {"permitted":_flag(both_deployed) and len(selected_action_types)<=3 and all(
        category=="once" for category in selected_action_types.values()),"selected":list(selected_action_types)}


def contact_item(*, trigger, ranged_item, circular, template):
    ok=trigger in ("contact","charge") and _flag(ranged_item) and not _flag(circular) and not _flag(template)
    return {"permitted":ok,"use_as_contact_sidearm_this_turn":ok}


def early_moves(*, before_priority_roll, selected):
    ids=_unit_ids(selected)
    ok=_flag(before_priority_roll) and len(ids)<=2
    return {"permitted":ok,"free_repeatable_moves":len(ids) if ok else 0}


def supplies(*, profiles):
    return {"profiles":{key:{"scarce":False,"automatic_reload_trait":
                             bool(row.get("automatic_reload_trait",False)) or not _flag(row["scarce"])}
                        for key,row in profiles.items()}}


def speed(*, stage, movement, die=None):
    if stage=="activation":
        return {"movement":_count(movement)+2,"attached":True}
    if stage!="final_phase":
        raise ValueError("choose activation or final-phase retention")
    attached=d6(die)!=1
    return {"movement":_count(movement)+(2 if attached else 0),"attached":attached}


def paired_shots(*, first_item, second_item, other_actions, both_once):
    ok=first_item==second_item and _count(other_actions)==0 and _flag(both_once)
    return {"permitted":ok,"shot_actions":2 if ok else 0,"deplete_item_at_activation_end":first_item if ok else None}


def single_restore(*, choice, current_reserve, maximum_reserve, minor_injuries):
    if choice not in ("reserve","minor"):
        raise ValueError("select one of the two restorative effects")
    value,cap,minor=map(_count,(current_reserve,maximum_reserve,minor_injuries))
    if value>cap:
        raise ValueError("current reserve exceeds its maximum")
    return {"reserve":min(cap,value+1) if choice=="reserve" else value,"minor_injuries":max(0,minor-1) if choice=="minor" else minor}


def reactive_shot(*, enemy_activated, before_first_action, in_range, visible):
    return {"free_once_shot_at_activating_enemy":all(map(_flag,(enemy_activated,before_first_action,in_range,visible)))}


def charge(*, charge_action, movement):
    return {"charge_allowance":_count(movement)+3} if _flag(charge_action) else {"permitted":False}


def full_restore(*, friendly, current_reserve, maximum_reserve):
    value,cap=_count(current_reserve),_count(maximum_reserve)
    if value>cap:
        raise ValueError("current reserve exceeds maximum")
    ok=_flag(friendly) and value<cap
    return {"permitted":ok,"reserve":cap if ok else value}


def mass_reload(*, final_phase, friendly, selected):
    ids=_unit_ids(selected)
    if not set(ids)<=set(_unit_ids(friendly)):
        raise ValueError("only friendly units may be chosen")
    ok=_flag(final_phase)
    return {"permitted":ok,"one_ordinary_reload_action_each":ids.copy() if ok else []}


RULES={
 "m.card_contact_assist":assist,"m.card_triple_scatter":triple_scatter,"m.card_group_three":group,
 "m.card_charge_interrupt":interrupt,"m.card_opposing_composure_aura":negative_aura,
 "m.card_all_around_vision":all_around,"m.card_contact_rating":contact_rating,"m.card_new_connector":passage,
 "m.card_crew_exclusion":exclude_unit,"m.card_board_tremor":tremor,"m.card_expand_area":expand_area,
 "m.card_casualty_attack":final_attack,"m.card_depleted_shot":empty_shot,"m.card_long_throw":throwing_strength,
 "m.card_sentry_turn":guard,"m.card_repeat_penalty":rapid_penalty,"m.card_attach_throw":attach_throw,
 "m.card_paid_reload":paid_reload,"m.card_protection_retry":armour_retry,"m.card_repeat_pool":reroll_pool,
 "m.card_enemy_supply_checks":supply_drain,"m.card_temporary_armour":temporary_armour,"m.card_new_barricades":barricades,
 "m.card_open_uncontrolled_doors":doors,"m.card_ignore_priority":bypass,"m.card_opening_shots":opening_shots,
 "m.card_contact_sidearm":contact_item,"m.card_prepriority_moves":early_moves,"m.card_prepared_supplies":supplies,
 "m.card_temporary_speed":speed,"m.card_same_item_pair":paired_shots,"m.card_single_restore":single_restore,
 "m.card_interrupt_shot":reactive_shot,"m.card_maximum_charge":charge,"m.card_full_restore":full_restore,
 "m.card_end_phase_reload":mass_reload
}
