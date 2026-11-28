"""Central defence encounter. Random draws and measurements come from the caller."""
import json
from pathlib import Path

from .ambush import _distance, _unit_ids
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts, _d3
from .open338 import reserve_deploy


_MECHANICS = Path(__file__).resolve().parents[1] / "mechanics.json"
_AWARDS = next(row["parameters"] for row in json.loads(_MECHANICS.read_text())["mechanics"]
               if row["id"] == "m.holdout_rewards")


def crews(attacker_pool, chosen, defender_deck, attacker_d3, defender_d3):
    pool, selected, deck = map(_unit_ids, (attacker_pool, chosen, defender_deck))
    attack_count, defend_count = 6 + _d3(attacker_d3), 5 + _d3(defender_d3)
    if len(pool) < attack_count or len(deck) < defend_count:
        return {"unresolved": "short_starting_crew", "required": [attack_count, defend_count]}
    if len(selected) != attack_count or not set(selected) <= set(pool):
        raise ValueError("Choose the required number of distinct eligible attackers")
    return {"attackers": selected, "attacker_reserve": [u for u in pool if u not in selected],
            "defenders": deck[:defend_count], "home_side": "defender"}


def deploy(defender_centre_distances, attacker_edge_distances):
    defenders = [_distance(v) <= 6 for v in defender_centre_distances]
    attackers = [_distance(v) <= 2 for v in attacker_edge_distances]
    return {"legal": all(defenders) and all(attackers), "defenders_first": True}


def configuration(attacking_roster_values, defender_value, moderator_attacks=False):
    if not isinstance(attacking_roster_values, list) or not attacking_roster_values:
        raise ValueError("Supply one roster value per attacking side")
    _counts([defender_value, *attacking_roster_values])
    multiple = len(attacking_roster_values) >= 2
    exempt = multiple and sum(attacking_roster_values) >= 2 * defender_value
    return {"recycle_and_optional_wave": not exempt, "start_phase_wave_listed": True,
            "approximate_moderator_budget": defender_value if _flag(moderator_attacks) else None}


def recycle(unit, reserve, attacking_casualty, special_enabled):
    deck = _unit_ids(reserve)
    if not isinstance(unit, str) or not unit:
        raise ValueError("Supply the departing unit ID")
    applies = _flag(attacking_casualty) and _flag(special_enabled)
    if applies and unit in deck:
        raise ValueError("The removed board unit already occurs in reserve")
    return {"reserve": deck + ([unit] if applies else []), "replace_lasting_roll": applies,
            "fresh_on_return": applies, "clear_prior_conditions": applies}


def wave(window, special_enabled, reading=None, take_optional=True, randomized_reserve=None,
         count_die=None, placement_die=None, positions=None):
    """Declare the timing interpretation explicitly while both printed clauses apply."""
    if window not in ("final_phase_start", "round_end"):
        raise ValueError("Unknown wave window")
    special, elect = _flag(special_enabled), _flag(take_optional)
    if special and reading is None:
        return {"unresolved": "overlapping_arrival_instructions",
                "readings": ["phase_start_only", "round_end_only", "both"]}
    if reading not in (None, "phase_start_only", "round_end_only", "both"):
        raise ValueError("Unknown timing reading")
    if not special:
        due = window == "final_phase_start"
    elif window == "final_phase_start":
        due = reading in ("phase_start_only", "both")
    else:
        due = elect and reading in ("round_end_only", "both")
    if not due:
        return {"due": False}
    deck = _unit_ids(randomized_reserve)
    if deck and count_die is None:
        return {"request": "d6_arrivals"}
    count = d6(count_die) if deck else 0
    return {"due": True, **reserve_deploy(count=count, reserve_deck=deck, placement_die=placement_die,
                                          positions=positions)}


def result(round_number, window, attacker_present, defender_present, eligible_defenders):
    _counts([attacker_present, defender_present, eligible_defenders], sides=None)
    if type(round_number) is not int or round_number < 1 or eligible_defenders > defender_present:
        raise ValueError("Invalid round or defender count")
    if window not in ("round_start", "round_end"):
        raise ValueError("Unknown evaluation window")
    if round_number == 7 and window == "round_start":
        return {"victor": "defender" if eligible_defenders else "attacker", "verdict_due": True}
    if window == "round_end" and (not attacker_present or not defender_present):
        if round_number < 7 and defender_present:
            return {"ended": True, "unresolved": "defenders_present_before_round_seven"}
        if round_number >= 7:
            return {"ended": True, "use_prior_round_seven_verdict": True}
        return {"ended": True, "victor": "attacker"}
    return {"ended": False}


def rewards(holdout_round, attacker_dice, defender_dice):
    if type(holdout_round) is not int or holdout_round < 1:
        raise ValueError("Expected the round reached")
    band = next(row for row in reversed(_AWARDS["rows"]) if holdout_round >= row["min_round"])
    shapes = band["currency_dice"]
    cash = []
    for faces, (count,sides) in zip((attacker_dice,defender_dice),shapes):
        if not isinstance(faces,list) or len(faces) != count:
            raise ValueError("Wrong number of reward dice")
        validate = d6 if sides == 6 else _d3
        cash.append(_AWARDS["currency_multiplier"] * sum(validate(face) for face in faces))
    return {"standing_delta": list(band["standing_delta"]), "currency": cash}


def experience(participated, eligible_defender_at_seven, bonus_die=None):
    bonus = _flag(eligible_defender_at_seven)
    if bonus and bonus_die is None:
        return {"request": "d3_experience"}
    if not bonus and bonus_die is not None:
        raise ValueError("Only a qualifying defender receives a bonus roll")
    return {"experience": int(_flag(participated)) + (_d3(bonus_die) if bonus else 0)}


RULES = {"m.holdout_crews": crews, "m.holdout_deploy": deploy, "m.holdout_configuration": configuration,
         "m.holdout_recycle": recycle, "m.holdout_wave": wave, "m.holdout_result": result,
         "m.holdout_rewards": rewards, "m.holdout_experience": experience}
