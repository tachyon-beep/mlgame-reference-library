"""Regional grouping and income for the superseded area campaign only."""
from .cachebattle import _flag
from .progression import _LINE_OPTIONS, _line_upgrade, upgrade_price, purchase_upgrade
from .holdings import _roll
from .n147 import _advance, _pair, _rolloff
from .ambush import _count, _unit_ids


def region_assignment(*, rosters, assignments=None):
    ids = _unit_ids(rosters)
    if len(ids) < 2:
        raise ValueError("Supply at least two participating rosters")
    multi = len(ids) > 8
    result = {"multiple_regions_recommended": multi}
    if assignments is None:
        if multi:
            return {**result, "request": "manager_assigns_regions", "ideal_size": [4, 8]}
        assignments = {key: "region_1" for key in ids}
    if set(assignments) != set(ids) or any(not isinstance(v, str) or not v for v in assignments.values()):
        raise ValueError("Assign every roster exactly one named region")
    sizes = {}
    for key in ids:
        region = assignments[key]
        sizes[region] = sizes.get(region, 0) + 1
    return {**result, "assignments": dict(assignments), "sizes": sizes}


def interregion_battle(*, assignments, first, second):
    if first == second:
        raise ValueError("Supply two distinct opposing rosters")
    local = assignments[first] == assignments[second]
    return {"battle_permitted": True, "can_expand_area": local,
            "standing_effect": "local" if local else "reduced"}


def cycle_income(*, cycle, area_size, already_collected=False, event="cycle_start", timing="overview"):
    if event not in {"cycle_start", "first_battle_settlement", "later_battle_settlement"}:
        raise ValueError("Unknown cycle event")
    if timing not in {"overview", "battle_sequence"}:
        raise ValueError("Choose the applicable historical collection timing")
    if _count(cycle) < 1 or type(already_collected) is not bool:
        raise ValueError("Supply a positive cycle number and collection flag")
    area = _count(area_size)
    at_collection = event == ("cycle_start" if timing == "overview" else "first_battle_settlement")
    due = cycle > 1 and not already_collected and at_collection
    return {"collect_now": due, "base_income": 10 * area if due else 0}


def pre_battle(*, completed, both_present):
    return _advance(("advancements_then_hires", "scenario", "board", "cards", "crew", "deploy"),
                    completed, both_present)


def buying_order(*, ratings, interested, stage, pairs=None, winner_goes_first=None):
    if stage not in {"advancement", "hire"}:
        raise ValueError("Unknown purchase stage")
    a, b = (_count(v) for v in _pair(ratings))
    willing = [i for i, flag in enumerate(_pair(interested)) if _flag(flag)]
    if len(willing) < 2:
        return {"order": willing}
    if a != b:
        first = int(a < b)
    elif stage == "hire":
        return {"unresolved": "equal_rating_hire_priority"}
    else:
        winner = _rolloff(pairs)
        if winner is None:
            return {"request": "roll_off_pair"}
        if winner_goes_first is None:
            return {"request": "choose_first_or_second", "chooser": winner}
        first = winner if _flag(winner_goes_first) else 1 - winner
    return {"order": [first, 1 - first]}


def scenario(*, faces, ratings, asymmetric=False, pairs=None):
    total = _roll(faces, 2)
    a, b = (_count(v) for v in _pair(ratings))
    if 4 <= total <= 6:
        return {"scenario": "scenario.open_presence", "chooser": None}
    if a == b:
        chooser = _rolloff(pairs)
        if chooser is None:
            return {"request": "roll_off_pair"}
    else:
        chooser = int(a < b) if total <= 3 else int(a > b)
    return {"scenario": "participant_choice", "chooser": chooser,
            "attacker": chooser if _flag(asymmetric) else None}


RULES = {"m.legacy_region_assignment": region_assignment, "m.legacy_interregion_battle": interregion_battle,
         "m.legacy_cycle_income": cycle_income}

RULES.update({"m.legacy_pre_battle": pre_battle, "m.legacy_buying_order": buying_order,
              "m.legacy_scenario": scenario})


_SKILL_GROUPS = {"mobility", "physical", "contact", "concealment", "resolve", "command", "ranged", "logistics"}


def skill_access(*, role, group, listed_tier):
    if role not in {"t.commander", "t.deputy", "t.trainee", "t.specialist"} or group not in _SKILL_GROUPS:
        return {"eligible": False}
    if listed_tier not in {"primary", "secondary", "other"}:
        raise ValueError("Supply the access tier of the selected roster and role")
    officers = {"t.commander": "primary", "t.deputy": "secondary"}
    return {"eligible": True, "tier": officers[role] if group == "command" and role in officers else listed_tier}


def chosen_upgrade(*, role, choice, experience, value, advancements, current=None, base=None, skill_set=None,
                   owned_skills=None, chosen_skill=None, dice=None, founding_skill_recorded=False):
    """Keep the roster count intact when omitting an officer's founding skill from the price."""
    count = _count(advancements)
    founding = _flag(founding_skill_recorded)
    if founding and (count == 0 or role not in {"t.commander", "t.deputy"}):
        raise ValueError("A recorded founding skill requires an officer and a positive count")
    surcharge = 0 if role == "t.trainee" else 2 * (count - int(founding))
    quote = upgrade_price(choice, role)
    if not quote["eligible"]:
        return {"applied": False, "reason": "ineligible_role"}
    if _count(experience) < quote["base_experience"] + surcharge:
        return {"applied": False, "reason": "insufficient_experience"}
    if skill_set is not None:
        from .skill_data import groups
        group = skill_set.get("group")
        if group is None:
            group = next((name for name, slots in groups().items()
                          if [slot["id"] for slot in slots] == skill_set.get("skills")), None)
        access = skill_access(role=role, group=group, listed_tier=skill_set["tier"])
        if not access["eligible"]:
            return {"applied": False, "reason": "ineligible_set"}
        skill_set = {**skill_set, "group": group, "tier": access["tier"]}
    result = purchase_upgrade(role, choice, experience - surcharge, value, count, current=current,
                              base=base, skill_set=skill_set, owned_skills=owned_skills,
                              chosen_skill=chosen_skill, dice=dice)
    result.pop("purchases_for_rating", None)
    return result


def line_upgrade(*, experience, value, dice, ratings, base_ratings, selected_rating=None,
                 role="t.line_member", editorial=False):
    options = dict(_LINE_OPTIONS)
    if _flag(editorial):
        options.update({3: _LINE_OPTIONS[8], 4: _LINE_OPTIONS[8],
                        8: _LINE_OPTIONS[3], 9: _LINE_OPTIONS[3]})
    increases = {3: 5, 4: 5, 5: 30, 6: 30, 7: 10, 8: 20, 9: 20, 10: 10, 11: 10}
    return _line_upgrade(True, experience, value, dice, ratings, base_ratings, selected_rating,
                         role, options=options, value_by_total=increases)


RULES.update({"m.legacy_chosen_upgrade": chosen_upgrade, "m.legacy_line_upgrade": line_upgrade})


def assistance(*, first_battle_of_cycle, petition, own_rating, other_ratings, faces=None,
               reward_faces=None):
    if not _flag(first_battle_of_cycle) or not _flag(petition):
        return {"roll": False}
    if faces is None:
        return {"request": "two_d6"}
    own = _count(own_rating)
    total = _roll(faces, 2) + min(3, sum(_count(n) > own for n in other_ratings))
    if total == 2:
        return {"total": total, "must_remove_one_of": ["trainee", "line_member"]}
    if total <= 5:
        return {"total": total, "award": None}
    if total <= 8:
        if reward_faces is None:
            return {"total": total, "request": "equipment_budget_two_d6"}
        return {"total": total, "founding_list_equipment_budget": 10 * _roll(reward_faces, 2)}
    if total <= 10:
        return {"total": total, "optional_free_recruit": "trainee", "equipment_paid_normally": True}
    if total <= 12:
        return {"total": total, "apply": "m.assistance_training"}
    if reward_faces is None:
        return {"total": total, "request": "deputy_experience_two_d6"}
    return {"total": total, "optional_free_recruit": "deputy", "equipment_budget": 150,
            "experience": _roll(reward_faces, 2)}


RULES["m.legacy_assistance"] = assistance


def organization(*, participant_rosters, manager, organizers_roster_advantage=False):
    roster_ids = _unit_ids(list(participant_rosters.values()))
    if not manager:
        raise ValueError("Designate the campaign manager")
    return {"can_begin": len(roster_ids) >= 2 and not _flag(organizers_roster_advantage),
            "recommended_participation": len(roster_ids) >= 6, "manager": manager}


def schedule(*, cycles, duration, boundaries_announced):
    count = _count(cycles)
    if count < 1 or not duration:
        raise ValueError("Supply the chosen number and length of cycles")
    return {"ready": _flag(boundaries_announced), "within_suggested_initial_range": 4 <= count <= 6,
            "target_battles_per_participant_per_cycle": [1, 2], "after_last_cycle": "regional_final_then_break"}


def founding(*, members, equipment_spend, initial_member_spend):
    spent = _count(equipment_spend) + _count(initial_member_spend)
    if spent > 1000:
        return {"eligible": False}
    entries = {}
    for key, member in members.items():
        officer = member["role"] in {"commander", "deputy"}
        entries[key] = {"experience": 0, "advancements": int(officer), "founding_skill_recorded": officer,
                        "recovering": False, "held_by": None}
    return {"eligible": True, "members": entries, "rating": sum(_count(m["equipped_value"]) for m in members.values()),
            "standing": 1, "area": 1, "special_sites": [], "reserve_currency": 1000 - spent}


RULES.update({"m.legacy_organization": organization,"m.legacy_schedule": schedule,"m.legacy_founding": founding})

RULES["m.legacy_skill_access"] = skill_access
