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


def prepare_sides(*, builds, members, models, cards):
    if any(build not in {"prepared", "custom"} for build in _pair(builds)):
        raise ValueError("Unknown roster origin")
    ready = []
    for units, represented, recorded in zip(_pair(members), _pair(models), _pair(cards)):
        ready.append(set(_unit_ids(units)) <= set(_unit_ids(represented)) & set(_unit_ids(recorded)))
    return {"ready": all(ready), "same_affiliation_permitted": True}


def encounter(*, agreed=None, face=None):
    from .rounds import d6
    if agreed is None and face is None:
        return {"request": "agree_or_roll_d6", "recommended_first": "boxed_1"}
    number = d6(agreed) if agreed is not None else d6(face)
    return {"encounter": "boxed_" + str(number), "start_page": (473,474,475,478,480,484)[number-1]}


def legend(*, row, column):
    symbols = (("container", "door_control"), ("barrier", "barrier", "barrier"),
               ("wide_door", "narrow_door"), ("wall_passage", "stationary_hazard"))
    if not 1 <= _count(row) <= len(symbols) or not 1 <= _count(column) <= len(symbols[row-1]):
        raise ValueError("Specify the legend row and column, both starting at one")
    return {"feature": symbols[row-1][column-1]}


RULES.update({"m.legacy_box_prepare_sides": prepare_sides, "m.legacy_box_encounter": encounter,
              "m.legacy_box_legend": legend})
