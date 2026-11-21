"""Page 94 charge, contact and market skills."""
from .ambush import _count
from .cachebattle import _flag
from .dice import three


def available_member_income(reserve, in_custody, injury_absence, face=None):
    eligible = not (_flag(in_custody) or _flag(injury_absence))
    income = 10 * three(face) if eligible else 0
    return {"income": income, "reserve": _count(reserve) + income}


def charge_variable_attacks(ordinary_charge_dice, face):
    return {"attack_dice": _count(ordinary_charge_dice) + three(face), "hit_modifier_for_all": -1}


def single_contact_strike(elect, sidearm, hit=None, strength=None, damage=None):
    if not _flag(elect) or _flag(sidearm):
        return {"use_ordinary_pool": True}
    if hit is None:
        return {"roll_contact_attacks": 1}
    if not _flag(hit):
        return {"hits": 0}
    return {"hits": 1, "strength": 2 * _count(strength), "damage": 2 * _count(damage),
            "armour_save_allowed": False}


def rare_visit_bonus(availability_total, primary_trade_duty=True, scarcity_variant=False):
    applies = _flag(primary_trade_duty) and not _flag(scarcity_variant)
    return {"availability_total": _count(availability_total) + int(applies)}


def single_purchase_discount(prices, selected_index=None, previously_used=False,
                             primary_trade_duty=True, scarcity_variant=False, minimum_price=None):
    result = [_count(price) for price in prices]
    used = _flag(previously_used)
    if selected_index is not None and not used and _flag(primary_trade_duty) and not _flag(scarcity_variant):
        index = _count(selected_index)
        if index >= len(result):
            raise ValueError("Choose one purchased item by zero-based index")
        if result[index] < 20 and minimum_price is None:
            return {"request": "agree_minimum_price", "listed_price": result[index]}
        adjusted = result[index] - 20
        result[index] = max(_count(minimum_price), adjusted) if minimum_price is not None else adjusted
        used = True
    return {"prices": result, "discount_used": used}


RULES = {"m.skill_" + fn.__name__: fn for fn in (available_member_income, charge_variable_attacks,
         single_contact_strike, rare_visit_bonus, single_purchase_discount)}
