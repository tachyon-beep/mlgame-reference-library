"""Temporary tabletop contracts and individual unit records. Entries use page and printed position."""
from copy import deepcopy
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import _records
from .holdings import hire_renew
from .personal_gear import carry_limit
from .rounds import d6
from .skill_data import groups

COUNTS = {234:5,235:5,236:2,237:4,238:6,239:4,240:4,241:4,242:5}
# 241/4 is the companion included with 241/3. In 242 the identical second printing
# is canonicalized to slot one, so the remaining slots keep their printed offsets.
ENTRIES = [(p,i) for p,n in COUNTS.items() for i in range(1,n+1) if (p,i)!=(242,2)]
PERMITTED_SKILLS = ("mobility","physical","contact","concealment","resolve","ranged")
RATINGS = ("movement_allowance","contact_accuracy","ranged_accuracy","strength","resistance","reserve_points",
           "reflex","attack_count","command","composure","resolve","reasoning")
GENERIC = {"ordinary":[[5,4,4,3,3,1,4,1,8,8,8,8]],"specialist":[
    [5,3,3,3,3,2,3,1,7,5,6,6],[3,3,4,3,4,2,5,1,5,7,5,5],[4,3,4,3,4,1,4,2,7,6,7,8]]}


def duration(*, campaign, value, casualty=False, specialist=False):
    camp=_flag(campaign)
    return {"one_battle_contract":camp,"permanent_roster_member":False if camp else None,"fill_unit_record":True,
            "rating_value":_count(value),"experience":False,"advancement_purchase":False,
            "further_equipment":False,"lasting_roll":False,"removed_for_battle":_flag(casualty),
            "specialist_casualty_code":"12_to_26" if camp and casualty and _flag(specialist) else None}


def loadout(*, specialist, current_count, profile_index, items, included_protection=None):
    key="specialist" if _flag(specialist) else "ordinary"
    if _count(current_count) >= (1 if specialist else 5):
        return {"permitted":False,"reason":"concurrent_cap"}
    if type(profile_index) is not int or not 1<=profile_index<=len(GENERIC[key]):
        raise ValueError("Supply a listed profile index")
    if specialist and included_protection not in ("fixed_five","area_layer"):
        return {"permitted":False,"reason":"choose_included_protection"}
    if not specialist and included_protection is not None:
        return {"permitted":False,"reason":"no_included_protection"}
    price=slots=heavy=0
    harness = False
    for item in items:
        price+=_count(item["price"])
        if not _flag(item["from_standard_market"]):
            return {"permitted":False,"reason":"market"}
        if not _flag(item["common"]) and (item.get("rarity") is None or _count(item["rarity"])>(10 if specialist else 7)):
            return {"permitted":False,"reason":"rarity"}
        cat=item["category"]
        if cat not in ("sidearm","contact","basic","special","heavy","other_weapon","equipment"):
            raise ValueError("Supply an equipment category")
        if cat=="equipment":
            harness |= item.get("item_id") == "m.equipment_increase_carry_capacity"
            continue
        if not specialist and cat not in ("sidearm","contact","basic"):
            return {"permitted":False,"reason":"weapon_category"}
        bulky=_flag(item["cumbersome"])
        slots+=2 if bulky else 1
        heavy+=int(bulky)
    if heavy>1 or slots>carry_limit(specialist, harness):
        return {"permitted":False,"reason":"weapon_slots"}
    if price>(150 if specialist else 60):
        return {"permitted":False,"reason":"equipment_limit"}
    return {"permitted":True,"base_price":80 if specialist else 30,"equipment_value":price,"weapon_slots":slots,
            "included_protection":included_protection,"ratings":dict(zip(RATINGS,GENERIC[key][profile_index-1]))}


def contract_skills(*, method, selections, existing_skills=None):
    """Return newly granted skill IDs. Existing card skills also block duplicates."""
    modes={"three_random":["random"]*3,"mixed":["random","chosen"]}
    if method not in modes or len(selections)!=len(modes[method]):
        raise ValueError("Supply one record for every skill pick")
    catalog=groups()
    existing = set(_unit_ids([] if existing_skills is None else existing_skills))
    if existing - {slot["id"] for slots in catalog.values() for slot in slots}:
        raise ValueError("Supply existing skill IDs from the skill catalogue")
    owned=[]
    for mode,sel in zip(modes[method],selections):
        group=sel["group"]
        if group not in PERMITTED_SKILLS:
            return {"permitted":False,"reason":"skill_group"}
        if mode=="chosen":
            if "chosen_skill" in sel:
                skill = sel["chosen_skill"]
                if skill not in {slot["id"] for slot in catalog[group]}:
                    return {"permitted":False,"reason":"skill_group"}
                if "chosen_face" in sel and catalog[group][d6(sel["chosen_face"])-1]["id"] != skill:
                    raise ValueError("Chosen skill and table position disagree")
            else:
                skill=catalog[group][d6(sel["chosen_face"])-1]["id"]
            if skill in existing or skill in owned:
                return {"permitted":False,"reason":"duplicate_choice"}
        else:
            skill=None
            for face in sel["faces"]:
                candidate=catalog[group][d6(face)-1]["id"]
                if candidate not in existing and candidate not in owned:
                    skill=candidate
                    break
            if skill is None:
                return {"request":"d6_in_declared_group","group":group,"already_selected":owned}
        owned.append(skill)
    return {"permitted":True,"skills":owned}


def capture_fee(*, event, captured=False, marked=False, sold=False, die=None):
    if event=="recognize":
        if not _flag(captured):
            return {"mark":False}
        return {"request":"d6"} if die is None else {"mark":d6(die)>=3}
    if event=="sale":
        if not (_flag(marked) and _flag(sold)):
            return {"payment_to_hire":0}
        return {"request":"d6"} if die is None else {"payment_to_hire":10*d6(die)}
    raise ValueError("Select capture recognition or later sale")


def restrict_actions(*, action=None, rating=None):
    if (action is None)==(rating is None):
        raise ValueError("Supply an action or a rating")
    if action is not None:
        return {"allowed":action in ("move","charge","fight","finish")}
    return {"automatic":True if rating in ("composure","resolve") else False if rating in ("command","reasoning") else None}


def profile_id(p,i):
    return f"m.hire_individual_{p}_{i:02d}"


def individual(key):
    def lookup(*, roster=None, altered_roster=False, roster_class=None, classification_rules=False):
        record=next(r for r in _records() if r["id"]==key)
        data=deepcopy(record["parameters"])
        qualifications=data["availability"]
        allowed=True
        if qualifications=="only_altered_or_pair":
            allowed=roster in ("roster_122","roster_125") or _flag(altered_roster)
        elif qualifications=="exclude_altered_or_pair":
            allowed=roster not in ("roster_122","roster_125") and not _flag(altered_roster)
        elif qualifications.startswith("roster_"):
            allowed=roster==qualifications
        if _flag(classification_rules):
            if roster_class not in (1,2):
                raise ValueError("Supply the hiring roster's classification")
            # Ordinary unnamed and named hires have different class-two treatment.
            if roster_class==1:
                allowed=allowed and not data["class_two"]
            elif data["contract"]!="included_companion":
                allowed=allowed and data["class_two"]
        return {"profile":data,"eligible_under_profile_and_class":allowed}
    return lookup


def concurrent(*, ordinary_count, specialist_ids):
    if _count(ordinary_count)>5:
        return {"allowed":False}
    if len(set(specialist_ids))!=len(specialist_ids):
        raise ValueError("Use a separate ID for each proposed hire")
    pair=set(specialist_ids)
    if len(pair)<=1:
        return {"allowed":True}
    if len(pair)>2:
        return {"allowed":False}
    broad={profile_id(241,1),profile_id(242,1)}
    pairs=[{profile_id(237,3),profile_id(237,4)},{profile_id(241,2),"missing_partner_241_02"}]
    return {"allowed":bool(pair&broad or pair in pairs)}


def paired_discount(*, hired_together, event, death_fee_used=False, capture_fee_used=False, face=None, taken_next=True,
                    participated=False, standard_market=False, seeking_rare=False):
    if event=="contract":
        return {"ordinary_partner_price":100 if _flag(hired_together) else 200,"ordinary_partner_uses_fee_rules":True}
    if event=="renewal":
        return {"shared_roll":_flag(hired_together) and death_fee_used!=capture_fee_used,
                **hire_renew(death_fee_used,capture_fee_used,face,taken_next)}
    if event=="market":
        return {"roll_bonus":int(all(map(_flag,(participated,standard_market,seeking_rare))))}
    raise ValueError("Unknown partner procedure")


def bodyguard(*, ranged_hit, protected_is_partner, distance, transfer):
    redirected=all(map(_flag,(ranged_hit,protected_is_partner,transfer))) and 0<=distance<=2
    return {"redirect_hit_and_all_effects":redirected}


def response_shot(*, partner_hit_and_wounded, enemy_basic_fight, in_arc, visible, prone, ready, elect):
    active=all(map(_flag,(partner_hit_and_wounded,enemy_basic_fight,in_arc,visible,elect))) and not _flag(prone)
    return {"basic_shots_at_attacker":int(active),"ready_after":_flag(ready)}


def luck(*, event, die, covered=False):
    if event=="save":
        return {"saved":d6(die)>=3}
    if event=="area_hit":
        return {"hit":_flag(covered) and d6(die)>=4}
    raise ValueError("Unknown protection event")


def pulse(*, casualty, enemy_distances, die=None, source="hire", owner_distance=None):
    if source not in ("hire", "companion"):
        raise ValueError("Supply hire or companion as the pulse source")
    if not _flag(casualty):
        return {"automatic_hits":[]}
    if source == "companion":
        if owner_distance is None:
            return {"request": "measure_owner_distance"}
        if _distance(owner_distance) > 3:
            return {"automatic_hits": []}
    if die is None:
        return {"request":"radius_d6"}
    radius=d6(die)
    return {"radius":radius,"automatic_hits":[uid for uid,dist in enemy_distances.items() if 0<=dist<=radius],
            "strength":1,"property":"m.profile_forced_suppression"}


def flight(*, blocked_by_wall_or_impassable, endpoint_on_obstacle_or_unit):
    return {"permitted":not (_flag(blocked_by_wall_or_impassable) or _flag(endpoint_on_obstacle_or_unit)),
            "fall_possible":False,"unrestricted_level_changes":True}


def tracked(*, target_role, equivalent=False):
    valid=target_role in ("commander","deputy","trainee","specialist") or _flag(equivalent)
    return {"must_include_and_deploy_at_start":valid,"shooting_hit_modifier":int(valid),
            "disabled_skills":["skill.concealment.4","skill.concealment.5"] if valid else []}


def markers(*, before_fighter_deployment, board_set, chosen):
    profiles={"fragment":"m.profile_catalogue_marker_displacement","short_property":"m.profile_catalogue_marker_short_property"}
    if len(chosen)>3 or any(kind not in profiles for kind in chosen):
        return {"permitted":False}
    if not (_flag(before_fighter_deployment) and _flag(board_set)):
        return {"permitted":False}
    return {"permitted":True,"markers":[profiles[k] for k in chosen]}


def companion(*, event, owner_is_sentry=False, sentries_rules=False, spotting_face=None, other_modifiers=0, target=None,
              companion_posture=None, owner_distance=None):
    if event=="spot":
        applies=_flag(owner_is_sentry) and _flag(sentries_rules)
        if not applies:
            return {"special_spot":False}
        if spotting_face is None:
            return {"special_spot":True,"ignore_arc":True,"modifier":1}
        face=d6(spotting_face)
        return {"special_spot":True,"ignore_arc":True,"modifier":1,"spotted":face!=1 and face+other_modifiers+1>=target}
    if event=="finish":
        return {"enemy_finish_owner_forbidden":companion_posture in ("t.upright_free","t.upright_engaged") and 0<=owner_distance<=3}
    raise ValueError("Unknown companion effect")


RULES={"m.hire_contract_duration":duration,"m.hire_contract_loadout":loadout,"m.hire_contract_skills":contract_skills,
       "m.hire_contract_capture_fee":capture_fee,"m.hire_action_whitelist":restrict_actions,"m.hire_specialist_pair_cap":concurrent,
       "m.hire_shared_renewal":paired_discount,"m.hire_partner_redirect":bodyguard,"m.hire_partner_reply":response_shot,
       "m.hire_personal_protection":luck,"m.hire_departure_pulse":pulse,"m.hire_flight_path":flight,"m.hire_designate_enemy":tracked,
       "m.hire_place_three_markers":markers,"m.hire_owner_guard":companion}
RULES.update({profile_id(*pair):individual(profile_id(*pair)) for pair in ENTRIES})
