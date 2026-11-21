"""Page 390. Side zero attacks. All movement inputs are board measurements."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .open338 import reserve_deploy
from .scenarios import _counts, _d3
from .walled import card_allowance


def setup(eligible_attackers, chosen, shuffled_defenders, defender_d3, crew_values):
    pool, attackers, deck = map(_unit_ids, (eligible_attackers, chosen, shuffled_defenders))
    required = 3 + _d3(defender_d3)
    if len(pool) < 10 or len(deck) < required:
        return {"unresolved": "insufficient_crew", "required": [10, required]}
    if len(attackers) != 10 or not set(attackers) <= set(pool):
        raise ValueError("Choose ten eligible attackers")
    return {"crews": [attackers, deck[:required]], "defender_reserve": deck[required:],
            "cards": card_allowance(crew_values, "ranked_departures")}


def retained():
    return {"count_as_casualty": True, "roll_lasting_injury": True, "on_board": True,
            "face_down": True, "can_act": False, "can_receive_readiness": False}


def drag(retained_casualty, allowance, move, accepted_start):
    if not _flag(retained_casualty) or _distance(move) > _distance(allowance):
        return {"legal": False}
    if accepted_start is None:
        return {"unresolved": "starting_proximity_unspecified"}
    return {"legal": _flag(accepted_start), "joint_movement": move if accepted_start else 0}


def score(attacker, contact, retained_casualty, resistance=None, face=None):
    if not all(map(_flag, (attacker, contact, retained_casualty))):
        return {"permitted": False}
    passed = characteristic("t.resistance", resistance, [face])["passed"]
    return {"points": 1, "casualty_stays": passed}


def reserves(round_number, shuffled, placement_die=None):
    if _count(round_number) < 1:
        raise ValueError("Round number starts at one")
    return reserve_deploy(count=int(round_number >= 2), reserve_deck=shuffled, placement_die=placement_die)


def result(stage, round_number, present, tokens, earlier_attacker_only=False):
    if stage not in ("round_start", "round_end") or not 1 <= _count(round_number) <= 9:
        raise ValueError("Supply a round boundary between one and nine")
    attacking, defending = _counts(present, sides=2)
    end = (stage == "round_end" and round_number == 9) or (
        stage == "round_start" and bool(attacking) != bool(defending))
    objective = _flag(earlier_attacker_only) or (stage == "round_end" and attacking > 0 and defending == 0)
    return {"ended": end, "attacker_only_round_end_seen": objective,
            "winner": (0 if _count(tokens) >= 5 or objective else 1) if end else None}


def experience(participated, attacker_generated_token):
    return {"experience": int(_flag(participated)) + int(_flag(attacker_generated_token))}


def resources(mode, casualties_inflicted, won):
    if mode not in ("ordinary", "early", "late"):
        raise ValueError("Unknown campaign mode")
    return {"rations": _count(casualties_inflicted) if mode == "late" else 0,
            "salvage_rolls_offered": int(mode == "late" and _flag(won))}


RULES = {"m.offering_setup": setup, "m.scenario_retain_casualty": retained,
         "m.scenario_drag_casualty": drag, "m.scenario_score_casualty": score,
         "m.offering_reserve": reserves, "m.offering_result": result,
         "m.offering_experience": experience, "m.offering_resources": resources}
