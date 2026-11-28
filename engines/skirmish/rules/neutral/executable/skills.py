"""Movement and ranged skill overrides for units with the corresponding skill."""
import math
from .rounds import d6


def reduced_height(vertical_inches):
    if type(vertical_inches) not in (int, float) or not math.isfinite(vertical_inches) or vertical_inches < 0:
        raise ValueError("Expected a nonnegative vertical distance")
    return {"effective_inches": math.ceil(vertical_inches / 2)}


def fall_posture(survived, incapacitated, reflex_passed=None):
    if type(survived) is not bool or type(incapacitated) is not bool:
        raise ValueError("Expected outcome flags")
    if not survived or incapacitated:
        return {"test_required": False}
    if reflex_passed is None:
        return {"request": "m.characteristic_check", "rating": "t.reflex"}
    if type(reflex_passed) is not bool:
        raise ValueError("Expected reflex check outcome")
    return {"remain_upright": reflex_passed}


def gap_distance(gap_inches):
    if type(gap_inches) not in (int, float) or not math.isfinite(gap_inches) or gap_inches < 0:
        raise ValueError("Expected a nonnegative gap width")
    return {"effective_gap_inches": max(0, gap_inches - 2)}


def critical_damage(hit_face, circular_area, variable_hit_profile, hit_index):
    if type(circular_area) is not bool or type(variable_hit_profile) is not bool:
        raise ValueError("Expected profile flags")
    if type(hit_index) is not int or hit_index < 1:
        raise ValueError("hit_index is one-based")
    enhanced = d6(hit_face) == 6 and not circular_area and (not variable_hit_profile or hit_index == 1)
    return {"damage_multiplier": 2 if enhanced else 1}


def aim_through_cover(cover, target_engaged):
    if cover not in ("open", "partial", "full") or type(target_engaged) is not bool:
        raise ValueError("Supply a cover grade and an engagement flag")
    return {"cover_modifier": -1 if cover == "full" else 0, "engagement_modifier": 0}


RULES = {
    "m.skill_reduce_fall_distance": reduced_height,
    "m.skill_keep_fall_posture": fall_posture,
    "m.skill_reduce_gap_distance": gap_distance,
    "m.skill_first_critical_hit": critical_damage,
    "m.skill_cover_accuracy": aim_through_cover,
}


def acquire(group, permitted_groups, campaign, owned, faces=None, chosen_face=None, unusable=None):
    """Resolve a chosen or random skill in the declared, purchase-eligible group.

    Skill ownership uses stable slot IDs. Campaign-specific effects of a slot
    are returned as canonical mechanic IDs. The caller supplies effective
    group access and any roster-specific unusable slots.
    """
    from .skill_data import groups
    catalog = groups()
    if group not in catalog or group not in permitted_groups:
        raise ValueError("Declare a permitted group")
    if campaign not in ("asset_control", "two_market", "scarcity"):
        raise ValueError("Unknown campaign advancement procedure")
    slots = catalog[group]
    excluded = set(owned)
    if campaign in ("two_market", "scarcity"):
        excluded.update(unusable or [])
    if chosen_face is not None and faces is not None:
        raise ValueError("Choose either random or selected acquisition")
    if all(slot["id"] in excluded for slot in slots):
        return {"applied": False, "reason": "no_eligible_slot"}
    random = chosen_face is None
    for used, face in enumerate((faces or []) if random else [chosen_face], 1):
        slot = slots[d6(face) - 1]
        if slot["id"] in excluded:
            if random:
                continue
            return {"applied": False, "reason": "ineligible_selection"}
        refs = slot.get("scarcity_replaces_refs", slot["refs"]) if campaign == "scarcity" else slot["refs"]
        return {"applied": True, "skill": slot["id"], "effects": list(refs), "dice_used": used if random else 0}
    return {"request": "d6", "dice_used": len(faces or [])}


RULES["m.skill_access_draw"] = acquire
