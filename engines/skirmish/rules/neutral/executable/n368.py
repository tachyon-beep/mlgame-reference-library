"""Moving-platform encounter. The attacking side is 0 and the defender is 1."""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _d3
from .walled import card_allowance


def setup(*, board, marker_edge_distances):
    if board not in ("walled", "open"):
        raise ValueError("choose a walled or open board")
    if len(marker_edge_distances) != 4:
        raise ValueError("place four objectives")
    return {"platform": "chosen_tile" if board == "walled" else "terrain_about_12_inches_across",
            "platform_placer": 1, "platform_position": "board_centre", "surroundings_placer": 0,
            "invalid_marker_indices": [i for i, d in enumerate(marker_edge_distances) if _distance(d) > 12]}


def crews(*, available, chosen, crew_values):
    if len(available) != 2 or len(chosen) != 2:
        raise ValueError("supply both sides")
    for ids, selection in zip(available, chosen):
        possibilities = set(_unit_ids(ids))
        selected = set(_unit_ids(selection))
        if not selected <= possibilities:
            raise ValueError("selected crew includes an unavailable unit")
        if len(possibilities) < 10:
            return {"unresolved": "fewer_than_ten_eligible_units"}
        if len(selected) != 10:
            raise ValueError("choose ten units")
    return {"crews": deepcopy(chosen), "cards": card_allowance(crew_values, "ranked_departures")}


def deploy(*, defender_on_platform, attacker_distances):
    invalid_defenders = [uid for uid, aboard in defender_on_platform.items() if not _flag(aboard)]
    invalid_attackers = [uid for uid, d in attacker_distances.items() if d is not None and _distance(d) < 16]
    return {"permitted": not (invalid_defenders or invalid_attackers),
            "invalid_defenders": invalid_defenders, "invalid_attackers": invalid_attackers}


def transition(*, final_phase, prior_stationary_turns, die=None, use_events=False,
               collapse_generated=False, shutdown_active=False):
    """Record one completed stationary turn per final-phase check, including an inhibited check."""
    prior = _count(prior_stationary_turns)
    events = _flag(use_events)
    if events and _flag(collapse_generated):
        return {"moves": True, "test_rolled": False, "stationary_turns": 0, "replace_environment": True}
    if not _flag(final_phase):
        return {"moves": False, "test_rolled": False, "stationary_turns": prior, "replace_environment": False}
    if events and _flag(shutdown_active):
        return {"moves": False, "test_rolled": False, "stationary_turns": prior+1, "replace_environment": False}
    moved = d6(die) + prior >= 6
    return {"moves": moved, "test_rolled": True, "stationary_turns": 0 if moved else prior+1,
            "replace_environment": moved and events}


def rebuild(*, units, marker_ids_aboard, new_markers, board, reentry_distances, reentry_on_platform=None):
    """Units are keyed by ID with side, location, conditions and any additional state.

    Locations are platform, surroundings, absent, casualty or permanently_ineligible.
    The ordinary flight rule prevents a unit permanently out of this battle from returning.
    """
    _unit_ids(marker_ids_aboard)
    if len(new_markers) != 4 or set(marker_ids_aboard) & new_markers.keys():
        raise ValueError("supply four distinct new marker IDs")
    checks = setup(board=board, marker_edge_distances=list(new_markers.values()))
    if checks["invalid_marker_indices"]:
        return {"permitted": False, "invalid_new_markers": [list(new_markers)[i] for i in checks["invalid_marker_indices"]]}
    next_units = deepcopy(units)
    eligible = []
    for uid, unit in next_units.items():
        sid = _side(unit["side"])
        location = unit["location"]
        if location not in ("platform", "surroundings", "absent", "casualty", "permanently_ineligible"):
            raise ValueError("unknown unit location")
        if location == "surroundings":
            unit.update(location="absent", conditions=[])
        if sid == 0 and unit["location"] == "absent":
            eligible.append(uid)
    if not set(reentry_distances) <= set(eligible):
        raise ValueError("only eligible off-platform attackers can redeploy")
    invalid = [uid for uid, d in reentry_distances.items() if d is None or _distance(d) > 12]
    if invalid:
        return {"permitted": False, "invalid_reentry": invalid}
    aboard = set(_unit_ids(reentry_on_platform or []))
    if not aboard <= set(reentry_distances) or any(reentry_distances[uid] != 0 for uid in aboard):
        raise ValueError("a platform redeployment requires a zero-distance legal position")
    unplaced = [uid for uid in eligible if uid not in reentry_distances]
    if unplaced:
        return {"permitted": None, "unplaced_eligible_attackers": unplaced,
                "unresolved": "partial_attacker_redeployment"}
    for uid in reentry_distances:
        next_units[uid]["location"] = "platform" if uid in aboard else "surroundings"
    return {"permitted": True, "units": next_units, "eligible_attackers": eligible,
            "retained_aboard": marker_ids_aboard.copy(), "new_markers": list(new_markers),
            "old_surrounding_terrain": "removed"}


def referee(*, refereed, referee_attacks=False, prepared_stages=False, custom_environment=False):
    if not _flag(refereed) and any((_flag(referee_attacks), _flag(prepared_stages), _flag(custom_environment))):
        raise ValueError("these options require the refereed mode")
    return {"attacker_control": "referee" if referee_attacks else "participant",
            "stage_control": "referee" if prepared_stages else "attacker",
            "environment_source": "referee_design" if custom_environment else "ordinary"}


def ending(*, round_number, round_end, defenders_on_board):
    if type(round_number) is not int or not 1 <= round_number <= 9:
        raise ValueError("supply a round from one to nine")
    complete = _flag(round_end)
    empty = _count(defenders_on_board) == 0
    if empty and complete and round_number == 9:
        return {"ended": True, "winner": None, "unresolved": "both_victory_conditions"}
    if empty and not complete:
        return {"ended": True, "winner": None, "unresolved": "empty_before_round_end"}
    if empty or (complete and round_number == 9):
        return {"ended": True, "winner": 0 if empty else 1}
    return {"ended": False}


def income(*, defender_won, markers_aboard, faces):
    count = _count(markers_aboard) if _flag(defender_won) else 0
    if not isinstance(faces, list) or len(faces) != count:
        raise ValueError("supply one D6 per qualifying marker")
    return {"defender_currency": 10 * sum(d6(face) for face in faces)}


def experience(*, side, participated, movements_aboard, aboard_at_battle_end):
    extra = _count(movements_aboard) if _side(side) == 0 else int(_flag(aboard_at_battle_end))
    return {"experience": int(_flag(participated)) + extra}


def standing(*, ending_round, round_completed, die=None):
    if type(ending_round) is not int or not 1 <= ending_round <= 9:
        raise ValueError("supply a round from one to nine")
    if ending_round < 9:
        return {"standing": [_d3(die), 0]}
    if _flag(round_completed):
        return {"standing": [0, _d3(die)]}
    return {"standing": [0, 0]}


RULES = {"m.platform_board": setup, "m.platform_crews": crews, "m.platform_deployment": deploy,
         "m.platform_transition": transition, "m.platform_rebuild": rebuild, "m.platform_referee": referee,
         "m.platform_end": ending, "m.platform_income": income, "m.platform_experience": experience,
         "m.platform_standing": standing}
