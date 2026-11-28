"""Combat visibility and illumination under the optional darkness rules."""
from .cachebattle import _distance, _flag
from .rounds import d6


def conceal(darkness, revealed=False, burning=False, burnout_field=False, constant_light=False,
            illuminated=False):
    hidden = _flag(darkness) and not any(map(_flag, (revealed,burning,burnout_field,constant_light,illuminated)))
    return {"concealed": hidden}


def target_range(action, inches, concealed, ordinary_legal, enhanced_ranged_sight=False):
    if action not in ("ranged","charge"):
        raise ValueError("Choose a ranged attack or charge")
    limit = 12 if action == "ranged" and _flag(enhanced_ranged_sight) else 3
    hidden = _flag(concealed)
    return {"target_eligible": _flag(ordinary_legal) and (not hidden or _distance(inches) <= limit),
            "darkness_limit": limit if hidden else None}


def reveal(concealed, attack, silent=False, powered=False):
    if attack not in ("ranged","contact"):
        raise ValueError("Choose ranged or contact")
    triggers = not _flag(silent) if attack == "ranged" else _flag(powered)
    return {"replace_concealment_with_revealed": _flag(concealed) and triggers}


def restore(darkness, revealed, burning=False, burnout_field=False, constant_light=False, illuminated=False):
    if not _flag(darkness):
        return {"restore_concealment": False}
    hidden = conceal(True, False, burning, burnout_field, constant_light, illuminated)["concealed"]
    return {"restore_concealment": _flag(revealed) and hidden}


def light_area(event, darkness=True, circular=False, hit=(), touched=(), face=None):
    if event == "attack":
        affected = list(dict.fromkeys([*hit, *(touched if _flag(circular) else ())]))
        return {"revealed": affected if _flag(darkness) else [], "leave_marker": circular}
    if event == "while_marker_present":
        return {"illuminated": list(dict.fromkeys(touched))}
    if event == "end_phase":
        return {"remove_marker": d6(face) >= 4}
    raise ValueError("Unknown illumination window")


RULES = {"m.dark_conceal": conceal, "m.dark_range": target_range, "m.dark_reveal": reveal,
         "m.dark_restore": restore, "m.dark_light_area": light_area}
