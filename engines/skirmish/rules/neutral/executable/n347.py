"""Two-side encounter with reactive bystanders. Distances and directions are board inputs."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _counts, _d3, _round_end
from .walled import card_allowance


def setup(*, crew_size_dice, shuffled_eligible, crew_values):
    if len(crew_size_dice) != 2 or len(shuffled_eligible) != 2:
        raise ValueError("supply a crew die and shuffled eligible deck per side")
    sizes = [_d3(die) + 4 for die in crew_size_dice]
    decks = [_unit_ids(deck) for deck in shuffled_eligible]
    hands = card_allowance(crew_values, "ranked_departures")
    if any(len(deck) < size for deck, size in zip(decks, sizes)):
        return {"unresolved": "insufficient_eligible_cards", "requested_sizes": sizes}
    return {"crews": [deck[:size] for deck, size in zip(decks, sizes)], "cards": hands,
            "board": "ordinary_setup"}


def deploy_unit(*, first_side, placed_sides, remaining, proposed_side, distances_to_placed):
    first = _side(first_side)
    sid = _side(proposed_side)
    left = _counts(remaining, sides=2)
    if len(distances_to_placed) != len(placed_sides):
        raise ValueError("supply one distance to every unit already deployed")
    previous = [_side(other) for other in placed_sides]
    next_side = 1 - previous[-1] if previous else first
    if not left[next_side]:
        next_side = 1 - next_side
    if not left[next_side]:
        return {"complete": True}
    legal_distance = all(_distance(d) >= 6 for d in distances_to_placed if d is not None)
    return {"permitted": sid == next_side and legal_distance, "next_side": next_side}


def deploy_bystander(*, population_die, already_placed, edge_distance, referee=False, first_placer=None):
    required = d6(population_die) + 6
    placed = _count(already_placed)
    if placed > required:
        raise ValueError("deployed bystanders exceed the population")
    if placed == required:
        return {"complete": True, "population": required}
    if _flag(referee):
        return {"permitted": True, "placer": "referee", "population": required}
    placer = None if first_placer is None else (_side(first_placer) + placed) % 2
    return {"permitted": _distance(edge_distance) >= 6, "placer": placer, "population": required}


def extra_side(*, referee, round_number, elects):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("rounds start at one")
    return {"introduce_optional_side": _flag(referee) and round_number == 3 and _flag(elects)}


PROFILE = {
    "t.movement_allowance": 5, "t.contact_accuracy": 5, "t.ranged_accuracy": 5,
    "t.strength": 3, "t.resistance": 3, "t.reserve_points": 1, "t.reflex": 4,
    "t.attack_count": 1, "t.command": 7, "t.composure": 8, "t.resolve": 9, "t.reasoning": 9,
}


def profile():
    return {"ratings": PROFILE.copy(), "ordinary_unit_activation": False}


def damage(*, reserve_before, reserve_loss):
    before, loss = _count(reserve_before), _count(reserve_loss)
    if not before:
        raise ValueError("an on-board bystander must have a positive reserve before damage")
    after = max(0, before - loss)
    return {"reserve_after": after, "removed": after == 0, "injury_dice": 0}


LIMITS = {"ranged_action": 12, "contact_action": 6, "area_marker_after_scatter": 6,
          "ranged_hit_on_unit_or_bystander": 6}


def triggers(*, action_resolved, bystanders):
    """Each ID maps to this action's measured event distances; multiple hits use the nearest."""
    eligible = []
    for uid, events in bystanders.items():
        if any(kind not in LIMITS for kind in events):
            raise ValueError("unknown triggering event")
        if any(distance is not None and _distance(distance) <= LIMITS[kind] for kind, distance in events.items()):
            eligible.append(uid)
    return {"reacting": eligible if _flag(action_resolved) else []}


def reaction(*, referee=False, die=None, chosen=None, candidate_distances=None):
    options = ("ranged_action", "hold", "panic")
    if _flag(referee):
        if chosen not in options:
            raise ValueError("select a listed reaction")
        result = chosen
    else:
        result = options[(d6(die) - 1) // 2]
    if result != "ranged_action":
        return {"reaction": result}
    distances = {} if candidate_distances is None else {
        uid: _distance(d) for uid, d in candidate_distances.items() if d is not None}
    shortest = min(distances.values(), default=None)
    nearest = [uid for uid, d in distances.items() if d == shortest]
    if len(nearest) != 1:
        return {"reaction": result, "nearest_candidates": nearest,
                "unresolved": "equal_nearest" if nearest else "no_measurable_target"}
    return {"reaction": result, "target": nearest[0], "ranged_actions": 1}


def drift(*, scatter_face, arrow_direction, chosen_direction=None, movement=5,
          terrain_contact_at=None, other_unit_boundary_at=None):
    if scatter_face not in ("hit", "arrow"):
        raise ValueError("supply hit or arrow")
    direction = chosen_direction if scatter_face == "hit" else arrow_direction
    if not isinstance(direction, str) or not direction:
        raise ValueError("supply the direction indicated or selected")
    limits = [_distance(movement)]
    limits.extend(_distance(value) for value in (terrain_contact_at, other_unit_boundary_at) if value is not None)
    return {"direction": direction, "inches": min(limits)}


def _harmed(population, removed, panicked):
    ids = set(_unit_ids(population))
    harmed = set(_unit_ids(removed)) | set(_unit_ids(panicked))
    if not ids or not harmed <= ids:
        raise ValueError("provide the original population and valid affected IDs")
    return len(ids), len(harmed)


def result(*, round_end, on_board, population, removed, panicked):
    if not _round_end(_flag(round_end), on_board):
        return {"status": "ongoing"}
    total, impaired = _harmed(population, removed, panicked)
    remaining = [i for i, count in enumerate(on_board) if count]
    if len(remaining) == 1 and 2 * impaired <= total:
        return {"status": "win", "winner": remaining[0]}
    return {"status": "draw", "winner": None}


def liability(*, balance, price_die, elects_to_pay, penalty_die=None):
    """One attributable removal. Chain the returned balance for additional removals."""
    balance = _count(balance)
    cost = _d3(price_die) * 10
    if _flag(elects_to_pay) and balance >= cost:
        return {"paid": cost, "balance": balance - cost, "standing_delta": 0}
    return {"paid": 0, "balance": balance, "standing_delta": -_d3(penalty_die)}


def experience(*, participated, victorious_side, population, removed, panicked):
    total, impaired = _harmed(population, removed, panicked)
    bonus = 0
    if _flag(victorious_side) and 2 * impaired <= total:
        bonus = 2 if impaired == 0 else 1
    return {"experience": (1 + bonus) if _flag(participated) else 0}


def standing(*, participated, only_side_present, population, removed, panicked, die=None):
    total, impaired = _harmed(population, removed, panicked)
    bonus = _d3(die) + 1 if _flag(only_side_present) and 2 * impaired <= total else 0
    return {"standing_delta": int(_flag(participated)) + bonus}


RULES = {
    "m.crowd_setup": setup, "m.crowd_deploy_unit": deploy_unit,
    "m.crowd_deploy_bystander": deploy_bystander, "m.crowd_extra_side": extra_side,
    "m.crowd_profile": profile, "m.crowd_damage": damage, "m.crowd_triggers": triggers, "m.crowd_reaction": reaction,
    "m.crowd_drift": drift, "m.crowd_result": result, "m.crowd_liability": liability,
    "m.crowd_experience": experience, "m.crowd_standing": standing,
}
