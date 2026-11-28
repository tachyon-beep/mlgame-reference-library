"""Two-side independent-target encounter, pages 363–364.

Distances, charge feasibility, casualty attribution and random samples come
from the caller. The multiple-target alternative does not specify an endpoint
or tie rule. The replacement profile does not restate the primary immunities.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag, _side
from .rounds import d6
from .scenarios import _counts, _d3


def setup(*, board, decks, size_d3, fighter_values):
    methods = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in methods or len(decks) != 2 or len(size_d3) != 2:
        raise ValueError("Supply board format, two shuffled decks and one size roll per side")
    values = _counts(fighter_values, sides=2)
    sizes = [7 + _d3(face) for face in size_d3]
    members = [_unit_ids(deck) for deck in decks]
    if any(len(deck) < size for deck, size in zip(members, sizes)):
        return {"unresolved": "short_starting_crew", "required": sizes}
    extra = [max(0, values[1-i] - value) // 100 for i, value in enumerate(values)]
    return {"board_and_deployment": methods[board], "crews": [d[:s] for d, s in zip(members, sizes)],
            "chosen_base": [2, 2], "optional_extra_chosen": extra}


def injury_marker(*, injury, owner, die=None, proposed_distance=None):
    """Call once per newly inflicted qualifying injury, using the injured unit's side."""
    sid = _side(owner)
    if injury not in ("minor", "incapacitating", "casualty", "other"):
        raise ValueError("Supply the resolved injury event")
    if injury not in ("minor", "incapacitating"):
        if die is not None or proposed_distance is not None:
            raise ValueError("No placement roll follows this event alone")
        return {"place": False}
    radius = d6(die)
    return {"place": True, "placer": sid, "radius_inches": radius,
            "position_legal": None if proposed_distance is None else _distance(proposed_distance) <= radius}


def marker_target(*, action, distance, otherwise_legal):
    if action not in ("shooting", "contact"):
        raise ValueError("Use a shooting or contact attack")
    distance = _distance(distance)
    return {"permitted": _flag(otherwise_legal) and (action != "shooting" or distance <= 6)}


def emergence(*, previously_destroyed, destroyed_marker):
    count = _count(previously_destroyed) + 1
    _unit_ids([destroyed_marker])
    return {"destroyed_count": count, "replace_marker_with_primary": destroyed_marker if count == 6 else None}


RATINGS = ("movement_allowance", "contact_accuracy", "ranged_accuracy", "strength", "resistance", "reserve_points",
           "reflex", "attack_count", "command", "composure", "resolve", "reasoning")
PROFILES = {
    "primary": ([3,5,6,7,6,8,4,4,9,2,6,12], 5, [7,-3,2], []),
    "replacement": ([6,3,6,6,6,7,4,4,6,2,6,12], 3, [6,-3,2],
                    ["m.skill_deferred_deployment", "m.skill_prepare_recovery"]),
    "companion": ([4,4,6,3,4,2,3,3,5,7,9,11], 4, [3,0,1],
                  ["m.skill_deferred_deployment", "m.skill_open_target_penalty"]),
}


def profile(*, variant):
    if variant not in PROFILES:
        raise ValueError("Choose primary, replacement or companion")
    ratings, protection, attack, skills = PROFILES[variant]
    return {"ratings": {"t."+key: value for key, value in zip(RATINGS, ratings)}, "save_target": protection,
            "attack": dict(zip(("strength", "penetration", "damage"), attack)), "skills": list(skills),
            "attack_traits": ["m.profile_six_wound_damage"] if variant == "companion" else [],
            "explicit_immunities": ["suppression", "finishing_action"] if variant == "primary" else []}


def behaviour(*, start_final_phase, contact_units, unit_distances, selected_nearest=None, can_charge=None):
    """Call for the emerged primary. Charge feasibility is determined by the board and movement rules."""
    contacts = _unit_ids(contact_units)
    if not _flag(start_final_phase):
        return {"action": "none"}
    if contacts:
        return {"action": "fight", "in_contact": contacts.copy()}
    distances = {unit: _distance(gap) for unit, gap in unit_distances.items()}
    if not distances:
        return {"action": "no_target"}
    nearest_gap = min(distances.values())
    nearest = [unit for unit, gap in distances.items() if gap == nearest_gap]
    if selected_nearest is None and len(nearest) > 1:
        return {"unresolved": "nearest_tie", "eligible": nearest}
    unit = nearest[0] if selected_nearest is None else selected_nearest
    if unit not in nearest:
        raise ValueError("Only a nearest unit is eligible")
    if can_charge is None:
        return {"request": "charge_feasibility", "target": unit}
    return {"action": "charge" if _flag(can_charge) else "move_toward", "target": unit}


def moderator(*, mode, round_start, final_phase, placing_marker=False):
    """A moderated primary uses the same end-phase action window as the ordinary primary."""
    at_start, at_final = _flag(round_start), _flag(final_phase)
    if mode not in ("primary", "multiple") or (at_start and at_final):
        raise ValueError("Choose a moderated configuration and one time window")
    if _flag(placing_marker) and (mode != "primary" or not round_start):
        raise ValueError("Special moderator placement applies at standard-variant round start")
    if mode == "multiple":
        return {"moderator_control": True, "assign_profiles": True, "wander_and_attack": _flag(final_phase)}
    return {"moderator_control": True, "marker_position": "anywhere" if placing_marker else None,
            "primary_start_final_rule": "m.hunt_behaviour"}


def result(*, mode, on_board, primary_killed=False, credited_side=None, alternative_end=False, counts=None):
    presence = _counts(on_board, sides=2)
    dead, end = _flag(primary_killed), _flag(alternative_end)
    if mode == "multiple":
        if dead or credited_side is not None:
            raise ValueError("Supply credited removal totals for the multiple-target alternative")
        score = _counts(counts, sides=2)
        if not end:
            return {"status": "endpoint_unspecified"}
        if score[0] == score[1]:
            return {"status": "unresolved_tie", "winner": None}
        return {"status": "win", "winner": int(score[1] > score[0])}
    if mode != "primary" or end or counts is not None:
        raise ValueError("Choose the primary or multiple-target procedure")
    if credited_side is not None:
        _side(credited_side)
        if not dead:
            raise ValueError("A credited defeat requires a killed primary")
    if not dead and 0 not in presence:
        return {"status": "ongoing", "winner": None}
    if credited_side is not None:
        return {"status": "win", "winner": credited_side}
    return {"status": "draw", "winner": None}


def income(*, killed_primary, dice):
    qualifies = _flag(killed_primary)
    if not isinstance(dice, list) or len(dice) != 3 * int(qualifies):
        raise ValueError("Three D6 are required only for the side credited with killing the primary")
    return {"currency": 10 * sum(map(d6, dice))}


def experience(*, participated, destroyed_marker, primary_final_blow, moderated_removed_target,
               final_blow_d6=None, moderated_d3=None):
    played, marker, blow, moderated = map(_flag, (participated, destroyed_marker, primary_final_blow, moderated_removed_target))
    if not played and (marker or blow or moderated):
        raise ValueError("Objective credit requires participation")
    if (final_blow_d6 is None) == blow or (moderated_d3 is None) == moderated:
        raise ValueError("Supply a die only for its qualifying event")
    return {"experience": int(played) + int(marker) + (d6(final_blow_d6) if blow else 0)
            + (_d3(moderated_d3) if moderated else 0)}


def standing(*, participated, killed_primary, die=None):
    played, killed = _flag(participated), _flag(killed_primary)
    if killed and not played or (die is None) == killed:
        raise ValueError("Only a participating side credited with the kill rolls")
    return {"standing": int(played) + (d6(die) + 1 if killed else 0)}


RULES = {
    "m.hunt_setup": setup, "m.hunt_marker_injury": injury_marker, "m.hunt_marker_target": marker_target,
    "m.hunt_emergence": emergence, "m.hunt_profile": profile, "m.hunt_behaviour": behaviour,
    "m.hunt_moderator": moderator, "m.hunt_result": result, "m.hunt_income": income,
    "m.hunt_experience": experience, "m.hunt_standing": standing,
}
