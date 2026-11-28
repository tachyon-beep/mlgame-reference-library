"""Resolve ordinary asset-control campaign injury, with separate battle and roster consequences.

The table resolver emits the rating penalties that apply. The bounds resolver applies
one result's penalties to the current persistent profile. Reapply bounds to its
returned profile for each subsequent result. A pending die request commits nothing.
"""

from .rounds import d6


_PENALTIES = {
    46: ("t.command", "t.composure"),
    51: ("t.reasoning", "t.resolve"),
    52: ("t.ranged_accuracy",),
    53: ("t.contact_accuracy",),
    54: ("t.movement_allowance",),
    55: ("t.strength",),
    56: ("t.resistance",),
}
_TARGET_LIMITS = {
    "t.contact_accuracy": 6, "t.ranged_accuracy": 6, "t.reflex": 6,
    "t.command": 12, "t.composure": 12, "t.resolve": 12, "t.reasoning": 12,
}
_RAW_RATINGS = {"t.movement_allowance", "t.strength", "t.resistance"}


def _flag(value, label):
    if type(value) is not bool:
        raise ValueError(f"{label} must be boolean")
    return value


def persistent_table(result, caused_by_attack_action, experience_die=None):
    """One ordered D66 code. Experience for 11 uses a supplied D3 face."""
    if type(result) is not int or not 1 <= result // 10 <= 6 or not 1 <= result % 10 <= 6:
        raise ValueError("Expected a D66 outcome (both digits 1–6)")
    _flag(caused_by_attack_action, "caused_by_attack_action")
    recipient_experience = 0
    if result == 11:
        if experience_die is None:
            return {"request": "d3_experience"}
        if type(experience_die) is not int or not 1 <= experience_die <= 3:
            raise ValueError("Expected a D3 face for the experience award")
        recipient_experience = experience_die
    elif experience_die is not None:
        raise ValueError("This result has no experience die")

    if result == 11 or 31 <= result <= 56:
        consequence = "t.campaign_absence"
    elif result <= 26:
        consequence = "no_lasting_effect"
    elif result <= 65:
        consequence = "needs_critical_care"
    else:
        consequence = "permanent_removal"
    return {"result": result, "consequence": consequence, "worsen": list(_PENALTIES.get(result, ())),
            "recipient_experience": recipient_experience,
            "attacker_experience": int(result == 66 and caused_by_attack_action)}


def persistent_roll(removal_faces, caused_by_attack_action, pairs=None, experience_faces=None):
    """Run after a casualty. Zero explicit removal faces (e.g. resistance loss) still needs one roll.

    The opponent supplies ordered pairs. D3 faces are consumed in order only for
    11s. Return every result, including repeated injury rows; absences from this
    one casualty cost one subsequent battle in total.
    """
    if type(removal_faces) is not int or removal_faces < 0:
        raise ValueError("removal_faces must be a nonnegative integer")
    _flag(caused_by_attack_action, "caused_by_attack_action")
    required = max(1, removal_faces)
    if pairs is None:
        pairs = []
    if not isinstance(pairs, list) or len(pairs) > required:
        raise ValueError("Supply at most one D66 pair per required outcome")
    codes = []
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Supply each D66 as [tens, units]")
        codes.append(10 * d6(pair[0]) + d6(pair[1]))
    if len(codes) < required:
        return {"request": "ordered_d6_pairs", "remaining": required - len(codes)}
    if experience_faces is None:
        experience_faces = []
    if not isinstance(experience_faces, list) or len(experience_faces) > codes.count(11):
        raise ValueError("Supply one D3 face per experience-awarding result")
    if len(experience_faces) < codes.count(11):
        return {"request": "d3_experience_faces", "remaining": codes.count(11) - len(experience_faces)}
    experience = iter(experience_faces)
    outcomes = [persistent_table(code, caused_by_attack_action, next(experience) if code == 11 else None)
                for code in codes]
    return {"outcomes": outcomes,
            "absence_battles_from_this_roll": int(any(x["consequence"] == "t.campaign_absence" for x in outcomes))}


def persistent_bounds(profile, worsen):
    """Input a persistent profile (not a temporary combat rating) and one row's rating IDs."""
    if not isinstance(profile, dict) or not isinstance(worsen, list) or not worsen:
        raise ValueError("Provide a profile and at least one rating to worsen")
    if len(set(worsen)) != len(worsen):
        raise ValueError("A single lasting result cannot penalize the same rating twice")
    updated = dict(profile)
    for rating in worsen:
        current = profile[rating]
        if type(current) is not int or current < 1:
            raise ValueError("Expected a positive integer characteristic")
        if rating in _TARGET_LIMITS:
            # At or beyond a limit, this injury must never improve the rating.
            if current < _TARGET_LIMITS[rating]:
                updated[rating] = current + 1
        elif rating in _RAW_RATINGS:
            updated[rating] = max(1, current - 1)
        else:
            raise ValueError(f"No standard lasting-injury floor for {rating}")
    return {"profile": updated, "mark_absence": True, "value_change": 0}


def wrap_check(incapacitated_at_end, die=None):
    """One member, ordinary asset-control wrap-up. A new casualty schedules one D66 lookup."""
    if not _flag(incapacitated_at_end, "incapacitated_at_end"):
        return {"new_casualty": False, "persistent_rolls": 0}
    if die is None:
        return {"request": "d6"}
    removed = d6(die) <= 2
    return {"new_casualty": removed, "persistent_rolls": int(removed)}


RULES = {
    "m.injury_persistent_roll": persistent_roll,
    "m.injury_persistent_table": persistent_table,
    "m.injury_persistent_bounds": persistent_bounds,
    "m.injury_wrap_check": wrap_check,
}
