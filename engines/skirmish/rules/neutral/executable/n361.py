"""Five-tile course. A defender held off-board is distinct from a removed casualty."""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


TILES = [["heated_pit", "turbine", "bridge", "unlit_junction"], ["secured_room", None, None, None]]
DOORS = [
    {"tile": "unlit_junction", "position": "lit_opening_nearest_bridge", "width": 2, "locked": False},
    {"tile": "turbine", "position": "single_gap_nearest_bridge", "width": 1, "locked": False},
    {"tile": "turbine", "position": "marked_stripe_gap", "width": 2, "locked": False},
    {"tile": "secured_room", "position": "room_entrance", "width": 2, "locked": True},
]


def board(*, barricades):
    if type(barricades) is not int or not 0 <= barricades <= 4:
        raise ValueError("the defender may place up to four barricades")
    return {"tiles": deepcopy(TILES), "doors": [dict(d, open=False) for d in DOORS],
            "container": "inside_secured_room", "barricades": barricades}


def crews(*, attacker_die, defender_die, eligible_attackers, chosen, shuffled_defenders, crew_values):
    size, draw = d6(attacker_die) + 4, _d3(defender_die) + 4
    available, attackers, deck = set(_unit_ids(eligible_attackers)), _unit_ids(chosen), _unit_ids(shuffled_defenders)
    if not set(attackers) <= available:
        raise ValueError("attacker is unavailable")
    if len(available) < size or len(deck) < draw:
        return {"unresolved": "undersized_eligible_crew", "requested": [size, draw]}
    if len(attackers) != size:
        raise ValueError("choose the rolled number of attackers")
    return {"attackers": attackers.copy(), "defenders": deck[:draw],
            "hands": card_allowance(crew_values, "central_ambush")}


def deployment(*, attacker_distances, defenders, on_board_tiles, hidden, allow_mixed=None):
    if set(_unit_ids(list(on_board_tiles))) & set(_unit_ids(hidden)):
        raise ValueError("a defender cannot be on the board and hidden")
    if set(_unit_ids(defenders)) != set(on_board_tiles) | set(hidden):
        raise ValueError("locate every defender")
    mixed = bool(on_board_tiles and hidden)
    invalid_attackers = [uid for uid, d in attacker_distances.items() if _distance(d) > 6]
    valid_tiles = {tile for row in TILES for tile in row if tile is not None} - {"unlit_junction"}
    invalid_defenders = [uid for uid, tile in on_board_tiles.items() if tile not in valid_tiles]
    if mixed and allow_mixed is None and not (invalid_attackers or invalid_defenders):
        return {"unresolved": "initial_defender_split", "first_priority": 0}
    return {"permitted": not (invalid_attackers or invalid_defenders) and (not mixed or _flag(allow_mixed)),
            "invalid_attackers": invalid_attackers, "invalid_defenders": invalid_defenders, "first_priority": 0}


def hidden_turn(*, operation, state=None, ready=False, enemy_distances=None):
    if operation == "pass":
        return {"permitted": True, "turn_spent": True}
    if operation == "activate":
        return {"permitted": state in ("upright_free", "upright_engaged", "prone_suppressed", "incapacitated") and _flag(ready),
                "procedure": "ordinary_activation"}
    if operation == "enter":
        if state != "hidden":
            return {"permitted": False}
        if enemy_distances is None:
            raise ValueError("supply all measurable enemy distances; use an empty list for no enemies")
        if any(d is not None and _distance(d) < 3 for d in enemy_distances):
            return {"permitted": False}
        return {"permitted": True, "on_board": True, "ready": False, "refresh": "next_round"}
    if operation == "hide":
        permitted = state in ("upright_free", "prone_suppressed")
        return {"permitted": True, "on_board": False, "state": "hidden"} if permitted else {"permitted": False}
    raise ValueError("choose one of the four defender turn options")


def withdraw(*, side, round_start, crew_size, incapacitated, casualties, elect):
    size, down, out = _count(crew_size), _count(incapacitated), _count(casualties)
    if not size or down + out > size:
        raise ValueError("supply disjoint loss counts from a nonempty crew")
    eligible = _side(side) == 0 and _flag(round_start) and 2 * (down + out) >= size
    return {"test_required": False, "may_elect_failure": eligible, "elects_failure": eligible and _flag(elect)}


def ending(*, attacking_unit_opened_objective, round_start, crew_sizes, casualties,
           attacker_departure_completed=False):
    sizes, out = _counts(crew_sizes, sides=2), _counts(casualties, sides=2)
    if any(not size or lost > size for size, lost in zip(sizes, out)):
        raise ValueError("supply each original nonempty crew size and casualty count")
    if _flag(attacking_unit_opened_objective):
        return {"status": "win", "winner": 0}
    if _flag(attacker_departure_completed):
        return {"status": "win", "winner": 1}
    if _flag(round_start) and any(size == lost for size, lost in zip(sizes, out)):
        return {"status": "win", "winner": 1}
    return {"status": "ongoing"}


def income(*, opposing_removals, attacking_side, claimed, sell=False, sale_dice=None):
    amounts = {"line": 10, "trainee": 10, "deputy": 20, "commander": 40}
    known = sum(amounts.get(rank, 0) for rank in opposing_removals)
    unpriced = [rank for rank in opposing_removals if rank not in amounts]
    owns = _flag(attacking_side) and _flag(claimed)
    if _flag(sell) and not owns:
        raise ValueError("only the attacker holding the prize can sell it")
    sale = 0
    if sell:
        if not isinstance(sale_dice, list) or len(sale_dice) != 2:
            raise ValueError("supply two D6 for the sale")
        sale = 20 * sum(d6(face) for face in sale_dice)
    result = {"known_currency": known + sale, "sale_currency": sale, "prize_retained": owns and not sell}
    if unpriced:
        result.update(unresolved="unspecified_opposing_ranks", unpriced=unpriced)
    return result


def experience(*, side, participated, attacker_removals, reached_objective_tile, die=None):
    sid = _side(side)
    bonus = 0
    if sid == 1:
        bonus = _count(attacker_removals)
    elif _flag(reached_objective_tile):
        bonus = _d3(die)
    return {"experience": int(_flag(participated)) + bonus}


def standing(*, side, participated, winner):
    sid = _side(side)
    victory = (3 if sid == 0 else 1) if sid == _side(winner) else 0
    return {"standing": int(_flag(participated)) + victory}


def hot_pit(*, fell, campaign, ranged_across):
    return {"removed": _flag(fell), "critical_injury": fell and _flag(campaign),
            "random_persistent_rolls": 0, "hit_modifier": -int(_flag(ranged_across))}


def turbine(*, moved_into=False, activation_end=False, distance=None, strength=None,
            test_die=None, pull_die=None, campaign=False, injury_count_die=None):
    if _flag(moved_into):
        return {"removed": True, "persistent_rolls": _d3(injury_count_die) if _flag(campaign) else 0}
    if _flag(activation_end) and _distance(distance) <= 6:
        if d6(test_die) + _count(strength) < 7:
            return {"removed": False, "pull_toward_centre_in": _d3(pull_die)}
    return {"removed": False, "pull_toward_centre_in": 0}


def redirect(*, marker_scatters, centre_distance):
    changed = _flag(marker_scatters) and _distance(centre_distance) <= 6
    return {"replace_direction_with_turbine_centre": changed, "change_distance": False}


RULES = {"m.course_board": board, "m.course_crews": crews, "m.course_deployment": deployment,
         "m.course_hidden_turn": hidden_turn, "m.course_withdraw_gate": withdraw, "m.course_end": ending,
         "m.course_income": income, "m.course_experience": experience, "m.course_standing": standing,
         "m.terrain_furnace_crossing": hot_pit, "m.terrain_turbine_pull": turbine, "m.terrain_turbine_scatter": redirect}
