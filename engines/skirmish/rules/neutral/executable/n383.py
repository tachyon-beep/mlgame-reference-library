"""Two-side timed release encounter, pp383–384. Side 0 attacks and side 1 defends."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .n377 import roles
from .rounds import d6
from .scenarios import _counts
from .scenarios import _d3
from .walled import card_allowance


def setup(*, board, qualifying_sides, mode, crew_values, chooser=None, roll_pairs=None, chosen_role=None):
    if board not in ("walled", "open"):
        raise ValueError("Unknown board format")
    assigned = roles(qualifying_sides=qualifying_sides, mode=mode, chooser=chooser,
                     roll_pairs=roll_pairs, chosen_role=chosen_role)
    if "request" in assigned:
        return assigned
    return {**assigned, "board": "m.tile_place" if board=="walled" else "m.terrain_open_board",
            "deployment": "m.timed_release_deploy", "cards": card_allowance(crew_values, "ranked_departures")}


def crews(*, available_attackers, chosen_attackers, shuffled_defenders, attacker_d3, defender_d3):
    a = _d3(attacker_d3) + 7
    d = _d3(defender_d3) + 5
    pool, chosen, deck = map(_unit_ids,(available_attackers, chosen_attackers, shuffled_defenders))
    if len(pool)<a or len(deck)<d:
        return {"unresolved": "insufficient_eligible_crew", "required": [a,d]}
    if len(chosen)!=a or not set(chosen)<=set(pool):
        raise ValueError("Choose the required number of eligible attackers")
    return {"starting_crews": [list(chosen),deck[:d]], "defending_reserves": deck[d:],
            "arrival_rule": "m.quarter_search_reserves"}


def deployment(*, detainee_at_centre, defender_detainee_distances, attacker_nearest_edge_distances):
    centred = _flag(detainee_at_centre)
    defenders = [uid for uid,gap in defender_detainee_distances.items() if _distance(gap)>6]
    attackers = [uid for uid,gap in attacker_nearest_edge_distances.items() if _distance(gap)>2]
    return {"order": ["detainee","defending_crew","attacking_crew"], "illegal_defenders": defenders,
            "illegal_attackers": attackers, "legal": centred and not (defenders or attackers),
            "initial_clock":6}


def clock(*, counter, target_freed, nearest_upright_free_attacker=None, defender_sees_attacker=False,
          attacker_holds_and_can_use_device=False, nearest_upright_free_defender=None,
          defending_casualties_this_round=0, commander_removed_this_round=False,
          commander_removed_earlier=False, commander_scope=None, casualty_grouping=None):
    """Advance the still-running counter once in a final phase. Post-expiry tests use terminal_test."""
    if not 1<=_count(counter)<=6:
        raise ValueError("A running counter must be from one through six")
    if _flag(target_freed):
        return {"clock_ended": True}
    blocked = (nearest_upright_free_attacker is not None and _distance(nearest_upright_free_attacker)<=3
               or not _flag(defender_sees_attacker) or _flag(attacker_holds_and_can_use_device))
    if blocked:
        return {"paused_until_next_final_phase": True, "counter": counter}
    nearby = nearest_upright_free_defender is not None and _distance(nearest_upright_free_defender)<=3
    casualty = _count(defending_casualties_this_round)>0
    leader_now = _flag(commander_removed_this_round)
    earlier = _flag(commander_removed_earlier)
    if leader_now and (not casualty or earlier):
        raise ValueError("The newly removed commander must be in the current casualty count only")
    if commander_scope not in (None,"current_round","any_prior_round") or casualty_grouping not in (
            None,"separate_conditions","one_per_printed_bullet"):
        raise ValueError("Unknown reading of the joined casualty clauses")
    if earlier and commander_scope is None:
        return {"unresolved":"commander_loss_has_no_explicit_round_qualifier"}
    leader = leader_now or (earlier and commander_scope=="any_prior_round")
    if casualty and leader and casualty_grouping is None:
        return {"unresolved":"casualty_and_commander_share_a_printed_bullet",
                "separate_decrement":int(nearby)+2, "grouped_decrement":int(nearby)+1}
    decrement = int(nearby) + int(casualty or leader)
    if casualty and leader and casualty_grouping=="separate_conditions":
        decrement += 1
    after = max(0,counter-decrement)
    return {"counter": after, "decrement": decrement, "terminal_test_due": after==0}


def terminal_test(*, rounds_since_expiry, target_freed=False, phase_would_pause=False,
                  pause_reading=None, injury_dice=None):
    """Count elapsed rounds since the first test, including intervening rounds when relevant."""
    elapsed = _count(rounds_since_expiry)
    if _flag(target_freed):
        return {"test_due": False, "clock_ended": True}
    if elapsed > 0 and _flag(phase_would_pause):
        if pause_reading not in (None,"defer_repeat","repeat_even_if_paused"):
            raise ValueError("Choose how a pause interacts with the post-expiry repeat")
        if pause_reading is None:
            return {"unresolved":"pause_interaction_after_counter_expiry"}
        if pause_reading=="defer_repeat":
            return {"test_due": False, "clock_ended": False}
    count = elapsed+1
    if injury_dice is None:
        return {"request":"injury_dice","count":count}
    if len(injury_dice)!=count:
        raise ValueError("Supply one injury die plus one for each round since the first test")
    faces=[d6(face) for face in injury_dice]
    removed=any(face>2 for face in faces)
    return {"clock_removal":removed,"retest_next_final_phase":not removed,
            "next_pool_if_retested_next_round":None if removed else count+1}


def release(*, mode, held, attacking_actor, available_slots, distance_at_activation_start):
    if mode not in ("ordinary","roster_captive"):
        raise ValueError("Choose ordinary detainee or captured roster member")
    if not _flag(held):
        return {"permitted":False,"reason":"already_free"}
    if not (_flag(attacking_actor) and _count(available_slots)>=2 and _distance(distance_at_activation_start)<=1):
        return {"permitted":False,"targetable":False,"area_effects_apply":False,
                "participates":False,"slots_spent":0}
    captured=mode=="roster_captive"
    return {"permitted":True,"slots_spent":2,"clock_ended":True,"counts_as_unit":True,
            "targetable_by_defender":True,"ready":captured,"joins_attacking_crew":captured,
            "profile_or_items":"own_recorded_weapons" if captured else "attacking_line_member_profile",
            "automatic_final_phase_escape":not captured}


def flight(*, released, roster_captive, final_phase, dice=None, travel_before_edge=None,
           nearest_enemy_on_path=None, toward_nearest_edge=True, path_otherwise_legal=True):
    """The path measurement is the distance to the first edge contact along the chosen legal route."""
    if not (_flag(released) and not _flag(roster_captive) and _flag(final_phase)):
        return {"automatic_move":False}
    if dice is None:
        return {"request":"three_d6"}
    if len(dice)!=3:
        raise ValueError("Supply three movement dice")
    amount=sum(d6(face) for face in dice)
    clear=nearest_enemy_on_path is None or _distance(nearest_enemy_on_path)>=1
    if not (_flag(toward_nearest_edge) and _flag(path_otherwise_legal) and clear):
        return {"legal_path":False,"rolled_inches":amount}
    edge=None if travel_before_edge is None else _distance(travel_before_edge)
    leaves=edge is not None and edge<=amount
    return {"legal_path":True,"rolled_inches":amount,"moved_inches":edge if leaves else amount,
            "escaped":leaves,"ready":False}


def roster(*, mode, resolution, saved=None):
    if mode not in ("ordinary","roster_captive"):
        raise ValueError("Choose a detainee mode")
    if mode=="ordinary":
        return {"roster_effect":"none"}
    if resolution=="escaped":
        return {"roster_effect":"retain_member"}
    if resolution=="clock_removal":
        return {"roster_effect":"remove_member"}
    if resolution not in ("other_removal","still_held","freed_on_board"):
        raise ValueError("Unknown captive ending")
    if resolution=="still_held":
        return {"roster_effect":"remove_member"}
    if saved is None:
        return {"unresolved":"specify_whether_the_roster_member_was_saved"}
    return {"roster_effect":"retain_member" if _flag(saved) else "remove_member"}


def result(*, target_state, on_board, series_campaign=False, advantaged=None):
    """Counts cover actual units of each side; the initially held token does not participate."""
    counts=_counts(on_board,sides=2)
    if target_state=="clock_removal":
        return {"ended":True,"winner":1}
    if target_state=="escaped":
        return {"ended":True,"winner":0}
    if target_state=="other_removal":
        return {"ended":True,"winner":None}
    if target_state not in ("still_held","freed_on_board"):
        raise ValueError("Unknown objective state")
    if bool(counts[0])==bool(counts[1]):
        return {"ended":False} if any(counts) else {"unresolved":"no_sole_remaining_side"}
    if not _flag(series_campaign):
        return {"ended":True,"winner":None}
    if not isinstance(advantaged,list) or len(advantaged)!=2:
        return {"request":"two_current_affiliation_advantage_flags"}
    a,b=map(_flag,advantaged)
    return {"ended":True,"winner":int(b) if a!=b else None}


def resources(*, mode, side, saved, clock_removal, enemy_casualties, won, dice):
    if mode not in ("ordinary","early","late") or side not in ("attacker","defender"):
        raise ValueError("Unknown side or campaign phase")
    if _flag(saved) and _flag(clock_removal):
        raise ValueError("The same detainee cannot be both saved and removed by the clock")
    dice_required=0
    if mode!="late":
        if side=="attacker" and saved:
            dice_required=2
        elif side=="defender" and clock_removal:
            dice_required=1
    if len(dice)!=dice_required:
        raise ValueError("Supply the dice for this side's earned award")
    return {"currency":10*sum(d6(face) for face in dice),
            "rations":_count(enemy_casualties) if mode=="late" else 0,
            "salvage_rolls_offered":int(mode=="late" and _flag(won))}


def experience(*, participated, personally_freed_target):
    return {"experience":int(_flag(participated))+int(_flag(personally_freed_target))}


RULES={
    "m.timed_release_setup":setup, "m.timed_release_crews":crews, "m.timed_release_deploy":deployment,
    "m.timed_release_clock":clock, "m.timed_release_terminal":terminal_test, "m.timed_release_free":release,
    "m.timed_release_flight":flight, "m.timed_release_roster":roster, "m.timed_release_result":result,
    "m.timed_release_resources":resources, "m.timed_release_experience":experience,
}
