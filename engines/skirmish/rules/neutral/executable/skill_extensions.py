"""Skills from the standard and roster-specific tables on pages 90–95."""
from .activation import _ids
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import characteristic
from .impact import INCAPACITATED, SUPPRESSED, UPRIGHT_ENGAGED, UPRIGHT_FREE, recovery_roll
from .lasting import persistent_table
from .n008x import finish_injured
from .n408 import reaction_item
from .rounds import d6
from .scenarios import _d3
from .skill_data import groups


def draw_outcomes(*, group, face, scarcity=False):
    if group in ("patrol", "momentum") or group not in groups():
        raise ValueError("choose one of the eight standard table groups")
    slot = groups()[group][d6(face) - 1]
    refs = slot.get("scarcity_replaces_refs", slot["refs"]) if _flag(scarcity) else slot["refs"]
    return {"skill": slot["id"], "effects": list(refs)}


def choose_finisher_injury(*, pairs, selected, caused_by_attack_action, experience_die=None):
    """Supply one pair for the normal option or two pairs for the skill."""
    if len(pairs) not in (1, 2) or type(selected) is not int or not 0 <= selected < len(pairs):
        raise ValueError("supply one or two D66 pairs and a valid selection")
    if any(len(pair) != 2 for pair in pairs):
        raise ValueError("a D66 result requires two ordered dice")
    results = [10*d6(tens) + d6(ones) for tens, ones in pairs]
    return {"results": results, "selected": results[selected],
            "applied": persistent_table(results[selected], caused_by_attack_action, experience_die)}


def contact_deflect(*, ordinary_allowance, successful_hits, selected, ineligible_hits=None,
                    previously_rerolled=None):
    """Supply item-specific exclusions, e.g. a protected attack without a matching item."""
    hits, choices = _ids(successful_hits), _ids(selected)
    blocked = set(_ids(ineligible_hits or [])) | set(_ids(previously_rerolled or []))
    eligible = [hit for hit in hits if hit not in blocked]
    limit = _count(ordinary_allowance) + 1
    valid = len(choices) <= limit and set(choices) <= set(eligible)
    return {"legal": valid, "limit": limit, "eligible": eligible, "reroll": choices.copy() if valid else []}


def contact_evade_hit(*, hit, attack_is_contact, attempted_this_combat, attempted_this_round,
                      elect=True, interval=None, reflex=None, die=None):
    if interval not in (None, "round", "combat"):
        raise ValueError("unknown allowance reset interval")
    if not (_flag(hit) and _flag(attack_is_contact) and _flag(elect)) or _flag(attempted_this_combat):
        return {"attempted": False, "hit": hit}
    if _flag(attempted_this_round):
        if interval is None:
            return {"request": "choose_reset_interval"}
        if interval == "round":
            return {"attempted": False, "hit": True}
    passed = characteristic("t.reflex", reflex, [die])["passed"]
    return {"attempted": True, "hit": not passed, "allowance_used": True}


def contact_impact(*, posture, engaged_enemy, actor_strength, target_resistance, faces):
    if posture != UPRIGHT_ENGAGED or not _flag(engaged_enemy):
        return {"legal": False}
    if len(faces) != 2:
        raise ValueError("supply two independent dice")
    succeeds = max(d6(face) for face in faces) >= _count(target_resistance)
    return {"legal": True, "recipient": "target" if succeeds else "actor",
            "strength": _count(actor_strength) + 2*int(succeeds), "damage": 2 if succeeds else 1}


def contact_nominated_die(*, selected, sidearm_dice, hit_dice, strengths, damages):
    if len(strengths) != len(damages):
        raise ValueError("supply ratings for every attack die")
    legal = selected is None or (type(selected) is int and 0 <= selected < len(strengths) and selected not in sidearm_dice)
    if not legal:
        return {"legal": False}
    strength, damage = strengths.copy(), damages.copy()
    if selected is not None and selected in hit_dice:
        strength[selected] += 1
        damage[selected] += 1
    return {"legal": True, "strengths": strength, "damages": damage}


def contact_relocate(*, actor_posture, target_posture, enemy, engaged_with_actor, gap,
                     reflex, die, distance_d3=None, direction=None):
    legal = actor_posture == UPRIGHT_ENGAGED and _flag(enemy) and (
        (_flag(engaged_with_actor) and _distance(gap) == 0) or
        (target_posture == INCAPACITATED and _distance(gap) <= 1))
    if not legal:
        return {"legal": False}
    if characteristic("t.reflex", reflex, [die])["passed"]:
        return {"legal": True, "displaced": False, "posture": target_posture}
    if direction is None:
        return {"request": "direction"}
    return {"legal": True, "displaced": True, "distance": _d3(distance_d3), "direction": direction,
            "posture_after_move": SUPPRESSED if target_posture in (UPRIGHT_FREE, UPRIGHT_ENGAGED) else target_posture,
            "collision_rule": "m.skill_relocation_collision"}


def relocation_collision(*, obstacle, prone_suppression_reading=None):
    if obstacle not in ("none","terrain",UPRIGHT_FREE,UPRIGHT_ENGAGED,SUPPRESSED,INCAPACITATED):
        raise ValueError("unknown collision object")
    unit = obstacle not in ("none","terrain")
    stop = obstacle in ("terrain",UPRIGHT_FREE,UPRIGHT_ENGAGED)
    hit = {"strength": 3, "damage": 1}
    result = {"stop": stop, "hit_moving_unit": hit.copy() if stop else None,
              "hit_struck_unit": hit.copy() if unit else None, "struck_posture": SUPPRESSED if unit else None}
    if obstacle == INCAPACITATED:
        if prone_suppression_reading not in (None,"retain_incapacitation","apply_suppression"):
            raise ValueError("unknown posture reading")
        if prone_suppression_reading is None:
            result.update(struck_posture=None, unresolved="incapacitation_and_suppression")
        elif prone_suppression_reading == "retain_incapacitation":
            result["struck_posture"] = INCAPACITATED
    return result


def contact_strip_items(*, contact_property, already_has_property, hit, natural_face):
    face = d6(natural_face)
    threshold = 5 if _flag(already_has_property) else 6
    # The printed trigger uses the final natural hit roll, even when modifiers make it miss.
    _flag(hit)
    applies = _flag(contact_property) and reaction_item(
        natural_hit_die=face, matching_skill=already_has_property
    )["unarmed_reactions_for_this_combat"]
    return {"grants_property": contact_property, "natural_threshold": threshold if contact_property else None,
            "unarmed_reactions_this_combat": applies, "items_removed": 0}


def custody_escape_bonus(*, captured, has_item, attempt, add_bonus=False, face=None):
    if not (_flag(captured) and _flag(has_item) and _flag(attempt)):
        return {"attempted": False, "captured": captured, "item_retained": has_item}
    total = d6(face) + int(_flag(add_bonus))
    if total == 7:
        return {"attempted": True, "total": 7, "unresolved": "no_seventh_table_result"}
    return {"attempted": True, "total": total, "captured": total <= 2, "item_retained": total <= 2,
            "persistent_injury_rolls": int(total in (3,4))}


def _interrupt(eligible, ready, spend_ready, used, target_after_shot, target_before_shot):
    if not eligible:
        return {"interrupt": False, "ready": ready, "used": used}
    end = target_after_shot in (None, "removed", "t.removed") or (
        target_after_shot in (SUPPRESSED, INCAPACITATED) and target_before_shot != target_after_shot
    )
    return {"interrupt": True, "ready": False if spend_ready else ready, "used": True,
            "shot_target": "declarer", "target_activation_ends": end}


def interrupt_charge_shot(*, posture, visible_enemy, charge_declared, used_this_round,
                          ready, elect, target_after_shot, target_before_shot=UPRIGHT_FREE):
    eligible = (posture == UPRIGHT_FREE and visible_enemy and charge_declared and not used_this_round and elect)
    return _interrupt(eligible, ready, False, used_this_round, target_after_shot, target_before_shot)


def interrupt_visible_action(*, posture, visible_enemy, action_declared, ready, elect, target_after_shot, target_before_shot=UPRIGHT_FREE):
    eligible = posture == UPRIGHT_FREE and visible_enemy and action_declared and ready and elect
    return _interrupt(eligible, ready, True, False, target_after_shot, target_before_shot)


def mobile_shot(*, posture, action_slots, movement, distance_moved, unwieldy, ranged):
    limit = 2 * _distance(movement)
    legal = (posture == UPRIGHT_FREE and _count(action_slots) >= 2 and _distance(distance_moved) <= limit
             and not _flag(unwieldy) and _flag(ranged))
    return {"legal": legal, "movement_limit": limit, "slots_spent": 2 if legal else 0,
            "hit_modifier": -1 if legal else None}


def prepare_recovery(*, die, minor_injuries, resistance, recovery_faces, selected_index,
                     assisted=False, existing_extra_dice=0):
    activated = d6(die) >= 4
    count = _count(minor_injuries)
    removed = int(activated and count > 0)
    extra = int(activated and count == 0)
    check = recovery_roll(_count(resistance)+removed, recovery_faces, selected_index, assisted,
                          _count(existing_extra_dice)+extra)
    return {"prior_minor_injuries_removed": removed, "skill_extra_dice": extra, "recovery": check}


def react_after_charge_move(*, enemy_finished_charge_move, gap, posture, ready, elect,
                            towards_enemy, engaged_charger_at_end, elect_followup):
    eligible = (enemy_finished_charge_move and _distance(gap)<=6 and posture == UPRIGHT_FREE and ready and elect)
    if not eligible:
        return {"react": False, "ready": ready}
    if not towards_enemy:
        return {"react": False, "ready": ready, "reason": "charge_must_approach_declarer"}
    return {"react": True, "ready": False, "before_enemy_attacks": True,
            "charge_rule": "m.charge_in", "followup_attack": bool(engaged_charger_at_end and elect_followup)}


def rear_strength(*, contact_property, outside_target_arc, already_has_property, strength,
                  extended_item_ranged=False, use_compilation_ruling=False):
    eligible = contact_property and outside_target_arc and not (extended_item_ranged and use_compilation_ruling)
    bonus = (2 if already_has_property else 1) if eligible else 0
    return {"bonus": bonus, "strength": _count(strength)+bonus}


def record_restraint(*, engaged, enemy_incapacitated, target_gap, target_in_forward_arc,
                     target, restrained_before):
    prior = _ids(restrained_before).copy()
    eligible = finish_injured(engaged=engaged, enemy_incapacitated=enemy_incapacitated,
                              target_gap=target_gap, target_in_forward_arc=target_in_forward_arc)["remove_target"]
    if eligible and target not in prior:
        prior.append(target)
    return {"legal": eligible, "restrained": prior, "wrapup_capture_modifier":len(prior),
            "immediate_removal":False}


def reduce_injury_pool(*, ordinary_dice, attack_damage=None, faces=None, keep_index=None):
    n = _count(ordinary_dice)
    choose = n > 0 and attack_damage == 1
    size = 2 if choose else max(0,n-1)
    if faces is None:
        return {"roll_count": size, "retain": 1 if choose else size}
    if len(faces) != size:
        raise ValueError("wrong injury pool size")
    validated = [d6(face) for face in faces]
    if choose and (type(keep_index) is not int or keep_index not in (0, 1)):
        raise ValueError("choose one of the two dice to retain")
    return {"roll_count": size, "retained_faces": [validated[keep_index]] if choose else validated}


def reply_to_misses(*, reaction_eligible, ordinary_dice, attacker_hits, assignments,
                    reacting_unit, multi_target_reading=None):
    if len(attacker_hits) != len(assignments):
        raise ValueError("supply the final hit status and target for every attack die")
    if multi_target_reading not in (None,"all","against_reactor"):
        raise ValueError("unknown multi-target reading")
    missed = [a for hit,a in zip(attacker_hits,assignments) if not _flag(hit)]
    if not reaction_eligible:
        return {"reaction_dice":0,"bonus":0}
    local = missed.count(reacting_unit)
    if len(missed) != local and multi_target_reading is None:
        return {"unresolved":"which_targets_count","all_bonus":len(missed),"against_reactor_bonus":local}
    bonus = local if multi_target_reading == "against_reactor" else len(missed)
    return {"reaction_dice":_count(ordinary_dice)+bonus,"bonus":bonus}


def retreat_reflex(*, reflex, die, other_modifier=0):
    face = d6(die)
    test = characteristic("t.reflex",reflex,[face],roll_modifier=2+other_modifier)
    return {"total":test["total"],"passed":face!=1 and test["passed"],"opposing_modifier":0}


RULES = {"m.skill_"+fn.__name__:fn for fn in (
    draw_outcomes, choose_finisher_injury, contact_deflect, contact_evade_hit, contact_impact,
    contact_nominated_die, contact_relocate, relocation_collision, contact_strip_items,
    custody_escape_bonus, interrupt_charge_shot, interrupt_visible_action, mobile_shot,
    prepare_recovery, react_after_charge_move, rear_strength, record_restraint, reduce_injury_pool,
    reply_to_misses, retreat_reflex)}
