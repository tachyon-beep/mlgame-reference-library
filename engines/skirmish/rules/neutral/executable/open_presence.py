"""Open-board points, board presence and post-battle awards on page 337."""
from .rounds import d6
from .scenarios import _counts, _d3, presence_result
from .walled import card_allowance, standing


def setup(crew_values):
    hand = card_allowance(crew_values, "ranked_departures")
    return {"chosen_units_per_side": 10, "board": "m.terrain_open_board",
            "deployment": "m.deploy_halves", **hand}


def _ranks(points, on_board):
    a, b = _counts(points, sides=2)
    result = presence_result(on_board=on_board)
    if result["status"] == "ongoing":
        raise ValueError("Resolve awards after battle end")
    leader = None if a == b else int(b > a)
    return leader, result["winner"]


def income(points, on_board, faces=None):
    leader, winner = _ranks(points, on_board)
    if leader != winner:
        return {"unresolved": "points_and_board_outcome_differ", "point_leader": leader, "board_winner": winner}
    if faces is None:
        sides = [6, 6] if winner is None else [6 if side == winner else 3 for side in range(2)]
        return {"die_sides": sides}
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("Supply one payment die per side")
    if winner is None:
        return {"currency": [5 * d6(face) for face in faces]}
    return {"currency": [10*d6(face) if side == winner else 5*_d3(face) for side, face in enumerate(faces)]}


def experience(points, on_board, side, commander, participated):
    if type(side) is not int or side not in (0, 1) or any(type(flag) is not bool for flag in (commander, participated)):
        raise ValueError("Supply side 0 or 1 and boolean rank and participation flags")
    leader, winner = _ranks(points, on_board)
    base = int(participated)
    if commander and side == leader and winner is None:
        return {"known_experience": base, "unresolved": "draw_criterion", "possible_command_bonus": 1}
    return {"experience": base + int(commander and side == leader)}


RULES = {"m.presence_setup": setup, "m.presence_income": income,
         "m.presence_experience": experience, "m.presence_standing": standing}
