"""Designated-commander encounter. Side-indexed outputs give the attacker first."""
from .ambush import _distance, _unit_ids
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts, _d3


def crews(eligible_attackers, chosen_attackers, commander, shuffled_other_defenders, attacker_d3, defender_d3):
    pool, picked, others = map(_unit_ids, (eligible_attackers, chosen_attackers, shuffled_other_defenders))
    if not isinstance(commander, str) or not commander or commander in others:
        raise ValueError("Supply the designated commander separately from the other defender cards")
    a, d = 5 + _d3(attacker_d3), 5 + _d3(defender_d3)
    if len(others) < d or len(pool) < a:
        return {"unresolved": "insufficient_eligible_cards", "required_attackers": a, "required_other_defenders": d}
    if len(picked) != a or not set(picked) <= set(pool):
        raise ValueError("Choose the required attackers from their eligible roster")
    return {"attacking_crew": picked, "defending_crew": [commander,*others[:d]],
            "defender_reserve": others[d:]}


def placement(stage, distance, nearest_enemy=None, die=None):
    gap = _distance(distance)
    if stage == "central_group":
        return {"legal": gap <= 12}
    if stage == "additional_defender":
        return {"legal": d6(die) >= 5 or gap <= 8}
    if stage == "attacker":
        return {"legal": gap <= 2 and _distance(nearest_enemy) >= 6}
    raise ValueError("Unknown placement stage")


def opening(round_number):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Supply a positive round")
    return {"priority_override": "attacker" if round_number == 1 else None,
            "defender_action_cap": 1 if round_number == 1 else None}


def arrivals(round_number, reading=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Supply a positive round")
    if round_number == 1:
        return {"count": 0}
    if reading is None:
        return {"unresolved": "arrival_side_differs_from_prepared_reserve", "count": 1}
    if reading not in ("named_arrival_side","prepared_reserve_side"):
        raise ValueError("Choose one reading for the reserve discrepancy")
    return {"count": 1, "side": "attacker" if reading == "named_arrival_side" else "defender",
            "draw": "random", "placement": "m.reserve_deploy"}


def ending(round_end, present, commander_incapacitated, commander_casualty):
    counts = _counts(present, sides=2)
    if not _flag(round_end) or 0 not in counts:
        return {"ended": False}
    return {"ended": True, "winner": "attacker" if (_flag(commander_incapacitated)
            or _flag(commander_casualty)) else "defender"}


def experience(participated, attacker_wounded_commander, is_uninjured_defending_commander, bonus_face=None):
    wound, command = _flag(attacker_wounded_commander), _flag(is_uninjured_defending_commander)
    if wound and command:
        raise ValueError("A unit cannot fulfill both opposing roles")
    bonus = wound or command
    if bonus and bonus_face is None:
        return {"request": "d3_experience"}
    return {"experience": int(_flag(participated))+(_d3(bonus_face) if bonus else 0)}


def standing(commander_incapacitated, commander_casualty, commander_on_board, failed_morale,
             attacker_face=None, defender_face=None):
    if len(failed_morale) != 2:
        raise ValueError("Supply one morale flag per side")
    casualty, down, present = map(_flag,(commander_casualty,commander_incapacitated,commander_on_board))
    if casualty and present:
        raise ValueError("A removed commander cannot still be present")
    attack = d6(attacker_face) if casualty else _d3(attacker_face) if down else 0
    defend = _d3(defender_face) if present else 0
    return {"standing_delta":[attack-int(_flag(failed_morale[0])), defend-int(_flag(failed_morale[1]))]}


def moderator(enabled, chooses_external_units):
    return {"attacking_crew_builder":"moderator" if _flag(enabled) else "attacker",
            "allow_external_unit_profiles":enabled and _flag(chooses_external_units)}


RULES={"m.leader_encounter_crews":crews,"m.leader_encounter_placement":placement,
       "m.leader_encounter_opening":opening,"m.leader_encounter_arrivals":arrivals,
       "m.leader_encounter_ending":ending,"m.leader_encounter_experience":experience,
       "m.leader_encounter_standing":standing,"m.leader_encounter_moderator":moderator}
