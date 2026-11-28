"""Page 78 device profiles. Inputs carry the retained profile and observed dice."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .dice import three
from .impact import recovery_roll
from .rounds import d6

PROFILES = ["m.unknown_device_" + name for name in
            ("backfire", "contact", "phase", "morale", "recovery", "advancement")]


def assign_device(profiles, event, operator, face=None, profile=None, authorized=False,
               failed_this_game=False, reasoning=None, dice=None):
    if not isinstance(operator, str) or not operator:
        raise ValueError("Assign an operator before revealing the device")
    if event == "purchase":
        return {"operator": operator, "profile": profiles[d6(face)-1], "authorized": True}
    if profile not in profiles[1:]:
        raise ValueError("Supply the retained profile of a functioning device")
    state = {"operator": operator, "profile": profile}
    if event == "transfer":
        return {**state, "authorized": False}
    if event != "attempt":
        raise ValueError("Choose purchase, transfer or attempt")
    if _flag(authorized):
        return {**state, "authorized": True}
    if _flag(failed_this_game):
        return {**state, "authorized": False, "retry": "next_game"}
    if dice is None:
        return {**state, "request": "reasoning_check"}
    passed = characteristic("t.reasoning", reasoning, dice)["passed"]
    return {**state, "authorized": passed, "retry": None if passed else "next_game"}


def assignment(event, operator, face=None, profile=None, authorized=False,
               failed_this_game=False, reasoning=None, dice=None):
    return assign_device(PROFILES, event, operator, face, profile, authorized, failed_this_game, reasoning, dice)


def backfire(face):
    return {"automatic_hits": three(face), "strength": 3, "damage": 1, "device_usable": False}


def contact(attack, bearer_strength=None):
    if attack == "ranged":
        return {"hit_modifier": -2}
    if attack == "unarmed":
        return {"strength": _count(bearer_strength) + 2, "damage": 2,
                "property": "m.profile_powered_contact_hit"}
    if attack == "armed_contact":
        return {"use_ordinary_profile": True}
    raise ValueError("Unknown attack class")


def phase(elect, exhausted=False, face=None):
    # Each activation ends the previous state, including the one that spent the charge.
    active = _flag(elect) and not _flag(exhausted)
    if active and face is None:
        return {"request": "charge_d6"}
    spent = exhausted or (active and d6(face) >= 4)
    return {"phased_until_next_activation": active, "exhausted_this_battle": spent,
            "ignore_terrain_and_falls": active, "ignore_attacks_except_ability_effects": active,
            "may_attack_or_interact": not active}


def morale(bearer, distances, panic_passed=None):
    eligible = [unit for unit, gap in distances.items() if unit != bearer and _distance(gap) <= 6]
    results = panic_passed or {}
    if not set(results) <= set(eligible):
        raise ValueError("Only units in the aura test for panic")
    return {"check_pending": [unit for unit in eligible if unit not in results],
            "become_panicked": [unit for unit in eligible if unit in results and not _flag(results[unit])]}


def recovery(event, assisted=False, resistance=None, dice=None, selected_index=None,
             escort_used=False, crew=None, escort=None):
    if event == "post_battle":
        eligible = [] if _flag(escort_used) else list(crew or [])
        if escort is None:
            return {"eligible_free_escorts": eligible}
        return {"free_escort": escort if escort in eligible else None,
                "escort_used": escort_used or escort in eligible}
    if event not in ("self", "assist"):
        raise ValueError("Choose self recovery, assistance or post_battle")
    has_helper = event == "assist" or _flag(assisted)
    if dice is None:
        return {"roll_injury_dice": 3 + int(has_helper), "choose_results": 1}
    return recovery_roll(resistance, dice, selected_index, assisted=has_helper, other_extra_dice=2)


def advancement(event, award=None, reasoning=None, dice=None):
    if event == "experience":
        return {"experience_gained": _count(award) + 1}
    if event == "reasoning":
        return characteristic("t.reasoning", reasoning, dice, roll_modifier=5)
    raise ValueError("Choose experience or reasoning")


RULES = {"m.unknown_device_" + fn.__name__: fn for fn in
         (assignment, backfire, contact, phase, morale, recovery, advancement)}
