"""Select a tabletop profile mode and resolve its printed range and strength."""
from copy import deepcopy
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import _records


def _band_limit(value, bearer_strength):
    if isinstance(value,dict):
        return value["user_strength_multiplier"] * _count(bearer_strength)
    return value


def _in_band(limit, inches, engaged, covered):
    if type(limit) is int:
        return inches <= limit
    if limit=="engagement":
        return engaged
    if limit=="template":
        return covered
    return False


def procedure(record):
    def resolve(mode, distance_inches, engaged=False, template_covers=False, bearer_strength=None):
        if mode not in record["parameters"]:
            raise ValueError("Choose a listed mode: " + ", ".join(record["parameters"]))
        row=deepcopy(record["parameters"][mode])
        short=_band_limit(row["short_range_inches"],bearer_strength)
        long=_band_limit(row["long_range_inches"],bearer_strength)
        inches=_distance(distance_inches)
        in_contact=_flag(engaged)
        covered=_flag(template_covers)
        band=None
        if _in_band(short,inches,in_contact,covered):
            band="short"
        elif _in_band(long,inches,in_contact,covered):
            band="long"
        strength=row["strength"]
        if isinstance(strength,dict):
            strength=_count(bearer_strength)+strength["user_modifier"]
        return {"profile":row,"range_band":band,"range_specified":short is not None or long is not None,
                "hit_modifier":row[band+"_hit_modifier"] if band else None,
                "resolved_strength":strength,"short_limit":short,"long_limit":long}
    return resolve


RULES={r["id"]:procedure(r) for r in _records() if r["id"].startswith("m.profile_catalogue_")}
