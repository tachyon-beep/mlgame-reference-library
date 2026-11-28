"""Independent device and concealed-unit reference on pp417–418."""
from .ambush import _count, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .impact import POSTURES
from .rounds import d6


def device_initial(*, moderator_powers_up=False):
    """This reference gives no controller or readiness rule for an initial-state override."""
    if _flag(moderator_powers_up):
        return {"powered": True, "controller": None, "ready": None,
                "unresolved": "initial_powered_device_control_and_readiness"}
    return {"powered": False, "controller": None, "ordinary_start_rule": "m.device_start"}


def infiltrator_module(*, participant_assents, moderator_instructs=False):
    if not isinstance(participant_assents,list) or not participant_assents:
        raise ValueError("provide the agreement flags for all participants")
    agreed = all([_flag(v) for v in participant_assents])
    enabled = _flag(moderator_instructs) or agreed
    return {"module_active": enabled, "enable_reveal_check": enabled, "revealed_at_setup": False}


def injury_pool(*, posture, current_resistance, injury_faces):
    if posture not in POSTURES or not isinstance(injury_faces,list) or not injury_faces:
        raise ValueError("supply an on-board posture and a nonempty injury pool")
    current = _count(current_resistance)
    faces = [d6(face) for face in injury_faces]
    minor = sum(face <= 2 for face in faces)
    remaining = max(0,current-minor)
    down = any(face >= 3 for face in faces) or posture == "t.incapacitated"
    result = {"minor_faces": minor, "resistance": remaining,
              "injury_die_removals": 0, "converted_removal_faces": faces.count(6),
              "can_recover_if_incapacitated": remaining > 0}
    if not remaining and not down:
        return {**result, "posture": None, "unresolved": "zero_from_minor_faces_without_incapacitation"}
    return {**result, "posture": "t.incapacitated" if down else posture}


def shot_permission(*, proposed, ordinary_nearest, directive_permitted,
                    closest_incapacitated=False, closest_harder_to_hit=False,
                    ignore_closest=False, composure=3, dice=None):
    """Candidates are those remaining after ordinary visibility and target-eligibility checks."""
    permitted = set(_unit_ids(directive_permitted))
    nearest = set(_unit_ids(ordinary_nearest))
    if not nearest or proposed not in permitted:
        raise ValueError("identify the ordinary nearest candidates and a directive-permitted target")
    exempt = _flag(ignore_closest) and (_flag(closest_incapacitated) or _flag(closest_harder_to_hit))
    if proposed in nearest or exempt:
        return {"proposed_target_allowed": True, "requires_check": False}
    if dice is None:
        return {"requires_check": True, "request": "composure_2d6"}
    passed = characteristic("t.composure",composure,dice)["passed"]
    if passed:
        return {"proposed_target_allowed": True, "requires_check": True}
    fallback = sorted(nearest & permitted)
    return {"proposed_target_allowed": False, "requires_check": True,
            "nearest_permitted_after_failure": fallback,
            "unresolved": None if fallback else "ordinary_fallback_forbidden_by_directive"}


RULES = {"m.device_reference_initial": device_initial,
         "m.infiltrator_module_entry": infiltrator_module,
         "m.infiltrator_injury_pool": injury_pool,
         "m.infiltrator_shot_permission": shot_permission}
