"""Personal gear checks and resource changes corresponding to pages 72–77."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .rounds import d6


def _sum(faces, count):
    if len(faces) != count:
        raise ValueError(f"Supply {count} dice")
    return sum(map(d6, faces))


def participant_income(reserve, participated, incapacitated, casualty, already_claimed=False, faces=()):
    earned = (_flag(participated) and not _flag(incapacitated) and not _flag(casualty)
              and not _flag(already_claimed))
    income = _sum(faces, 4) if earned else 0
    return {"reserve": _count(reserve) + income, "income": income, "claimed": already_claimed or earned}


def stationary_concealment(moved_in_activation, ranged, next_activation_started=False):
    return {"hit_modifier": -2 if _flag(ranged) and not moved_in_activation and not next_activation_started else 0}


def ability_charm_profile(face, resale_faces=None):
    value = d6(face)
    if value == 1:
        return {"targeting_resolve_modifier": 0, "may_resell": True,
                "resale": None if resale_faces is None else _sum(resale_faces, 3)}
    return {"targeting_resolve_modifier": -1 if value < 6 else -3, "may_resell": False}


def accuracy_field(attack, powered, darkness, face=None, retains_penalty_on_drain=None, conflicting_concealment=False):
    if _flag(conflicting_concealment):
        return {"eligible": False, "reason": "incompatible_concealment_equipment"}
    penalty = {"ranged": -2, "contact": -1}[attack]
    if not _flag(powered):
        return {"hit_modifier": 0, "powered_after": False, "revealed_after": False}
    active = d6(face) != 1
    if not active and retains_penalty_on_drain is None:
        return {"request": "drain_timing_reading", "possible_hit_modifiers": [0, penalty], "powered_after": False}
    return {"hit_modifier": penalty if active or _flag(retains_penalty_on_drain) else 0,
            "powered_after": active, "revealed_after": active and _flag(darkness)}


def access_bonus(reasoning, dice, operation):
    modifier = 2 if operation in ("door_terminal", "container_bypass") else 0
    return characteristic("t.reasoning", reasoning, dice, roll_modifier=modifier)


def apply_restraint(in_base_contact, enemy, reflex=None, face=None):
    if not (_flag(in_base_contact) and _flag(enemy)):
        return {"legal": False}
    passed = characteristic("t.reflex", reflex, [face])["passed"]
    return {"legal": True, "restrained": not passed, "may_move_or_shoot": passed, "contact_hit_modifier": 0 if passed else -2}


def escape_restraint(strength, friendly_base_contacts, dice):
    threshold = _count(strength) + 2 * _count(friendly_base_contacts)
    escaped = _sum(dice, 2) <= threshold
    return {"threshold": threshold, "freed": escaped, "may_move_or_shoot": escaped,
            "contact_hit_modifier": 0 if escaped else -2}


def borrow_composure(friendly, visible, distance, reasoning_target, own_composure, bearer_composure, elect):
    eligible = _flag(friendly) and _flag(visible) and _distance(distance) <= 6 and _count(reasoning_target) >= 8
    return {"eligible": eligible, "composure": bearer_composure if eligible and _flag(elect) else own_composure}


def convert_holding(territory, elect):
    return {"territory": territory, "new_type": "settlement" if _flag(elect) else None,
            "consume_item": elect}


def carry_limit(bounty_specialist, harness):
    return (5 if _flag(bounty_specialist) else 3) + int(_flag(harness))


def increase_carry_capacity(bounty_specialist, slot_costs):
    limit = carry_limit(bounty_specialist, True)
    if any(type(n) is not int or n not in (1, 2) for n in slot_costs):
        raise ValueError("Item slot costs must be one or two")
    return {"slot_limit": limit, "slots_used": sum(slot_costs), "permitted": sum(slot_costs) <= limit}


def capture_escape_item(elect, face=None):
    escaped = _flag(elect) and d6(face) >= 3
    return {"captured": not escaped, "roll_persistent_injury": escaped and face <= 4, "consume_item": escaped}


def random_event_exemption(bearer, eligible):
    others = [unit for unit in eligible if unit != bearer]
    return {"random_pool": others or list(eligible)}


def safe_vertical_drop(falls_or_jumps_down):
    active = _flag(falls_or_jumps_down)
    return {"ignore_descent_damage": active, "skip_descent_dice": active}


def platform_descent(upright_free, edge_gap, horizontal, downward, upward=0):
    allowed = (_flag(upright_free) and _distance(edge_gap) <= 1 and _distance(horizontal) <= 3
               and _distance(downward) <= 12 and _distance(upward) == 0)
    return {"permitted": allowed, "slot_cost": int(allowed)}


def market_document(rarity, listed_price, price_dice, classified_as, discovery_price=None):
    discount = _sum(price_dice, 3)
    exposed = price_dice.count(1) >= 2 or price_dice.count(6) >= 2
    reduced = max(10, _count(listed_price) - discount)
    if exposed and discovery_price not in ("listed", "reduced"):
        return {"request": "discovery_price_reading", "listed": listed_price, "reduced": reduced}
    return {"rarity": _count(rarity) - 2, "price": listed_price if exposed and discovery_price=="listed" else reduced,
            "remove_document": exposed, "classification": 2 if exposed else classified_as}


RULES = {"m.equipment_"+fn.__name__: fn for fn in (participant_income, stationary_concealment, ability_charm_profile,
         accuracy_field, access_bonus, apply_restraint, escape_restraint, borrow_composure, convert_holding,
         increase_carry_capacity, capture_escape_item, random_event_exemption, safe_vertical_drop,
         platform_descent, market_document)}
