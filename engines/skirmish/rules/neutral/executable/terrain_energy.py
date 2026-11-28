"""Optional tabletop terrain tokens. Points are labels supplied by the board.

The fixture hit, the resulting marker, and the ordinary thrown profile are
separate events. Apply a marker-generated hit directly to an affected piece.
It does not generate a second marker or consume another supply token.
"""
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .combat_core import _indexed, area_circle_declare, area_recipients, shot_stray
from .containers import cache_use, carry
from .profile_catalogue import RULES as PROFILES
from .rounds import d6


PROFILE = "m.profile_catalogue_throw_overheat"


def _point(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Supply a nonempty board-point label")
    return value


def hazard_target(*, stage, designated, attack, hit=None, chosen_point=None, original_used_cover=False,
                  fixture_id=None, candidates=None, potential_hits=1, faces=None, nearest_point=None,
                  cover_ruling=None):
    """Use deliberate after ordinary eligibility, or stray for a miss at a covered unit.

    Supply the fixture among the measured intervening candidates. The printed
    fixture rule calls for a check when it grants cover; the general procedure
    uses a one-inch line. If those criteria disagree, ask for a table ruling.
    """
    if attack not in ("ranged", "contact") or stage not in ("deliberate", "stray"):
        raise ValueError("Choose a ranged/contact attack and deliberate/stray stage")
    if not _flag(designated):
        return {"eligible": False}
    if stage == "deliberate":
        if chosen_point is None:
            return {"request": "choose_point_on_fixture"}
        point = _point(chosen_point)
        if hit is None:
            return {"treat_as_opposing_unit": True, "point": point, "request": "ordinary_hit_result"}
        hits = int(_flag(hit))
    else:
        if attack != "ranged" or _flag(hit) or not _flag(original_used_cover):
            return {"eligible": False}
        if candidates is None:
            return {"request": "measured_stray_candidates_including_fixture"}
        candidate = _indexed(candidates).get(fixture_id)
        if candidate is None:
            raise ValueError("Include the covering fixture among the board measurements")
        if _distance(candidate['distance_to_segment']) > 1 and not _flag(candidate['engages_target']):
            if cover_ruling is None:
                return {"unresolved": "cover_fixture_outside_ordinary_stray_corridor"}
            if cover_ruling not in ("cover_qualifies", "ordinary_corridor"):
                raise ValueError("Select cover_qualifies or ordinary_corridor")
            if cover_ruling == "cover_qualifies":
                # Include this token in the ordinary at-risk set, retaining its actual order.
                candidates = [dict(c, distance_to_segment=0) if c is candidate else c for c in candidates]
        if faces is None:
            return {"request": "ordered_stray_d6_faces"}
        stray = shot_stray(candidates, potential_hits, faces)
        hits = stray['recipients'].count(fixture_id)
        if not hits:
            return {"stray": stray, "fixture_hits": 0}
        if nearest_point is None:
            return {"stray": stray, "fixture_hits": hits, "request": "fixture_point_nearest_original_target"}
        point = _point(nearest_point)
    result = {"fixture_hits": hits}
    if stage == "stray":
        result['stray'] = stray
    if hits:
        result.update(point=point, resolve_fixture_effect=True, ordinary_wound_or_save=False)
    return result


def energy_pipe_breach(*, hit, active=True, strength=None, face=None, point=None, units=None,
                       screening_ruling=None):
    """One resolved hit. Unit rows record tabletop overlap, screening, reflex and die.

    The fixture names every touched unit. Normal circular-marker rules screen
    a unit behind a wall or solid piece. Require a ruling only where it matters.
    """
    if not _flag(hit) or not _flag(active):
        return {"check_due": False}
    if strength is None:
        return {"unresolved": "hit_profile_has_no_resolved_numeric_strength"}
    if face is None:
        return {"request": "one_d6_plus_profile_strength"}
    total = d6(face) + _count(strength)
    if total < 9:
        return {"total": total, "breach": False}
    result = {"total": total, "breach": True, "marker_diameter": 5}
    if point is None:
        return {**result, "request": "point_hit_on_fixture"}
    result['centre'] = _point(point)
    if units is None:
        return {**result, "request": "observed_bases"}
    observed = _indexed(units)
    ordinary = area_recipients("circle", units)['recipients']
    touched = [u['id'] for u in units if u['overlapped']]
    if touched != ordinary and screening_ruling is None:
        return {**result, "unresolved": "screened_base_touched_by_fixture_marker"}
    if screening_ruling not in (None, "all_touched", "ordinary_screening"):
        raise ValueError("Select all_touched or ordinary_screening")
    required = touched if screening_ruling == "all_touched" else ordinary
    if any(observed[k].get('face') is None for k in required):
        return {**result, "reflex_checks_due": required}
    failures = [k for k in required if not characteristic('t.reflex', observed[k]['reflex'],
                                                           [observed[k]['face']])['passed']]
    return {**result, "tested": required, "one_profile_hit_each": failures, "hit_profile": PROFILE}


def energy_canister(*, stage, present, gap, family=None, cache=None, movement=None,
                    bearer_strength=None, ordinary_attack_legal=None, marker=None):
    """The cache benefit, carry action and committed use have separate eligibility.

    The caller verifies ordinary attack legality before committing the token.
    For an optional point target, supply its visibility and distance in marker.
    The consumed board token is independent of any carried supply inventory.
    """
    if stage not in ("cache", "carry", "throw"):
        raise ValueError("Select cache, carry or throw")
    if not _flag(present):
        return {"eligible": False}
    gap = _distance(gap)
    if stage == "cache":
        if family not in ("energy_sidearm", "energy_longarm", "energy_heavy", "combined_with_energy", "other"):
            raise ValueError("Identify the item family for the cache check")
        if gap > 1 or family == "other":
            return {"eligible": False}
        return {"eligible": True, **cache_use(gap=gap, **(cache or {}))}
    if stage == "carry":
        if movement is None:
            return {"request": "ordinary_container_carry_inputs"}
        return carry(gap=gap, object_kind="supply_cache", **movement)
    if gap != 0 or not _flag(ordinary_attack_legal):
        return {"eligible": False}
    profile = PROFILES[PROFILE]("standard", 0, bearer_strength=bearer_strength)
    result = {"eligible": True, "profile": PROFILE, "mode": "standard", "hit_roll_modifier": -2,
              "long_limit": profile['long_limit'], "marker_diameter": profile['profile']['area_diameter_inches']}
    if marker is not None:
        declared = area_circle_declare(long_limit=result['long_limit'], diameter=result['marker_diameter'], **marker)
        if not declared['allowed']:
            return {"eligible": False, "remove_token": False}
        result['marker'] = declared
    return {**result, "remove_token": True}


RULES = {"m.terrain_hazard_target": hazard_target, "m.terrain_energy_pipe_breach": energy_pipe_breach,
         "m.terrain_energy_canister": energy_canister}
