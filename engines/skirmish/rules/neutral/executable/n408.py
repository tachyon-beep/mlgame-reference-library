"""Minor independent unit profiles and optional editorial board rules, pp408–412."""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .lasting import persistent_table
from .rounds import d6
from .scenarios import _d3


RATINGS = ("movement_allowance","contact_accuracy","ranged_accuracy","strength","resistance","reserve_points",
           "reflex","attack_count","command","composure","resolve","reasoning")


def _contact(strength, penetration, damage, traits):
    return {"short_range":None,"long_range":"engagement","short_accuracy":None,"long_accuracy":None,
            "strength":strength,"penetration":penetration,"damage":damage,"supply_threshold":None,"traits":traits}


UNARMED=_contact("user",0,1,[])
BYPASS=_contact(None,-2,None,["contact","reserve_bypass"])
BINDING={"short_range":None,"long_range":"template","short_accuracy":None,"long_accuracy":None,
         "strength":2,"penetration":0,"damage":None,"supply_threshold":2,"traits":["m.profile_silent_attack","template","binding"]}


def _profile(ratings, items, rules, save=None, ignores_penetration=False):
    return {"ratings":dict(zip(RATINGS,ratings)),"attack_options":items,"rules":rules,
            "protection_threshold":save,"protection_ignores_penetration":ignores_penetration}


ORDINARY={
    "generic_unarmed":_profile([6,5,6,3,3,1,3,1,9,7,9,11],{"unarmed":UNARMED},["m.small_external_target"]),
    "armoured_infiltrator":_profile([4,4,6,3,4,2,3,3,5,7,9,11],
        {"fixed_contact":_contact(3,0,1,["six_wound_damage"])},
        ["m.skill_deferred_deployment","m.skill_open_target_penalty"],4),
    "resilient_converter":_profile(["2D6",5,6,3,3,1,6,1,12,4,6,12],
        {"impact_item":_contact("user",1,2,["contact"]),"unarmed":UNARMED},
        ["m.random_contact_move","m.replacement_injury","m.replacement_recovery","m.end_conversion"]),
    "evasive_contact":_profile([6,4,None,3,3,1,3,1,10,8,10,9],
        {"fixed_contact":_contact(3,0,1,["contact","outside_arc_strength"])},["m.small_external_target"],4,True),
    "armoured_contact":_profile([4,3,None,4,4,2,6,2,8,6,7,11],
        {"contact_item":_contact("user",-1,1,["contact","six_wound_damage"])},[],5),
    "linked_guardian":_profile([5,3,None,3,3,2,6,2,8,6,7,11],
        {"contact_item":_contact("user",-2,1,["unarmed_reactions_on_six","contact"])},
        ["m.small_external_target","m.guardian_block","m.skill_contact_crowd"]),
}
EDITORIAL={
    "flying_casualty_modifier":_profile([8,3,None,2,2,1,4,1,10,8,10,9],{"unarmed":UNARMED},
        ["m.small_external_target","m.editorial_free_flight","m.editorial_casualty_supplement"]),
    "climbing_reserve_bypass":_profile([5,3,None,1,3,1,4,1,10,8,10,9],{"contact_item":BYPASS},
        ["m.small_external_target","m.editorial_climber"]),
    "fast_climber":_profile([8,4,6,4,3,1,2,1,9,6,6,12],{"contact_item":BYPASS},
        ["m.editorial_climber","m.editorial_charge_check","m.straight_transit"],6),
    "binding_climber":_profile([4,4,6,3,3,1,2,1,9,6,6,12],{"ranged_item":BINDING},
        ["m.editorial_climber","m.editorial_charge_check","m.straight_transit"],6),
    "attaching_flier":_profile([8,5,None,1,2,1,3,1,10,8,10,9],{"unarmed":UNARMED},
        ["m.small_external_target","m.editorial_free_flight","m.editorial_adhesion","m.editorial_detach",
         "m.editorial_pre_attachment","m.editorial_attachment_injury"]),
}


def ordinary_profile(*, profile):
    return deepcopy(ORDINARY[profile])


def editorial_profile(*, profile):
    return deepcopy(EDITORIAL[profile])


def small_target(*, event, nimble_profile=False, save_die=None, penetration=0, other_save_modifier=0):
    if event=="ranged_hit":
        return {"hit_modifier":-1}
    if event=="stray_hit":
        return {"eligible_recipient":False}
    if event!="save":
        raise ValueError("Unknown small-target event")
    if not _flag(nimble_profile):
        return {"intrinsic_save":False}
    if type(penetration) is not int or type(other_save_modifier) is not int:
        raise ValueError("Use signed integer modifiers")
    if save_die is None:
        return {"request":"d6","threshold":4,"applied_penetration":0}
    face=d6(save_die)
    return {"intrinsic_save":True,"saved":face!=1 and face+other_save_modifier>=4,"applied_penetration":0}


def move_resilient(*, move_action, move_dice=None, reaches_enemy_contact=False):
    if not _flag(move_action):
        return {"activation_action_limit":1}
    if move_dice is None:
        return {"activation_action_limit":1,"request":"two_d6"}
    if len(move_dice)!=2:
        raise ValueError("Supply two movement dice")
    contact=_flag(reaches_enemy_contact)
    return {"activation_action_limit":1,"movement_inches":sum(d6(f) for f in move_dice),
            "counts_as_charge":contact,"immediate_attack":contact}


def resilient_injury(*, event, incapacitated=False, injury_dice=None):
    if event=="suppression":
        return {"suppressed":False}
    if event=="composure":
        return {"auto_pass":True}
    if event=="burning":
        return {"auto_panic":False,"may_attempt_extinguish":False}
    if event=="finishing_action":
        return {"removed":_flag(incapacitated)}
    if event!="injury_roll" or not injury_dice:
        raise ValueError("Supply an injury event and its faces")
    faces=[d6(f) for f in injury_dice]
    return {"removed":False,"incapacitated":_flag(incapacitated) or 6 in faces,
            "minor_injuries_added":0}


def special_target_damage(*, target_kind, feature_damage_d3=None, reserve_before=None, injury_die=None):
    if target_kind=="qualifying_vegetation":
        return {"feature_damage":_d3(feature_damage_d3),"destruction_marker_conversion":"unspecified"}
    if target_kind=="resilient_converter":
        reserve=max(0,_count(reserve_before)-1)
        face=None if injury_die is None else d6(injury_die)
        return {"reserve_after":reserve,"casualty_override":face==6,
                "injury_face_supplied":face is not None}
    return {"special_target_effect":False}


def resilient_recovery(*, incapacitated, recovery_step):
    stands=_flag(incapacitated) and _flag(recovery_step)
    return {"stands_up":stands,"additional_recovery_step_actions":0}


def convert(*, event, enemy_removed_by_profile=False, original_became_replacement=False):
    if event=="final_phase":
        return {"replace_removed_enemy_with":"resilient_converter" if _flag(enemy_removed_by_profile) else None}
    if event=="battle_end":
        return {"original_enters_campaign_absence":_flag(original_became_replacement),
                "additional_conversion_effects":False}
    raise ValueError("Use the final phase or battle end")


def guardian(*, linked_to_bystander, guarding_own_owner, guardian_posture, distance_to_owner):
    if guardian_posture not in ("t.upright_free","t.upright_engaged","t.suppressed","t.incapacitated"):
        raise ValueError("Provide the guardian's posture")
    blocked=(_flag(linked_to_bystander) and _flag(guarding_own_owner)
             and guardian_posture in ("t.upright_free","t.upright_engaged") and _distance(distance_to_owner)<=3)
    return {"opponent_finishing_action_blocked":blocked}


def climb(*, vertical_inches):
    return {"movement_cost_for_vertical":_distance(vertical_inches),"rate":"ladder"}


def flight(*, event, crosses_wall=False, crosses_impassable=False, ends_over_obstacle=False,
           ends_over_unit=False):
    if event=="contact_hit":
        return {"opposing_contact_hit_modifier":-2}
    if event=="fall":
        return {"can_fall":False}
    if event!="move":
        raise ValueError("Unknown flight event")
    blocked=any(_flag(v) for v in (crosses_wall,crosses_impassable,ends_over_obstacle,ends_over_unit))
    return {"route_permitted":not blocked,"level_change_restricted":False,"traversable_terrain_surcharge":0}


def casualty_supplement(*, removed_by_profile, gate_die=None, outcome_die=None):
    if not _flag(removed_by_profile):
        return {"supplement_applies":False}
    if gate_die is None:
        return {"ordinary_lasting_roll":True,"request":"supplement_gate_d6"}
    if d6(gate_die)>3:
        return {"ordinary_lasting_roll":True,"additional_effect":"none"}
    if outcome_die is None:
        return {"ordinary_lasting_roll":True,"request":"supplement_table_d6"}
    face=d6(outcome_die)
    if face==1:
        return {"ordinary_lasting_roll":True,"additional_effect":"none"}
    if face<=3:
        return {"ordinary_lasting_roll":True,"additional_effect":"campaign_absence"}
    return {"ordinary_lasting_roll":True,"additional_effect":"permanent_removal",
            "destroyed_inventory":["weapons","armour","equipment"]}


def charge_check(*, targets_bearer, resolve_rating=None, dice=None, roll_modifier=0):
    if not _flag(targets_bearer):
        return {"test_due":False}
    if dice is None:
        return {"request":"two_d6_before_move"}
    passed=characteristic("t.resolve",resolve_rating,dice,roll_modifier=roll_modifier)["passed"]
    return {"test_due":True,"passed":passed,"charge_action_ends":not passed,"can_move":passed}


def attach(*, occupied, die=None, attacker_reflex=None, target_reflex=None, reflex_source=None):
    if _flag(occupied):
        return {"permitted":False,"reason":"target_already_attached"}
    if die is None:
        return {"request":"attachment_d6"}
    face=d6(die)
    if face==1:
        success=True
    else:
        if reflex_source not in (None,"attacker","target"):
            raise ValueError("Unknown reflex source")
        if reflex_source is None:
            if attacker_reflex is None or target_reflex is None:
                return {"request":"reflex_values_or_reading"}
            attacker_result=face<_count(attacker_reflex)
            target_result=face<_count(target_reflex)
            if attacker_result!=target_result:
                return {"unresolved":"reflex_owner","using_attacker":attacker_result,"using_target":target_result}
            success=attacker_result
        else:
            success=face<_count(attacker_reflex if reflex_source=="attacker" else target_reflex)
    if not success:
        return {"permitted":True,"attached":False}
    return {"permitted":True,"attached":True,"victim_prone":True,"may_move":False,"may_shoot":False,
            "counts_as_incapacitated_in_contact":True}


def detach(*, event, strength=None, dice=None, assistants=None, current_reserve=None):
    if event=="reserve_after_damage_from_attacher":
        return {"automatic_casualty":_count(current_reserve)==0}
    if event not in ("victim_activation","attacher_activation","recovery"):
        raise ValueError("Unknown attachment event")
    allies=[] if assistants is None else assistants
    effective=_count(strength)
    _unit_ids([a["id"] for a in allies])
    for ally in allies:
        if _flag(ally["friendly"]) and _flag(ally["in_base_contact"]):
            effective+=_count(ally["strength"])
    if dice is None:
        return {"request":"two_d6","effective_strength":effective}
    if len(dice)!=2:
        raise ValueError("Supply two removal dice")
    total=sum(d6(f) for f in dice)
    success=total<=effective
    hit=None if success or event=="recovery" else {"strength":4,"ordinary_armour_allowed":False,"damage":"unspecified"}
    return {"total":total,"effective_strength":effective,"detached":success,
            "remove_attaching_unit":success,"hit_to_victim":hit}


def pre_attachment(*, attached, event):
    if event not in ("contact_attack_before_attachment","withdraw"):
        raise ValueError("Unknown encounter action")
    eligible=not _flag(attached)
    return {"eligible":eligible,"attacher_may_react_unarmed":eligible and event=="withdraw"}


def attachment_injury(*, result, already_has_charge_deterrence=False, caused_by_attack_action=False):
    if type(result) is not int or not 1<=result//10<=6 or not 1<=result%10<=6:
        raise ValueError("Supply a valid ordered D66 result")
    if result==36:
        return {"unresolved":"no_printed_entry_for_36","normal_table_replaced":True}
    if result<=16:
        return {"campaign_absence":True,"gain_charge_deterrence":not _flag(already_has_charge_deterrence),
                "enhanced_existing_deterrence":already_has_charge_deterrence}
    if result<=26:
        return {"campaign_absence":True,"permanent_rating_improvements":{"t.composure":1,"t.command":1}}
    if result<=35:
        code=31
    elif result<=46:
        code=52
    elif result<=53:
        code=51
    elif result<=56:
        code=56
    else:
        code=66
    return {"normal_table_replaced":True,"equivalent_standard_outcome":persistent_table(code,caused_by_attack_action)}


def scar_check(*, resolve_rating, dice, roll_modifier=0):
    if len(dice)!=3:
        raise ValueError("Use three D6 for the enhanced deterrence check")
    faces=sorted(d6(f) for f in dice)
    outcome=characteristic("t.resolve",resolve_rating,faces[:2],roll_modifier=roll_modifier)
    return {"discarded":faces[-1],"total":outcome["total"],"passed":outcome["passed"],
            "opposing_activation_ends":not outcome["passed"]}


def deferred_deploy(*, event, initially_deployable=True, elect_defer=False, roll_pairs=None,
                    deferred_orders=None, visible_to_enemy=False, nearest_enemy=None):
    if event=="reserve":
        return {"set_aside":_flag(initially_deployable) and _flag(elect_defer)}
    if event=="place":
        clear=nearest_enemy is None or _distance(nearest_enemy)>6
        return {"position_permitted":not _flag(visible_to_enemy) and clear}
    if event!="order" or len(deferred_orders)!=2:
        raise ValueError("Provide each participant’s chosen order for deferred units")
    groups=[_unit_ids(group) for group in deferred_orders]
    if not all(groups):
        first=int(bool(groups[1]))
    else:
        for pair in roll_pairs or []:
            if len(pair)!=2:
                raise ValueError("A roll-off pair requires two faces")
            a,b=map(d6,pair)
            if a!=b:
                first=int(b>a)
                break
        else:
            return {"request":"rolloff_pair"}
    order=[group[k] for k in range(max(map(len,groups))) for group in (groups[first],groups[1-first]) if k<len(group)]
    return {"before_round_one_order":order}


def exposed_penalty(*, upright_free, cover, long_range):
    if cover not in ("open","partial","full"):
        raise ValueError("Unknown cover grade")
    applies=_flag(upright_free) and cover=="open"
    return {"hit_modifier":(-2 if _flag(long_range) else -1) if applies else 0}


def crowd(*, event, ordinary_interference=0, other_modifiers=0, otherwise_eligible_to_assist=False):
    if event=="attack":
        if type(ordinary_interference) is not int or type(other_modifiers) is not int:
            raise ValueError("Provide the interference penalty and the other hit modifiers")
        return {"interference_modifier":0,"other_modifiers":other_modifiers}
    if event=="assist":
        return {"assist_modifier":int(_flag(otherwise_eligible_to_assist))}
    raise ValueError("Choose attack or assist")


def straight_transit(*, upright_free, has_device, slots, segment_inches, straight, crosses_terrain):
    allowed=(_flag(upright_free) and _flag(has_device) and _count(slots)>=2 and _distance(segment_inches)<=12
             and _flag(straight) and not _flag(crosses_terrain))
    return {"permitted":allowed,"slots_spent":2 if allowed else 0}


def rear_strength(*, base_strength, outside_target_arc, matching_skill=False):
    bonus=(2 if _flag(matching_skill) else 1) if _flag(outside_target_arc) else 0
    return {"strength":_count(base_strength)+bonus}


def six_damage(*, base_damage, natural_wound_die):
    return {"damage":_count(base_damage)+int(d6(natural_wound_die)==6)}


def reaction_item(*, natural_hit_die, matching_skill=False):
    return {"unarmed_reactions_for_this_combat":d6(natural_hit_die)>=(5 if _flag(matching_skill) else 6)}


def bypass_injury(*, resistance, face, reserve_before, save_permitted=True, save_succeeded=None,
                  inorganic_target=False, apply_editorial_inorganic_ruling=False, weapon_strength=None):
    if _flag(inorganic_target) and _flag(apply_editorial_inorganic_ruling):
        if weapon_strength is None:
            return {"unresolved":"ordinary_wound_check_has_no_profile_strength"}
        return {"use_ordinary_wound_check":True,"weapon_strength":_count(weapon_strength)}
    qualifying=d6(face)>=_count(resistance) or face==6
    reserve=_count(reserve_before)
    if qualifying and _flag(save_permitted) and save_succeeded is None:
        return {"request":"permitted_protection_check","reserve":reserve}
    stopped=qualifying and save_permitted and _flag(save_succeeded)
    return {"roll_injury":qualifying and not stopped,"reserve":reserve}


RULES={
    "m.skill_deferred_deployment":deferred_deploy,"m.skill_open_target_penalty":exposed_penalty,
    "m.skill_contact_crowd":crowd,"m.straight_transit":straight_transit,"m.property_rear_strength":rear_strength,
    "m.profile_six_wound_damage":six_damage,"m.reaction_equipment_trait":reaction_item,
    "m.profile_reserve_bypassing_injury":bypass_injury,
    "m.minor_ordinary_profile":ordinary_profile,"m.minor_editorial_profile":editorial_profile,
    "m.small_external_target":small_target,"m.random_contact_move":move_resilient,
    "m.replacement_injury":resilient_injury,"m.property_special_target_damage":special_target_damage,
    "m.replacement_recovery":resilient_recovery,"m.end_conversion":convert,"m.guardian_block":guardian,
    "m.editorial_climber":climb,"m.editorial_free_flight":flight,
    "m.editorial_casualty_supplement":casualty_supplement,"m.editorial_charge_check":charge_check,
    "m.editorial_adhesion":attach,"m.editorial_detach":detach,"m.editorial_pre_attachment":pre_attachment,
    "m.editorial_attachment_injury":attachment_injury,"m.editorial_scar_check":scar_check,
}
