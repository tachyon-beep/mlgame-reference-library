"""Three-site board encounter. Side 0 attacks, side 1 defends. All distances are tabletop inches."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .n356 import setup as ordinary_setup
from .open338 import reserve_deploy
from .open339 import crews as choose_and_draw
from .rounds import d6
from .scenarios import _counts, _d3, _result, _round_end
from .walled import card_allowance


def setup(*, board, mode, chooser=None, roll_pairs=None, chosen_role=None, organizer_defends=False,
          use_suggested_roster=False):
    roles = ordinary_setup(board=board, mode=mode, chooser=chooser, roll_pairs=roll_pairs,
                           chosen_role=chosen_role)
    if "request" in roles:
        return roles
    organizer = _flag(organizer_defends)
    guide = _flag(use_suggested_roster)
    if guide and not organizer:
        raise ValueError("The roster option applies to an organizer-controlled defender")
    return {**roles, "defender_control": "organizer" if organizer else "participant",
            "optional_roster_guidance": "m.crowd_extra_side" if guide else None}


def crews(*, available_attackers, chosen_attackers, shuffled_defenders, defender_d3,
          additional_eligible_off_board_defenders=None):
    """Extra eligible defenders may be held out of initial deployment by another applicable rule.

    Such units must have been among the starting crew, already absent from the undealt reserve deck.
    """
    groups = choose_and_draw(available_attackers=available_attackers, chosen_attackers=chosen_attackers,
                             shuffled_defenders=shuffled_defenders, die=defender_d3)
    if "unresolved" in groups:
        return groups
    off_board = _unit_ids([] if additional_eligible_off_board_defenders is None
                          else additional_eligible_off_board_defenders)
    if not set(off_board) <= set(groups["defenders"]):
        raise ValueError("Only drawn members can be separately absent at initial deployment")
    return {**groups, "defender_reserve_members": shuffled_defenders[len(groups["defenders"]):] + off_board}


def cards(*, starting_crew_values):
    return card_allowance(starting_crew_values, "ranked_departures")


def arm(*, operation, marker_ids=None, deployment_area_distances=None, pair_distances=None,
        state=None, in_attacking_crew=False, base_contact=False, available_slots=0, campaign=False):
    if operation == "place":
        ids = _unit_ids(marker_ids)
        if len(ids) != 3 or set(deployment_area_distances) != set(ids):
            raise ValueError("Supply three site IDs and their distances from the attacking deployment area")
        expected = {frozenset((a,b)) for i,a in enumerate(ids) for b in ids[i+1:]}
        measured = {}
        for a,b,distance in pair_distances:
            pair = frozenset((a,b))
            if pair not in expected or pair in measured:
                raise ValueError("Measure each distinct pair once")
            measured[pair] = _distance(distance)
        if set(measured) != expected:
            raise ValueError("Supply all three pairwise gaps")
        legal = all(_distance(n) >= 16 for n in deployment_area_distances.values()) and min(measured.values()) >= 12
        return {"permitted": legal, "sites": {uid:"unarmed" for uid in ids} if legal else {}}
    if operation != "arm" or state not in ("unarmed", "armed", "disarmed", "triggered"):
        raise ValueError("Choose placement or arming and supply the site state")
    permitted = (_flag(in_attacking_crew) and _flag(base_contact) and _count(available_slots) >= 2
                 and state in ("unarmed", "disarmed"))
    if not permitted:
        return {"permitted": False, "state": state, "slots_spent": 0}
    return {"permitted": True, "state": "armed", "counter": 1, "slots_spent": 2,
            "campaign_experience": int(_flag(campaign))}


def _triggered():
    return {"state": "triggered", "single_use": True, "marker_remains_on_board": True,
            "profile": {"area_diameter_inches": 5, "strength": 6, "penetration": 0,
                        "damage": "D3", "displacement": True}}


def timer(*, state, counter=None, die=None):
    if state not in ("unarmed", "armed", "disarmed", "triggered"):
        raise ValueError("Unknown site state")
    if state != "armed":
        return {"test_required": False, "state": state}
    if _count(counter) < 1:
        raise ValueError("An armed counter starts at one")
    if die is None:
        return {"request": "attacker_d6"}
    total = d6(die) + counter
    if total >= 7:
        return {"total": total, **_triggered()}
    return {"total": total, "state": "armed", "counter": counter+1}


def disarm(*, state, defender, base_contact, available_slots, counter, reasoning=None, dice=None,
           modifier=0, campaign=False, experience_d3=None):
    if state not in ("unarmed", "armed", "disarmed", "triggered"):
        raise ValueError("Unknown site state")
    if not (_flag(defender) and _flag(base_contact) and _count(available_slots) >= 2 and state=="armed"):
        return {"permitted": False, "state": state, "slots_spent": 0}
    if _count(counter) < 1:
        raise ValueError("An armed counter starts at one")
    if dice is None or reasoning is None:
        return {"request": "reasoning_check"}
    passed = characteristic("t.reasoning", reasoning, dice, roll_modifier=modifier)["passed"]
    if passed:
        if _flag(campaign) and experience_d3 is None:
            return {"permitted": True, "slots_spent": 2, "state": "disarmed", "counter": 1,
                    "request": "experience_d3"}
        return {"permitted": True, "slots_spent": 2, "state": "disarmed", "counter": 1,
                "campaign_experience": _d3(experience_d3) if campaign else 0}
    if dice[0]==dice[1]:
        return {"permitted": True, "slots_spent": 2, **_triggered()}
    return {"permitted": True, "slots_spent": 2, "state": "armed", "counter": counter}


def terrain(*, industrial_activation_check, ordinary_threshold, die):
    active = _flag(industrial_activation_check)
    threshold = d6(ordinary_threshold)
    if active and threshold == 6:
        threshold = 3
    return {"threshold": threshold, "passed": d6(die) >= threshold}


def reserves(*, round_number, shuffled_reserve_deck, count_d3=None, placement_die=None, positions=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbers start at one")
    deck = _unit_ids(shuffled_reserve_deck)
    if round_number==1 or not deck:
        return reserve_deploy(count=0,reserve_deck=deck)
    if count_d3 is None:
        return {"request": "defender_arrival_d3"}
    return reserve_deploy(count=_d3(count_d3), reserve_deck=deck, placement_die=placement_die, positions=positions)


def ending(*, sites_triggered, round_end, on_board):
    count = _count(sites_triggered)
    if count > 3:
        raise ValueError("There are three distinct sites")
    present = _counts(on_board, sides=2)
    if count == 3:
        return _result("win", 0)
    if _round_end(_flag(round_end), present):
        return _result("win", 1)
    return _result("ongoing")


def income(*, defender_won, dice):
    if len(dice) != (2 if _flag(defender_won) else 0):
        raise ValueError("Only a victorious defender rolls two D6")
    return {"currency_by_side": [0, 10*sum(d6(face) for face in dice)]}


def experience(*, participated):
    return {"participation_experience": int(_flag(participated))}


def standing(*, sites_triggered, failed_side_morale, award_die):
    count = _count(sites_triggered)
    if count > 3 or len(failed_side_morale) != 2:
        raise ValueError("Supply a count of zero to three and both sides’ morale flags")
    a,d = [int(_flag(x)) for x in failed_side_morale]
    gains = [0,0]
    if count==3:
        gains[0]=_d3(award_die)
    else:
        gains[1]=d6(award_die) if count==0 else _d3(award_die)
    return {"standing_delta": [gains[0]-a,gains[1]-d]}


RULES = {
    "m.three_site_setup": setup, "m.three_site_crews": crews, "m.three_site_cards": cards,
    "m.scenario_arm_timer": arm, "m.scenario_raid_timer_check": timer, "m.scenario_disarm_timer": disarm,
    "m.three_site_terrain": terrain, "m.three_site_reserves": reserves, "m.three_site_result": ending,
    "m.three_site_income": income, "m.three_site_experience": experience, "m.three_site_standing": standing,
}
