"""Resolve optional tabletop plant features using observed paths, figures and dice."""

from .ambush import _distance
from .binding import hit as binding_hit
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _indexed, contact_hit
from .combat_properties import property_entangle_response
from .impact import impact_save, impact_wound, shot_roll
from .rounds import d6
from .supply import shot_split, shot_supply


def snare_contact(*, movement_complete, minimum_branch_gap, reflex=None, reflex_die=None,
                  resistance=None, wound_die=None, posture=None, already_bound=False,
                  armour_target=None, armour_order=None, save_die=None):
    if not _flag(movement_complete) or _distance(minimum_branch_gap) > 3:
        return {"check_due": False, "hits": 0}
    if reflex_die is None:
        return {"check_due": True, "request": "reflex_d6"}
    check = characteristic("t.reflex", reflex, [reflex_die])
    if check["passed"]:
        return {"check": check, "hits": 0}
    result = {"check": check, "hits": 1, "attrition": "m.terrain_snare_attrition",
              "profile": {"strength": 3, "damage": 1, "binding": True}}
    if resistance is None:
        return {**result, "request": "recipient_resistance_and_protection"}
    if armour_target is not None and (type(armour_target) is not int or armour_target < 1):
        raise ValueError("Supply an armour target or null")
    can_save = armour_target is not None and armour_target <= 6
    if can_save and armour_order is None:
        return {**result, "unresolved": "order_of_terrain_save_and_binding_wound",
                "readings": ["before_wound", "after_wound", "decline_save"]}
    if armour_order not in (None, "before_wound", "after_wound", "decline_save"):
        raise ValueError("Supply the agreed terrain-save sequence")
    if can_save and armour_order == "before_wound":
        if save_die is None:
            return {**result, "request": "unmodified_armour_d6"}
        result["save"] = impact_save(armour_target, die=save_die)
        if result["save"]["saved"]:
            return result
    if wound_die is None:
        return {**result, "request": "wound_d6"}
    result["wound"] = impact_wound(3, resistance, wound_die)
    if not result["wound"]["wounded"]:
        return result
    if can_save and armour_order == "after_wound":
        if save_die is None:
            return {**result, "request": "unmodified_armour_d6"}
        result["save"] = impact_save(armour_target, die=save_die)
        if result["save"]["saved"]:
            return result
    if posture is None:
        return {**result, "request": "recipient_posture"}
    effect = binding_hit(posture, True, already_bound)
    result["binding"] = {k: effect[k] for k in ("bound", "posture", "reserve_loss", "injury_dice")}
    return {**result, "next": "m.binding_recovery"}


def pursuer_attack(*, end_phase, after_move, units, multiple_reading=None, chosen=None, hit_faces=None):
    if not _flag(end_phase) or not _flag(after_move):
        return {"due": False}
    _indexed(units)
    eligible = [unit["id"] for unit in units if _distance(unit["branch_gap"]) <= 3]
    if not eligible:
        return {"due": True, "targets": []}
    if len(eligible) > 1:
        if multiple_reading is None:
            return {"eligible": eligible, "unresolved": "one_recipient_or_one_attack_each"}
        if multiple_reading == "one":
            if chosen is None:
                return {"eligible": eligible, "request": "table_selected_recipient"}
            if chosen not in eligible:
                raise ValueError("Choose a recipient within branch reach")
            eligible = [chosen]
        elif multiple_reading != "each":
            raise ValueError("Supply the agreed one-recipient or one-attack-each reading")
    result = {"due": True, "targets": eligible, "engaged_by_grove": False,
              "profile": {"contact_accuracy": 3, "hit_modifier": 1, "strength": 4, "penetration": 0, "damage": 1}}
    if hit_faces is None:
        return {**result, "request": "one_contact_d6_per_target"}
    if not isinstance(hit_faces, dict) or set(hit_faces) != set(eligible):
        raise ValueError("Supply one contact roll for each selected target")
    attacks = {}
    for target in eligible:
        face = d6(hit_faces[target])
        rolled = contact_hit(3, [face], [], [], other_modifier=1)
        attack = {"hit": bool(rolled["hits"])}
        if attack["hit"]:
            attack.update(property_entangle_response(face), next="m.impact_wound")
        attacks[target] = attack
    return {**result, "attacks": attacks}


def _spread(original, hits, secondaries, allocation):
    # Reuse the ordinary split restrictions for each measured secondary. The terrain
    # adds a maximum-distinct-recipients requirement before any wounds are rolled.
    eligible = [original]
    for target, observation in secondaries.items():
        split = shot_split(original, 2, {target: observation}, [original, target])
        if split["legal"]:
            eligible.append(target)
    minimum = min(hits, len(eligible))
    result = {"eligible_recipients": eligible, "required_distinct": minimum}
    if allocation is None:
        if len(eligible) == 1 or hits == 1:
            allocation = [original] * hits
        else:
            return {**result, "request": "allocate_all_hits"}
    split = shot_split(original, hits, secondaries, allocation)
    legal = split["legal"] and len(split["hits_by_target"]) == minimum
    return {**result, "legal_allocation": legal, "hits_by_target": split["hits_by_target"] if legal else {}}


def grove_ranged_burst(*, end_phase, trigger_face=None, targets=None, chosen=None,
                       hit_die=None, confirmation_die=None, firepower_face=None,
                       other_modifier=0, secondaries=None, allocation=None):
    """Supply all eligible primary figures with measured range, posture and cover.

    Secondary observations have the ordinary shot_split shape (relative to the
    chosen primary). Supply an empty mapping when there are no eligible others.
    """
    if not _flag(end_phase):
        return {"due": False}
    if trigger_face is None:
        return {"due": True, "request": "one_trigger_d6_for_this_grove"}
    if d6(trigger_face) < 4:
        return {"fires": False}
    if targets is None:
        return {"request": "observed_eligible_fighters"}
    _indexed(targets)
    ranged = [row for row in targets if _distance(row["gap"]) <= 12]
    if not ranged:
        return {"fires": False}
    nearest_gap = min(row["gap"] for row in ranged)
    nearest = [row for row in ranged if row["gap"] == nearest_gap]
    if len(nearest) > 1 and chosen is None:
        return {"request": "resolve_equal_nearest", "candidates": [row["id"] for row in nearest]}
    primary = nearest[0] if chosen is None else next((row for row in nearest if row["id"] == chosen), None)
    if primary is None:
        raise ValueError("The primary recipient must be a nearest eligible figure")
    target = primary["id"]
    long_band = nearest_gap > 4
    result = {"fires": True, "primary": target, "profile": {"ranged_accuracy": 4,
              "band_modifier": 0 if long_band else 1, "strength": 3, "penetration": 0, "damage": 1},
              "depleted": False}
    if hit_die is None:
        return {**result, "request": "hit_d6_with_confirmation_if_required"}
    hit = shot_roll(4, primary["posture"], primary["cover"], long_band, int(not long_band),
                   other_modifier, hit_die, confirmation_die)
    result["hit_roll"] = hit
    if firepower_face is None:
        return {**result, "request": "one_firepower_die"}
    symbols = shot_supply(True, firepower_face, variable_hits=True)
    hits = symbols["symbols"] if hit["hit"] else 0
    result.update(hits=hits, supply_alert=symbols["alert"])
    if not hits:
        return result
    if hits > 1 and secondaries is None:
        return {**result, "request": "measured_secondary_recipients"}
    return {**result, **_spread(target, hits, secondaries or {}, allocation)}


RULES = {"m.terrain_snare_contact": snare_contact, "m.terrain_pursuer_attack": pursuer_attack,
         "m.terrain_grove_ranged_burst": grove_ranged_burst}
