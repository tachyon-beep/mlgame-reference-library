"""Lowest-cost multiplayer crew and temporary equipment, pp398–399.

Each lookup key is the unmodified sum of two supplied D6. The profile source
page is provided for each face total; ruler distances are in board inches.
"""
from copy import deepcopy

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts


SKILLS = ["m.skill_reduce_injury_pool", "m.skill_unarmed_defense", "m.skill_prepare_recovery"]


def selected(*, eligible_costs, selected_units):
    ids = _unit_ids(selected_units)
    for value in eligible_costs.values():
        _count(value)
    if len(eligible_costs) < 3:
        return {"unresolved": "fewer_than_three_eligible_units"}
    if len(ids) != 3 or not set(ids) <= set(eligible_costs):
        raise ValueError("Select three distinct eligible roster units")
    threshold = sorted(eligible_costs.values())[2]
    cheaper = {uid for uid, value in eligible_costs.items() if value < threshold}
    legal = cheaper <= set(ids) and max(eligible_costs[uid] for uid in ids) <= threshold
    return {"legal": legal, "third_lowest_cost": threshold}


def setup(*, board, crew_ratings):
    methods = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in methods:
        raise ValueError("Choose tile or open")
    values = _counts(crew_ratings)
    return {"board_and_deployment": methods[board], "opening_random_max": [2]*len(values),
            "extra_random_max": [int(value == min(values)) for value in values]}


def temporary_kit(*, assigned_gear, existing_skill_ids):
    known = _unit_ids(existing_skill_ids)
    return {"items_temporarily_in_stash": deepcopy(assigned_gear), "items_carried_initially": [],
            "temporarily_added_skills": [skill for skill in SKILLS if skill not in known], "ignore_usual_item_access": True}


def place(*, participant_order, priority_holder, counts_by_side, nearest_unit_gap, nearest_prior_site_gap):
    order = _unit_ids(participant_order)
    if len(order) < 2 or priority_holder not in order or set(counts_by_side) != set(order):
        raise ValueError("Provide a complete cyclic placement order with a priority holder")
    first = order.index(priority_holder)
    ordered = order[first:] + order[:first]
    counts = [_count(counts_by_side[side]) for side in ordered]
    total = sum(counts)
    expected = [total//len(order) + int(i < total%len(order)) for i in range(len(order))]
    if counts != expected or max(counts) > 2:
        raise ValueError("Supply counts reachable by alternating one object per side")
    if total == 2*len(order):
        return {"complete": True}
    if (nearest_prior_site_gap is None) != (total == 0):
        raise ValueError("Provide proximity to earlier sites after the first")
    legal = _distance(nearest_unit_gap) > 10 and (nearest_prior_site_gap is None or _distance(nearest_prior_site_gap)>4)
    return {"complete": False, "placer": ordered[total%len(order)], "legal": legal}


def _ranged(short_range,long_range,short_mod,long_mod,power,penetration,damage,supply,traits,variable_dice=None):
    row = {"range_inches":[short_range,long_range],"accuracy_modifiers":[short_mod,long_mod],"strength":power,
           "penetration":penetration,"damage":damage,"supply_target":supply,"traits":traits}
    if variable_dice is not None:
        row["max_variable_hit_dice"] = variable_dice
    return row


def _contact(strength_add,penetration,damage,traits,accuracy_modifier=0):
    return {"range":"contact","accuracy_modifier":accuracy_modifier,"strength_add":strength_add,
            "penetration":penetration,"damage":damage,"supply_target":None,"traits":traits}


TABLE = {
    2: (61, [_ranged(20,40,0,-1,4,-1,1,4,["m.shot_variable_hits","m.profile_cumbersome_use"],2)]),
    3: (59, [{"range":"taper","accuracy_modifiers":[None,None],"strength":4,"penetration":-1,"damage":1,
              "supply_target":5,"traits":["m.area_taper_place","m.burn_condition_apply"]}]),
    4: (57, [_ranged(8,24,1,0,3,0,1,4,["m.shot_variable_hits"],1)]),
    5: (58, [_ranged(8,16,1,0,4,0,2,4,["m.impact_displacement_trait"]),
             _ranged(4,8,2,0,2,0,1,4,["m.profile_random_wound_count"])]),
    6: (55, [_ranged(4,12,1,0,3,0,1,4,["m.shot_variable_hits","m.contact_select"],1)]),
    7: (56, [_ranged(6,12,2,0,3,0,1,4,["m.automatic_reload","m.contact_select"])]),
    8: (64, [_contact(1,0,1,["m.reaction_equipment_trait"])]),
    9: (65, [_contact(None,0,None,["m.profile_reserve_bypassing_injury"])]),
    10: (65, [_contact(0,-1,1,["m.contact_deflection_trait"],1)]),
    11: (64, [_contact(2,-2,1,["m.reaction_equipment_trait","m.profile_powered_contact_hit"])]),
    12: (64, [_contact(4,-4,3,["m.profile_cumbersome_use"])]),
}


def lookup(*, rolls):
    if not isinstance(rolls,list) or len(rolls)!=2:
        raise ValueError("Supply two D6 for an unopened encounter site")
    total=sum(map(d6,rolls))
    page, profiles = TABLE[total]
    return {"table_total":total,"profile_page":page,"profiles":deepcopy(profiles)}


def loot(*, base_contact, basic_action_available, marker_kind, rolls=None, recorded_item=None):
    if marker_kind not in ("unopened","dropped","absent"):
        raise ValueError("Unknown site marker")
    eligible = _flag(base_contact) and _flag(basic_action_available) and marker_kind != "absent"
    if not eligible:
        return {"permitted":False,"remove_marker":False}
    if marker_kind == "unopened":
        if recorded_item is not None:
            raise ValueError("An unopened site has no recorded item")
        if rolls is None:
            return {"request":"two_d6"}
        item = lookup(rolls=rolls)
    else:
        if rolls is not None or recorded_item is None:
            raise ValueError("Recover the marked item without rerolling its identity")
        item = deepcopy(recorded_item)
    return {"permitted":True,"remove_marker":True,"item":item}


def after_use(*, used, table_total):
    if type(table_total) is not int or table_total not in TABLE:
        raise ValueError("Supply the table total identifying a retrieved item")
    if not _flag(used):
        return {"automatic_supply_failure":False}
    if table_total >= 8:
        return {"automatic_supply_failure":True,"unresolved":"no_contact_supply_or_reload_value"}
    return {"automatic_supply_failure":True,"depleted":True}


def drop(*, casualty, carried_items, casualty_position):
    if not isinstance(carried_items,list):
        raise ValueError("Supply the carried retrieved items")
    if not _flag(casualty) or not carried_items:
        return {"drop_marker":False}
    if len(carried_items) != 1:
        return {"unresolved":"multiple_items_one_casualty", "items":deepcopy(carried_items)}
    return {"drop_marker":True,"position":deepcopy(casualty_position),"recorded_item":deepcopy(carried_items[0])}


def result(*, on_board, round_end, concluded_externally, series_campaign, advantaged):
    counts=_counts(on_board)
    if len(advantaged)!=len(counts):
        raise ValueError("Identify current affiliation advantage for every participant")
    advantages=[_flag(x) for x in advantaged]
    remaining=[s for s,value in enumerate(counts) if value]
    terminal=_flag(concluded_externally) or (_flag(round_end) and len(remaining)==1)
    if not terminal:
        return {"status":"ongoing"}
    if len(remaining)==1:
        return {"status":"win","winner":remaining[0]}
    if len(remaining)>1 and _flag(series_campaign):
        eligible=[s for s in remaining if advantages[s]]
        other=[s for s in range(len(counts)) if advantages[s]]
        if eligible != other or len(eligible)>1:
            return {"status":"unresolved","surviving_advantaged":eligible,"all_advantaged":other}
        if eligible:
            return {"status":"win","winner":eligible[0]}
    return {"status":"draw","winner":None}


def sale(*, phase, won, sell, dice=None):
    if phase not in ("ordinary","early","late"):
        raise ValueError("Supply the campaign phase")
    winner,choice = _flag(won),_flag(sell)
    qualifies=phase!="late" and winner and choice
    if not qualifies and dice is not None:
        raise ValueError("No sale roll without an eligible winner's election")
    if qualifies and (not isinstance(dice,list) or len(dice)!=2):
        raise ValueError("One pair of D6 covers the aggregate sale")
    return {"currency":10*sum(map(d6,dice)) if qualifies else 0,"retain_scavenged_items":False}


def experience(*, participated, present_at_end):
    played, present=_flag(participated),_flag(present_at_end)
    if present and not played:
        raise ValueError("A surviving board unit must have participated")
    return {"experience":int(played)+int(present)}


RULES = {
 "m.temporary_arms_crew":selected,"m.temporary_arms_setup":setup,"m.temporary_arms_kit":temporary_kit,
 "m.temporary_arms_sites":place,"m.temporary_arms_table":lookup,"m.temporary_arms_pickup":loot,
 "m.temporary_arms_supply":after_use,"m.temporary_arms_drop":drop,"m.temporary_arms_result":result,
 "m.temporary_arms_sale":sale,"m.temporary_arms_experience":experience,
}
