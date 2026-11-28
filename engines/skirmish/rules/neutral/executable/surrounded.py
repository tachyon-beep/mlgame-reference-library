"""Multiplayer pursuit encounter. Resolve board measurements before calling."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .scenarios import _counts, _d3


def setup(shuffled_crews, size_dice):
    if len(shuffled_crews) < 2 or len(shuffled_crews) != len(size_dice):
        raise ValueError("Supply one deck and D3 per player")
    decks = list(map(_unit_ids, shuffled_crews))
    sizes = list(map(_d3, size_dice))
    if any(len(deck) < size for deck, size in zip(decks, sizes)):
        return {"unresolved": "insufficient_eligible_crew", "required": sizes}
    return {"crews": [deck[:size] for deck, size in zip(decks, sizes)],
            "initial_pursuers": 3 * sum(sizes), "starting_controller": "priority_holder"}


def placement(stage, distance, nearest_existing=None):
    gap = _distance(distance)
    if stage == "crew":
        return {"legal": gap <= 12}
    if stage == "initial_pursuer":
        return {"legal": gap <= 6}
    if stage != "arriving_pursuer":
        raise ValueError("Unknown placement stage")
    return {"legal": gap <= 6 and (nearest_existing is None or _distance(nearest_existing) > 1)}


def schedule(seats_in_priority_order, activation_index):
    seats = _unit_ids(seats_in_priority_order)
    if len(seats) < 2:
        raise ValueError("Supply at least two seats")
    return {"controller": seats[_count(activation_index) % len(seats)], "phase": "final"}


def pursuit(engaged, can_charge):
    if _flag(engaged):
        return {"action": "contact_attack"}
    return {"action": "charge_participant" if _flag(can_charge) else "approach_nearest_participant"}


def reinforcements(face):
    return {"pursuers": _d3(face) + 3, "activate_this_phase": True}


def cards(values, defender=None):
    ratings = _counts(values)
    bonus = [int(v == min(ratings)) for v in ratings]
    if defender is None:
        return {"optional_random": bonus, "unresolved": "defender_role_unassigned"}
    if type(defender) is not int or not 0 <= defender < len(ratings):
        raise ValueError("Unknown defender")
    return {"optional_random": bonus, "chosen_max": [2 if i == defender else 0 for i in range(len(ratings))]}


def awards(participated, present_at_end, survivor_die=None):
    return {"experience": int(_flag(participated)) + (_d3(survivor_die) if _flag(present_at_end) else 0)}


def standing(remaining, die=None):
    return {"standing": _d3(die) if _count(remaining) else 0}


RULES = {"m.surrounded_setup": setup, "m.surrounded_placement": placement, "m.external_schedule": schedule,
         "m.external_pursuit": pursuit, "m.surrounded_arrivals": reinforcements, "m.surrounded_cards": cards,
         "m.surrounded_experience": awards, "m.surrounded_standing": standing}
