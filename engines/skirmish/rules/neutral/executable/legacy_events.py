"""Optional historical events. The digits identify source-table coordinates."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .holdings import _roll
from .rounds import d6
from .scenarios import _d3


def _half(value):
    value = _count(value)
    return value / 2 if value % 2 else value // 2


def event11(*, area_faces, site_faces, new_count_face):
    return {"area_delta": _roll(area_faces, 2) - 7,
            "lose_site_instances": [s for s, f in site_faces.items() if d6(f) == 6],
            "new_random_sites": _d3(new_count_face), "draw_rule": "m.legacy_site_draw"}


def event12(*, faces, board, count_face=None, random_tiles=None, on_affected_surface=False, incapacitated=False):
    if _roll(faces, 2) < 7:
        return {"active": False}
    if board not in {"open", "walled"}:
        raise ValueError("Supply the board format")
    result = {"active": True, "all_ground": board == "open"}
    if board == "walled":
        if count_face is None:
            return {**result, "request": "d3"}
        count = 1 + _d3(count_face)
        if random_tiles is None:
            return {**result, "draw_distinct_tiles": count}
        if len(_unit_ids(random_tiles)) != count:
            raise ValueError("Supply the randomly drawn tiles")
        result["tiles"] = random_tiles
    affected = _flag(on_affected_surface)
    return {**result, "resistance_adjustment": -int(affected), "remove": affected and _flag(incapacitated)}


def event13(*, faces, breathing_equipment):
    active = _roll(faces, 2) >= 7
    return {"visibility_cap": 24 if active else None, "ranged_hit_modifier": -int(active),
            "second_move_allowed": not active or _flag(breathing_equipment)}


def event14():
    return {"market_visit": False, "founding_list_purchases": True, "area_income": False,
            "special_site_benefits": False, "area_work_duty": False}


def event15(*, faces, funds_after_sales, pay, opponent_marked):
    price = 20 * _roll(faces, 3)
    funds = _count(funds_after_sales)
    marked = not _flag(pay) or funds < price
    return {"demand": price, "marked": marked, "funds": funds if marked else funds-price,
            "may_buy_equipment_or_recruit": not marked,
            "extra_general_cards": int(not marked and _flag(opponent_marked))}


def event16():
    return {"second_move_allowed": False, "charge_extra_distance": 0,
            "remove_burning_property_from_weapons_and_ammunition": True}


def event21(*, already_dark, face):
    dark = _flag(already_dark)
    return {"dark_this_round": d6(face) < 4 if dark else d6(face) == 6}


def category(faces):
    total = _roll(faces, 2)
    return ("contact_and_sidearms", "basic_ranged", "special_ranged", "heavy_ranged")[(total-2)//2] if total < 10 else {
        10: "thrown", 11: "armour_and_fields", 12: "gear_and_prestige"}[total]


def event22(*, faces, item_category, listed_price):
    selected = category(faces)
    if item_category != selected:
        return {"category": selected, "affected": False}
    return {"category": selected, "affected": True, "rarity": 10, "founding_list_purchase": False,
            "market_sale_price": 2 * _count(listed_price)}


RULES = {"m.legacy_event_" + fn.__name__[-2:]: fn for fn in
         (event11, event12, event13, event14, event15, event16, event21, event22)}


def event23(*, hiring_cost, lasting_injuries):
    return {"trainee_recruitment": False, "recruit_site_grants_trainee": False,
            "optional_sale_income": 2 * _count(hiring_cost) - 5 * _count(lasting_injuries)}


def event24(*, event, face=None, retain=False, marked=False, close_combat_removal=False,
            rescue_failed_or_declined=False, member_value=0):
    if event == "crew_selection":
        detained = d6(face) == 6
        return {"miss_this_game": detained and not _flag(retain), "marked_to_cycle_end": marked or (detained and retain)}
    if event == "removed":
        return {"immediate_capture": _flag(marked) and _flag(close_combat_removal)}
    if event == "sell":
        allowed = _flag(marked) and _flag(rescue_failed_or_declined)
        return {"may_sell_event_captive": allowed, "sale_value": _count(member_value) if allowed else None}
    raise ValueError("Unknown event operation")


def event25():
    return {"use_each_battle": "m.isolation_event"}


def event26(*, passed_supply_check, abundant, scarce):
    return {"reroll_supply_check": _flag(passed_supply_check), "abundant": False,
            "scarce": _flag(scarce) or not _flag(abundant)}


def event31(*, roster, random_member, in_crew, ranged_target=None):
    if random_member not in _unit_ids(roster):
        raise ValueError("Supply the random roster member marked for this cycle")
    present = random_member in _unit_ids(in_crew)
    return {"opponent_may_field_free_tracker": present,
            "tracker_ranged_target_permitted": present and ranged_target == random_member}


def event32(*, missed_game_recovering, face=None):
    if not _flag(missed_game_recovering):
        return {"check": False}
    return {"check": True, "clear_absence": d6(face) >= 4}


def event33(*, base_cost, side_failed_morale):
    return {"base_hire_cost": _half(base_cost), "remove_hire_from_board": _flag(side_failed_morale)}


def event34(*, role, already_used, risk_face, pay_face):
    if role not in {"line_member", "specialist"} or _flag(already_used):
        return {"permitted": False}
    return {"permitted": True, "income": 10 * d6(pay_face), "roll_lasting_injury": d6(risk_face) == 6}


def event35(*, hiring_cost, died_from_removal_or_failed_treatment):
    eligible = _flag(died_from_removal_or_failed_treatment)
    return {"may_sell": eligible, "value": _count(hiring_cost) if eligible else None}


def event36(*, ordinary_area_gain, stolen, role, hiring_cost):
    gain = _count(ordinary_area_gain)
    return {"area_gain": gain + int(gain > 0 and not _flag(stolen)),
            "hiring_cost": _count(hiring_cost) - (10 if role in {"line_member", "trainee"} else 0)}


def event41(*, count_face, crew, random_members, command_checks, recovered=()):
    from .checks import characteristic
    selected = _unit_ids(random_members)
    if len(selected) != _d3(count_face) or not set(selected) <= set(_unit_ids(crew)):
        raise ValueError("Supply the random crew members")
    if set(command_checks) != set(selected):
        raise ValueError("Each selected member must check command")
    affected = [u for u in selected if not characteristic("t.command", **command_checks[u])["passed"]]
    return {"confused_to_recovery": [u for u in affected if u not in recovered]}


RULES.update({"m.legacy_event_" + fn.__name__[-2:]: fn for fn in
              (event23, event24, event25, event26, event31, event32, event33, event34, event35, event36, event41)})


def event42(*, faces, item_category, rarity, price):
    selected = category(faces)
    if item_category != selected:
        return {"category": selected, "affected": False}
    return {"category": selected, "affected": True, "rarity": _count(rarity)-2, "price": _half(price)}


def event43(*, event, eligible_line_member=False, eligible_death=False, attempt_face=None, pay_face=None):
    if event == "duty":
        return {"income": 10 if _flag(eligible_line_member) else 0}
    if event != "claim" or not _flag(eligible_death):
        return {"eligible": False}
    return {"eligible": True, "currency_adjustment": (10 if d6(attempt_face) < 6 else -10) * d6(pay_face)}


def event44(*, event, owns_provisioner=False, face, role=None):
    if event == "recovery":
        return {"clear_recovery": d6(face) >= (5 if _flag(owns_provisioner) else 6)}
    if event == "duty" and role == "commander":
        return {"next_game_morale_modifier": -2 if d6(face) == 6 else 0}
    return {"permitted": False}


def event45(*, original_rarity):
    rarity = _count(original_rarity)
    return {"common": rarity <= 7, "modified_rarity": rarity - 1}


def event46(*, affiliations_present, random_pair, victor, defeated, pay_face=None):
    if len(_unit_ids(random_pair)) != 2 or not set(random_pair) <= set(affiliations_present):
        raise ValueError("Supply two distinct randomly selected participating affiliations")
    earned = {victor, defeated} == set(random_pair)
    return {"standing_gain": 2 if earned else 0, "income": 10 * d6(pay_face) if earned else 0}


def event51(*, selected_member=None):
    return {"gain_site": "m.legacy_site_recruit_income" if selected_member is not None else None,
            "unavailable_this_cycle": selected_member}


def event52(*, standings_gained, ratings, count_face=None, chosen_items=None):
    if not standings_gained or set(standings_gained) != set(ratings):
        raise ValueError("Supply cycle gains and ratings for all participants")
    ranks = {k: (_count(v), _count(ratings[k])) for k, v in standings_gained.items()}
    best = max(ranks.values())
    tied = [k for k, v in ranks.items() if v == best]
    if len(tied) != 1:
        return {"unresolved_tie": tied}
    if count_face is None:
        return {"winner": tied[0], "request": "d3"}
    count = _d3(count_face) + 1
    if chosen_items is None:
        return {"winner": tied[0], "choose_items": count, "budget": 250}
    if len(chosen_items) != count or sum(_count(i["price"]) for i in chosen_items) > 250:
        return {"winner": tied[0], "legal_selection": False}
    return {"winner": tied[0], "free_items": [i["item"] for i in chosen_items]}


def event53(*, selected_member_values):
    return {"remove_members": list(selected_member_values), "income": sum(map(_count, selected_member_values.values()))}


def event54(*, injuries, selected=None):
    counts = {k: _count(v) for k, v in injuries.items()}
    high = max(counts.values(), default=0)
    if high == 0:
        return {"applies": False}
    leaders = [k for k, v in counts.items() if v == high]
    if len(leaders) == 1 and selected is None:
        selected = leaders[0]
    if selected not in leaders:
        return {"choose_one": leaders}
    return {"retire": selected, "gain_trainee": True, "equipment_budget": 20}


RULES.update({"m.legacy_event_" + fn.__name__[-2:]: fn for fn in
              (event42, event43, event44, event45, event46, event51, event52, event53, event54)})


def event55(*, face=None, already_barred=False, eligible_medical_escort=True):
    if _flag(already_barred) or not _flag(eligible_medical_escort):
        return {"eligible": False}
    value = d6(face)
    return {"eligible": True, "cost": 0, "recovery": value == 1, "fully_heal": 2 <= value <= 5, "remove_member": value == 6,
            "bar_roster_for_cycle": value == 6, "next_battle_strength_resistance_reserve_bonus": int(2 <= value <= 5)}


def event56(*, role, ratings, faces, survived=None, experience_faces=None, value=0):
    from .checks import characteristic
    if role not in {"trainee", "line_member", "specialist"}:
        return {"eligible": False}
    failures = sum(not characteristic(k, ratings[k], [faces[k]])["passed"]
                   for k in ("t.ranged_accuracy", "t.contact_accuracy", "t.reflex"))
    for k in ("t.strength", "t.resistance"):
        face = d6(faces[k])
        failures += int(face == 6 or face > _count(ratings[k]))
    out = {"hits": failures, "strength": 4, "damage_each": 1, "incapacitated_counts_as_removed": True}
    if failures and survived is None:
        return {**out, "request": "resolve_hits_and_lasting_injuries"}
    if failures and not _flag(survived):
        return {**out, "experience": 0}
    if experience_faces is None:
        return {**out, "request": "two_d6_experience"}
    return {**out, "experience": _roll(experience_faces, 2), "remove_member": failures == 0,
            "compensation": _count(value) if failures == 0 else 0}


def event61(*, nearest_panicked=None):
    from .ambush import _distance
    nearby = nearest_panicked is not None and _distance(nearest_panicked) <= 3
    return {"composure_roll_modifier": -1, "command_skills_permitted": not nearby,
            "officer_group_activation_permitted": not nearby}


def event62(*, crew, random_member, resolve_rating, resolve_faces, ability_face=None):
    from .checks import characteristic
    from .harvest import power
    if random_member not in _unit_ids(crew):
        raise ValueError("Select one random crew member")
    if not characteristic("t.resolve", resolve_rating, resolve_faces)["passed"]:
        return {"member": random_member, "command_target_increase": 2, "composure_target_increase": 2}
    if ability_face is None:
        return {"member": random_member, "request": "d6_for_temporary_ability"}
    return {"member": random_member, "ability_for_game": power(ability_face)["rule"]}


def event63(*, rosters, event, side, income=0, source=None, role=None,
            reasoning=None, check_faces=None, pay_faces=None):
    from .checks import characteristic
    ranks = {k: (_count(v["rating"]), _count(v["standing"])) for k, v in rosters.items()}
    if side not in ranks:
        raise ValueError("Choose a participating side")
    best = max(ranks.values())
    leaders = [k for k, v in ranks.items() if v == best]
    if len(leaders) > 1:
        return {"unresolved_tie": leaders}
    target = leaders[0]
    if event == "income":
        reduced = side == target and source in {"special_site", "area_work_duty"}
        return {"investigated": target, "income": _half(income) if reduced else _count(income)}
    if event != "inform":
        raise ValueError("Unknown operation")
    if side == target or role != "commander":
        return {"permitted": False}
    passed = characteristic("t.reasoning", reasoning, check_faces)["passed"]
    return {"permitted": True, "income": 10 * _roll(pay_faces, 2) if passed else 0}


def event64(*, count_face, roster, random_members, resistances, faces):
    chosen = _unit_ids(random_members)
    if len(chosen) != _d3(count_face) + 1 or not set(chosen) <= set(_unit_ids(roster)):
        raise ValueError("Supply the random roster members")
    absent = []
    for k in chosen:
        die = d6(faces[k])
        if die == 6 or die > _count(resistances[k]):
            absent.append(k)
    return {"unavailable_for_cycle": absent, "suspended_sites": ["m.legacy_site_recruit_income",
            "m.legacy_site_standing_income", "m.legacy_site_risk_income"]}


def event65(*, existing_profile=None, offer=None, cycle_ending=False):
    abundant = existing_profile in {"m.profile_catalogue_burning", "m.profile_catalogue_strength_four_template",
                                    "m.profile_catalogue_strong_burning_template"}
    result = {"gain_abundant": abundant}
    if offer is None:
        return result
    profiles = {"temporary_projector": (60, "template", 6, ["burning", "template", "unstable"]),
                "temporary_thrown": (30, "three_times_strength", 4, ["area_3", "burning", "thrown"])}
    cost, reach, supply, properties = profiles[offer]
    return {**result, "market_price": cost, "range": reach, "short_range": None,
            "accuracy_modifiers": [None, None], "strength": 3, "penetration": 0, "damage": 1,
            "supply_target": supply, "properties": properties, "remove_from_card": _flag(cycle_ending)}


def choose_event(*, enabled, chosen=None, faces=None):
    if not _flag(enabled):
        return {"active": False}
    if chosen is None and faces is None:
        return {"request": "d66_or_manager_choice"}
    if chosen is None:
        if len(faces) != 2:
            raise ValueError("Supply tens then units")
        code = 10 * d6(faces[0]) + d6(faces[1])
    else:
        if type(chosen) is not int:
            raise ValueError("Supply one event code")
        code = 10 * d6(chosen // 10) + d6(chosen % 10)
    return {"apply_for_cycle": "m.legacy_event_" + str(code)}


def event66(*, ordered_rolls):
    needed = 2
    selected = []
    for faces in ordered_rolls:
        if needed == 0:
            raise ValueError("Extra draws after the required results")
        rule = choose_event(enabled=True, faces=faces)["apply_for_cycle"]
        if rule == "m.legacy_event_66":
            needed += 1
        else:
            selected.append(rule)
            needed -= 1
    return {"apply": selected, "additional_d66_needed": needed}


RULES.update({"m.legacy_event_" + fn.__name__[-2:]: fn for fn in
              (event55, event56, event61, event62, event63, event64, event65, event66)})
RULES["m.legacy_event_selection"] = choose_event
