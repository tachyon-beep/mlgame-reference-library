"""The two open-board encounters with a defending patrol. Inputs use inches and resolved game events."""
from .ambush import _unit_ids
from .cachebattle import _distance, _flag
from .rounds import d6
from .scenarios import _counts, _d3


def objective_setup(campaign, selected_target, width, depth):
    if _flag(campaign) and selected_target not in ("specific_holding", "general_area"):
        raise ValueError("Select a campaign target before laying out the board")
    return {"target": selected_target if campaign else None,
            "meets_recommended_size": min(_distance(width), _distance(depth)) >= 2,
            "placement_order": ["defender_places_target", "m.terrain_open_board"],
            "recommended_location": "near_centre"}


def deploy(defender_positions_legal, attacker_edge_distances):
    if not isinstance(attacker_edge_distances, list):
        raise ValueError("Supply one measured edge distance per attacker")
    close = [_distance(gap) <= 2 for gap in attacker_edge_distances]
    return {"legal": _flag(defender_positions_legal) and all(close),
            "attackers_outside_band": [i for i, legal in enumerate(close) if not legal]}


def alarm_reserves(alarm_round, current_round, randomized_pool, die=None):
    pool = _unit_ids(randomized_pool)
    if type(current_round) is not int or current_round < 1:
        raise ValueError("Supply a positive round number")
    if alarm_round is not None and (type(alarm_round) is not int or alarm_round < 1):
        raise ValueError("Supply the alarm round or null before the alarm")
    due = bool(pool) and alarm_round is not None and current_round >= alarm_round
    if due and die is None:
        return {"request": "d6_arrivals"}
    if not due and die is not None:
        raise ValueError("No arrival roll is due")
    count = d6(die) if due else 0
    return {"arrivals": pool[:count], "remaining": pool[count:]}


def target(wounds_before, wounds_inflicted, campaign):
    _counts([wounds_before, wounds_inflicted], sides=2)
    if wounds_before >= 4:
        raise ValueError("The target has already been destroyed")
    if wounds_inflicted > 4 - wounds_before:
        raise ValueError("Supply actual wounds sustained before destruction, rather than raw damage")
    damage = wounds_inflicted
    destroyed = wounds_before + damage == 4
    return {"resistance": 6, "protection": 5, "ranged_hit_modifier": 2, "contact_auto_hit": True,
            "wounds": wounds_before + damage, "destroyed": destroyed,
            "experience": (damage + int(destroyed)) if _flag(campaign) else 0}


def _exit(unlocked, attacker, final_phase_start, edge_distance, elect):
    eligible = all([_flag(unlocked), _flag(attacker), _flag(final_phase_start), _distance(edge_distance) <= 1])
    left = _flag(elect) and eligible
    return {"eligible": eligible, "departed": left, "count_for_side_morale": left}


def sabotage_exit(destroyed, attacker, final_phase_start, edge_distance, elect):
    return _exit(destroyed, attacker, final_phase_start, edge_distance, elect)


def rescue_exit(original_detainees, freed, attacker, final_phase_start, edge_distance, elect,
                release_threshold=None):
    _counts([original_detainees, freed], sides=2)
    if not original_detainees or freed > original_detainees:
        raise ValueError("Invalid detainee count")
    if release_threshold not in (None, "first", "all"):
        raise ValueError("Use first or all for a partial release")
    eligible = _exit(True, attacker, final_phase_start, edge_distance, elect)
    if eligible["eligible"] and 0 < freed < original_detainees and release_threshold is None:
        return {"unresolved": "partial_release_unlocks_departure"}
    unlocked = freed == original_detainees or (freed > 0 and release_threshold == "first")
    return _exit(unlocked, attacker, final_phase_start, edge_distance, elect)


def destruction_income(destroyed, die):
    cash = 10 * d6(die)
    return {"currency": [cash, 0] if _flag(destroyed) else [0, cash]}


def destruction_experience(destroyed, participated, attacking_commander):
    return {"experience": int(_flag(participated)) + int(_flag(attacking_commander) and _flag(destroyed))}


def destruction_standing(destroyed, first_meeting, failed_morale):
    if len(first_meeting) != 2 or len(failed_morale) != 2:
        raise ValueError("Supply both sides in attacker, defender order")
    delta = [int(_flag(first)) - int(_flag(failed)) for first, failed in zip(first_meeting, failed_morale)]
    if _flag(destroyed):
        delta[0] += 3
        delta[1] -= 1
    return {"standing_delta": delta}


def rescue_setup(mode, held_ids, standalone_candidates=None, sampled_unit=None):
    held = _unit_ids(held_ids)
    if mode == "standalone":
        pool = _unit_ids(standalone_candidates)
        if not pool:
            raise ValueError("An eligible attacking unit is required")
        if sampled_unit is None:
            return {"request": "random_detainee", "pool": pool}
        if sampled_unit not in pool:
            raise ValueError("Sample a member of the attacking roster")
        held = [sampled_unit]
    elif mode != "campaign":
        raise ValueError("Unknown mode")
    return {"available": bool(held), "detainees": held, "targetable": False, "can_activate": False,
            "gain_readiness": False}


def assisted(attacker_free, distance, elect, campaign, die=None, experience_die=None):
    eligible = _flag(attacker_free) and _distance(distance) <= 1
    attempted = _flag(elect) and eligible
    if attempted and die is None:
        return {"request": "d6_release"}
    freed = attempted and d6(die) >= 3
    earn = freed and _flag(campaign)
    if earn and experience_die is None:
        return {"request": "d3_experience"}
    if (not attempted and die is not None) or (not earn and experience_die is not None):
        raise ValueError("Extra die not used by this action")
    return {"freed": freed, "slots_spent": int(attempted), "rescuer_experience": _d3(experience_die) if earn else 0}


def self_release(strength, dice):
    if type(strength) is not int or strength < 1 or not isinstance(dice,list) or len(dice)!=2:
        raise ValueError("Supply strength and two D6 faces for the nominated detainee")
    total = strength + sum(d6(d) for d in dice)
    return {"total": total, "freed": total >= 13, "minor_injuries": int(total <= 6)}


def restore(released, stage):
    if stage not in ("release", "following_priority"):
        raise ValueError("Supply release or following_priority")
    freed = _flag(released)
    return {"equipment_returned": freed and stage == "release",
            "grant_ready": freed and stage == "following_priority"}


def rescue_experience(participated, this_detainee_extracted, attacking_commander, detained, freed_and_extracted):
    _counts([detained, freed_and_extracted], sides=2)
    if detained < 1 or freed_and_extracted > detained:
        raise ValueError("Invalid group counts")
    if _flag(this_detainee_extracted) and not freed_and_extracted:
        raise ValueError("An extracted detainee must count toward the group total")
    return {"experience": int(_flag(participated)) + int(this_detainee_extracted)
            + int(_flag(attacking_commander) and freed_and_extracted == detained)}


def rescue_standing(freed_count, failed_morale):
    if type(freed_count) is not int or freed_count < 0 or len(failed_morale) != 2:
        raise ValueError("Supply number released and both sides' morale flags")
    return {"standing_delta": [2 * freed_count - int(_flag(failed_morale[0])),
                               -freed_count - int(_flag(failed_morale[1]))]}


RULES = {"m.sabotage_setup": objective_setup, "m.open_patrol_deploy": deploy,
         "m.alarm_reserves": alarm_reserves, "m.sabotage_target": target,
         "m.sabotage_escape": sabotage_exit, "m.rescue_escape": rescue_exit,
         "m.sabotage_income": destruction_income, "m.sabotage_experience": destruction_experience,
         "m.sabotage_standing": destruction_standing, "m.rescue_setup": rescue_setup,
         "m.rescue_assisted": assisted, "m.rescue_self": self_release, "m.rescue_return": restore,
         "m.rescue_experience": rescue_experience, "m.rescue_standing": rescue_standing}
