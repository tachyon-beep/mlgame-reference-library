"""Two optional tabletop features. Supply the measured target gap or the observed shot path."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .n066x import field_burnout, field_select


def conduit_light(*, gap, darkness, active=True):
    """Report illumination separately from interference with the two named targeting aids."""
    gap = _distance(gap)
    enabled = _flag(active)
    return {
        "illuminated_by_fixture": enabled and _flag(darkness) and gap <= 6,
        "disabled_targeting_benefits": ["m.attachment_cover_optic", "m.equipment_low_light_goggles"]
        if enabled and gap <= 3 else [],
    }


def field_gate(*, stage, working, ranged, through_pair, hits=1, choice=None, forbidden=False,
               ordinary_permitted=True, multiple_hit_reading=None, save_face=None, burnout_face=None):
    """Use one working-state flag per pair of posts for the battle.

    At selection the unit can use its ordinary protection or the borrowed field.
    Resolve one selected field check at a time and carry the returned pair state
    into any later checks. The underlying protection rule handles the disputed
    number of checks on a multi-hit attack.
    """
    if stage not in ("select", "field_check"):
        raise ValueError("Choose select or field_check")
    available = _flag(working) and _flag(ranged) and _flag(through_pair) and _count(hits) > 0
    result = {"working": working, "borrowed_field": available}
    if not available:
        return result
    if _flag(forbidden):
        return {**result, "checks": 0}
    if stage == "select":
        if choice is None:
            return {**result, "choice": ["ordinary", "field"] if _flag(ordinary_permitted) else ["field"]}
        if choice == "ordinary" and not _flag(ordinary_permitted):
            return {**result, "checks": 0}
        selected = field_select(choice=choice, available_field="burnout", hits=hits,
                                multiple_hit_reading=multiple_hit_reading)
        return {**result, **selected}
    if save_face is None:
        return {**result, "request": "field_d6"}
    outcome = field_burnout(save_face=save_face, burnout_face=burnout_face)
    if "request" in outcome:
        return {**result, "ignore_hit": outcome["ignore_hit"], "request": outcome["request"]}
    # The borrowed field belongs to the terrain pair. Burnout disables it for everyone.
    return {**result, "ignore_hit": outcome["ignore_hit"], "working": not outcome["remove_field"]}


RULES = {"m.terrain_energy_pipe_light": conduit_light, "m.terrain_field_gate": field_gate}
