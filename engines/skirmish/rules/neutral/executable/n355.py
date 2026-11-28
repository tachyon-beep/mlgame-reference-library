"""Protected-unit encounter, p355. Side-indexed data puts the attacker first.

Extraction uses the history of reaching the required edge. Crew values are
inputs because p355 assigns no separate value to the additional protected unit.
Campaign reward functions take the actual outcome and casualty attribution.
"""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .open338 import reserve_deploy
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


def setup(*, board_format, crew_values):
    formats = {"tile": ("m.tile_place", "m.tile_deploy"), "open": ("m.terrain_open_board", "m.deploy_halves")}
    if board_format not in formats:
        raise ValueError("Choose the board format")
    board, deployment = formats[board_format]
    return {"roles": "m.cross_ambush_roles", "board": board, "deployment": deployment,
            "cards": card_allowance(crew_values, "protected_unit")}


def crews(*, attacker_pool, chosen_attackers, shuffled_defenders, size_d3, protected_id):
    available, selected, deck = map(_unit_ids, (attacker_pool, chosen_attackers, shuffled_defenders))
    _unit_ids([protected_id])
    if protected_id in available or protected_id in deck:
        raise ValueError("Use a distinct ID for the additional unit")
    if len(size_d3) != 2:
        raise ValueError("Supply each side's size roll")
    attackers, defenders = 5 + _d3(size_d3[0]), 7 + _d3(size_d3[1])
    if len(available) < attackers or len(deck) < defenders:
        return {"unresolved": "short_starting_crew", "required_before_addition": [attackers, defenders]}
    if len(selected) != attackers or not set(selected) <= set(available):
        raise ValueError("Choose the required number of eligible attackers")
    return {"attackers": selected.copy(), "defenders": [*deck[:defenders], protected_id],
            "attacker_reserve": [unit for unit in available if unit not in selected]}


def profile():
    return {"ratings": {"t.movement_allowance": 4, "t.contact_accuracy": 5, "t.ranged_accuracy": 4,
                        "t.strength": 3, "t.resistance": 3, "t.reserve_points": 2, "t.reflex": 4,
                        "t.attack_count": 1, "t.command": 7, "t.composure": 6, "t.resolve": 7, "t.reasoning": 7},
            "armour_target": 5, "field": "m.field_displace",
            "ranged_item": {"short_inches": 8, "long_inches": 12, "short_modifier": 1, "long_modifier": 0,
                            "strength": 3, "penetration": 0, "damage": 1, "supply_target": 2,
                            "automatic_reload": True, "contact_attack_limit": 1, "contact_accuracy_modifier": 0}}


def extraction(*, reached_required_edge, final_phase, prior_failures, die=None):
    """Call once per final phase while the protected unit remains in play."""
    reached, final = _flag(reached_required_edge), _flag(final_phase)
    previous = _count(prior_failures)
    if previous and not reached:
        raise ValueError("A failed extraction requires an earlier arrival at the edge")
    if not (reached and final):
        if die is not None:
            raise ValueError("Roll only during a qualifying final phase")
        return {"eligible": False, "extracted": False, "failures": previous}
    if die is None:
        return {"request": "extraction_d6", "modifier": previous}
    success = d6(die) + previous >= 5
    return {"eligible": True, "extracted": success, "failures": previous + int(not success)}


def reserves(*, round_number, end_of_final_phase, reserve_deck, placement_die=None, positions=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbering begins at one")
    count = int(_flag(end_of_final_phase) and round_number >= 2)
    return reserve_deploy(count=count, reserve_deck=reserve_deck, placement_die=placement_die,
                          positions=positions)


def moderator(*, player_count, opposition):
    if _count(player_count) < 1 or opposition not in ("ordinary", "organised_team", "elite_guard"):
        raise ValueError("Supply at least one participant and a listed configuration")
    return {"protected_controller": "defender" if opposition == "ordinary" else "moderator",
            "moderator_roster": None if opposition == "ordinary" else opposition}


def result(*, extracted, protected_casualty, defender_withdrew_and_fled, round_end, on_board):
    success, lost, withdrew, final = map(_flag, (extracted, protected_casualty, defender_withdrew_and_fled, round_end))
    present = _counts(on_board, sides=2)
    if success and (lost or withdrew):
        raise ValueError("Supply a single resolved terminal event")
    if success:
        return {"status": "win", "winner": "defender"}
    if lost or withdrew or (final and 0 in present):
        return {"status": "win", "winner": "attacker"}
    return {"status": "ongoing", "winner": None}


def _reward_side(objective_outcome):
    if objective_outcome not in ("extracted", "removed_by_attacker", "removed_by_other", "neither"):
        raise ValueError("Supply extraction or the actual cause of removal")
    return {"extracted": 1, "removed_by_attacker": 0}.get(objective_outcome)


def income(*, objective_outcome, die=None):
    side = _reward_side(objective_outcome)
    awards = [0, 0]
    if side is not None:
        awards[side] = 10 * d6(die)
    elif die is not None:
        raise ValueError("No side qualifies for an income roll")
    return {"currency": awards}


def experience(*, participated, caused_protected_casualty, bonus_d3=None):
    played, credited = _flag(participated), _flag(caused_protected_casualty)
    if credited and not played:
        raise ValueError("The credited unit must have participated")
    if not credited and bonus_d3 is not None:
        raise ValueError("Only a unit responsible for the removal rolls")
    return {"experience": int(played) + (_d3(bonus_d3) if credited else 0)}


def standing(*, objective_outcome, failed_side_morale, reward_d3=None):
    side = _reward_side(objective_outcome)
    if len(failed_side_morale) != 2:
        raise ValueError("Supply morale results for both sides")
    adjustments = [-int(_flag(failed)) for failed in failed_side_morale]
    if side is not None:
        adjustments[side] += _d3(reward_d3)
    elif reward_d3 is not None:
        raise ValueError("No side qualifies for an objective bonus")
    return {"standing_change": adjustments}


RULES = {
    "m.protected_setup": setup, "m.protected_crews": crews, "m.protected_profile": profile,
    "m.protected_extract": extraction, "m.protected_reserves": reserves, "m.protected_moderator": moderator,
    "m.protected_result": result, "m.protected_income": income, "m.protected_experience": experience,
    "m.protected_standing": standing,
}
