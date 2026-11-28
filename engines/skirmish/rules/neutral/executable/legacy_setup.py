"""Earlier area-campaign custody, deployment, board and card rules."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag, _side
from .holdings import _roll
from .n147 import _rolloff
from .rounds import d6


def custody(*, sole_side_present, removed, faces=None, draws=None):
    if not _flag(sole_side_present):
        return {"capture": None}
    if faces is None:
        return {"request": "two_d6"}
    total = _roll(faces, 2) + len(removed)
    if total < 13:
        return {"total": total, "capture": None}
    remaining = list(removed)
    for unit in _unit_ids([] if draws is None else draws):
        if unit not in remaining:
            raise ValueError("Supply draws without replacement from the removed opponents")
        remaining.remove(unit)
        if any(61 <= code <= 65 for code in removed[unit]):
            continue
        if 66 in removed[unit]:
            return {"total": total, "unresolved": "selected_member_already_dead", "unit": unit}
        return {"total": total, "capture": unit}
    if remaining:
        return {"total": total, "request": "random_casualty", "pool": remaining}
    return {"total": total, "capture": None}


def rescue(*, still_held, meeting_holder, choose_rescue, previously_declined=False):
    if not _flag(still_held):
        return {"override": False, "sale_permitted_after_battle": False}
    meeting = _flag(meeting_holder)
    override = meeting and _flag(choose_rescue)
    return {"override": override, "sale_permitted_after_battle": _flag(previously_declined) or (meeting and not override)}


def layout(*, encounter_override, joint_alternative):
    if _flag(joint_alternative):
        return {"layout": "agreed_alternative"}
    return {"layout": "encounter_instructions" if _flag(encounter_override) else "historical_default"}


def tiles(*, placed, defender=None, pairs=None, event, attached_fraction=None, spans=None):
    count = _count(placed)
    if event == "starting_side":
        first = _side(defender) if defender is not None else _rolloff(pairs)
        return {"first": first} if first is not None else {"request": "roll_off_pair"}
    if event == "stop":
        return {"may_stop": count >= 3, "opponent_optional_final_tiles": int(count >= 3)}
    if event != "place" or len(spans) != 2:
        raise ValueError("Supply the new board dimensions in tiles")
    return {"permitted": all(0 < _distance(v) <= 4 for v in spans)
            and (count == 0 or 0.5 <= _distance(attached_fraction) <= 1)}


def container(*, stage, edge_distance, other_distances, extra_face=None):
    if stage not in {"first", "second", "extra"}:
        raise ValueError("Unknown placement stage")
    if stage == "second" and len(other_distances) != 1:
        raise ValueError("Measure to the first container")
    return {"may_place": (stage != "extra" or d6(extra_face) >= 4)
            and _distance(edge_distance) > 6 and all(_distance(v) > 12 for v in other_distances)}


def restricted_card(*, board, rule_id, random_draw):
    if board not in {"walled", "open"}:
        raise ValueError("Unknown board format")
    allowed = board == "walled" or rule_id not in {"m.card_remote_door", "m.card_new_connector"}
    return {"permitted_by_exception": allowed, "discard_and_replace": not allowed and _flag(random_draw)}


def deploy(*, winner_keeps, pairs, distances, opposite_edges):
    winner = _rolloff(pairs)
    if winner is None:
        return {"request": "roll_off_pair"}
    priority = winner if _flag(winner_keeps) else 1 - winner
    if len(distances) != 2:
        raise ValueError("Supply each side's crew distances from its chosen edge")
    return {"deployment_order": [priority, 1-priority], "first_round_priority": priority,
            "legal": _flag(opposite_edges) and all(_distance(v) <= 12 for side in distances for v in side)}


RULES = {"m.legacy_setup_" + fn.__name__: fn for fn in
         (custody, rescue, layout, tiles, container, restricted_card, deploy)}
