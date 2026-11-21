"""Four-area search encounter, pp376–377. Side 0 attacks, side 1 defends.

The board supplies equal area boundaries, deployment zones, base contact and
measured distances. Each objective has its own persistent state. Generic
container opening can replace it with another kind of object; p376 gives no
mission conversion for that case.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag, _side
from .checks import characteristic
from .impact import POSTURES, UPRIGHT_FREE
from .open338 import reserve_deploy
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance

OBJECTIVE_STATES = ("hidden", "revealed", "destroyed", "recovered", "converted")


def setup(*, board, area_ids, attacker_pool, chosen, shuffled_defenders, defender_d3, crew_values):
    layouts = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in layouts or len(_unit_ids(area_ids)) != 4:
        raise ValueError("Choose a board and four distinct equal-area IDs")
    pool, selected, deck = map(_unit_ids, (attacker_pool, chosen, shuffled_defenders))
    n_def = _d3(defender_d3) + 3
    if len(pool) < 10 or len(deck) < n_def:
        return {"unresolved": "short_starting_crew", "required": [10, n_def]}
    if len(selected) != 10 or not set(selected) <= set(pool):
        raise ValueError("Choose ten eligible attackers")
    return {"roles": "m.cross_ambush_roles", "board_and_deployment": layouts[board], "crews": [selected.copy(), deck[:n_def]],
            "defender_reserve": deck[n_def:], "objectives": {area: "hidden" for area in area_ids},
            "cards": card_allowance(crew_values, "ranked_departures")}


def declare(*, round_start, unit_posture, occupies_declared_area, closest_edge_inches, elects):
    if unit_posture not in POSTURES:
        raise ValueError("Supply the unit's on-board posture")
    eligible = (_flag(round_start) and unit_posture == UPRIGHT_FREE and _flag(occupies_declared_area)
                and _distance(closest_edge_inches) > 6)
    committed = _flag(elects) and eligible
    return {"eligible": eligible, "committed": committed, "remove_ready": committed, "cannot_activate_this_round": committed}


def search(*, area_state, priority_side, declared_units, standing_active_at_check, rolls_by_unit):
    """One final-phase resolution per area. Supply only rolls actually consumed.

    If several units of the first successful side find the same hidden object,
    the page doesn't independently select the finder. Return the eligible IDs.
    """
    first = _side(priority_side)
    if area_state not in OBJECTIVE_STATES or len(declared_units) != 2:
        raise ValueError("Supply an objective state and two lists of declared searchers")
    units = [_unit_ids(deck) for deck in declared_units]
    all_units = units[0] + units[1]
    _unit_ids(all_units)
    if set(standing_active_at_check) != set(all_units) or not set(rolls_by_unit) <= set(all_units):
        raise ValueError("Supply each searcher's current state and eligible dice")
    if area_state != "hidden":
        if rolls_by_unit:
            raise ValueError("No additional objective can be discovered in an already revealed area")
        return {"state": area_state, "found": False}
    for sid in (first, 1-first):
        eligible = [u for u in units[sid] if _flag(standing_active_at_check[u])]
        missing = [u for u in eligible if u not in rolls_by_unit]
        if missing:
            return {"request": "search_d6", "side": sid, "units": missing}
        successes = [u for u in eligible if d6(rolls_by_unit[u]) >= 5]
        if successes:
            return {"state": "revealed", "found": True, "side": sid, "finder_candidates": successes,
                    "placement": "next_to_finder", "unresolved_finder_tie": len(successes) > 1}
    return {"state": "hidden", "found": False}


def recover(*, state, defending_carrier, moved_to_own_zone, active, final_phase, elects):
    if state not in OBJECTIVE_STATES:
        raise ValueError("Supply the objective state")
    if state == "converted":
        return {"unresolved": "converted_objective"}
    carrier, zone, free, final, elect = map(_flag, (defending_carrier, moved_to_own_zone, active, final_phase, elects))
    recovered = state == "revealed" and carrier and zone and free and final and elect
    return {"state": "recovered" if recovered else state, "defender_points_added": 2 if recovered else 0}


def destroy(*, state, is_attacker, base_contact, action_slots, reasoning=None, dice=None, friendly_gaps=None):
    if state not in OBJECTIVE_STATES:
        raise ValueError("Supply the objective state")
    if state == "converted":
        return {"unresolved": "converted_objective"}
    permitted = _flag(is_attacker) and _flag(base_contact) and _count(action_slots) >= 2 and state == "revealed"
    if not permitted:
        if dice is not None:
            raise ValueError("No test without an eligible objective action")
        return {"state": state, "permitted": False, "attacker_points_added": 0}
    helpers = sum(_distance(gap) <= 2 for gap in (friendly_gaps or ()))
    total = characteristic("t.reasoning", reasoning, dice, roll_modifier=helpers)
    return {"state": "destroyed" if total["passed"] else state, "permitted": True, "slots_spent": 2,
            "check_total": total["total"], "attacker_points_added": int(total["passed"])}


def reserves(*, round_number, final_phase_end, shuffled_reserve, placement_die=None, positions=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Rounds start at one")
    count = int(_flag(final_phase_end) and round_number >= 2)
    return reserve_deploy(count=count, reserve_deck=shuffled_reserve, placement_die=placement_die, positions=positions)


def result(*, states, on_board, series_campaign, advantaged):
    if len(states) != 4 or any(state not in OBJECTIVE_STATES for state in states):
        raise ValueError("Supply the states of all four original objectives")
    bodies = _counts(on_board, sides=2)
    if len(advantaged) != 2:
        raise ValueError("Supply two current affiliation-advantage flags")
    a,b = map(_flag, advantaged)
    special = _flag(series_campaign)
    points = [states.count("destroyed"), 2 * states.count("recovered")]
    ended = states.count("destroyed") + states.count("recovered") == 4 or bool(bodies[0]) != bool(bodies[1])
    if not ended:
        if not any(bodies) or "converted" in states:
            return {"status": "unresolved", "points": points}
        return {"status": "ongoing", "points": points}
    if points[0] != points[1]:
        winner = int(points[1] > points[0])
    else:
        winner = int(b) if special and a!=b else None
    return {"status": "draw" if winner is None else "win", "points": points, "winner": winner}


def resources(*, phase, destroyed_by_attacker, recovered_by_defender, enemy_casualties, payment_faces):
    destroyed, recovered = _count(destroyed_by_attacker), _count(recovered_by_defender)
    if destroyed + recovered > 4 or phase not in ("ordinary", "early", "late"):
        raise ValueError("Validate objective totals and campaign phase")
    casualties = _counts(enemy_casualties, sides=2)
    if len(payment_faces) != 2:
        raise ValueError("Supply attacking D3 and defending D6 lists")
    expected = [0,0] if phase == "late" else [destroyed,recovered]
    if list(map(len,payment_faces)) != expected:
        raise ValueError("Roll once per payable objective per side")
    return {"currency": [10*sum(map(_d3,payment_faces[0])),10*sum(map(d6,payment_faces[1]))],
            "rations": casualties.copy() if phase == "late" else [0,0],
            "scenario_salvage_rolls": [destroyed,2*recovered] if phase == "late" else [0,0]}


def experience(*, participated, side, personally_completed, recovery_d3=None):
    played, sid, done = _flag(participated), _side(side), _flag(personally_completed)
    if done and not played:
        raise ValueError("Personal credit requires participation")
    needs_face = sid == 1 and done
    if (recovery_d3 is None) == needs_face:
        raise ValueError("Only a qualifying defending carrier rolls D3")
    return {"experience": int(played) + (_d3(recovery_d3) if needs_face else int(done))}


RULES = {
    "m.quarter_search_setup": setup, "m.quarter_search_declare": declare, "m.quarter_search_reveal": search,
    "m.quarter_search_recover": recover, "m.quarter_search_destroy": destroy, "m.quarter_search_reserves": reserves,
    "m.quarter_search_result": result, "m.quarter_search_resources": resources, "m.quarter_search_experience": experience,
}
