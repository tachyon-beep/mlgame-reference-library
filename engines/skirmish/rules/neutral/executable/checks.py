"""Interpret the characteristic check table shipped with the plain-English record."""
import json
from pathlib import Path

from .rounds import d6


def characteristic(rating_id, rating, faces, rating_improvement=0, roll_modifier=0):
    """Positive rating improvement lowers a target or increases a raw statistic."""
    for n in (rating, rating_improvement, roll_modifier):
        if type(n) is not int:
            raise ValueError("Ratings and modifiers must be integers")
    if not isinstance(faces, list):
        raise ValueError("faces must be a list")
    table = next(row["parameters"] for row in _records() if row["id"] == "m.characteristic_check")
    for method, ids in table.items():
        if rating_id in ids:
            break
    else:
        raise ValueError(f"No generic characteristic check for {rating_id}")
    required = 2 if method == "sum_2d6_at_least" else 1
    if len(faces) != required:
        raise ValueError(f"{rating_id} needs {required} dice")
    total = sum(d6(face) for face in faces) + roll_modifier
    if method == "d6_at_most":
        threshold = rating + rating_improvement
        passed = total <= threshold
    elif method in ("d6_at_least", "sum_2d6_at_least"):
        threshold = rating - rating_improvement
        passed = total >= threshold
    else:
        raise ValueError(f"Unknown characteristic method {method}")
    return {"total": total, "threshold": threshold, "passed": passed, "dice_used": required}


def _records():
    path = Path(__file__).resolve().parents[1] / "mechanics.json"
    return json.loads(path.read_text())["mechanics"]


RULES = {"m.characteristic_check": characteristic}
