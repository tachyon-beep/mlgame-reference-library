"""Single defended-objective encounter, pp334–335.

Use side 0 for the attacker and side 1 for the defender. Destruction of the
marker, side morale failure and voluntary withdrawal are distinct events.
"""
from .ambush import _unit_ids
from .cachebattle import _distance, _flag, layout
from .rounds import d6
from .scenarios import _counts, _d3, _result, _round_end


def board(*, placed_tiles, proposed_tile, adjacent_to_centre=False, existing_edge_contact=0):
    """Reuse the seven-tile geometry, with the defender fixing the centre."""
    return layout(first_side=1, placed_tiles=placed_tiles, proposed_tile=proposed_tile,
                  adjacent_to_centre=adjacent_to_centre, existing_edge_contact=existing_edge_contact)


def crews(*, available_attackers, chosen_attackers, available_defenders, withheld, shuffled):
    """shuffled is the order after shuffling one card per eligible, non-withheld defender."""
    available = set(_unit_ids(available_attackers))
    attackers = _unit_ids(chosen_attackers)
    defender_ids = _unit_ids(available_defenders)
    excluded = set(_unit_ids(withheld))
    cards = _unit_ids(shuffled)
    if not set(attackers) <= available or not excluded <= set(defender_ids):
        raise ValueError("select only available crew members")
    if set(cards) != set(defender_ids) - excluded:
        raise ValueError("the shuffled deck must contain each non-withheld defender once")
    if len(cards) < 5:
        return {"unresolved": "fewer_than_five_patrol_candidates"}
    patrol = cards[:5]
    return {"attackers": attackers.copy(), "patrol": patrol,
            "reserve_members": [uid for uid in defender_ids if uid not in patrol],
            "stealth": True, "home_advantage_side": 1}


def cards(*, roster_ratings):
    a, b = _counts(roster_ratings, sides=2)
    return {"attacker_chosen_max": 3, "defender_random": 2,
            "optional_random_max": [max(0, b-a)//100, max(0, a-b)//100]}


def card_gate(*, side, alarm_raised):
    """Only the patrol encounter's additional play restriction is tested here."""
    if type(side) is not int or side not in (0, 1):
        raise ValueError("side must be 0 or 1")
    alarm = _flag(alarm_raised)
    return {"scenario_allows_play": side == 0 or alarm}


def defend_deploy(*, patrol_uses_legal_locations, agreed_reference_distance=None):
    """The source supplies no reference point for the marker's 6-inch limit."""
    if not _flag(patrol_uses_legal_locations):
        return {"permitted": False, "reason": "illegal_patrol_position"}
    if agreed_reference_distance is None:
        return {"permitted": None, "unresolved": "objective_measurement_reference"}
    return {"permitted": _distance(agreed_reference_distance) <= 6,
            "reference": "supplied_by_participants"}


def attackers_deploy(*, crew, outermost_edge_distances, friendly_pairs):
    """For each attacker measure its farthest base point from its chosen edge.

    friendly_pairs contains distinct-unit measurements (unit, other, inches).
    Omitted pairs count as out of range. Multiple disconnected groups can qualify.
    """
    ids = set(_unit_ids(crew))
    if set(outermost_edge_distances) != ids:
        raise ValueError("supply one chosen-edge measurement for each attacker")
    neighbours = set()
    for a, b, distance in friendly_pairs:
        if a == b or a not in ids or b not in ids:
            raise ValueError("each pair must name two distinct attacking crew members")
        if _distance(distance) <= 4:
            neighbours.update((a, b))
    too_far = [uid for uid in crew if _distance(outermost_edge_distances[uid]) > 4]
    isolated = [uid for uid in crew if uid not in neighbours]
    return {"permitted": not too_far and not isolated, "outside_edge_band": too_far,
            "without_nearby_ally": isolated}


def objective(*, disabled, side_owns_marker, distance, operation, rating=None, slots=0,
              campaign=False, experience_d3=None):
    """The shared objective's check bonus or attempt to disable it by action."""
    close = _distance(distance)
    if operation == "bonus":
        bonus = 2 if (not disabled and side_owns_marker and close <= 6
                      and rating in ("t.command", "t.composure")) else 0
        return {"roll_modifier": bonus}
    if operation != "disable":
        raise ValueError("operation must be bonus or disable")
    if type(slots) is not int or slots < 0:
        raise ValueError("slots must be a nonnegative integer")
    if disabled or side_owns_marker or close > 1 or slots < 2:
        return {"permitted": False, "disabled": disabled, "slots_spent": 0, "experience": 0}
    xp = _d3(experience_d3) if campaign else 0
    return {"permitted": True, "disabled": True, "slots_spent": 2, "experience": xp}


def ending(*, round_end, on_board, incapacitated, disabled, defender_voluntarily_fled=False):
    present = _counts(on_board, sides=2)
    down = _counts(incapacitated, sides=2)
    if any(injured > total for total, injured in zip(present, down)):
        raise ValueError("incapacitated units must still be present")
    if defender_voluntarily_fled:
        return _result("win", 0, disabled=True, credited_disabler="attacking_commander")
    if not _round_end(round_end, present):
        return _result("ongoing")
    if present[0] > down[0] and disabled:
        return _result("win", 0, disabled=True)
    if present[1] > down[1] and not disabled:
        return _result("win", 1, disabled=False)
    return _result("draw", disabled=disabled)


def income(*, disabled, faces):
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("supply one award die per side")
    a, b = faces
    attack, defend = (_flag(disabled), not disabled)
    return {"currency": [10 * (d6(a) if attack else _d3(a)), 10 * (d6(b) if defend else _d3(b))]}


def experience(*, participated, commander, outcome):
    """Post-battle award only. The disabling unit's D3 belongs to m.border_objective."""
    base = int(_flag(participated))
    if outcome not in ("draw", "win"):
        raise ValueError("supply the battle outcome")
    if not _flag(commander) or outcome == "draw":
        return {"experience": base, "command_bonus": 0}
    return {"known_experience": base, "possible_command_bonus": 1,
            "unresolved": "objective_points_undefined"}


def standing(*, disabled, first_meetings, morale_failed):
    if len(first_meetings) != 2 or len(morale_failed) != 2:
        raise ValueError("supply one first-meeting and one side morale flag per side")
    delta = [int(_flag(meeting)) - int(_flag(failed)) for meeting, failed in zip(first_meetings, morale_failed)]
    if _flag(disabled):
        delta[0] += 2
        delta[1] -= 2
    return {"standing_delta": delta}


RULES = {
    "m.relic_layout": board, "m.relic_crews": crews, "m.relic_cards": cards,
    "m.relic_card_gate": card_gate, "m.relic_defender_deploy": defend_deploy,
    "m.relic_attacker_deploy": attackers_deploy, "m.border_objective": objective,
    "m.relic_end": ending, "m.relic_income": income, "m.relic_experience": experience,
    "m.relic_standing": standing,
}
