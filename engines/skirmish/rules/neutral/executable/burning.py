"""Ordinary burning on units, resolved with supplied dice and board measurements.

Activation has two explicit stages. First request the immediate hit, identified
by its strength, penetration and damage. Resolve it through the ordinary hit
pipeline or the recipient's overriding profile, including any triggered fall
or removal. Then supply the resulting posture to resolve movement. A null
posture at this stage means removed. This keeps equipment-specific protections
and other consequences of that hit in their owning procedures.

Supply the movement bearing read from the directional die in degrees. Measure
distances along that ray to the first solid contact and the first enemy's
one-inch exclusion boundary. For each platform edge, supply the distance along
the ray at which the mover first enters the half-inch risk zone, and optionally
the distance at which the base reaches the edge itself. Beyond that distance
the fall is automatic. Landing, fall damage and collision effects belong to
m.fall. Separate profiles can restrict or replace the ordinary activation.
"""

from math import isfinite

from .impact import INCAPACITATED, POSTURES, SUPPRESSED, UPRIGHT_ENGAGED, UPRIGHT_FREE
from .rounds import d6


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")


def _distance(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("Expected a finite nonnegative distance in inches")
    return value


def burn_apply(*, hit, on_board, die=None, already_burning=False, inorganic=False,
               use_community_immunity=False):
    """pp16,85. Test only after the triggering attack has finished resolving."""
    for flag in (hit, on_board, already_burning, inorganic, use_community_immunity):
        _flag(flag)
    if not hit or not on_board or (inorganic and use_community_immunity):
        if die is not None:
            raise ValueError("This recipient does not take an application roll")
        return {"tested": False, "applied": False, "burning": already_burning and on_board}
    applied = d6(die) >= 4
    return {"tested": True, "applied": applied, "burning": applied or already_burning}


def _fall_at(edges, travel, reflex):
    """Resolve encountered edges in travel order, stopping at the first fall."""
    encounters = []
    for edge in edges:
        near = _distance(edge["near_at_in"])
        boundary = edge.get("edge_at_in")
        if boundary is not None and _distance(boundary) < near:
            raise ValueError("An edge boundary cannot precede its risk zone")
        if travel < near:
            continue
        if boundary is not None and travel > boundary:
            encounters.append((boundary, "crossed", edge))
        else:
            encounters.append((near, "near", edge))
    for distance, kind, edge in sorted(encounters, key=lambda event: event[0]):
        if kind == "crossed":
            return distance
        if type(reflex) is not int or reflex < 1:
            raise ValueError("A near-edge check requires the unit's reflex target")
        face = d6(edge["reflex_die"])
        rail_bonus = int(_distance(edge.get("railing_height_in", 0)) >= 0.5)
        if face == 1 or face + rail_bonus < reflex:
            return distance
    return None


def burn_activation(*, stage="opening_hit", posture="unresolved", movement_dice=None, bearing_degrees=None,
                    solid_contact_in=None, enemy_limit_in=None, edges=None, reflex=None,
                    end_suppressed=False, drop_edge=None):
    """pp16,29,85. For stage='after_hit', pass the resolved posture of the bearer.

    The mover may choose to drop after finishing a move. Engaged and incapacitated
    recipients make the clearance attempt without moving. If a fall occurs, apply
    m.fall at the returned distance. When voluntarily dropping within half an inch
    of a ledge, drop_edge supplies that posture-change reflex die and any railing
    height. A fall ends activation before clearance.
    """
    if stage == "opening_hit":
        return {"next": "resolve_hit", "strength": 3, "penetration": -1, "damage": 1,
                "resume_stage": "after_hit"}
    if stage != "after_hit":
        raise ValueError("Expected stage opening_hit or after_hit")
    _flag(end_suppressed)
    if posture is None or posture in (UPRIGHT_ENGAGED, INCAPACITATED):
        if movement_dice is not None or bearing_degrees is not None or end_suppressed:
            raise ValueError("Removed and stationary recipients do not make a burn move")
        if posture is None:
            return {"posture": None, "moved_in": 0, "next": None, "clearance": "unavailable"}
        return {"posture": posture, "moved_in": 0, "next": "m.burn_condition_clear", "clearance": "required"}
    if posture not in (UPRIGHT_FREE, SUPPRESSED):
        raise ValueError("Expected the on-board posture after the opening hit")
    if not isinstance(movement_dice, list) or len(movement_dice) != 2:
        raise ValueError("Compulsory movement requires two D6 faces")
    if type(bearing_degrees) not in (int, float) or not isfinite(bearing_degrees) or not 0 <= bearing_degrees < 360:
        raise ValueError("Supply the bearing read from the directional die in [0, 360)")
    travel = sum(d6(face) for face in movement_dice)
    for limit in (solid_contact_in, enemy_limit_in):
        if limit is not None:
            travel = min(travel, _distance(limit))
    fall_at = _fall_at([] if edges is None else edges, travel, reflex)
    if drop_edge is not None and not end_suppressed:
        raise ValueError("A drop-edge check requires a voluntary drop")
    if fall_at is None and drop_edge is not None:
        fall_at = _fall_at([{**drop_edge, "near_at_in": travel, "edge_at_in": None}], travel, reflex)
    moved = {"stood_for_free": posture == SUPPRESSED, "bearing_degrees": bearing_degrees}
    if fall_at is not None:
        return {**moved, "posture": SUPPRESSED, "moved_in": fall_at, "next": "m.fall",
                "clearance": "unavailable"}
    return {**moved, "posture": SUPPRESSED if end_suppressed else UPRIGHT_FREE,
            "moved_in": travel, "next": "m.burn_condition_clear", "clearance": "optional"}


def burn_clear(*, posture, others, die):
    """pp16,85. others lists distinct units other than the bearer at check time.

    Each member supplies friendly, posture and distance_in after movement.
    Only friendly upright free units within one inch contribute.
    """
    if posture not in POSTURES or not isinstance(others, list):
        raise ValueError("Provide the affected unit's posture and other nearby units")
    helpers = 0
    for unit in others:
        _flag(unit["friendly"])
        if unit["posture"] not in POSTURES:
            raise ValueError("Supply on-board units only")
        distance = _distance(unit["distance_in"])
        if unit["friendly"] and unit["posture"] == UPRIGHT_FREE and distance <= 1:
            helpers += 1
    posture_bonus = 2 if posture in (SUPPRESSED, INCAPACITATED) else 0
    total = d6(die) + helpers + posture_bonus
    return {"helper_bonus": helpers, "posture_bonus": posture_bonus, "total": total, "burning": total < 6}


RULES = {
    "m.burn_condition_apply": burn_apply,
    "m.burn_condition_activation": burn_activation,
    "m.burn_condition_clear": burn_clear,
}
