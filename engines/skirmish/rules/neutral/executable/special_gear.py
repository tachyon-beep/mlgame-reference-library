"""Resolve special equipment from profiles on pages 73–77."""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .dice import three
from .rounds import d6


def ability_accumulator(event, counters, face=None, bearer_used_or_targeted=False):
    current = _count(counters)
    if current > 5:
        raise ValueError("The device is removed upon reaching six counters")
    if event == "ability_resolved":
        total = current + int(_flag(bearer_used_or_targeted))
        return {"counters": total if total < 6 else 0, "remove_item": total == 6, "injury_dice": int(total == 6)}
    if event != "trigger":
        raise ValueError("Unknown counter event")
    fired = current > 0 and d6(face) <= current
    return {"counters": 0 if fired else current, "use_known_ability_without_resolve": fired}


def companion_target_gate(reasoning, dice, owner_gap=None, borrow=False, owner_reasoning=None):
    if _flag(borrow):
        if owner_gap is None or _distance(owner_gap) > 3:
            raise ValueError("Owner must be within three inches of the target")
        reasoning = owner_reasoning
    success = characteristic("t.reasoning", reasoning, dice)["passed"]
    return {"resolve_attack": success, "action_wasted": not success}


def redirect_persistent_injury(bearer, roster, code, bearer_was_removed, recipient=None):
    if type(code) is not int or code//10 not in range(1,7) or code%10 not in range(1,7):
        raise ValueError("Supply a valid paired-die injury code")
    if bearer not in roster or (recipient is not None and (recipient == bearer or recipient not in roster)):
        raise ValueError("Transfer only to another roster member")
    return {"apply_injury_to": recipient or bearer, "bearer_still_removed": _flag(bearer_was_removed),
            "remove_substitute_if_on_board": recipient is not None and code >= 61}


def grant_skill_after_injury(unit, survived=None, group=None, slot=None):
    groups = ("mobility","physical","contact","concealment","resolve","command","logistics","ranged")
    if survived is None:
        return {"unit": unit, "request": "persistent_injury"}
    if not _flag(survived):
        return {"consume": True, "grant_skill": None}
    if group is None:
        return {"request": "choose_skill", "groups": list(groups)}
    if group not in groups or type(slot) is not int or not 1 <= slot <= 6:
        raise ValueError("Choose a skill in one of the eight permitted groups")
    return {"consume": True, "grant_skill": f"skill.{group}.{slot}", "recipient": unit}


def low_light_goggles(event, distance=None, revealed=False, face=None):
    if event == "darkness":
        return {"within_visibility_limit": _flag(revealed) or _distance(distance) <= 12}
    if event == "smoke":
        return {"may_target_through": True}
    if event == "flash":
        return {"modified_reflex_roll": d6(face) + 1}
    raise ValueError("Unknown goggle event")


def temporary_round_boost(event, used_this_battle=False, minor_injuries=0, face=None):
    if event == "start_activation":
        if _flag(used_this_battle):
            return {"permitted": False}
        return {"permitted": True, "used_this_battle": True, "minor_injuries": max(0,_count(minor_injuries)-1),
                "until_round_end": {"movement": 2, "strength": 2, "resistance": 2}}
    if event == "start_final_phase_after_use":
        return {"injury_dice": int(d6(face) == 1)}
    raise ValueError("Unknown boost window")


def ratings_harness(variant, functional=True, existing_claw_or_harness=False):
    if variant not in ("partial","full"):
        raise ValueError("Unknown harness variant")
    if _flag(existing_claw_or_harness):
        return {"eligible": False}
    active = int(_flag(functional))
    penalty = active if variant == "partial" else 0
    return {"eligible": True, "strength_modifier": 2*active, "resistance_modifier": active,
            "movement_modifier": -penalty, "reflex_target_modifier": penalty,
            "cumbersome_ranged_once_action": bool(active)}


def place_single_bounty(event, target, classification=None, already_has_bounty=False):
    if event == "place":
        legal = classification == 1 and not _flag(already_has_bounty)
        return {"new_bounty": target if legal else None, "consume_item": legal}
    if event not in ("fulfilled","target_died","campaign_ended","ongoing"):
        raise ValueError("Unknown bounty event")
    return {"bounty_remains": event == "ongoing"}


def binding_recovery_dice(assisting, ordinary_pool, dice=None, selected_index=None, resistance=None, campaign=False):
    from .binding import recovery
    required = _count(ordinary_pool) + (2 if _flag(assisting) else 1)
    if dice is None:
        return {"roll_injury_dice": required, "retain": 1}
    if len(dice) != required or _count(selected_index) >= required:
        raise ValueError("Supply the adjusted injury pool and one valid selection")
    return recovery(resistance, list(map(d6,dice))[selected_index], campaign)


def map_use(elect, opponent_has_map, won_rolloff):
    if not _flag(elect):
        return False
    if _flag(opponent_has_map) and won_rolloff is None:
        return None
    return not opponent_has_map or _flag(won_rolloff)


def environment_cache_map(event, elect=True, opponent_has_map=False, won_rolloff=None, face=None):
    use = map_use(elect, opponent_has_map, won_rolloff)
    if use is None:
        return {"request": "rolloff"}
    if event == "initial_environment":
        return {"may_replace_initial_environment": use}
    if event == "deployment":
        return {"optional_containers": 4 if use else 0, "placement": "anywhere"}
    if event == "after_game":
        return {"remove_map": use and d6(face) < 4}
    raise ValueError("Unknown map window")


def scenario_map(elect=True, opponent_has_map=False, won_rolloff=None, saved_type=None,
                 face=None, authentication_face=None, won=False, reward_face=None,
                 deployment_face=None, adjustment=0, scenario_total=None):
    use = map_use(elect, opponent_has_map, won_rolloff)
    if use is None:
        return {"request": "rolloff"}
    if not use:
        return {"apply_map": False}
    kind = d6(saved_type if saved_type is not None else face)
    if kind == 3 and saved_type is None:
        if authentication_face is None:
            return {"request": "authenticate_map_d6"}
        if d6(authentication_face) < 6:
            kind = 1
    if kind == 1:
        return {"opponent_chooses_scenario": True, "remove_map": True}
    if kind == 3:
        return {"saved_type": 3, "extra_income": 20*d6(reward_face) if _flag(won) else 0}
    if kind == 5:
        return {"saved_type": 5, "deferred_deployment_count": three(deployment_face),
                "grant": "m.skill_deferred_deployment", "expires": "scenario_end"}
    limits = {2: (-1,0,1), 4: (-2,0,2), 6: range(-3,4)}
    if type(adjustment) is not int or adjustment not in limits[kind]:
        raise ValueError("Invalid adjustment for this map")
    return {"saved_type": kind, "scenario_total": _count(scenario_total) + adjustment}


RULES = {"m.equipment_"+fn.__name__: fn for fn in (ability_accumulator, companion_target_gate,
         redirect_persistent_injury, grant_skill_after_injury, low_light_goggles, temporary_round_boost,
         ratings_harness, place_single_bounty, binding_recovery_dice, environment_cache_map, scenario_map)}
