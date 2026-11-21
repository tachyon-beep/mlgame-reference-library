"""Tabletop condition, follow-up attack and activation procedures with supplied dice.

For displacement, distances represent the first physical contact on the actual
path of the base. A failed edge check delegates vertical travel and its effects
to the separate falling procedure.
"""
from copy import deepcopy
from .cachebattle import _flag
from .combat_core import _distance, _indexed
from .impact import UPRIGHT_FREE, _integer, _posture
from .rounds import d6
from .profile_catalogue import RULES as CATALOGUE


def attach_marked_effect(posture, unit_markers, item_markers, marker, item=None,
                         reminder="record", repeat_policy=None):
    """Attach a reminder to one subject; defer same-marker repeats to the granting rule."""
    _posture(posture)
    if not isinstance(marker, str) or not marker or reminder not in ("record", "beside_unit"):
        raise ValueError("Supply a marker identifier and reminder location")
    units = list(unit_markers)
    items = deepcopy(item_markers)
    selected = units if item is None else items.setdefault(item, [])
    if marker in selected and repeat_policy is None:
        return {"request": "apply_effect_specific_repeat_rule", "subject": "unit" if item is None else item}
    if repeat_policy not in (None, "add_another", "retain_one"):
        raise ValueError("Unknown effect-specific repeat policy")
    if marker not in selected or repeat_policy == "add_another":
        selected.append(marker)
    return {"posture": posture, "unit_conditions": units, "item_conditions": items, "reminder": reminder}


def _command_allowed(posture, knows_skill, slots, friendly, distance):
    _posture(posture)
    _integer(slots, "slots", 0)
    return (posture == UPRIGHT_FREE and _flag(knows_skill) and slots >= 2
            and _flag(friendly) and _distance(distance) <= 6)


def direct_actions(posture, knows_skill, slots, friendly, distance, recipient_ready, accept=True):
    allowed = _command_allowed(posture, knows_skill, slots, friendly, distance)
    return {"allowed": allowed, "actor_slots_remaining": slots - 2 * int(allowed),
            "immediate_actions_available": 2 if allowed and _flag(accept) else 0,
            "recipient_ready": _flag(recipient_ready)}


def signal_arc(posture, knows_skill, slots, friendly, distance, accept, composure=None, faces=None):
    allowed = _command_allowed(posture, knows_skill, slots, friendly, distance)
    attempt = allowed and _flag(accept)
    passed = False
    if attempt:
        if not isinstance(faces, list) or len(faces) != 2:
            raise ValueError("The recipient's composure check needs two D6")
        _integer(composure, "composure", 1)
        passed = sum(d6(face) for face in faces) >= composure
    elif faces is not None:
        raise ValueError("Without a check there are no dice to resolve")
    return {"allowed": allowed, "actor_slots_remaining": slots - 2 * int(allowed), "check_taken": attempt,
            "new_arc_degrees": 360 if passed else None, "expires": "this_round_final_phase" if passed else None}


def single_move_limit(enemy, distance, visible, already_activated, ability_succeeded):
    eligible = _flag(enemy) and _distance(distance) <= 9 and _flag(visible) and not _flag(already_activated)
    applied = eligible and _flag(ability_succeeded)
    return {"eligible": eligible, "allowed_actions": ["m.ordinary_move"] if applied else None,
            "maximum_actions": 1 if applied else None, "expires": "this_round_end" if applied else None}


def flash_effect(ready, reflex, face, modifier=0):
    """On a hit; a failed test restricts attacks, while other actions remain governed normally."""
    _integer(reflex, "reflex target", 1)
    _integer(modifier, "reflex roll modifier")
    failed = d6(face) + modifier < reflex
    was_ready = _flag(ready)
    return {"wound_roll": False, "disrupted": failed, "ready": was_ready and not failed,
            "skip_next_round_readiness": failed and not was_ready,
            "attacks_before_next_activation": "reaction_only" if failed else "ordinary",
            "required_natural_reaction_hit": 6 if failed else None}


def impact_displacement_trait(strength, damage, hit_result=None, circle_face=None,
                              centres_coincide=False, scatter_direction=None,
                              blocking_distance=None, edge_at=None, reflex=None, reflex_face=None,
                              contact_attack=False, across_barricade=False, choose_follow=False,
                              reflex_modifier=0):
    """Resolve one actual hit. Pass a modified hit result or a separate raw circular D6.

    blocking_distance is the first obstruction by a unit or impassable feature.
    edge_at is the distance where part of the moving base first reaches an edge.
    When the target falls, the caller adjudicates whether remaining in contact is possible.
    """
    _integer(strength, "recipient strength", 1)
    _integer(damage, "attack damage", 0)
    if (hit_result is None) == (circle_face is None):
        raise ValueError("Provide either the ordinary hit result or the circular comparison die")
    if circle_face is not None:
        compared = d6(circle_face)
    else:
        _integer(hit_result, "hit result")
        compared = hit_result
    if compared < strength:
        return {"triggered": False, "damage": damage, "move_inches": 0}
    circle = circle_face is not None
    direction = "away_from_centre" if circle else "away_from_attacker"
    if circle and _flag(centres_coincide):
        if not isinstance(scatter_direction, str) or not scatter_direction:
            return {"triggered": True, "request": "scatter_direction"}
        direction = scatter_direction
    block = None if blocking_distance is None else _distance(blocking_distance)
    edge = None if edge_at is None else _distance(edge_at)
    travel = 1 if block is None else min(block, 1)
    crosses = edge is not None and edge < travel
    fell = False
    if crosses:
        _integer(reflex, "reflex target", 1)
        _integer(reflex_modifier, "reflex roll modifier")
        fell = d6(reflex_face) + reflex_modifier < reflex
        travel = edge
    blocked = not crosses and block is not None and block < 1
    may_follow = _flag(contact_attack) and not _flag(across_barricade) and travel > 0
    return {"triggered": True, "damage": damage + int(blocked), "move_inches": travel, "direction": direction,
            "edge_test": crosses, "fall": fell, "follow_requested": may_follow and _flag(choose_follow)}


def item_mode_example(distance, source_profile="worked_battle"):
    profiles = {"worked_battle": "m.profile_catalogue_long_easy_supply",
                "printed_example": "m.profile_catalogue_long_burst_options"}
    if source_profile not in profiles:
        raise ValueError("Choose worked_battle (page 57) or printed_example (page 9)")
    selected = CATALOGUE[profiles[source_profile]]("standard", distance)
    row = selected["profile"]
    result = {"band": selected["range_band"], "accuracy": selected["hit_modifier"],
              "automatic_miss": selected["range_band"] is None, "strength": row["strength"],
              "penetration": row["penetration"], "damage": row["damage"], "supply_target": row["ammo_target"]}
    if source_profile == "printed_example":
        result["variable_hit_dice"] = row["rapid_fire_dice"]
    else:
        result["reload_rule"] = "m.automatic_reload"
    return result


def random_visible_recipient(units, draw_index=None):
    """Use a supplied uniform zero-based draw on eligible units in the caller's stable order."""
    _indexed(units)
    eligible = [u["id"] for u in units if _flag(u["eligible"]) and _flag(u["visible"])]
    if not eligible:
        return {"pool": [], "selected": None}
    if draw_index is None:
        return {"pool": eligible, "request": "uniform_index", "upper_exclusive": len(eligible)}
    _integer(draw_index, "draw index", 0)
    if draw_index >= len(eligible):
        raise ValueError("Draw index outside the eligible pool")
    return {"pool": eligible, "selected": eligible[draw_index]}


def temporary_reflex_reduction(reflex, during_current_round=True):
    """Supply the recipient's unaffected rating when recomputing after the expiry."""
    _integer(reflex, "reflex target", 1)
    active = _flag(during_current_round)
    return {"reflex": min(6, reflex + 2) if active else reflex,
            "expires": "this_round_end" if active else None}


def upgrade_injury_face(injury_faces, resistance, attempt, face=None, selected_index=None):
    """Keep rolled face values for verification. Change only the chosen interpreted result."""
    _integer(resistance, "recipient resistance", 1)
    faces = [d6(n) for n in injury_faces]
    if not faces:
        raise ValueError("An injury roll needs at least one die")
    results = ["minor" if n <= 2 else "incapacitated" if n <= 5 else "removed" for n in faces]
    can_change = False
    if _flag(attempt):
        roll = d6(face)
        can_change = roll == 6 or roll >= resistance
    elif face is not None:
        raise ValueError("Declining the check consumes no die")
    if selected_index is not None:
        _integer(selected_index, "injury index", 0)
        if not can_change or selected_index >= len(results) or results[selected_index] != "minor":
            raise ValueError("Only a minor injury can be upgraded after a successful check")
        results[selected_index] = "incapacitated"
    return {"check_succeeded": can_change, "injury_faces": faces, "results": results}


RULES = {"m." + fn.__name__: fn for fn in (attach_marked_effect, direct_actions, flash_effect,
          impact_displacement_trait, item_mode_example, random_visible_recipient, signal_arc,
          single_move_limit, temporary_reflex_reduction, upgrade_injury_face)}
