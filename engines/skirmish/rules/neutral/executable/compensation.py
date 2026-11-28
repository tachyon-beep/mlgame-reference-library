"""Compensation deck on page 425, in its printed row order."""
from collections import Counter

from .ambush import _count
from .cachebattle import _flag
from .checks import _records
from .rounds import d6
from .scenarios import _d3


def deck(shuffled):
    entries = next(r["parameters"]["card_ids"] for r in _records() if r["id"] == "m.compensation_deck_build")
    if Counter(shuffled) != Counter(entries):
        raise ValueError("Supply a shuffle of the thirteen compensation cards")
    return {"deck": list(shuffled)}


def exchange(own_rating, opposing_rating, regular_draws, elect):
    valid = _count(opposing_rating) - _count(own_rating) >= 400 and _count(regular_draws) >= 2
    used = int(valid and _flag(elect))
    return {"eligible": valid, "ordinary_draws": regular_draws - 2 * used, "compensation_draws": used}


def _currency(faces, count):
    if len(faces) != count:
        raise ValueError(f"Expected {count} currency dice")
    return 10 * sum(d6(d) for d in faces)


def casualty_bounty(enemy_remover, remover_rank, experience_die=None, currency_dice=()):
    eligible = _flag(enemy_remover) and remover_rank in ("commander", "deputy")
    return {"experience": _d3(experience_die) if eligible else 0,
            "currency": _currency(currency_dice, 2) if eligible else 0}


def removal_xp(enemy_casualties):
    return {"extra_experience": _count(enemy_casualties)}


def loan(market_gear, value, rarity, price_dice, won):
    limit = _currency(price_dice, 3)
    legal = _flag(market_gear) and _count(value) <= limit and _count(rarity) <= 10
    return {"limit": limit, "can_equip_this_battle": legal, "may_keep": legal and _flag(won)}


def training(first_activation, elect, chosen_primary=None, chosen_secondary=None,
             primary_groups=None, secondary_groups=None):
    if not _flag(first_activation):
        return {"reveal": False}
    if not _flag(elect):
        return {"reveal": True, "granted": []}
    from .skill_data import groups
    if primary_groups is None or secondary_groups is None:
        return {"reveal": True, "request": "eligible_primary_and_secondary_groups"}
    catalogue = groups()
    for choice, access in ((chosen_primary, primary_groups), (chosen_secondary, secondary_groups)):
        if not set(access) <= catalogue.keys():
            raise ValueError("Unknown skill group")
        if choice not in {slot["id"] for group in access for slot in catalogue[group]}:
            return {"reveal": True, "granted": [], "reason": "ineligible_skill"}
    if chosen_primary == chosen_secondary:
        return {"reveal": True, "granted": [], "reason": "duplicate_skill"}
    return {"reveal": True, "granted": [chosen_primary, chosen_secondary], "expires": "battle_end"}


def recovery(in_recovery, elect_swap):
    eligible = _flag(in_recovery)
    return {"eligible": eligible, "clear_absence": eligible, "swap_one_crew_member": eligible and _flag(elect_swap)}


def initial_injury(opposing):
    return {"minor_injuries_at_start": int(_flag(opposing))}


def casualty_income(casualties, dice):
    return {"currency": _currency(dice, _count(casualties))}


def survivor_income(survivors_without_removal, dice):
    return {"currency": _currency(dice, 3 if _count(survivors_without_removal) else 0)}


def command_credit(enemy_removed_by_assignee, enemy_rank):
    return {"standing": 6 if _flag(enemy_removed_by_assignee) and enemy_rank in ("commander", "deputy") else 0}


def survivor_xp(removed, succumbed, face=None):
    return {"experience": 0 if _flag(removed) or _flag(succumbed) else d6(face)}


def medical(elect):
    return {"fee_waivers": int(_flag(elect)), "currency_paid": 0}


def hire(model_available, eligible_contract, value, elect=True):
    if not _flag(model_available):
        return {"discard": True, "replacement_draws": 1}
    legal = _flag(eligible_contract) and _count(value) <= 200
    return {"may_hire": legal, "add_before_deployment": legal and _flag(elect), "fee": 0}


RULES = {"m.compensation_deck_build": deck, "m.compensation_draw": exchange,
         "m.card_assignee_bounty": casualty_bounty, "m.card_bonus_removal_xp": removal_xp,
         "m.card_market_loan": loan, "m.card_first_training": training, "m.card_clear_absence": recovery,
         "m.card_start_injury": initial_injury, "m.card_outcome_income": casualty_income,
         "m.card_survivor_income": survivor_income, "m.card_command_credit": command_credit,
         "m.card_survivor_xp": survivor_xp, "m.card_medical_waiver": medical, "m.card_hire_allowance": hire}
