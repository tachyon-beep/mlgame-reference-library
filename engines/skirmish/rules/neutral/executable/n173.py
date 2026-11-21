"""Two-market battle cycle, market and campaign conclusion (pp173–180).

Side indices used in opposed selections are 0 and 1. Classification codes are
1 and 2. Market names and duty counts refer to successful permitted visits.
"""

from .ambush import _count, _unit_ids
from .cachebattle import _flag, _side
from .checks import characteristic
from .holdings import _roll, holding_income
from .n137 import report as report_battle
from .n147 import _advance, _pair, _rolloff, wrap_events

PRE = (
    "challenge",
    "advancements_then_hires",
    "scenario",
    "draw_objectives",
    "board",
    "crew",
    "announce_benefits",
    "cards",
    "deploy",
)
POST = (
    "end_events",
    "classification_checks",
    "stake",
    "rewards",
    "enterprise_income",
    "duties",
    "update_roster",
    "report",
)
ROSTER = ("remove_or_retire", "market", "noncash_benefits", "allocate_equipment", "update_rating")
SCENARIOS = (
    ("scenario.container_raid", "scenario.central_ambush"),
    ("scenario.open_ambush", "scenario.variable_objective"),
    ("scenario.opposed_markers", "scenario.guarded_supplies"),
)
AWARDS = ("enterprises", "other_class_commander_removals", "wealth", "battles", "standing")


def _class(value):
    if type(value) is not int or value not in (1, 2):
        raise ValueError("supply classification 1 or 2")
    return value


def before(*, completed, both_present):
    return _advance(PRE, completed, both_present)


def after(*, completed, both_present):
    return _advance(POST, completed, both_present)


def roster_steps(*, completed, both_present):
    return _advance(ROSTER, completed, both_present)


def scenario(*, faces, enterprises, pairs=None):
    total = _roll(faces, 2)
    a, b = [_count(n) for n in _pair(enterprises)]
    if 4 <= total <= 9:
        open_id, walled_id = SCENARIOS[(total - 4) // 2]
        return {"total": total, "open": open_id, "walled": walled_id, "chooser": None}
    if a == b:
        chooser = _rolloff(pairs)
        if chooser is None:
            return {"request": "roll_off_pair", "total": total}
    else:
        chooser = int(b > a) if total <= 3 else int(b < a)
    return {"total": total, "chooser": chooser, "participant_choice": True}


def announce(*, enterprise_benefits, standing_benefits, announced):
    available = set(_unit_ids(enterprise_benefits)) | set(_unit_ids(standing_benefits))
    chosen = _unit_ids(announced)
    if not set(chosen) <= available:
        raise ValueError("announce only currently available battle benefits")
    return {"usable": list(chosen), "blocked_unannounced": sorted(available - set(chosen))}


def objective_deal(*, shuffled, view_rule=None):
    cards = _unit_ids(shuffled)
    if len(cards) < 6:
        raise ValueError("a shared objective deck must supply two distinct hands of three")
    hands = [cards[:3], cards[3:6]]
    result = {"hands": hands, "remaining": cards[6:], "placed_face_down": True}
    if view_rule is None:
        return {**result, "request": "choose_page_174_or_181"}
    if view_rule not in ("both_read", "read_own"):
        raise ValueError("identify the visibility interpretation")
    return {**result, "visible_to": [cards[:6], cards[:6]] if view_rule == "both_read" else hands}


def objective_claim(*, drawer, claimant, criteria_met, already_claimed, interpretation=None):
    same = _side(drawer) == _side(claimant)
    if _flag(already_claimed) or not _flag(criteria_met):
        return {"claim": False}
    if not same and interpretation is None:
        return {"request": "choose_page_174_or_181"}
    if interpretation not in (None, "either_participant", "drawer_only"):
        raise ValueError("identify the claim interpretation")
    return {"claim": same or interpretation == "either_participant"}


def affiliation_check(
    *,
    current,
    eligible_conflict,
    card_dice,
    participating_restricted_carriers,
    switching_permitted,
    standing,
    faces,
):
    current = _class(current)
    if not _flag(eligible_conflict):
        return {"check_required": False}
    needed = _count(card_dice) + (_count(participating_restricted_carriers) if current == 1 else 0)
    _roll(faces, needed)
    failed = 1 in faces
    switch = failed and _flag(switching_permitted)
    loss = 5 if failed and not switch else 0
    return {
        "check_required": True,
        "dice": needed,
        "failed": failed,
        "classification": 3 - current if switch else current,
        "switch_triggered": switch,
        "standing_after_fixed_penalty": max(1, _count(standing) - loss),
        "on_switch": "m.campaign_class_switch" if switch else None,
    }


def reward(*, reserve_items, earned_items, current_standing, gains, losses):
    ids = _unit_ids(_unit_ids(reserve_items) + _unit_ids(earned_items))
    return {
        "reserve_items": list(ids),
        "standing": max(1, _count(current_standing) + _count(gains) - _count(losses)),
        "distribution": "roster_update_substep_d",
        "printed_distribution_reference": 6,
    }


def income(*, side, reserve, enterprises):
    return holding_income(side, reserve, enterprises)


def duty(*, rank, captive, recovering, used, classification, selected, available_specials=None):
    cls = _class(classification)
    default = {"standard_trade", "secondary_trade", "critical_care", "trade_captive"}
    default.add("claim_bounty" if cls == 1 else "dispose_captive")
    allowed = default | set(_unit_ids(available_specials or []))
    return {
        "eligible": rank in ("commander", "deputy")
        and not _flag(captive)
        and not _flag(recovering)
        and _count(used) == 0
        and selected in allowed
    }


def trade_access(*, classification, market, rating=None, faces=None):
    cls = _class(classification)
    if market not in ("primary", "secondary"):
        raise ValueError("unknown market")
    if (cls, market) in ((1, "primary"), (2, "secondary")):
        return {"access": True, "check": None}
    target = "t.reasoning" if cls == 1 else "t.composure"
    if faces is None:
        return {"request": "2d6_check", "rating": target}
    return {"access": characteristic(target, rating, faces)["passed"], "check": target}


def _ceiling(*, faces, commander, deputies, standing, special, penalty):
    if type(special) is not int:
        raise ValueError("expected a signed modifier")
    return (
        _roll(faces, 2) + 2 * _flag(commander) + _count(deputies) + _count(standing) // 10 + special - penalty
    )


def rare(
    *,
    classification,
    market,
    faces,
    regular_commander,
    regular_deputies,
    standing,
    item_rating,
    special=0,
    accessible=True,
    search_used=False,
):
    cls = _class(classification)
    if market not in ("primary", "secondary"):
        raise ValueError("unknown market")
    if not _flag(accessible) or _flag(search_used):
        return {"search_permitted": False}
    penalty = {(2, "primary"): 2, (1, "secondary"): 1}.get((cls, market), 0)
    ceiling = _ceiling(
        faces=faces,
        commander=regular_commander,
        deputies=regular_deputies,
        standing=standing,
        special=special,
        penalty=penalty,
    )
    return {
        "search_permitted": True,
        "availability": ceiling,
        "item_available": _count(item_rating) <= ceiling,
    }


def restricted(
    *,
    classification,
    faces,
    secondary_commander,
    secondary_deputies,
    standing,
    item_rating,
    special=0,
    accessible=True,
    search_used=False,
):
    cls = _class(classification)
    if not _flag(accessible) or _flag(search_used):
        return {"search_permitted": False}
    ceiling = _ceiling(
        faces=faces,
        commander=secondary_commander,
        deputies=secondary_deputies,
        standing=standing,
        special=special,
        penalty=2 if cls == 1 else 0,
    )
    return {
        "search_permitted": True,
        "availability": ceiling,
        "item_available": _count(item_rating) <= ceiling,
    }


def market(
    *,
    action,
    sufficient_funds=True,
    composition_legal=True,
    support_standing_legal=True,
    in_reserve=True,
    benefit_item=False,
    rare_used=False,
    restricted_used=False,
):
    if action == "hire_member":
        return {"permitted": _flag(sufficient_funds) and _flag(composition_legal), "buy_equipment_now": False}
    if action == "hire_support":
        return {
            "permitted": _flag(sufficient_funds)
            and _flag(composition_legal)
            and _flag(support_standing_legal)
        }
    if action == "sell":
        return {
            "permitted": _flag(in_reserve) and not _flag(benefit_item),
            "settle_with": "m.campaign_resale",
        }
    if action == "list_or_common":
        return {"permitted": _flag(sufficient_funds), "settle_with": "m.market_common_purchase"}
    if action == "seek_rare":
        return {"permitted": not _flag(rare_used), "settle_with": "m.market_two_channel_rare"}
    if action == "seek_restricted":
        return {"permitted": not _flag(restricted_used), "settle_with": "m.market_secondary_restricted"}
    raise ValueError("unknown market action")


def benefits(*, classification, standing):
    cls = _class(classification)
    score = _count(standing)
    if score < 1:
        raise ValueError("standing has a floor of one")
    support = []
    if score >= 5:
        support.append("public_claim_support" if cls == 1 else "restricted_resale_support")
    if score >= 25:
        support.append("partnership_support" if cls == 1 else "market_proxy_support")
    multiplier = 100 if score >= 20 else 50 if score >= 10 else 0
    discount = 25 if score >= 20 else 10 if score >= 10 else 0
    return {
        "unrestricted_secondary_market": cls == 2,
        "can_claim_opposing_bounties": cls == 1,
        "bounty_bonus_percent": multiplier if cls == 1 else 0,
        "secondary_discount_percent": discount if cls == 2 else 0,
        "free_support_entitlements": support,
        "temporary_hire_type": ("individual_claim_contractor" if cls == 1 else "ordinary_external_unit")
        if score >= 15
        else None,
        "free_temporary_hires_per_battle": (1 if cls == 1 else 2) if score >= 15 else 0,
    }


def reset(*, old_class, standing):
    cls = _class(old_class)
    final = max(1, _count(standing) - 3)
    return {
        "old_benefits_removed": True,
        "new_class": 3 - cls,
        "standing": final,
        "benefits": benefits(classification=3 - cls, standing=final),
    }


def wrap(*, still_incapacitated, missed_for_recovery, other_end_events, casualty_checks_complete):
    result = wrap_events(
        still_incapacitated=still_incapacitated,
        missed_for_recovery=missed_for_recovery,
        other_end_events=other_end_events,
        casualty_checks_complete=casualty_checks_complete,
    )
    result["capture_rule"] = "m.market_custody_check"
    return result


def report(
    *,
    side_totals,
    participants,
    casualties_by_side,
    opposing_commanders_by_side,
    final_wealth,
    final_standing,
    controlling_sides,
    pending_unclaimed,
    rating_by_side,
    winner,
    acquired_holding=None,
):
    result = report_battle(
        side_totals=side_totals,
        participants=participants,
        casualties_by_side=casualties_by_side,
        final_wealth=final_wealth,
        final_standing=final_standing,
        controlling_sides=controlling_sides,
        pending_unclaimed=pending_unclaimed,
        rating_by_side=rating_by_side,
        winner=winner,
        acquired_holding=acquired_holding,
    )
    if set(opposing_commanders_by_side) != set(participants):
        raise ValueError("each participant reports opposite-class commander removals")
    for side in participants:
        count = _count(opposing_commanders_by_side[side])
        if count > casualties_by_side[side]:
            raise ValueError("opposing commanders must be included in the casualty count")
        record = result["side_totals"][side]
        record["other_class_commander_removals"] = _count(record["other_class_commander_removals"]) + count
    return result


def ending(*, final_phase_weeks, elapsed_in_final_phase, earlier_phases_finished=True):
    target = _count(final_phase_weeks)
    if target < 3:
        raise ValueError("the final contest phase has a three-week minimum")
    done = _flag(earlier_phases_finished) and _count(elapsed_in_final_phase) >= target
    return {"closed": done, "next": "personal_distinctions_then_class_total" if done else None}


def awards(*, tallies):
    if not tallies:
        raise ValueError("supply the participating sides")
    classes = {side: _class(row["classification"]) for side, row in tallies.items()}
    earned = {}
    scores = {1: 0, 2: 0}
    for category in AWARDS:
        values = {side: _count(row[category]) for side, row in tallies.items()}
        high = max(values.values())
        winners = [side for side, val in values.items() if val == high]
        owner = winners[0] if len(winners) == 1 else None
        earned[category] = owner
        if owner is not None:
            scores[classes[owner]] += 1
    return {
        "personal": earned,
        "classification_points": {"1": scores[1], "2": scores[2]},
        "winning_class": None if scores[1] == scores[2] else (1 if scores[1] > scores[2] else 2),
    }


RULES = {
    "m.enterprise_pre_sequence": before,
    "m.enterprise_post_sequence": after,
    "m.enterprise_roster_sequence": roster_steps,
    "m.enterprise_encounter_table": scenario,
    "m.enterprise_announce_benefits": announce,
    "m.mission_deal": objective_deal,
    "m.enterprise_objective_claim": objective_claim,
    "m.mission_conflict": affiliation_check,
    "m.enterprise_scenario_rewards": reward,
    "m.enterprise_income": income,
    "m.enterprise_duty_access": duty,
    "m.market_cross_access": trade_access,
    "m.market_two_channel_rare": rare,
    "m.market_secondary_restricted": restricted,
    "m.enterprise_market_visit": market,
    "m.enterprise_standing_benefits": benefits,
    "m.market_class_reset": reset,
    "m.enterprise_wrap_events": wrap,
    "m.enterprise_battle_report": report,
    "m.enterprise_end_date": ending,
    "m.enterprise_final_awards": awards,
}
