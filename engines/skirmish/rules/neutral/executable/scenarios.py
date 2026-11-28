"""Scenario adjudication with caller-supplied state and die results.

In two-side inputs, side 0 attacks and side 1 defends when the scenario assigns
roles. Lists in multiplayer encounters use the same side order throughout.
Return a fresh result. A null winner with status "draw" is a prescribed draw.
An "unresolved" outcome reports a gap in the source.
"""

def _counts(values, *, sides=None):
    if not isinstance(values, list) or len(values) < 2:
        raise ValueError("provide a list of counts for at least two sides")
    if sides is not None and len(values) != sides:
        raise ValueError(f"expected {sides} side counts")
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("side counts must be nonnegative integers")
    return values


def _round_end(round_end, on_board):
    return round_end and 0 in _counts(on_board, sides=2)


def _result(status, winner=None, **details):
    return {"status": status, "winner": winner, **details}


def _compare(scores):
    a, b = _counts(scores, sides=2)
    if a == b:
        return _result("draw")
    return _result("win", 0 if a > b else 1)


def _d3(value):
    if type(value) is not int or not 1 <= value <= 3:
        raise ValueError("expected a D3 face from 1 to 3")
    return value


def tile_score(*, current_score, opposing_rank, departure):
    """Apply a single opposing departure; an extraction is not a casualty."""
    points = 0
    if departure in ("casualty", "flight"):
        points = {"commander": 3, "deputy": 2}.get(opposing_rank, 1)
    return {"added_points": points, "score": current_score + points}


def presence_end(*, round_end, on_board):
    """Test for an empty side only after the end-phase procedures finish."""
    return {"ended": _round_end(round_end, on_board)}


def presence_result(*, on_board):
    """Adjudicate the empty-side ending by remaining presence, including incapacitated units."""
    first, second = _counts(on_board, sides=2)
    if first and second:
        return _result("ongoing")
    if first or second:
        return _result("win", 0 if first else 1)
    return _result("draw")


def tile_score_end(*, round_end, on_board, points):
    if not _round_end(round_end, on_board):
        return _result("ongoing")
    return _compare(points)


def container_end(*, round_end, on_board, points, bonus_d3=None):
    """This rule adjusts points. A separate rule compares secured containers."""
    updated = _counts(points, sides=2).copy()
    if not _round_end(round_end, on_board):
        return {"ended": False, "points": updated}
    if on_board == [0, 0]:
        return {"ended": True, "points": updated, "unresolved": "bonus_recipient"}
    recipient = 0 if on_board[0] else 1
    updated[recipient] += _d3(bonus_d3)
    return {"ended": True, "points": updated}


def container_victory(*, secured, unclaimed, voluntarily_withdrew=None):
    """Evaluate at battle end. Secured counts exclude supplies and unclaimed objects."""
    totals = _counts(secured, sides=2).copy()
    if voluntarily_withdrew is None:
        return {**_compare(totals), "secured": totals}
    if voluntarily_withdrew not in (0, 1):
        raise ValueError("voluntarily_withdrew must identify one side")
    winner = 1 - voluntarily_withdrew
    totals[winner] += unclaimed
    return _result("win", winner, secured=totals)


def raid_result(*, round_end, on_board, claimed, remaining, defender_withdrew=False,
                claim_remaining=False, defender_funds=None, reward_d3=None):
    """Set defender_funds for a campaign. Supply a D3 for each actual claim."""
    if not defender_withdrew and not _round_end(round_end, on_board):
        return _result("ongoing")
    if claimed < 0 or remaining < 0 or claimed + remaining > 4:
        raise ValueError("the raid starts with four designated objects")
    if claim_remaining and not defender_withdrew:
        raise ValueError("claiming all remaining objects requires defender withdrawal")
    winner = 0 if defender_withdrew or claimed > remaining else 1
    final_claimed = claimed + remaining if claim_remaining else claimed
    transfer = 0
    if defender_funds is not None:
        if defender_funds < 0:
            raise ValueError("defender_funds must be nonnegative")
        dice = [] if reward_d3 is None else reward_d3
        if len(dice) != final_claimed:
            raise ValueError("supply one D3 for each claimed object")
        transfer = min(defender_funds, 10 * sum(_d3(face) for face in dice))
    return _result("win", winner, claimed=final_claimed, currency_transfer=transfer)


def ambush_result(*, round_end, on_board, defender_casualties, defender_extractions):
    """Count actual casualties and explicit edge extractions separately from flight."""
    if not _round_end(round_end, on_board):
        return _result("ongoing")
    return _result("win", 0 if defender_casualties > defender_extractions else 1)


def sabotage_score(*, round_end, on_board, destroyed, attacking_crew, attacker_casualties):
    if not _round_end(round_end, on_board):
        return _result("ongoing")
    if attacking_crew <= 0 or not 0 <= attacker_casualties <= attacking_crew:
        raise ValueError("invalid attacking crew or casualty count")
    if not destroyed:
        return _result("win", 1)
    if 2 * attacker_casualties < attacking_crew:
        return _result("win", 0)
    return _result("draw")


def rescue_result(*, round_end, on_board, detained, freed, extracted, defender_withdrew=False):
    if not defender_withdrew and not _round_end(round_end, on_board):
        return _result("ongoing")
    if detained < 1 or not 0 <= extracted <= freed <= detained:
        raise ValueError("expected extracted <= freed <= initially detained")
    if defender_withdrew:
        if detained == 1:
            return _result("win", 0, freed=1)
        if freed == detained:
            return _result("win", 0, freed=freed)
        return _result("win", 0, freed=None, unresolved="release_of_multiple_detainees")
    if extracted == detained:
        return _result("win", 0, freed=freed)
    if extracted == 0:
        return _result("win", 1, freed=freed)
    return _result("draw", freed=freed)


def collapse_end(*, full_board_lost, round_start, on_board):
    active_sides = sum(count > 0 for count in _counts(on_board))
    return {"ended": full_board_lost or (round_start and active_sides == 1)}


def external_end(*, round_number, boundary, on_board, pursuit_removals):
    """Check the survival encounter at round start or end."""
    present = [side for side, count in enumerate(_counts(on_board)) if count]
    if boundary not in ("start", "end"):
        raise ValueError("boundary must be start or end")
    if not ((boundary == "start" and len(present) == 1)
            or (round_number == 9 and boundary == "end")):
        return _result("ongoing")
    if len(present) == 1:
        return _result("win", present[0])
    counts = _counts(pursuit_removals, sides=len(on_board))
    highest = max(counts)
    leaders = [side for side, count in enumerate(counts) if count == highest]
    if len(leaders) == 1:
        return _result("win", leaders[0])
    return _result("unresolved", reason="equal_pursuit_removals", tied_sides=leaders)


RULES = {
    "m.ambush_result": ambush_result,
    "m.collapse_end": collapse_end,
    "m.container_end": container_end,
    "m.container_victory": container_victory,
    "m.external_end": external_end,
    "m.presence_end": presence_end,
    "m.presence_points": tile_score,
    "m.presence_result": presence_result,
    "m.raid_result": raid_result,
    "m.rescue_result": rescue_result,
    "m.sabotage_score": sabotage_score,
    "m.tile_score": tile_score,
    "m.tile_score_end": tile_score_end,
}
