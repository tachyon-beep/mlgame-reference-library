"""Optional tabletop fixtures on pp23, 31 and 37. Resolve one board event per call."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _indexed, area_recipients, shot_cover, shot_cover_tile
from .combat_followups import impact_displacement_trait
from .impact import SUPPRESSED, UPRIGHT_ENGAGED, UPRIGHT_FREE, _posture
from .rounds import d6
from .terrain_cycles import _control_present


CHARGED_PROPERTY = "m.profile_automatic_wound_on_hit"
STACK_PROFILE = "m.profile_catalogue_throw_small_displacement"
STANDING = (UPRIGHT_FREE, UPRIGHT_ENGAGED)


def platform_charge(*, board="walled", control="console", platform_present=True,
                    posture=None, control_gap=None, slots=2, used_this_activation=False, active=True,
                    reasoning=None, faces=None, units=None, hit_count_faces=None):
    """Resolve direct use of the control. The optional adjacent substitute replaces a missing console.

    Supply board units from both sides, posture, and measured partial occupancy
    (or feature gap for an open board without a platform). On success, 'items'
    lists the attack items carried at that instant. Record the granted property
    on those items to battle end. On failure, supply one count die per recipient.
    Each resulting hit is handed off with its exact profile for ordinary impacts.
    """
    control_available = _control_present(board, control)
    platform = _flag(platform_present)
    if not platform and board != "open":
        raise ValueError("The alternative recipient area applies only on an open board")
    if (not _flag(active) or not control_available or posture != UPRIGHT_FREE or _count(slots) < 1
            or _flag(used_this_activation) or _distance(control_gap) > 1):
        return {"legal": False, "actions_spent": 0}
    if faces is None:
        return {"legal": True, "request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces)
    result = {"legal": True, "actions_spent": 1, "used_this_activation": True, "check": check}
    if units is None:
        return {**result, "request": "standing_platform_occupants" if platform else "units_within_three"}
    recipients = {}
    for key, unit in _indexed(units).items():
        _posture(unit["posture"])
        included = (unit["posture"] in STANDING and _flag(unit["partly_on_platform"])
                    if platform else _distance(unit["feature_gap"]) <= 3)
        if included:
            recipients[key] = unit
    if check["passed"]:
        return {**result, "property": CHARGED_PROPERTY, "expires": "battle_end",
                "granted_to": {key: list(_unit_ids(u["items"])) for key, u in recipients.items()}}
    # The separate count die produces direct hits, so it cannot trigger an
    # automatic wound on a natural hit roll. Ordinary wound and save steps follow.
    result.update(suppression_triggered=list(recipients),
                  postures={k: SUPPRESSED if u["posture"] == UPRIGHT_FREE else u["posture"]
                            for k, u in recipients.items()},
                  profile={"strength": 2, "penetration": 0, "damage": 1,
                           "property": CHARGED_PROPERTY, "automatic_wound": False})
    if hit_count_faces is None and recipients:
        return {**result, "request": "one_d6_per_recipient"}
    faces_by_id = {} if hit_count_faces is None else hit_count_faces
    if not isinstance(faces_by_id, dict) or set(faces_by_id) != set(recipients):
        raise ValueError("Supply one hit-count die per affected unit and no others")
    return {**result, "hits": {key: d6(faces_by_id[key]) for key in recipients}}


def volatile_stack(*, event="hit", present=True, source=None, hit=None, strength=None, face=None,
                   observed_bases=None, displacement=None, board=None, cover_fraction=None, disputed=False):
    """Use the attackable-fixture rule for deliberate and stray hit selection first.

    Once an eligible hit is established on this stack, test directly; there is
    no wound or protection roll against the object. Supply the observed coverage
    of the circular marker before removing the stack, then optionally one displacement
    check per covered and unscreened unit. Final damage is per recipient.

    For cover, provide the obscured fraction on an open board or the reachable
    fraction on tiles. The observation includes all cover remaining on the board.
    """
    if not _flag(present):
        return {"present": False, "applies": False}
    if event == "cover":
        if board == "open":
            return shot_cover(cover_fraction, disputed)
        if board == "walled":
            return shot_cover_tile(cover_fraction)
        raise ValueError("Select the open or walled cover procedure")
    if event != "hit" or source not in ("ranged", "contact", "stray", "other"):
        raise ValueError("Choose a cover observation or a source of the proposed hit")
    if source == "other" or not _flag(hit):
        return {"present": True, "tested": False}
    if face is None:
        return {"present": True, "request": "d6_plus_attack_strength"}
    total = d6(face) + _count(strength)
    if total < 7:
        return {"present": True, "total": total, "triggered": False}
    result = {"remove_after_area": True, "total": total, "triggered": True, "profile_rule": STACK_PROFILE,
              "diameter": 3, "strength": 3, "penetration": 0, "damage": 1, "origin": "fixture",
              "displacement_rule": "m.impact_displacement_trait"}
    if observed_bases is None:
        return {**result, "request": "observed_bases_under_marker"}
    recipients = area_recipients("circle", observed_bases)["recipients"]
    result["recipients"] = recipients
    if displacement is not None:
        if not isinstance(displacement, dict) or set(displacement) != set(recipients):
            raise ValueError("Supply a circular displacement check for every affected unit")
        allowed = {"strength", "circle_face", "centres_coincide", "scatter_direction",
                   "blocking_distance", "edge_at", "reflex", "reflex_face", "reflex_modifier"}
        effects = {}
        for key in recipients:
            details = displacement[key]
            if "circle_face" not in details or not details.keys() <= allowed:
                raise ValueError("Use a separate circular comparison die and board observations")
            effects[key] = impact_displacement_trait(damage=result["damage"], **details)
        result["displacement"] = effects
    return result


RULES = {"m.terrain_platform_charge": platform_charge, "m.terrain_volatile_stack": volatile_stack}
