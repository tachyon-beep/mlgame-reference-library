"""Changing-resource campaign administration. One and two identify the opposing allegiances.

Supply random selections as drawn IDs, game distances in inches and die faces as
integers. The row lookup returns a canonical procedure; its inputs depend on the
timing of that particular effect.
"""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .holdings import _roll
from .lasting import persistent_table
from .n137 import downtime, founding_budget, initial_members, valuations
from .rounds import d6

_ONE, _TWO, _FREE = "one", "two", "unaligned"
_ROWS = {
    _ONE: ("m.scarcity_bonus_reward", "m.conflict_rank_bonus", "m.conflict_double_capture",
           "m.conflict_attack_bonus", "m.conflict_reduced_care", "m.conflict_line_discount"),
    _TWO: ("m.conflict_resupply_shortage", "m.conflict_panic_conversion", "m.conflict_injury_risk",
           "m.conflict_death_yield", "m.conflict_attack_bonus", "m.conflict_crew_hunger"),
}
_INJURIES = {46: "m.conflict_priority_change", 51: "m.conflict_first_action", 52: "m.conflict_sensor_change",
             53: "m.conflict_item_change", 54: "m.conflict_charge_change", 55: "m.conflict_protection_change",
             56: "m.conflict_recovery_change"}


def _d3(value):
    if type(value) is not int or not 1 <= value <= 3:
        raise ValueError("Expected a D3 face")
    return value


def _alignment(value):
    if value not in (_ONE, _TWO, _FREE):
        raise ValueError("Unknown roster allegiance")
    return value


def setup(*, participant_ids, founded, allegiance_by_side, manager, dates_shared, previous_rosters_allowed=False):
    sides = _unit_ids(participant_ids)
    if manager not in sides or not set(_unit_ids(founded)) <= set(sides) or not set(allegiance_by_side) <= set(sides):
        raise ValueError("The moderator and listed rosters must be participating players")
    missing = [x for x in sides if x not in founded or x not in allegiance_by_side]
    chosen = {_alignment(value) for value in allegiance_by_side.values()}
    return {"ready": bool(sides) and not missing and _flag(dates_shared), "missing": missing,
            "both_allegiances_represented": {_ONE, _TWO} <= chosen,
            "previous_rosters_allowed": _flag(previous_rosters_allowed)}


def found(*, side, template, allegiance, members, reserve_items, composition_legal, holding_ids):
    if not _flag(composition_legal) or not alignment(template=template, chosen=allegiance)["permitted"]:
        return {"permitted": False}
    if len(_unit_ids(holding_ids)) != 3:
        raise ValueError("Identify the home and two additional holdings by unique instance IDs")
    _unit_ids([*reserve_items, *(i for m in members for i in m["items"])])
    equipment_costs = [_count(v) for v in reserve_items.values()]
    equipment_costs.extend(_count(v) for m in members for v in m["items"].values())
    prices = [_count(m["base_value"]) for m in members]
    budget = founding_budget(mode="other_campaign", limit=1000, eligible_member_costs=prices,
                             eligible_equipment_costs=equipment_costs)
    if not budget["permitted"]:
        return {"permitted": False}
    rated = [{k: m[k] for k in ("base_value", "items", "sets")} for m in members]
    total = valuations(members=rated, reserve_currency=budget["reserve"], reserve_item_values=list(reserve_items.values()),
                       alternate_set_reading="all_carried_items")
    rows = initial_members([dict(id=m["id"], role=m["role"], value=m["base_value"] +
                                max(sum(m["items"][item] for item in card) for card in m["sets"])) for m in members])
    for row in rows:
        row.update(starving=False, alterations=[])
    return {"permitted": True, "side": side, "template": template, "allegiance": allegiance, "members": rows,
            "individual_cards": [r["id"] for r in rows], "reserve_currency": budget["reserve"],
            "roster_rating": total["rating"], "standing": 1, "reserve_items": dict(reserve_items),
            "wealth":total["wealth_from_recorded_member_costs"],
            "holdings": {key: "intact" for key in _unit_ids(holding_ids)}, "track_rations": True}


def alignment(*, template, chosen):
    _alignment(chosen)
    starts = {"roster_113": [_ONE], "roster_132": [_ONE], "roster_122": [_TWO], "roster_125": [_TWO]}
    permitted = starts.get(template, [_ONE, _TWO, _FREE])
    return {"permitted": chosen in permitted, "choices": permitted}


def switch(*, enabled, allegiance, already_switched, transformed_members, voluntary_returns):
    current = _alignment(allegiance)
    changed = False
    if _flag(enabled) and not _flag(already_switched) and current != _FREE:
        members = transformed_members if current == _ONE else voluntary_returns
        changed = len(_unit_ids(members)) >= 3
    return {"allegiance": (_TWO if current == _ONE else _ONE) if changed else current,
            "changed": changed, "locked_against_return": bool(already_switched or changed)}


def benefit_crew(*, allegiance, role, scenario_limit, exercise=True):
    entitled = (_alignment(allegiance), role) in {(_ONE, "defender"), (_TWO, "attacker")}
    if role not in {"attacker", "defender", "symmetric"}:
        raise ValueError("Unknown role")
    extra = entitled and (allegiance == _TWO or _flag(exercise))
    return {"extra": int(extra), "limit": None if scenario_limit is None else _count(scenario_limit) + int(extra)}


def reward_reroll(*, allegiance, scenario_currency, dice, replacements=None, die_sizes=None):
    sizes = [6]*len(dice) if die_sizes is None else die_sizes
    if len(sizes) != len(dice) or any(type(n) is not int or n < 2 for n in sizes):
        raise ValueError("Supply the size of each reward die")
    def face_value(value, size):
        if type(value) is not int or not 1 <= value <= size:
            raise ValueError("Face outside the range of the reward die")
        return value
    faces = [face_value(v, n) for v, n in zip(dice, sizes)]
    replacements = [] if replacements is None else replacements
    if _alignment(allegiance) != _ONE or not _flag(scenario_currency):
        return {"permitted": False, "faces": faces}
    changed = set()
    for selection in replacements:
        i = _count(selection["index"])
        if i in changed or i >= len(faces):
            raise ValueError("Choose distinct indices from the original reward dice")
        faces[i] = face_value(selection["face"], sizes[i])
        changed.add(i)
    return {"permitted": True, "faces": faces}


def extra_resource(*, allegiance, resource, scenario_awarded):
    _alignment(allegiance)
    if resource not in {"rations", "standing"}:
        raise ValueError("Unknown benefit resource")
    applies = _flag(scenario_awarded) and (allegiance, resource) in {(_TWO,"rations"),(_FREE,"standing")}
    return {"extra": int(applies)}


def leader_xp(*, allegiance, commander_participated, commander_became_casualty, face=None):
    if _alignment(allegiance) != _FREE or not _flag(commander_participated) or _flag(commander_became_casualty):
        return {"extra_experience": 0}
    return {"request": "d3"} if face is None else {"extra_experience": _d3(face)}


def phase(*, week):
    if type(week) is not int or not 1 <= week <= 7:
        raise ValueError("Baseline schedule uses weeks 1–7")
    p = "early" if week <= 3 else "break" if week == 4 else "late"
    return {"phase": p, "active_week_yield": p != "break", "override_advantage": _ONE if week == 1 else _TWO
            if week == 5 else None, "activate_late_modules": week == 5}


def weekly_yield(*, state, intact, deteriorated, active_modules):
    if state not in {"intact", "deteriorated"}:
        raise ValueError("Unknown holding state")
    enabled = set(_unit_ids(active_modules))
    benefits = intact if state == "intact" else deteriorated
    return {"grants": [dict(row) for row in benefits if row.get("requires") is None or row["requires"] in enabled]}


def decay(*, phase, old_advantage, new_advantage, holdings, chosen=None, reading=None):
    if phase not in {"early", "break", "late"} or old_advantage not in _ROWS or new_advantage not in _ROWS:
        raise ValueError("Expected an ordinary phase and two allegiance identifiers")
    pool = [key for key, state in holdings.items() if state == "intact"]
    if phase != "early" or new_advantage != _TWO:
        return {"holding_states": dict(holdings)}
    if old_advantage == new_advantage:
        if reading is None:
            return {"unresolved": "advantage_gained_or_retained"}
        if reading == "only_changed":
            return {"holding_states": dict(holdings)}
        if reading != "also_retained":
            raise ValueError("Unknown interpretation of gains advantage")
    if not pool:
        return {"holding_states": dict(holdings), "no_intact_holding": True}
    if chosen is None:
        return {"request": "choose_holding", "eligible": pool}
    if chosen not in pool:
        raise ValueError("Choose an intact controlled holding")
    return {"holding_states": {**holdings, chosen: "deteriorated"}}


def battle_modifier(*, advantage, face):
    if advantage not in _ROWS:
        raise ValueError("Choose the advantage holder for this week")
    rule = _ROWS[advantage][d6(face)-1]
    args = {"kind": "ranged" if advantage == _ONE else "contact_trait"} if rule == "m.conflict_attack_bonus" else {}
    return {"rule": rule, "arguments": args}


def rank_bonus(*, enemy_removed, target_rank):
    return {"extra_experience": int(_flag(enemy_removed) and target_rank in {"commander", "deputy"})}


def double_capture(*, winner, successful_capture_check, eligible_ids, selected=None):
    eligible = _unit_ids(eligible_ids)
    if not _flag(winner) or not _flag(successful_capture_check):
        return {"additional_selection": False}
    if len(eligible) < 2:
        return {"additional_selection": False, "available": eligible}
    if selected is None:
        return {"request": "select_two_or_use_ordinary_capture", "eligible": eligible}
    picked = _unit_ids(selected)
    if len(picked) != 2 or not set(picked) <= set(eligible):
        raise ValueError("Choose two different eligible members")
    return {"captured": picked}


def attack_bonus(*, kind, directly_removed_enemies, used_ranged_weapon, used_contact_trait):
    if kind not in {"ranged", "contact_trait"}:
        raise ValueError("Unknown condition for this table entry")
    match = _flag(used_ranged_weapon) if kind == "ranged" else _flag(used_contact_trait)
    return {"extra_experience": _count(directly_removed_enemies) if match else 0}


def reduced_care(*, altered_injury_active, face=None):
    if _flag(altered_injury_active):
        return {"fee": 0}
    return {"request": "d6"} if face is None else {"fee": 10*d6(face), "resource": "currency"}


def line_discount(*, line_equivalent, hire_substep, usual_fee):
    fee = _count(usual_fee)
    return {"fee": (fee+1)//2 if _flag(line_equivalent) and _flag(hire_substep) else fee}


def shortage(*, late_phase, item_prices=None, salvage_rolls=None):
    if _flag(late_phase):
        count = _count(salvage_rolls)
        if count == 0:
            return {"salvage_rolls": 0, "shortfall": 1}
        return {"salvage_rolls": count-1,"shortfall":0}
    return {"item_prices": [_count(n)+10 for n in item_prices]}


def panic_conversion(*, broken, resolve_rating=None, faces=None):
    if not _flag(broken):
        return {"requires_check": False}
    if faces is None:
        return {"request": "resolve_check"}
    passed = characteristic("t.resolve", resolve_rating, faces)["passed"]
    return {"ordinary_rally": passed, "clear_panic": not passed, "loss_of_control_until_battle_end": not passed}


def injury_risk(*, event, faces):
    if event == "end_incapacitated":
        return {"casualty": _roll(faces, 1) <= 3}
    if event == "alteration_risk":
        if len(faces) != 2:
            raise ValueError("Supply two D6")
        return {"base_face": max(map(d6,faces))}
    raise ValueError("Unknown injury-risk event")


def death_yield(*, killed_by_lasting_table, hunger_active, faces):
    n = len(_unit_ids(killed_by_lasting_table))
    if len(faces) != n:
        raise ValueError("Supply one D6 per qualifying permanent death")
    return {"currency": 10*sum(d6(face) for face in faces), "additional_rations": n if _flag(hunger_active) else 0}


def crew_hunger(*, crew_ids, hunger_active, selected=None, face=None):
    pool = _unit_ids(crew_ids)
    if _flag(hunger_active) and face is None:
        return {"request": "d3"}
    n = _d3(face) if hunger_active else 1
    if n > len(pool):
        return {"unresolved": "draw_exceeds_crew", "requested": n, "available": len(pool)}
    if selected is None:
        return {"request": "random_members","count": n}
    chosen = _unit_ids(selected)
    if len(chosen) != n or not set(chosen) <= set(pool):
        raise ValueError("Supply the required distinct random crew draws")
    return {"battle_strength_minus_one": [] if hunger_active else chosen,"gain_hunger": chosen if hunger_active else []}


def break_steps(*, rosters, purchases_by_side):
    if set(rosters) != set(purchases_by_side):
        raise ValueError("Supply purchases for each roster")
    costs = {}
    for side, purchases in purchases_by_side.items():
        costs[side] = 0
        for p in purchases:
            if p["kind"] not in {"member","support","template_equipment"} or not _flag(p["eligible"]):
                return {"permitted": False, "side": side}
            costs[side] += _count(p["price"])
    out = downtime(rosters=rosters, selected_recruitment_costs=costs)
    return {**out,"purchases": {s:[dict(x) for x in xs] for s,xs in purchases_by_side.items()}}


def late_access(*, action, rescue_opportunity=False):
    if action in {"list_resupply", "hire_member", "temporary_hire", "support_hire", "sell_captive"}:
        return {"permitted": False}
    if action=="consume_captive":
        return {"permitted": _flag(rescue_opportunity), "rations": int(rescue_opportunity)}
    if action=="medical_escort":
        return {"permitted": True, "fee": "D3_rations"}
    raise ValueError("Unknown late phase operation")


def salvage(*, faces, modifier=0, budget_faces=None, rank_face=None, roster_ids=None, random_member=None,
            chosen_items=None, budget_reading=None):
    total = _roll(faces,2) + _count(modifier)
    if not 2 <= total <= 12:
        return {"unresolved": "outside_salvage_table", "total": total}
    injury = total <= 5
    rank = None
    if total == 12:
        if rank_face is None:
            return {"request":"rank_d6"}
        rank = "deputy" if d6(rank_face)==6 else "line"
    if total in (10,11):
        rank = "line"
    dice = 0 if total <=3 else 3 if total <=5 else 1 if total <=9 else 2 if total <=11 else 4
    if dice and budget_faces is None:
        return {"request":"equipment_budget_d6","count":dice}
    budget = _roll(budget_faces,dice) * (1 if total<=5 else 10) if dice else 0
    if chosen_items is None and dice:
        return {"request":"choose_template_equipment","budget":budget,"maximum_items":1 if total in (6,7) else None,
                "recipient":"new_member" if rank else "reserve","rank":rank}
    selected = [] if chosen_items is None else chosen_items
    if len(selected)>1 and total in (6,7) or any(not _flag(i["template_listed"]) for i in selected):
        return {"permitted": False}
    cost = sum(_count(i["price"]) for i in selected)
    if cost>budget or selected and total<=3 or total in (6,7) and len(selected)!=1:
        return {"permitted": False}
    if total in (4,5,8,9) and cost<budget:
        if budget_reading is None:
            return {"unresolved":"exact_value_or_ceiling","rolled_value":budget,"selected_value":cost}
        if budget_reading=="exact":
            return {"permitted":False}
        if budget_reading!="ceiling":
            raise ValueError("Unknown equipment budget interpretation")
    if injury:
        pool = _unit_ids(roster_ids or [])
        if not pool:
            return {"unresolved":"no_roster_member_for_injury","total":total}
        if random_member is None:
            return {"request":"random_injury_member","eligible":pool}
        if random_member not in pool:
            raise ValueError("Injury member must be drawn from the roster")
    return {"total":total,"equipment_budget":budget,"new_rank":rank,"injured_member":random_member if injury else None,
            "equipment_to":"new_member" if rank else "reserve","items":[i["id"] for i in selected],
            "maximum_items":1 if total in (6,7) else None,"lasting_roll_due":injury}


def salvage_adjust(*, faces, adjustment):
    if type(adjustment) is not int or adjustment not in (1,2):
        raise ValueError("Choose one or two")
    total = _roll(faces,2)+adjustment
    return {"total":total,"table_result_defined":total<=12}


def ration(*, roster, rations, fed):
    members, chosen = _unit_ids(roster),_unit_ids(fed)
    balance = _count(rations)
    if not set(chosen)<=set(members) or len(chosen)>balance:
        return {"permitted":False}
    return {"permitted":True,"rations":balance-len(chosen),"starving":{m:m not in chosen for m in members}}


def convert(*, source, items, rescue_opportunity=False):
    if source not in {"captive","own_retiree","salvage_recruit"}:
        raise ValueError("Unknown ration source")
    if source=="captive" and not _flag(rescue_opportunity):
        return {"permitted":False}
    return {"permitted":True,"rations":1,"remove_member":True,
            "transfer_to_reserve":None if source=="captive" else list(_unit_ids(items))}


def hunger_strength(*, strength, starving, purpose):
    affected = {"strength_check","unarmed_attack","contact_trait_strength"}
    return {"effective_strength":_count(strength)-int(_flag(starving) and purpose in affected)}


def hunger_compulsion(*, starving, targets, maximum_charge, chosen=None, resolve_rating=None, faces=None):
    if not _flag(starving):
        return {"compelled":False}
    eligible = [t for t in targets if _flag(t["incapacitated"]) and _distance(t["distance"])<=_distance(maximum_charge)]
    _unit_ids([t["id"] for t in eligible])
    if not eligible:
        return {"compelled":False}
    if faces is None:
        return {"request":"resolve_check"}
    if characteristic("t.resolve",resolve_rating,faces)["passed"]:
        return {"compelled":False}
    if chosen is None and len(eligible)>1:
        return {"unresolved":"multiple_possible_targets","eligible":[t["id"] for t in eligible]}
    chosen = eligible[0]["id"] if chosen is None else chosen
    target = next((t for t in eligible if t["id"]==chosen),None)
    if target is None:
        raise ValueError("Target must be in range and incapacitated")
    return {"compelled":True,"target":chosen,"action":"charge_and_interact" if _flag(target["reachable"]) else "move_as_close_as_possible"}


def hunger_relief(*, starving, prone, incapacitated, opportunity, faces=None, already_used=False,
                 altered_injury_active=True, alteration_inputs=None):
    if not (_flag(starving) and _flag(prone) and _flag(incapacitated)) or opportunity not in {"fight","finish"} or _flag(already_used):
        return {"permitted":False}
    if faces is None:
        return {"request":"ordered_d66","mandatory_substitution":opportunity=="finish"}
    if len(faces)!=2:
        raise ValueError("Supply ordered 2D6")
    raw = 10*d6(faces[0])+d6(faces[1])
    if _flag(altered_injury_active) and raw in _INJURIES:
        if alteration_inputs is None:
            return {"request":"resolve_alteration_before_applying_injury","injury_code":raw,
                    "rule":"m.conflict_altered_injury"}
        result = alteration(injury_code=raw, **alteration_inputs)
        if result.get("ordinary_injury") is None:
            return {"alteration":result}
        if not result["ordinary_injury"]:
            return {"permitted":True,"clear_hunger":True,"original_result":raw,"alteration":result,
                    "remove_target":False,"target_remains_available":not result["delete_original_member"]}
    injury = persistent_table(12 if raw==11 else raw,False)
    return {"permitted":True,"clear_hunger":True,"original_result":raw,"injury":injury,"remove_target":raw>=61,
            "target_remains_available":raw<61}


def alteration(*, injury_code, source_two, weekly_advantage_two, starving, held_alterations, resistance,
               eligible_replacement_template, faces=None, higher_die_effect=False, substitute=None, replace=False):
    if type(injury_code) is not int or not (1<=injury_code//10<=6 and 1<=injury_code%10<=6):
        raise ValueError("Expected a D66 outcome")
    if injury_code not in _INJURIES:
        return {"ordinary_injury":True}
    if faces is None:
        return {"request":"risk_d6","count":2 if _flag(higher_die_effect) else 1}
    if len(faces)!=(2 if _flag(higher_die_effect) else 1):
        raise ValueError("Supply the required number of risk dice")
    total = max(map(d6,faces))+sum(_flag(i) for i in (source_two,weekly_advantage_two,starving))
    if total<6:
        return {"ordinary_injury":True,"total":total}
    held = _unit_ids(held_alterations)
    if not set(held)<=set(_INJURIES.values()) or not _count(resistance):
        raise ValueError("Supply valid existing alterations and positive resistance")
    chosen = _INJURIES[injury_code]
    if chosen in held:
        available = [v for v in _INJURIES.values() if v not in held]
        if not available:
            return {"unresolved":"no_distinct_substitute"}
        if substitute is None:
            return {"request":"choose_other_alteration","eligible":available}
        if substitute not in available:
            raise ValueError("Choose another distinct alteration")
        chosen=substitute
    new=held+[chosen]
    transformed=len(new)==resistance
    return {"ordinary_injury":False,"total":total,"alterations":new,"delete_original_member":transformed,
            "replace_with_alternate_profile":bool(transformed and _flag(eligible_replacement_template) and _flag(replace))}


def priority_change(*, eligible_members, changed_members, selected=None, removed_opposing_rank=None):
    eligible, changed = _unit_ids(eligible_members),_unit_ids(changed_members)
    first = [m for m in eligible if m in changed]
    if selected is not None and selected not in eligible:
        raise ValueError("Select an eligible unit")
    return {"priority_pool":first if first else eligible,"selection_legal":selected is None or not first or selected in first,
            "extra_experience":int(removed_opposing_rank in {"commander","deputy"})}


def first_action(*, reasoning, faces, action_face=None):
    if characteristic("t.reasoning",reasoning,faces)["passed"]:
        return {"first_action":"ordinary"}
    if action_face is None:
        return {"request":"first_action_d6"}
    f = d6(action_face)
    return {"first_action":"move" if f<=2 else "shoot_or_fight" if f<=4 else "no_action"}


def sensor_change(*, event, face=None):
    if event in {"join_group","initiate_group"}:
        return {"permitted":False}
    if event!="sentry_spot":
        raise ValueError("Unknown sensor event")
    return {"may_spot_outside_arc":True,"spot_modifier":1,"natural_one_fails":face is not None and d6(face)==1}


def item_change(*, wielding_double_handling_trait, attack_mode):
    if attack_mode not in {"contact","ranged"}:
        raise ValueError("Unknown attack type")
    return {"innate_contact_item":"m.profile_catalogue_rear_contact_penetration","can_be_disarmed":False,"can_be_destroyed":False,
            "accuracy_modifier":-int(_flag(wielding_double_handling_trait))}


def charge_change(*, movement, charging, faces=None):
    rate=_count(movement)-1
    if not _flag(charging):
        return {"movement":rate}
    if faces is None:
        return {"request":"three_d3","movement":rate}
    if len(faces)!=3:
        raise ValueError("Supply three D3 faces")
    bonus=max(map(_d3,faces))
    return {"movement":rate,"charge_bonus":bonus,"maximum_distance":rate+bonus}


def protection_change(*, ranged, range_band, armour_items, return_to_reserve=False):
    if range_band not in {"short","long","none"}:
        raise ValueError("Unknown range band")
    items=_unit_ids(armour_items)
    return {"incoming_hit_modifier":-int(_flag(ranged) and range_band=="long"),"can_wear_armour":False,
            "remove_equipped_armour":items,"add_to_reserve":items if _flag(return_to_reserve) else []}


def recovery_change(*, flesh_wounds, choose_clear):
    n=_count(flesh_wounds)
    return {"flesh_wounds":max(0,n-int(_flag(choose_clear))),"can_use_injury_dice_device":False,
            "can_use_recovery_kit":False,"can_accept_recovery_assistance":False}


RULES={
 "m.conflict_register":setup,"m.conflict_found":found,"m.conflict_alignment":alignment,"m.conflict_switch":switch,
 "m.conflict_extra_crew":benefit_crew,"m.conflict_reward_reroll":reward_reroll,"m.conflict_resource_bonus":extra_resource,
 "m.conflict_commander_experience":leader_xp,"m.scarcity_phase_schedule":phase,"m.campaign_weekly_yield":weekly_yield,
 "m.scarcity_early_decay":decay,"m.scarcity_battle_modifier":battle_modifier,"m.conflict_rank_bonus":rank_bonus,
 "m.conflict_double_capture":double_capture,"m.conflict_attack_bonus":attack_bonus,"m.conflict_reduced_care":reduced_care,
 "m.conflict_line_discount":line_discount,"m.conflict_resupply_shortage":shortage,"m.conflict_panic_conversion":panic_conversion,
 "m.conflict_injury_risk":injury_risk,"m.conflict_death_yield":death_yield,"m.conflict_crew_hunger":crew_hunger,
 "m.conflict_break":break_steps,"m.conflict_late_access":late_access,"m.scarcity_salvage_table":salvage,
 "m.skill_salvage_result_adjustment":salvage_adjust,"m.campaign_ration":ration,"m.conflict_ration_conversion":convert,
 "m.hunger_strength":hunger_strength,"m.hunger_compulsion":hunger_compulsion,"m.hunger_relief":hunger_relief,
 "m.conflict_altered_injury":alteration,"m.conflict_priority_change":priority_change,"m.conflict_first_action":first_action,
 "m.conflict_sensor_change":sensor_change,"m.conflict_item_change":item_change,"m.conflict_charge_change":charge_change,
 "m.conflict_protection_change":protection_change,"m.conflict_recovery_change":recovery_change,
}
