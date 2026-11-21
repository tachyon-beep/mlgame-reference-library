"""Rank-specific protection and roster equipment. Positions and rolls are supplied observations."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .consumable_tables import compulsory
from .impact import impact_save
from .rounds import d6


def headgear_save(profile, selected, die=None, armour_target=None, penetration=0, bonus=0, forbidden=False):
    if type(profile) is not int or profile not in range(1,5):
        raise ValueError("Select a headgear profile from one to four")
    if selected == "independent" and profile == 4:
        return impact_save(6, 0, 0, forbidden, die)
    if selected == "field":
        return {"resolve_field_separately": True, "headgear_bonus": 0}
    if selected != "armour":
        raise ValueError("Choose one eligible save route")
    return impact_save(armour_target, penetration, _count(bonus) + int(profile != 4), forbidden, die)


def headgear_recovery(code, face=None):
    if code not in (51,52):
        return {"use_ordinary_injury": True}
    passed = d6(face) == 6
    return {"apply_rating_loss": not passed, "injury_absence": True}


def headgear_charge(profile, would_attack_bearer, resolve=None, dice=None):
    needed = profile == 2 and _flag(would_attack_bearer)
    passed = not needed or characteristic("t.resolve", resolve, dice)["passed"]
    return {"charge_continues": passed, "activation_ends_before_moving": not passed}


def headgear_target(profile, targets_enemy_wearer, action, resolve=None, dice=None):
    needed = profile in (3,4) and _flag(targets_enemy_wearer) and action in ("basic_contact","basic_shoot")
    passed = not needed or characteristic("t.resolve", resolve, dice)["passed"]
    return {"perform_action": passed, "action_spent_without_effect": not passed}


def sample_defense(attack_shape):
    return {"armour_target": 5 if attack_shape in ("circle","template") else 6}


def cache_deploy(defending, elected, friendly_gap, inside_zone=True, availability_face=None):
    available = not _flag(defending) or d6(availability_face) >= 5
    deployed = available and _flag(elected) and _flag(inside_zone) and _distance(friendly_gap) <= 1
    return {"available": available, "placed": deployed, "delete_from_inventory": deployed}


def dose_command(event, officer_rank=None, nominees=(), eligible_ready_wearers=(), limit=None,
                engaged=False, incapacitated=False, visible_enemy_in_charge_reach=False):
    if event == "activation":
        return compulsory(engaged=engaged, incapacitated=incapacitated,
                          visible_enemy_in_charge_reach=visible_enemy_in_charge_reach)
    if event == "post_battle":
        return {"unresolved": "whether_continuous_effect_counts_as_dose_use"}
    if event == "assign_controller":
        return {"eligible": officer_rank in ("commander","deputy"), "controllers_for_all_wearers": 1}
    if event == "controller_group":
        if officer_rank not in ("commander","deputy"):
            return {"permitted": False}
        maximum = (2 if officer_rank == "commander" else 1) if limit is None else _count(limit)
        group = set(nominees)
        return {"permitted": len(group) == len(nominees) and len(group) <= maximum and group <= set(eligible_ready_wearers)}
    raise ValueError("Unknown controller event")


def single_use_area_table(face, user, enemies=(), placement_face=None, marker_gaps=None,
                          touches_first=None, covered_by_marker=None, injury_faces=None):
    result = d6(face)
    if result in (1,6):
        targets = [user] if result == 1 else list(dict.fromkeys(enemies))
    else:
        count = 1 if result <= 3 else 3
        if placement_face is None:
            return {"request": "roll_placement_distance", "marker_count": count, "diameter_inches": 5}
        limit = d6(placement_face)
        if marker_gaps is None:
            return {"request": "place_markers", "count": count, "first_within": limit, "diameter_inches": 5}
        if len(marker_gaps) != count or _distance(marker_gaps[0]) > limit:
            raise ValueError("Invalid marker count or first-marker range")
        if count == 3 and (len(touches_first or ()) != 2 or not all(map(_flag,touches_first))):
            raise ValueError("Both additional markers must touch the first")
        if covered_by_marker is None or len(covered_by_marker) != count:
            return {"request": "identify_covered_units"}
        targets = list(dict.fromkeys(unit for group in covered_by_marker for unit in group))
    faces = injury_faces or {}
    if not set(faces) <= set(targets):
        raise ValueError("Supply injury dice only for affected units")
    return {"consume_item": True, "required_dice_for": [u for u in targets if u not in faces],
            "injury_faces": {u: (5 if d6(f)==6 and result==6 else f) for u,f in faces.items()}}


def remove_door(strength, elect, opened=False):
    return {"effective_strength": _count(strength) + 4 * int(_flag(elect)),
            "remove_door_if_opened": elect and _flag(opened)}


RULES = {"m.variant_headgear_"+fn.__name__.removeprefix("headgear_"): fn for fn in
         (headgear_save,headgear_recovery,headgear_charge,headgear_target)}
RULES.update({"m.sample_defense": sample_defense, "m.supply_cache_deploy": cache_deploy,
              "m.equipment_permanent_dose_command": dose_command, "m.equipment_single_use_area_table": single_use_area_table,
              "m.equipment_open_remove_door": remove_door})
