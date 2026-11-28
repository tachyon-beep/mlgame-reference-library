"""Ordinary activation sequencing, crew eligibility and individual flight.

Sides and units are identified by unique strings. Distances used here are
legal game measurements after accounting for walls and solid structures.
Missing distances give no proximity benefit. All supplied lists retain order.
"""
from .checks import characteristic
from .tables import RULES as SKILL_TABLES


ROUND_STEPS = ("priority", "ready", "flight", "activations", "side_morale", "recovery", "rally")


def round_order(*, completed=None, battle_ended=False):
    """Return the next ordinary step after scenario checks at the proper time."""
    if completed is not None and completed not in ROUND_STEPS:
        raise ValueError("unknown round step")
    if battle_ended:
        return {"next": None, "new_round": False}
    if completed is None or completed == "rally":
        return {"next": "priority", "new_round": True}
    return {"next": ROUND_STEPS[ROUND_STEPS.index(completed) + 1], "new_round": False}


def _ids(values):
    if (not isinstance(values, list) or any(not isinstance(v, str) or not v for v in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected a list of distinct nonempty IDs")
    return values


def ready_board(*, on_board, withheld=None, skip_next_round=None):
    """Restore deployed units' readiness and consume one-round disruption flags."""
    eligible = _ids(on_board)
    exemptions = set(_ids([] if withheld is None else withheld))
    if not exemptions.issubset(eligible):
        raise ValueError("withheld units must be deployed")
    pending = set(_ids([] if skip_next_round is None else skip_next_round))
    result = {"ready": [unit for unit in eligible if unit not in exemptions and unit not in pending]}
    if skip_next_round is not None:
        result["skip_next_round"] = []
    return result


def alternate(*, ready_by_side, side_order, turn, selected=None):
    """Resolve a single ordinary selection from a post-flight ready snapshot.

    The caller resolves the selected unit's full activation and applies side
    effects to the ready snapshot before requesting the next selection.
    """
    _ids(side_order)
    if len(side_order) < 2 or set(ready_by_side) != set(side_order) or turn not in side_order:
        raise ValueError("supply the turn and readiness for every side in play order")
    available = {side: _ids(ready_by_side[side]).copy() for side in side_order}
    _ids([unit for members in available.values() for unit in members])
    offset = side_order.index(turn)
    order = side_order[offset:] + side_order[:offset]
    owner = next((side for side in order if available[side]), None)
    eligible = available[owner].copy() if owner is not None else []
    next_side = owner
    if selected is not None:
        if selected not in eligible:
            raise ValueError("selected unit must be ready on the side due to act")
        available[owner].remove(selected)
        # Offer play to the next side, wrapping to the current side if required.
        start = (side_order.index(owner) + 1) % len(side_order)
        next_side = next((s for s in side_order[start:] + side_order[:start] if available[s]), None)
    return {"side": owner, "eligible": eligible, "activated": selected,
            "ready_by_side": available, "next_side": next_side}


# Action labels are canonical procedure IDs. Target-, item- and terrain-specific
# prerequisites are resolved by the referenced action, independently of its cost.
UPRIGHT_FREE_MENU = {
    "m.ordinary_move": "repeat", "m.charge_in": "double", "m.traverse_connector": "double",
    "m.move_to_cover": "once", "m.shot_declare": "once", "m.shot_aim": "once",
    "m.attack_connector": "once", "m.supply_reload": "repeat", "m.finish_injured": "repeat",
    "m.door_state": "repeat", "m.door_remote": "once", "m.door_force": "once",
    "m.container_open_force": "once", "m.container_open_access": "once", "m.container_carry": "repeat",
}
ACTION_MENUS = {
    "t.upright_free": UPRIGHT_FREE_MENU,
    "t.upright_engaged": {"m.contact_select": "once", "m.break_contact": "once"},
    "t.suppressed": {"m.suppressed_stand": "once", "m.prone_crawl": "double",
                     "m.suppressed_fire": "double", "m.supply_reload": "repeat"},
    "t.incapacitated": {"m.prone_crawl": "double"},
}


def shot_action_kind(action_class):
    kinds = {"t.once_action": "once", "t.repeatable_action": "repeat", "t.double_action": "double"}
    if action_class not in kinds:
        raise ValueError("Supply a firing action class from the glossary")
    return kinds[action_class]


def action_budget(*, posture, remaining=2, spent_once=None, proposed=None, panicked=False,
                  shoot_action_class=None, has_repeat_contact_skill=False):
    """Check one declaration using the posture AFTER the preceding action resolves.

    Supply no proposal to see the available actions, each still subject to its
    own requirements. A specific grant of a free or exceptional action has its
    own procedure outside this ordinary payer. A panic move is compulsory.
    """
    if posture not in ACTION_MENUS or type(remaining) is not int or not 0 <= remaining <= 2:
        raise ValueError("supply one ordinary posture and zero to two remaining slots")
    spent = _ids([] if spent_once is None else spent_once).copy()
    menu = {"m.panic_move": "double"} if panicked else ACTION_MENUS[posture]
    repeat_contact = SKILL_TABLES["m.skill_repeat_contact"](
        has_skill=has_repeat_contact_skill, ordinary_contact_action="m.contact_select" in menu)
    if repeat_contact["applies"]:
        menu = {**menu, "m.contact_select": "repeat"}
    if shoot_action_class is not None and "m.shot_declare" in menu:
        menu = {**menu, "m.shot_declare": shot_action_kind(shoot_action_class)}
    options = [name for name, kind in menu.items() if (2 if kind == "double" else 1) <= remaining
               and (kind != "once" or name not in spent)]
    may_stop = not panicked or remaining == 0
    if proposed is not None and proposed not in options:
        return {"accepted": False, "remaining": remaining, "spent_once": spent,
                "eligible": options, "may_stop": may_stop}
    if proposed is not None:
        kind = menu[proposed]
        remaining -= 2 if kind == "double" else 1
        if kind == "once":
            spent.append(proposed)
    return {"accepted": proposed is not None, "remaining": remaining, "spent_once": spent,
            "eligible": options, "may_stop": not panicked or remaining == 0}


def group_nominate(*, initiator, rank, friendly_ready, distances, nominees,
                   resolution_order, initiator_is_nominee=False):
    """Check the complete group declaration before executing anyone's actions."""
    _ids(friendly_ready)
    _ids(nominees)
    _ids(resolution_order)
    capacity = {"commander": 2, "deputy": 1}.get(rank, 0)
    if initiator_is_nominee or not capacity or initiator not in friendly_ready:
        return {"legal": False, "reason": "ineligible_initiator"}
    if len(nominees) > capacity:
        return {"legal": False, "reason": "capacity_exceeded"}
    for unit in nominees:
        if (unit == initiator or unit not in friendly_ready or unit not in distances
                or not 0 <= distances[unit] <= 3):
            return {"legal": False, "reason": "ineligible_nominee"}
    if set(resolution_order) != {initiator, *nominees}:
        return {"legal": False, "reason": "invalid_order"}
    return {"legal": True, "order": resolution_order.copy(), "cannot_initiate_group": nominees.copy()}


def flight_command(*, rank, passed, recipient_rank, distance=None, friendly=True):
    """Evaluate one recipient against one commander's or deputy's own result."""
    if distance is not None and (type(distance) not in (int, float) or distance < 0):
        raise ValueError("distance must be nonnegative or null for an unavailable route")
    applies = False
    if passed and friendly and distance is not None:
        if rank == "commander":
            applies = distance <= 12
        elif rank == "deputy" and recipient_rank not in ("commander", "deputy"):
            applies = distance <= 6
    return {"automatic": applies}


def flight_checks(*, priority_order, failed_sides, units, distances, dice):
    """Resolve affected deployed units by side and the supplied within-side order.

    Only a rank that passes its own rolled check grants its command benefit.
    A unit already removed is never returned. Include optional numeric
    'modifier' on a unit when a specific effect changes its check.
    """
    _ids(priority_order)
    if not set(_ids(failed_sides)).issubset(priority_order):
        raise ValueError("unknown side in failed_sides")
    _ids([unit["id"] for unit in units])
    if any(unit["side"] not in priority_order for unit in units):
        raise ValueError("every deployed unit needs a participating side")
    passed, fled, automatic, tests = [], [], [], []
    for side in priority_order:
        if side not in failed_sides:
            continue
        sponsors = []
        for unit in units:
            if unit["side"] != side:
                continue
            uid = unit["id"]
            if any(flight_command(rank=rank, passed=True, recipient_rank=unit["rank"],
                                  distance=distances.get(source, {}).get(uid))["automatic"]
                   for source, rank in sponsors):
                automatic.append(uid)
                passed.append(uid)
                continue
            if uid not in dice:
                raise ValueError(f"supply two flight dice for {uid}")
            tests.append(uid)
            checked = characteristic("t.composure", unit["composure"], dice[uid],
                                     roll_modifier=unit.get("modifier", 0))
            if checked["passed"]:
                passed.append(uid)
                if unit["rank"] in ("commander", "deputy"):
                    sponsors.append((uid, unit["rank"]))
            else:
                fled.append(uid)
    return {"passed": passed, "fled": fled, "automatic": automatic, "tests": tests}


RULES = {
    "m.action_budget": action_budget,
    "m.alternate": alternate,
    "m.flight_checks": flight_checks,
    "m.flight_command": flight_command,
    "m.group_nominate": group_nominate,
    "m.ready_board": ready_board,
    "m.round_order": round_order,
}
