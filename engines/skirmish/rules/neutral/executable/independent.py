"""General optional unit and stationary hazard procedures on pages 406–407."""
from .ambush import _count, _distance
from .cachebattle import _flag
from .rounds import d6


def civilian(number, controller):
    if controller not in ("moderator", "third_player"):
        raise ValueError("Unknown independent controller")
    return {"count": _count(number), "controller": controller, "activation": "final_phase",
            "placement": "moderator_choice", "actions": "controller_choice", "ratings_rule": "m.crowd_profile"}


def nonplayer_profile(kind):
    table = {
        "ordinary_bystander": ("m.crowd_profile", "moderator_choice_prefer_common_inexpensive"),
        "protected_agent": ("m.protected_profile", "usual_protection_field_and_sidearm"),
        "recruitable_unit": ("m.recruit_setup", "agree_on_depicted_items_before_play"),
        "independent_pursuer": ("m.surrounded_setup", "unarmed"),
    }
    if kind not in table:
        raise ValueError("Unknown optional unit profile")
    rule, loadout = table[kind]
    return {"profile_rule": rule, "loadout": loadout}


def place(agreed, deployed_crews, nearest_unit, defender=None, rolloff_winner=None):
    if not _flag(agreed) or not _flag(deployed_crews):
        return {"permitted": False}
    placer = defender if defender is not None else rolloff_winner
    if placer is None:
        return {"request": "rolloff_winner"}
    legal = nearest_unit is None or _distance(nearest_unit) > 6
    return {"permitted": legal, "placer": placer}


def trigger(gap, face=None):
    distance = _distance(gap)
    if distance > 6:
        return {"attacks": False}
    die = d6(face)
    if die != 6 and die <= distance:
        return {"attacks": False}
    return {"attacks": True, "count": 1, "contact_accuracy": 4, "strength": 6,
            "penetration": -2, "damage": 3, "reach": 6, "displacement": True}


RULES = {"m.civilian_control": civilian, "m.independent_profile_catalog": nonplayer_profile,
         "m.proximity_place": place, "m.proximity_trigger": trigger}
