"""Concealed independent unit, encounter pp358–359 and optional entity pp417–418."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .rounds import d6
from .scenarios import _counts, _d3, _result
from .walled import card_allowance


def setup(*, board, available, chosen, crew_values):
    if board not in ("walled", "open") or len(available) != 2 or len(chosen) != 2:
        raise ValueError("Supply a board and both participants’ available and chosen crews")
    for pool, crew in zip(available, chosen):
        if not set(_unit_ids(crew)) <= set(_unit_ids(pool)):
            raise ValueError("Choose only eligible units")
    return {"starting_crews": [list(crew) for crew in chosen],
            "board_rule": "m.tile_place" if board == "walled" else "m.terrain_open_board",
            "deployment_rule": "m.tile_deploy" if board == "walled" else "m.deploy_halves",
            **card_allowance(crew_values, "ranked_departures")}


def reveal(*, module_active, already_revealed, wound_from_weapon_hit, damage_is_dash, die=None):
    possible = (_flag(module_active) and not _flag(already_revealed)
                and _flag(wound_from_weapon_hit) and not _flag(damage_is_dash))
    if not possible:
        return {"test_required": False, "replaced": False}
    if die is None:
        return {"request": "wounded_unit_owner_d6"}
    if d6(die) < 5:
        return {"test_required": True, "replaced": False}
    return {"test_required": True, "replaced": True, "original_incapacitated": False,
            "original_casualty": False, "occupies_original_position": True}


def profile(*, equipment_source):
    if equipment_source not in ("encounter", "entity_reference"):
        raise ValueError("Choose the encounter equipment entry or detailed entity reference")
    def item(count, ranges, modifiers, strength, penetration, damage, traits):
        return dict(count=count, ranges_inches=ranges, accuracy=modifiers, strength=strength,
                    penetration=penetration, damage=damage, supply_threshold=6, traits=traits)
    return {"ratings": {"movement_allowance":4,"contact_accuracy":3,"ranged_accuracy":2,"strength":4,
                        "resistance":5,"reserve_points":3,"reflex":4,"attack_count":3,
                        "command":8,"composure":3,"resolve":5,"reasoning":8},
            "ranged_items_from_entity_reference": {
                "paired_sidearms": item(2,[6,12],[2,0],4,-1,2,["sidearm","multi_hit_1"]),
                "special_round": item(1,[4,16],[-1,1],4,-2,2,["displacement","expendable_stock"]),
                "area_item": item(1,[6,24],[-1,0],3,0,1,["area_diameter_3","displacement"]),
                "penetrating_item": item(1,[6,24],[-1,0],6,-2,2,[])},
            "protection": "rigid_grade_unspecified" if equipment_source=="encounter" else "lighter_rigid_4_plus",
            "field": "m.field_displace",
            "skills": ["m.skill_repeat_shot","m.skill_paired_sidearms","m.skill_unarmed_defense"]}


def _injury(*, event, current_resistance, recovery_threshold, die=None, incapacitated=True):
    current = _count(current_resistance)
    if event == "casualty_die":
        return {"converted_injury": "incapacitated"}
    if event == "finish":
        return {"finishing_action_can_remove": current == 0 and _flag(incapacitated)}
    if event == "recovery":
        if not _flag(incapacitated) or current == 0:
            return {"recovery_check": False, "may_crawl_while_incapacitated": incapacitated}
        if die is None:
            return {"request": "d6", "threshold": recovery_threshold}
        passed = d6(die) <= recovery_threshold
        return {"recovered_on_check": passed, "minor_injuries_added": int(passed),
                "current_resistance_after_check": current-int(passed), "threshold": recovery_threshold}
    if event in ("sensory_disruption","gas","toxin","suppression"):
        return {"affected": False}
    if event == "burning":
        return {"affected": True, "burning_prevents_actions": False}
    raise ValueError("Unknown injury or condition event")


def encounter_injury(*, event, current_resistance, die=None, incapacitated=True):
    return _injury(event=event,current_resistance=current_resistance,
                   recovery_threshold=_count(current_resistance),die=die,incapacitated=incapacitated)


def reference_injury(*, event, current_resistance, resistance_without_minor_injuries, die=None, incapacitated=True):
    return _injury(event=event,current_resistance=current_resistance,
                   recovery_threshold=_count(resistance_without_minor_injuries),die=die,incapacitated=incapacitated)


def directive(*, die, priority_holder):
    rolled = d6(die)
    return {"directive": "all" if rolled <= 2 else "commanders" if rolled <= 4 else "exit",
            "current_controller": priority_holder, "later_controller": "current_priority_holder",
            "friendly_to_ordinary_sides": False}


def attack(*, directive, observations, previous_shoot_actions=None):
    """Evaluate the next action using current eligible targets and an explicitly ordered list for distance ties.

    Each observation supplies target, distance, visible, shootable, commander, engaged and blocks_path.
    Normal targeting permissions are tested separately when the proposed shot bypasses the nearest target.
    """
    if directive not in ("all", "commanders"):
        raise ValueError("Select one of the two attack directives")
    _unit_ids([r["target"] for r in observations])
    rows = sorted(observations,key=lambda r:_distance(r["distance"]))
    engaged = [r["target"] for r in rows if _flag(r["engaged"])]
    if engaged:
        return {"action": "fight", "eligible": engaged}
    candidates = rows if directive=="all" else [r for r in rows if _flag(r["commander"])]
    visible = [r for r in candidates if _flag(r["visible"])]
    shootable = [r for r in visible if _flag(r["shootable"])]
    if shootable:
        history = {} if previous_shoot_actions is None else previous_shoot_actions
        selected = min(shootable,key=lambda r:_count(history.get(r["target"],0)))
        nearest = shootable[0]["target"]
        ordinary_nearest = next(r for r in rows if _flag(r["visible"]) and _flag(r["shootable"]))
        return {"action": "shoot", "target": selected["target"], "nearest_eligible": nearest,
                "normal_priority_check_unless_exempt": selected["distance"] > ordinary_nearest["distance"]}
    blockers = [r["target"] for r in rows if directive=="commanders" and not r["commander"] and r["blocks_path"]]
    if visible:
        return {"action": "unresolved", "reason": "visible_but_no_legal_shot",
                "noncommander_obstructions": blockers}
    if candidates:
        return {"action": "move_toward", "target": candidates[0]["target"],
                "noncommander_obstructions_permitted_to_fight": blockers}
    return {"action": "unresolved", "reason": "no_directive_target"}


def extract(*, event, edge_distances=None, chosen_edge=None, picked_point_on_edge=None,
            can_approach=None, move_actions_toward=0, base_contacts_chosen_point=False):
    if event == "reveal":
        if not edge_distances or chosen_edge not in edge_distances:
            raise ValueError("Supply all edge distances and the controller’s chosen edge")
        farthest=max(_distance(d) for d in edge_distances.values())
        legal = edge_distances[chosen_edge]==farthest and _flag(picked_point_on_edge)
        return {"valid_exit_point":legal}
    if event == "activation":
        possible = _flag(can_approach)
        return {"approach_minimum":int(possible),"complies":_count(move_actions_toward)>=int(possible),
                "may_shoot_under_targeting_directive":True}
    if event == "round_end":
        return {"leaves_board":_flag(base_contacts_chosen_point)}
    raise ValueError("Unknown exit directive event")


def organized_force(*, opposing_unit_counts, host_count, use_bystander_rules=False):
    if not opposing_unit_counts:
        raise ValueError("At least one opposing crew is required")
    minimum = 3*sum(_count(n) for n in opposing_unit_counts)
    return {"minimum_hosts":minimum,"meets_minimum":_count(host_count)>=minimum,
            "host_profile_source":"bystander" if _flag(use_bystander_rules) else "organizer",
            "hidden_entity_count":3}


def host_reveal(*, removed_as_casualty, total_previously_revealed, die=None, directive_die=None,
                organizer="organizer"):
    count=_count(total_previously_revealed)
    if count>3:
        raise ValueError("At most three entities may be revealed in this variant")
    if not _flag(removed_as_casualty) or count==3:
        return {"revealed":False,"total":count}
    if die is None:
        return {"request":"d6"}
    if d6(die)<4:
        return {"revealed":False,"total":count}
    result={"revealed":True,"total":count+1,"controller":organizer}
    if directive_die is None:
        return {**result,"request":"directive_d6"}
    return {**result,"directive":directive(die=directive_die,priority_holder=organizer)["directive"]}


def host_actions(*, nearest_revealed_entity_at_activation=None):
    gap=nearest_revealed_entity_at_activation
    return {"move_permitted":True,"attack_permitted":gap is not None and _distance(gap)<=12,
            "other_actions_permitted":False}


def ending(*, round_end, on_board, entity_removed=False, destroyer=None,
           multiple_entity_variant=False, removed_entities=None, credited_destroyers=None):
    sides=_counts(on_board)
    if not _flag(round_end):
        return _result("ongoing")
    variant=_flag(multiple_entity_variant)
    if variant:
        removed=_count(removed_entities)
        if removed>3:
            raise ValueError("No more than three entities are present in this variant")
        credited=[] if credited_destroyers is None else list(credited_destroyers)
        if len(credited)>removed or any(type(s) is not int or not 0<=s<len(sides) for s in credited):
            raise ValueError("Supply credited sides for destroyed entities only")
        if removed or 0 in sides:
            return _result("unresolved",reason="singular_end_and_win_rules_in_multiple_entity_variant",
                           credited_destroyers=credited)
        return _result("ongoing")
    if len(sides)!=2:
        raise ValueError("The ordinary encounter has two sides")
    removed=_flag(entity_removed)
    if destroyer is not None and (not removed or type(destroyer) is not int or destroyer not in (0,1)):
        raise ValueError("A credited side must have destroyed the removed entity")
    if not removed and 0 not in sides:
        return _result("ongoing")
    return _result("draw") if destroyer is None else _result("win",destroyer)


def income(*, delivered_finish, dice):
    if len(dice)!=(3 if _flag(delivered_finish) else 0):
        raise ValueError("Only the finishing side rolls three D6")
    return {"currency":10*sum(d6(face) for face in dice)}


def experience(*, participated, wounds_inflicted):
    return {"experience":int(_flag(participated))+int(_count(wounds_inflicted)>0)}


def standing(*, delivered_finish, failed_side_morale, award_d3=None):
    reward=_d3(award_d3) if _flag(delivered_finish) else 0
    return {"standing_delta":reward-int(_flag(failed_side_morale))}


RULES = {
    "m.infiltrator_setup":setup, "m.infiltrator_reveal":reveal, "m.infiltrator_profile":profile,
    "m.infiltrator_encounter_injury":encounter_injury, "m.infiltrator_recovery":reference_injury,
    "m.infiltrator_directive":directive, "m.infiltrator_attack":attack, "m.infiltrator_extract":extract,
    "m.infiltrator_organizer_force":organized_force, "m.infiltrator_host_reveal":host_reveal,
    "m.infiltrator_host_actions":host_actions,"m.infiltrator_result":ending,
    "m.infiltrator_income":income,"m.infiltrator_experience":experience,"m.infiltrator_standing":standing,
}
