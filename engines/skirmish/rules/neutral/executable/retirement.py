"""Final encounter of a retiring roster. Supply measured distances in inches."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _d3


def crews(attacking_roster, shuffled_defenders, multiplayer=None):
    attackers = _unit_ids(attacking_roster)
    if not shuffled_defenders:
        raise ValueError("Supply a defending roster")
    decks = list(map(_unit_ids, shuffled_defenders))
    multiple_players = len(decks) > 1 if multiplayer is None else _flag(multiplayer)
    if len(decks) > 1 and not multiple_players:
        raise ValueError("Multiple defending rosters require multiplayer setup")
    size = 5 if multiple_players else 10
    if any(len(deck) < size for deck in decks):
        return {"unresolved": "insufficient_eligible_crew", "required_per_defender": size}
    return {"attackers": attackers, "defenders": [deck[:size] for deck in decks],
            "reserves": [deck[size:] for deck in decks], "attacker_chosen_cards_max": 2}


def layout(transport_edge, wall_gap, approach_has_large_feature, nearest_large_feature=None):
    legal = (_distance(transport_edge) > 6 and _distance(wall_gap) > 12 and
             not _flag(approach_has_large_feature) and
             (nearest_large_feature is None or _distance(nearest_large_feature) > 12))
    return {"legal": legal, "approach_depth": 12, "locked_gates": 2, "controls_per_gate": 2}


def defender_options(coalition):
    return {"assembly": "allied_rosters" if _flag(coalition) else "single_guard_roster",
            "defender_morale_passes": True, "attacker": "retiring_roster"}


def deployment(attacker, gap_to_approach, nearest_placed=None):
    gap = _distance(gap_to_approach)
    if _flag(attacker):
        return {"legal": gap <= 3}
    return {"legal": gap > 12 and (nearest_placed is None or _distance(nearest_placed) > 3)}


def gate(invalid_code, face=None, *, at_control=True, previously_used_action=False,
         attacker=True, slots_remaining=1):
    if (not _flag(attacker) or _count(slots_remaining) < 1 or not _flag(at_control)
            or _flag(previously_used_action)):
        return {"eligible": False}
    if _flag(invalid_code):
        return {"opened": False, "force_required": True}
    opened = d6(face) >= 2
    return {"opened": opened, "force_required": not opened}


def arrivals(round_number, shuffled, face=None, *, final_phase_end=True, placements=None):
    deck = _unit_ids(shuffled)
    if _count(round_number) == 0:
        raise ValueError("Round number starts at one")
    size = _d3(face) if _flag(final_phase_end) and round_number >= 3 and deck else 0
    if placements is not None:
        if set(placements) != set(deck[:size]):
            raise ValueError("Supply a placement for each drawn defender")
        for pos in placements.values():
            if not _flag(pos["on_edge"]) or (pos["enemy_distance"] is not None
                                               and _distance(pos["enemy_distance"]) <= 6):
                raise ValueError("Place reserves on an edge more than six inches from enemies")
    return {"arrivals": deck[:size], "reserve": deck[size:], "placer": "defender" if size else None}


def board(attacker, gap, final_phase_start, elect, previously_boarded):
    ok = _flag(attacker) and _distance(gap) <= 1 and _flag(final_phase_start) and _flag(elect)
    return {"board": ok, "start_closure": ok and _count(previously_boarded) == 0}


def power(boarded, defender_selected, reasoning=None, faces=None):
    count = _count(boarded)
    if count == 0 or not _flag(defender_selected):
        return {"scheduled": False}
    modifier = -5 + (count - 1) // 3
    result = characteristic("t.reasoning", reasoning, faces, roll_modifier=modifier)
    return {"scheduled": result["passed"], "modifier": modifier}


def deadline(closure_started, tokens, scheduled, order=None):
    token_count = _count(tokens)
    if token_count > 3:
        raise ValueError("Closure counter exceeds three")
    if token_count == 3:
        return {"sealed": True, "launch": False, "tokens": 3}
    updated = token_count + int(_flag(closure_started))
    if updated == 3 and _flag(scheduled):
        if order is None:
            return {"unresolved": "departure_and_seal_same_phase"}
        if order not in ("departure_first", "seal_first"):
            raise ValueError("Unknown final-phase ordering")
        if order == "departure_first":
            return {"launch": True, "tokens": token_count}
    return {"launch": _flag(scheduled) and updated < 3, "tokens": updated,
            "sealed": updated == 3, "redeploy_boarded_within": 2 if updated == 3 else None}


def result(launch, boarded_attackers, at_round_end, attacker_present, defender_presence, reading=None):
    if _flag(launch):
        return {"ended": True, "attacker_won": _count(boarded_attackers) > 0, "retire_roster": True}
    if not _flag(at_round_end):
        return {"ended": False}
    defenders = list(map(_count, defender_presence))
    if not defenders:
        raise ValueError("Expected a presence count for each defending roster")
    if _count(attacker_present) and min(defenders) == 0 < max(defenders):
        if reading is None:
            return {"unresolved": "combined_defending_side_or_each_roster"}
        if reading not in ("each_roster", "combined_side"):
            raise ValueError("Unknown coalition interpretation")
        ended = reading == "each_roster"
    else:
        ended = not attacker_present or not any(defenders)
    return {"ended": True, "attacker_won": False, "retire_roster": True} if ended else {"ended": False}


RULES = {"m.exit_defender_options": defender_options, "m.exit_setup": crews, "m.exit_layout": layout, "m.exit_deployment": deployment,
         "m.exit_gates": gate, "m.exit_arrivals": arrivals, "m.exit_board": board,
         "m.exit_start_transport": power, "m.exit_deadline": deadline, "m.exit_final_result": result}
