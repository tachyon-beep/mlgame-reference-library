"""Portable objectives. The board supplies measured ranges, traversable paths and secret setup."""

from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .guarded import reveal
from .impact import UPRIGHT_FREE
from .n008x import ordinary_move
from .n147 import _rolloff
from .rounds import d6


def default_placement(*, special_setup=False, roll_pairs=None, edge_distances=None):
    if _flag(special_setup):
        return {"use_default": False}
    first = _rolloff(roll_pairs)
    if first is None:
        return {"request": "roll_off"}
    order = [first, 1 - first]
    if edge_distances is None:
        return {"order": order, "one_per_side": True}
    if len(edge_distances) != 2:
        raise ValueError("Supply one nearest-edge distance per participant")
    allowed = [_distance(gap) > 6 for gap in edge_distances]
    return {"order": order, "legal_by_side": allowed, "legal": all(allowed)}


def _can_open(posture, gap, closed, guarded, attacker):
    return (posture == UPRIGHT_FREE and _distance(gap) <= 1 and _flag(closed)
            and (not _flag(guarded) or _flag(attacker)))


def open_access(*, posture, gap, reasoning, faces=None, closed=True, guarded=False, attacker=None):
    if not _can_open(posture, gap, closed, guarded, attacker):
        return {"legal": False}
    if faces is None:
        return {"request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces)
    return {"legal": True, "check": check, "opened": check["passed"]}


def open_force(*, posture, gap, strength, face=None, closed=True, guarded=False, attacker=None):
    if not _can_open(posture, gap, closed, guarded, attacker):
        return {"legal": False}
    if face is None:
        return {"request": "d6"}
    total = d6(face) + _count(strength)
    return {"legal": True, "total": total, "opened": total >= 6}


def contents(*, forced=False, face=None, currency_face=None, guarded=False, attacker=None,
             secret=None):
    """Call after a successful opening. Predetermined containers consume no contents die."""
    if _flag(guarded):
        if not _flag(attacker):
            return {"opened": False}
        if secret is None:
            return {"request": "reveal_preassigned_contents"}
        result = reveal(True, secret)
        if result["trigger_hazard"]:
            result["next"] = "m.container_hazard_proximity"
        return result
    if face is None:
        return {"request": "contents_d6"}
    result = max(1, d6(face) - int(_flag(forced)))
    if result == 1:
        return {"result": result, "replace_with": "hazard", "next": "m.container_hazard_proximity",
                "unresolved": "whether_creation_beside_opener_counts_as_approach"}
    if result <= 3:
        if currency_face is None:
            return {"result": result, "request": "currency_d6"}
        return {"result": result, "currency_to_opening_side": d6(currency_face),
                "replacement": "unspecified"}
    return {"result": result, "replace_with": "supply_cache"}


def carry(*, posture, gap, object_kind, movement, segments, facing):
    if object_kind not in ("container", "supply_cache") or posture != UPRIGHT_FREE or _distance(gap) > 1:
        return {"legal": False}
    move = ordinary_move(movement=movement, segments=segments, facing=facing)
    return {"legal": True, "move": move, "place_in_base_contact_at_move_end": object_kind}


def cache_use(*, gap, declare_bonus=False, ignore_scarce_on_reload=False, natural_face=None):
    """Return modifiers for the supply procedure and resolve exhaustion on its raw die."""
    near = _distance(gap) <= 1
    bonus = near and _flag(declare_bonus)
    ignore = near and _flag(ignore_scarce_on_reload)
    result = {"supply_modifier": 2 if bonus else 0, "ignore_restriction": ignore, "remove_cache": False}
    if bonus or ignore:
        if natural_face is None:
            return {**result, "request": "unmodified_supply_check_face"}
        result["remove_cache"] = d6(natural_face) == 6
    return result


RULES = {
    "m.default_containers": default_placement,
    "m.container_open_access": open_access,
    "m.container_open_force": open_force,
    "m.container_open_result": contents,
    "m.container_carry": carry,
    "m.supply_cache_use": cache_use,
}
