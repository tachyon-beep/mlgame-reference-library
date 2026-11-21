"""Resolve an optional station substitution in the final phase's recovery step."""
from .ambush import _distance
from .cachebattle import _flag
from .checks import characteristic
from .impact import INCAPACITATED, recovery_outcome


def station_recovery(*, posture, recovery_step, station_gap, use_station=None,
                     reasoning=None, faces=None, resistance=None, campaign=False):
    if posture != INCAPACITATED or not _flag(recovery_step):
        return {"eligible": False}
    if _distance(station_gap) > 3:
        return {"eligible": False, "next": "m.recovery_roll"}
    if use_station is None:
        return {"eligible": True, "request": "choose_station_or_ordinary_recovery"}
    if not _flag(use_station):
        return {"eligible": True, "next": "m.recovery_roll"}
    if faces is None:
        return {"eligible": True, "request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces)
    # These faces identify the named recovery symbols; no injury dice are rolled.
    outcome = recovery_outcome(resistance, 1 if check["passed"] else 6)
    result = {"eligible": True, "check": check, "outcome": outcome}
    if outcome["removed"] and _flag(campaign):
        result["next"] = "m.injury_persistent_table"
    return result


RULES = {"m.station_recovery": station_recovery}
