"""Two multiplayer encounters. Participant indices are stable across all score arrays."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3


def scout_setup(*, eligible_units, chosen, rank, reserve_rating):
    ids = _unit_ids(eligible_units)
    allowed = chosen in ids and rank not in ("commander", "deputy") and _count(reserve_rating) <= 1
    if not allowed:
        return {"permitted": False}
    return {"permitted": True, "starting_crew": [chosen], "reserves": [uid for uid in ids if uid != chosen],
            "deployed_before_round_one": False}


def scout_entry(*, side, turn_side, first_turn, any_base_contact, seen_by_enemy, immediate_action=None):
    allowed = (_flag(first_turn) and side == turn_side and not _flag(any_base_contact) and not _flag(seen_by_enemy))
    if not allowed:
        return {"permitted": False}
    if immediate_action not in (None, "repeatable", "once"):
        return {"permitted": False, "reason": "immediate_action_type"}
    return {"permitted": True, "ready_on_placement": True, "activates_now": immediate_action is not None,
            "action_slots_used_now": int(immediate_action is not None)}


def scout_reserve(*, round_number, final_phase_end, shuffled_reserves, friendly_on_board,
                  legal_locations_exist, nearest_friend=None, seen_by_enemy=None, placement_die=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("rounds start at one")
    deck = _unit_ids(shuffled_reserves)
    if round_number < 2 or not _flag(final_phase_end) or not deck:
        return {"arrives": False, "reserve_deck": deck.copy()}
    unit = deck[0]
    if not _count(friendly_on_board) or not _flag(legal_locations_exist):
        return {"arrives": False, "drawn_unit": unit, "unresolved": "undeployed_reserve_deck_disposition"}
    placer = "owner" if d6(placement_die) >= 3 else "opponent"
    permitted = nearest_friend is not None and _distance(nearest_friend) <= 2 and not _flag(seen_by_enemy)
    return {"arrives": permitted, "drawn_unit": unit, "placer": placer,
            "reserve_deck": deck[1:] if permitted else deck.copy()}


def scout_cards(*, crew_values):
    values = _counts(crew_values)
    return {"may_choose": [2]*len(values), "optional_random": [int(value == min(values)) for value in values]}


def _tiebreak(primary, secondary):
    lead = max(primary)
    tied = [i for i, value in enumerate(primary) if value == lead]
    if len(tied) == 1:
        return {"winner": tied[0]}
    high = max(secondary[i] for i in tied)
    leaders = [i for i in tied if secondary[i] == high]
    if len(leaders) == 1:
        return {"winner": leaders[0]}
    return {"winner": None, "unresolved": "tied_after_secondary_comparison", "tied": leaders}


def scout_end(*, round_number, round_end, on_board, affected_enemies):
    present = _counts(on_board)
    if len(affected_enemies) != len(present) or type(round_number) is not int or not 1 <= round_number <= 10:
        raise ValueError("supply a valid round and one casualty tally per side")
    if not _flag(round_end) or (round_number < 10 and sum(n > 0 for n in present) != 1):
        return {"ended": False}
    # ID lists can include the same enemy first incapacitated and later removed.
    counts = []
    for ids in affected_enemies:
        if not isinstance(ids, list) or any(not isinstance(i,str) or not i for i in ids):
            raise ValueError("supply affected enemy unit IDs")
        counts.append(len(set(ids)))
    return {"ended": True, **_tiebreak(present, counts)}


def shuttle_setup(*, eligible, chosen, board, crew_values, opposing_benchmarks=None):
    values = _counts(crew_values)
    if board not in ("walled", "open") or len(eligible) != len(values) or len(chosen) != len(values):
        raise ValueError("supply a supported board and one crew per side")
    for candidates, picked in zip(eligible, chosen):
        avail = set(_unit_ids(candidates))
        if len(avail) < 10:
            return {"unresolved": "undersized_eligible_crew"}
        if len(_unit_ids(picked)) != 10 or not set(picked) <= avail:
            raise ValueError("choose exactly ten eligible units")
    output = {"deployment": "m.tile_deploy" if board == "walled" else "m.deploy_halves",
              "chosen_cards_per_side": 2}
    if len(values) == 2:
        benchmarks = values[::-1]
    elif len(set(values)) == 1:
        benchmarks = values
    elif opposing_benchmarks is None:
        return {**output, "unresolved": "which_opposing_crew_values"}
    else:
        benchmarks = _counts(opposing_benchmarks, sides=len(values))
        if any(v not in values[:i]+values[i+1:] for i,v in enumerate(benchmarks)):
            raise ValueError("each benchmark must be another starting crew's value")
    return {**output, "optional_random": [max(0, opp-own)//100 for own,opp in zip(values,benchmarks)]}


def round_effects(*, round_number, resolve, dice, unstable_before, bonus_die=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("supply a positive round")
    failed = not characteristic("t.resolve", resolve, dice)["passed"]
    unstable = _flag(unstable_before) or failed
    bonus = None
    if round_number >= 4 and unstable:
        fields = [("t.strength",2),("t.movement_allowance",2),("t.attack_count",1),
                  ("t.reflex",1),("t.resistance",2),("t.attack_count",3)]
        field,amount = fields[d6(bonus_die)-1]
        bonus = {"rating":field,"improvement":amount,"duration":"this_round"}
    return {"unstable": unstable, "round_bonus": bonus, "removal_burst_enabled": round_number >= 7}


def burst(*, round_number, becomes_casualty, touched, already_occupied=None):
    if round_number < 7 or not _flag(becomes_casualty):
        return {"place_marker":False,"new_hosts":[]}
    ids = _unit_ids(touched)
    occupied = set(_unit_ids(already_occupied or []))
    return {"place_marker":True,"diameter_in":5,"before_unit_removed":True,
            "new_hosts":[i for i in ids if i not in occupied],
            "already_occupied_unresolved":[i for i in ids if i in occupied],"host_transfer_allowed":False}


def fixed_host_exit(*, trigger, incapacitated_or_removed, die=None):
    if trigger not in ("contact_item","finishing_action","ranged","final_phase","battle_end"):
        raise ValueError("unknown event")
    if trigger == "battle_end":
        return {"transfers":False,"effect_ends":True,"exorcised":False}
    removed = (trigger in ("contact_item","finishing_action") and _flag(incapacitated_or_removed) and d6(die)>=5)
    return {"transfers":False,"effect_ends":removed,"exorcised":removed}


def arrive(*, round_number, final_phase, already_arrived, die=None, direction=None, contacts_impassable=False):
    if round_number < 3 or not _flag(final_phase) or _flag(already_arrived):
        return {"test":False}
    if d6(die) < 5:
        return {"test":True,"arrives":False}
    if not isinstance(direction,str) or not direction:
        raise ValueError("supply the direction die indication")
    return {"test":True,"arrives":True,"origin":"board_centre","distance_in":12,"direction":direction,
            "adjust_clear_of_impassable":_flag(contacts_impassable)}


def transfer(*, operation, aboard, already_changed_this_round, base_contact, at_move_end=False,
             at_round_start=False, arrived=True):
    if operation not in ("embark","disembark"):
        raise ValueError("select embark or disembark")
    aboard = _flag(aboard)
    legal = (_flag(arrived) and not _flag(already_changed_this_round) and _flag(base_contact))
    if operation == "embark":
        legal = legal and not aboard and _flag(at_move_end)
    else:
        legal = legal and aboard and _flag(at_round_start)
    return {"permitted":legal,"aboard_after":(operation=="embark") if legal else aboard}


def control(*, final_phase, embarked_counts, roll_sets=None):
    counts = _counts(embarked_counts)
    sides = [i for i,n in enumerate(counts) if n]
    if not _flag(final_phase) or not sides:
        return {"controller":None}
    if len(sides)==1:
        return {"controller":sides[0]}
    scores = {}
    roll_sets = [] if roll_sets is None else roll_sets
    for faces in roll_sets:
        if len(faces)!=len(sides):
            raise ValueError("one D6 per side requested in participant order")
        scores.update({i:d6(face)+counts[i] for i,face in zip(sides,faces)})
        tied_values = {value for value in scores.values() if list(scores.values()).count(value) > 1}
        if not tied_values:
            return {"controller":max(scores, key=scores.get)}
        sides = sorted(i for i,value in scores.items() if value in tied_values)
    return {"request_d6_from":sides}


def depart(*, controller, attempting_side, embarked, elect, reasoning=None, dice=None):
    if controller is None or attempting_side!=controller or not _flag(embarked) or not _flag(elect):
        return {"check":False,"departs":False}
    passed=characteristic("t.reasoning",reasoning,dice)["passed"]
    return {"check":True,"departs":passed}


def shuttle_end(*, departed, round_start, on_board, aboard):
    present=_counts(on_board)
    passengers=_counts(aboard,sides=len(present))
    if _flag(departed):
        return {"ended":True,**_tiebreak(passengers,present)}
    if _flag(round_start) and sum(n>0 for n in present)==1:
        return {"ended":True,"winner":None,"unresolved":"ending_before_departure"}
    return {"ended":False}


def shuttle_xp(*, reached_transport, entities_destroyed, entry_die=None, removal_dice=None, repeated_award=None):
    base=_d3(entry_die) if _flag(reached_transport) else 0
    n=_count(entities_destroyed)
    if n>1 and repeated_award is None:
        return {"known_experience":base,"unresolved":"multiple_entity_removals","award_dice_if_once":1,"award_dice_if_per_removal":n}
    if repeated_award not in (None,"once","per_removal"):
        raise ValueError("unknown repeat interpretation")
    needed=min(n,1) if repeated_award=="once" else n
    faces=[] if removal_dice is None else removal_dice
    if len(faces)!=needed:
        raise ValueError("one D3 per credited removal award")
    return {"experience":base+sum(_d3(v) for v in faces)}


def shuttle_standing(*, won, on_transport_at_end, victory_die=None, presence_die=None):
    gain=d6(victory_die) if _flag(won) else 0
    gain+=_d3(presence_die) if _count(on_transport_at_end) else 0
    return {"standing":gain}


RULES={"m.single_scout_setup":scout_setup,"m.single_scout_entry":scout_entry,"m.single_scout_reserve":scout_reserve,
       "m.single_scout_cards":scout_cards,"m.single_scout_end":scout_end,"m.final_transport_setup":shuttle_setup,
       "m.final_transport_round":round_effects,"m.final_transport_burst":burst,"m.final_transport_host":fixed_host_exit,
       "m.final_transport_arrive":arrive,"m.final_transport_transfer":transfer,"m.final_transport_control":control,
       "m.final_transport_depart":depart,"m.final_transport_end":shuttle_end,"m.final_transport_experience":shuttle_xp,
       "m.final_transport_standing":shuttle_standing}
