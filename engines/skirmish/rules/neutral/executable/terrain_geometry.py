"""Optional industrial rules (p30) and agreed open-board feature geometry (pp32–42).

A surface region is a named portion of the actual board bounded by the players.
Split regions at fixture edges and distinguish ground from overhead walkways.
These labels can describe irregular shapes; this module chooses no scale or
shape. Occupancy reports geometry only. Each terrain effect applies its own
timing, eligibility and overlap requirement.
"""
from .ambush import _unit_ids
from .cachebattle import _flag
from .measurement import measurement


def _name(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Use a nonempty board identifier")
    return value


def terrain_module(*, moderated=False, moderator_choice=None, participant_choices=None,
                   assignments=None, piece=None):
    """Apply an explicit moderator ruling or ordinary two-participant agreement.

    The assignment map is the setup understood by both participants. Omitted
    pieces keep their ordinary terrain rules and gain no additional effects.
    """
    if moderator_choice is not None:
        if not _flag(moderated):
            raise ValueError("A moderator ruling belongs to moderated play")
        enabled = _flag(moderator_choice)
    elif participant_choices is None:
        return {"request": "moderator_decision_or_participant_agreement" if _flag(moderated)
                else "participant_agreement"}
    else:
        if not isinstance(participant_choices, list) or len(participant_choices) != 2:
            raise ValueError("Supply the decisions of both participants")
        first, second = map(_flag, participant_choices)
        enabled = first and second
    if not enabled:
        return {"enabled": False, "additional_effects": []}
    if assignments is None:
        return {"enabled": True, "request": "identify_pieces_and_effects_before_play"}
    if not isinstance(assignments, dict):
        raise ValueError("Supply a mapping from terrain pieces to agreed effects")
    agreed = {_name(key): list(_unit_ids(values)) for key, values in assignments.items()}
    if piece is None:
        return {"enabled": True, "assignments": agreed}
    return {"enabled": True, "piece": _name(piece), "additional_effects": agreed.get(piece, [])}


# Rules for the identified feature determine what subsequent contact means.
AREA_FEATURES = {"heated_pit", "open_current", "trapping_vat", "suction_fixture",
                 "compaction_pit", "fuel_storage", "spore_area", "collapsed_section",
                 "flood_water", "darkness"}


def hazard_geometry(*, feature, regions=None, occupied_regions=None, nests=None, nearest_points=None,
                    crossed_features=None, no_ground_layout=False, landing_region=None):
    """Query already designated terrain, or report which measurement the table must provide.

    For nests provide a separate pair of nearest base/feature points for each
    site and any measurement obstructions. Return each measurement separately;
    the nest rule determines which distances trigger an effect.
    """
    if feature == "nest_sites":
        if nests is None:
            return {"request": "identify_individual_nest_sites"}
        sites = _unit_ids(nests)
        if nearest_points is None:
            return {"nest_sites": sites.copy()}
        if not isinstance(nearest_points, dict) or set(nearest_points) != set(sites):
            raise ValueError("Supply the observed nearest points for every identified nest")
        obstacles = {} if crossed_features is None else crossed_features
        if not isinstance(obstacles, dict) or not obstacles.keys() <= set(sites):
            raise ValueError("Associate measurement obstructions with identified nests")
        return {"measurements": {site: measurement("open", True, False, closest_points=nearest_points[site],
                                                  crossed_features=obstacles.get(site, ())) for site in sites}}
    if feature == "fall_destination":
        if landing_region is not None:
            return {"observed_landing": _name(landing_region)}
        if _flag(no_ground_layout):
            return {"unresolved": "no_landing_observed_on_layout_without_ground"}
        return {"request": "identify_actual_landing"}
    if feature not in AREA_FEATURES:
        raise ValueError("Choose an adapted area feature, nest sites or an observed fall destination")
    if regions is None:
        return {"request": "identify_feature_boundaries"}
    defined = _unit_ids(regions)
    if occupied_regions is None:
        # Retain a copy, in particular the fuel-storage footprint after its model is removed.
        return {"feature": feature, "regions": defined.copy()}
    occupied = _unit_ids(occupied_regions)
    if not occupied:
        return {"request": "identify_surface_regions_occupied_on_board"}
    contact = [key for key in occupied if key in defined]
    return {"overlapping_regions": contact, "partly_or_wholly_inside": bool(contact),
            "wholly_inside": len(contact) == len(occupied)}


RULES = {"m.terrain_module": terrain_module, "m.terrain_hazard_geometry": hazard_geometry}
