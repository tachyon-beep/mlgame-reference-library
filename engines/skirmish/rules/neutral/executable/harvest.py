"""Resource-deposit encounter. The caller supplies shuffled draws, board measurements and dice."""
from functools import lru_cache
import json
from pathlib import Path

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3


@lru_cache(maxsize=1)
def _parameters():
    path = Path(__file__).resolve().parents[1] / "mechanics.json"
    return {r["id"]: r["parameters"] for r in json.loads(path.read_text())["mechanics"]
            if r["id"] in ("m.harvest_power", "m.harvest_defences")}


def resistance(rating, face, breathing_equipment, reading=None):
    protected = _flag(breathing_equipment)
    if protected and reading is None:
        return {"unresolved": "resistance_modifier_operand",
                "pass_if_rating": d6(face) <= rating + 2, "pass_if_die": face + 2 <= rating}
    if reading not in (None, "rating", "die"):
        raise ValueError("Choose rating or die for the equipment modifier")
    return characteristic("t.resistance", rating, [face],
                          rating_improvement=2 if protected and reading == "rating" else 0,
                          roll_modifier=2 if protected and reading == "die" else 0)


def setup(crew_d3, priority_side, moderated=False, extra_deposits=0):
    if len(crew_d3) != 2 or type(priority_side) is not int or priority_side not in (0, 1):
        raise ValueError("Supply two D3 faces and the priority holder")
    count = 4 + _count(extra_deposits)
    if not _flag(moderated) and extra_deposits:
        raise ValueError("Additional deposits require moderated placement")
    return {"chosen_crew_sizes": [4+_d3(face) for face in crew_d3],
            "initial_random_cards": [2,2], "deposit_placers":
                ["moderator"]*count if moderated else [(priority_side+i)%2 for i in range(count)],
            "behind_locked_doors": moderated}


def card(face, shuffled_remaining):
    if d6(face) >= 4:
        return {"apply_card": True}
    if not shuffled_remaining:
        return {"apply_card": False, "discard": True, "unresolved": "replacement_deck_empty"}
    return {"apply_card": False, "discard": True, "replacement": shuffled_remaining[0],
            "remaining": shuffled_remaining[1:]}


def collect(upright_free, base_contact, slots, reasoning, faces=None, exhaustion_die=None,
            exhaustion_modifier=0):
    if not (_flag(upright_free) and _flag(base_contact) and _count(slots) >= 2):
        return {"eligible": False}
    passed = characteristic("t.reasoning", reasoning, faces)["passed"]
    if passed and exhaustion_die is None:
        return {"request": "exhaustion_d6"}
    if not passed and exhaustion_die is not None:
        raise ValueError("Only a successful harvest tests exhaustion")
    if type(exhaustion_modifier) is not int:
        raise ValueError("Supply an integer die modifier")
    return {"eligible": True, "slots_spent": 2, "markers_gained": int(passed),
            "exhausted": passed and d6(exhaustion_die)+exhaustion_modifier >= 6, "test_exposure": True}


def exposure(resistance_check_passed, voluntary, already_user_with_power, face=None):
    if _flag(resistance_check_passed) and not _flag(voluntary):
        return {"effect": "none"}
    if face is None:
        return {"request": "effect_d6"}
    if d6(face) <= 3:
        return {"effect": "immediate_opponent_controlled_activation"}
    if _flag(already_user_with_power):
        return {"effect": "none"}
    return {"effect": "temporary_ability_status_and_one_power", "roll_modifier": 2 if face == 6 else 0,
            "expires": "battle_end", "draw": "m.harvest_power"}


def power(face=None, known_encounter_ability=None):
    entries = _parameters()["m.harvest_power"]["faces"]
    if known_encounter_ability is not None:
        if known_encounter_ability not in entries or face is not None:
            raise ValueError("Retain the existing encounter ability without another draw")
        return {"rule": known_encounter_ability}
    return {"rule": entries[d6(face)-1]}


def displace(kind, visible, distance, hit, displacement_d3=None):
    if kind not in ("enemy","obstacle"):
        raise ValueError("Choose an enemy or an obstacle")
    if not _flag(visible) or _distance(distance)>12:
        return {"eligible": False}
    if not _flag(hit):
        return {"eligible": True, "move_inches": 0}
    if kind == "obstacle":
        return {"eligible": True, "unresolved": "obstacle_hit_effect"}
    return {"eligible": True, "move_inches": _d3(displacement_d3), "direction": "chosen"}


def action_cap(distance, same_round):
    return {"action_cap": 1 if _flag(same_round) and _distance(distance)<=12 else None}


def moderation(locked_defences, turrets_enabled, patrol_enabled, single_player_side):
    turrets = _flag(turrets_enabled)
    return {"locked_defences": _flag(locked_defences), "turret": ({"ranged_accuracy":5,"resistance":5,
            "reserve_points":2,"always_ready":True,"posture":"t.upright_free",
            "reaction":"m.skill_interrupt_visible_action","item_profiles":dict(_parameters()["m.harvest_defences"]["item_profiles"])}
            if turrets else None), "patrol": _flag(patrol_enabled),
            "moderator_opposes_single_side": patrol_enabled and _flag(single_player_side)}


def result(round_end, present, retained, withdrew=None, eligible_winners=None, extra_faces=None):
    _counts(present,sides=2)
    totals = _counts(retained,sides=2).copy()
    if withdrew is not None:
        if type(withdrew) is not int or withdrew not in (0,1):
            raise ValueError("Use side 0 or 1")
        winner = 1-withdrew
        units = _unit_ids(eligible_winners or [])
        bonus = {} if extra_faces is None else extra_faces
        if bonus and set(bonus)!=set(units):
            raise ValueError("Roll for each eligible winner if claiming bonus markers")
        totals[winner] += sum(_d3(v) for v in bonus.values())
        return {"ended": True,"winner":winner,"markers":totals,"extra_markers":dict(bonus)}
    if not _flag(round_end) or 0 not in present:
        return {"ended":False}
    return {"ended":True,"winner":None if totals[0]==totals[1] else int(totals[1]>totals[0]),"markers":totals}


def store(carriers, keep, sale_faces, distributions=None):
    total=sum(_count(c["markers"]) for c in carriers if not _flag(c["casualty"]))
    if _count(keep)>total or len(sale_faces)!=total-keep:
        raise ValueError("Keep or sell each retained marker once")
    award = {"stored_bags": keep, "currency": 10*sum(d6(v) for v in sale_faces)}
    if distributions is not None:
        if not isinstance(distributions, dict) or any(not isinstance(unit, str) or not unit for unit in distributions):
            raise ValueError("Supply recipient IDs and assigned bag counts at equipment distribution")
        given = sum(_count(count) for count in distributions.values())
        if given > keep:
            raise ValueError("Cannot distribute more bags than are available")
        award.update(stored_bags=keep-given, assigned_bags=dict(distributions))
    return award


def consume(bags, spend_action, already_user_with_power, effect_face=None):
    if not _count(bags) or not _flag(spend_action):
        return {"bags":bags,"slots_spent":0}
    if effect_face is None:
        return {"request":"effect_d6"}
    return {"bags":bags-1,"slots_spent":1,**exposure(True,True,already_user_with_power,effect_face)}


def experience(participated, harvested, casualty, first_power_success):
    return {"experience":int(_flag(participated))+int(_flag(harvested) and not _flag(casualty))
            +int(_flag(first_power_success))}


def standing(participated, successful_harvests):
    return {"standing_delta":int(_flag(participated))+3*int(_count(successful_harvests)>=5)}


def burning_item(carried, ranged_item, maintained, ordinary_property=False):
    eligible = _flag(carried) and _flag(ranged_item)
    return {"eligible": eligible, "has_property": _flag(ordinary_property) or (eligible and _flag(maintained))}


def forced_supply(enemy, distance, selected_item, enemy_items):
    eligible = _flag(enemy) and _distance(distance) <= 18 and selected_item in _unit_ids(enemy_items)
    return {"eligible": eligible, "immediate_check_item": selected_item if eligible else None,
            "next": "m.supply_check" if eligible else None}


def panic(enemy, distance, composure, faces, neighbours, already_panicked=False):
    from .panic import _support_bonus
    if not _flag(enemy) or _distance(distance) > 18:
        return {"eligible": False}
    check = characteristic("t.composure", composure, faces, roll_modifier=_support_bonus(neighbours)-3)
    failed = not check["passed"]
    return {"eligible": True, "total": check["total"], "panicked": _flag(already_panicked) or failed,
            "newly_panicked": failed and not already_panicked}


def mobility(maintained, movement_inches, contact_accuracy, ranged_accuracy, reflex):
    active = _flag(maintained)
    targets = [contact_accuracy, ranged_accuracy, reflex]
    if any(type(x) is not int or x < 2 for x in targets):
        raise ValueError("Supply the three ordinary rating targets (2 or more)")
    enhanced = [max(2, x-int(active)) for x in targets]
    return {"movement_inches": _distance(movement_inches) + 3*int(active),
            "contact_accuracy": enhanced[0], "ranged_accuracy": enhanced[1], "reflex": enhanced[2]}


RULES={"m.harvest_ranged_condition":burning_item,"m.ability_force_supply_check":forced_supply,
       "m.ability_induce_panic":panic,"m.ability_improve_mobility":mobility,"m.harvest_resistance":resistance,"m.harvest_setup":setup,"m.harvest_card":card,"m.scenario_harvest_deposit":collect,
       "m.scenario_harvest_exposure":exposure,"m.harvest_power":power,"m.harvest_displace":displace,
       "m.harvest_action_cap":action_cap,"m.harvest_defences":moderation,"m.harvest_result":result,
       "m.harvest_store":store,"m.harvest_consume":consume,"m.harvest_experience":experience,
       "m.harvest_standing":standing}
