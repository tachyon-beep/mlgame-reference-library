"""Open-board centre encounter. Side 0 attacks and side 1 defends."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _d3


def terrain(*, kind, distance_to_centre, defender_places_all_scatter):
    """Check the local exception after the participants classify the feature."""
    if kind not in ("large", "scatter"):
        raise ValueError("supply the agreed size class")
    exclusive = _flag(defender_places_all_scatter)
    distance = _distance(distance_to_centre)
    return {"permitted": kind == "scatter" or distance > 12,
            "placement_order": "defender_only" if kind == "scatter" and exclusive else "normal",
            "defender_zone_radius": 6}


def crews(*, available_attackers, chosen_attackers, shuffled_defenders, die):
    """The input deck contains one randomly configured card per eligible defender."""
    eligible = set(_unit_ids(available_attackers))
    chosen = _unit_ids(chosen_attackers)
    if not set(chosen) <= eligible:
        raise ValueError("selected attacker unavailable")
    deck = _unit_ids(shuffled_defenders)
    count = _d3(die) + 5
    if len(deck) < count:
        return {"unresolved": "fewer_eligible_defenders_than_requested", "requested": count}
    return {"attackers": chosen.copy(), "defenders": deck[:count]}


def deployment(*, defender_order, defender_dice, first_centre_distances, attacker_sightlines,
               late_engaged):
    """Resolve the three deployment steps.

    Each attacker's sightlines are keyed by *all* initially deployed defenders.
    A sightline contains visible and distance. A null distance represents no
    measurable path under the general measurement rule. The caller supplies
    the actual engaged condition for each late defender.
    """
    order = _unit_ids(defender_order)
    if len(defender_dice) != len(order):
        raise ValueError("supply one die per defender in placement order")
    first, late = [], []
    for uid, face in zip(order, defender_dice):
        (late if d6(face) == 6 else first).append(uid)
    if set(first_centre_distances) != set(first) or set(late_engaged) != set(late):
        raise ValueError("positions must correspond to the deployment die results")
    invalid_first = [uid for uid in first if _distance(first_centre_distances[uid]) > 6]
    invalid_attackers = []
    for uid, lines in attacker_sightlines.items():
        if set(lines) != set(first):
            raise ValueError("measure from the attacker to every initially deployed defender")
        visible = [_flag(line["visible"]) for line in lines.values()]
        minimum = 12 if any(visible) else 6
        if any(line["distance"] is not None and _distance(line["distance"]) < minimum for line in lines.values()):
            invalid_attackers.append(uid)
    invalid_late = [uid for uid in late if _flag(late_engaged[uid])]
    return {"first": first, "deferred": late,
            "illegal_first": invalid_first, "illegal_attackers": invalid_attackers,
            "illegal_deferred": invalid_late,
            "permitted": not (invalid_first or invalid_attackers or invalid_late)}


def opening(*, round_number, die=None):
    if type(round_number) is not int or round_number < 1:
        raise ValueError("rounds start at one")
    if round_number != 1:
        return {"priority_rule": "m.priority_duel", "opening_allowance": None}
    return {"priority_holder": 0, "opening_allowance": _d3(die), "first_responder": 1}


def escape(*, side, on_board, at_final_phase_start, distance_to_edge, elects, campaign):
    eligible = (_side(side) == 1 and _flag(on_board) and _flag(at_final_phase_start)
                and _distance(distance_to_edge) <= 1)
    escaped = eligible and _flag(elects)
    return {"eligible": eligible, "removed_from_board": escaped, "extractions_added": int(escaped),
            "side_morale_casualties_added": int(escaped), "actual_casualties_added": 0,
            "experience": int(escaped and _flag(campaign))}


def experience(*, participated, attacking_commander, defender_extractions):
    return {"experience": int(_flag(participated))
            + int(_flag(attacking_commander) and _count(defender_extractions) == 0)}


def standing(*, defender_casualties, defender_extractions, failed_morale):
    """Pass the two scenario tallies. Keep voluntary extraction separate from flight."""
    casualties = _count(defender_casualties)
    escaped = _count(defender_extractions)
    if not isinstance(failed_morale, list) or len(failed_morale) != 2:
        raise ValueError("supply one side morale flag per side")
    return {"standing_delta": [int(casualties > escaped) - int(_flag(failed_morale[0])),
                               2 * int(escaped > casualties) - int(_flag(failed_morale[1]))]}


RULES = {
    "m.open_ambush_terrain": terrain, "m.open_ambush_crews": crews,
    "m.ambush_place": deployment, "m.ambush_start": opening,
    "m.open_ambush_escape": escape, "m.open_ambush_experience": experience,
    "m.open_ambush_standing": standing,
}
