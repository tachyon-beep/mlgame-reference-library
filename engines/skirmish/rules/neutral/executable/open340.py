"""Two-marker open-board encounter. Sides are numbered 0 and 1.

Unit decks are supplied in sampled order, with one eligible configuration per unit.
Measurements are board distances in inches after ordinary terrain legality is checked.
"""
from .ambush import _unit_ids
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _counts, _d3, _result, _round_end


def _pair(values):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError("Supply one entry per side")
    return values


def _alternating(groups, first):
    result = []
    for k in range(max(map(len, groups))):
        for side in (first, 1-first):
            if k < len(groups[side]):
                result.append({"side": side, "unit": groups[side][k]})
    return result


def crews(*, shuffled_decks, size_d3):
    decks = [_unit_ids(deck) for deck in _pair(shuffled_decks)]
    sizes = [_d3(face) + 3 for face in _pair(size_d3)]
    short = [s for s in (0, 1) if len(decks[s]) < sizes[s]]
    if short:
        return {"unresolved": "insufficient_cards_for_required_draw", "short_sides": short}
    return {"starting_crews": [deck[:size] for deck, size in zip(decks, sizes)],
            "reserves": [deck[size:] for deck, size in zip(decks, sizes)],
            "board_rule": "m.terrain_open_board"}


def opening_cards(*, roster_ratings, draw_counts=None):
    a, b = _counts(roster_ratings, sides=2)
    limits = [max(0, b-a)//100, max(0, a-b)//100]
    if draw_counts is None:
        return {"initial_guaranteed": [0, 0], "optional_random_max": limits}
    drawn = _counts(draw_counts, sides=2)
    if any(n > cap for n, cap in zip(drawn, limits)):
        raise ValueError("Opening draw exceeds the optional allowance")
    return {"initial_random_draws": drawn.copy()}


def round_cards(*, round_number, hands, shuffled_decks):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbers start at one")
    held = [list(hand) for hand in _pair(hands)]
    decks = [list(deck) for deck in _pair(shuffled_decks)]
    if round_number > 1:
        short = [side for side, deck in enumerate(decks) if not deck]
        if short:
            return {"unresolved": "round_draw_from_empty_deck", "short_sides": short}
        for hand, deck in zip(held, decks):
            hand.append(deck.pop(0))
    return {"hands": held, "decks": decks}


def centre_pair(*, roll_pairs, chosen_half, starting_crews, drawn_units, placement_halves,
                centre_distances):
    winner = None
    for pair in roll_pairs:
        a, b = [d6(die) for die in _pair(pair)]
        if a != b:
            winner = int(b > a)
            break
    if winner is None:
        return {"request": "rolloff_pair"}
    halves = [None, None]
    halves[winner] = _side(chosen_half)
    halves[1-winner] = 1-chosen_half
    decks = [_unit_ids(deck) for deck in _pair(starting_crews)]
    draws = _pair(drawn_units)
    if any(uid not in deck for uid, deck in zip(draws, decks)):
        raise ValueError("Draw one unit at random from each starting crew")
    proposed = [_side(h) for h in _pair(placement_halves)]
    distances = [_distance(d) for d in _pair(centre_distances)]
    legal = [h == own and d == 1 for h, own, d in zip(proposed, halves, distances)]
    return {"first_side": winner, "halves": halves, "legal": legal,
            "order": _alternating([[draws[0]], [draws[1]]], winner)}


def deploy_rest(*, first_side, remaining_crews, placement_orders, in_own_half,
                distances_from_line, marker_in_own_half, marker_nearest_edges):
    """Validate participant-selected placement orders after the two central units have deployed."""
    first = _side(first_side)
    crews = [_unit_ids(deck) for deck in _pair(remaining_crews)]
    orders = [_unit_ids(deck) for deck in _pair(placement_orders)]
    if any(set(deck) != set(order) for deck, order in zip(crews, orders)):
        raise ValueError("Choose a placement order for every remaining member")
    flags = _pair(in_own_half)
    gaps = _pair(distances_from_line)
    legal = []
    for side, order in enumerate(orders):
        if set(order) != set(flags[side]) or set(order) != set(gaps[side]):
            raise ValueError("Provide a half and line distance for every remaining unit")
        legal.append({uid: _flag(flags[side][uid]) and _distance(gaps[side][uid]) >= 12
                      for uid in order})
    markers = [_flag(own) and _distance(gap) >= 5 for own, gap in
               zip(_pair(marker_in_own_half), _pair(marker_nearest_edges))]
    return {"unit_order": _alternating(orders, first), "legal_units": legal,
            "legal_marker_positions_after_units": markers}


def reserves(*, priority_side, shuffled_reserves, count_d3, positions=None):
    """Return the one-at-a-time arrival sequence. Use the edge placement check for each arrival."""
    first = _side(priority_side)
    decks = [_unit_ids(deck) for deck in _pair(shuffled_reserves)]
    counts = [_d3(face) for face in _pair(count_d3)]
    drawn = [deck[:count] for deck, count in zip(decks, counts)]
    order = _alternating(drawn, first)
    out = {"arrival_order": order, "remaining": [deck[count:] for deck, count in zip(decks, counts)]}
    if positions is not None:
        if len(positions) != len(order):
            raise ValueError("Supply one position per arrival in the deployment order")
        legal = []
        for pos in positions:
            gap = pos["nearest_enemy_distance"]
            clear = gap is None or _distance(gap) > 6
            legal.append(_flag(pos["on_edge"]) and _flag(pos["otherwise_legal"]) and clear)
        out["legal_positions"] = legal
    return out


def ending(*, round_end, on_board, incapacitated, disabled, voluntarily_fled=None):
    present = _counts(on_board, sides=2)
    down = _counts(incapacitated, sides=2)
    markers = [_flag(flag) for flag in _pair(disabled)]
    if any(n > total for n, total in zip(down, present)):
        raise ValueError("Incapacitated count exceeds the corresponding on-board count")
    if voluntarily_fled is not None:
        loser = _side(voluntarily_fled)
        newly_disabled = not markers[loser]
        markers[loser] = True
        return _result("win", 1-loser, disabled=markers, credited_commander_side=1-loser,
                       newly_disabled=newly_disabled)
    if not _round_end(_flag(round_end), present):
        return _result("ongoing")
    if all(markers):
        return _result("draw")
    for s in (0, 1):
        if present[s] > down[s] and not markers[s]:
            return _result("win", s)
    return _result("unresolved", reason="no_printed_victory_condition_matches")


def income(*, disabled, faces):
    values = [10 * (_d3(face) if _flag(flag) else d6(face))
              for flag, face in zip(_pair(disabled), _pair(faces))]
    return {"currency": values}


def experience(*, on_board, participated, commander, side):
    """Use the final presence count including incapacitated units. Objective XP is a separate award."""
    present = _counts(on_board, sides=2)
    s = _side(side)
    bonus = int(_flag(commander) and present[s] > 0 and present[1-s] == 0)
    return {"participation": int(_flag(participated)), "command_bonus": bonus,
            "experience": int(participated) + bonus}


def standing(*, first_meetings, disabled, failed_side_morale):
    meetings = [_flag(flag) for flag in _pair(first_meetings)]
    flags = [_flag(flag) for flag in _pair(disabled)]
    failed = [_flag(flag) for flag in _pair(failed_side_morale)]
    delta = [int(met) - int(fail) for met, fail in zip(meetings, failed)]
    if flags[0] != flags[1]:
        for s in (0, 1):
            delta[s] += -2 if flags[s] else 2
    return {"standing_delta": delta}


RULES = {
    "m.border_crews": crews, "m.border_opening_cards": opening_cards,
    "m.border_round_cards": round_cards, "m.border_centre_pair": centre_pair,
    "m.border_deploy_rest": deploy_rest, "m.border_reserves": reserves,
    "m.border_result": ending,
    "m.border_income": income, "m.border_experience": experience, "m.border_standing": standing,
}
