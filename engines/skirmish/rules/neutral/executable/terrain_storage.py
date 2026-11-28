"""Tabletop fixture rolls, marker overlap and status tokens on pages 33 and 37.

Start with a board-confirmed hit. A marker's centre and all region IDs are
labels on the game board. Resolve generated hits once with their listed
profiles; no secondary templates or attack rolls are generated. Optional
after_hit observations come from the game after it resolves the hit.
"""
from .ambush import _count, _distance, _unit_ids
from .burning import burn_apply
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _indexed, area_recipients
from .combat_followups import flash_effect
from .impact import SUPPRESSED, UPRIGHT_FREE, _posture
from .rounds import d6
from .terrain_energy import _point


def _profile(strength, penetration, damage):
    return {"strength": strength, "penetration": penetration, "damage": damage, "property": "m.burn_condition_apply"}


def _burning_token(*, on_board, face=None, already_burning=False, coated=False):
    """Consume a token die only after an affected unit's hit has been resolved."""
    live, marked, coated = _flag(on_board), _flag(already_burning), _flag(coated)
    if live and face is None:
        return {"request": "burning_d6", "required": 2 if coated else 4}
    if live and coated:
        applied = d6(face) >= 2
        return {"tested": True, "applied": applied, "burning": marked or applied, "coated": not applied}
    return burn_apply(hit=True, on_board=live, die=face, already_burning=marked)


def pipe_breach(*, hit, source="ranged", active=True, strength=None, face=None, point=None,
                burning_property=False, units=None, screening_ruling=None):
    """Check an abstract fixture hit, then each touched base with a single reflex die.

    For a screened but touched base, the specific wording and the ordinary
    circular-marker rule differ. Request a ruling only when the affected sets
    differ. The sensory branch uses the SAME supplied reflex die for the status.
    """
    if source not in ("ranged", "contact", "stray", "other"):
        raise ValueError("Supply an attack, stray hit or other game event")
    if not _flag(active) or not _flag(hit) or source == "other":
        return {"check_due": False}
    if strength is None:
        return {"unresolved": "hit_profile_has_no_resolved_numeric_strength"}
    if face is None:
        return {"request": "d6_plus_attack_strength"}
    total = d6(face) + _count(strength)
    if total < 9:
        return {"total": total, "triggered": False}
    burning = _flag(burning_property)
    result = {"total": total, "triggered": True, "marker_diameter": 5,
              "failed_check_effect": "one_burning_hit" if burning else "m.flash_effect"}
    if point is None:
        return {**result, "request": "board_point_hit"}
    result["centre"] = _point(point)
    if units is None:
        return {**result, "request": "observed_bases"}
    observed = _indexed(units)
    ordinary = area_recipients("circle", units)["recipients"]
    touched = [row["id"] for row in units if row["overlapped"]]
    if touched != ordinary and screening_ruling is None:
        return {**result, "unresolved": "screened_base_touched_by_fixture_marker"}
    if screening_ruling not in (None, "all_touched", "ordinary_screening"):
        raise ValueError("Choose all_touched or ordinary_screening")
    required = touched if screening_ruling == "all_touched" else ordinary
    if any(observed[key].get("face") is None for key in required):
        return {**result, "reflex_checks_due": required}
    outcomes = {}
    for key in required:
        u = observed[key]
        modifier = u.get("reflex_modifier", 0)
        check = characteristic("t.reflex", u["reflex"], [u["face"]], roll_modifier=modifier)
        outcome = {"reflex_check": check}
        if not check["passed"]:
            if burning:
                outcome.update(hits=1, profile={**_profile(4, -1, 1), "shape": "template"},
                               place_additional_template=False)
                if "after_hit" in u:
                    outcome["burning_token"] = _burning_token(**u["after_hit"])
            elif u.get("ready") is None:
                outcome["request"] = "readiness_before_disruption"
            else:
                outcome["sensory"] = flash_effect(u["ready"], u["reflex"], u["face"], modifier)
        outcomes[key] = outcome
    return {**result, "units": outcomes}


def storage_breach(*, detonated=False, source=None, hit=None, penetration=None, face=None,
                   units=None, storage_regions=None, spill_regions=None):
    """One tile's linked storage pieces share a single triggered flag.

    Supply each unit's measured gaps to the component pieces; each qualifying
    unit takes just one hit. Spill regions determine the persistent board area
    only. The later entry rule owns the consequences of entering that area.
    """
    if _flag(detonated):
        return {"targetable": False, "triggered_now": False}
    if source not in ("ranged", "circle", "template", "stray", "contact", "other"):
        raise ValueError("Identify the board event")
    if source in ("contact", "other") or not _flag(hit):
        return {"targetable": True, "tested": False}
    if face is None:
        return {"request": "d6_minus_signed_penetration"}
    if type(penetration) is not int:
        raise ValueError("Supply the signed profile modifier, zero for no modifier")
    total = d6(face) - penetration
    if total >= 4:
        return {"targetable": True, "total": total, "triggered_now": False}
    result = {"targetable": False, "total": total, "triggered_now": True, "detonated": True,
              "affected_radius": 3, "profile": _profile(5, 0, 2),
              "burning_until": "battle_end", "entry_rule": "m.terrain_fuel_storage_afterburn"}
    if storage_regions is not None or spill_regions is not None:
        occupied = _unit_ids(storage_regions)
        spilled = _unit_ids(spill_regions)
        result["burning_regions"] = list(dict.fromkeys(occupied + spilled))
    else:
        result["burning_footprint"] = ["former_storage_regions", "spill_regions"]
    if units is None:
        return {**result, "request": "measured_units"}
    affected = {}
    for key, u in _indexed(units).items():
        gaps = [_distance(gap) for gap in u["storage_gaps"]]
        if not gaps:
            raise ValueError("Supply a measured gap to at least one storage piece")
        if min(gaps) > 3:
            continue
        posture = u["posture"]
        _posture(posture)
        affected[key] = {"suppression_triggered": True,
                         "posture_before_hit": SUPPRESSED if posture == UPRIGHT_FREE else posture, "hits": 1}
        if "after_hit" in u:
            affected[key]["burning_token"] = _burning_token(**u["after_hit"])
    return {**result, "units": affected}


RULES = {"m.terrain_fuel_pipe_breach": pipe_breach, "m.terrain_fuel_storage_breach": storage_breach}
