"""Setup, classification and phase transitions in the two-market campaign."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .holdings import contested_stake


def alignment(template, chosen=None, current=None):
    policies = {"ordinary": ([1, 2], True), "roster_132": ([1, 2], True),
                "roster_125": ([2], False), "roster_122": ([2], False),
                "roster_109": ([1], True), "roster_113": ([1], False)}
    if template not in policies:
        return {"unresolved": "template_outside_alignment_table"}
    starts, switchable = policies[template]
    if current is not None:
        if current not in (1, 2):
            raise ValueError("Unknown current classification")
        return {"possible_new_class": 3 - current if switchable and (template != "roster_109" or current == 1) else None}
    return {"starting_options": starts, "permitted": chosen in starts, "record_next_to_standing": True}


def hire(classification, unit_category, marked, founding_specific=False, already_owned=False, ordinary_template=True):
    if classification not in (1, 2):
        raise ValueError("Unknown classification")
    if unit_category not in ("roster_member", "support", "combat_auxiliary", "contract", "unique_contract", "companion"):
        raise ValueError("Unknown member category")
    restricted = classification == 2
    if restricted and ordinary_template and _flag(founding_specific) and unit_category in ("companion", "combat_auxiliary", "unique_contract"):
        return {"may_acquire": False, "may_keep_existing": bool(already_owned and unit_category != "unique_contract")}
    flag = _flag(marked) or (restricted and unit_category == "contract")
    if flag and not restricted:
        return {"may_acquire": False, "may_field": False}
    eligible = not (restricted and not flag and unit_category in ("support", "combat_auxiliary", "unique_contract"))
    return {"may_acquire": eligible, "may_field": eligible, "restricted_marker": flag}


def class_access(classification, partner_class=None):
    if classification not in (1, 2) or partner_class not in (None, 1, 2):
        raise ValueError("Unknown classification")
    first = classification == 1
    return {"normal_market": "standard" if first else "restricted", "alliance_family": "commercial" if first else "alternative",
            "all_members_subject_to_bounty": not first,
            "can_trade_captive_to_partner": partner_class is not None and (not first or partner_class == 1)}


def switch(current, permitted, trigger, voluntary_used, former_support, combat_auxiliaries, alliances):
    if current not in (1, 2) or trigger not in ("declared_between_battles", "detected_conflict"):
        raise ValueError("Unknown classification transition")
    used = _flag(voluntary_used)
    if not _flag(permitted) or (used and trigger == "declared_between_battles"):
        return {"changed": False}
    return {"changed": True, "classification": 3-current, "voluntary_switch_used": used or trigger == "declared_between_battles",
            "remove_support": _unit_ids(former_support), "retain_combat_auxiliaries": _unit_ids(combat_auxiliaries),
            "immediate_alliance_tests": _unit_ids(alliances), "alliance_test_modifier": 3,
            "standing_rule": "m.market_class_reset"}


def opening(participants, shuffled, expanded=False):
    sides = _unit_ids(participants)
    cards = _unit_ids(shuffled)
    total = 52 if _flag(expanded) else 26
    if len(cards) != total:
        raise ValueError("Supply all physical card IDs in shuffled order")
    if len(sides) * 2 > total:
        return {"unresolved": "insufficient_enterprises"}
    return {"holdings": {s: cards[2*i:2*i+2] for i,s in enumerate(sides)}, "unclaimed": cards[2*len(sides):]}


def combined(enabled, stake_type, phase, owner, challenger, respondent):
    if challenger == respondent or stake_type not in ("enterprise","territory") or phase not in ("expansion","contest"):
        raise ValueError("Unknown stake configuration")
    return {"permitted": (stake_type == "enterprise" or _flag(enabled)) and
            (owner is None if phase == "expansion" else owner == respondent)}


def phase_transition(phase, active_weeks_completed, unclaimed, contest_weeks=None):
    week = _count(active_weeks_completed)
    available = _unit_ids(unclaimed)
    if phase == "expansion":
        finished = week >= 3 or not available
        return {"next": "downtime" if finished else "expansion", "lost_unclaimed": available if finished else []}
    if phase == "downtime":
        return {"next": "contest" if week >= 1 else "downtime"}
    if phase != "contest":
        raise ValueError("Unknown phase")
    target = 3 if contest_weeks is None else _count(contest_weeks)
    if target < 3:
        raise ValueError("Final phase lasts at least three campaign weeks")
    if contest_weeks is None and week >= 3:
        return {"minimum_met": True, "use_configured_end_date": True}
    return {"next": "campaign_end" if week >= target else "contest"}


def challenge(phase, requester, respondent, stake_owner, time_remaining, issued, outstanding, received_number,
              decision, rescue_instead=False, holds_requester_member=False):
    if requester == respondent or phase not in ("expansion","contest"):
        raise ValueError("Invalid challenge")
    issued_count, remaining = _count(issued), _count(outstanding)
    if decision == "issue":
        allowed = _flag(time_remaining) and (issued_count == 0 or remaining == 0)
        if _flag(rescue_instead):
            return {"may_issue_rescue_instead": allowed and _flag(holds_requester_member), "reserve_stake": False}
        valid = stake_owner is None if phase == "expansion" else stake_owner == respondent
        return {"may_issue": allowed and valid, "reserve_unclaimed": allowed and valid and phase == "expansion"}
    if decision != "decline":
        raise ValueError("Choose issue or decline")
    waived = _count(received_number) >= 2 and issued_count >= 1
    return {"penalty_free": waived, "stake_owner": stake_owner if waived else requester}


def settlement(phase, prior_owner, challenger, challenged, result):
    if phase not in ("expansion","contest"):
        raise ValueError("Unknown phase")
    if (phase == "expansion" and prior_owner is not None) or (phase == "contest" and prior_owner != challenged):
        raise ValueError("Ineligible stake")
    if result not in ("challenger_win", "respondent_win", "draw"):
        raise ValueError("Supply a played battle result")
    return contested_stake(prior_owner, challenger, challenged, result)


def downtime_window(reading=None):
    options = {"phase_sequence": "after_expansion", "literal_sentence": "after_contest"}
    if reading is None:
        return {"unresolved": "conflicting_phase_name", "options": options}
    return {"window": options[reading], "steps": ["clear_recovery", "promote_eligible_trainees", "recruitment_grant"]}


def report(side, battle_count, controlled, nominated, opposing_commanders_removed, wealth, standing):
    return {"side": side, "battles": _count(battle_count), "enterprises": _unit_ids(controlled),
            "reserved_unclaimed": _unit_ids(nominated), "other_class_commander_removals": _count(opposing_commanders_removed),
            "wealth": _count(wealth), "standing": max(1, _count(standing))}


def founding(side, template, classification, members, controlled, reserve_currency, reserve_items):
    from .n137 import initial_members
    _unit_ids([side,])
    decision = alignment(template, classification)
    if "unresolved" in decision:
        return decision
    if not decision["permitted"]:
        return {"permitted": False}
    return {"side": side, "template": template, "classification": classification,
            "standing": 1, "members": initial_members(members),
            "individual_cards_required": [row["id"] for row in members],
            "enterprises": _unit_ids(controlled), "reserve_currency": _count(reserve_currency),
            "reserve_items": _unit_ids(reserve_items)}


RULES = {"m.enterprise_roster_records": founding, "m.enterprise_alignment": alignment, "m.enterprise_hire_class": hire, "m.enterprise_class_rights": class_access,
         "m.campaign_class_switch": switch, "m.enterprise_initial_deal": opening,
         "m.enterprise_combined_stakes": combined, "m.enterprise_phase_transition": phase_transition,
         "m.enterprise_challenge": challenge, "m.enterprise_stake_result": settlement,
         "m.enterprise_break_window": downtime_window, "m.enterprise_result_report": report}
