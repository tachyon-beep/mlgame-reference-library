"""Campaign progression and pricing, with all choices and random faces supplied by the caller.

Each resolver returns a JSON object. An advancement returns an update for the unit
record. Apply it only when 'applied' is true. Named campaign eligibility and
timing (for example pre-battle vs. reaching six experience) are prerequisites
provided by the calling sequence. No procedure changes its inputs.
"""

import json
from pathlib import Path

from .skill_data import groups
from .skills import acquire


def _price_rows():
    corpus = json.loads((Path(__file__).resolve().parents[1] / "mechanics.json").read_text())
    table = next(rule for rule in corpus["mechanics"] if rule["id"] == "m.upgrade_price_table")
    return {
        choice: (cost, increase)
        for choices, cost, increase in table["parameters"]["rows"]
        for choice in choices
    }


_PRICES = _price_rows()
_TARGET_FLOORS = {
    "t.contact_accuracy": 2, "t.ranged_accuracy": 2, "t.reflex": 2,
    "t.command": 3, "t.composure": 3, "t.resolve": 3, "t.reasoning": 3,
}
_RELATIVE_LIMITS = {
    "t.movement_allowance": 2, "t.strength": 2, "t.resistance": 2,
    "t.reserve_points": 1, "t.attack_count": 1,
}
_CHOSEN_ROLES = {"t.commander", "t.deputy", "t.trainee", "t.specialist"}
_PROMOTE = "specialist_to_deputy_plus_random_primary_skill"
_LINE_OPTIONS = {
    3: ("t.contact_accuracy", "t.ranged_accuracy"), 4: ("t.contact_accuracy", "t.ranged_accuracy"),
    5: ("t.strength", "t.resistance"), 6: ("t.strength", "t.resistance"),
    7: ("t.movement_allowance", "t.reflex"),
    8: ("t.resolve", "t.reasoning"), 9: ("t.resolve", "t.reasoning"),
    10: ("t.command", "t.composure"), 11: ("t.command", "t.composure"),
}


def _integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer of at least {minimum}")
    return value


def _face(value, sides=6):
    if type(value) is not int or not 1 <= value <= sides:
        raise ValueError(f"A D{sides} face must be between 1 and {sides}")
    return value


def _two_d6(dice):
    if not isinstance(dice, list) or len(dice) != 2:
        raise ValueError("Provide two D6 faces")
    return sum(_face(value) for value in dice)


def stat_cap(rating, current, base):
    """The base is for the member's current type; use capacity ratings, not lost wounds."""
    _integer(current, "current", 1)
    _integer(base, "base", 1)
    if rating in _TARGET_FLOORS:
        limit = _TARGET_FLOORS[rating]
        improved = current - 1
        allowed = improved >= limit
    elif rating in _RELATIVE_LIMITS:
        limit = base + _RELATIVE_LIMITS[rating]
        improved = current + 1
        allowed = improved <= limit
    else:
        raise ValueError("Unknown rating ID")
    return {"limit": limit, "allowed": allowed, "improved": improved if allowed else current}


def upgrade_price(choice, role, previous_purchases=0):
    """The previous count is for this exact rating, even if a later injury changed its value."""
    _integer(previous_purchases, "previous_purchases")
    if choice not in _PRICES:
        raise ValueError("Unknown improvement choice")
    base_cost, value = _PRICES[choice]
    permitted = role in _CHOSEN_ROLES and (choice != _PROMOTE or role == "t.specialist")
    repeat_cost = 2 * previous_purchases if choice.startswith("t.") and role != "t.trainee" else 0
    return {"eligible": permitted, "base_experience": base_cost,
            "experience_cost": base_cost + repeat_cost, "value_increase": value}


def _acquire_skill(choice, skill_set, owned, chosen_skill, dice):
    """Accept a named group or its six canonical slot IDs in printed order."""
    if not isinstance(skill_set, dict):
        raise ValueError("Supply the declared skill set and its tier")
    tier = skill_set["tier"]
    if tier not in {"primary", "secondary", "other"}:
        raise ValueError("Invalid access tier")
    required = "secondary" if choice == "random_secondary_skill" else "primary"
    if choice != "random_skill_any_set" and tier != required:
        return {"applied": False, "reason": "ineligible_set"}

    catalog = groups()
    group = skill_set.get("group")
    supplied = skill_set.get("skills")
    if supplied is not None:
        if not isinstance(supplied, list) or len(supplied) != 6:
            raise ValueError("A declared set needs six slot IDs in printed order")
        match = next((name for name, rows in catalog.items()
                      if supplied == [row["id"] for row in rows]), None)
        if group is not None and group != match:
            return {"applied": False, "reason": "ineligible_set"}
        group = match
    if group not in catalog:
        return {"applied": False, "reason": "ineligible_set"}
    ids = [row["id"] for row in catalog[group]]
    chosen = choice == "chosen_primary_skill"
    if chosen and chosen_skill not in ids:
        return {"applied": False, "reason": "ineligible_skill"}
    result = acquire(group, [group], "asset_control", owned,
                     faces=None if chosen else dice,
                     chosen_face=ids.index(chosen_skill)+1 if chosen else None)
    if not result.get("applied"):
        if "request" in result:
            return {"applied": False, "reason": "needs_skill_roll"}
        reason = "ineligible_skill" if result["reason"] == "ineligible_selection" else "no_new_skill_in_set"
        return {"applied": False, "reason": reason}
    return {"skill": result["skill"], "effects": result["effects"],
            **({} if chosen else {"dice_used": result["dice_used"]})}


def awarded_upgrade(role, choice, experience, value, advancements, quote, change):
    """Commit one fully resolved purchase using its applicable experience and value costs."""
    return {"applied": True, "role": "t.deputy" if choice == _PROMOTE else role,
            "experience": experience - quote["experience_cost"],
            "value": value + quote["value_increase"], "advancements": advancements + 1, **change}


def purchase_upgrade(role, choice, experience, value, advancements, previous_purchases=0,
                     current=None, base=None, skill_set=None, owned_skills=None,
                     chosen_skill=None, dice=None):
    """Asset-control campaign. For a skill, supply one permitted set from the member's profile."""
    quote = upgrade_price(choice, role, previous_purchases)
    _integer(value, "value")
    _integer(advancements, "advancements")
    if not quote["eligible"]:
        return {"applied": False, "reason": "ineligible_role"}
    if _integer(experience, "experience") < quote["experience_cost"]:
        return {"applied": False, "reason": "insufficient_experience"}
    if choice.startswith("t."):
        bound = stat_cap(choice, current, base)
        if not bound["allowed"]:
            return {"applied": False, "reason": "rating_at_cap"}
        change = {"rating": choice, "new_rating": bound["improved"],
                  "purchases_for_rating": previous_purchases + 1}
    else:
        change = _acquire_skill(choice, skill_set, owned_skills or [], chosen_skill, dice or [])
        if "reason" in change:
            return change
    return awarded_upgrade(role, choice, experience, value, advancements, quote, change)


def _line_upgrade(reset_balance, experience, value, dice, ratings, base_ratings,
                  selected_rating, role, *, options=_LINE_OPTIONS, value_by_total=None):
    _integer(value, "value")
    if role != "t.line_member":
        return {"applied": False, "reason": "ineligible_role"}
    if _integer(experience, "experience") < 6:
        return {"applied": False, "reason": "insufficient_experience"}
    total = _two_d6(dice)
    pair = options.get(total, ())
    eligible = {}
    for rating in pair:
        improvement = stat_cap(rating, ratings[rating], base_ratings[rating])
        if improvement["allowed"]:
            eligible[rating] = improvement["improved"]
    remaining = 0 if reset_balance else experience - 6
    if not eligible:
        return {"applied": True, "role": "t.specialist", "experience": remaining, "value": value}
    if selected_rating is None and len(eligible) == 1:
        selected_rating = next(iter(eligible))
    if selected_rating not in eligible:
        return {"applied": False, "reason": "choose_eligible_rating", "choices": list(eligible)}
    return {"applied": True, "role": role, "experience": remaining,
            "value": value + (value_by_total[total] if value_by_total else _PRICES[selected_rating][1]),
            "rating": selected_rating,
            "new_rating": eligible[selected_rating]}


def line_upgrade(experience, value, dice, ratings, base_ratings, selected_rating=None,
                 role="t.line_member"):
    """Asset-control version: deduct six once at this pre-battle award."""
    return _line_upgrade(False, experience, value, dice, ratings, base_ratings, selected_rating, role)


def line_upgrade_reset(experience, value, dice, ratings, base_ratings, selected_rating=None,
                       role="t.line_member"):
    """Two-market and scarcity versions: reset the balance to zero on resolving this award."""
    return _line_upgrade(True, experience, value, dice, ratings, base_ratings, selected_rating, role)


def direct_experience(removed_roles):
    """Supply one role for each directly removed enemy; later removals do not enter this list."""
    return {"experience_gained": sum(1 + (role in {"t.commander", "t.deputy"}) for role in removed_roles)}


def standing_change(standing, gained, lost):
    _integer(standing, "standing", 1)
    return {"standing": max(1, standing + _integer(gained, "gained") - _integer(lost, "lost"))}


def resale(value, die):
    return {"currency_gained": max(5, _integer(value, "value") - 10 * _face(die))}


def restricted_resale(value, die):
    return {"currency_gained": max(5, _integer(value, "value") - 10 * _face(die, 3))}


def standing_discount(price, standing):
    _integer(price, "price")
    _integer(standing, "standing", 1)
    if standing < 10:
        return {"price": price, "discount_percent": 0}
    percent = 25 if standing >= 20 else 10
    return {"price": price * (100 - percent) // 500 * 5, "discount_percent": percent}


def substitute_offer(price, rarity, contact_trait):
    """Catalogue input must identify whether the contact trait applies to this item."""
    _integer(price, "price")
    _integer(rarity, "rarity", 1)
    if type(contact_trait) is not bool:
        raise ValueError("contact_trait must be a boolean")
    return {"price": price * 80 // 500 * 5, "rarity": rarity - 2,
            "restricted_rating": rarity - 2,
            "added_trait": "contact_risk" if contact_trait else "item_instability"}


def support_capacity(standing, counted_members, type_limits, event_standing_loss=False):
    """Include support and combat auxiliaries. Exclude any expressly capacity-exempt benefit.

    The result states how many dismissals are necessary and their per-type minima.
    The participant chooses which individual members to dismiss.
    """
    limit = 1 + _integer(standing, "standing", 1) // 5
    if type(event_standing_loss) is not bool:
        raise ValueError("event_standing_loss must be a boolean")
    by_type = {}
    total = 0
    for kind, count in counted_members.items():
        total += _integer(count, "member count")
        type_limit = _integer(type_limits[kind], "type limit")
        if count > type_limit:
            by_type[kind] = count - type_limit
    excess = 0 if event_standing_loss else max(0, total - limit)
    return {"capacity": limit, "remove_at_least": max(excess, sum(by_type.values())),
            "type_removal_minimums": by_type}


def alternate_support_limit(standing):
    """This native template's support table has its second allowance at ten."""
    return {"capacity": max(1, _integer(standing, "standing", 1) // 5)}


def available_purchases(dice, standing, commander_trading, deputies_trading, modifier=0,
                        balance=0, purchases=None):
    """One asset-control rare search. Supply selected catalogue lines with item, rarity, price."""
    if type(commander_trading) is not bool or type(modifier) is not int:
        raise ValueError("Supply boolean commander_trading and an integer modifier")
    ceiling = (_two_d6(dice) + 2 * commander_trading + _integer(deputies_trading, "deputies_trading")
               + _integer(standing, "standing", 1) // 10 + modifier)
    _integer(balance, "balance")
    acquired = []
    spent = 0
    for item in purchases or []:
        if _integer(item["rarity"], "rarity", 1) > ceiling:
            return {"applied": False, "ceiling": ceiling, "reason": "rarity_above_ceiling"}
        spent += _integer(item["price"], "price")
        acquired.append(item["item"])
    if spent > balance:
        return {"applied": False, "ceiling": ceiling, "reason": "insufficient_currency"}
    return {"applied": True, "ceiling": ceiling, "balance": balance - spent,
            "add_to_reserve": acquired}


RULES = {
    "m.campaign_stat_caps": stat_cap,
    "m.campaign_support_capacity": support_capacity,
    "m.roster_template_support_cap": alternate_support_limit,
    "m.campaign_availability": available_purchases,
    "m.upgrade_price_table": upgrade_price,
    "m.campaign_upgrade": purchase_upgrade,
    "m.campaign_line_upgrade": line_upgrade,
    "m.line_upgrade_reset": line_upgrade_reset,
    "m.campaign_experience_direct": direct_experience,
    "m.campaign_standing_change": standing_change,
    "m.campaign_resale": resale,
    "m.support_resale_service": restricted_resale,
    "m.market_standing_discount": standing_discount,
    "m.partnership_discount_substitute": substitute_offer,
}
