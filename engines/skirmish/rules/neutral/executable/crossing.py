"""Opposite-edge environmental crossing. Physical distances are measured by the caller."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .scenarios import _counts, _d3
from .rounds import d6


def layout(use_environment, objectives_reachable):
    return {"use_environment_and_events": _flag(use_environment),
            "objectives_accessible": all(_flag(can_reach) for can_reach in objectives_reachable)}


def setup(edge_clearances, first_placer, moderator_controls=False):
    if type(first_placer) is not int or first_placer not in (0,1) or len(edge_clearances)!=4:
        raise ValueError("Supply a first placer and the four container clearances")
    return {"legal": all(_distance(gap)>=8 for gap in edge_clearances), "chosen_per_side":10,
            "placing_sides":[(first_placer + i) % 2 for i in range(4)],
            "environment_and_events":"moderator_choice" if _flag(moderator_controls) else "scenario_generation"}


def extract(final_phase, engaged, edge_distance, take_exit, container_distance=None, take_container=False):
    eligible = _flag(final_phase) and not _flag(engaged) and _distance(edge_distance)<=1
    exits = _flag(take_exit) and eligible
    cargo = exits and _flag(take_container) and container_distance is not None and _distance(container_distance)<=1
    return {"eligible":eligible,"escaped":exits,"container_extracted":cargo,
            "crew_size_delta_for_morale":-int(exits),"casualties_added_for_morale":0}


def expiry(rounds_applied, ordinary_discard_trigger):
    return {"discard":_count(rounds_applied)>=1 or _flag(ordinary_discard_trigger)}


def verdict(round_end, on_board, escapes, failed_and_fled):
    present = _counts(on_board,sides=2)
    totals = _counts(escapes,sides=2).copy()
    if not _flag(round_end) or 0 not in present:
        return {"ended":False}
    if len(failed_and_fled)!=2:
        raise ValueError("Supply both sides' flight states")
    a,b=map(_flag,failed_and_fled)
    if a != b:
        staying = int(a)
        totals[staying] += present[staying]
    return {"ended":True,"escapes":totals,"winner":None if totals[0]==totals[1] else int(totals[1]>totals[0])}


def income(containers, pairs):
    if len(pairs)!=_count(containers) or any(len(pair)!=2 for pair in pairs):
        raise ValueError("Roll two dice per extracted container")
    return {"currency":10*sum(d6(die) for pair in pairs for die in pair)}


def experience(participated, escaped):
    return {"experience":int(_flag(participated))+int(_flag(escaped))}


def standing(starting_crew, escaped, failed_morale, face=None):
    if not _count(starting_crew) or _count(escaped)>starting_crew:
        raise ValueError("Expected a nonempty crew containing every escaped unit")
    if 2*escaped>=starting_crew:
        if face is None:
            return {"request":"standing_d3"}
        gained=_d3(face)
    else:
        gained=0
    return {"standing_delta":gained-int(_flag(failed_morale))}


RULES={"m.hostile_layout_option":layout,"m.crossing_setup":setup,"m.edge_extract":extract,
       "m.event_expiry_override":expiry,"m.edge_extract_result":verdict,"m.crossing_income":income,
       "m.crossing_experience":experience,"m.crossing_standing":standing}
