"""Major optional game units, pp413–416. All distances are board inches."""
import json
from copy import deepcopy
from pathlib import Path

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .founding_tables import ordinary_role
from .n363 import RATINGS, behaviour as ordinary_pursuit
from .rounds import d6
from .scenarios import _d3


def _ratings(values):
    return {"t."+k:v for k,v in zip(RATINGS,values)}


def _grade(value):
    if type(value) is not int or value not in (1,2,3):
        raise ValueError("Select grade one, two or three")
    return value


def _weapon(reach, power, penetration, damage, supply, traits):
    return dict(reach=reach, strength=power, penetration=penetration, damage=damage,
                supply_target=supply, accuracy_modifier=0, traits=traits)


ITEMS = {
    "direct_injury":_weapon("contact",None,-2,None,None,["m.profile_reserve_bypassing_injury"]),
    "critical_damage":_weapon("contact","bearer_plus_1",-1,1,None,["m.profile_six_wound_damage"]),
    "extended_reaction":_weapon(["contact",3],"bearer",-1,1,None,["m.property_entangle_response","m.profile_extended_contact"]),
    "extended_double_damage":_weapon(["contact",1],"bearer_plus_1",0,2,None,["m.profile_extended_contact"]),
    "binding_template":_weapon("taper",2,0,None,2,["m.area_taper_place","m.binding_hit","m.profile_silent_attack"]),
}
GEAR = {"injury_buffer":"m.injury_buffer","primary_save":"save_5_plus",
        "low_light_optics":"m.equipment_low_light_goggles","breathing_protection":"m.equipment_breathing_protection"}
GROUPS=("mobility","physical","contact","resolve")
BUILDS=(
    ([6,3,6,2,3,3,4,2,5,6,7,10], [5,5,6,3,4,2,3,3,7,7,7,10], [3,4,6,3,3,2,5,2,5,5,5,4]),
    ([6,3,6,3,3,4,4,3,6,4,7,10], [5,4,6,3,4,3,3,3,7,5,7,10], [3,4,6,4,3,3,4,3,5,4,5,4]),
    ([7,3,6,4,5,5,4,3,6,3,6,10], [6,4,6,4,5,4,3,4,7,4,6,10], [5,4,6,5,5,4,4,3,5,3,5,10]),
)
CASTERS=([5,4,4,3,3,3,4,2,5,5,6,9], [5,3,4,4,4,4,3,3,5,4,5,9], [6,2,3,5,5,5,3,4,5,3,4,9])
PERSISTENT_SKILLS = ["m.skill_charge_contact_bonus","m.skill_reduce_fall_distance","m.skill_keep_fall_posture",
                     "m.skill_avoid_wound","m.skill_waive_suppression","m.ability_user_profile_status","m.skill_repeat_contact"]
POWERS=("m.major_displace","m.ability_add_burning_trait","m.ability_nearby_action_cap","m.ability_force_supply_check",
        "m.ability_induce_panic","m.ability_improve_mobility")
FIXED = {
 "armoured_pair_leader":([6,3,6,6,6,7,4,4,6,2,6,12],3,[],["m.skill_deferred_deployment","m.skill_prepare_recovery"]),
 "adapted_climber":([5,4,6,5,5,4,4,3,5,3,5,10],4,["binding_template","direct_injury","critical_damage"],
                    ["m.editorial_climber","m.skill_waive_suppression","m.straight_transit"]),
 "evasive_striker":([6,4,6,4,5,4,3,4,7,4,6,10],None,[],
                    ["m.skill_avoid_wound","m.skill_open_target_penalty","m.skill_waive_suppression","m.skill_repeat_contact",
                     "m.injury_buffer","m.equipment_low_light_goggles"]),
 "suppression_immune":([3,5,6,7,6,8,4,4,9,2,6,12],5,[],["m.external_hunter","m.hunt_profile"]),
}


def fixed(*, kind, include_optional_pair=True):
    if kind not in FIXED:
        raise ValueError("Unknown fixed build")
    stats, protection, items, effects = FIXED[kind]
    attacks=[deepcopy(ITEMS[k]) for k in items]
    out=dict(ratings=_ratings(stats),save_target=protection,attacks=attacks,effects=list(effects))
    if kind=="armoured_pair_leader":
        attacks.append(_weapon("contact","bearer",-3,2,None,[]))
        out.update(companions=2,companion_profile={"rule":"m.hunt_profile","variant":"companion"},gate="shoot_or_charge")
    elif kind=="adapted_climber":
        out.update(gate="shoot_or_charge",editorial_alternative=True)
    elif kind=="evasive_striker" and _flag(include_optional_pair):
        attacks.extend(deepcopy(ITEMS[k]) for k in ["direct_injury","critical_damage"])
    elif kind=="suppression_immune":
        attacks.append(_weapon("contact",7,-3,2,None,[]))
        out.update(gate="charge",immune=["suppression","finishing_action"])
    return out


def hunter(*, start_final_phase, moderator_controls, contact_units, unit_distances,
           no_enemy_visible, enemy_distances, selected_nearest=None, can_charge=None):
    if not _flag(start_final_phase): return {"action":"none"}
    if _flag(moderator_controls): return {"action":"moderator_control"}
    if contact_units or not _flag(no_enemy_visible):
        return ordinary_pursuit(start_final_phase=True,contact_units=contact_units,unit_distances=unit_distances,
                                selected_nearest=selected_nearest,can_charge=can_charge)
    return ordinary_pursuit(start_final_phase=True,contact_units=[],unit_distances=enemy_distances,
                            selected_nearest=selected_nearest,can_charge=False)


def gate(*, kind, declared_action, enemy_target, resolve=None, dice=None):
    if kind not in FIXED and kind not in ("caster_1","caster_2","caster_3"):
        raise ValueError("Unknown gate profile")
    extensive = kind in ("armoured_pair_leader","adapted_climber")
    qualifying = ((extensive and declared_action in ("shoot","basic_shoot","charge")) or
                  (kind=="suppression_immune" and declared_action=="charge") or
                  (kind=="caster_3" and declared_action in ("basic_fight","basic_shoot")))
    if not (_flag(enemy_target) and qualifying):
        if dice is not None: raise ValueError("No gate applies")
        return {"tested":False,"action_proceeds":True}
    required=2 if kind=="caster_3" else 3
    if not isinstance(dice,list) or len(dice)!=required: raise ValueError("Supply gate dice")
    kept=sorted(d6(v) for v in dice)[:2]
    passed=characteristic("t.resolve",resolve,kept)["passed"]
    return {"tested":True,"kept":kept,"action_proceeds":passed,"end_action_immediately":not passed}


RANDOM_KEYS=("contact_accuracy","strength","resistance","reserve_points","reflex","attack_count")
RANDOM_ROWS=([5,3,4,1,5,1],[4,4,5,2,4,2],[3,5,6,3,3,3])


def rolled_profile(*, rating_dice):
    if len(rating_dice)!=6: raise ValueError("One independent D6 is required per variable rating")
    stats=_ratings([None]*12)
    for col,raw in enumerate(rating_dice):
        die=d6(raw)
        stats["t."+RANDOM_KEYS[col]]=RANDOM_ROWS[0 if die==1 else 2 if die==6 else 1][col]
    return {"ratings":stats,"movement":"d6_each_move_or_charge","only_unarmed":True}


def restricted_action(*, action, movement_d6=None, extra_charge_d3=None):
    if action not in ("move","charge","fight","finish"):
        return {"permitted":False}
    result={"permitted":True}
    if action in ("move","charge"):
        result["movement_inches"]=d6(movement_d6)+(_d3(extra_charge_d3) if action=="charge" else 0)
    return result


def restricted_check(*, rating):
    if rating in ("composure","resolve"): return {"automatic":True,"passed":True}
    if rating in ("command","reasoning"): return {"automatic":True,"passed":False}
    return {"automatic":False}


def restricted_condition(*, event):
    if event in ("suppression","panic","unstable","minor_injury_face","incapacitating_face"):
        return {"applied":False}
    if event=="casualty":
        return {"applied":True,"persistent_injury_rolls":0,"automatic_restraint_at_wrap":True}
    return {"use_ordinary_rule":True}


def restraint(*, removed, nominee_dice, roster="roster_125", nominees=None, agreed_handler_roles=None):
    if not isinstance(nominee_dice,dict) or len(nominee_dice)>3:
        raise ValueError("Nominate at most three eligible handlers")
    if _flag(removed):
        if nominee_dice: raise ValueError("Removal grants automatic restraint")
        return {"restrained":True,"remove_from_roster":False,"injury_rolls_for":[]}
    if roster != "roster_125" and agreed_handler_roles is None:
        return {"request": "handler_rank_ruling", "roster": roster}
    if nominees is not None:
        handler_roles = ({"line member"} if roster == "roster_125" else
                         {ordinary_role(role) for role in _unit_ids(agreed_handler_roles)})
        for unit in nominee_dice:
            member = nominees[unit]
            role = ordinary_role(member["role"])
            if role not in handler_roles or _flag(member["casualty"]) or _flag(member["severely_incapacitated"]):
                return {"permitted": False, "ineligible_handler": unit}
    faces={uid:d6(v) for uid,v in nominee_dice.items()}
    held=any(v>=4 for v in faces.values())
    return {"restrained":held,"remove_from_roster":not held,"injury_rolls_for":[uid for uid,v in faces.items() if v==1]}


def caster(*, grade):
    g=_grade(grade)
    return {"ratings":_ratings(CASTERS[g-1]),"attack":_weapon("contact","bearer",-2,2,None,
            ["m.property_unstable_on_hit","m.profile_six_wound_damage"]),"skills":list(PERSISTENT_SKILLS),
            "ability_user_status":"unlicensed","equipment":["m.injury_buffer","m.equipment_low_light_goggles",
            "m.equipment_breathing_protection"],"incoming_basic_gate":g==3}


def powers(*, grade, ability_dice):
    g=_grade(grade)
    if len(ability_dice)!=g: raise ValueError("Roll once per extra ability slot")
    extra=[POWERS[d6(v)-1] for v in ability_dice]
    return {"save_target":7-g,"ignore_penetration":True,"common":["m.ability_ignore_elevation","m.major_template_cast"],
            "rolled_extra":extra,"duplicate_unspecified":len(set(extra)) != len(extra)}


def variable_actions(*, use_random, face=None):
    if not _flag(use_random) and face is not None: raise ValueError("Only the optional allowance rolls")
    return {"action_slots":_d3(face) if use_random else 2}


def displace(*, target_kind, visible, distance_inches, hit=None, distance_d3=None):
    if target_kind not in ("enemy","obstacle"): return {"eligible":False}
    if not (_flag(visible) and _distance(distance_inches)<=12): return {"eligible":False}
    if hit is None: return {"eligible":True,"request":"ranged_hit"}
    if not _flag(hit): return {"eligible":True,"moved_inches":0}
    return {"eligible":True,"moved_inches":_d3(distance_d3),"direction":"chosen"}


def template_cast(*, successful_cast):
    if not _flag(successful_cast): return {"immediate_attack":False}
    return {"immediate_attack":True,"profile":_weapon("taper",2,-2,1,None,["m.burn_condition_apply","m.area_taper_place"])}


def custom(*, grade, base_row, item_ids, gear_ids, skill_slots):
    g, row=_grade(grade),_grade(base_row)
    items,gear,skills=map(_unit_ids,(item_ids,gear_ids,skill_slots))
    source=Path(__file__).resolve().parents[1]/"skill-sets.json"
    catalog=json.loads(source.read_text())["groups"]
    allowed={slot["id"]:slot["refs"] for group in GROUPS for slot in catalog[group]}
    caps=[g,g,g+1]
    if (any(n>cap for n,cap in zip(map(len,(items,gear,skills)),caps)) or not set(items)<=ITEMS.keys()
            or not set(gear)<=GEAR.keys() or not set(skills)<=allowed.keys()):
        return {"legal":False,"slot_limits":caps}
    return {"legal":True,"slot_limits":caps,"ratings":_ratings(BUILDS[g-1][row-1]),
            "attacks":{key:deepcopy(ITEMS[key]) for key in items},
            "equipment":{key:GEAR[key] for key in gear},"skills":{key:list(allowed[key]) for key in skills}}


RULES={
 "m.major_fixed_profile":fixed,"m.external_hunter":hunter,"m.external_resolve_gate":gate,
 "m.major_rolled_profile":rolled_profile,"m.major_restricted_action":restricted_action,"m.major_check_override":restricted_check,
 "m.major_condition_override":restricted_condition,"m.major_wrap_restraint":restraint,"m.major_caster_profile":caster,
 "m.external_profile_grade":powers,"m.external_variable_budget":variable_actions,"m.major_displace":displace,
 "m.major_template_cast":template_cast,"m.external_build_slots":custom,
}
