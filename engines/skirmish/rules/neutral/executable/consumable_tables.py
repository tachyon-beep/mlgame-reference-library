"""Tabletop item charges, temporary ratings, game actions and campaign consequences.

Each call resolves one timing window. Published dice use their observed faces;
undefined characteristic checks take explicit participant-adjudicated results.
"""

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import _records, characteristic
from .rounds import d6
from .scenarios import _d3

ABILITY = next(
    r["parameters"]["ability_by_d6"] for r in _records() if r["id"] == "m.consumable_draw_ability"
)
SKILLS = [
    "m.skill_waive_suppression",
    "m.skill_reduce_injury_pool",
    "m.skill_prepare_recovery",
    "m.skill_charge_extra_die",
]


def _two(faces):
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("Supply two D6 faces")
    return sum(d6(x) for x in faces)


def _code(value):
    if type(value) is not int or not (1 <= value // 10 <= 6 and 1 <= value % 10 <= 6):
        raise ValueError("Invalid D66 result")
    return value


def supplier(*, item_type, established_types, quantity, allocations):
    established = _unit_ids(established_types)
    if not isinstance(item_type, str) or not item_type or _count(quantity) == 0:
        raise ValueError("A purchase requires a type and at least one charge")
    issued = sum(_count(n) for n in allocations.values())
    if issued > quantity:
        raise ValueError("Cannot allocate more charges than purchased")
    return {
        "type": item_type,
        "allocations": dict(allocations),
        "add_to_reserve": quantity - issued,
        "this_purchase_common_from_source": item_type in established,
        "check_supplier_after_purchase": item_type in established,
        "established_types": established if item_type in established else [*established, item_type],
    }


def supply_loss(*, type_purchased, established_types, through_established_source, die=None):
    ids = _unit_ids(established_types)
    through = _flag(through_established_source)
    if through and type_purchased not in ids:
        raise ValueError("Identify the established supplier")
    lost = through and d6(die) == 1
    return {
        "established_types": [v for v in ids if not lost or v != type_purchased],
        "next_purchase_common": type_purchased in ids and not lost,
    }


def use(*, charges, window, standing=False):
    if window not in ("before_battle", "activation"):
        raise ValueError("Unknown charge-use window")
    ok = _count(charges) > 0 and (window == "before_battle" or _flag(standing))
    return {
        "applied": ok,
        "charges": charges - int(ok),
        "repeatable_actions_spent": int(ok and window == "activation"),
        "default_duration": "this_battle" if ok else None,
    }


def overlap(*, other_active_count, total_taken_including_current, window, die=None):
    others = _count(other_active_count)
    total = _count(total_taken_including_current)
    if total < others + 1:
        raise ValueError("Count this charge and all the other active charges")
    if window not in ("before_battle", "first_activation", "on_use"):
        raise ValueError("Unknown mixing window")
    required = others > 0 and window != "before_battle"
    reaction = required and d6(die) <= total
    return {
        "check_required": required,
        "defer_to_first_activation": others > 0 and window == "before_battle",
        "remove_from_action": reaction,
        "recovery_absence": reaction,
        "persistent_injury_rolls": 0,
    }


def compulsory(*, engaged, incapacitated, visible_enemy_in_charge_reach):
    forced = not (_flag(engaged) or _flag(incapacitated))
    choices = ["advance_toward_nearest_enemy"] if forced else []
    if forced and visible_enemy_in_charge_reach:
        choices.append("charge_visible_enemy_in_range")
    return {
        "compulsory_options": choices,
        "required_move_actions_min": 1 if forced else 0,
        "granted_skills": list(SKILLS),
        "all_item_target_procedure": "m.random_visible_recipient",
    }


def _dependency(stage, dependent, resistance, die, penalty, used, faces, funds, release):
    was = _flag(dependent)
    if stage == "wrap":
        failed = (
            _flag(used)
            and not characteristic("t.resistance", resistance, [die], roll_modifier=penalty)["passed"]
        )
        return {"dependent": was or failed}
    if stage == "pay_to_clear":
        if not was:
            return {"dependent": False, "cost": 0, "funds": _count(funds)}
        cost = 10 * _two(faces)
        pay = _count(funds) >= cost and _flag(release)
        return {"dependent": not pay, "cost": cost, "funds": funds - cost if pay else funds}
    raise ValueError("Choose wrap, before_battle or pay_to_clear")


def advance_dependency(
    *, stage, dependent=False, resistance=None, die=None, used=False, faces=None, funds=0, release=False
):
    if stage == "before_battle":
        return {"crew_eligible": not _flag(dependent) or _flag(used)}
    return _dependency(stage, dependent, resistance, die, 2, used, faces, funds, release)


def distance_dependency(
    *, stage, dependent=False, resistance=None, die=None, used=False, faces=None, funds=0, release=False
):
    if stage == "before_battle":
        return {"crew_eligible": not _flag(dependent) or d6(die) >= 4}
    return _dependency(stage, dependent, resistance, die, 0, used, faces, funds, release)


def ability(*, die, ability_die=None):
    f = d6(die)
    return {"unstable": f in (1, 6), "ability": ABILITY[d6(ability_die) - 1] if f >= 2 else None}


def move_hit(*, target_kind, gap, in_sight, hit, displacement_d3=None):
    ok = target_kind in ("enemy", "obstacle") and _distance(gap) <= 12 and _flag(in_sight)
    return {
        "may_attack": ok,
        "move_selected_target_inches": _d3(displacement_d3) if ok and _flag(hit) else 0,
        "choose_direction": bool(ok and hit),
    }


def aftermath(*, used, resolve, faces=None, roll_modifier=0):
    if not used:
        return {"resolve": resolve, "permanent_unstable_start": False}
    result = characteristic("t.resolve", resolve, faces, roll_modifier=roll_modifier)
    return {
        "resolve": resolve + int(not result["passed"]),
        "permanent_unstable_start": _two(faces) == 12,
    }


def six_tests(*, ratings, check_faces, improvements_d3, adjudicated_passes=None):
    tests = (
        "t.movement_allowance",
        "t.strength",
        "t.resistance",
        "t.reflex",
        "t.attack_count",
        "t.composure",
    )
    undefined = ("t.movement_allowance", "t.attack_count")
    target_ratings = ("t.reflex", "t.composure")
    rulings = adjudicated_passes or {}
    missing = [key for key in undefined if key not in rulings]
    if missing:
        return {"request": "adjudicate_undefined_checks", "ratings": missing}
    passes = {}
    updated = dict(ratings)
    for key in tests:
        passed = (
            _flag(rulings[key])
            if key in undefined
            else characteristic(key, ratings[key], check_faces[key])["passed"]
        )
        passes[key] = passed
        if passed:
            improvement = _d3(improvements_d3[key])
            updated[key] += -improvement if key in target_ratings else improvement
    for key in ("t.command", "t.reasoning", "t.resolve"):
        updated[key] = max(10, ratings[key])
    return {"ratings": updated, "passed": passes}


def six_aftermath(*, faces, persistent_results=None):
    total = _two(faces)
    if total == 2:
        return {"delete_from_roster": True, "recovery_absence": False}
    if total < 12:
        return {"delete_from_roster": False, "recovery_absence": True}
    for code in persistent_results or []:
        if _code(code) < 61:
            return {"delete_from_roster": False, "persistent_result": code}
    return {"request": "roll_persistent_injury", "reroll_61_to_66": True}


def block_action(
    *,
    resistance=None,
    faces=None,
    stage="attempt",
    release_encounter=False,
    target_is_held_detainee=False,
):
    if stage == "captive_use":
        return {"may_apply_to_detainee": _flag(release_encounter) and _flag(target_is_held_detainee)}
    if stage != "attempt":
        raise ValueError("Choose attempt or captive_use")
    total = _two(faces) + _count(resistance)
    return {
        "total": total,
        "action_spent_without_effect": total < 12,
        "charge_effect_active": total < 12,
        "may_resolve_attempt": total >= 12,
    }


def full_move(
    *,
    stage,
    resistance=None,
    faces=None,
    choose_expiry=False,
    movement_die=None,
    path_to_enemy_contact=None,
    path_to_one_inch_stop=None,
    path_to_edge=None,
    release_encounter=False,
    target_is_held_detainee=False,
):
    if stage == "captive_use":
        return {"may_apply_to_detainee": _flag(release_encounter) and _flag(target_is_held_detainee)}
    if stage == "expiry":
        ends = _flag(choose_expiry) and _two(faces) + _count(resistance) >= 12
        return {"effect_active": not ends, "remaining_activation_action_cap": 1 if ends else None}
    if stage == "after_expiry":
        return {"remaining_activation_action_cap": 1}
    if stage != "move":
        raise ValueError("Choose move, expiry or after_expiry")
    distance = d6(movement_die)
    reaches = path_to_enemy_contact is not None and _distance(path_to_enemy_contact) <= distance
    if reaches:
        distance = path_to_enemy_contact
    elif path_to_one_inch_stop is not None:
        distance = min(distance, _distance(path_to_one_inch_stop))
    falls = path_to_edge is not None and _distance(path_to_edge) < distance
    return {
        "distance_before_fall_or_contact": path_to_edge if falls else distance,
        "engage_enemy": bool(reaches and not falls),
        "fall": falls,
        "all_item_target_procedure": "m.random_visible_recipient",
    }


def contact_ratings(
    *,
    stage,
    dependent=False,
    used=False,
    contact=None,
    reflex=None,
    attacks=None,
    resistance=None,
    die=None,
    voluntary_absence=False,
):
    if stage == "wrap":
        return _dependency(stage, dependent, resistance, die, 0, used, None, 0, False)
    if stage == "clear":
        clear = _flag(dependent) and _flag(voluntary_absence)
        return {"dependent": dependent and not clear, "take_recovery_absence": clear}
    if stage != "battle":
        raise ValueError("Choose battle, wrap or clear")
    base = [_count(x) for x in (contact, reflex, attacks)]
    if used:
        values = (3, 3, attacks) if dependent else (2, 2, attacks + 1)
    elif dependent:
        values = (max(5, contact), max(5, reflex), min(1, attacks))
    else:
        values = base
    return dict(zip(("contact", "reflex", "attacks"), values))


def speed(*, stage, movement, reflex, resistance=None, faces=None):
    if stage not in ("use", "end_phase"):
        raise ValueError("Choose use or end_phase")
    ends = stage == "end_phase" and _two(faces) + _count(resistance) >= 10
    return {
        "active": not ends,
        "movement": _count(movement) + (0 if ends else 2),
        "reflex": _count(reflex) if ends else 2,
    }


def negate(
    *, stage, charge_available, result=None, die=None, equipment_distributed=False, roster_updated=False
):
    if stage not in ("new", "existing"):
        raise ValueError("Unknown injury window")
    legal = _flag(charge_available) and (
        stage == "new" or _flag(equipment_distributed) and not _flag(roster_updated)
    )
    if not legal:
        return {"charge_spent": False, "negate": False}
    cancel = _code(result) != 66 if stage == "new" else d6(die) >= 5
    return {"charge_spent": True, "negate": cancel}


RULES = {
    "m.consumable_supplier": supplier,
    "m.consumable_supply_loss": supply_loss,
    "m.consumable_use": use,
    "m.consumable_overlap": overlap,
    "m.consumable_compulsory_advance": compulsory,
    "m.consumable_advance_dependency": advance_dependency,
    "m.consumable_distance_dependency": distance_dependency,
    "m.consumable_draw_ability": ability,
    "m.consumable_move_hit_target": move_hit,
    "m.consumable_ability_aftermath": aftermath,
    "m.consumable_six_rating_tests": six_tests,
    "m.consumable_six_rating_aftermath": six_aftermath,
    "m.consumable_block_action": block_action,
    "m.consumable_full_distance_move": full_move,
    "m.consumable_contact_ratings": contact_ratings,
    "m.consumable_speed_expiry": speed,
    "m.consumable_negate_persistent_injury": negate,
}
