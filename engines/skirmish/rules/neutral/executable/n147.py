"""Asset-control campaign battle administration. Side indices are zero and one.

Every random face, tied choice and occurrence of an end event comes from the caller.
The procedures return state updates. They can be used separately when an event
or roster template substitutes a different sequence or permission.
"""
from .ambush import _count, _unit_ids
from .cachebattle import _flag, _side
from .founding_tables import ordinary_role
from .holdings import _roll
from .n137 import valuations
from .personal_gear import carry_limit
from .rounds import d6

_PRE = ("challenge", "advancements_then_hires", "scenario", "board", "crew", "announce_benefits", "cards", "deploy")
_POST = ("end_events", "stake", "rewards", "holding_income", "duties", "update_roster", "report")
_UPDATE = ("remove_or_retire", "market", "noncash_benefits", "allocate_equipment", "update_rating")
_FORMATS = {"open", "walled"}


def _advance(order, completed, both_present):
    if not isinstance(completed, list) or completed != list(order[:len(completed)]):
        raise ValueError("Completed steps must be an ordered prefix")
    if len(completed) == len(order):
        return {"complete": True}
    if not _flag(both_present):
        return {"waiting_for_both_participants": True}
    return {"next": order[len(completed)], "complete": False}


def pre(*, completed, both_present):
    return _advance(_PRE, completed, both_present)


def post(*, completed, both_present):
    return _advance(_POST, completed, both_present)


def roster_order(*, completed, both_present):
    return _advance(_UPDATE, completed, both_present)


def _pair(values):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError("Supply two side values")
    return values


def _rolloff(pairs):
    for pair in pairs or []:
        a, b = (d6(face) for face in _pair(pair))
        if a != b:
            return int(a < b)
    return None


def buying_order(*, ratings, interested, stage, pairs=None, winner_goes_first=None, previous_order=None):
    if stage not in {"advancement", "hire"}:
        raise ValueError("Unknown purchase stage")
    a, b = (_count(v) for v in _pair(ratings))
    willing = [i for i, flag in enumerate(_pair(interested)) if _flag(flag)]
    if len(willing) < 2:
        return {"order": willing}
    if a != b:
        first = int(a > b)
    else:
        if stage == "hire" and previous_order is not None:
            if sorted(_pair(previous_order)) != [0, 1]:
                raise ValueError("Previous order must identify both sides")
            return {"order": list(previous_order), "tie_method": "carry_prior_order"}
        winner = _rolloff(pairs)
        if winner is None:
            return {"request": "roll_off_pair", "tie_method": "by_reference" if stage == "hire" else "explicit"}
        if winner_goes_first is None:
            return {"request": "choose_first_or_second", "chooser": winner}
        first = winner if _flag(winner_goes_first) else 1 - winner
    return {"order": [first, 1 - first]}


def editorial_rating(*, enabled, prior_rating, after_advancements_and_hires):
    return {"recorded_rating": _count(after_advancements_and_hires) if _flag(enabled) else _count(prior_rating)}


def scenario(*, faces, holdings, pairs=None):
    total = _roll(faces, 2)
    a, b = (_count(c) for c in _pair(holdings))
    if total <= 3 or total >= 10:
        chooser = _rolloff(pairs) if a == b else int((b > a) if total <= 3 else (b < a))
        if chooser is None:
            return {"total": total, "request": "roll_off_pair"}
        return {"total": total, "chooser": chooser, "scenario": "participant_choice"}
    pairs_by_band = (
        ("scenario.opposed_markers", "scenario.variable_objective"),
        ("scenario.open_presence", "scenario.ranked_departures"),
        ("scenario.structure_destruction", "scenario.defended_marker"),
    )
    open_id, walled_id = pairs_by_band[(total - 4) // 2]
    return {"total": total, "chooser": None, "open": open_id, "walled": walled_id}


def board_format(*, preferences, scenario_chooser=None, pairs=None):
    a, b = _pair(preferences)
    if a not in _FORMATS or b not in _FORMATS:
        raise ValueError("Unknown board format")
    if a == b:
        return {"format": a, "decision": "agreement"}
    decider = _side(scenario_chooser) if scenario_chooser is not None else _rolloff(pairs)
    if decider is None:
        return {"request": "roll_off_pair"}
    return {"format": preferences[decider], "decider": decider}


def roles(*, asymmetric, phase, challenger, scenario_chooser=None, pairs=None, chosen_attacker=None,
          holder_ambush=False, scenario_attacker=None, precedence=None):
    if not _flag(asymmetric):
        return {"attacker": None, "defender": None}
    _side(challenger)
    if phase == "contest":
        attacker = 1 - challenger if _flag(holder_ambush) else challenger
    elif phase == "claim":
        decider = _side(scenario_chooser) if scenario_chooser is not None else _rolloff(pairs)
        if decider is None:
            return {"request": "roll_off_pair"}
        if chosen_attacker is None:
            return {"request": "choose_attacker", "chooser": decider}
        attacker = _side(chosen_attacker)
    else:
        raise ValueError("An active claim or contest phase is required")
    if scenario_attacker is not None and _side(scenario_attacker) != attacker:
        if precedence is None:
            return {"unresolved": "conflicting_role_instructions", "campaign_attacker": attacker,
                    "encounter_attacker": scenario_attacker}
        if precedence not in {"campaign", "encounter"}:
            raise ValueError("Identify the agreed precedence")
        if precedence == "encounter":
            attacker = scenario_attacker
    return {"attacker": attacker, "defender": 1 - attacker}


def benefits(*, held_battle_benefits, announced):
    held, chosen = _unit_ids(held_battle_benefits), _unit_ids(announced)
    if not set(chosen) <= set(held):
        raise ValueError("Only current holding benefits may be announced")
    return {"usable_this_battle": chosen, "unavailable_this_battle": [x for x in held if x not in chosen]}


def wrap_events(*, still_incapacitated, missed_for_recovery, other_end_events, casualty_checks_complete):
    injured = _unit_ids(still_incapacitated)
    recovery = _unit_ids(missed_for_recovery)
    if set(injured) & set(recovery):
        raise ValueError("A member who missed the battle cannot be incapacitated on its board")
    return {"check_for_new_casualties": injured, "check_rule": "m.injury_wrap_check",
            "capture_check_ready": not injured or _flag(casualty_checks_complete),
            "capture_rule": "m.custody_check", "clear_previous_absence": recovery,
            "other_end_events": list(_unit_ids(other_end_events))}


def reward(*, reserve_items, earned_equipment):
    existing, gained = _unit_ids(reserve_items), _unit_ids(earned_equipment)
    return {"reserve_items": _unit_ids(existing + gained), "distribution_step": 6}


def duties(*, rank, in_recovery, captive, duties_taken, duty, available_specials=None,
           explicitly_blocked=None, template_permits_sale=True):
    rank = ordinary_role(rank)
    default = {"trade", "sell_captives", "medical_escort"}
    available = default | set(_unit_ids(available_specials or []))
    permitted = (rank in {"commander", "deputy"} and not _flag(in_recovery) and not _flag(captive)
                 and _count(duties_taken) == 0 and duty in available and duty not in (explicitly_blocked or [])
                 and (duty != "sell_captives" or _flag(template_permits_sale)))
    return {"permitted": permitted, "trade_contribution": (2 if rank == "commander" else 1)
            if permitted and duty == "trade" else 0}


def recover_items(*, removal, items, armour, friendly_present_at_end, died_during_escort):
    items, armour = _unit_ids(items), _unit_ids(armour)
    if not set(armour) <= set(items) or removal not in {"dead", "retired"}:
        raise ValueError("Identify removed member's inventory and armour")
    recovered = list(items) if removal == "retired" else []
    if removal == "dead" and (_flag(friendly_present_at_end) or _flag(died_during_escort)):
        recovered = [i for i in items if i not in armour]
    return {"delete_member": True, "reserve": recovered, "lost": [i for i in items if i not in recovered]}


def successor(*, candidates, chosen=None, advancement_order=None):
    """Use rank tier and best command first. The three campaign texts leave the
    advancement comparison direction unspecified. Request it only when needed.
    """
    if advancement_order not in (None, "most", "fewest"):
        raise ValueError("Select most or fewest advancements")
    tiers = {"deputy": 0, "specialist": 1, "trainee": 1, "line member": 2}
    _unit_ids([row["id"] for row in candidates])
    eligible = [row for row in candidates if ordinary_role(row["rank"]) in tiers]
    if not eligible:
        return {"unresolved": "no_eligible_successor"}

    def priority(row):
        return tiers[ordinary_role(row["rank"])], _count(row["command_target"])

    best = min(priority(row) for row in eligible)
    finalists = [row for row in eligible if priority(row) == best]
    counts = {_count(row["advancements"]) for row in finalists}
    if len(counts) > 1:
        if advancement_order is None:
            return {"request": "choose_advancement_comparison", "candidates": [r["id"] for r in finalists]}
        target = max(counts) if advancement_order == "most" else min(counts)
        finalists = [row for row in finalists if row["advancements"] == target]
    tied = [r["id"] for r in finalists]
    if len(tied) > 1 and chosen is None:
        return {"request": "select_successor", "eligible": tied}
    result = tied[0] if chosen is None else chosen
    if result not in tied:
        raise ValueError("Selection must be among tied best candidates")
    return {"id": result, "rank": "commander", "access_rank": "commander", "rating_changes": {}}


def market(*, action, rare_search_used, balance, paid=0, received=0, composition_legal=True,
           roster_listed=True, standing_permits=True):
    dispatch = {"hire_member": "m.roster_line_ratio", "hire_support": "m.campaign_support_capacity",
                "sell_item": "m.campaign_resale", "buy_item": "m.market_common_purchase",
                "rare_search": "m.campaign_availability"}
    if action not in dispatch:
        raise ValueError("Unknown market action")
    searched = _flag(rare_search_used)
    paid, received, balance = (_count(x) for x in (paid, received, balance))
    if paid and received or (action == "sell_item" and paid) or (action != "sell_item" and received):
        raise ValueError("Supply the transaction in its proper direction")
    permitted = (paid <= balance and not (action == "rare_search" and searched)
                 and (action != "hire_member" or (_flag(composition_legal) and _flag(roster_listed)))
                 and (action != "hire_support" or (_flag(standing_permits) and _flag(composition_legal))))
    return {"permitted": permitted, "procedure": dispatch[action],
            "rare_search_used": searched or (permitted and action == "rare_search"),
            "balance": balance + received - paid if permitted else balance,
            "equipment_purchased_with_hire": False}


def purchase(*, balance, primary_common, template_price=None, market_price=None, quantity=1):
    funds, qty = _count(balance), _count(quantity)
    if qty == 0:
        raise ValueError("Choose a positive quantity")
    price = template_price if template_price is not None else market_price if _flag(primary_common) else None
    if price is None:
        return {"permitted": False, "balance": funds}
    total = _count(price) * qty
    if total > funds:
        return {"permitted": False, "balance": funds}
    return {"permitted": True, "balance": funds - total, "units_to_reserve": qty}


def template_listing(*, roster_listing, market_listing):
    """A listing supplies price and access fields for the current roster template."""
    source = roster_listing if roster_listing is not None else market_listing
    if source is None:
        return {"available_listing": False}
    listing = source.get("offer", source)
    for field in ("quoted_price", "credits", "price"):
        if field in listing:
            return {"listing": dict(listing), "unit_card_item_value": _count(listing[field])}
    raise ValueError("Provide a founding offer or a resolved market quotation")


def noncash(*, held_grants):
    accepted = {"recruit", "support", "equipment"}
    grants = {"recruit": [], "support": [], "equipment": []}
    for grant in held_grants:
        kind = grant["kind"]
        if kind not in accepted:
            raise ValueError("Resolve only non-cash grants at this stage")
        if _flag(grant["controlled"]) and _flag(grant["earned"]):
            grants[kind].append(grant["id"])
    return grants


def slot_budget(*, weapons, permitted_classes, carrying_harness=False):
    slots = sum(2 if _flag(item["double_slot"]) else 1 for item in weapons)
    permitted = all(item["class"] in permitted_classes for item in weapons)
    return {"used": slots, "legal": permitted and slots <= carry_limit(False, carrying_harness)}


def loadout(*, rank, cards, item, destination_cards, legal_after, item_available,
            remove_existing_weapon=False, template_allows_other_ranks=False, at_recruitment=False):
    available, dest = _unit_ids(cards), _unit_ids(destination_cards)
    if not dest or not set(dest) <= set(available):
        raise ValueError("Identify at least one destination card belonging to this unit")
    if len(available) > 1 and ordinary_role(rank) not in {"commander", "deputy"} and not _flag(template_allows_other_ranks):
        return {"allowed": False}
    if _flag(remove_existing_weapon) or not _flag(item_available) or not _flag(legal_after):
        return {"allowed": False}
    result = {"allowed": True, "assign_item": item, "cards": dest, "consume_inventory_copies": 1}
    if _flag(at_recruitment):
        result["equipment_cost"] = 0
    return result


def return_replaced_gear(*, bought_new_gear, old_item, old_item_is_weapon, equipped_gear, elect):
    gear = _unit_ids(equipped_gear)
    transfer = (_flag(bought_new_gear) and _flag(elect) and not _flag(old_item_is_weapon)
                and old_item in gear)
    return {"add_to_reserve": [old_item] if transfer else [],
            "equipped_after": [item for item in gear if not transfer or item != old_item]}


def card_identity(*, rank, card_values, injuries, upgrades, suitable_models,
                  template_allows_other_ranks=False):
    if (not card_values or len(card_values) > 1 and ordinary_role(rank) not in {"commander", "deputy"}
            and not _flag(template_allows_other_ranks)):
        return {"permitted": False}
    return {"permitted": True, "suitable_models_available": _flag(suitable_models), "extra_card_cost": 0,
            "roster_entries": 1, "unit_value": max(_count(v) for v in card_values.values()),
            "shared_records": {card: {"injuries": list(injuries), "upgrades": list(upgrades)} for card in card_values}}


def sample_card(*, cards_by_member, random_crew, selected=None):
    selected = {} if selected is None else selected
    eligible = {}
    all_cards = []
    for member, choices in cards_by_member.items():
        options = _unit_ids(choices)
        if not options:
            raise ValueError("Each member needs at least one card")
        all_cards.extend(options)
        if member not in selected and len(options) > 1:
            return {"request": "random_variant_draw" if _flag(random_crew) else "choose_variant",
                    "member": member, "options": options}
        card = selected.get(member, options[0])
        if card not in options:
            raise ValueError("Variant does not belong to this member")
        eligible[member] = card
    _unit_ids(all_cards)
    return {"one_card_per_member": eligible, "ready_for_crew_draw": _flag(random_crew)}


def frozen_rating(*, old_rating, at_rating_update, members=None, alternate_set_reading=None):
    if not _flag(at_rating_update):
        return {"rating": _count(old_rating)}
    if not isinstance(members, list):
        raise ValueError("Supply the updated roster members")
    result = valuations(members=members, reserve_currency=0, reserve_item_values=[],
                        alternate_set_reading=alternate_set_reading)
    if result["rating"] is None:
        return {"unresolved": "all_sets_versus_highest_card", "pages": [140, 151],
                "rating_all_carried_items": result["rating_all_carried_items"],
                "rating_highest_card": result["rating_highest_card"]}
    return {"rating": result["rating"]}


def finish(*, periods, weeks_elapsed):
    if not periods or periods[0]["phase"] != "claim" or periods[-1]["phase"] != "contest":
        raise ValueError("The finite schedule begins with claims and ends with a contest phase")
    total = 0
    active = None
    elapsed = _count(weeks_elapsed)
    for i, period in enumerate(periods):
        phase, length = period["phase"], _count(period["weeks"])
        expected = {"downtime"} if i % 2 else {"claim", "contest"}
        if phase not in expected or length < 1:
            raise ValueError("Separate positive-length active periods by downtime")
        if total <= elapsed < total + length:
            active = phase
        total += length
    return {"scheduled_weeks": total, "phase": active, "closed": elapsed >= total,
            "award_procedure": "m.cycle_distinctions" if elapsed >= total else None}


RULES = {
    "m.asset_pre_sequence": pre, "m.campaign_wrap_order": post, "m.asset_roster_sequence": roster_order,
    "m.asset_buying_priority": buying_order, "m.asset_editorial_rating": editorial_rating,
    "m.asset_scenario_table": scenario, "m.asset_board_choice": board_format, "m.asset_scenario_roles": roles,
    "m.asset_announce_benefits": benefits,
    "m.asset_wrap_events": wrap_events, "m.asset_reward_equipment": reward, "m.campaign_post_duty": duties,
    "m.injury_inventory_recovery": recover_items,
    "m.asset_command_succession": successor, "m.asset_market_visit": market, "m.market_common_purchase": purchase,
    "m.market_template_precedence": template_listing, "m.asset_noncash_benefits": noncash,
    "m.roster_slot_budget": slot_budget, "m.asset_distribute_item": loadout, "m.asset_return_old_gear": return_replaced_gear, "m.asset_parallel_cards": card_identity,
    "m.roster_alternate_set": sample_card, "m.asset_freeze_rating": frozen_rating,
    "m.asset_scheduled_end": finish,
}
