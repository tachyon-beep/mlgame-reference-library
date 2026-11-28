"""Parameters and campaign awards for the two points-based walled encounters."""
from .checks import _records
from .rounds import d6
from .scenarios import _counts, _d3


def board_setup(tile_count):
    if type(tile_count) is not int or tile_count not in (4, 6):
        raise ValueError("Choose a four-tile or six-tile board")
    return {"tiles": tile_count, "chosen_units_per_side": {4: 6, 6: 10}[tile_count],
            "board_rule": "m.tile_place", "crew_rule": "m.crew_choose", "deployment_rule": "m.tile_deploy"}


CARD_HANDS = next(row["parameters"] for row in _records() if row["id"] == "m.tile_ranked_cards")


def card_allowance(crew_values, scenario, chosen_decks=None):
    """Deck labels in chosen_decks are drawn from each side’s already eligible pool."""
    a, b = _counts(crew_values, sides=2)
    if scenario == "raider":
        scenario = "variable_objective"
    if not any(scenario in names for names in CARD_HANDS.values()):
        raise ValueError("Unknown encounter")
    asymmetric = scenario in CARD_HANDS["asymmetric"]
    pool = "general" if scenario in CARD_HANDS["general_chosen"] else "eligible"
    chosen = [2, 0 if asymmetric else 2]
    if chosen_decks is not None:
        if not isinstance(chosen_decks, list) or len(chosen_decks) != 2:
            raise ValueError("Supply the two sides’ chosen card decks")
        for limit, decks in zip(chosen, chosen_decks):
            if not isinstance(decks, list) or not all(isinstance(d, str) and d for d in decks):
                raise ValueError("Supply deck labels for the chosen cards")
            if len(decks) > limit or (pool == "general" and any(d != "general" for d in decks)):
                raise ValueError("Card selection outside encounter allowance")
    return {"chosen": chosen, "chosen_pool": pool,
            "mandatory_random": [0, 2 if asymmetric else 0],
            "optional_random_max": [max(0, b-a)//100, max(0, a-b)//100]}


def income(points, scenario, dice):
    a, b = _counts(points, sides=2)
    if scenario not in ("ranked_departures", "central_ambush", "raider"):
        raise ValueError("Unknown encounter")
    if not isinstance(dice, list) or len(dice) != 2:
        raise ValueError("Supply each side's dice in score order")
    awards = []
    for own, other, faces in zip((a,b), (b,a), dice):
        win = own > other
        ranked = scenario == "ranked_departures"
        number = 2 if win and ranked else 1
        if not isinstance(faces, list) or len(faces) != number:
            raise ValueError(f"This payment needs {number} dice")
        face = d6 if win or (ranked and own == other) else _d3
        awards.append(sum(face(value) for value in faces) * (5 if own < other else 10))
    return {"currency": awards}


def experience(own_points, opposing_points, participated, commander):
    _counts([own_points, opposing_points], sides=2)
    if type(participated) is not bool or type(commander) is not bool:
        raise ValueError("Participation and rank flags must be boolean")
    return {"experience": int(participated) + int(commander and own_points > opposing_points)}


def standing(own_points, opposing_points, first_meeting, failed_side_morale):
    _counts([own_points, opposing_points], sides=2)
    if type(first_meeting) is not bool or type(failed_side_morale) is not bool:
        raise ValueError("Meeting and morale flags must be boolean")
    return {"standing_delta": 2 * (own_points > opposing_points) + first_meeting - failed_side_morale}


RULES = {"m.tile_ranked_setup": board_setup, "m.tile_ranked_cards": card_allowance,
         "m.tile_ranked_income": income, "m.tile_ranked_experience": experience,
         "m.tile_ranked_standing": standing}
