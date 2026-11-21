"""Resolve the two six-profile equipment tables and their actions on pages 70 and 74."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .rounds import d6
from .unknown_devices import assign_device

ORDINARY = ["failure", "scan", "cut", "elevation", "projection", "sidearm"]
ALTERNATE = ["unstable", "interrupt", "restriction", "injury_radius", "time", "resolve_aura"]


def identify_profile(profiles):
    def identify(event, operator, face=None, profile=None, authorized=False,
                 failed_this_game=False, reasoning=None, dice=None):
        return assign_device(profiles, event, operator, face, profile, authorized, failed_this_game, reasoning, dice)
    return identify


def draw_failure(face):
    return {"hits": d6(face), "strength": 2, "damage": 1, "destroy_item": True}


def draw_action_profiles(face):
    if face not in (2, 3):
        raise ValueError("Select a profile granting one of these actions")
    return {"action": "m.equipment_scan_enemy" if face == 2 else "m.equipment_terrain_cutter",
            "class": "t.repeatable_action" if face == 2 else "t.double_action"}


def draw_armour_layer(save_target=None, save_kind="ordinary"):
    if save_kind == "field":
        return {"save_target": save_target}
    if save_kind != "ordinary":
        raise ValueError("Identify an ordinary armour save or a protection field")
    return {"save_target": 6 if save_target is None else _count(save_target) - 1}


def draw_free_elevation(action, crosses_wall=False, crosses_impassable=False, overlaps_endpoint=False):
    applies = action in ("move", "charge")
    return {"applies": applies, "free_level_changes": applies, "ignore_falls": applies,
            "permitted_by_device": applies and not any(map(_flag,(crosses_wall,crosses_impassable,overlaps_endpoint)))}


def draw_ranged_protection(attack_class, disabled=False, face=None):
    if attack_class not in ("direct_ranged", "contact", "circle", "template"):
        raise ValueError("Unknown attack category")
    if _flag(disabled) or attack_class != "direct_ranged":
        return {"applies": False, "disabled": disabled}
    passed = d6(face) >= 4
    return {"applies": True, "save": passed, "disabled": not passed}


def draw_secondary_attack(face):
    mode = ["long_high_damage_options", "long_high_damage_options", "strength_four_template",
            "three_damage_short_removal", "repeat_or_surge", "nine_projected_areas"][d6(face)-1]
    return {"profile": "m.profile_catalogue_"+mode, "fragmentation_only": face == 6,
            "add_sidearm": True, "role_restrictions": False}


def scan_enemy(event, distance=None, enemy=True, sentry=False, face=None):
    if event == "scan":
        return {"place_revealed": _flag(enemy) and _distance(distance) <= 18}
    if event == "activation":
        return {"raise_alarm": _flag(sentry) and d6(face) == 6}
    raise ValueError("Choose scan or activation")


def terrain_cutter(target_type, distance):
    legal = target_type in ("door", "container", "damageable_terrain") and _distance(distance) <= 1
    return {"automatic_hits": 1, "strength": 8, "damage": 3} if legal else {"automatic_hits": 0}


def limit_nearby_actions(bearer, distances):
    affected = [unit for unit, gap in distances.items() if unit != bearer and _distance(gap) <= 6]
    return {"one_action_for": affected, "duration_and_later_moves": "require_table_ruling"}


def incapacitated_radius(units):
    failed = []
    pending = []
    for unit, row in units.items():
        if row["posture"] != "t.incapacitated" or _distance(row["distance"]) > 12:
            continue
        if "face" not in row:
            pending.append(unit)
        elif not characteristic("t.resistance", row["resistance"], [row["face"]])["passed"]:
            failed.append(unit)
    return {"remove_as_casualties": failed, "require_resistance_check": pending}


def market_device_faces(face, knows_interrupt=False, activation_face=None, bearer=True,
                        distance=None, resolve=None, dice=None):
    face = d6(face)
    if face == 1:
        return {"remove_item": True, "next_battle_unstable": True}
    if face == 2:
        return {"grant": "m.skill_interrupt_visible_action", "also_aim": _flag(knows_interrupt)}
    if face in (3, 4):
        return {"grant": "m.equipment_"+("limit_nearby_actions" if face == 3 else "incapacitated_radius")}
    if face == 5:
        if activation_face is None:
            return {"request": "activation_d6"}
        result = d6(activation_face)
        if result == 6:
            return {"optional_relocation_after_activation_inches": 12}
        return {"actions_this_round": 0} if result == 1 else {"additional_actions_this_round": 1}
    if _flag(bearer):
        return {"immune_to_unstable": True}
    if _distance(distance) > 6:
        return {"gain_unstable": False}
    if dice is None:
        return {"request": "resolve_check"}
    return {"gain_unstable": not characteristic("t.resolve", resolve, dice)["passed"]}


RULES = {"m.equipment_" + fn.__name__: fn for fn in (draw_failure, draw_action_profiles, draw_armour_layer,
         draw_free_elevation, draw_ranged_protection, draw_secondary_attack, scan_enemy, terrain_cutter,
         limit_nearby_actions, incapacitated_radius, market_device_faces)}
RULES.update({"m.equipment_draw_identify": identify_profile(ORDINARY),
              "m.equipment_secondary_market_draw": identify_profile(ALTERNATE)})
