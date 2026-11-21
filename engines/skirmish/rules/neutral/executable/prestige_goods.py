"""Personal equipment and the shared collectible on page 83."""
from .ambush import _count
from .cachebattle import _flag
from .checks import characteristic
from .dice import three
from .rounds import d6


def access(role, shared_collectible=False):
    shared = _flag(shared_collectible)
    return {"permitted": shared or role in ("commander", "deputy"),
            "destination": "reserve_inventory" if shared else "recipient"}


def finished_weapon(failed_supply=False, used_this_battle=False, elect=False):
    retry = _flag(failed_supply) and not _flag(used_this_battle) and _flag(elect)
    return {"command_improvement": 1, "reroll_supply": retry, "used_this_battle": used_this_battle or retry}


def quality_weapon(event, is_weapon=True, price=None, replace_equipped=False, failed=False,
                   used_this_round=False, elect=False):
    if not _flag(is_weapon):
        return {"eligible": False}
    if event == "purchase":
        return {"price": 5 * ((_count(price) + 3) // 4),
                "ordinary_copy_to_reserve": _flag(replace_equipped)}
    if event == "hit":
        retry = _flag(failed) and not _flag(used_this_round) and _flag(elect)
        return {"reroll_hit": retry, "used_this_round": used_this_round or retry}
    raise ValueError("Choose purchase or hit")


def hire_discount(event, fee=None, die=None, elect=False, used_this_game=False,
                  commander_died_and_removed=False):
    if event == "hire":
        price = _count(fee)
        if not _flag(elect):
            return {"fee": price, "used": False}
        return {"fee": max(10, price - 10*d6(die)), "used": True}
    if event == "settlement":
        stolen = _flag(used_this_game) and d6(die) == 1
        return {"remove_hire": stolen, "remove_collectible": stolen or _flag(commander_died_and_removed)}
    raise ValueError("Choose hire or settlement")


def sale(elect, reserve, table_face=None, value_face=None, reasoning=None, reasoning_faces=None):
    balance = _count(reserve)
    if not _flag(elect):
        return {"sold": False, "reserve": balance}
    face = d6(table_face)
    if face == 6:
        if reasoning_faces is None:
            return {"request": "commander_reasoning_check"}
        passed = characteristic("t.reasoning", reasoning, reasoning_faces)["passed"]
        amount = (50 if passed else 20) * d6(value_face)
    elif face == 1:
        amount = 5 * three(value_face)
    else:
        amount = (10 if face <= 3 else 20) * d6(value_face)
    return {"sold": True, "income": amount, "reserve": balance + amount}


def income(injury_absence, face=None):
    return {"extra_income": 0 if _flag(injury_absence) else 10 * three(face)}


def trade_clothing(performs_trade, rarity_total):
    return {"rarity_total": _count(rarity_total) + int(_flag(performs_trade))}


def medical_fee(original_fee, elect=False, rerolled_fee=None):
    if _flag(elect) and rerolled_fee is None:
        return {"request": "reroll_fee_dice"}
    return {"fee": _count(rerolled_fee if elect else original_fee)}


RULES = {"m.status_item_" + fn.__name__: fn for fn in
         (access, finished_weapon, quality_weapon, hire_discount, sale, income, trade_clothing, medical_fee)}


def support_marker(event, role=None, owner_gap=None, owner_left=False):
    from .cachebattle import _distance
    if event == "assign":
        return {"eligible": role in ("commander", "deputy"), "record_on": "owner"}
    if event == "position":
        return {"legal": _distance(owner_gap) <= 2, "ignore_terrain": True, "can_fall": False}
    if event == "owner_exit":
        return {"remove_for_battle": _flag(owner_left)}
    if event == "presence":
        return {"friendly_unit": False, "reveals_owner": False, "may_engage": False,
                "direct_target": False, "has_own_sight_origin": True}
    raise ValueError("Choose a marker event")


def marker_area(covered, attack_face=None, owner_face=None):
    hit = _flag(covered) and d6(attack_face) >= 4
    if hit and owner_face is None:
        return {"request": "owner_d6"}
    return {"leave_at_position": not hit, "remove_for_battle": hit,
            "delete_from_roster": hit and d6(owner_face) == 1}


def marker_recovery(assisted=False, other_extra_dice=0, resistance=None, dice=None, selected_index=None):
    from .impact import recovery_roll
    extras = 1 + _count(other_extra_dice)
    if dice is None:
        return {"roll_injury_dice": 1 + int(_flag(assisted)) + extras, "choose_results": 1}
    return recovery_roll(resistance, dice, selected_index, assisted, extras)


def marker_sensor(event, within_detection_range=False, detection_target=None, face=None,
                  aimed_earlier_this_activation=False, other_hit_modifier=0, equipment="tracking_marker"):
    if equipment not in ("tracking_marker", "scanner"):
        raise ValueError("Choose the tracking marker or detection scanner")
    if event == "aim":
        aim_bonus = 2 if equipment == "tracking_marker" else 1
        return {"hit_modifier": other_hit_modifier + aim_bonus * int(_flag(aimed_earlier_this_activation))}
    if event == "spot":
        if not _flag(within_detection_range):
            return {"spotted": False}
        roll = d6(face)
        return {"spotted": roll != 1 and roll + 1 >= _count(detection_target)}
    raise ValueError("Choose aim or spot")


def marker_shot(owner_has_ranged_weapon, target, owner_target, marker_sees_target,
                target_priority_satisfied, marker_range, cover, posture, hit_die=None,
                supply_face=None, supply_checks=(), supply_state="ready", confirmation_die=None):
    from .cachebattle import _distance
    from .impact import shot_roll
    from .supply import shot_variable_hits
    same_target = (target == owner_target if _flag(owner_has_ranged_weapon)
                   else _flag(target_priority_satisfied))
    gap = _distance(marker_range)
    if (target is None or not same_target or not _flag(marker_sees_target)
            or supply_state != "ready" or (posture in ("t.suppressed", "t.incapacitated") and cover != "open")):
        return {"may_fire": False}
    hit = (shot_roll(5, posture, cover, gap > 4, int(gap <= 4), 0, hit_die, confirmation_die)
           if gap <= 12 else {"hit": False})
    effects = shot_variable_hits({"marker": supply_state}, "marker", 1, hit["hit"],
                                 [supply_face], 4, list(supply_checks), stock="restricted")
    return {"may_fire": True, "target": target, "hits": effects["hits"], "profiles": effects["profiles"],
            "strength": 2, "damage": 1, "penetration": 0, "owner_eligible_for_stray_hit": False}


RULES.update({"m.status_item_" + fn.__name__: fn for fn in
             (support_marker, marker_area, marker_recovery, marker_sensor, marker_shot)})
