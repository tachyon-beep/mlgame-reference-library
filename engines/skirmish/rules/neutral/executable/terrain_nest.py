"""Resolve a tabletop end-of-activation feature and its individual hits (pp42,47,88)."""
from .ambush import _distance
from .cachebattle import _flag
from .impact import SUPPRESSED, impact_damage, impact_save, impact_wound
from .n408 import six_damage
from .rounds import d6


def contact_burst(*, stage, activation_ended=None, feature_gap=None, trigger_face=None,
                  count_face=None, resistance=None, wound_face=None, armour_target=None,
                  save_face=None, reserve=None, injury_dice=None, posture=SUPPRESSED):
    if stage == "trigger":
        if not _flag(activation_ended) or _distance(feature_gap) > 1:
            return {"check_required": False}
        if trigger_face is None:
            return {"check_required": True, "request": "trigger_d6"}
        if d6(trigger_face) > 3:
            return {"triggered": False, "hits": 0}
        result = {"triggered": True, "posture": SUPPRESSED}
        if count_face is None:
            return {**result, "request": "hit_count_d6"}
        return {**result, "hits": d6(count_face)}
    if stage != "hit":
        raise ValueError("Choose trigger or hit")
    # Resolve hits in order using the target state left by the preceding hit.
    wound = impact_wound(1, resistance, wound_face)
    if not wound["wounded"]:
        return {"wound": wound}
    damage = six_damage(base_damage=1, natural_wound_die=wound_face)["damage"]
    save = impact_save(armour_target=armour_target, penetration=0, die=save_face)
    result = {"wound": wound, "damage": damage, "save": save}
    if save["saved"]:
        return result
    return {**result, "outcome": impact_damage(reserve, damage, posture, resistance,
                                              [] if injury_dice is None else injury_dice)}


RULES = {"m.hazard_contact_burst": contact_burst}
