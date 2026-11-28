"""Range and supply procedures for tabletop attacks.

A profile-state mapping uses a unique profile identifier as each key. Values are
ready, depleted, restricted_empty, exhausted_for_battle, spent or jammed. An
exhausted thrown-item type stays unavailable until the next battle. A spent entry records stock
deleted from the unit's roster until repurchased. A jam lasts for the battle.
Keep the mapping returned by each check for subsequent attacks and reloads.

Callers supply the selected mode's numeric rating, stock property and applicable
modifiers from its profile. Range uses a legal closest-point measurement after
declaration. LOS, paths through solid features and actual equipment ownership
belong to the caller. Distances are inches and rolls are supplied D6 faces.
"""

from math import isfinite

from .rounds import d6
from .skills import critical_damage
from .tables import RULES as TABLE_RULES


_STATES = {"ready", "depleted", "restricted_empty", "exhausted_for_battle", "spent", "jammed"}
_STOCK = {"ordinary", "restricted", "expendable", "abundant"}


def _integer(value, label, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError(f"Invalid {label}: {value!r}")


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")


def _distance(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("Expected a finite nonnegative distance")


def _profiles(profiles, selected, independent):
    _flag(independent)
    if not isinstance(profiles, dict) or selected not in profiles:
        raise ValueError("Select a profile from the item")
    if any(not isinstance(key, str) or not key or value not in _STATES for key, value in profiles.items()):
        raise ValueError("Invalid profile identifier or supply state")
    if independent and len(profiles) != 2:
        raise ValueError("Independent supply requires two component profiles")


def _scope(profiles, selected, independent):
    return [selected] if independent else list(profiles)


def _check(supply_target, dice, independent, modifier):
    _integer(supply_target, "supply target", 1)
    _integer(modifier, "supply modifier")
    expected = 2 if independent else 1
    if not isinstance(dice, list) or len(dice) != expected:
        raise ValueError(f"Provide {expected} supply-check dice per alert or reload")
    total = min(d6(face) for face in dice) + modifier
    return total, total >= supply_target


def _deplete(profiles, selected, independent, stock):
    updated = profiles.copy()
    for key in _scope(profiles, selected, independent):
        if updated[key] == "ready":
            updated[key] = "depleted"
    if stock == "restricted":
        updated[selected] = "restricted_empty"
    elif stock == "expendable":
        updated[selected] = "spent"
    return updated


def shot_range(distance_in, long_max_in, short_max_in=None, short_accuracy=0, long_accuracy=0):
    """pp9,14,43–44. Numeric distance bands for a direct shot; beyond long range it misses."""
    _distance(distance_in)
    _distance(long_max_in)
    _integer(short_accuracy, "short adjustment")
    _integer(long_accuracy, "long adjustment")
    if short_max_in is not None:
        _distance(short_max_in)
        if short_max_in > long_max_in:
            raise ValueError("Short range cannot extend beyond long range")
    if distance_in > long_max_in:
        return {"band": None, "accuracy": None, "automatic_miss": True}
    if short_max_in is not None and distance_in <= short_max_in:
        return {"band": "short", "accuracy": short_accuracy, "automatic_miss": False}
    return {"band": "long", "accuracy": long_accuracy, "automatic_miss": False}


def shot_supply(has_supply_rating, face=None, single_use=False, variable_hits=False):
    """pp9–10,44,88. Read one supply die, even when the shot itself misses.

    Symbols are raw face data. An ordinary profile ignores them when calculating
    hits. A single-use mode always incurs automatic depletion after use, and
    only rolls this die if it also has the variable-hit property. For an
    overload profile, the returned alert also triggers the separate overload
    check in m.profile_overheat_supply_alert.
    """
    for flag in (has_supply_rating, single_use, variable_hits):
        _flag(flag)
    required = variable_hits or (has_supply_rating and not single_use)
    if not required:
        if face is not None:
            raise ValueError("This profile does not roll a supply die")
        return {"dice_used": 0, "symbols": 0, "alert": False, "automatic_depletion": single_use}
    face = d6(face)
    symbols = 1 if face <= 3 else (2 if face <= 5 else 3)
    return {"dice_used": 1, "symbols": symbols, "alert": face == 1, "automatic_depletion": single_use}


def supply_check(profiles, selected, supply_target, dice, stock="ordinary", modifier=0,
                 independent=False):
    """pp9,44,85,88. Resolve an alert from a usable item. The current attack continues."""
    _profiles(profiles, selected, independent)
    if stock not in _STOCK or profiles[selected] != "ready":
        raise ValueError("An attack alert needs a usable selected mode and valid stock property")
    total, passed = _check(supply_target, dice, independent, modifier)
    updated = profiles.copy() if passed else _deplete(profiles, selected, independent, stock)
    return {"passed": passed, "total": total, "profiles": updated, "attack_continues": True}


def supply_reload(profiles, selected, posture, supply_target, dice, stock="ordinary",
                  modifier=0, independent=False, ignore_restriction=False):
    """pp20–22,44,85. One repeatable action on an eligible depleted item.

    ignore_restriction is provided by a separate rule such as a nearby cache. The
    caller applies cache exhaustion and any check modifier from that effect.
    """
    _profiles(profiles, selected, independent)
    _flag(ignore_restriction)
    if stock not in _STOCK:
        raise ValueError("Unknown stock property")
    if posture not in {"t.upright_free", "t.upright_engaged", "t.suppressed", "t.incapacitated"}:
        raise ValueError("Unknown posture for an on-board carrier")
    current = profiles[selected]
    # With shared ammunition a check on a different mode can deplete this
    # one without crossing it off (p44). Independent components cannot do so.
    shared_modes = len(profiles) > 1 and not independent
    ordinary_reload = current == "depleted" and (stock != "restricted" or shared_modes)
    eligible = (posture in {"t.upright_free", "t.suppressed"}
                and (ordinary_reload or (current in {"depleted", "restricted_empty"} and ignore_restriction)))
    if not eligible:
        if dice != []:
            raise ValueError("An unavailable reload cannot consume dice")
        return {"eligible": False, "slot_cost": 0, "passed": None, "profiles": profiles.copy()}
    abundant = TABLE_RULES["m.automatic_reload"](eligible_reload_declared=True,
                                                  has_abundant_supply=stock == "abundant")
    if abundant["applies"]:
        if dice != []:
            raise ValueError("An automatic reload consumes no dice")
        passed = True
    else:
        _, passed = _check(supply_target, dice, independent, modifier)
    if passed:
        updated = profiles.copy()
        for key in _scope(profiles, selected, independent):
            if updated[key] == "depleted" or (key == selected and updated[key] == "restricted_empty"):
                updated[key] = "ready"
    else:
        updated = _deplete(profiles, selected, independent, stock)
    return {"eligible": True, "slot_cost": 1, "passed": passed, "profiles": updated}


def profile_independent_supply(profiles, selected, supply_target, dice, stock="ordinary", modifier=0):
    """p85. Attack-side check of one component. For a reload use supply_reload(independent=True)."""
    return supply_check(profiles, selected, supply_target, dice, stock, modifier, independent=True)


def profile_restricted_stock(profiles, selected, supply_target, dice, modifier=0, independent=False):
    """A failed check crosses off this mode. Shared alternatives still require a reload."""
    return supply_check(profiles, selected, supply_target, dice, "restricted", modifier, independent)


def profile_expendable_stock(profiles, selected, independent=False):
    """pp44,87. Mark failed expendable stock for repurchase at the primary market.

    The returned mapping describes the current item's supply. Market purchases
    and optional compilation adjustments to roster value or carriage limits
    are handled outside this procedure.
    """
    _profiles(profiles, selected, independent)
    if profiles[selected] not in ("ready", "depleted"):
        raise ValueError("The selected stock must still exist for this check")
    return {"profiles": _deplete(profiles, selected, independent, "expendable"),
            "repurchase_required": selected}


def shot_variable_hits(profiles, selected, rating, hit, supply_faces, supply_target,
                       check_pools, stock="ordinary", modifier=0, independent=False):
    """pp44,88. Resolve the chosen number of dice and all alerts, including on a miss.

    check_pools contains one roll group per alert. Ordinary modes take one D6 per
    group. A dual-component profile takes two and keeps the lower face. A single-use
    profile additionally incurs its separate post-use consequence.
    """
    _profiles(profiles, selected, independent)
    _integer(rating, "variable-hit rating", 1)
    _flag(hit)
    if profiles[selected] != "ready" or stock not in _STOCK:
        raise ValueError("Select an available mode and valid stock property")
    if not isinstance(supply_faces, list) or not 1 <= len(supply_faces) <= rating:
        raise ValueError("Choose from one supply die through the profile rating")
    faces = [shot_supply(True, face, variable_hits=True) for face in supply_faces]
    alerts = sum(result["alert"] for result in faces)
    if not isinstance(check_pools, list) or len(check_pools) != alerts:
        raise ValueError("Provide exactly one check pool per supply alert")
    failures = sum(not _check(supply_target, pool, independent, modifier)[1] for pool in check_pools)
    updated = _deplete(profiles, selected, independent, stock) if failures else profiles.copy()
    if failures >= 2:
        updated = {key: ("spent" if value == "spent" else "jammed") for key, value in updated.items()}
    return {"hits": sum(result["symbols"] for result in faces) if hit else 0, "alerts": alerts,
            "failed_checks": failures, "jammed": failures >= 2, "profiles": updated}


def shot_split(original, total_hits, candidates, allocation, critical_skill_face=None, circular_area=False):
    """p88. Validate a player's complete allocation before resolving any wounds.

    Each proposed secondary recipient supplies its gap from the original (inches),
    range, sight, and a flag comparing its hit difficulty to the original's.
    For a unit using the critical-hit skill, supply its original hit die to
    return the damage multiplier for each hit in allocation order.
    """
    _integer(total_hits, "number of scored hits", 1)
    if not isinstance(original, str) or not original or not isinstance(candidates, dict):
        raise ValueError("Supply target identifiers and secondary candidate records")
    if original in candidates:
        raise ValueError("The original target is already eligible")
    eligible = {original}
    for key, record in candidates.items():
        if not isinstance(key, str) or not key:
            raise ValueError("Expected a secondary target identifier")
        _distance(record["gap_in"])
        for flag in ("in_range", "in_sight", "no_harder"):
            _flag(record[flag])
        if (record["gap_in"] <= 3 and record["in_range"] and record["in_sight"]
                and record["no_harder"]):
            eligible.add(key)
    legal = (isinstance(allocation, list) and len(allocation) == total_hits
             and allocation[0] == original and all(key in eligible for key in allocation))
    counts = {}
    if legal:
        for key in allocation:
            counts[key] = counts.get(key, 0) + 1
    result = {"legal": legal, "hits_by_target": counts}
    if critical_skill_face is not None:
        _flag(circular_area)
        d6(critical_skill_face)
        result["ordered_hits"] = [
            {"target": target, **critical_damage(critical_skill_face, circular_area, True, index)}
            for index, target in enumerate(allocation, start=1)
        ] if legal else []
    return result


def thrown_supply(supply_target, check_die, modifier=0, cache_event=False, reroll_die=None,
                  single_use=False):
    """Resolve the carried type after use under pages 63, 86, 88 and 313."""
    _flag(cache_event)
    _flag(single_use)
    if single_use:
        if check_die is not None or reroll_die is not None:
            raise ValueError("A single-use profile depletes automatically")
        return None, "exhausted_for_battle"
    total, passed = _check(supply_target, [check_die], False, modifier)
    if reroll_die is not None:
        if passed or not cache_event:
            raise ValueError("The cache event permits one reroll of a failed supply check")
        total, passed = _check(supply_target, [reroll_die], False, modifier)
    return total, "ready" if passed else ("depleted" if cache_event else "exhausted_for_battle")


def profile_throw_range(strength, range_factor, supply_target, check_die=None, modifier=0,
                        cache_event=False, reroll_die=None, single_use=False):
    """Use the bearer's strength for range, then settle supply after the attack."""
    _integer(strength, "unit strength", 1)
    _integer(range_factor, "range factor", 1)
    total, state = thrown_supply(supply_target, check_die, modifier, cache_event, reroll_die, single_use)
    return {"short_max_in": None, "long_max_in": strength * range_factor, "supply_dice_used": 0,
            "post_attack_total": total, "type_available": state == "ready", "lost_for_battle": state == "exhausted_for_battle"}


RULES = {
    "m.shot_range": shot_range,
    "m.shot_supply": shot_supply,
    "m.supply_check": supply_check,
    "m.supply_reload": supply_reload,
    "m.profile_independent_supply": profile_independent_supply,
    "m.profile_expendable_stock": profile_expendable_stock,
    "m.profile_restricted_stock": profile_restricted_stock,
    "m.shot_variable_hits": shot_variable_hits,
    "m.shot_split": shot_split,
    "m.profile_throw_range": profile_throw_range,
}
