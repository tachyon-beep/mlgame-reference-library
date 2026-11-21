"""Transferring-host encounter, pp396–397. Side indexes follow the supplied participant order."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .n388 import host_exit
from .rounds import d6
from .scenarios import _counts, _d3


def _index(value, size):
    if type(value) is not int or not 0 <= value < size:
        raise ValueError("Supply a participant index")
    return value


def setup(*, board, shuffled_crew_decks, agreed_deployment=None):
    if board not in ("walled", "open") or len(shuffled_crew_decks)<2:
        raise ValueError("Supply a board and eligible decks for at least two participants")
    decks=[_unit_ids(deck) for deck in shuffled_crew_decks]
    short=[i for i,deck in enumerate(decks) if len(deck)<6]
    if short:
        return {"unresolved":"insufficient_cards_for_required_draw","short_sides":short}
    out={"starting_crews":[deck[:6] for deck in decks],
         "board_rule":"m.tile_place" if board=="walled" else "m.terrain_open_board",
         "ordinary_deploy_rule":"m.tile_deploy" if board=="walled" else "m.deploy_halves"}
    if len(decks)>2:
        if agreed_deployment is None:
            out["unresolved"]="standard_two_side_zones_for_multiple_crews"
        else:
            out["agreed_deployment"]=agreed_deployment
    return out


def cards(*, crew_ratings):
    ratings=_counts(crew_ratings)
    low=min(ratings)
    return {"chosen_max":[2]*len(ratings),
            "optional_random_max":[int(rating==low) for rating in ratings]}


def conceal(*, crews, roll_rounds, shuffled_chosen_crew=None):
    """roll_rounds contains one face per still-tied participant in ascending participant order."""
    if len(crews)<2:
        raise ValueError("At least two participants roll")
    decks=[_unit_ids(crew) for crew in crews]
    candidates=list(range(len(decks)))
    rounds=0
    for faces in roll_rounds:
        if len(candidates)==1:
            raise ValueError("A unique lowest side was already identified")
        if len(faces)!=len(candidates):
            raise ValueError("Roll once for each remaining tied participant")
        rolls=[d6(face) for face in faces]
        low=min(rolls)
        candidates=[s for s,face in zip(candidates,rolls) if face==low]
        rounds+=1
    if len(candidates)>1:
        return {"request":"d6_per_candidate","candidates":candidates,"rounds_used":rounds}
    side=candidates[0]
    if shuffled_chosen_crew is None:
        return {"request":"shuffle_and_draw_one_crew_card","side":side,"rounds_used":rounds}
    randomized=_unit_ids(shuffled_chosen_crew)
    if set(randomized)!=set(decks[side]) or not randomized:
        raise ValueError("Shuffle exactly the selected side's starting crew")
    return {"side":side,"private_host":randomized[0],"manifested":False,"rounds_used":rounds}


def final_phase(*, current_host, manifested, die=None, standing_distances=None, tie_die=None):
    if not isinstance(current_host,str) or not current_host:
        raise ValueError("Identify the unit holding the hidden or manifested entity")
    active=_flag(manifested)
    if die is None:
        return {"request":"current_host_controller_d6"}
    face=d6(die)
    if face<5:
        return {"host":current_host,"manifested":active,"transferred":False}
    if not active:
        return {"host":current_host,"manifested":True,"transferred":False,
                "apply_profile":"m.manifested_host_profile"}
    others={} if standing_distances is None else dict(standing_distances)
    others.pop(current_host,None)
    changed=host_exit(trigger="final_phase",event_die=face,standing_distances=others,tie_die=tie_die)
    if "unresolved" in changed:
        return changed
    return {"host":changed["new_host"],"manifested":True,"transferred":True,
            "former_host_instability":current_host,"apply_profile":"m.manifested_host_profile"}


def score(*, points, event, credited_side, controlling_side=None, victim_side=None):
    balances=_counts(points).copy()
    side=_index(credited_side,len(balances))
    if event=="entity_removed_by_qualifying_test":
        gain=6
    elif event=="unit_casualty":
        victim=_index(victim_side,len(balances))
        if controlling_side is not None:
            _index(controlling_side,len(balances))
        gain=int(controlling_side==side and side!=victim)
    else:
        raise ValueError("Supply an enemy casualty or successful entity-removal test")
    balances[side]+=gain
    return {"gained":gain,"points":balances}


def result(*, points, on_board, round_end, entity_removed, failed_removal_test=False,
           failed_test_reading=None, multi_empty_reading=None):
    totals,counts=_counts(points),_counts(on_board)
    if len(totals)!=len(counts):
        raise ValueError("Supply objective and board counts for the same participants")
    removed=_flag(entity_removed)
    board_end=_flag(round_end) and 0 in counts
    if not removed and board_end and sum(n>0 for n in counts)>1:
        if multi_empty_reading is None:
            return {"unresolved":"two_side_empty_trigger_with_multiple_survivors"}
        if multi_empty_reading != "any_participant":
            raise ValueError("Use the any-participant reading or leave the trigger unresolved")
    if not removed and not board_end:
        if not _flag(failed_removal_test):
            return {"ended":False}
        if failed_test_reading is None:
            return {"unresolved":"whether_performing_a_failed_removal_test_ends_play"}
        if failed_test_reading not in ("success_only","any_attempt"):
            raise ValueError("Choose the reading of the immediate ending")
        if failed_test_reading=="success_only":
            return {"ended":False}
    highest=max(totals)
    leaders=[i for i,n in enumerate(totals) if n==highest]
    most_present=max(counts[i] for i in leaders)
    leaders=[i for i in leaders if counts[i]==most_present]
    if len(leaders)>1:
        return {"ended":True,"unresolved":"tied_after_board_presence","tied_sides":leaders}
    return {"ended":True,"winner":leaders[0]}


def experience(*, participated, possessed_at_end, still_on_board, destroyed_entity,
               host_d3=None, removal_d6=None):
    base=int(_flag(participated))
    host=_flag(possessed_at_end) and _flag(still_on_board)
    destroyed=_flag(destroyed_entity)
    if (host and host_d3 is None) or (destroyed and removal_d6 is None):
        return {"request_host_d3":host and host_d3 is None,
                "request_removal_d6":destroyed and removal_d6 is None}
    bonus=_d3(host_d3) if host else 0
    removal=d6(removal_d6) if destroyed else 0
    return {"participation":base,"current_surviving_host":bonus,
            "personal_removal":removal,"experience":base+bonus+removal}


RULES={
    "m.transfer_encounter_setup":setup,"m.transfer_encounter_cards":cards,
    "m.transfer_initial_host":conceal,"m.transfer_first_manifestation":final_phase,
    "m.transfer_participant_score":score,"m.transfer_result":result,"m.transfer_experience":experience,
}
