"""Core tabletop movement. The board supplies declared geometry and legal paths.

Path lengths passed to action functions are in movement allowance units after
terrain costs. Ordinary, rough and directed movement also expose geometric
distances. Other action eligibility and action-slot accounting use the shared
activation procedure. Dice are observed faces; no board or roster is mutated.
"""

from math import ceil, dist, isfinite

from .ambush import _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _d3
from .tables import RULES as SKILL_TABLES


def _reflex(rating, die, modifier=0):
    return characteristic("t.reflex", rating, [die], roll_modifier=modifier)["passed"]


def _bearing(degrees):
    if type(degrees) not in (int, float) or not isfinite(degrees):
        raise ValueError("Expected a finite facing angle")
    return degrees % 360


def ordinary_move(*, movement, segments, facing):
    """Each [distance, cost_per_inch] is a clear, traversable segment in path order.

    Split the declared path at every bend/cost change. Climbing, obstacles,
    spacing and rolls on the route are adjudicated at their point of entry.
    """
    left = _distance(movement)
    traveled = []
    for length, rate in segments:
        length = _distance(length)
        if type(rate) not in (int, float) or not isfinite(rate) or rate <= 0:
            raise ValueError("A traversable path needs a positive movement cost")
        step = min(left / rate, length)
        traveled.append(step)
        left = max(0, left - step * rate)
    return {
        "segment_distances": traveled,
        "distance": sum(traveled),
        "remaining": left,
        "reached_destination": all(part == segment[0] for part, segment in zip(traveled, segments)),
        "facing": _bearing(facing),
    }


def directed_move(*, start_center, reference_center, direction, distance, first_blocking_contact=None):
    if direction not in ("toward", "away"):
        raise ValueError("Expected toward or away")
    if len(start_center) != len(reference_center) or len(start_center) not in (2, 3):
        raise ValueError("Centers need the same two or three board coordinates")
    for value in [*start_center, *reference_center]:
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError("Board coordinates must be finite")
    separation = dist(start_center, reference_center)
    if separation == 0:
        raise ValueError("Coincident centers do not define a direction")
    distance = _distance(distance)
    covered = distance if first_blocking_contact is None else min(distance, _distance(first_blocking_contact))
    factor = (1 if direction == "toward" else -1) * covered / separation
    return {
        "distance": covered,
        "end_center": [a + factor * (b - a) for a, b in zip(start_center, reference_center)],
    }


def enemy_spacing(
    *,
    mode,
    minimum_gap,
    enemy_incapacitated,
    mover_incapacitated=False,
    ends_in_enemy_contact=False,
    effects_resolved=True,
):
    """For voluntary movement use minimum gap anywhere along the path to THIS enemy.
    For involuntary movement use final separation and conditions after all effects.
    """
    gap = _distance(minimum_gap)
    enemy_down, mover_down = _flag(enemy_incapacitated), _flag(mover_incapacitated)
    _flag(ends_in_enemy_contact)
    _flag(effects_resolved)
    if mode == "involuntary":
        if not effects_resolved:
            return {"decision": "resolve_move_and_effects_first"}
        return {
            "decision": "restore_one_inch_by_shortest_route"
            if gap < 1 and not (enemy_down or mover_down)
            else "no_correction"
        }
    if mode not in ("charge", "ordinary"):
        raise ValueError("Unknown movement type")
    legal = gap >= 1 or enemy_down or (mode == "charge" and ends_in_enemy_contact)
    return {"decision": "allowed" if legal else "stop_one_inch_away"}


def post_finish_move(completed, has_skill, inches, end_combat_long_followup=False):
    """p94 permits a consolidation after a finish. p92 can extend an end-of-combat move."""
    skill = SKILL_TABLES["m.skill_follow_finisher"](has_skill=has_skill, completed_finisher=completed,
                                                  elects_move=True)
    maximum = skill.get("max_inches", 0)
    if maximum and end_combat_long_followup:
        maximum = SKILL_TABLES["m.skill_long_followup"](has_skill=True, followup_move=True)["max_inches"]
    move = _distance(inches)
    if move > maximum:
        raise ValueError("Unavailable movement after the finishing action")
    return {"post_finish_move_limit": maximum, "post_finish_move_inches": move}


def finish_injured(*, engaged, enemy_incapacitated, target_gap, target_in_forward_arc,
                   has_follow_finisher_skill=False, move_after_inches=0):
    remove = (not _flag(engaged) and _flag(enemy_incapacitated)
              and _distance(target_gap) <= 1 and _flag(target_in_forward_arc))
    result = {"remove_target": remove}
    if _flag(has_follow_finisher_skill) or move_after_inches:
        result.update(post_finish_move(remove, has_follow_finisher_skill, move_after_inches))
    return result


def charge(
    *,
    movement,
    bonus_d3,
    shortest_route_cost,
    first_clearance_cost=None,
    contact_at_destination=True,
    engaged_at_end=False,
    injured_enemy_in_arc_within_one=False,
):
    """The first clearance cost measures the path up to the one-inch stop.
    Final engagement and eligible injured targets are board observations
    supplied after the move and any contact-triggered posture changes.
    """
    allowance = _distance(movement) + _d3(bonus_d3)
    goal = _distance(shortest_route_cost)
    _flag(contact_at_destination)
    touches = contact_at_destination and goal <= allowance
    spent = min(allowance, goal)
    if first_clearance_cost is not None and not touches:
        spent = min(spent, _distance(first_clearance_cost))
    follow = None
    if _flag(engaged_at_end):
        follow = "m.contact_select"
    elif _flag(injured_enemy_in_arc_within_one):
        follow = "m.finish_injured"
    return {
        "allowance": allowance,
        "movement_spent": spent,
        "touched_target": touches,
        "optional_free_action": follow,
    }


def cover(*, movement, declared_path_cost):
    return {
        "movement_spent": min(_distance(movement) / 2, _distance(declared_path_cost)),
        "posture": "t.suppressed",
        "check_nearby_edges": True,
    }


def crawl(*, movement, declared_path_cost, posture):
    if posture not in ("t.suppressed", "t.incapacitated"):
        raise ValueError("A crawl requires a prone unit")
    return {"movement_spent": min(_distance(movement) / 2, _distance(declared_path_cost)), "posture": posture}


def turn_facing(*, timing, standing, desired_facing):
    if timing not in ("activation_before_actions", "after_move"):
        raise ValueError("Unknown facing window")
    allowed = _flag(standing)  # Prone units have no effective facing (p15).
    return {"allowed": allowed, "facing": _bearing(desired_facing) if allowed else None}


def rough_move(*, kind, length, obstacle_height=None, ends_on_top=False):
    length = _distance(length)
    if kind not in ("clear", "difficult", "dangerous", "obstacle", "impassable"):
        raise ValueError("Unknown terrain designation")
    _flag(ends_on_top)
    if kind == "impassable" or (kind == "obstacle" and ends_on_top):
        return {"crossable": False, "cost": None, "crossing_check": None}
    surcharge = _distance(obstacle_height) if kind == "obstacle" else 0
    if surcharge > 2:
        raise ValueError("A low obstacle is at most two inches high")
    rate = 2 if kind in ("difficult", "dangerous") else 1
    return {
        "crossable": True,
        "cost": length * rate + surcharge,
        "crossing_check": "m.danger_cross" if kind == "dangerous" else None,
    }


def danger_cross(*, reflex, die, campaign):
    passed = _reflex(reflex, die)
    return {"crossed": passed, "removed": not passed, "persistent_rolls": int(not passed and _flag(campaign))}


def climb(
    *, vertical, upward, route, overhang, landing_fits_base, current_allowance, immediate_next_allowance=0
):
    vertical, overhang = _distance(vertical), _distance(overhang)
    current, following = _distance(current_allowance), _distance(immediate_next_allowance)
    if route not in ("surface", "ladder", "stairs"):
        raise ValueError("Unknown climb route")
    step_up = _flag(upward) and vertical <= 0.5
    cost = 0 if step_up else vertical * (2 if route == "surface" else 1)
    can_complete = (step_up or overhang <= 1) and _flag(landing_fits_base) and cost <= current + following
    return {
        "reaches_landing": can_complete,
        "stay_at_declaration_point": not can_complete,
        "cost_this_action": min(cost, current) if can_complete else 0,
        "cost_immediate_next_action": max(0, cost - current) if can_complete else 0,
    }


def jump_down(*, height, reflex, die):
    modifier = -ceil(max(0, _distance(height) - 2) / 2)
    return {"roll_modifier": modifier, "fall": not _reflex(reflex, die, modifier)}


def cross_gap(*, width, base_width, remaining, reflex=None, die=None):
    width = _distance(width)
    small = width <= _distance(base_width)
    if _distance(remaining) < width:
        return {"result": "insufficient_movement", "movement_spent": 0}
    passed = small or _reflex(reflex, die)
    return {
        "result": "continue" if passed else "fall_to_next_level",
        "movement_spent": width if passed else 0,
    }


def cross_pit(*, width, base_width, remaining, campaign, reflex=None, die=None):
    gap = cross_gap(width=width, base_width=base_width, remaining=remaining, reflex=reflex, die=die)
    removed = gap["result"] == "fall_to_next_level"
    return {
        "result": "removed" if removed else gap["result"],
        "movement_spent": gap["movement_spent"],
        "persistent_rolls": int(_flag(campaign) and removed),
    }


def edge_test(
    *, standing_to_prone, edge, distance, nearest_edge_railing_height, campaign, reflex=None, die=None
):
    if edge not in ("platform", "pit"):
        raise ValueError("Expected a platform edge or pit")
    railing = _distance(nearest_edge_railing_height)
    modifier = int(edge == "platform" and railing >= 0.5)
    applies = _flag(standing_to_prone) and _distance(distance) <= 0.5
    falls = applies and (not _reflex(reflex, die, modifier) or die == 1)
    removed = falls and edge == "pit"
    return {
        "check_required": applies,
        "roll_modifier": modifier if applies else 0,
        "fall": falls,
        "removed": removed,
        "persistent_rolls": int(_flag(campaign) and removed),
    }


def fall(
    *,
    height,
    landed_on="none",
    faller_incapacitated_after_hits=None,
    other_incapacitated_after_hits=None,
    next_edge_gap=None,
    reflex=None,
    next_edge_die=None,
):
    """Resolve returned hits via normal hit rules. Supply the resulting injury
    states to evaluate spacing; the lower edge uses its own new check.
    """
    height = _distance(height)
    if landed_on not in ("none", "friendly", "enemy"):
        raise ValueError("Unknown landing occupancy")
    hit = None
    if height >= 3:
        rounded = ceil(height)
        strength, penetration, damage = (3, 0, 1)
        for lower, profile in ((6, (5, -1, 1)), (8, (7, -2, 2)), (10, (9, -3, 3))):
            if rounded >= lower:
                strength, penetration, damage = profile
        hit = {"strength": strength, "penetration": penetration, "damage": damage}
    states = [faller_incapacitated_after_hits, other_incapacitated_after_hits]
    for state in states:
        if state is not None:
            _flag(state)
    restore = False
    if landed_on == "enemy" and True not in states:
        restore = None if None in states else True
    next_check = next_edge_gap is not None and _distance(next_edge_gap) <= 0.5
    return {
        "end_activation": True,
        "suppress_faller": True,
        "hit_faller": hit,
        "suppress_underlying": landed_on != "none",
        "hit_underlying": hit if landed_on != "none" else None,
        "clear_base_overlap_by_shortest_route": landed_on != "none",
        "restore_one_inch_after_hits": restore,
        "check_next_edge": next_check,
        "fall_again": next_check and not _reflex(reflex, next_edge_die),
    }


def pit_floor_shift(
    *, circular_attack, final_center_on_collapse_tile, occupants, campaign, adjudicated_failing_faces=None
):
    """One occupant per unit on the final tile. A failed die uses a supplied D3
    and the board's determination of entry along its path toward the nearest pit.
    """
    _flag(campaign)
    applies = _flag(circular_attack) and _flag(final_center_on_collapse_tile)
    if not applies:
        return {"needs_failure_ruling": False, "units": []}
    ids = _unit_ids([item["unit"] for item in occupants])
    if adjudicated_failing_faces is None and occupants:
        return {"needs_failure_ruling": True, "units": []}
    failed_faces = {d6(face) for face in (adjudicated_failing_faces or [])}
    results = []
    for unit, item in zip(ids, occupants):
        failed = d6(item["die"]) in failed_faces
        moved = _d3(item["shift_d3"]) if failed else 0
        removed = failed and _flag(item["enters_nearest_pit"])
        results.append(
            {
                "unit": unit,
                "toward_nearest_pit_inches": moved,
                "removed": removed,
                "persistent_rolls": int(removed and campaign),
            }
        )
    return {"needs_failure_ruling": False, "units": results}


def barricade_contact(*, community_option, touching_opposite_sides, enemy_gap):
    applies = _flag(community_option) and _flag(touching_opposite_sides) and _distance(enemy_gap) <= 0.5
    return {"engaged_across_barrier": applies, "contact_hit_modifier": -1 if applies else 0}


def site_connector(*, length, spans_wall_width=None, spans_other_impassable=False):
    valid_feature = _flag(spans_other_impassable) or (
        spans_wall_width is not None and _distance(spans_wall_width) == 2
    )
    return {"place_entrances": valid_feature and _distance(length) <= 2}


def traverse_connector(
    *,
    upright_free,
    entry_gap,
    exit_gap,
    nearest_enemy_gap=None,
    overlaps_friendly=False,
    overlaps_obstacle=False,
):
    legal = (
        _flag(upright_free)
        and _distance(entry_gap) <= 1
        and _distance(exit_gap) <= 1
        and (nearest_enemy_gap is None or _distance(nearest_enemy_gap) > 1)
        and not _flag(overlaps_friendly)
        and not _flag(overlaps_obstacle)
    )
    return {"may_place_at_selected_exit": legal}


def standing_contact_state(
    *, touches_opponent, rule_grants_engagement=False, barrier_convention_engages=False
):
    engaged = any([_flag(touches_opponent), _flag(rule_grants_engagement), _flag(barrier_convention_engages)])
    return {"posture": "t.upright_engaged" if engaged else "t.upright_free"}


def suppressed_contact(*, suppressed, enemy_base_touches):
    stands = _flag(suppressed) and _flag(enemy_base_touches)
    return {"posture_change": "t.upright_engaged" if stands else None, "actions_spent": 0}


def designate_impassable(*, board, feature, designated_impassable=False, designated_solid=False):
    if board not in ("walled", "open"):
        raise ValueError("Unknown board type")
    if feature not in ("wall", "closed_door", "open_door", "other"):
        raise ValueError("Unknown terrain feature type")
    fixed = feature == "closed_door" or (board == "walled" and feature == "wall")
    impassable = fixed or _flag(designated_impassable)
    solid = fixed or _flag(designated_solid) or (board == "open" and impassable)
    return {"blocks_ordinary_movement": impassable, "blocks_sight_and_measurement": solid}


def break_contact(
    *,
    reflex,
    die,
    requested_distance,
    maximum_d6=None,
    engaged_enemies=None,
    community_timing=False,
    incapacitated_by_reaction=False,
    allow_reaction_on_failed_withdrawal=None,
):
    """One row per engaged enemy opting into a reaction roll. In the ordinary text
    the relative timing is unspecified. In the compilation option reactions precede
    movement and becoming incapacitated does not reduce withdrawal distance.
    """
    option = _flag(community_timing)
    passed = _reflex(reflex, die)
    distance = min(_distance(requested_distance), d6(maximum_d6)) if passed else 0
    enemies = engaged_enemies or []
    _unit_ids([row["unit"] for row in enemies])
    if allow_reaction_on_failed_withdrawal is not None:
        _flag(allow_reaction_on_failed_withdrawal)
    needs_ruling = not passed and bool(enemies) and allow_reaction_on_failed_withdrawal is None
    may_react = passed or allow_reaction_on_failed_withdrawal is True
    reactions = [row["unit"] for row in enemies if may_react and _reflex(row["reflex"], row["die"])]
    return {
        "passed": passed,
        "withdrawal_allowance_used": distance,
        "reaction_eligible": reactions,
        "needs_failed_withdrawal_ruling": needs_ruling,
        "reaction_order": "before_withdrawal" if option else "unspecified",
        "use_standing_move_despite_injury": option and passed and _flag(incapacitated_by_reaction),
    }


RULES = {
    "m.standing_contact_state": standing_contact_state,
    "m.suppressed_contact": suppressed_contact,
    "m.designate_impassable": designate_impassable,
    "m.break_contact": break_contact,
    "m.ordinary_move": ordinary_move,
    "m.directed_move": directed_move,
    "m.enemy_spacing": enemy_spacing,
    "m.charge_in": charge,
    "m.finish_injured": finish_injured,
    "m.move_to_cover": cover,
    "m.prone_crawl": crawl,
    "m.turn_facing": turn_facing,
    "m.rough_move": rough_move,
    "m.danger_cross": danger_cross,
    "m.climb": climb,
    "m.jump_down": jump_down,
    "m.cross_gap": cross_gap,
    "m.cross_pit": cross_pit,
    "m.edge_test": edge_test,
    "m.fall": fall,
    "m.pit_floor_shift": pit_floor_shift,
    "m.barricade_contact": barricade_contact,
    "m.site_connector": site_connector,
    "m.traverse_connector": traverse_connector,
}
