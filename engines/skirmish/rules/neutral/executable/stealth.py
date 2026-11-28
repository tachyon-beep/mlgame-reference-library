"""Patrol activation and detection before the general alarm (current scenario rules)."""
from math import isfinite

from .checks import characteristic
from .rounds import d6


def _ids(values):
    if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
        raise ValueError("Supply a list of unit identifiers")
    if len(set(values)) != len(values):
        raise ValueError("Duplicate unit in a pool")
    return list(values)


def _distance(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("Distance must be finite and nonnegative")
    return value


def _pair(faces):
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("Supply two D6 faces")
    return sum(d6(v) for v in faces)


def patrol_pool(scenario_guard_ids=None, shuffled_eligible_ids=None, withheld_ids=None):
    """Supply deployed guards, or the prefiltered randomized deck for a five-guard scenario."""
    if shuffled_eligible_ids is None:
        if scenario_guard_ids is None or withheld_ids:
            raise ValueError("Supply the scenario's selected guards")
        guards = _ids(scenario_guard_ids)
        reserves = []
    else:
        if scenario_guard_ids is not None:
            raise ValueError("Supply only one selection method")
        eligible = _ids(shuffled_eligible_ids)
        withheld = _ids([] if withheld_ids is None else withheld_ids)
        if set(eligible) & set(withheld):
            raise ValueError("Set withheld cards aside before shuffling")
        if len(eligible) < 5:
            return {"status": "insufficient_cards_for_five", "available_ids": eligible,
                    "withheld_ids": withheld}
        guards = eligible[:5]
        reserves = eligible[5:] + withheld
    return {"patrol_pool": guards, "reserve_ids": reserves, "initial_ready_guards": []}


def patrol_draw(patrol_pool, drawn_guard, after_final_attacker=False,
                detecting_guards=None, alarm_raised_during_activation=False,
                activation_alarm_device_die=None):
    """Supply the random draw and any observers from this activation. Check ready guards before drawing."""
    pool = _ids(patrol_pool)
    if drawn_guard not in pool:
        raise ValueError("Draw a guard from the shuffled patrol pool")
    if activation_alarm_device_die is not None and d6(activation_alarm_device_die) == 6:
        alarm_raised_during_activation = True
    if alarm_raised_during_activation:
        return {"activated": drawn_guard, "activation_mode": "ordinary", "patrol_pool": [],
                "general_alarm": True, "end_phase_by_patrol_rule": False}
    observing = _ids([] if detecting_guards is None else detecting_guards)
    return {"activated": drawn_guard, "activation_mode": "patrol",
            "patrol_pool": [g for g in pool if g not in observing],
            "general_alarm": False, "end_phase_by_patrol_rule": after_final_attacker}


def patrol_move(attacker_die, defender_die, make_move=True, scatter_facing=None,
                final_facing=None, doors=None):
    a, b = d6(attacker_die), d6(defender_die)
    tie = a == b
    mover = "attacker" if a > b else "defender"
    if tie and not make_move:
        raise ValueError("A tied roll requires the defender to take the move action")
    if tie and scatter_facing is None:
        return {"request": "scatter_facing", "mover": mover}
    if make_move and final_facing is None:
        return {"request": "final_facing", "mover": mover}
    results = []
    for door in doors or []:
        if door["timing"] not in ("before", "after") or door["choice"] not in ("open", "close"):
            raise ValueError("Supply a door operation and its timing relative to the move")
        allowed = make_move and _distance(door["distance_at_operation"]) <= 1
        results.append({"door": door["door"], "timing": door["timing"],
                        "choice": door["choice"], "allowed": allowed})
    return {"mover": mover, "move_actions": int(make_move), "move_required": tie,
            "initial_random_facing": scatter_facing if tie else None,
            "chosen_final_facing": final_facing if make_move else None, "door_operations": results}


def spore_detection(range_dice, attacker_to_patch=None):
    bonus = int(attacker_to_patch is not None and _distance(attacker_to_patch) <= 2)
    return {"range": _pair(range_dice) + bonus, "bonus": bonus}


def patrol_detect(range_dice, observations, arc_reading=None):
    """Use one shared radius roll after movement. Supply a candidate for each relevant guard/target pair.

    A candidate's inside_arc is the effective arc after any current modifiers. Spotting faces
    are explicit per observation, so callers can reuse a face for a shared adjudicated roll.
    """
    _pair(range_dice)
    if arc_reading not in (None, "require_arc", "use_table"):
        raise ValueError("Unknown reading of the conflicting facing instructions")
    outcomes = []
    seen = set()
    for candidate in observations:
        guard, target = candidate["guard"], candidate["attacker"]
        if (guard, target) in seen:
            raise ValueError("Duplicate observation")
        seen.add((guard, target))
        distance = _distance(candidate["distance"])
        radius = spore_detection(range_dice, candidate.get("attacker_to_patch"))["range"]
        cover = candidate["cover"]
        if cover not in ("open", "partial", "full"):
            raise ValueError("Unknown cover")
        disregard_facing = distance <= 3 or cover == "open"
        threshold = 2 if disregard_facing else {"partial": 4, "full": 6}[cover]
        scanner = candidate.get("has_detection_sensor", False)
        result = {"guard": guard, "attacker": target, "range": radius, "threshold": threshold}
        if distance > radius:
            result["status"] = "outside_range"
        elif not (scanner or candidate["inside_arc"]) and (not disregard_facing or arc_reading == "require_arc"):
            result["status"] = "outside_arc"
        elif not (scanner or candidate["inside_arc"]) and arc_reading is None:
            result.update(status="arc_reading_required", require_arc="outside_arc", use_table="test")
        elif candidate.get("spot_die") is None:
            result["status"] = "spot_die_required"
        else:
            face = d6(candidate["spot_die"])
            score = face + int(scanner) - int(candidate["prone"])
            result.update(status="detected" if face != 1 and score >= threshold else "missed",
                          modified_roll=score)
        outcomes.append(result)
    return {"observations": outcomes}


def patrol_contact(attacker, guard, moved_to_engage, alarm_active=False):
    return {"detected_by": [guard] if moved_to_engage and not alarm_active else [], "attacker": attacker}


def patrol_mark(patrol_pool, ready_guard_ids, detecting_guard):
    """Local readiness follows detection. A separate general alarm check consumes eligible ready markers."""
    pool, ready = _ids(patrol_pool), _ids(ready_guard_ids)
    if detecting_guard not in ready:
        ready.append(detecting_guard)
    return {"patrol_pool": [g for g in pool if g != detecting_guard], "ready_guard_ids": ready}


def patrol_respond(engaged, reflex_rating=None, reflex_die=None, targetable=True,
                   take_response=False):
    """For ranged responses targetable refers to the spotted attacker. For contact use a legal retaliation target."""
    if engaged:
        check = None
        response = "contact_retaliation"
    else:
        if reflex_rating is None or reflex_die is None:
            return {"request": "reflex_check_against_rating"}
        check = characteristic("t.reflex", reflex_rating, [reflex_die])["passed"]
        response = "shoot_spotted_attacker" if check else None
    if not targetable:
        response = None
    return {"reflex_check_passed": check, "available_response": response,
            "immediate_response": response if take_response else None}


def alarm_marker(defender_due_to_activate, ready_guard_ids, exempt_guard_ids=None):
    """Exempt only markers whose sole cause is detection of a protected target."""
    ready = _ids(ready_guard_ids)
    exempt = _ids([] if exempt_guard_ids is None else exempt_guard_ids)
    if not set(exempt) <= set(ready):
        raise ValueError("An exempt marker must be present")
    return {"raise_alarm": bool(defender_due_to_activate and any(g not in exempt for g in ready))}


def alarm_noise(attacker_fired, resolved, silent=False, area_profile=False, strength=None, dice=None):
    if not attacker_fired or not resolved or silent:
        return {"raise_alarm": False, "dice_used": 0}
    if type(strength) is not int:
        return {"status": "numeric_profile_strength_required"}
    if dice is None:
        return {"request": "two_d6"}
    total = _pair(dice) + strength + (2 if area_profile else 0)
    return {"raise_alarm": total >= 10, "total": total, "dice_used": 2}


def alarm_late(round_number, attacker_priority_die):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbers start at one")
    return {"raise_alarm": d6(attacker_priority_die) <= 2 and round_number >= 5}


def profile_silent_attack(*, sentry_encounter, darkness, concealed, silent=True, strength=None,
                          dice=None, area_profile=False):
    """Resolve the noise and concealment consequences of one completed ranged attack."""
    from .darkness import reveal
    noise = alarm_noise(True, True, silent, area_profile, strength, dice) if sentry_encounter else None
    exposed = reveal(concealed, "ranged", silent)["replace_concealment_with_revealed"] if darkness else False
    return {"noise": noise, "replace_concealment_with_revealed": exposed}


def alarm_transition(patrol_guard_ids, ready_ids, alarm_triggered):
    guards, ready = _ids(patrol_guard_ids), _ids(ready_ids)
    if alarm_triggered:
        ready.extend(g for g in guards if g not in ready)
    return {"ready_ids": ready, "defender_activation_mode": "ordinary" if alarm_triggered else "patrol"}


RULES = {
    "m.profile_silent_attack": profile_silent_attack,
    "m.patrol_pool": patrol_pool,
    "m.patrol_draw": patrol_draw,
    "m.patrol_move": patrol_move,
    "m.terrain_spore_detection": spore_detection,
    "m.patrol_detect": patrol_detect,
    "m.patrol_contact": patrol_contact,
    "m.patrol_mark": patrol_mark,
    "m.patrol_respond": patrol_respond,
    "m.alarm_marker": alarm_marker,
    "m.alarm_noise": alarm_noise,
    "m.alarm_late": alarm_late,
    "m.alarm_transition": alarm_transition,
}
