"""Door state for either board. Distances and feasible placements are tabletop observations."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .impact import UPRIGHT_FREE, UPRIGHT_ENGAGED, injury_outcome, impact_wound
from .rounds import d6


def state(opened=False, locked=False, wounds=4):
    if _count(wounds) > 4:
        raise ValueError("A door starts with four wounds")
    return {"opened": _flag(opened), "locked": _flag(locked), "wounds": wounds}


def site_controls(*, placements):
    if not placements:
        return {"valid": True, "locked": False}
    if len(placements) != 2:
        return {"valid": False}
    sides = set()
    for p in placements:
        if not _flag(p["touches_wall"]) or _distance(p["door_gap"]) > 1:
            return {"valid": False}
        sides.add(p["side"])
    return {"valid": True, "locked": True} if sides == {"a", "b"} else {"valid": False}


def door_state(*, stage, door=None, opened=False, locked=False, posture=None, door_gap=None,
               defending_with_codes=False, codes_clear_lock=None):
    if stage == "setup":
        return state(opened, locked)
    before = state(**door)
    if stage == "inspect":
        blocks = bool(before["wounds"]) and not before["opened"]
        return {"present": bool(before["wounds"]), "blocks_movement": blocks,
                "blocks_sight": blocks, "blocks_measurement": blocks}
    if stage != "operate":
        raise ValueError("Unknown door state operation")
    if not before["wounds"] or posture != UPRIGHT_FREE or _distance(door_gap) > 1:
        return {"legal": False, "door": before}
    if before["locked"] and not _flag(defending_with_codes):
        return {"legal": False, "door": before}
    after = {**before, "opened": not before["opened"]}
    if before["locked"] and after["opened"]:
        if codes_clear_lock is None:
            return {"legal": True, "unresolved": "whether_codes_clear_lock"}
        after["locked"] = not _flag(codes_clear_lock)
    return {"legal": True, "door": after, "check_occupants": not after["opened"]}


def door_force(*, door, posture, base_contact, strength, other_friendly_contacts, face=None):
    before = state(**door)
    if not before["wounds"] or before["opened"] or not before["locked"] or posture != UPRIGHT_FREE or not _flag(base_contact):
        return {"legal": False, "door": before}
    total = d6(face) + _count(strength) + 2 * _count(other_friendly_contacts)
    after = {**before, "opened": True, "locked": False} if total >= 9 else before
    return {"legal": True, "total": total, "door": after}


def door_remote(*, door, posture, terminal_gap, linked, reasoning, faces=None):
    before = state(**door)
    if not before["wounds"] or posture != UPRIGHT_FREE or not _flag(linked) or _distance(terminal_gap) > 1:
        return {"legal": False, "door": before}
    check = characteristic("t.reasoning", reasoning, faces, roll_modifier=-2)
    if not check["passed"]:
        return {"legal": True, "passed": False, "door": before}
    after = {**before, "opened": not before["opened"]}
    if after["opened"]:
        after["locked"] = False
    return {"legal": True, "passed": True, "door": after, "check_occupants": not after["opened"]}


def passage_attack(*, door, strength=None, wound_face=None, damage=None):
    before = state(**door)
    if not before["wounds"] or before["opened"]:
        return {"eligible": False, "door": before}
    check = impact_wound(strength, 5, wound_face)
    remaining = max(0, before["wounds"] - _count(damage)) if check["wounded"] else before["wounds"]
    return {"eligible": True, "automatic_hit": True, **check, "door": {**before, "wounds": remaining}}


def door_collision(*, posture, in_opening, reflex=None, face=None, escapes=(), chosen=None,
                   resistance=None, injury_dice=None, displacements=(), centred=False, random_side=None):
    """Candidate endpoints already clear the opening and satisfy ordinary terrain constraints.

    Each endpoint has a unique id, measured travel and whether it is within one inch
    of an enemy. Forced endpoints also identify the side of the opening (a or b).
    """
    if posture not in (UPRIGHT_FREE, UPRIGHT_ENGAGED) or not _flag(in_opening):
        return {"affected": False}
    if characteristic("t.reflex", reflex, [face])["passed"]:
        legal = [p["id"] for p in escapes if _distance(p["distance"]) <= 2 and not _flag(p["near_enemy"])]
        if legal:
            if chosen is None:
                return {"choose_escape": legal}
            if chosen not in legal:
                raise ValueError("Escape must clear the door within two inches and avoid nearby enemies")
            return {"escape_to": chosen}
    if injury_dice is None:
        return {"request": "injury_faces", "count": 3}
    if len(injury_dice) != 3:
        raise ValueError("Door collision requires an injury roll with damage three")
    injury = injury_outcome(posture, resistance, injury_dice)
    if injury["removed"]:
        return {"injury": injury}
    legal = [p for p in displacements if not _flag(p["near_enemy"])] or list(displacements)
    if not legal:
        return {"injury": injury, "request": "measured_displacements"}
    if _flag(centred) and len({p["side"] for p in legal}) > 1:
        if random_side is None:
            return {"injury": injury, "request": "random_door_side"}
        legal = [p for p in legal if p["side"] == random_side]
        if not legal:
            raise ValueError("Unknown random side")
    shortest = min(_distance(p["distance"]) for p in legal)
    return {"injury": injury, "shortest_destinations": [p["id"] for p in legal if p["distance"] == shortest]}


RULES = {"m.door_state": door_state, "m.site_access_controls": site_controls,
         "m.door_force": door_force, "m.door_remote": door_remote, "m.passage_attack": passage_attack,
         "m.door_collision": door_collision}
