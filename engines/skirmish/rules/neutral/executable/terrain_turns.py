"""Page 38 terrain hooks. Supply board measurements and recorded dice for each piece.

For pursuit, the board supplies a route around impassable features toward the
selected fighter, measured to the first one-inch boundary of that fighter.
Other models can stop that route earlier. The source gives no tie-breaker or
path finder; geometry and any necessary rulings belong to the table.
"""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .combat_properties import profile_direct_condition
from .rounds import d6


def pursuing_feature_move(*, final_phase, fighter_gaps=None, faces=None, target=None,
                          route_to_target_stop=None, crosses_impassable=False,
                          first_other_stop=None, starts_near_other_model=False,
                          table_start_distance=None):
    """One section and one round. Gaps include all fighters, regardless of sight.

    A stop distance is travel along the proposed route. For a section already
    within an inch, the text only describes entering that distance. Supply the
    table’s adjudicated travel for this special start.
    """
    if not _flag(final_phase):
        return {"move_due": False}
    if not isinstance(fighter_gaps, dict) or any(not isinstance(k, str) or not k for k in fighter_gaps):
        raise ValueError("Supply measured fighter gaps keyed by unit ID")
    if not fighter_gaps:
        return {"unresolved": "no_fighter_to_pursue"}
    if faces is None:
        return {"request": "two_d6_for_this_section"}
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("Each section rolls two D6")
    allowance = sum(d6(f) for f in faces)
    nearest = min(_distance(gap) for gap in fighter_gaps.values())
    tied = sorted(k for k, gap in fighter_gaps.items() if gap == nearest)
    if target is None and len(tied) > 1:
        return {"allowance": allowance, "request": "table_tie_break", "nearest": tied}
    if target is None:
        target = tied[0]
    if target not in tied:
        raise ValueError("The pursued fighter must be among the closest")
    result = {"allowance": allowance, "target": target}
    if nearest <= 1 or _flag(starts_near_other_model):
        if table_start_distance is None:
            return {**result, "request": "table_ruling_starting_within_one_inch"}
        travel = _distance(table_start_distance)
        if travel > allowance or _flag(crosses_impassable):
            raise ValueError("The table route must fit the roll and avoid impassable terrain")
        if first_other_stop is not None:
            travel = min(travel, _distance(first_other_stop))
        return {**result, "distance": travel, "used_table_start_ruling": True}
    if _flag(crosses_impassable) or route_to_target_stop is None:
        return {**result, "request": "table_route_avoiding_impassable"}
    boundary = _distance(route_to_target_stop)
    if first_other_stop is not None:
        boundary = min(boundary, _distance(first_other_stop))
    return {**result, "distance": min(allowance, boundary), "reached_one_inch": boundary <= allowance}


def snare_attrition(*, final_phase, round_number, prior_hits, strength, on_board=True,
                    last_checked_round=None, face=None):
    """Track cumulative hits from this vegetation type across this battle, per unit."""
    if _count(round_number) < 1:
        raise ValueError("Round numbers start at one")
    if last_checked_round is not None and not 1 <= _count(last_checked_round) <= round_number:
        raise ValueError("The previous check needs a round from this battle")
    if (not _flag(final_phase) or not _flag(on_board) or _count(prior_hits) == 0
            or last_checked_round == round_number):
        return {"check_due": False}
    if _count(strength) == 0:
        raise ValueError("An affected on-board unit needs a positive strength before the test")
    if face is None:
        return {"request": "strength_d6"}
    check = characteristic("t.strength", strength, [face])
    remaining = strength - int(not check["passed"])
    return {"check": check, "strength": remaining, "removed": remaining == 0,
            "last_checked_round": round_number}


def spore_exposure(*, ends_activation, patch_gap, resistance=None, face=None, check_resistance=None,
                   reserve=None, posture=None, injury_die=None):
    """One unit and patch. Eligible equipment modifies the check, not the injury profile.

    Supply check_resistance from the applicable equipment procedure when the
    unit uses protection. It affects only the test to determine whether the hit
    causes injury. Leave face absent to hand off the hit without resolving it.
    """
    if not _flag(ends_activation) or _distance(patch_gap) > 2:
        return {"hits": 0}
    hit = {"hits": 1, "property": "m.profile_direct_condition", "allow_protective_gear": True}
    if face is None:
        return hit
    if _count(resistance) == 0:
        raise ValueError("Supply the unit's positive resistance")
    threshold = resistance if check_resistance is None else _count(check_resistance)
    if threshold < resistance:
        raise ValueError("Protective gear cannot lower the check resistance")
    roll = d6(face)
    if roll < threshold and roll != 6:
        return {**hit, "injury": None}
    if injury_die is None:
        return {**hit, "request": "one_injury_die"}
    return {**hit, **profile_direct_condition(True, resistance=resistance, face=roll, posture=posture,
                                              reserve=reserve, injury_dice=[injury_die])}


RULES = {"m.pursuing_feature_move": pursuing_feature_move, "m.terrain_snare_attrition": snare_attrition,
         "m.terrain_spore_exposure": spore_exposure}
