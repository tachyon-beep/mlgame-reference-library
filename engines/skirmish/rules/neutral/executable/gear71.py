"""Tabletop equipment timing, board-token movement, area profiles and officer emblems.

Board positions, distances and scatter bearings are observations from the current game.
Input identifiers distinguish token instances, units, profiles and card instances.
"""

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .containers import hazard_proximity
from .holdings import _draw
from .n008x import _bearing
from .n147 import _rolloff
from .rounds import d6
from .scenarios import _d3
from .supply import thrown_supply

MOBILE_ROUTE = "m.equipment_mobile_token_route"
MOBILE_END = "m.equipment_mobile_token_endpoint"
HAZARD_AREA = "m.equipment_hazard_area_profiles"


def mobile_route(*, allowance, segments):
    """Each segment is horizontally or vertically measured path length. A gap
    is one segment of its full width with the start at the take-off edge.
    A blocking segment starts at first contact with the barrier.
    """
    left = _distance(allowance)
    if left > 6:
        raise ValueError("A mobile token has at most six inches per movement")
    moved = 0
    for s in segments:
        terrain = s["kind"]
        length = _distance(s["length"])
        if terrain not in ("open", "climb", "terrain", "gap", "impassable"):
            raise ValueError("Unknown terrain")
        if terrain == "impassable" or terrain == "gap" and length > 2:
            break
        step = min(left, length)
        moved += step
        left -= step
        if left == 0:
            break
    return {
        "distance": moved,
        "remaining": left,
        "fall": False,
        "ordinary_unit_clearance": False,
        "endpoint_rule": MOBILE_END,
    }


def mobile_endpoint(*, unit_gaps, other_mobile_token_gaps, stored_profile, die=None):
    trigger = any(_distance(gap) <= 1 for gap in [*unit_gaps, *other_mobile_token_gaps])
    return {
        "remove_token": trigger,
        "resolve_profile": stored_profile if trigger and d6(die) >= 2 else None,
    }


def _direction(controlled, chosen_direction, scatter_direction):
    supplied = chosen_direction if controlled else scatter_direction
    return {
        "direction": _bearing(supplied) if supplied is not None else None,
        "direction_source": "controller" if controlled else "scatter_die",
    }


def deploy_mobile(
    *,
    token_count,
    already_placed_this_turn,
    profile,
    supply_target,
    supply_faces,
    reasoning,
    reasoning_faces,
    selected_distance=6,
    chosen_direction=None,
    scatter_direction=None,
    profile_ready=True,
    has_item=True,
    cache_event=False,
    reroll_die=None,
    single_use=False,
):
    if not has_item or _count(token_count) == 0 or already_placed_this_turn or not profile_ready:
        return {"permitted": False}
    selected = _distance(selected_distance)
    if selected > 6:
        raise ValueError("Choose a distance of at most six inches")
    if len(supply_faces) != (0 if single_use else 1):
        raise ValueError("Supply the initial check die only when the item requires one")
    _, stock = thrown_supply(supply_target, next(iter(supply_faces), None), cache_event=cache_event,
                             reroll_die=reroll_die, single_use=single_use)
    controlled = characteristic("t.reasoning", reasoning, reasoning_faces)["passed"]
    return {
        "permitted": True,
        "remaining_tokens": token_count - 1,
        "starts_touching_operator": True,
        "stored_profile": profile,
        "operator_profile_state": stock,
        "allowance": selected,
        **_direction(controlled, chosen_direction, scatter_direction),
        "route": MOBILE_ROUTE,
    }


def autonomous(
    *,
    operator_posture,
    operator_gap=None,
    reasoning=None,
    reasoning_faces=None,
    chosen_distance=6,
    chosen_direction=None,
    scatter_direction=None,
):
    eligible = (
        operator_posture in ("t.upright_free", "t.suppressed")
        and operator_gap is not None
        and _distance(operator_gap) <= 9
    )
    controlled = eligible and characteristic("t.reasoning", reasoning, reasoning_faces)["passed"]
    desired = _distance(chosen_distance) if controlled else 6
    if desired > 6:
        raise ValueError("Choose a distance of at most six inches")
    return {
        "reasoning_check_required": eligible,
        "allowance": desired,
        **_direction(controlled, chosen_direction, scatter_direction),
        "route": MOBILE_ROUTE,
    }


def attack_mobile(*, hit, stored_profile, die=None):
    hit = _flag(hit)
    return {
        "hit_modifier": -1,
        "remove_token": hit,
        "resolve_profile": stored_profile if hit and d6(die) >= 4 else None,
    }


def deploy_hazard(*, sides_placing, defender=None, roll_pairs=None):
    sides = _unit_ids(sides_placing)
    if len(sides) > 2:
        raise ValueError("The placement order covers a two-side scenario")
    if len(sides) == 2:
        if defender is not None and defender not in sides:
            raise ValueError("Identify one of the participants")
        first = sides.index(defender) if defender is not None else _rolloff(roll_pairs)
        if first is None:
            return {"request": "roll_off"}
        sides = [sides[first], sides[1 - first]]
    return {
        "side_order": sides,
        "place_after_board_before_units": True,
        "approach": "m.container_hazard_proximity",
        "shoot": "m.equipment_shoot_hazard_marker",
        "profile_rule": HAZARD_AREA,
    }


def hazard_area(*, variant, short_band_established=None, approach=None):
    """Optional approach input reuses the ordinary marker trip and overlap roll;
    replace its default fragment profile with this marker's actual variant.
    """
    if variant not in ("fragment", "gas", "high_penetration"):
        raise ValueError("Unknown marker type")
    base = {"diameter_inches": 5, "strength": None, "damage": None, "penetration": 0}
    if variant == "fragment":
        base.update(strength=3, damage=1, displacement="m.impact_displacement_trait")
    elif variant == "gas":
        base.update(direct_condition="m.profile_direct_condition")
    else:
        base.update(
            strength=8,
            damage=3,
            penetration=-4,
            short_band_zero_reserve=short_band_established,
            needs_short_band_ruling=short_band_established is None,
        )
    if approach is not None:
        result = hazard_proximity(**approach)
        if result.get("triggered"):
            result["profile"] = base
        return result
    return {"centre": "hazard_marker", "profile": base, "remove_marker": True}


def shoot_hazard(*, band, hit, die=None):
    if band not in ("short", "long"):
        raise ValueError("Select the ranged attack band")
    face = d6(die) if _flag(hit) else None
    triggered = face in (3, 4)
    disarmed = face in (5, 6)
    return {
        "hit_modifier": -1 if band == "short" else -2,
        "triggered": triggered,
        "remove_marker": triggered or disarmed,
        "resolve": HAZARD_AREA if triggered else None,
    }


def avoidance(
    *, already_has_skill, interrupting_shot, area_attack, die, move_inches=0, still_covered=None
):
    threshold = 4 if _flag(interrupting_shot) else 5 if _flag(already_has_skill) else 6
    success = d6(die) >= threshold
    if not success:
        return {"threshold": threshold, "next": "ordinary_resolution"}
    if not _flag(area_attack):
        return {"threshold": threshold, "next": "cancel_remaining_attack"}
    if _distance(move_inches) > 2:
        raise ValueError("The optional move is at most two inches")
    next_step = (
        "recheck_marker"
        if still_covered is None
        else "ordinary_resolution"
        if _flag(still_covered)
        else "cancel_remaining_attack"
    )
    return {"threshold": threshold, "optional_move_inches": move_inches, "next": next_step}


def direct(
    *,
    posture,
    test_chosen,
    reasoning=None,
    faces=None,
    target_resistance,
    attack_property,
    same_bearer=True,
    within_current_activation=True,
):
    eligible = posture in ("t.upright_free", "t.upright_engaged")
    passed = (
        eligible and _flag(test_chosen) and characteristic("t.reasoning", reasoning, faces)["passed"]
    )
    applies = (
        passed and same_bearer and within_current_activation and attack_property in ("gas", "toxin")
    )
    return {
        "enhancement_active": bool(passed),
        "effective_resistance": _count(target_resistance) - int(bool(applies)),
    }


def command_emblem(*, rank, other_bearers, ready_allies, selected=None):
    legal = rank in ("commander", "deputy") and _count(other_bearers) == 0
    if not legal:
        return {"permitted": False}
    eligible = _unit_ids(
        [u["id"] for u in ready_allies if _flag(u["ready"]) and _distance(u["gap"]) <= 3]
    )
    cap = 3 if rank == "commander" else 2
    picked = _unit_ids(selected or [])
    return {
        "permitted": len(picked) <= cap and set(picked) <= set(eligible),
        "additional_limit": cap,
        "eligible": eligible,
    }


def movement_emblem(
    *,
    rank,
    other_bearers,
    other_emblem_on_bearer,
    bearer_posture,
    allies,
    adjudicated_action_slots=None,
    shared_die=None,
    individual_dice=None,
):
    eligible = (
        rank in ("commander", "deputy")
        and _count(other_bearers) == 0
        and not _flag(other_emblem_on_bearer)
        and bearer_posture == "t.upright_free"
    )
    if not eligible:
        return {"permitted": False}
    _unit_ids([u["id"] for u in allies])
    ready = [
        u
        for u in allies
        if u["ready"] and u["posture"] == "t.upright_free" and _distance(u["farthest_base_point"]) <= 6
    ]
    if adjudicated_action_slots not in (1, 2):
        return {"request": "adjudicate_action_cost"}
    if shared_die is not None and individual_dice is not None:
        raise ValueError("Choose one dice convention")
    if len(ready) > 0 and shared_die is None and individual_dice is None:
        return {"request": "adjudicate_and_roll_shared_or_individual_d3"}
    modified = {
        u["id"]: _count(u["movement"])
        + _d3(shared_die if shared_die is not None else individual_dice[u["id"]])
        for u in ready
    }
    return {
        "permitted": True,
        "actions_spent": adjudicated_action_slots,
        "movement_until_final_phase": modified,
    }


def reveal(*, crew_bearers, choose_reveal, opposing_hand, drawn=None):
    cards = _unit_ids(opposing_hand)
    if _count(crew_bearers) == 0 or not _flag(choose_reveal) or not cards:
        return {"reveal": None}
    if drawn is None:
        return _draw(cards, None)
    _draw(cards, drawn)
    return {"reveal": drawn, "keep_in_hand": True}


RULES = {
    "m.equipment_mobile_token_route": mobile_route,
    "m.equipment_mobile_token_endpoint": mobile_endpoint,
    "m.equipment_deploy_mobile_token": deploy_mobile,
    "m.equipment_mobile_token_autonomous_move": autonomous,
    "m.equipment_attack_mobile_token": attack_mobile,
    "m.equipment_deploy_hazard_marker": deploy_hazard,
    "m.equipment_hazard_area_profiles": hazard_area,
    "m.equipment_shoot_hazard_marker": shoot_hazard,
    "m.equipment_improve_avoidance": avoidance,
    "m.equipment_enhance_direct_profile": direct,
    "m.equipment_group_command_emblem": command_emblem,
    "m.equipment_group_movement_emblem": movement_emblem,
    "m.equipment_reveal_opposing_card": reveal,
}
