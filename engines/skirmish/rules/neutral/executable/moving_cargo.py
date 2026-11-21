"""Moving cargo encounter. Per-unit markers distinguish casualty removal from flight."""
from .ambush import _distance, _count
from .cachebattle import _flag
from .scenarios import _d3, _counts
from .rounds import d6


def setup(passable_route, touches_start_edge, defender_distances, attacker_distances,
          campaign_absences=0):
    """Each attacker distance is to the nearest eligible edge, excluding the starting edge."""
    dd = [_distance(d) for d in defender_distances]
    ad = [_distance(d) for d in attacker_distances]
    return {"legal": _flag(passable_route) and _flag(touches_start_edge)
            and all(d <= 12 for d in dd) and all(d <= 6 for d in ad),
            "chosen_per_side": 10, "free_defender_hires_max": _count(campaign_absences)}


def move(distance, toward_far_edge, stays_at_ground_level, avoids_blockers, riders, units_in_path, obstacles):
    from .ambush import _unit_ids
    legal = (_distance(distance) <= 6 and (_flag(toward_far_edge) or distance == 0)
             and _flag(stays_at_ground_level) and _flag(avoids_blockers))
    if not legal:
        return {"legal": False}
    return {"legal": True, "targetable": False, "blocks_sight": True, "rider_cover": "partial",
            "carry": _unit_ids(riders), "displace_minimally": _unit_ids(units_in_path),
            "remove_obstacles": _unit_ids(obstacles)}


def options(moderated, runs_defenders, supplies_defender_allies, controls_transport,
            is_rider, mounted_profile_present, allow_mounted_use):
    moderation = _flag(moderated)
    if runs_defenders and supplies_defender_allies:
        raise ValueError("Choose at most one defender roster role for the moderator")
    mounted = _flag(allow_mounted_use) and _flag(is_rider) and _flag(mounted_profile_present)
    return {"moderator_defender_roster": moderation and _flag(runs_defenders),
            "moderator_defender_allies": moderation and _flag(supplies_defender_allies),
            "movement_controller": "moderator" if moderation and _flag(controls_transport) else "defender",
            "mounted_shot_permitted": mounted, "ignore_heavy_handling": mounted}


def board(aboard, elect_change):
    current, change = _flag(aboard), _flag(elect_change)
    return {"aboard": current != change, "slots_spent": int(change),
            "partial_cover_as_rider": current != change}


def collect(markers, attacker_upright_free, distance, elect, casualty):
    count = _count(markers)
    if _flag(casualty):
        return {"markers": 0, "slots_spent": 0}
    used = _flag(attacker_upright_free) and _distance(distance) <= 1 and _flag(elect)
    return {"markers": count + int(used), "slots_spent": int(used)}


def result(touched_far_edge, round_end, on_board, retained_markers, withdrew=None,
           eligible_attackers=None, extra_d3=None):
    counts = _counts(on_board, sides=2)
    total = _count(retained_markers)
    if withdrew not in (None, "attacker", "defender"):
        raise ValueError("Identify the withdrawing side")
    if withdrew == "defender":
        from .ambush import _unit_ids
        eligible = _unit_ids(eligible_attackers or [])
        bonus = {} if extra_d3 is None else extra_d3
        if bonus and set(bonus) != set(eligible):
            raise ValueError("When elected, roll once for each eligible crew member")
        awarded = {unit: _d3(face) for unit, face in bonus.items()}
        return {"ended": True, "winner": "attacker", "extra_markers": awarded,
                "retained_markers": total + sum(awarded.values())}
    if withdrew == "attacker":
        return {"ended": True, "winner": "defender", "retained_markers": total}
    if not _flag(touched_far_edge) and not (_flag(round_end) and 0 in counts):
        return {"ended": False}
    return {"ended": True, "winner": "attacker" if total >= 10 else "defender", "retained_markers": total}


def income(carriers, attacker_dice, defender_dice):
    retained = sum(_count(c["markers"]) for c in carriers if not _flag(c["casualty"]))
    if len(attacker_dice) != retained or len(defender_dice) != (4 if retained < 5 else 1):
        raise ValueError("Supply one D6 per retained marker and the applicable defender pool")
    return {"retained_markers": retained, "currency": [10*sum(d6(f) for f in dice)
                                                       for dice in (attacker_dice, defender_dice)]}


def experience(participated, gathered_marker, casualty, defender_removed_loaded_enemy):
    return {"experience": int(_flag(participated)) + int(_flag(gathered_marker) and not _flag(casualty))
            + int(_flag(defender_removed_loaded_enemy))}


def standing(ten_recovered, exited_before_ten, attacker_d3=None, defender_d3=None):
    result = []
    for qualifies, face in zip((ten_recovered, exited_before_ten), (attacker_d3, defender_d3)):
        if _flag(qualifies):
            result.append(2 + _d3(face))
        elif face is None:
            result.append(1)
        else:
            raise ValueError("This side receives no bonus roll")
    return {"standing_delta": result}


RULES = {"m.cargo_setup": setup, "m.cargo_move": move, "m.cargo_options": options,
         "m.scenario_board_transport": board, "m.scenario_collect_transport_cargo": collect,
         "m.cargo_result": result, "m.cargo_income": income, "m.cargo_experience": experience,
         "m.cargo_standing": standing}
