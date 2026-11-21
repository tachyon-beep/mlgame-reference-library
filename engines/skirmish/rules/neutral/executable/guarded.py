"""Five preassigned objectives. Side 0 attacks, side 1 defends."""
from .rounds import d6
from .scenarios import _counts, _round_end


def setup(defender_die):
    return {"tiles": 6, "chosen_attackers": 10, "random_defenders": d6(defender_die) + 3,
            "deployment": "m.tile_deploy", "cards": "guarded_supplies", "roles": "m.cross_ambush_roles"}


def place(contents, in_defender_zone, nearest_edge_inches):
    from math import isfinite
    if sorted(contents) != ["empty", "hazard", "supply", "supply", "supply"]:
        raise ValueError("Assign the five specified contents")
    if len(in_defender_zone) != 5 or len(nearest_edge_inches) != 5:
        raise ValueError("Supply each position in container order")
    if any(type(x) is not bool for x in in_defender_zone):
        raise ValueError("Each zone flag must be boolean")
    if any(type(x) not in (int, float) or not isfinite(x) or x < 0 for x in nearest_edge_inches):
        raise ValueError("Provide nonnegative finite distances")
    return {"legal": all(in_defender_zone) and min(nearest_edge_inches) >= 4,
            "public_contents": [None] * 5}


def reveal(attacker, contents):
    if type(attacker) is not bool or contents not in ("empty", "hazard", "supply"):
        raise ValueError("Supply an acting-side flag and a valid secret content")
    if not attacker:
        return {"opened": False}
    return {"opened": True, "revealed": contents, "trigger_hazard": contents == "hazard",
            "remove_container": contents == "hazard"}


def outcome(round_end, on_board, opened_supplies, unopened, voluntary_exit=None):
    _counts(on_board, sides=2)
    _counts([opened_supplies, unopened], sides=2)
    if opened_supplies > 3 or opened_supplies + unopened > 5:
        raise ValueError("Inconsistent counts for the five containers")
    if voluntary_exit is not None:
        if type(voluntary_exit) is not int or voluntary_exit not in (0, 1):
            raise ValueError("Identify the departing side by index")
        return {"status": "win", "winner": 1-voluntary_exit,
                "safe_remaining_rewards": voluntary_exit == 1}
    if not _round_end(round_end, on_board):
        return {"status": "ongoing"}
    return {"status": "win", "winner": 0 if opened_supplies > unopened else 1,
            "safe_remaining_rewards": False}


def income(opened_supplies, unopened_supplies, attacker_dice, defender_dice, defender_voluntary_exit=False):
    _counts([opened_supplies, unopened_supplies], sides=2)
    if opened_supplies + unopened_supplies > 3 or type(defender_voluntary_exit) is not bool:
        raise ValueError("Check supply counts and withdrawal flag")
    attacker_count = opened_supplies + (unopened_supplies if defender_voluntary_exit else 0)
    defender_count = 0 if defender_voluntary_exit else unopened_supplies
    if len(attacker_dice) != attacker_count or len(defender_dice) != 2 * defender_count:
        raise ValueError("Supply one D6 per attacker award and two per defender award")
    return {"currency": [10*sum(map(d6, attacker_dice)), 10*sum(map(d6, defender_dice))]}


def experience(participated, attacking_commander, opened_supplies):
    if type(participated) is not bool or type(attacking_commander) is not bool:
        raise ValueError("Participation and command flags must be boolean")
    if type(opened_supplies) is not int or not 0 <= opened_supplies <= 3:
        raise ValueError("Expected zero to three opened supply containers")
    return {"experience": int(participated) + int(attacking_commander and opened_supplies >= 2)}


def standing(opened_supplies, opened_hazard, first_meeting, failed_morale):
    if type(opened_supplies) is not int or not 0 <= opened_supplies <= 3 or type(opened_hazard) is not bool:
        raise ValueError("Check opened supply count and hazard flag")
    for flags in (first_meeting, failed_morale):
        if len(flags) != 2 or any(type(x) is not bool for x in flags):
            raise ValueError("Supply one boolean for each side")
    return {"delta": [first_meeting[0] - failed_morale[0] + opened_supplies - opened_hazard,
                      first_meeting[1] - failed_morale[1] - opened_supplies]}


RULES = {"m.guarded_setup": setup, "m.guarded_place": place, "m.container_fixed": reveal,
         "m.guarded_result": outcome, "m.guarded_income": income, "m.guarded_experience": experience,
         "m.guarded_standing": standing}
