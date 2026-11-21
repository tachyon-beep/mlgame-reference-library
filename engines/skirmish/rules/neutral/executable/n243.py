"""Support and combat auxiliary profiles. All costs are game currency.

Equipment choices are made at recruitment. Each option removes or adds the named
items; repeated entries represent separate copies. Attribute targets use their
printed numbers. The ranges and impact values below are tabletop measurements.
"""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import _records
from .enterprise_cycle import hire
from .n143 import critical_care
from .progression import alternate_support_limit
from .rounds import d6

STATS = ("movement", "contact_accuracy", "ranged_accuracy", "strength", "resistance", "reserve_points",
         "reflex", "attacks", "command", "composure", "resolve", "reasoning")
GROUPS = ("mobility","physical","contact","concealment","resolve","command","ranged","logistics")
PROFILES = {}


def _opt(price, give, take=None, attack_delta=0, exclusion=None):
    return dict(price=price, add=give, remove=take, attacks_delta=attack_delta, exclusion=exclusion)


def _row(key, page, label, cost, cap, attrs, gear, rules, *, options=None, shared=None, category=None,
         restricted=False, primary=(), secondary=(), heavy=False):
    PROFILES[key]=dict(label=label,page=page,price=cost,cap=cap,attributes=dict(zip(STATS,attrs,strict=True)),
        starting_equipment=gear.split(),options=options or {},shared_cap=shared or key,template=category,
        restricted_class=restricted,kind="combat_auxiliary" if heavy else "support",rule_refs=rules.split(),
        skill_access={g:"primary" if g in primary else "secondary" if g in secondary else "unavailable" for g in GROUPS} if heavy else {})


def _swap(base, replacement, cost=0, group=None):
    return _opt(cost,replacement,base,exclusion=group)


sidearm={"solid_sidearm":_swap("light_sidearm","light_slug_sidearm")}
sidearm_blade={**sidearm,"axe":_swap("fighting_blade","axe")}
_row("holding_recruiter",244,"Holding recruitment adviser",30,1,[5,4,4,3,3,1,4,1,6,7,7,8],"light_sidearm",
     "m.skill_composure_rescue m.support_public_claim m.support_holding_recruit",options=sidearm)
_row("maintenance",244,"Supply maintenance member",50,3,[5,4,3,3,3,1,5,1,9,7,6,7],"bolt_rifle energized_hammer mesh_protection",
     "m.skill_supply_retry_nearby m.support_supply_rerolls",options={"scatter":_swap("bolt_rifle","close_scatter_kit"),"blade":_swap("energized_hammer","energized_sword")})
_row("field_maintenance",244,"Deployable supply maintenance member",100,None,[3,4,3,3,4,1,5,1,9,7,6,7],"scattergun_kit club thrown_fragment thrown_penetrator respirator light_rigid_armour",
     "m.support_supply_rerolls m.support_field_service",shared="maintenance")
_row("casualty_broker",245,"Casualty resource broker",20,1,[4,4,4,3,3,1,4,1,8,6,7,8],"motor_axe",
     "m.skill_charge_gate m.support_casualty_yield",restricted=True)
_row("container_guide",245,"Container search guide",20,1,[5,5,5,3,3,1,3,1,10,9,7,8],"light_sidearm fighting_blade",
     "m.skill_short_target_only m.support_container_retry",options=sidearm_blade)
_row("agreement_adviser",245,"Partnership adviser",50,1,[5,4,4,3,3,1,4,1,7,5,8,7],"bolt_sidearm mesh_protection",
     "m.skill_available_member_income m.support_agreement_advice")
_row("observer",245,"Deployment observer",20,1,[5,5,4,2,3,1,3,1,9,7,5,7],"light_sidearm fighting_blade",
     "m.skill_open_target_penalty m.support_observation",options=sidearm_blade)
_row("item_modifier",246,"Temporary item modifier",40,1,[5,5,4,3,3,1,4,1,9,7,7,5],"mesh_protection gravity_projector",
     "m.skill_supply_retry_nearby m.support_modify_weapon",options={"plasma":_swap("gravity_projector","plasma_rifle")},restricted=True)
_row("scenario_adviser",246,"Scenario selection adviser",30,2,[5,4,5,3,3,1,4,1,7,6,9,9],"fighting_blade",
     "m.skill_short_target_only m.support_scenario_shift")
_row("trainee_recruiter",246,"Trainee recruitment adviser",30,1,[5,4,4,3,3,1,4,1,6,7,7,8],"light_sidearm",
     "m.skill_composure_rescue m.support_public_claim m.support_trainee_recruit",options=sidearm)
_row("intermediary",247,"Restricted market intermediary",25,1,[5,5,5,3,3,1,4,1,7,8,7,6],"light_slug_sidearm",
     "m.skill_open_target_penalty m.support_intermediary_access",options={"light_sidearm":_swap("light_slug_sidearm","light_sidearm")},restricted=True)
_row("clinical",247,"Medical support member",50,2,[5,5,5,2,3,1,4,1,9,8,7,5],"light_sidearm medical_kit",
     "m.skill_assist_retry_removal m.support_clinic",options=sidearm)
_row("resale",247,"Secondary-market resale member",40,1,[4,5,4,3,3,1,5,1,7,8,8,6],"scattergun_kit",
     "m.skill_rare_visit_bonus m.skill_single_purchase_discount m.skill_salvage_result_adjustment m.support_resale_service m.support_secondary_duty",restricted=True)
_row("provisioner",247,"Recovery provisioner",20,1,[4,4,4,2,3,1,3,1,9,9,5,7],"fighting_blade","m.support_early_recovery")

_row("mobile_platform",248,"Mobile heavy-item platform",240,1,[4,4,4,5,4,4,4,2,9,8,9,8],"heavy_club heavy_automatic",
     "m.auxiliary_mental_retry m.auxiliary_mobile_fire m.auxiliary_repeat_supply_dice",heavy=True,category="roster_097",
     primary=("physical","logistics"),secondary=("contact","concealment"),
     options={"extended_contact":_swap("heavy_club","reach_pole"),"double_feed":_swap("heavy_automatic","paired_heavy_automatic",40,"main"),
              "flame":_swap("heavy_automatic","heavy_flame",70,"main"),"protection":_opt(10,"fragment_armour")})
_row("flying_user",249,"Flying ability user",190,None,[6,6,6,3,4,4,3,1,5,5,4,6],"",
     "m.ability_user_profile_status m.ability_user_bounty m.ability_user_sale m.ability_area_panic m.ability_resolve_impact m.ability_radial_push m.auxiliary_flight",
     heavy=True,category="roster_099",primary=("logistics",),secondary=("mobility","concealment"),options={"field":_opt(50,"displacement_field")})
_row("restorative",249,"Restorative combat auxiliary",220,1,[6,4,4,4,5,3,3,3,8,7,7,8],"circular_breath standard_claws",
     "m.auxiliary_regeneration m.skill_contact_nominated_die",heavy=True,category="roster_101",primary=("resolve",),secondary=("mobility","contact"),
     options={"template":_swap("circular_breath","gas_breath",80),"claws":_swap("standard_claws","improved_claws",30),"protection":_opt(10,"fragment_armour")})
_row("variable_attacks",250,"Variable-attack contact auxiliary",210,1,[4,3,6,6,5,3,5,3,7,6,8,10],"displacing_fist displacing_fist",
     "m.auxiliary_variable_attacks m.skill_long_followup",heavy=True,category="roster_103",primary=("physical",),secondary=("contact","resolve"),
     options={"extended_contact":_opt(70,"extended_fists"),"plate":_opt(10,"frontal_plate"),"booster":_opt(20,"physical_booster")})
_row("self_repair",250,"Self-repairing combat auxiliary",220,1,[5,4,4,5,5,3,5,2,8,4,8,8],"powered_crushing_claw burst_cannon",
     "m.skill_waive_suppression m.skill_charge_gate m.auxiliary_instability m.auxiliary_repair",heavy=True,primary=("physical",),secondary=("contact",))
_row("contact_assistant",251,"Contact-assisting combat auxiliary",210,2,[5,4,5,5,5,3,4,2,7,6,8,9],"boosted_fist boosted_fist",
     "m.skill_contact_impact m.auxiliary_contact_assistance",heavy=True,primary=("physical",),secondary=("contact","resolve"),
     options={"burning_contact":_swap("boosted_fist","burning_contact",70),"plate":_opt(15,"frontal_plate")})
_row("excavator",252,"Convertible excavation auxiliary",215,2,[4,3,5,5,5,3,5,2,8,6,8,9],"dual_claw dual_claw light_rigid_armour",
     "m.skill_deferred_deployment m.auxiliary_disable_limiter m.auxiliary_work_income m.auxiliary_captive_transfer",heavy=True,
     primary=("resolve",),secondary=("physical","contact"),options={"gravity":_swap("dual_claw","dual_gravity",70)})
_row("cargo_platform",253,"Cargo-mounted ranged platform",230,1,[4,5,4,5,5,3,5,2,7,5,9,8],"heavy_tether light_rigid_armour",
     "m.auxiliary_mobile_fire m.auxiliary_feed_retry",heavy=True,category="roster_105",primary=("ranged",),secondary=("physical","contact"),
     options={"bolt":_swap("heavy_tether","heavy_bolt",50,"main"),"flame":_swap("heavy_tether","heavy_flame",85,"main"),
              "automatic":_swap("heavy_tether","heavy_automatic",20,"main"),"armour":_swap("light_rigid_armour","heavy_rigid_armour",20),"optic":_opt(25,"stationary_optic")})
_row("multiple_array",254,"Multiple-item ranged platform",240,1,[5,4,4,5,4,3,4,4,5,5,8,6],"paired_light_carbine reach_arm reach_arm reach_arm reach_arm light_rigid_armour",
     "m.auxiliary_repeat_supply_dice m.auxiliary_trait_immunity m.auxiliary_repeat_shot",heavy=True,category="roster_107",primary=("ranged",),secondary=("physical","resolve"),
     options={"radiation":_opt(60,"radiation_projector","reach_arm",-1),"plasma":_opt(60,"plasma_rifle","reach_arm",-1),
              "armour":_swap("light_rigid_armour","heavy_rigid_armour",20)})

# Attribute columns used by the dedicated local attack tables.
def _atk(short,long,short_hit,long_hit,strength,penetration,damage,supply,properties):
    return dict(short_range_inches=short,long_range_inches=long,short_hit_modifier=short_hit,long_hit_modifier=long_hit,
                strength=strength,penetration=penetration,damage=damage,ammo_target=supply,properties=properties.split())


E="engagement"; T="template"
def _user(delta=0): return {"user_modifier":delta}
ATTACKS={
    "heavy_club":_atk(None,E,0,0,_user(),0,2,None,"contact"),
    "reach_pole":_atk(E,2,0,0,_user(1),0,1,None,"contact cumbersome extended_contact"),
    "heavy_automatic":_atk(20,40,0,-1,4,-1,1,4,"burst_2 cumbersome"),
    "paired_heavy_automatic":_atk(20,40,0,-1,4,-1,2,4,"burst_3 cumbersome"),
    "heavy_flame":_atk(None,T,0,0,5,-2,1,5,"burning template cumbersome"),
    "circular_breath":_atk(6,12,1,0,3,-1,1,None,"area_3"),
    "gas_breath":_atk(None,T,0,0,None,0,None,None,"gas template"),
    "standard_claws":_atk(None,E,0,0,_user(),-1,2,None,"contact injury_escalation"),
    "improved_claws":_atk(None,E,0,0,_user(1),-2,3,None,"contact critical_damage"),
    "displacing_fist":_atk(None,E,0,0,_user(),-1,1,None,"displacement contact"),
    "extended_fists":_atk(E,2,0,0,_user(1),-2,2,None,"displacement contact injury_escalation extended_contact"),
    "powered_crushing_claw":_atk(None,E,0,0,_user(),-1,2,None,"contact powered injury_escalation"),
    "burst_cannon":_atk(12,24,1,0,5,-1,1,6,"burst_2 restricted_stock"),
    "boosted_fist":_atk(None,E,0,0,_user(1),-1,2,None,"contact displacement"),
    "burning_contact":_atk(None,E,0,0,_user(2),-3,3,None,"burning contact"),
    "dual_claw_contact":_atk(None,E,0,0,_user(),-1,2,None,"contact"),
    "dual_claw_ranged":_atk(4,8,0,0,6,-2,2,5,"short_range_removal restricted_stock sidearm"),
    "dual_gravity_contact":_atk(None,E,0,0,_user(),-1,2,None,"contact injury_escalation"),
    "dual_gravity_ranged":_atk(6,12,1,0,"strength_test",-1,2,5,"area_3 strength_area reflex_penalty"),
    "heavy_tether":_atk(6,18,2,0,5,-3,1,5,"pull continue_hit_line restricted_stock"),
    "heavy_bolt":_atk(18,36,1,0,5,-2,2,6,"burst_2 cumbersome"),
    "cargo_contact":_atk(None,E,0,0,_user(),-1,1,None,"displacement contact"),
    "paired_light_carbine":_atk(15,30,1,0,4,0,1,4,"easy_reload burst_3"),
    "radiation_projector":_atk(None,T,0,0,2,-2,1,4,"minor_injury template"),
    "plasma_low":_atk(12,24,2,0,5,-1,2,5,"burst_1 restricted_stock"),
    "plasma_high":_atk(12,24,1,0,7,-2,3,5,"restricted_stock unstable"),
    "reach_arm":_atk(E,3,0,1,_user(),0,1,None,"contact extended_contact"),
}
LOCAL_TABLES={
    "mobile_platform":"heavy_club reach_pole heavy_automatic paired_heavy_automatic heavy_flame",
    "restorative":"circular_breath gas_breath standard_claws improved_claws",
    "variable_attacks":"displacing_fist extended_fists","self_repair":"powered_crushing_claw burst_cannon",
    "contact_assistant":"boosted_fist burning_contact","excavator":"dual_claw_contact dual_claw_ranged dual_gravity_contact dual_gravity_ranged",
    "cargo_platform":"heavy_tether heavy_bolt heavy_flame heavy_automatic cargo_contact",
    "multiple_array":"paired_light_carbine radiation_projector plasma_low plasma_high reach_arm",
}
for name,row in PROFILES.items():
    row["local_attack_profiles"]={key:ATTACKS[key] for key in LOCAL_TABLES.get(name,"").split()}
for record in _records():
    if record["id"].startswith("m.auxiliary_profile_") and "property_rules" in record["parameters"]:
        name = record["id"].removeprefix("m.auxiliary_profile_")
        PROFILES[name]["property_rules"] = record["parameters"]["property_rules"]
PROFILES["self_repair"]["native_save"]=3
PROFILES["flying_user"]["ability_status"]="unlicensed"
PROFILES["flying_user"]["unarmed_contact_only"]=True


def _profile_rule(name):
    def resolve(*, selections=None, attack_lookup=None, include_catalogue=False):
        row=deepcopy(PROFILES[name])
        if attack_lookup is not None:
            if attack_lookup not in row["local_attack_profiles"]:
                raise ValueError("Profile has no such local attack row")
            attack = row["local_attack_profiles"][attack_lookup]
            result = {"attack": attack}
            if _flag(include_catalogue):
                result["property_rules"] = {key: row["property_rules"][key] for key in attack["properties"]}
            return result
        items=row["starting_equipment"].copy()
        stats=row["attributes"].copy()
        total=row["price"]
        occupied=set()
        for option in _unit_ids(selections or []):
            if option not in row["options"]:
                raise ValueError("Unknown recruitment choice")
            op=row["options"][option]
            if op["exclusion"] and op["exclusion"] in occupied:
                return {"permitted":False}
            if op["remove"] is not None:
                if op["remove"] not in items:
                    return {"permitted":False}
                items.remove(op["remove"])
            if op["exclusion"]:
                occupied.add(op["exclusion"])
            total+=op["price"]
            stats["attacks"]+=op["attacks_delta"]
            items.append(op["add"])
        current={"price":total,"items":items,"attributes":stats}
        if _flag(include_catalogue):
            current["profile"]=row
        return current
    return resolve


def recruit(*, profile, reserve, standing, current_profile_ids, options=None, template=None,
            classification=None, alternate_capacity=False, specific_cap=None, extra_eligibility=True):
    template = {"roster_97": "roster_097", "roster_99": "roster_099"}.get(template, template)
    row=PROFILES[profile]
    selected=_profile_rule(profile)(selections=options)
    if row["restricted_class"] and classification is None:
        return {"request":"roster_classification"}
    if classification is not None:
        access=hire(classification, row["kind"], row["restricted_class"], founding_specific=row["template"] is not None)
        if not access["may_acquire"]:
            return {"permitted":False}
    if not _flag(extra_eligibility) or selected.get("permitted") is False or row["template"] not in (None,template):
        return {"permitted":False}
    cap=alternate_support_limit(standing)["capacity"] if _flag(alternate_capacity) else 1+_count(standing)//5
    shared=row["shared_cap"]
    limits=PROFILES[shared]["cap"]
    if limits is None:
        limits=specific_cap
    same=sum(PROFILES[key]["shared_cap"]==shared for key in current_profile_ids)
    if len(current_profile_ids)>=cap or limits is not None and same>=_count(limits) or _count(reserve)<selected["price"]:
        return {"permitted":False}
    if limits is None and same:
        return {"unresolved":"individual_cap_not_printed"}
    if profile=="field_maintenance" and profile in current_profile_ids and specific_cap is None:
        return {"unresolved":"named_variant_individual_cap_not_printed"}
    if specific_cap is not None and current_profile_ids.count(profile)>=_count(specific_cap):
        return {"permitted":False}
    return {"permitted":True,"reserve":reserve-selected["price"],"add_roster_entry":profile,"create_card":True,
            "equipment":selected["items"],"attributes":selected["attributes"],"counts_for_line_ratio":False}


def service(*, kind, event, lasting_card_change=False):
    if kind not in {"support","combat_auxiliary"}:raise ValueError("Unknown auxiliary type")
    if event=="advancement":return {"progression":"specialist" if kind=="combat_auxiliary" else "none"}
    if event=="persistent_injury":return {"remove_from_roster":kind=="support" and _flag(lasting_card_change)}
    if event=="custody":return {"ordinary_rescue_and_sale":True}
    if event=="equipment":return {"allowed":"listed_at_recruitment"}
    raise ValueError("Unknown service event")


def presence(*, mode, home_advantage, support_ids, faces=None, chosen=None, face=None):
    pool=_unit_ids(support_ids)
    if not _flag(home_advantage):return {"home_support":[]}
    if mode=="campaign":
        if faces is None:return {"request":"d6_per_support","count":len(pool)}
        if len(faces)!=len(pool):raise ValueError("One die per ordinary available support member")
        return {"home_support":[m for m,f in zip(pool,faces) if d6(f)<=3],"mandatory":True}
    if mode!="standalone":raise ValueError("Unknown mode")
    if face is None:return {"request":"d3"}
    limit=_d3(face)
    if chosen is None:return {"request":"choose_free_support","limit":limit}
    picked=_unit_ids(chosen)
    if not set(picked)<=set(pool) or len(picked)>limit:return {"permitted":False}
    return {"home_support":picked,"cost":0}


def _d3(face):
    if type(face) is not int or not 1<=face<=3:raise ValueError("Supply a D3 face")
    return face


def public_claim(*, declared, result, face=None):
    if result not in {"win","loss","draw"}:raise ValueError("Unknown result")
    if not _flag(declared) or result=="draw":return {"standing_change":0}
    if result=="loss":return {"standing_change":-1}
    return {"request":"d3"} if face is None else {"standing_change":_d3(face)}


def holding_recruit(*, free_from_holding, first, second=None, chosen_index=None):
    if not _flag(free_from_holding) or second is None:return {"result":first}
    if chosen_index not in (0,1):return {"request":"choose_either","results":[first,second]}
    return {"result":[first,second][chosen_index]}


def trainee_recruit(*, trainee_equivalent, face=None, generated_by_benefit=False, allow_chain=None):
    if not _flag(trainee_equivalent):return {"free_equivalent":0}
    if _flag(generated_by_benefit):
        if allow_chain is None:return {"unresolved":"generated_recruit_retriggers"}
        if not _flag(allow_chain):return {"free_equivalent":0}
    return {"request":"d6"} if face is None else {"free_equivalent":int(d6(face)==6)}


def maintenance(*, available_support, natural_face, failed):
    n=_count(available_support)
    if n>3:raise ValueError("Combined maintenance cap is three")
    f=d6(natural_face)
    return {"may_reroll":(n==1 and f==1 or n>=2 and f<=n and _flag(failed))}


def field_service(*, selection, deployed_starting, use_caches=False, face=None):
    if selection not in {"chosen","random","reserve"}:raise ValueError("Unknown crew method")
    if not _flag(deployed_starting) or not _flag(use_caches):return {"ordinary_selection":True,"caches":0}
    return {"request":"d3"} if face is None else {"ordinary_selection":True,"caches":_d3(face)}


def casualty_yield(*, event, member_kind=None, persistent_outcome=None, face=None):
    if event=="conflict_postbattle":return {"additional_rations":1}
    if event!="death_sale":raise ValueError("Unknown benefit event")
    if member_kind!="permanent_member" or persistent_outcome not in {"immediate_death","untreated_critical"}:
        return {"sale_currency":0}
    return {"request":"d3"} if face is None else {"sale_currency":10*_d3(face)}


def container_retry(*, initial, reroll=None):
    return {"result":d6(initial) if reroll is None else d6(reroll),"retry_used":reroll is not None}


def agreement(*, event, total=None, dismiss=False, exercise=True):
    if event=="test":return {"test_total":total-2*int(_flag(exercise))}
    if event=="would_change_to_two":
        return {"prevent_change":_flag(dismiss),"remove_adviser":dismiss}
    raise ValueError("Unknown agreement event")


def observation(*, event, defending=False, stealth_scenario=False, exercise=True):
    if event=="role_roll":return {"modifier":int(_flag(exercise))}
    if event=="detection":return {"modifier":int(_flag(defending) and _flag(stealth_scenario))}
    raise ValueError("Unknown observer event")


def modify(*, crew_member, carried_item, chosen_trait, contact_item):
    choices={"burning","reflex_penalty","powered","minor_injury","automatic_wound"}
    if chosen_trait not in choices:raise ValueError("Unknown benefit property")
    return {"recipient":crew_member,"item":carried_item,"add":[chosen_trait,"indiscriminate" if _flag(contact_item) else "unstable"],
            "expires":"battle_end"}


def scenario_shift(*, own, opposing, original, delta):
    if own not in (0,1,2) or opposing not in (0,1,2):raise ValueError("Maximum of two advisers per side")
    net=max(0,own-opposing)
    if delta not in {0,-net,net} and not (net==2 and abs(delta)==1):
        return {"permitted":False}
    if abs(delta)==1 and net==2:
        return {"unresolved":"two_advisers_may_modify_by_one"}
    return {"permitted":True,"adjusted":original+delta}


def intermediary(*, operation, face=None):
    if operation=="partnership_test":return {"end_partnership":True,"roll":False}
    if operation not in {"ordinary_market","sell_captive","form_eligible_partnership"}:raise ValueError("Unknown operation")
    if face is None:return {"request":"d6"}
    f=d6(face)
    if operation=="form_eligible_partnership":return {"success":f!=6,"remove_intermediary":f==6}
    return {"success":f<5,"remove_intermediary":False}


def clinic(*, available, visits_used, face=None, injury_digit=None):
    if _count(visits_used)>=_count(available):return {"permitted":False}
    result=critical_care(escorted=True,phase="ordinary",funds=0,pay=True,fee_override=0,
                         treatment_face=5 if face is not None and d6(face)==6 else face,injury_units_face=injury_digit)
    return {"uses_command_duty":False,"care":result}


def secondary_duty(*, in_recovery, captive, visiting_secondary):
    return {"may_trade":not _flag(in_recovery) and not _flag(captive) and _flag(visiting_secondary)}


def early_recovery(*, recovering_ids, faces):
    members=_unit_ids(recovering_ids)
    if len(faces)!=len(members):raise ValueError("Supply one D6 per recovering unit")
    clear=[m for m,f in zip(members,faces) if d6(f)==6]
    return {"clear_recovery":clear,"available_this_battle":clear}


def mental_retry(*, rating, failed, already_rerolled=False):
    return {"may_reroll":rating in {"command","composure","resolve","reasoning"} and _flag(failed) and not _flag(already_rerolled)}


def mobile_fire(*, profile, cumbersome_ranged, choose_basic=True):
    if profile not in {"cargo_platform","mobile_platform"}:raise ValueError("Unknown platform")
    if not _flag(cumbersome_ranged):return {"ordinary_action":True}
    if profile == "mobile_platform" and not _flag(choose_basic):
        return {"action":"double","hit_modifier":0}
    return {"action":"basic","hit_modifier":-1 if profile=="mobile_platform" else 0}


def supply_dice(*, ranged, designated_item, original_faces, replacements, reading=None):
    original=list(map(d6,original_faces))
    if not _flag(ranged):return {"permitted":False}
    if not _flag(designated_item):
        if reading is None:return {"unresolved":"named_item_or_all_ranged_attacks"}
        if reading=="named_item":return {"permitted":False}
        if reading!="all_ranged":raise ValueError("Unknown reading")
    changed=set()
    for row in replacements:
        i=_count(row["index"])
        if i in changed or i>=len(original):raise ValueError("Reroll each die at most once")
        original[i]=d6(row["face"]);changed.add(i)
    return {"permitted":True,"final_faces":original}


def flight(*, crosses_impassable, crosses_wall, final_overlap, changes_level=False):
    return {"permitted":not (_flag(crosses_impassable) or _flag(crosses_wall) or _flag(final_overlap)),
            "may_change_level":True,"fall":False}


def regen(*, burning, lost_wounds, face=None):
    if _flag(burning):return {"permitted":False}
    if face is None:return {"request":"d6"}
    return {"permitted":True,"heal":int(d6(face)>=4 and _count(lost_wounds)>0)}


def variable_attacks(*, use, attacks, face=None):
    n=_count(attacks)
    if not _flag(use):return {"attacks":n}
    if face is None:return {"request":"d3"}
    f=_d3(face)
    return {"attacks":1 if f==1 else n+f,"expires":"end_phase" if f==1 else "end_of_turn"}


def instability(*, event, face):
    f=d6(face)
    if event=="activation":return {"gain_loss_of_control":f==1}
    if event=="removed":return {"delete_member":f==1,"resolve_lasting_injury":f!=1}
    raise ValueError("Unknown instability event")


def repair(*, event, lost_wounds=None, face=None, pool=None, chosen=None, base_dice=1, use_extra=True):
    if event=="recovery_phase":
        return {"restore_wound":int(d6(face)>=6 and _count(lost_wounds)>0)}
    if event!="recovery_test":raise ValueError("Unknown repair event")
    if not isinstance(pool,list) or len(pool)!=_count(base_dice)+int(_flag(use_extra)):
        raise ValueError("Supply the observed results of the ordinary pool and any extra die")
    if chosen not in pool:raise ValueError("Choose an observed injury result")
    return {"resolve":chosen,"discard":[x for i,x in enumerate(pool) if i!=pool.index(chosen)]}


def assistant(*, event):
    if event=="assist":return {"contact_hit_bonus":2}
    if event=="group":return {"may_join":False}
    raise ValueError("Unknown contact-assistant event")


def limiter(*, event, off, exercise=False, face=None, standing_engaged=False, contacts=None):
    if event=="wrap":return {"may_restore_safe_mode":True}
    if event=="start_round":return {"off":_flag(off) or _flag(exercise)}
    if event!="attack":raise ValueError("Unknown limiter event")
    if not _flag(off):return {"ordinary_profile":True}
    if face is None:return {"request":"d3"}
    return {"base_attacks":_d3(face)+1,"charge_skill":"m.skill_charge_extra_die",
            "divide_among_all_contacts":list(_unit_ids(contacts or [])) if _flag(standing_engaged) else []}


def work(*, owns_unit, controls_worksite, face=None):
    if not _flag(owns_unit) or not _flag(controls_worksite):return {"extra_income_d6":0}
    return {"request":"extra_d6"} if face is None else {"extra_income_d6":1,"added_to_dice_sum":d6(face)}


def captive(*, rescue_failed, choose, capacity, roster_legal=True):
    if not _flag(rescue_failed):return {"resolved":False}
    if choose=="sell":return {"resolved":True,"procedure":"m.custody_sale"}
    if choose!="retain":raise ValueError("Unknown custody decision")
    permitted=_flag(capacity) and _flag(roster_legal)
    return {"resolved":permitted,"add_free_at_cost":0 if permitted else None,"transfer_from_former_side":permitted}


def feed_retry(*, failed, natural_face):
    return {"may_reroll":_flag(failed) and d6(natural_face)==1}


def immune(*, incoming_trait_additional_wound):
    return {"ignore_additional_wound":_flag(incoming_trait_additional_wound),"negate_original_hit":False}


def repeat_shot(*, shots_this_turn, priority_permitted, action_available):
    return {"may_shoot":_count(shots_this_turn)<2 and _flag(priority_permitted) and _flag(action_available),
            "action":"repeatable","different_item_and_target_allowed":True}


RULES={"m.auxiliary_profile_"+key:_profile_rule(key) for key in PROFILES}
RULES.update({
    "m.auxiliary_recruit":recruit,"m.auxiliary_service":service,"m.campaign_support_presence":presence,
    "m.support_public_claim":public_claim,"m.support_holding_recruit":holding_recruit,"m.support_trainee_recruit":trainee_recruit,
    "m.support_supply_rerolls":maintenance,"m.support_field_service":field_service,"m.support_casualty_yield":casualty_yield,
    "m.support_container_retry":container_retry,"m.support_agreement_advice":agreement,"m.support_observation":observation,
    "m.support_modify_weapon":modify,"m.support_scenario_shift":scenario_shift,"m.support_intermediary_access":intermediary,
    "m.support_clinic":clinic,"m.support_secondary_duty":secondary_duty,"m.support_early_recovery":early_recovery,
    "m.auxiliary_mental_retry":mental_retry,"m.auxiliary_mobile_fire":mobile_fire,"m.auxiliary_repeat_supply_dice":supply_dice,
    "m.auxiliary_flight":flight,"m.auxiliary_regeneration":regen,"m.auxiliary_variable_attacks":variable_attacks,
    "m.auxiliary_instability":instability,"m.auxiliary_repair":repair,"m.auxiliary_contact_assistance":assistant,
    "m.auxiliary_disable_limiter":limiter,"m.auxiliary_work_income":work,"m.auxiliary_captive_transfer":captive,
    "m.auxiliary_feed_retry":feed_retry,"m.auxiliary_trait_immunity":immune,"m.auxiliary_repeat_shot":repeat_shot})
