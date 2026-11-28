"""Resolve printed accessory effects on a selected tabletop item and profile."""
from .cachebattle import _flag
from .market_offers import accessory_listing

LIGHT_HOSTS = {"m.profile_catalogue_long_easy_supply", "m.profile_catalogue_supply"}
STANDARD_SIDEARMS = {"m.profile_catalogue_" + name for name in (
    "burst", "sidearm_reduced_supply_burst", "high_damage", "supply", "repeating_supply",
    "sidearm_variable_strength")}
LIGHT_CLASSES = {"sidearm", "basic", "special"}


def exclusion(host, row, host_class, installed_rows=(), host_profile=None, rapid=False,
              circular=False, community_eligible_modes=None, selected_mode=None, community_profiles=None):
    result = accessory_listing(row, host_class, installed_rows, host_profile in LIGHT_HOSTS)
    if row == 50 and community_profiles is None and community_eligible_modes is None and (_flag(rapid) or _flag(circular)):
        result["compatible_host"] = result["may_attach"] = False
    if community_profiles is not None:
        if community_eligible_modes is not None:
            raise ValueError("Supply profile observations or precomputed eligible modes")
        if not community_profiles or not isinstance(community_profiles, dict):
            raise ValueError("Supply one observation for each profile mode")
        eligible = []
        for mode, observations in community_profiles.items():
            category = observations["class"]
            same_host = host_profile in LIGHT_HOSTS
            compatible = accessory_listing(row, category, installed_rows, same_host)["compatible_host"]
            if category == "sidearm":
                second_class = "basic" if host_profile in STANDARD_SIDEARMS else "special"
                compatible &= accessory_listing(row, second_class, installed_rows, same_host)["compatible_host"]
            effect_applies = _flag(observations["beneficial"])
            if row == 50 and (observations.get("rapid", False) or observations.get("circular", False)):
                effect_applies = False
            if compatible and effect_applies and host_profile != "m.profile_catalogue_strength_scaled_direct_injury":
                eligible.append(mode)
        result["compatible_host"] = bool(eligible)
        result["may_attach"] = bool(eligible) and not result["exclusive_conflict"]
        community_eligible_modes = eligible
        result["eligible_modes"] = eligible
    if community_eligible_modes is not None:
        if not isinstance(community_eligible_modes, list):
            raise ValueError("Supply the modes qualifying under the optional profile guidance")
        result["may_attach"] = result["may_attach"] and bool(community_eligible_modes)
        result["applies_to_selected_mode"] = result["may_attach"] and selected_mode in community_eligible_modes
    return {**result, "assigned_host": host if result["may_attach"] else None}


def aim_bonus(host_class, aimed):
    return {"aim_modifier": int(_flag(aimed)) * (2 if host_class in {"basic", "special", "heavy"} else 1)}


def cost_reduction(host_class, ordinary_cost):
    if ordinary_cost not in (1, 2):
        raise ValueError("Supply the host's ordinary firing action cost")
    cost = 1 if host_class == "heavy" else ordinary_cost
    return {"action_cost": cost, "action_class": "t.once_action" if cost == 1 else "t.double_action"}


def cover_optic(host_class, cover, rapid=False, circular=False, darkness=False):
    if host_class not in {"sidearm", "basic", "special", "heavy"} or _flag(rapid) or _flag(circular):
        return {"eligible": False}
    return {"eligible": True, "cover_modifier": {"open": 0, "partial": 0, "full": -1}[cover],
            "can_target_through_smoke": True, "darkness_detection_inches": 12 if _flag(darkness) else None}


def pack(host_profile):
    if host_profile not in LIGHT_HOSTS:
        return {"eligible": False}
    return {"eligible": True, "strength": 4, "penetration": -1, "supply_target": 4,
            "automatic_reload": False}


def quiet(host_class):
    return {"gain_silent": host_class in {"basic", "sidearm"}}


def range_substitute(host_class, band, aimed, short_modifier, long_modifier):
    if band not in {"short", "long", "outside"}:
        raise ValueError("Supply the measured range band")
    if band == "outside":
        return {"in_range": False}
    use_short = band == "short" or (host_class in LIGHT_CLASSES and _flag(aimed))
    return {"in_range": True, "accuracy_modifier": short_modifier if use_short else long_modifier}


def short_bonus(host_class, short_modifier):
    return {"short_modifier": short_modifier + int(host_class in LIGHT_CLASSES)}


RULES = {"m.attachment_" + fn.__name__: fn for fn in
         (aim_bonus, cost_reduction, cover_optic, exclusion, pack, quiet, range_substitute, short_bonus)}
