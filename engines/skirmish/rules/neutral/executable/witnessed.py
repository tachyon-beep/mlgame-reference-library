"""Witnessed-removal encounter. Side 0 attacks and side 1 defends."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .open338 import reserve_deploy
from .rounds import d6
from .scenarios import _counts, _d3


def reserves(stage, eligible_attackers=None, chosen=None, shuffled_defenders=None,
             size_d3=None, round_number=None, randomized_reserve=None, placement_die=None):
    if stage == "setup":
        a,b = (_d3(die) for die in size_d3)
        pool, picked, deck = map(_unit_ids,(eligible_attackers,chosen,shuffled_defenders))
        if len(pool)<a+7 or len(deck)<b+5:
            return {"unresolved":"insufficient_crew","required":[a+7,b+5]}
        if len(picked)!=a+7 or not set(picked)<=set(pool):
            raise ValueError("Choose the required number of eligible attackers")
        return {"crews":[picked,deck[:b+5]],"attacker_reserve":[u for u in pool if u not in picked]}
    if stage != "final_phase" or type(round_number) is not int or round_number < 1:
        raise ValueError("Supply setup or a positive round's final phase")
    return reserve_deploy(count=int(round_number>=2),reserve_deck=randomized_reserve,placement_die=placement_die)


def deployment(stage, nearest_commander, nearest_placed=None):
    if stage == "commander":
        return {"legal":_distance(nearest_commander)<=6}
    if stage != "remaining_unit":
        raise ValueError("Check centre distance for a commander, otherwise both placement distances")
    return {"legal":_distance(nearest_commander)>=12 and _distance(nearest_placed)>=6}


def witness(defender_removed, nearest_other_defender=None):
    present = nearest_other_defender is not None
    witnessed = present and _distance(nearest_other_defender)<=6
    return {"attacker_points":int(_flag(defender_removed))*(1+int(witnessed))}


def escape(in_final_phase, engaged, opposing_edge_distance, elect):
    escaped = _flag(in_final_phase) and not _flag(engaged) and _distance(opposing_edge_distance)<=2 and _flag(elect)
    return {"escaped":escaped,"defender_points":int(escaped),"crew_delta_for_morale":-int(escaped),
            "added_casualties":0}


def defender_score(casualty_side, reading=None):
    if casualty_side == "attacker":
        return {"defender_points":1}
    if casualty_side != "defender":
        raise ValueError("Supply the removed unit's side")
    if reading is None:
        return {"unresolved":"unqualified_casualty_recipient","possible_points":[0,1]}
    if reading not in ("opponents_only","any_casualty"):
        raise ValueError("Unknown interpretation of defender scoring")
    return {"defender_points":int(reading=="any_casualty")}


def verdict(present, points, series_campaign, advantaged):
    counts = _counts(present,sides=2)
    scores = _counts(points,sides=2)
    if bool(counts[0]) == bool(counts[1]):
        return {"ended":False} if any(counts) else {"unresolved":"no_sole_remaining_side"}
    if scores[0]!=scores[1]:
        return {"ended":True,"winner":int(scores[1]>scores[0])}
    if len(advantaged)!=2:
        raise ValueError("Supply two current affiliation-advantage flags")
    a,b=map(_flag,advantaged)
    if _flag(series_campaign) and a and b:
        return {"ended":True,"unresolved":"both_sides_qualify"}
    return {"ended":True,"winner":int(b) if _flag(series_campaign) and a!=b else None}


def resources(mode, defeated_enemies, is_attacker, won, dice):
    count = _count(defeated_enemies)
    if mode not in ("ordinary","early","late"):
        raise ValueError("Specify campaign mode")
    cash_dice = count if mode!="late" and _flag(is_attacker) else 0
    if len(dice)!=cash_dice:
        raise ValueError("Supply one D6 per payable casualty")
    return {"currency":10*sum(d6(d) for d in dice),"rations":count if mode=="late" else 0,
            "salvage_rolls_offered":int(mode=="late" and _flag(won))}


def experience(participated, defender_escaped):
    return {"experience":int(_flag(participated))+int(_flag(defender_escaped))}


def standing(won, failed_morale, face=None):
    gain = _d3(face) if _flag(won) else 0
    return {"standing_delta":gain-int(_flag(failed_morale))}


RULES={"m.asymmetric_reserve":reserves,"m.witness_deploy":deployment,"m.witness_score":witness,
       "m.witness_escape":escape,"m.witness_defender_score":defender_score,"m.witness_result":verdict,
       "m.witness_resources":resources,"m.witness_experience":experience,"m.witness_standing":standing}
