"""Changing-resource campaign holding schedules and awards, pages 211–217.

Resource dice are supplied separately for each line of one holding's schedule.
Per-unit D6 inputs cover the owner's whole roster (or the marked subset for
early recovery). The owner chooses which optional grants to accept.
"""
from copy import deepcopy

from .ambush import _count
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _d3


def roll(n, sides=6, scale=1):
    return {"dice": n, "sides": sides, "scale": scale}


def recruit(target, kind, equipment=0):
    return {"minimum_d6": target, "profile": kind, "free_own_list_equipment": equipment}


# The numeric keys are the first result in a random band. H1 and H2 are unavailable on that table.
SCHEDULES = {
    "11": ({"standing":roll(1),"currency":roll(1,6,10)}, {"rations":roll(1),"salvage":roll(1,3)}),
    "14": ({"own_list_discount":10,"minimum_cost":5,"currency":roll(1,6,10)}, {"rations":roll(1,3),"salvage":roll(2,3)}),
    "21": ({"weekly_save_d6":6,"currency":roll(1,3,10)}, {"weekly_save_d6":5,"rations":roll(1,3)}),
    "24": ({"free_list_equipment":30,"currency":roll(1,6,10)}, {"rations":roll(1,3),"salvage":roll(1,3)}),
    "31": ({"recruit":recruit(3,"line",40),"currency":roll(1,3,10)}, {"recruit":recruit(3,"trainee"),"salvage":1}),
    "34": ({"training_d6":6,"currency":roll(1,6,10)}, {"training_d6":6,"rations":roll(1,3)}),
    "41": ({"recruit":recruit(3,"trainee",25),"currency":roll(1,6,10)}, {"recruit":recruit(3,"trainee"),"rations":roll(1)}),
    "44": ({"recruit":recruit(4,"trainee"),"currency":roll(2,6,10)}, {"rations":roll(1),"salvage":roll(2,3)}),
    "51": ({"contact_item_d6":6,"currency":roll(1,6,10)}, {"contact_item_d6":6,"rations":roll(1)}),
    "54": ({"early_recovery_d6":6,"currency":roll(2,6,10)}, {"rations":roll(1,3),"salvage":1}),
    "61": ({"role_choice_d6":3,"currency":roll(1,3,10)}, {"role_choice_d6":2,"rations":1}),
    "64": ({"minimum_price":100,"expensive_discount":25,"currency":roll(1,6,10)}, {"post_battle_salvage_retry":1,"salvage":1}),
    "h1": ({"recruit":recruit(3,"restricted_line"),"currency":roll(1,6,10)}, {"recruit":recruit(3,"restricted_trainee"),"rations":roll(1)}),
    "h2": ({"recruit":recruit(4,"paired_line"),"currency":roll(1,3,10)}, {"recruit":recruit(3,"paired_mixed"),"rations":roll(2)}),
}
GENERAL = {"roster_097","roster_099","roster_101","roster_103","roster_105","roster_107","roster_109","roster_132"}
HOME = {**{roster:"41" for roster in GENERAL},"roster_113":"h1","roster_122":"h2","roster_125":"h2"}


def home_allowed(profile, roster):
    if profile not in SCHEDULES or roster not in HOME:
        raise ValueError("Unknown holding profile or roster")
    return profile not in ("h1","h2") or HOME[roster] == profile


def holding_draw(*, dice=None, drawn_profile=None):
    if (dice is None)==(drawn_profile is None):
        raise ValueError("Supply one ordered D66 pair or one drawn profile")
    if dice is None:
        if drawn_profile not in SCHEDULES:
            raise ValueError("Unknown holding profile")
        return {"profile":drawn_profile}
    if len(dice)!=2:
        raise ValueError("Supply tens and units faces")
    return {"profile":str(10*d6(dice[0])+(1 if d6(dice[1])<=3 else 4))}


def allocation(*, roster, draws):
    if roster not in HOME or len(draws)!=2:
        raise ValueError("Supply a listed roster and exactly two random holdings")
    acquired=[holding_draw(**draw)["profile"] for draw in draws]
    if any(not home_allowed(p,roster) for p in acquired):
        return {"permitted":False,"reason":"restricted_profile","replacement_method_specified":False}
    return {"permitted":True,"holdings":[{"profile":p,"home":i==0,"can_lose":i!=0,"ruined":False}
                                        for i,p in enumerate([HOME[roster],*acquired])]}


def awards(*, sides):
    if not sides:
        raise ValueError("Supply the final records of all sides")
    score={}
    for name in ("wins_for_two","wins_for_one","rations_accumulated","final_roster_size","final_standing","unit_deaths"):
        totals={uid:_count(row[name]) for uid,row in sides.items()}
        target=(min if name=="unit_deaths" else max)(totals.values())
        tied=[uid for uid,v in totals.items() if v==target]
        score[name]={"value":target,"winner":tied[0]} if len(tied)==1 else {"value":target,"tie_unresolved":tied}
    return {"awards":score}


def weekly_package(*, profile, ruined, controlling, ration_rules_active, salvage_rules_active):
    if profile not in SCHEDULES:
        raise ValueError("Unknown holding profile")
    if not _flag(controlling):
        return {}
    schedule=deepcopy(SCHEDULES[profile][int(_flag(ruined))])
    if not _flag(ration_rules_active):
        schedule.pop("rations",None)
    if not _flag(salvage_rules_active):
        schedule.pop("salvage",None)
        schedule.pop("post_battle_salvage_retry",None)
    return schedule


def chosen_recruit(kind, roster):
    if roster not in HOME:
        raise ValueError("Supply a supported roster")
    if kind=="paired_line" or kind=="paired_mixed":
        if roster not in ("roster_122","roster_125"):
            raise ValueError("A restricted holding requires an eligible roster")
        if roster=="roster_125":
            return "roster_125.line"
        return "roster_122.line" if kind=="paired_line" else "roster_122.trainee"
    if kind in ("restricted_line","restricted_trainee"):
        if roster!="roster_113":
            raise ValueError("This holding is restricted to roster_113")
        return "roster_113."+kind.split("_")[1]
    # The source supplies line/trainee or the profile's equivalent. The ID
    # denotes that role requirement and does not create an unavailable fighter.
    return roster+"."+kind+"_equivalent"


def weekly_resource(value, faces):
    if type(value) is int:
        if faces:
            raise ValueError("A fixed resource yield uses no dice")
        return value
    if len(faces)!=value["dice"]:
        raise ValueError("Supply the number of dice printed for this resource")
    roller=_d3 if value["sides"]==3 else d6
    return sum(roller(face) for face in faces)*value["scale"]


def items_under_limit(items, limit, roster_list_only):
    if not isinstance(items,dict):
        raise ValueError("Supply keyed item purchases with price and own-list eligibility")
    if any(not _flag(item["on_own_list"]) for item in items.values()) and roster_list_only:
        raise ValueError("Use items from the roster's own list")
    cost=sum(_count(i["price"]) for i in items.values())
    if cost>limit:
        raise ValueError("Item cost exceeds the printed allowance")
    return list(items)


def weekly(*, profile, roster, ruined, ration_rules_active, salvage_rules_active, resource_faces=None,
           recruit_face=None, accept_recruit=False, equipment=None, unit_faces=None, unit_experience_faces=None,
           contact_items=None):
    if not home_allowed(profile,roster):
        raise ValueError("This roster cannot hold this profile")
    spec=weekly_package(profile=profile,ruined=ruined,controlling=True,ration_rules_active=ration_rules_active,
                        salvage_rules_active=salvage_rules_active)
    supplied=resource_faces or {}
    resources={k:weekly_resource(v,supplied.get(k,[])) for k,v in spec.items()
               if k in ("rations","salvage","currency","standing")}
    out={"add":resources}
    if "recruit" in spec:
        rec=spec["recruit"]
        if recruit_face is None:
            return {"request":"recruit_d6"}
        granted=d6(recruit_face)>=rec['minimum_d6'] and _flag(accept_recruit)
        out["recruit"]=None
        if granted:
            allowance=rec["free_own_list_equipment"]
            out["recruit"]={"profile":chosen_recruit(rec["profile"],roster),"hire_cost":0,
                "free_list_allowance":allowance,"free_equipment":items_under_limit(equipment or {},allowance,True),
                "extra_equipment":"buy_or_supply_from_reserve"}
    if "free_list_equipment" in spec:
        if any(item.get("kind") not in ("weapon","equipment") for item in (equipment or {}).values()):
            raise ValueError("The weekly free selection is limited to weapons and equipment")
        out["free_reserve_items"]=items_under_limit(equipment or {},spec["free_list_equipment"],True)
    for key in ("weekly_save_d6","training_d6","contact_item_d6"):
        if key not in spec:
            continue
        if unit_faces is None:
            return {"request":"one_d6_per_roster_member"}
        selected=[uid for uid,face in unit_faces.items() if d6(face)>=spec[key]]
        if key=="weekly_save_d6":
            out["week_save_condition"]=selected
        elif key=="training_d6":
            out["experience"]={uid:_d3((unit_experience_faces or {})[uid]) for uid in selected}
        else:
            choices=contact_items or {}
            if not set(choices)<=set(selected):
                raise ValueError("Only a unit with a qualifying roll can select its contact item")
            out["week_contact_item"]={}
            for uid,item in choices.items():
                if item is None:
                    continue
                if item["owner"]!=uid or not _flag(item["is_contact_item"]):
                    raise ValueError("Choose one of the unit's own contact items")
                out["week_contact_item"][uid]={"item":item["id"],"strength":None,"effect":"m.profile_reserve_bypassing_injury"}
    return out


def profile_rule(key):
    def resolve(*, roster, ruined, ration_rules_active, salvage_rules_active, resource_faces=None,
                recruit_face=None, accept_recruit=False, equipment=None, unit_faces=None, unit_experience_faces=None,
                contact_items=None):
        return weekly(profile=key,roster=roster,ruined=ruined,ration_rules_active=ration_rules_active,
                      salvage_rules_active=salvage_rules_active,resource_faces=resource_faces,recruit_face=recruit_face,
                      accept_recruit=accept_recruit,equipment=equipment,unit_faces=unit_faces,
                      unit_experience_faces=unit_experience_faces,contact_items=contact_items)
    return resolve


def purchase_price(*, profile, ruined, price, on_own_list, is_weapon_or_equipment):
    cost=_count(price)
    if profile not in ("14","64"):
        raise ValueError("Choose a discount-granting profile")
    if _flag(ruined):
        return {"price":cost}
    if profile=="14" and _flag(on_own_list):
        return {"price":max(5,cost-10)}
    if profile=="64" and _flag(is_weapon_or_equipment) and cost>=100:
        return {"price":cost-25}
    return {"price":cost}


def accelerated_recovery(*, ruined, end_prebattle_step_two, marked_members, dice=None):
    if _flag(ruined) or not _flag(end_prebattle_step_two):
        return {"clear_absence":[]}
    if dice is None:
        return {"request":"one_d6_per_absent_member","members":marked_members}
    if len(dice)!=len(marked_members) or len(set(marked_members))!=len(marked_members):
        raise ValueError("Roll once per distinct absent member")
    return {"clear_absence":[u for u,f in zip(marked_members,dice) if d6(f)==6]}


def save_floor(*, week_condition, save_before_penetration, penetration, save_permitted):
    if not _flag(save_permitted):
        return {"target":None}
    if type(penetration) is not int or penetration>0:
        raise ValueError("Use zero or a negative penetration modifier")
    marked=_flag(week_condition)
    if save_before_penetration is None:
        return {"target":6 if marked else None}
    base=_count(save_before_penetration)
    return {"target":min(6,base-penetration) if marked else base-penetration}


def choose_roles(*, ruined, scenario_rolled, attempted_this_week, attempt, die=None):
    used=_flag(attempted_this_week)
    if used or not _flag(scenario_rolled) or not _flag(attempt):
        return {"attempted_this_week":used,"holder_assigns_roles":False}
    if die is None:
        return {"request":"d6"}
    return {"attempted_this_week":True,"holder_assigns_roles":d6(die)>=(2 if _flag(ruined) else 3)}


def salvage_retry(*, ruined, salvage_active, post_battle, used_this_sequence, elect, replacement=None):
    used=_flag(used_this_sequence)
    allowed=all(map(_flag,(ruined,salvage_active,post_battle,elect))) and not used
    if allowed and replacement is None:
        return {"request":"new_salvage_roll"}
    return {"use_replacement":allowed,"replacement":replacement if allowed else None,"used_this_sequence":used or allowed}


RULES={"m.scarcity_final_awards":awards,"m.scarcity_holding_draw":holding_draw,
       "m.scarcity_start_holdings":allocation,"m.scarcity_holding_schedule":weekly_package,
       "m.scarcity_holding_price":purchase_price,"m.scarcity_holding_early_recovery":accelerated_recovery,
       "m.scarcity_holding_save_floor":save_floor,"m.scarcity_holding_assign_roles":choose_roles,
       "m.scarcity_holding_salvage_retry":salvage_retry}
RULES.update({"m.scarcity_holding_"+key:profile_rule(key) for key in SCHEDULES})
