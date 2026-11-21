"""Normal two-side priority and the ordinary side morale procedure."""
def d6(value):
    if type(value) is not int or not 1 <= value <= 6:
        raise ValueError("Expected a D6 face from 1 through 6")
    return value


def priority(previous_holder, pairs):
    """Return the first side and pairs consumed; request another pair on an opening tie."""
    if previous_holder not in (None, "A", "B") or not isinstance(pairs, list):
        raise ValueError("Supply a prior holder (A, B or null) and a list of die pairs")
    for count, pair in enumerate(pairs, 1):
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Each priority pair contains two D6 faces")
        a, b = map(d6, pair)
        if a != b:
            return {"holder": "A" if a > b else "B", "pairs_used": count}
        if previous_holder is not None:
            return {"holder": "B" if previous_holder == "A" else "A", "pairs_used": count}
    return {"request": "priority_pair", "pairs_used": len(pairs)}


def morale(starting_size, incapacitated, casualties, previously_failed, die=None):
    """Apply the ordinary end-phase check; callers supply counts after scenario exclusions."""
    if any(type(n) is not int or n < 0 for n in (starting_size, incapacitated, casualties)):
        raise ValueError("Crew size and casualty counts must be nonnegative integers")
    if type(previously_failed) is not bool:
        raise ValueError("previously_failed must be a boolean")
    losses = incapacitated + casualties
    if losses == 0:
        return {"failed": previously_failed, "dice_used": 0}
    if die is None:
        return {"request": "d6", "dice_used": 0}
    total = d6(die) + losses
    return {"total": total, "failed": previously_failed or total > starting_size, "dice_used": 1}


def stand_option(suppressed, reflex_target, die=None, modifier=0):
    """Evaluate the activation skill's cost offer; the unit still chooses whether to stand."""
    if type(suppressed) is not bool or type(reflex_target) is not int or type(modifier) is not int:
        raise ValueError("Expected a posture flag, integer reflex target and integer modifier")
    if not suppressed:
        return {"applies": False, "dice_used": 0}
    if die is None:
        return {"request": "d6", "dice_used": 0}
    success = d6(die) + modifier >= reflex_target
    return {"applies": True, "stand_cost": 0 if success else 1, "dice_used": 1}


RULES = {"m.priority_duel": priority, "m.side_morale_test": morale,
         "m.skill_stand_offer": stand_option}


def avoid_wound(area_attack, die):
    """At this skill's trigger, resolve the die before the ordinary save.

    For an area attack a successful check grants optional movement before
    determining marker coverage again. The caller owns the board geometry.
    """
    if type(area_attack) is not bool:
        raise ValueError("area_attack must be a boolean")
    if d6(die) != 6:
        return {"next": "ordinary_resolution"}
    if area_attack:
        return {"next": "choose_position_then_test_coverage", "max_move_inches": 2,
                "enemy_clearance_inches": 1}
    return {"next": "end_attack"}


RULES["m.skill_avoid_wound"] = avoid_wound
