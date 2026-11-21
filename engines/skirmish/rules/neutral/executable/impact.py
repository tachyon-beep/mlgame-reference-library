"""Deterministic single-target battle rules. Use RULES[rule_id](**inputs).

The caller checks timing, target eligibility, sight and range before using shot_roll.
It supplies actual die faces, effective ratings and legal choices. Every call returns
fresh JSON-compatible data. Status changes are local to one recipient. The caller
handles nearby morale, falling, campaign injury and other triggered procedures.
Profile-specific overrides and field saves have separate corpus IDs.
"""

from math import isfinite


UPRIGHT_FREE = "t.upright_free"
UPRIGHT_ENGAGED = "t.upright_engaged"
SUPPRESSED = "t.suppressed"
INCAPACITATED = "t.incapacitated"
POSTURES = {UPRIGHT_FREE, UPRIGHT_ENGAGED, SUPPRESSED, INCAPACITATED}


def _integer(value, name, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError(f"Invalid {name}: {value!r}")


def _die(value):
    _integer(value, "D6", 1)
    if value > 6:
        raise ValueError(f"Expected a D6 face, got {value}")
    return value


def _check_flags(**flags):
    for name, value in flags.items():
        if type(value) is not bool:
            raise ValueError(f"Expected true or false for {name}")


def _posture(value):
    if value not in POSTURES:
        raise ValueError(f"Unknown on-board unit posture: {value!r}")


def shot_unlikely(accuracy, gate_die, confirmation_die=None):
    """p43. Supply a second face exactly when the initial gate succeeds."""
    _integer(accuracy, "ranged accuracy target", 1)
    if _die(gate_die) != 6:
        if confirmation_die is not None:
            raise ValueError("An unsuccessful gate consumes no confirmation die")
        return {"hit": False, "dice_used": 1}
    return {"hit": _die(confirmation_die) >= accuracy, "dice_used": 2}


def shot_roll(accuracy, target_posture, cover, long_band, band_modifier,
              other_modifier, hit_die, confirmation_die=None,
              cover_modifier=None, engagement_modifier=None):
    """pp7,9,43–44. One declared, eligible and in-range direct attack.

    The named inputs account for cover, range and the target's posture. The caller
    sums remaining modifiers such as preparation or prone fire in other_modifier.
    A skill or eligible optic can supply the final cover modifier. A skill can
    also replace the engaged-target modifier. Keep the observed cover grade for
    target eligibility even when an effect cancels its accuracy penalty.
    Supply, hit multiplicity and stray-hit checks are separate events.
    """
    _integer(accuracy, "ranged accuracy target", 1)
    _posture(target_posture)
    _check_flags(long_band=long_band)
    _integer(band_modifier, "band modifier")
    _integer(other_modifier, "other modifier")
    cover_adjustments = {"open": 0, "partial": -1, "full": -2}
    if cover not in cover_adjustments:
        raise ValueError(f"Unknown cover grade: {cover!r}")
    is_prone = target_posture in (SUPPRESSED, INCAPACITATED)
    if is_prone and cover != "open":
        raise ValueError("A prone unit in cover is ineligible for an ordinary direct attack")
    if cover_modifier is None:
        cover_modifier = cover_adjustments[cover]
    if engagement_modifier is None:
        engagement_modifier = -1
    _integer(cover_modifier, "final cover modifier")
    _integer(engagement_modifier, "final engagement modifier")
    modifier = band_modifier + other_modifier + cover_modifier
    if target_posture == UPRIGHT_ENGAGED:
        modifier += engagement_modifier
    if is_prone and long_band:
        modifier -= 1
    required = accuracy - modifier
    if required > 6:
        result = shot_unlikely(accuracy, hit_die, confirmation_die)
        return {"required": required, "exceptional": True, **result}
    if confirmation_die is not None:
        raise ValueError("An ordinary accuracy check uses one die")
    return {"required": required, "exceptional": False,
            "hit": _die(hit_die) >= required, "dice_used": 1}


def shot_pin(posture, suppression_prevented=False):
    """pp15,43,86. Call on a ranged hit. Supply any applicable immunity."""
    _posture(posture)
    _check_flags(suppression_prevented=suppression_prevented)
    changed = posture == UPRIGHT_FREE and not suppression_prevented
    return {"posture": SUPPRESSED if changed else posture, "newly_suppressed": changed}


def impact_wound(strength, resistance, die):
    """p47. One ordinary hit. Both input ratings must be positive."""
    _integer(strength, "impact strength", 1)
    _integer(resistance, "recipient resistance", 1)
    if strength >= 2 * resistance:
        required = 2
    elif strength > resistance:
        required = 3
    elif strength == resistance:
        required = 4
    elif 2 * strength <= resistance:
        required = 6
    else:
        required = 5
    return {"required": required, "wounded": _die(die) >= required}


def impact_save(armour_target=None, penetration=0, bonus=0, forbidden=False, die=None):
    """pp9,47. One selected conventional protection option for one hit.

    A null armour_target signifies an unarmoured recipient. Protection without a
    possible check consumes no die. Resolve alternative fields at their own trigger.
    """
    _check_flags(forbidden=forbidden)
    _integer(penetration, "signed penetration modifier")
    _integer(bonus, "armour bonus", 0)
    if armour_target is not None:
        _integer(armour_target, "armour target", 1)
    required = (7 if armour_target is None else armour_target) - penetration - bonus
    available = not forbidden and (armour_target is not None or bonus > 0) and required <= 6
    if not available:
        if die is not None:
            raise ValueError("No armour check is available for this hit")
        return {"required": None, "roll_available": False, "saved": False}
    return {"required": required, "roll_available": True, "saved": _die(die) >= required}


def injury_outcome(posture, resistance, dice):
    """pp47–48. Apply the whole attack injury pool. Removal is terminal.

    A null posture means the unit has left the board. Campaign consequences follow
    in the caller. The count of minor faces includes every such face in the pool.
    """
    _posture(posture)
    _integer(resistance, "resistance before injury", 1)
    if not isinstance(dice, list) or not dice:
        raise ValueError("An injury outcome requires at least one die")
    for face in dice:
        _die(face)
    minor = sum(face <= 2 for face in dice)
    remaining = max(0, resistance - minor)
    removed = remaining == 0 or 6 in dice
    if removed:
        next_posture = None
    elif any(3 <= face <= 5 for face in dice):
        next_posture = INCAPACITATED
    else:
        next_posture = posture
    return {"posture": next_posture, "resistance": remaining,
            "minor_faces": minor, "removed": removed}


def impact_damage(reserve, damage, posture, resistance, injury_dice,
                  has_injury_pool_skill=False, keep_index=None):
    """pp47–48,92. Apply one unsaved numeric-damage hit. A skilled recipient
    uses the adjusted raw die pool; for damage one it chooses a die to retain.
    """
    _integer(reserve, "reserve before damage", 0)
    _integer(damage, "numeric damage", 0)
    _posture(posture)
    _integer(resistance, "resistance before injury", 1)
    _check_flags(has_injury_pool_skill=has_injury_pool_skill)
    after = max(0, reserve - damage)
    required = max(0, damage - max(reserve - 1, 0))
    if not isinstance(injury_dice, list):
        raise ValueError("Supply the rolled injury dice as a list")
    if has_injury_pool_skill:
        from .skill_extensions import reduce_injury_pool
        pool = reduce_injury_pool(ordinary_dice=required, attack_damage=damage,
                                  faces=injury_dice, keep_index=keep_index)
        retained = pool["retained_faces"]
    else:
        if len(injury_dice) != required:
            raise ValueError(f"This damage requires {required} injury dice")
        retained = injury_dice
    if retained:
        state = injury_outcome(posture, resistance, retained)
    else:
        state = {"posture": posture, "resistance": resistance, "minor_faces": 0, "removed": False}
    return {"reserve": after, "injury_dice_used": len(injury_dice), **state}


def impact_direct_injury(reserve, posture, resistance, injury_dice):
    """pp47–48. Run only when a specific effect orders direct injury after protection."""
    _integer(reserve, "reserve before direct injury", 0)
    state = injury_outcome(posture, resistance, injury_dice)
    return {"reserve": reserve, "injury_dice_used": len(injury_dice), **state}


def recovery_assist(helper_posture, friendly, distance_inches, helper_used,
                    patient_has_helper, offer):
    """p49. One candidate, one on-board incapacitated patient, one final phase.

    Carry helper_used and patient_has_helper forward across candidate checks. The
    helper-use flag resets next final phase. An item's extra dice are separate.
    """
    _posture(helper_posture)
    _check_flags(friendly=friendly, helper_used=helper_used,
                 patient_has_helper=patient_has_helper, offer=offer)
    if type(distance_inches) not in (int, float) or not isfinite(distance_inches) or distance_inches < 0:
        raise ValueError("Expected a finite nonnegative distance in inches")
    eligible = (friendly and helper_posture == UPRIGHT_FREE and distance_inches <= 1
                and not helper_used and not patient_has_helper)
    assisted = eligible and offer
    return {"eligible": eligible, "extra_dice": int(assisted),
            "helper_used": helper_used or assisted,
            "patient_has_helper": patient_has_helper or assisted}


def recovery_outcome(resistance, selected_face):
    """pp47–49. Apply exactly one recovery result to an incapacitated unit."""
    state = injury_outcome(INCAPACITATED, resistance, [selected_face])
    if state["minor_faces"] and not state["removed"]:
        state["posture"] = SUPPRESSED
    return state


def recovery_roll(resistance, dice, selected_index, assisted=False, other_extra_dice=0):
    """p49. Called for one incapacitated unit still on the board during recovery.

    Use zero-based indexing to supply the controller's choice. The pool starts
    at one die. One helper and applicable extra-die effects can enlarge it.
    """
    _check_flags(assisted=assisted)
    _integer(other_extra_dice, "other extra recovery dice", 0)
    _integer(selected_index, "selected die index", 0)
    required = 1 + int(assisted) + other_extra_dice
    if not isinstance(dice, list) or len(dice) != required or selected_index >= required:
        raise ValueError("Invalid recovery pool size or selection index")
    for face in dice:
        _die(face)
    selected = dice[selected_index]
    return {"selected_face": selected, "discarded_faces": dice[:selected_index] + dice[selected_index+1:],
            **recovery_outcome(resistance, selected)}


RULES = {
    "m.shot_roll": shot_roll,
    "m.shot_unlikely": shot_unlikely,
    "m.shot_pin": shot_pin,
    "m.impact_wound": impact_wound,
    "m.impact_save": impact_save,
    "m.impact_damage": impact_damage,
    "m.impact_direct_injury": impact_direct_injury,
    "m.injury_outcome": injury_outcome,
    "m.recovery_assist": recovery_assist,
    "m.recovery_roll": recovery_roll,
    "m.recovery_outcome": recovery_outcome,
}
