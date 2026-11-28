"""Measure between the observed nearest points of tabletop footprints, in inches."""
from math import dist, isfinite
from .cachebattle import _flag


def measurement(board, called_for, for_action, declared=False, nominees_complete=False,
                crossed_features=(), override_obstruction=False, closest_points=None,
                prior_die_roll=False, prior_action_measured=False):
    if board not in ("walled", "open"):
        raise ValueError("Choose the board layout")
    binding = _flag(prior_die_roll) or _flag(prior_action_measured)
    if not _flag(called_for) or (_flag(for_action) and not (_flag(declared) and _flag(nominees_complete))):
        return {"may_measure": False, "prior_decisions_binding": binding}
    obstruction = "wall" if board == "walled" else "solid"
    if (obstruction in crossed_features or "closed_door" in crossed_features) and not _flag(override_obstruction):
        return {"may_measure": False, "prior_decisions_binding": binding}
    if closest_points is None:
        return {"request": "nearest_points_using_upright_base_or_object_outline"}
    if len(closest_points) != 2 or any(len(p) != 3 for p in closest_points):
        raise ValueError("Supply two nearest points in three dimensions")
    if any(type(n) not in (int, float) or not isfinite(n) for p in closest_points for n in p):
        raise ValueError("Coordinates must be finite numbers")
    return {"may_measure": True, "inches": dist(*closest_points), "prior_decisions_binding": binding or for_action}


RULES = {"m.distance": measurement}
