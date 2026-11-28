"""Optional weekly events for the changing-resource campaign (pp218–221)."""

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .holdings import _roll
from .n212 import holding_draw
from .rounds import d6
from .scenarios import _d3
from .scarcity_cycle import encounter
from .cachebattle import isolation

CODES = {
    11: "amplified_abilities",
    12: "mandatory_external",
    13: "add_asset",
    14: "air_check",
    15: "temporary_hires",
    16: "passage",
    21: "round_deadline",
    22: "empty_rations",
    23: "repeat_assistance",
    24: "wound_ignition",
    25: "heightened_alterations",
    26: "isolated_units",
    31: "bar_hires",
    32: "proxy_crew",
    33: "replace_holding",
    34: "hunger_strength",
    35: "fragile_advantage",
    36: "extra_supply_die",
    41: "contact_experience",
    42: "fill_crew",
    43: "timed_failure",
    44: "limited_multiplayer",
    45: "resolve_impairment",
    46: "reasoning_instability",
    51: "extra_salvage",
    52: "intact_holdings",
    53: "classification_relief",
    54: "single_hire_contest",
    55: "availability_or_salvage",
    56: "ability_substitution",
    61: "additional_rations",
    62: "leadership_contest",
    63: "unaligned_experience",
    64: "suppress_abilities",
    65: "casualty_area",
    66: "opposed_support",
}


def _id(code):
    return "m.scarcity_event_" + CODES[code]


def _phase(value):
    if value not in ("early", "late"):
        raise ValueError("expected early or late phase")
    return value


def weekly(*, method, chosen=None, faces=None):
    if method == "omit":
        return {"event": None}
    if method == "chosen":
        code = chosen
    elif method == "random":
        if not isinstance(faces, list) or len(faces) != 2:
            raise ValueError("supply ordered tens and units faces")
        code = 10 * d6(faces[0]) + d6(faces[1])
    else:
        raise ValueError("unknown event selection method")
    if type(code) is not int or code not in CODES:
        raise ValueError("invalid event code")
    return {"code": code, "event": _id(code), "duration": "current_campaign_week"}


def amplified(*, event, rating=None, faces=None, strength=None):
    if event == "manifest":
        return characteristic("t.resolve", rating, faces, roll_modifier=3)
    if event == "ability_consumable":
        return {"powers_gained": 2, "unstable": True}
    if event == "specified_host":
        return {"strength": _count(strength) + 3}
    raise ValueError("unknown application")


def external(*, suitable_model, elect_reroll=False, round_number=None, faces=None):
    if not _flag(suitable_model) and _flag(elect_reroll):
        return {"reroll_week_event": True}
    if round_number is None or _count(round_number) < 2:
        return {"required_profile": "external_host", "arrival_roll": False}
    if faces is None or len(faces) != 2:
        raise ValueError("supply two appearance dice")
    highest = max(map(d6, faces))
    zone = {4: "priority_deployment", 5: "within_6_of_centre", 6: "anywhere"}.get(highest)
    return {
        "required_profile": "external_host",
        "appearance_face": highest,
        "placement": zone,
        "must_exceed_unit_gap": 6 if zone else None,
    }


def add_asset(*, first_battle_this_week, won, phase, faces=None):
    late = _phase(phase) == "late"
    if not (_flag(first_battle_this_week) and _flag(won)):
        return {"gain": False}
    return {"gain": True, "profile": holding_draw(dice=faces)["profile"], "deteriorated": late}


def air(*, stage, faces=None, resistance=None, protective_bonus=0, test_face=None):
    if stage == "round_end_roll":
        _roll(faces, 3)
        distinct = len(set(faces))
        return {
            "ranged_hit_modifier_next_round": -1 if distinct < 3 else 0,
            "enable_resistance_checks": distinct < 3,
            "darkness_next_round": distinct == 1,
        }
    if stage == "exposed_unit":
        result = characteristic(
            "t.resistance", resistance, [test_face], rating_improvement=_count(protective_bonus)
        )
        return {
            "test_total": result["total"],
            "threshold": result["threshold"],
            "minor_injury": not result["passed"],
        }
    raise ValueError("unknown exposure stage")


def hires(*, ordinary, specialist):
    a, b = _count(ordinary), _count(specialist)
    return {"eligible": (a <= 3 and b == 0) or (a == 0 and b == 1), "fee": 0, "leave": "week_end"}


def passage(*, crosses_solid, ends_in_solid, face=None):
    if _flag(ends_in_solid):
        return {"legal_endpoint": False}
    return {"legal_endpoint": True, "casualty": _flag(crosses_solid) and d6(face) <= 2}


def deadline(*, face, completed_rounds):
    limit = d6(face) + 3
    return {"round_limit": limit, "end_now": _count(completed_rounds) >= limit, "ordinary_rewards": True}


def ration_loss(*, stage, roster=None, phase=None, balance=None, elect_feed=False):
    if stage == "week_start":
        return {"reserve_rations": 0, "mark_hungry": list(_unit_ids(roster))}
    if stage == "feed":
        remaining = _count(balance)
        feed = _phase(phase) == "early" and _flag(elect_feed) and remaining >= 30
        return {"clear_hunger": feed, "balance": remaining - 30 * feed}
    raise ValueError("unknown ration stage")


def assist(*, ordinary_result, previous_rolls_this_week):
    return {"assistance_result": max(2, _count(ordinary_result) - _count(previous_rolls_this_week))}


def ignition(*, stage, nearby=None, burning_faces=None, minor_injuries=None, darkness=None):
    if stage == "wounded":
        if set(nearby) != set(burning_faces):
            raise ValueError("supply a gap and a burning die or null for each candidate")
        tested = {key: d6(burning_faces[key]) >= 4 for key, gap in nearby.items() if _distance(gap) <= 2}
        return {"burning_check_passed": tested}
    if stage == "visibility":
        return {"revealed_by_event": _flag(darkness) and _count(minor_injuries) > 0}
    raise ValueError("unknown wound event")


def altered(*, phase, faces=None):
    early = _phase(phase) == "early"
    if faces is None:
        return {"altered_injuries_active": True, "risk_dice": 1 if early else 2}
    _roll(faces, 1 if early else 2)
    return {"altered_injuries_active": True, "risk_face": max(faces)}


def isolation_event(*, nearest_other_unit_distance, die=None, incapacitated_by_hit=None):
    return isolation(nearest_other_unit_distance, die, incapacitated_by_hit)


def alliance(*, testing, faces=None):
    if not _flag(testing):
        return {"temporary_external_hires_allowed": False}
    _roll(faces, 2)
    return {"temporary_external_hires_allowed": False, "partnership_test_face": max(faces)}


def proxy(*, elected, suitable_models, crew_limit, ordinary_hires, total_proxy_value, actual_roster_value):
    if not _flag(elected) or not _flag(suitable_models):
        return {"field_proxy": False}
    limit = _count(crew_limit)
    if limit < 3:
        return {"unresolved": "three_required_seniors_exceed_crew_limit"}
    legal = _count(ordinary_hires) == limit - 3 and _count(total_proxy_value) <= _count(actual_roster_value)
    return {
        "field_proxy": legal,
        "commander_specialists": 1,
        "deputy_specialists": 2,
        "ordinary_hires_required": limit - 3,
    }


def replacement(*, controlled, protected_home, surrendered=None, faces=None):
    pool = [key for key in _unit_ids(controlled) if key != protected_home]
    if not pool:
        return {"unresolved": "no_nonhome_holding"}
    if surrendered is None:
        return {"request": "choose_holding", "eligible": pool}
    if surrendered not in pool:
        raise ValueError("surrender one nonhome holding")
    return {"remove": surrendered, "new_profile": holding_draw(dice=faces)["profile"]}


def hunger(*, hungry, strength, face=None):
    n = _count(strength)
    active = _flag(hungry)
    return {"strength": n + _d3(face) if active else n, "can_clear_by_ration_or_interaction": not active}


def advantage(
    *, stage, current_advantage, battlefield_roles=None, faces=None, adjustment=0, lost_battle=False,
    scenario_choice_faction=None
):
    if current_advantage not in ("one", "two"):
        raise ValueError("unknown leading allegiance")
    if stage == "loss":
        rival = "two" if current_advantage == "one" else "one"
        return {"advantage": rival if _flag(lost_battle) else current_advantage}
    if stage != "encounter" or adjustment not in (-2, 0, 2):
        raise ValueError("choose an allowed scenario modifier")
    total = _roll(faces, 2) + adjustment
    if total < 2 or total > 12:
        return {"adjusted_total": total, "unresolved": "outside_printed_encounter_table"}
    # The selector operates solely on a sum. Supply an equivalent in-range pair.
    first = min(6, total - 1)
    return {
        "adjusted_total": total,
        **encounter([first, total - first], battlefield_roles, current_advantage, scenario_choice_faction),
    }


def supply_die(*, multi_hit_property, printed_dice):
    return {"firepower_dice": _count(printed_dice) + int(_flag(multi_hit_property))}


def contact_xp(
    *,
    stage,
    enemy_removed=False,
    contact_or_reach=False,
    finishing_action=False,
    face=None,
    qualifying_earlier_removal=False,
    phase=None,
    corresponding_alteration=None,
):
    if stage == "removal":
        qualifies = _flag(enemy_removed) and _flag(contact_or_reach) and not _flag(finishing_action)
        return {"experience": _d3(face) if qualifies else 0, "mark_qualifying_removal": qualifies}
    if stage == "later_persistent_injury":
        applies = _phase(phase) == "late" and _flag(qualifying_earlier_removal)
        if applies and corresponding_alteration is None:
            return {"unresolved": "no_corresponding_alteration"}
        return {"automatic_alteration": corresponding_alteration if applies else None}
    raise ValueError("unknown event stage")


def fill_crew(*, roster_members_available, crew_limit, ordinary_models_available, selected):
    cap = min(
        max(0, _count(crew_limit) - _count(roster_members_available)), _count(ordinary_models_available)
    )
    return {"maximum_free_hires": cap, "selection_legal": _count(selected) <= cap}


def power_failure(*, faces, completed_rounds, board_format):
    _roll(faces, 2)
    if board_format not in ("walled", "open"):
        raise ValueError("unknown board")
    active = _count(completed_rounds) >= max(faces)
    return {
        "rounds_before_failure": max(faces),
        "darkness": active,
        "doors_require_force": active and board_format == "walled",
    }


def haul(
    *,
    organizer_runs,
    crew_count,
    last_side_standing,
    participation_die=None,
    haul_dice=None,
    winner_also_gets_participation=None,
):
    if not _flag(organizer_runs) or _count(crew_count) > 3:
        return {"participates": False}
    if not _flag(last_side_standing):
        return {"participates": True, "currency": 10 * d6(participation_die)}
    total = 10 * _roll(haul_dice, 6)
    if winner_also_gets_participation is None:
        return {"participates": True, "haul": total, "request": "winner_stacks_participation_award"}
    return {
        "participates": True,
        "currency": total + (10 * d6(participation_die) if _flag(winner_also_gets_participation) else 0),
    }


def _crew_check(rating_id, rating, faces, condition):
    roll = characteristic(rating_id, rating, faces)
    return {"passed": roll["passed"], "starting_condition": None if roll["passed"] else condition}


def impaired(*, rating, faces):
    return _crew_check("t.resolve", rating, faces, "impairment")


def unstable(*, rating, faces):
    return _crew_check("t.reasoning", rating, faces, "t.unstable")


def extra_salvage(*, participated, banked):
    return {"banked_salvage": _count(banked) + int(_flag(participated))}


def intact(*, actual_phase, reward_quantity, double_in_late=None):
    late = _phase(actual_phase) == "late"
    base = _count(reward_quantity)
    if late and double_in_late is None:
        return {
            "effective_phase": "early",
            "use_intact_schedule": True,
            "request": "double_rewards_in_late_reading",
        }
    double = not late or _flag(double_in_late)
    return {
        "effective_phase": "early",
        "use_intact_schedule": True,
        "reward_quantity": base * (2 if double else 1),
        "underlying_state_changes": False,
    }


def pardon(*, classification, template, current_allegiance, elect):
    if classification not in (1, 2) or current_allegiance not in ("one", "two", "unaligned"):
        raise ValueError("unknown classification or allegiance")
    eligible = classification == 2 and template not in ("roster_122", "roster_125", "converted_119")
    accepted = eligible and _flag(elect)
    return {
        "eligible": eligible,
        "classification": 1 if accepted else classification,
        "allegiance": "one" if accepted else current_allegiance,
    }


def single_hire(*, enters, selected_one_specialist, last_standing):
    if not _flag(enters) or not _flag(selected_one_specialist):
        return {"participates": False}
    return {"participates": True, "retain_free_until_cycle_end": _flag(last_standing)}


def availability(*, phase, weapon=True, rarity=None, salvage_results=None, choice=None):
    if _phase(phase) == "early":
        return {"rarity": _count(rarity) - (3 if _flag(weapon) else 0)}
    if (
        not isinstance(salvage_results, list)
        or len(salvage_results) != 2
        or type(choice) is not int
        or choice not in (0, 1)
    ):
        raise ValueError("select one of two independently rolled salvage outcomes")
    return {"salvage_result": salvage_results[choice]}


def substitution(
    *, removed_by_ability, rating=None, faces=None, suitable_model=False, elect_replace=False, retain=False
):
    if not _flag(removed_by_ability):
        return {"applies": False}
    if characteristic("t.resolve", rating, faces)["passed"]:
        return {"applies": True, "ordinary_persistent_roll": True}
    sub = _flag(suitable_model) and _flag(elect_replace)
    return {
        "applies": True,
        "persistent_result": 66,
        "replace_with_own_controlled_profile": sub,
        "retain_between_battles": sub and _flag(retain),
        "between_battle_control_test": sub and retain,
    }


def rations(*, phase, balance, portions, roster_size=None, purchased_this_visit=0, buy=0, participated=False):
    balance, portions = _count(balance), _count(portions)
    if _phase(phase) == "late":
        return {"currency": balance, "rations": portions + int(_flag(participated))}
    n = _count(buy)
    legal = n + _count(purchased_this_visit) <= _count(roster_size) and n * 10 <= balance
    return {
        "purchase_legal": legal,
        "currency": balance - (10 * n if legal else 0),
        "rations": portions + (n if legal else 0),
    }


def challenge(*, commander, roster_values, challenger=None, winner=None):
    if commander not in roster_values:
        raise ValueError("commander must be on roster")
    others = {key: _count(val) for key, val in roster_values.items() if key != commander}
    if not others:
        return {"unresolved": "no_other_roster_member"}
    eligible = [key for key, value in others.items() if value == max(others.values())]
    if len(eligible) > 1 and challenger is None:
        return {"unresolved": "tied_highest_other_value", "eligible": eligible}
    challenger = eligible[0] if challenger is None else challenger
    if challenger not in eligible:
        raise ValueError("use a highest-value noncommander")
    if winner not in (None, commander, challenger):
        raise ValueError("unknown winner")
    return {
        "challenger": challenger,
        "separation_inches": 12,
        "roll_priority": True,
        "role_changes": {challenger: "commander", commander: "deputy"} if winner == challenger else {},
    }


def unaligned(*, phase, allegiance, elect, participated):
    if allegiance not in ("one", "two", "unaligned"):
        raise ValueError("unknown allegiance")
    early = _phase(phase) == "early"
    chosen = _flag(elect)
    current = "unaligned" if early and chosen else allegiance
    gain = _flag(participated) and ((early and current == "unaligned") or (not early and chosen))
    return {
        "allegiance": current,
        "exclude_victories_from_allegiance": not early and chosen,
        "extra_unit_experience": int(gain),
    }


def silence(
    *,
    stage,
    strength=None,
    resistance=None,
    target_rating=None,
    faces=None,
    rating_id=None,
    affected_profile=False,
    complication_family=None,
):
    if stage == "ability":
        return {"use_ability": False}
    if stage == "profile":
        if complication_family not in (None, "ability_user", "custom_creature"):
            raise ValueError("Supply a family from the independent-unit classification")
        affected = _flag(affected_profile) or complication_family == "ability_user"
        strength, resistance = _count(strength), _count(resistance)
        return {
            "strength": max(1, strength - 2) if affected else strength,
            "resistance": max(1, resistance - 2) if affected else resistance,
        }
    if stage == "check" and rating_id in ("t.command", "t.composure"):
        return characteristic(rating_id, target_rating, faces, roll_modifier=-2)
    raise ValueError("unknown event stage or check")


def removal_area(*, under_marker):
    return {
        "centre_on_removed_unit_before_removal": True,
        "diameter_inches": 3,
        "hit_units": list(_unit_ids(under_marker)),
        "strength": 3,
        "penetration": 0,
        "damage": 1,
        "displacement": True,
    }


def support(*, allegiance, event, rating=None, faces=None, rating_id=None, elect_retry=False):
    if allegiance not in ("one", "two", "unaligned"):
        raise ValueError("unknown allegiance")
    if event == "collective":
        return {"automatic_pass": allegiance == "two"}
    if event == "persistent":
        return {"repeat_persistent_result": allegiance == "one" and _flag(elect_retry)}
    if event == "check" and rating_id in ("t.command", "t.composure"):
        return characteristic(rating_id, rating, faces, roll_modifier=2 if allegiance == "one" else 0)
    raise ValueError("unknown event stage or check")


_HANDLERS = (
    amplified,
    external,
    add_asset,
    air,
    hires,
    passage,
    deadline,
    ration_loss,
    assist,
    ignition,
    altered,
    isolation_event,
    alliance,
    proxy,
    replacement,
    hunger,
    advantage,
    supply_die,
    contact_xp,
    fill_crew,
    power_failure,
    haul,
    impaired,
    unstable,
    extra_salvage,
    intact,
    pardon,
    single_hire,
    availability,
    substitution,
    rations,
    challenge,
    unaligned,
    silence,
    removal_area,
    support,
)
RULES = {_id(code): handler for code, handler in zip(CODES, _HANDLERS, strict=True)}
RULES["m.scarcity_week_event"] = weekly
