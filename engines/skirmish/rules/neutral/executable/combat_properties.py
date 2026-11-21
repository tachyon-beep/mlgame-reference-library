"""Pure tabletop ability and attack-property procedures. Supply observed faces, measured
distances in inches, and blocking features in path order. D3 inputs use faces 1–3.
Effects with another rule ID transfer resolution to that procedure.
"""
from .cachebattle import _flag
from .combat_core import _distance, _indexed, profile_paired_contact_rating
from .impact import (UPRIGHT_FREE, UPRIGHT_ENGAGED, SUPPRESSED, INCAPACITATED,
                     _integer, _posture, impact_direct_injury, injury_outcome)
from .rounds import d6
from .panic import _support_bonus
from .supply import shot_supply


def _d3(face):
    _integer(face, "D3", 1)
    if face > 3:
        raise ValueError("D3 has three faces")
    return face


def _sum(faces):
    if len(faces) != 2:
        raise ValueError("Supply two D6 faces")
    return sum(d6(f) for f in faces)


def _pass(rating, faces, modifier=0):
    _integer(rating, "target", 1)
    _integer(modifier, "modifier")
    return _sum(faces) + modifier >= rating


def ability_attempt(resolve, faces, action_kind, slots, modifier=0, already_used=False,
                    extreme_ruling=None):
    """Detailed trigger on p50 versus general table introduction on p51 is caller-adjudicated."""
    costs = {"repeatable": 1, "once": 1, "double": 2}
    cost = costs[action_kind]
    _integer(slots, "slots", 0)
    if slots < cost or (_flag(already_used) and action_kind == "once"):
        return {"allowed": False}
    success = _pass(resolve, faces, modifier)
    low, high = faces == [1, 1], faces == [6, 6]
    ordinary_risk = (low and not success) or (high and success)
    risk = ordinary_risk
    if (low or high) and not ordinary_risk:
        if extreme_ruling not in (None, "detailed_trigger", "table_introduction"):
            raise ValueError("Unknown source reading")
        risk = None if extreme_ruling is None else extreme_ruling == "table_introduction"
    return {"allowed": True, "slots_remaining": slots - cost, "total": _sum(faces) + modifier,
            "success": success, "counter_allowed": success and not high, "risk_roll": risk}


def ability_maintain(active_effect, posture, chooses_first_action, resolve=None, faces=None,
                     modifier=0, disrupted=False):
    if active_effect is not None and not isinstance(active_effect, str):
        raise ValueError("Maintain at most one effect ID")
    if posture not in (None, "t.removed"):
        _posture(posture)
    if not active_effect or posture in (INCAPACITATED, None, "t.removed") or not _flag(chooses_first_action):
        return {"maintained": None, "slots_spent": 0}
    passed = _pass(resolve, faces, modifier + 3)
    return {"maintained": active_effect if passed and not _flag(disrupted) else None,
            "slots_spent": 1, "resolve_total": _sum(faces) + modifier + 3}


def ability_prepare(next_action_has_resolve_check):
    return {"next_action_resolve_bonus": int(_flag(next_action_has_resolve_check))}


def ability_react(opposing, distance, posture, counter_allowed, original_total, faces=None):
    _posture(posture)
    allowed = (_flag(opposing) and _distance(distance) <= 18 and _flag(counter_allowed)
               and posture in (UPRIGHT_FREE, SUPPRESSED))
    if not allowed or faces is None:
        return {"eligible": allowed, "cancelled": False, "risk_roll": False}
    total = _sum(faces)
    return {"eligible": True, "cancelled": faces == [6, 6] or (faces != [1, 1] and total > original_total),
            "risk_roll": faces in ([1, 1], [6, 6])}


def ability_risk(faces, beneficial=False, responding=False, previous_transformation=False, touched=()):
    total = _sum(faces)
    if total <= 3:
        _indexed(touched)
        losses = [u["id"] for u in touched if not _pass(u["resolve"], u["faces"])]
        return {"diameter": 5, "centre": "user", "lose_one_reserve": losses, "then_remove_user": True}
    if total <= 5:
        if _flag(beneficial):
            return {"normal_effect": False, "suppress_user": True, "strength": 6, "damage": 2,
                    "armour_permitted": False}
        return {"redirect_to_user": True, "ignore_range": True}
    if total <= 8:
        return {"condition": "t.unstable", "apply_on_activation": True}
    if total <= 10:
        ability = "own_choice" if _flag(responding) else "same_ability"
        return {"optional_free_attempt": ability, "risk_applies_again": True,
                "then": {"suppress_user": True, "strength": 4, "damage": 1, "armour_permitted": False}}
    if _flag(previous_transformation):
        return {"remove_user_now": True}
    return {"add_three_to": ["movement", "strength", "resistance", "attack_count"], "contact_accuracy": 2,
            "unarmed_damage": 2, "unarmed_penetration": -1, "remove_user": "following_round_final_phase"}


def ability_user_profile_status(status):
    if status not in ("retry", "bounty"):
        raise ValueError("Choose one ability-user status")
    return {"profile_status": status, "resolve_retry": status == "retry",
            "casualty_bounty_and_full_value_sale": status == "bounty"}


def ability_resolve_retry(status, initial_pass, used_this_battle, take_retry, resolve=None,
                          faces=None, modifier=0):
    allowed = status == "retry" and not _flag(initial_pass) and not _flag(used_this_battle)
    used = allowed and _flag(take_retry)
    return {"spent": used, "passed": _pass(resolve, faces, modifier) if used else initial_pass}


def ability_user_bounty(status, removed_as_casualty, d3=None):
    return {"opposing_currency": 10 * _d3(d3) if status == "bounty" and _flag(removed_as_casualty) else 0}


def ability_user_sale(status, designated_buyer, captured, hired, unit_value):
    allowed = status == "bounty" and _flag(designated_buyer) and _flag(captured)
    return {"override_sale_value": unit_value if allowed else None,
            "immediate_sale_without_rescue": allowed and _flag(hired)}


def ability_contact_profile(strength):
    return {"range": "engagement", "strength": strength + 2, "penetration": -1, "damage": 2,
            "accuracy_modifier": None, "supply_target": None, "traits": ["contact", "m.upgrade_injury_face"]}


def ability_ranged_profile(distance):
    """Read the printed profile. The action does not expressly specify the attack sequence."""
    dist = _distance(distance)
    return {"in_range": dist <= 24, "band_accuracy": 1 if dist <= 12 else 0, "strength": 4,
            "penetration": -1, "damage": 2, "supply_target": None,
            "traits": ["m.random_visible_recipient", "m.temporary_reflex_reduction", "m.upgrade_injury_face"]}


def ability_template_profile():
    """The description ties the profile to maintenance; the printed heading omits the duration tag."""
    return {"range": "taper", "strength": 2, "damage": 1, "penetration": 0, "accuracy_modifier": None,
            "supply_target": None, "traits": ["m.burn_condition_apply", "m.area_taper_place"]}


def ability_enhance_contact(strength, damage):
    return {"strength": strength + 2, "contact_damage": damage + 1}


def ability_nearby_action_cap(distance, during_following_round):
    applies = _flag(during_following_round) and _distance(distance) <= 6
    return {"maximum_actions": 1 if applies else None}


def ability_add_burning_trait(chosen, carried_contact_items):
    if chosen not in carried_contact_items:
        raise ValueError("Choose a carried contact item")
    return {"item": chosen, "gained_trait": "m.burn_condition_apply", "duration": "while_maintained"}


def ability_displace_single(enemy, visible, distance, hit, upright, d3=None, direction=None,
                            contacts=()):
    if not _flag(enemy) or not _flag(visible) or _distance(distance) > 12:
        return {"eligible": False}
    if not _flag(hit):
        return {"eligible": True, "move": 0}
    rolled = _d3(d3)
    moved, collision = rolled, False
    others = []
    for e in sorted(contacts, key=lambda r: _distance(r["at"])):
        if e["at"] > moved:
            break
        if e["kind"] not in ("terrain", "upright_unit", "prone_unit"):
            raise ValueError("Unknown contact kind")
        if e["kind"] != "terrain":
            others.append(e["id"])
        if e["kind"] != "prone_unit":
            moved, collision = e["at"], True
    return {"eligible": True, "move": moved, "direction": direction, "suppress_mover": _flag(upright),
            "mover_hit": collision, "other_units_hit_and_suppressed": others, "collision_strength": 3,
            "collision_damage": 1}


def ability_radial_push(enemy, distance, d3=None, obstruction=None, at=None, reflex=None, face=None):
    if not _flag(enemy) or _distance(distance) > 3:
        return {"eligible": False}
    rolled = _d3(d3) + 1
    if obstruction is None or _distance(at) > rolled:
        return {"move_directly_away": rolled}
    if obstruction == "wall_or_impassable":
        return {"move_directly_away": at, "suppress": True, "hit_strength": rolled}
    if obstruction == "drop":
        # Only a push beyond the edge would send the unit over it.
        if at == rolled:
            return {"move_directly_away": rolled}
        passed = d6(face) >= reflex
        return {"move_directly_away": at, "prone_at_edge": passed, "falls": not passed}
    raise ValueError("Unknown obstruction")


def ability_ignore_elevation(movement, crosses_wall_or_impassable=False, endpoint_overlap=False):
    return {"movement": movement + 3, "route_legal": not (_flag(crosses_wall_or_impassable) or
            _flag(endpoint_overlap)), "ignore_traversable_terrain_and_levels": True, "can_fall": False,
            "can_be_suppressed": False, "ordinary_sight_and_cover": True}


def ability_block_activation(enemy, distance, already_activated):
    blocked = _flag(enemy) and _distance(distance) <= 18 and not _flag(already_activated)
    return {"block_individual_and_group_until_round_end": blocked}


def ability_proximity_instability(enemy, distance_at_turn_end, before_end_phase, resolve=None, faces=None):
    required = _flag(enemy) and _distance(distance_at_turn_end) <= 3 and _flag(before_end_phase)
    return {"check_required": required, "gain_unstable": required and not _pass(resolve, faces)}


def ability_compel_shot(enemy, distance, chosen, eligible_units_on_enemy_side):
    allowed = _flag(enemy) and _distance(distance) <= 9 and chosen in eligible_units_on_enemy_side
    return {"immediate_shoot_action": allowed, "target": chosen if allowed else None}


def ability_protected_save(face, penetration=0):
    _integer(penetration, "signed penetration")
    return {"required": 4, "saved": d6(face) >= 4}


def ability_resolve_impact(enemy, distance, resolve, faces, reserve, resistance, injury_face=None):
    if not _flag(enemy) or _distance(distance) > 18:
        return {"eligible": False}
    _integer(reserve, "reserve", 0)
    passed = _pass(resolve, faces)
    remaining = reserve if passed else max(0, reserve - 1)
    result = {"eligible": True, "suppress": True, "reserve": remaining}
    if reserve == 1 and not passed:
        result["injury"] = injury_outcome(SUPPRESSED, resistance, [injury_face])
    return result


def ability_area_panic(enemies):
    _indexed(enemies)
    affected = [e for e in enemies if _distance(e["distance"]) <= 3]
    failed = [e["id"] for e in affected if not _pass(e["composure"], e["faces"], -1)]
    return {"tested": [e["id"] for e in affected], "panic_and_seek_shelter": failed}


def ability_share_ratings(other_ally, distance, check, own_rating, user_rating):
    applies = _flag(other_ally) and _distance(distance) <= 9 and check in ("panic", "resolve")
    return {"rating": user_rating if applies else own_rating}


def ability_contact_reroll(other_ally, distance, action, used_this_turn, faces, rerolls):
    allowed = (_flag(other_ally) and _distance(distance) <= 9 and action in ("contact", "charge")
               and not _flag(used_this_turn))
    values = [d6(f) for f in faces]
    seen = set()
    for r in rerolls:
        i = r["index"]
        _integer(i, "die index", 0)
        if not allowed or i in seen or i >= len(values) or values[i] != 1:
            raise ValueError("This hit roll cannot be rerolled")
        seen.add(i)
        values[i] = d6(r["face"])
    return {"eligible": allowed, "faces": values, "spent": bool(seen)}


def profile_attack_strength(fixed=None, user_strength=None, adjustment=0):
    if (fixed is None) == (user_strength is None):
        raise ValueError("Use a fixed strength or the user’s strength")
    _integer(adjustment, "strength adjustment")
    if fixed is not None:
        _integer(fixed, "fixed strength", 0)
        if adjustment:
            raise ValueError("A fixed profile uses its printed value")
        return {"strength": fixed}
    _integer(user_strength, "user strength", 0)
    return {"strength": user_strength + adjustment}


def profile_range_encoding(short_entry, long_entry, distance, engaged=False):
    """Inputs are numeric inches, null, 'engagement' or 'template'."""
    dist = _distance(distance)
    if long_entry == "template":
        return {"range_method": "m.area_taper_place", "band": None}
    if long_entry == "engagement":
        return {"range_method": "engagement", "in_range": _flag(engaged)}
    limit = _distance(long_entry)
    if short_entry == "engagement":
        short = _flag(engaged)
    else:
        short = short_entry is not None and dist <= _distance(short_entry)
    return {"range_method": "bands", "band": None if dist > limit else "short" if short else "long"}


def profile_ability_defense_bypass(damage, target_is_ability_user, save_from_ability):
    return {"save_bypassed": _flag(save_from_ability), "damage": damage * (1 + int(_flag(target_is_ability_user)))}


def profile_automatic_wound_on_hit(natural_hit_face):
    return {"automatic_wound": d6(natural_hit_face) == 6}


def profile_coating_condition(movement, final_phase=False, ignited_by_hit=False):
    """On application or while marked. Use the 2+ threshold before clearing on ignition."""
    active = not (_flag(final_phase) or _flag(ignited_by_hit))
    return {"marked": active, "movement": max(1, movement - 1) if active else movement,
            "roll_extra_charge_distance": not active, "reflex_roll_modifier": -int(active),
            "ignition_threshold": 2 if active else 4}


def profile_continue_hit_line(unsaved_wound, strength, long_limit, candidates, face=None, tie_choice=None):
    """Candidate distances use the forward ray, the previous recipient, and the original attacker."""
    _indexed(candidates)
    if not _flag(unsaved_wound) or strength <= 1:
        return {"further_attack": None}
    viable = [r for r in candidates if _flag(r["beyond_recipient"]) and _distance(r["from_ray"]) <= 1
              and _distance(r["from_attacker"]) <= _distance(long_limit)]
    if not viable:
        return {"further_attack": None}
    nearest = min(_distance(r["from_recipient"]) for r in viable)
    tied = [r["id"] for r in viable if r["from_recipient"] == nearest]
    if len(tied) > 1 and tie_choice not in tied:
        return {"adjudicate_tie": tied}
    target = tied[0] if len(tied) == 1 else tie_choice
    return {"further_attack": {"target": target, "strength": strength - 1} if d6(face) >= 3 else None}


def profile_cumbersome_use(ranged_cost_override=False, contact_limit_override=False):
    return {"shoot_slots": 1 if _flag(ranged_cost_override) else 2,
            "maximum_contact_items": 2 if _flag(contact_limit_override) else 1}


def profile_direct_condition(susceptible, resistance=None, reserve=None, posture=None, face=None,
                             injury_dice=None, panic_test=None):
    if not _flag(susceptible):
        return {"injury": None, "ordinary_strength_check": "m.impact_wound"}
    _posture(posture)
    _integer(resistance, "resistance", 1)
    roll = d6(face)
    if roll < resistance and roll != 6:
        return {"injury": None}
    if panic_test is not None:
        if injury_dice:
            raise ValueError("The panic test replaces the injury dice")
        return {"injury": None, **property_panic_instead_of_injury(**panic_test)}
    if not isinstance(injury_dice, list) or len(injury_dice) != 1:
        raise ValueError("This direct-injury effect requires one injury die")
    return {"injury": impact_direct_injury(reserve, posture, resistance, injury_dice)}


def profile_extended_contact(during_user_activation, distance, long_limit, base_contact,
                             responder_long_limit=None):
    dist = _distance(distance)
    ordinary = _flag(base_contact)
    extended = _flag(during_user_activation) and dist <= _distance(long_limit)
    reply = ordinary or (extended and responder_long_limit is not None and dist <= _distance(responder_long_limit))
    return {"can_engage": ordinary or extended, "responder_can_reach": reply}


def profile_forced_suppression(posture, hit, natural_wound_face=None):
    _posture(posture)
    return {"suppress": _flag(hit) and posture == UPRIGHT_FREE,
            "no_save": hit and natural_wound_face is not None and d6(natural_wound_face) == 6}


def profile_overheat_supply_alert(alert, face=None):
    return {"make_supply_check": _flag(alert), "remove_attacker": alert and d6(face) <= 3,
            "resolve_attack": True}


def profile_posthit_minor_injury(hit_count, face=None):
    """One check per recipient after resolving its attack hits; the source leaves multiplicity open."""
    _integer(hit_count, "hit count", 0)
    return {"minor_injury": hit_count > 0 and d6(face) >= 4}


def profile_powered_contact_hit(damage, qualifying_hit_result, deflector_has_power):
    """Supply the hit result used by the table; the text does not specify a natural face."""
    special = qualifying_hit_result == 6
    return {"powered_deflection_eligible": _flag(deflector_has_power), "no_save": special,
            "damage": damage + int(special)}


def profile_random_wound_count(face):
    return {"wound_checks": d6(face)}


def profile_shield_disruption(field_target=None, faces=None):
    if field_target is None:
        return {"directional_shield_applies": False, "field_saved": None}
    if len(faces) != 2:
        raise ValueError("Supply two field dice")
    return {"directional_shield_applies": False, "field_saved": min(d6(f) for f in faces) >= field_target}


def profile_sight_blocking_cloud(phase, distance_from_centre=None, sight_override=False, face=None):
    if phase == "impact":
        return {"radius_3d": 2.5, "wounds": 0, "suppresses": False}
    if phase == "final":
        return {"remove_marker": d6(face) <= 4}
    if phase != "trace":
        raise ValueError("Unknown cloud procedure")
    # Minimum distance from the centre to the observed three-dimensional sight segment.
    return {"blocks_sight_and_attacks": _distance(distance_from_centre) <= 2.5 and not _flag(sight_override),
            "blocks_movement": False}


def profile_single_contact_attack(contact, band_accuracy):
    return {"maximum_attacks_from_this_item": 1 if _flag(contact) else None,
            "accuracy_modifier": 0 if contact else band_accuracy}


def profile_single_use(variable_hits=False, face=None):
    return {"unusable_for_battle": True, **shot_supply(True, face, single_use=True, variable_hits=variable_hits)}


def profile_six_wound_penetration(penetration, natural_wound_face):
    return {"penetration": penetration * (2 if d6(natural_wound_face) == 6 else 1)}


def profile_zero_reserve_casualty(reserve_before, reserve_after, generated_injury_dice, band, short_only):
    _integer(generated_injury_dice, "injury dice", 0)
    convert = reserve_before > 0 and reserve_after == 0 and (not _flag(short_only) or band == "short")
    return {"automatic_removal_faces": generated_injury_dice if convert else 0,
            "injury_dice_to_roll": 0 if convert else generated_injury_dice}


def property_auxiliary_item(number_carried, paired_with, attack_mode):
    _integer(number_carried, "number carried", 0)
    if attack_mode not in ("ranged", "contact"):
        raise ValueError("Unknown attack mode")
    eligible = 0 < number_carried <= 10 and paired_with in ("contact", "sidearm")
    return {"inventory_legal": number_carried <= 10, "ordinary_weapon_slots": 0,
            "extra_attack": attack_mode if eligible else None}


def property_contact_scenery_throw(scenery_target, thrown_item, choose):
    applies = _flag(scenery_target) and _flag(thrown_item) and _flag(choose)
    return {"override": {"attacks": 1, "automatic_hit": True} if applies else None}


def property_delayed_area(visible, marked_direction=None, faces=None, direction=None, left_board=False,
                          covered_at_final_phase=()):
    if _flag(visible):
        return {"use_ordinary_attack": True}
    distance = 0 if _flag(marked_direction) else _sum(faces)
    return {"diameter": 3, "range_or_obstruction_restricts_placement": False, "move": distance,
            "direction": direction if distance else None, "ended_off_board": _flag(left_board),
            "hits_at_start_of_final_phase": [] if left_board else list(covered_at_final_phase)}


def property_deliver_consumable(enemy, mode, equipped_consumables, selected=None, alternate_traits=(),
                                resistance=None, face=None):
    if not _flag(enemy):
        return {"allowed": False}
    if mode in ("direct_injury", "gas"):
        return {"allowed": mode in alternate_traits, "alternative": mode}
    if mode != "consumable" or selected not in equipped_consumables:
        return {"allowed": False}
    roll = d6(face)
    return {"allowed": True, "doses_spent": 0, "apply_to_target": selected if roll == 6 or roll >= resistance else None}


def property_entangle_response(natural_hit_face):
    return {"deflection_permitted": False, "reaction_modifier": -2 if d6(natural_hit_face) == 6 else 0}


def property_frontal_protection(has_facing, origin_in_arc, contact, armour_target):
    """Test the origin before suppression. For circular attacks the origin is the marker centre."""
    protected = _flag(has_facing) and _flag(origin_in_arc)
    if not protected:
        return {"armour_target": armour_target}
    initial = 7 if armour_target is None else armour_target
    return {"armour_target": max(2, initial - 2) if _flag(contact) else initial - 1}


def property_panic_instead_of_injury(composure, faces=None, neighbours=(), immune=False):
    failed = not _flag(immune) and not _pass(composure, faces, _support_bonus(neighbours) - 2)
    return {"injury_dice": 0, "panic_and_seek_shelter": failed}


def property_pull_after_hit(hit, removed, last_hit, choose, strength, face=None, d3=None,
                            terrain_at=None, other_units=()):
    """Per-observed path, measure all contacts forward from the recipient's initial position."""
    if not (_flag(hit) and not _flag(removed) and _flag(last_hit) and _flag(choose)):
        return {"move": 0, "companions": []}
    if d6(face) < strength:
        return {"move": 0, "companions": []}
    rolled = _d3(d3)
    move = rolled if terrain_at is None else min(rolled, _distance(terrain_at))
    _indexed(other_units)
    companions = [{"id": r["id"], "move": move - r["at"]} for r in other_units
                  if _distance(r["at"]) < move]
    return {"move": move, "companions": companions}


def property_strength_area(strength, face, inches_traversed):
    """The source replaces the wound roll but only specifies the strength-check outcome."""
    roll = d6(face)
    return {"recipient_passed_strength_check": roll != 6 and roll <= strength,
            "movement_spent": 2 * _distance(inches_traversed), "remove_in_final_phase": True}


def property_unstable_on_hit(resolve, faces):
    return {"gain_unstable": not _pass(resolve, faces)}


RULES = {"m." + fn.__name__: fn for fn in (
    ability_attempt, ability_maintain, ability_prepare, ability_react, ability_risk, ability_user_profile_status,
    ability_resolve_retry, ability_user_bounty, ability_user_sale, ability_contact_profile, ability_ranged_profile,
    ability_template_profile, ability_enhance_contact, ability_nearby_action_cap, ability_add_burning_trait,
    ability_displace_single, ability_radial_push, ability_ignore_elevation, ability_block_activation,
    ability_proximity_instability, ability_compel_shot, ability_protected_save, ability_resolve_impact,
    ability_area_panic, ability_share_ratings, ability_contact_reroll, profile_attack_strength,
    profile_range_encoding, profile_ability_defense_bypass, profile_automatic_wound_on_hit, profile_coating_condition,
    profile_continue_hit_line, profile_cumbersome_use, profile_direct_condition, profile_extended_contact,
    profile_forced_suppression, profile_overheat_supply_alert, profile_paired_contact_rating,
    profile_posthit_minor_injury, profile_powered_contact_hit, profile_random_wound_count, profile_shield_disruption,
    profile_sight_blocking_cloud, profile_single_contact_attack, profile_single_use, profile_six_wound_penetration,
    profile_zero_reserve_casualty, property_auxiliary_item, property_contact_scenery_throw, property_delayed_area,
    property_deliver_consumable, property_entangle_response, property_frontal_protection,
    property_panic_instead_of_injury, property_pull_after_hit, property_strength_area, property_unstable_on_hit,
)}
