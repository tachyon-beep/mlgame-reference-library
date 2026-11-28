"""Individual panic checks and movement, independent of side flight.

Inputs for proximity use measured game inches. A null proximity value means
no valid measurement through the intervening terrain. Neighbours are other,
on-board units measured from the observer (or rallying unit). The caller
supplies legal endpoint candidates for movement and resolves any granted
reaction attacks before passing the resulting posture to panic_move.
"""
from math import isfinite

from .checks import characteristic
from .impact import INCAPACITATED, POSTURES, UPRIGHT_ENGAGED, UPRIGHT_FREE
from .rounds import d6

PANIC_REACTION_MODIFIER = -2

def _distance(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("expected a nonnegative distance in inches")
    return value


def _close(distance):
    return distance is not None and _distance(distance) <= 3


def _support_bonus(neighbours):
    counted = set()
    seen = set()
    for neighbour in neighbours:
        uid = neighbour["id"]
        if uid in seen:
            raise ValueError("each nearby unit may appear only once")
        seen.add(uid)
        if (neighbour["friendly"] and _close(neighbour["distance"])
                and not neighbour["panicked"] and neighbour["posture"] != INCAPACITATED):
            counted.add(uid)
    return len(counted)


def panic_nearby(*, event, friendly, distance, immune, already_panicked, composure,
                 neighbours, dice=None, modifier=0):
    """Use the legal measured distance to the friendly casualty, regardless of facing or sight."""
    applies = friendly and _close(distance) and event in ("incapacitation", "casualty") and not immune
    if not applies:
        return {"tested": False, "panicked": already_panicked, "newly_panicked": False}
    bonus = _support_bonus(neighbours)
    check = characteristic("t.composure", composure, dice, roll_modifier=modifier + bonus)
    failed = not check["passed"]
    return {"tested": True, "support_bonus": bonus, "total": check["total"],
            "panicked": already_panicked or failed, "newly_panicked": not already_panicked and failed}


def panic_trigger(*, newly_panicked, ready, posture, during_activation):
    """Mark the immediate action once upon acquiring the condition."""
    if posture not in POSTURES:
        raise ValueError("unknown posture")
    if not newly_panicked:
        return {"ready": ready, "next": None}
    if posture != UPRIGHT_ENGAGED:
        return {"ready": False, "next": "m.panic_move"}
    result = {"ready": False, "next": "m.panic_escape"}
    if not during_activation:
        # p48 requires the move immediately. p22 states the engaged procedure
        # for an activated unit, leaving its use during an interrupt implicit.
        return {"ready": False, "next": None, "unresolved": "engaged_interrupt_timing",
                "required_action": "m.panic_move", "related_procedure": "m.panic_escape"}
    return result


def panic_escape(*, reflex, die, opponents, modifier=0):
    """Opponents carry id, reflex, die and optional modifier. All are engaged."""
    escape = characteristic("t.reflex", reflex, [die], roll_modifier=modifier)
    if not escape["passed"]:
        return {"escape_test_passed": False, "reaction_entitlements": [], "next": "end_activation"}
    allowed = []
    seen = set()
    for opponent in opponents:
        if opponent["id"] in seen:
            raise ValueError("each engaged opponent gets one test")
        seen.add(opponent["id"])
        check = characteristic("t.reflex", opponent["reflex"], [opponent["die"]],
                               roll_modifier=opponent.get("modifier", 0))
        if check["passed"]:
            allowed.append(opponent["id"])
    return {"escape_test_passed": True, "reaction_entitlements": allowed,
            "next": "resolve_reactions_before_move" if allowed else "m.panic_move"}


def panic_move(*, posture, movement, endpoints, dice=None):
    """Return all equally preferred reachable endpoints for the controller's choice.

    For each endpoint supply id, path_inches, nearest_enemy_inches (null if
    no enemy remains), outside_enemy_sight and cover (open, partial or full).
    Candidate paths are supplied by the board resolver. Cover grade is a
    yes/no condition here: the source gives both covered grades equal priority.
    """
    if posture not in POSTURES:
        raise ValueError("unknown posture")
    if posture == UPRIGHT_ENGAGED:
        return {"next": "m.panic_escape", "permitted_attack": "reaction_only",
                "reaction_hit_modifier": PANIC_REACTION_MODIFIER}
    if posture == UPRIGHT_FREE:
        if not isinstance(dice, list) or len(dice) != 2:
            raise ValueError("an upright moving unit requires two D6 faces")
        allowance = sum(d6(face) for face in dice)
    else:
        if dice:
            raise ValueError("prone movement does not roll")
        allowance = _distance(movement) / 2
    ranked = []
    seen = set()
    for endpoint in endpoints:
        uid = endpoint["id"]
        if uid in seen:
            raise ValueError("endpoint IDs must be unique")
        seen.add(uid)
        if _distance(endpoint["path_inches"]) > allowance:
            continue
        separation = endpoint["nearest_enemy_inches"]
        nearest = float("inf") if separation is None else _distance(separation)
        if endpoint["cover"] not in ("open", "partial", "full"):
            raise ValueError("unknown cover grade")
        criteria = (nearest > 3, endpoint["outside_enemy_sight"],
                    endpoint["cover"] != "open", nearest)
        ranked.append((criteria, uid))
    if not ranked:
        raise ValueError("supply a reachable legal endpoint, including staying put if movement is blocked")
    best = max(criteria for criteria, _ in ranked)
    return {"movement_inches": allowance, "eligible_endpoints": [uid for criteria, uid in ranked if criteria == best],
            "slots": 2}


def panic_rally(*, panicked, attempt, composure, neighbours, dice=None, modifier=0):
    """Resolve a chosen rally after recovery, using the current neighbour states."""
    if not panicked or not attempt:
        return {"tested": False, "panicked": panicked}
    bonus = _support_bonus(neighbours)
    check = characteristic("t.composure", composure, dice, roll_modifier=modifier + bonus)
    return {"tested": True, "support_bonus": bonus, "total": check["total"], "panicked": not check["passed"]}


def contact_finish_panic(*, incapacitated_in_contact, immediately_finished_same_unit,
                         observer_eligible, use_community_ruling):
    """Return the number of nearby tests from this sequence, not the test results.

    immediately_finished_same_unit describes a following removal of this very
    unit by the free contact finish. For a separate removal test use panic_nearby.
    """
    if immediately_finished_same_unit and not incapacitated_in_contact:
        raise ValueError("a follow-up finish requires a preceding contact incapacitation")
    triggers = []
    if observer_eligible and incapacitated_in_contact:
        triggers.append("incapacitation")
        if immediately_finished_same_unit and not use_community_ruling:
            triggers.append("casualty")
    return {"tests": len(triggers), "triggers": triggers}


RULES = {
    "m.contact_finish_panic": contact_finish_panic,
    "m.panic_escape": panic_escape,
    "m.panic_move": panic_move,
    "m.panic_nearby": panic_nearby,
    "m.panic_rally": panic_rally,
    "m.panic_trigger": panic_trigger,
}
