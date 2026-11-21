"""Historical linked encounters using the boxed encounter format on page 470."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag, _side
from .n147 import _pair
from .rounds import d6


def layout(*, custom, both_agree, locations_known, builder=None):
    if not _flag(custom):
        return {"layout": "encounter_map"}
    if not _flag(both_agree) or not _flag(locations_known):
        return {"request": "agree_layout_and_identify_encounter_features"}
    if builder is not None:
        return {"layout": "custom", "zone_chooser": 1 - _side(builder)}
    return {"layout": "custom"}


def result(*, scores):
    a, b = (_count(v) for v in _pair(scores))
    if a == b:
        return {"winner": None, "grade": None}
    winner = int(a < b)
    return {"winner": winner, "grade": "major" if max(a, b) >= 2 * min(a, b) else "minor"}


def absences(*, previously_removed, commander, faces):
    candidates = [u for u in _unit_ids(previously_removed) if u != commander]
    if set(faces) != set(candidates):
        raise ValueError("Each previously removed noncommander needs one die")
    return {"miss_next": [u for u in candidates if d6(faces[u]) <= 2]}


def compensation(*, required_crew, available):
    return {"extra_cards": max(0, _count(required_crew) - _count(available))}


def series(*, grades):
    awards = {"minor": 1, "major": 2}
    return {"series_points": sum(awards[g] for g in grades)}


RULES = {"m.legacy_box_layout": layout, "m.legacy_box_result": result,
         "m.legacy_box_absences": absences, "m.legacy_box_compensation": compensation,
         "m.legacy_box_series": series}
