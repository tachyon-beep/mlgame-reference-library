"""Ordinary asset-control setup, ledgers and schedule, pp137–142.

Card ranks 1/11/12/13 mean ace/jack/queen/king. Category numbers 1–6
follow the six founding lists on pp97–108. The board provider supplies random
permutations and hidden card identities. Dates are ISO and end boundaries exclusive.
"""
from copy import deepcopy
from datetime import date, timedelta

from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .holdings import certify_trainee, custody_break_release, downtime_grant


# Indexed in printed rank order. Each pair is (neutral holding type, enhancement category).
CARD_TYPES = {
    "diamonds": (
        ("salvage_income", 1), ("removed_member_income", 1), ("scaled_income", 1),
        ("composure_retry", 2), ("suit_income", 2), ("advance_placement", 2),
        ("market_reclassification", 3), ("injury_retry", 3), ("linked_supply_income", 3),
        ("production_recruit", 4), ("temporary_recruits", 4), ("linked_processing_income", 4),
        ("captive_labour_income", 5)),
    "spades": (
        ("reserve_passage", 5), ("priority_income", 5), ("purchase_check", 6),
        ("lighting_control", 6), ("shared_item_property", 6), ("fixed_die_income", None),
        ("resident_recruitment", None), ("medical_support", None), ("burning_supply", None),
        ("stake_substitution", None), ("gas_supply", None), ("supply_support", None),
        ("risk_income", None)),
}


def _category(value):
    if type(value) is not int or not 1 <= value <= 6:
        raise ValueError("expected a founding category from 1 to 6")
    return value


def affiliation(*, template, home_category=None, chosen_category=None, commander_origin=None):
    if template == "ordinary":
        category = _category(home_category)
    elif template in ("fixed_first", "fixed_fifth"):
        category = 1 if template == "fixed_first" else 5
    elif template == "free_choice":
        category = _category(chosen_category)
        return {"campaign_category": category, "enhanced_benefit_category":
                None if commander_origin is None else _category(commander_origin)}
    else:
        return {"request": "template_specific_campaign_rule"}
    return {"campaign_category": category, "enhanced_benefit_category": category}


def deck_lookup(*, suit, rank):
    if suit in ("hearts", "clubs", "joker"):
        return {"in_pool": False}
    if suit not in CARD_TYPES or type(rank) is not int or not 1 <= rank <= 13:
        raise ValueError("unknown card")
    key, category = CARD_TYPES[suit][rank - 1]
    return {"in_pool": True, "holding_type": key, "enhanced_category": category}


def _permutation(ordered, collection):
    if set(_unit_ids(ordered)) != set(collection):
        raise ValueError("supply a permutation of the complete pool")
    return list(ordered)


def draw_pool(*, side_categories, guaranteed, shuffled_remainder, hidden=False):
    """One arbitrary random draw per represented category, then one ordered fill."""
    categories = {_category(c) for c in side_categories}
    count = len(side_categories)
    if not 3 <= count <= 8:
        return {"request": "pool_size_outside_printed_table"}
    cards = {key: cat for suit in CARD_TYPES.values() for key, cat in suit}
    if {str(c) for c in categories} != set(guaranteed):
        raise ValueError("exactly one guaranteed draw per distinct represented category")
    reserved = []
    for category in sorted(categories):
        key = guaranteed[str(category)]
        if cards.get(key) != category:
            raise ValueError("guaranteed holding does not enhance its assigned category")
        reserved.append(key)
    remainder = _permutation(shuffled_remainder, cards.keys() - set(reserved))
    selected = reserved + remainder[:3*count-len(reserved)]
    return {"selected": selected, "discarded": remainder[3*count-len(reserved):],
            "revealed": [] if _flag(hidden) else selected.copy()}


def phase_clock(*, start_date, all_claimed_on=None, final_extension_days=0):
    """all_claimed_on is the observed transition date, not the last full claim day."""
    start = date.fromisoformat(start_date)
    nominal_break = start + timedelta(weeks=3)
    actual_break = nominal_break if all_claimed_on is None else date.fromisoformat(all_claimed_on)
    if not start <= actual_break <= nominal_break:
        raise ValueError("early exhaustion must occur during the opening phase")
    extra = _count(final_extension_days)
    if extra and actual_break == nominal_break:
        raise ValueError("this extension requires an early end to open claims")
    contest = actual_break + timedelta(weeks=1)
    return {"open_claims_start": start.isoformat(), "downtime_start": actual_break.isoformat(),
            "contest_start": contest.isoformat(), "end_exclusive": (contest+timedelta(days=21+extra)).isoformat()}


def preassigned(*, sides, selected, shuffled):
    side_ids = _unit_ids(sides)
    order = _permutation(shuffled, _unit_ids(selected))
    if len(order) < 2 * len(side_ids):
        raise ValueError("two randomly drawn holdings are required for each side")
    return {"assigned": {side: order[index*2:index*2+2] for index,side in enumerate(side_ids)},
            "unclaimed": order[len(side_ids)*2:], "phases": ["contest","downtime","contest"],
            "weeks": [3,1,3]}


def hidden_stake(*, phase, revealed, owner, opponent):
    seen = _flag(revealed)
    if phase not in ("open_claims","contest"):
        raise ValueError("a stake requires an active phase")
    eligible = (not seen and owner is None) or (phase == "contest" and seen and owner == opponent)
    return {"eligible": eligible, "reveal_now": eligible and not seen}


def stake_eligibility(*, phase, owner, respondent, protected_home=False):
    if phase not in ("open_claims","contest") or _flag(protected_home):
        return {"eligible": False}
    return {"eligible": owner is None or (phase == "contest" and owner == respondent)}


def campaign_registration(*, start_and_end_shared, break_dates_shared, participants, founded, pool_selected):
    registered = _unit_ids(participants)
    founded_ids = set(_unit_ids(founded))
    if not founded_ids <= set(registered):
        raise ValueError("unknown participant")
    missing = [p for p in registered if p not in founded_ids]
    return {"missing_rosters": missing,
            "setup_complete": bool(registered) and not missing and _flag(start_and_end_shared)
            and _flag(break_dates_shared) and _flag(pool_selected)}


def founding_budget(*, mode, eligible_member_costs, eligible_equipment_costs, limit=None):
    if mode not in ("asset_control", "two_market", "independent", "other_campaign"):
        raise ValueError("unknown founding mode")
    maximum = 1000 if mode in ("asset_control", "two_market") else _count(limit)
    if limit is not None and _count(limit) != maximum:
        raise ValueError("fixed campaign founding budget is 1000")
    spent = sum(_count(n) for n in [*eligible_member_costs,*eligible_equipment_costs])
    if spent > maximum:
        return {"permitted": False}
    return {"permitted": True, "spent": spent,
            "reserve": 0 if mode == "independent" else maximum - spent}


def initial_members(members):
    _unit_ids([m["id"] for m in members])
    rows = []
    for m in members:
        role = m["role"]
        initial = int(role in ("t.commander", "t.deputy"))
        rows.append({"id": m["id"], "role": role, "value": _count(m["value"]),
                     "experience": 0, "advancements": initial, "in_recovery": False,
                     "injuries": [], "captor": None})
    return rows


def register_roster(*, side, category, members, protected_home, additional_holdings, reserve_currency, reserve_items):
    """Use this for a newly founded ordinary roster. No limit arises from sheet size."""
    _unit_ids([side])
    _category(category)
    rows = initial_members(members)
    return {"side": side, "category": category, "standing": 1, "members": rows,
            "individual_cards_required": [m["id"] for m in rows],
            "protected_home": protected_home, "holdings": _unit_ids([protected_home, *additional_holdings]),
            "reserve_currency": _count(reserve_currency),
            "reserve_items": list(_unit_ids(reserve_items))}


def valuations(*, members, reserve_currency, reserve_item_values, alternate_set_reading=None):
    """Each member provides a value excluding carried items, item values by physical ID,
    and one or more configurations containing those IDs. Shared items count once.
    """
    all_costs = card_costs = 0
    for m in members:
        base = _count(m["base_value"])
        items = {key: _count(n) for key,n in m["items"].items()}
        sets = [_unit_ids(config) for config in m["sets"]]
        if not sets or set().union(*sets) != items.keys():
            raise ValueError("equipment sets must collectively cover exactly the carried item IDs")
        all_costs += base + sum(items.values())
        card_costs += base + max(sum(items[key] for key in config) for config in sets)
    reserve_total = _count(reserve_currency) + sum(_count(n) for n in reserve_item_values)
    if alternate_set_reading not in (None,"all_carried_items","highest_card"):
        raise ValueError("unknown treatment of alternate configurations")
    rating = all_costs if alternate_set_reading == "all_carried_items" else card_costs
    if alternate_set_reading is None and all_costs != card_costs:
        rating = None
    return {"rating_all_carried_items": all_costs, "rating_highest_card": card_costs,
            "rating": rating, "wealth_from_recorded_member_costs": card_costs+reserve_total}


def downtime(*, rosters, selected_recruitment_costs):
    """Copy all sides together so each captive payment reaches its holder before purchases."""
    sides = deepcopy(rosters)
    if set(selected_recruitment_costs) != set(sides):
        raise ValueError("supply each side's eligible recruitment total, including zero")
    held = {side: {} for side in sides}
    for owner, roster in sides.items():
        _unit_ids(list(roster["members"]))
        _count(roster["reserve"])
        for member, row in roster["members"].items():
            row["in_recovery"] = False
            captor = row["captor"]
            if captor is not None:
                if captor not in sides or captor == owner:
                    raise ValueError("invalid capturing side")
                held[captor][(owner,member)] = _count(row["value"])
                row["captor"] = None
    for side, roster in sides.items():
        roster["reserve"] += custody_break_release(held[side])["currency_gained"]
        for row in roster["members"].values():
            result = certify_trainee(row["role"],row["advancements"],row["profile"],row["value"])
            row["role"] = result["rank"]
    grants = {}
    for side, roster in sides.items():
        grants[side] = downtime_grant(selected_recruitment_costs[side],roster["reserve"])
        if not grants[side]["applied"]:
            raise ValueError("selected recruitment exceeds available grant and reserves")
        roster["reserve"] = grants[side]["reserve"]
    return {"rosters": sides, "grants": grants}


def side_battle(*, downtime_effects_complete, organizer_runs, victor_ids):
    eligible = _flag(downtime_effects_complete) and _flag(organizer_runs)
    if not eligible:
        return {"available": False}
    return {"available": True, "allow_experience": True, "allow_persistent_injury": True,
            "ordinary_income": False, "currency_reward": False, "standing_reward": False,
            "change_holdings": False, "custom_reward_recipients": list(_unit_ids(victor_ids))}


def report(*, side_totals, participants, casualties_by_side, final_wealth, final_standing,
           controlling_sides, pending_unclaimed, rating_by_side, winner, acquired_holding=None):
    """Single newly resolved battle. Supply the current holding and nomination snapshots."""
    sides = _unit_ids(participants)
    if len(sides) != 2 or not set(sides) <= set(side_totals):
        raise ValueError("two registered sides must report the battle")
    totals = {side: dict(values) for side, values in side_totals.items()}
    if winner is not None and winner not in sides:
        raise ValueError("winner must participate")
    if acquired_holding is not None and (winner is None or controlling_sides.get(acquired_holding) != winner):
        raise ValueError("an acquired holding must exist and belong to the winner")
    for field in (casualties_by_side, final_wealth, final_standing, rating_by_side):
        if set(field) != set(sides):
            raise ValueError("each participating side must supply its result")
    for side in sides:
        totals[side]["battles"] = _count(totals[side]["battles"]) + 1
        totals[side]["enemy_casualties"] = _count(totals[side]["enemy_casualties"]) + _count(casualties_by_side[side])
        totals[side]["wealth"] = _count(final_wealth[side])
        totals[side]["standing"] = _count(final_standing[side])
        if totals[side]["standing"] < 1:
            raise ValueError("standing has a floor of one")
    if not set(controlling_sides.values()) <= set(totals) | {None}:
        raise ValueError("unknown asset owner")
    pending = _unit_ids(pending_unclaimed)
    if any(asset not in controlling_sides or controlling_sides[asset] is not None for asset in pending):
        raise ValueError("pending unclaimed assets must be present and unowned")
    return {"side_totals": totals, "asset_owners": dict(controlling_sides),
            "pending_unclaimed": list(pending),
            "report": {"participants": list(sides), "winner": winner, "acquired_holding": acquired_holding,
                       "roster_ratings": {side: _count(rating_by_side[side]) for side in sides}}}


def rally_xp(*, rallied_and_returned):
    return {"experience_gained": int(_flag(rallied_and_returned))}


RULES = {
    "m.campaign_register_participants": campaign_registration,
    "m.campaign_pool_affiliation": affiliation, "m.campaign_holding_pool": draw_pool,
    "m.campaign_holding_card_key": deck_lookup,
    "m.campaign_phase_clock": phase_clock, "m.campaign_preassigned_variant": preassigned,
    "m.campaign_hidden_assets": hidden_stake, "m.campaign_stake_eligibility": stake_eligibility,
    "m.roster_budget": founding_budget, "m.campaign_founder_records": register_roster,
    "m.campaign_rating_wealth": valuations, "m.campaign_downtime_sequence": downtime,
    "m.campaign_downtime_battle": side_battle, "m.campaign_result_ledger": report,
    "m.campaign_experience_rally": rally_xp,
}
