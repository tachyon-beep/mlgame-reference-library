"""Priority ties, modified groups and conditional activations on pages 19–22."""
from .activation import _ids, action_budget
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6


def _scores(participants, scores):
    if not isinstance(scores, dict) or set(scores) != set(participants):
        raise ValueError("supply one die for exactly the participants due to roll")
    return {side: d6(scores[side]) for side in participants}


def _rank_group(group, scores):
    """Earlier rolls fix each group's place amongst the other groups."""
    return [[side for side in group if scores[side] == score]
            for score in sorted({scores[side] for side in group}, reverse=True)]


def priority_multiple(*, sides, rounds):
    """Each subsequent round contains only participants still tied for a place."""
    _ids(sides)
    if len(sides) < 3:
        raise ValueError("multiplayer priority requires three or more sides")
    groups = [sides.copy()]
    for rolls in rounds:
        waiting = [side for group in groups if len(group) > 1 for side in group]
        if not waiting:
            raise ValueError("priority order is already determined")
        scores = _scores(waiting, rolls)
        groups = [subgroup for group in groups for subgroup in
                  (_rank_group(group, scores) if len(group) > 1 else [group])]
    tied = [group for group in groups if len(group) > 1]
    return {"order": None if tied else [group[0] for group in groups], "rank_groups": groups,
            "reroll_groups": tied, "holder": groups[0][0] if len(groups[0]) == 1 else None}


def rolloff(*, sides, rounds, tied_pool_reading=None):
    """Only a winner is required. Page 10 leaves the multiplayer retry pool implicit."""
    _ids(sides)
    if len(sides) < 2 or tied_pool_reading not in (None, "all", "tied_highest"):
        raise ValueError("supply competing sides and a recognized tie reading")
    contestants = sides.copy()
    for index, rolls in enumerate(rounds):
        scores = _scores(contestants, rolls)
        highest = _rank_group(contestants, scores)[0]
        if len(highest) == 1:
            if index + 1 != len(rounds):
                raise ValueError("roll-off was already won")
            return {"winner": highest[0], "rolls_used": index + 1}
        if len(highest) < len(sides) and tied_pool_reading is None:
            return {"request": "tied_pool_reading", "tied_highest": highest, "all": sides.copy(),
                    "rolls_used": index + 1}
        contestants = sides.copy() if tied_pool_reading == "all" else highest
    return {"request": "roll_off_dice", "participants": contestants, "rolls_used": len(rounds)}


def _within_three(distances, unit):
    gap = distances.get(unit)
    if gap is None:
        return False
    if type(gap) not in (int, float) or not gap >= 0:
        raise ValueError("supply a nonnegative distance or null for no route")
    return gap <= 3


def _group(*, initiator, rank, friendly_ready, distances, nominees, resolution_order,
           relay_distances, skill, initiator_is_nominee, extra_capacity):
    _ids(friendly_ready)
    _ids(nominees)
    _ids(resolution_order)
    base = {"commander": 2, "deputy": 1}.get(rank, 0)
    if _flag(initiator_is_nominee) or initiator not in friendly_ready or not (skill or base):
        return {"legal": False, "reason": "ineligible_initiator"}
    limit = base + int(skill) + int(_flag(extra_capacity))
    if len(nominees) > limit:
        return {"legal": False, "reason": "capacity_exceeded", "limit": limit}
    for unit in nominees:
        if unit == initiator or unit not in friendly_ready:
            return {"legal": False, "reason": "ineligible_nominee"}
        if not _within_three(distances, unit) and not _within_three(relay_distances, unit):
            return {"legal": False, "reason": "out_of_range"}
    if set(resolution_order) != {initiator, *nominees}:
        return {"legal": False, "reason": "invalid_order"}
    return {"legal": True, "limit": limit, "order": resolution_order.copy(),
            "cannot_initiate_group": nominees.copy()}


def relay_group_range(*, initiator, rank, friendly_ready, distances, relay_distances,
                      nominees, resolution_order, initiator_is_nominee=False,
                      extra_capacity=False):
    """Relay distances are measured from the candidates, independently of the initiator."""
    return _group(initiator=initiator, rank=rank, friendly_ready=friendly_ready,
                  distances=distances, nominees=nominees, resolution_order=resolution_order,
                  relay_distances=relay_distances, skill=False, initiator_is_nominee=initiator_is_nominee,
                  extra_capacity=extra_capacity)


def rank_group_activation(*, initiator, rank, friendly_ready, distances, nominees,
                          resolution_order, initiator_is_nominee=False, relay_distances=None,
                          extra_capacity=False):
    """The skill holder may initiate a group even when its ordinary rank lacks that ability.

    For an ordinary bearer, the two printed rules respectively say 'as if' a deputy
    and specify a commander or deputy. A distant nomination relying on that
    combination needs a table reading.
    """
    relays = relay_distances or {}
    if rank not in ("commander", "deputy"):
        in_range_only = _group(initiator=initiator, rank=rank, friendly_ready=friendly_ready,
                               distances=distances, nominees=nominees, resolution_order=resolution_order,
                               relay_distances={}, skill=True, initiator_is_nominee=initiator_is_nominee,
                               extra_capacity=extra_capacity)
        if in_range_only.get("reason") == "out_of_range" and relays:
            extended = _group(initiator=initiator, rank=rank, friendly_ready=friendly_ready,
                              distances=distances, nominees=nominees, resolution_order=resolution_order,
                              relay_distances=relays, skill=True, initiator_is_nominee=initiator_is_nominee,
                              extra_capacity=extra_capacity)
            if extended["legal"]:
                return {"unresolved": "relay_with_borrowed_rank",
                        "rank_only": in_range_only, "as_deputy": extended}
        return in_range_only
    return _group(initiator=initiator, rank=rank, friendly_ready=friendly_ready,
                  distances=distances, nominees=nominees, resolution_order=resolution_order,
                  relay_distances=relays, skill=True, initiator_is_nominee=initiator_is_nominee,
                  extra_capacity=extra_capacity)


def suppressed_stand(*, posture, facing, remaining=2, spent_once=None, panicked=False):
    action = "m.suppressed_stand"
    budget = action_budget(posture=posture, remaining=remaining, spent_once=spent_once,
                           proposed=action, panicked=panicked)
    if not budget["accepted"]:
        return {"legal": False, "posture": posture, "remaining": remaining}
    return {"legal": True, "posture": "t.upright_free", "facing": facing,
            "remaining": budget["remaining"], "spent_once": budget["spent_once"]}


def suppressed_fire(*, posture, remaining=2, panicked=False):
    """Resolve declaration. The ordinary hit procedure applies other relevant modifiers."""
    budget = action_budget(posture=posture, remaining=remaining, proposed="m.suppressed_fire",
                           panicked=panicked)
    if not budget["accepted"]:
        return {"legal": False, "posture": posture, "remaining": remaining}
    return {"legal": True, "posture": posture, "remaining": budget["remaining"], "arc_degrees": 360,
            "hit_modifier": -2, "next": "m.shot_declare"}


def unstable_activation(*, die, owner, opponents, panicked=False, take_control=True,
                        control_rounds=None, tied_pool_reading=None, resolve=None, resolve_faces=None):
    """End-check dice on 5–6 are resolved after the ordinary activation has completed."""
    _ids([owner, *_ids(opponents)])
    if not opponents:
        raise ValueError("supply at least one opposing side")
    face = d6(die)
    if face <= 2:
        if _flag(panicked):
            return {"outcome": "flee", "on_board": False}
        return {"outcome": "new_panic", "panicked": True, "next": "m.panic_trigger"}
    if face <= 4:
        controller = opponents[0]
        if len(opponents) > 1:
            result = rolloff(sides=opponents, rounds=control_rounds or [],
                             tied_pool_reading=tied_pool_reading)
            if "winner" not in result:
                return {"outcome": "choose_controller", "roll_off": result}
            controller = result["winner"]
        elif not _flag(take_control):
            controller = owner
        return {"outcome": "temporary_control", "controller": controller,
                "counts_as_side_during_activation": controller, "side_after_activation": owner}
    if resolve_faces is None:
        return {"outcome": "ordinary_activation", "after_activation": "test_resolve"}
    check = characteristic("t.resolve", resolve, resolve_faces)
    return {"outcome": "ordinary_activation", "end_check": check, "unstable": not check["passed"]}


RULES = {"m.priority_multiple": priority_multiple, "m.rolloff": rolloff,
         "m.relay_group_range": relay_group_range, "m.skill_rank_group_activation": rank_group_activation,
         "m.suppressed_stand": suppressed_stand, "m.suppressed_fire": suppressed_fire,
         "m.unstable_activation": unstable_activation}
