"""Tabletop combat decisions. Distances are inches; physical observations come from play.

Contact dice use distinct item IDs. Area recipients and tied observations use the
participant's supplied order. Sequence procedures return ordered instructions for
the caller to execute with the listed rule handlers and current board state.
"""
from math import isfinite
from .activation import shot_action_kind
from .impact import (
    UPRIGHT_FREE, UPRIGHT_ENGAGED, SUPPRESSED, INCAPACITATED, _posture,
    _integer, _check_flags, impact_save, impact_wound, impact_damage, shot_pin,
)
from .rounds import d6
from .panic import PANIC_REACTION_MODIFIER
from .n008x import finish_injured, post_finish_move
from .supply import shot_supply
from .tables import RULES as SKILL_TABLES

COVER = {"open": 0, "partial": 1, "full": 2}


def _distance(n):
    if type(n) not in (int, float) or not isfinite(n) or n < 0:
        raise ValueError("Distances must be nonnegative finite numbers")
    return n


def _fraction(n):
    if _distance(n) > 1:
        raise ValueError("Expected a fraction from zero to one")
    return n


def _cover(grade):
    if grade not in COVER:
        raise ValueError("Unknown cover grade")
    return COVER[grade]


def _indexed(rows):
    units = {r["id"]: r for r in rows}
    if len(units) != len(rows) or any(not isinstance(k, str) or not k for k in units):
        raise ValueError("Provide distinct, nonempty identifiers")
    return units


def shot_cover(obscured_fraction, disputed=False):
    """Observe the substantive model after disregarding its projections and adjacent allies."""
    _check_flags(disputed=disputed)
    if disputed:
        return {"request": "roll_off"}
    fraction = _fraction(obscured_fraction)
    grade = "open" if fraction == 0 else "partial" if fraction < 0.5 else "full"
    return {"cover": grade}


def shot_cover_tile(reachable_fraction):
    """Measure the target base after ignoring touching allies and obstacles within one inch."""
    fraction = _fraction(reachable_fraction)
    grade = "open" if fraction == 1 else "partial" if fraction >= 0.5 else "full"
    return {"cover": grade}


def shot_sight(substantive_part_visible, in_forward_arc, observer_posture=UPRIGHT_FREE,
               granted_arc=False, disputed=False):
    """Supply sight after solid obstructions, normally ignoring prone pieces as blockers."""
    _posture(observer_posture)
    _check_flags(visible=substantive_part_visible, in_arc=in_forward_arc, override=granted_arc,
                 disputed=disputed)
    if disputed:
        return {"request": "roll_off"}
    has_arc = observer_posture in (UPRIGHT_FREE, UPRIGHT_ENGAGED) or granted_arc
    return {"sight": substantive_part_visible,
            "in_shooting_arc_and_sight": substantive_part_visible and has_arc and in_forward_arc}


def shot_sight_tile(clear_segment_to_base):
    """A clear segment from base centre to the other base need only clear walls and closed doors."""
    _check_flags(clear=clear_segment_to_base)
    return {"sight": clear_segment_to_base}


def shot_hidden(posture, cover):
    _posture(posture)
    return {"hidden_from_direct_shot": _cover(cover) > 0 and posture in (SUPPRESSED, INCAPACITATED)}


def shot_priority(candidates, nominee, composure=None, faces=None, has_priority_skill=False):
    """Supply only eligible opponents, effective hit difficulties and observed distances.

    Equal nearest targets are interchangeable. Walk the nearer distance groups in
    ascending order; a non-exempt opponent there requires a composure check.
    On failure, return possible nearest fallback IDs for the participant to select.
    """
    indexed = _indexed(candidates)
    target = indexed[nominee]
    for c in candidates:
        _distance(c["distance"])
        _posture(c["posture"])
        _integer(c["hit_difficulty"], "effective hit difficulty")
    skill = SKILL_TABLES["m.skill_ignore_target_priority"](has_skill=has_priority_skill, eligible_target=True)
    nearest = min(c["distance"] for c in candidates)
    required = not skill["applies"] and any(
        c["distance"] < target["distance"] and c["posture"] != INCAPACITATED and
        c["hit_difficulty"] <= target["hit_difficulty"] for c in candidates)
    if required and faces is None:
        return {"request": "composure_check"}
    if required:
        _integer(composure, "composure", 1)
        if len(faces) != 2:
            raise ValueError("A composure check requires two D6")
        passed = sum(d6(face) for face in faces) >= composure
    else:
        if faces is not None:
            raise ValueError("No priority check is required")
        passed = True
    choices = [nominee] if passed else [c["id"] for c in candidates if c["distance"] == nearest]
    return {"check_required": required, "target_choices": choices}


def shot_aim(posture, slots, already_aimed=False):
    """Attempt a new aim action. Return the modifier granted by this attempt."""
    _posture(posture)
    _integer(slots, "action slots", 0)
    _check_flags(already_aimed=already_aimed)
    allowed = posture == UPRIGHT_FREE and slots > 0 and not already_aimed
    return {"allowed": allowed, "slots_remaining": slots - int(allowed),
            "next_shoot_action_modifier_this_activation": int(allowed)}


def shot_declare(posture, slots, used_shoot, item, profile, target, carried_usable_profiles,
                 eligible_targets, measured_or_rolled=False, shoot_slots=None, shoot_action_class=None):
    """Supply the firing cost or action class after profile, equipment and skill adjustments."""
    _posture(posture)
    _integer(slots, "action slots", 0)
    kind = shot_action_kind(shoot_action_class) if shoot_action_class is not None else None
    class_cost = 2 if kind == "double" else 1
    if shoot_slots is None:
        shoot_slots = class_cost
    _integer(shoot_slots, "firing cost", 1)
    if shoot_slots > 2 or (kind is not None and shoot_slots != class_cost):
        raise ValueError("A direct shot costs one or two action slots")
    _check_flags(used_shoot=used_shoot, measured_or_rolled=measured_or_rolled)
    allowed = (posture == UPRIGHT_FREE and slots >= shoot_slots and (not used_shoot or kind == "repeat")
               and profile in carried_usable_profiles.get(item, []) and target in eligible_targets)
    return {"allowed": allowed, "slots_remaining": slots - (shoot_slots if allowed else 0),
            "declaration": [item, profile, target] if allowed else None,
            "choice_binding": allowed and measured_or_rolled}


def shot_pair(first, second, usable_sidearms, target, second_target=None, has_paired_skill=False,
              eligible_targets=None):
    """Resolve the pairing modifier and assignments before resolving either attack."""
    valid_pair = first != second and {first, second} <= set(usable_sidearms)
    skill = SKILL_TABLES["m.skill_paired_sidearms"](has_skill=has_paired_skill, paired_sidearms=valid_pair)
    other = target if second_target is None else second_target
    if (not valid_pair or (target != other and not skill.get("different_targets_permitted"))
            or (eligible_targets is not None and not {target, other} <= set(eligible_targets))):
        return {"allowed": False, "attacks": []}
    return {"allowed": True, "attacks": [{"item": item, "target": recipient,
                                          "hit_modifier": skill.get("pair_modifier", -1)}
                                         for item, recipient in ((first, target), (second, other))]}


def shot_stray(candidates, potential_hits, dice):
    """Resolve a missed shot. Give one die per attempted recipient in resolution order."""
    _integer(potential_hits, "potential hits", 0)
    _indexed(candidates)
    for row in candidates:
        _check_flags(engages_target=row["engages_target"])
        _distance(row["distance_to_segment"])
        _distance(row["distance_to_attacker"])
    risk = sorted((c for c in candidates if c["engages_target"] or c["distance_to_segment"] <= 1),
                  key=lambda c: c["distance_to_attacker"])
    recipients = []
    used = 0
    for _ in range(potential_hits):
        recipient = None
        for c in risk:
            if used >= len(dice):
                raise ValueError("Missing stray-hit die")
            face = d6(dice[used])
            used += 1
            if face <= 3:
                recipient = c["id"]
                break
        recipients.append(recipient)
    if used != len(dice):
        raise ValueError("Extra stray-hit dice")
    return {"recipients": recipients, "dice_used": used}


def area_circle_declare(visible_point, distance, long_limit, diameter, optional_point_ruling=False):
    _check_flags(visible=visible_point, optional=optional_point_ruling)
    for n in (distance, long_limit, diameter):
        _distance(n)
    if not diameter:
        raise ValueError("A marker needs a positive diameter")
    if not visible_point:
        return {"allowed": False}
    return {"allowed": True, "diameter": diameter, "centre_distance": min(distance, long_limit),
            "pull_back_toward_attacker": max(0, distance - long_limit),
            "waive_priority_and_cover_hit_penalty": optional_point_ruling}


def area_circle_scatter(hit, marked_direction=None, distance_die=None, arrow=None, barrier_distance=None,
                        misfire=False):
    """The cache event can supply misfire on a marked scatter for a thrown item (p313)."""
    _check_flags(hit=hit, misfire=misfire)
    if hit:
        return {"result": "stay"}
    _check_flags(marked_direction=marked_direction)
    distance = d6(distance_die)
    if marked_direction and (distance == 1 or misfire):
        return {"result": "m.area_circle_misfire"}
    if not isinstance(arrow, str) or not arrow:
        raise ValueError("Supply the scatter direction, including the arrow on a marked face")
    if barrier_distance is not None:
        distance = min(distance, _distance(barrier_distance))
    return {"result": "displace", "arrow": arrow, "distance": distance}


def area_circle_misfire(face):
    return {"result": "resolve_at_attacker" if d6(face) == 1 else "remove_marker_and_end"}


def area_recipients(shape, observed_bases):
    """Observations are in the attacker's resolution order and include both sides."""
    if shape not in ("circle", "taper"):
        raise ValueError("Unknown area shape")
    _indexed(observed_bases)
    hit = []
    for b in observed_bases:
        _check_flags(overlapped=b["overlapped"], screened=b["screened_from_origin"])
        if b["overlapped"] and not b["screened_from_origin"]:
            hit.append(b["id"])
    return {"origin": "centre" if shape == "circle" else "attacker", "recipients": hit,
            "per_recipient": ["m.shot_pin", "m.impact_wound", "m.impact_save", "m.impact_damage"]}


def area_taper_place(narrow_end_touches, wholly_in_arc, observed_bases):
    _check_flags(touches=narrow_end_touches, in_arc=wholly_in_arc)
    if not (narrow_end_touches and wholly_in_arc):
        return {"allowed": False}
    return {"allowed": True, **area_recipients("taper", observed_bases)}


def area_cover_save(cover, armour_target=None, penetration=0, die=None, field=False, forbidden=False):
    """For fields, route to the field procedure without an area-cover bonus."""
    _check_flags(field=field, forbidden=forbidden)
    grade = _cover(cover)
    bonus = 0 if field else grade
    if field and not forbidden:
        return {"cover_bonus": 0, "resolve": "m.field_select"}
    return {"cover_bonus": bonus, **impact_save(armour_target, penetration, bonus, forbidden, die)}


def area_defense_buff(same_side, distance, has_save, field=False):
    _distance(distance)
    _check_flags(same_side=same_side, has_save=has_save, field=field)
    applies = same_side and distance <= 3 and not field
    return {"save_bonus": int(applies and has_save), "granted_save": 6 if applies and not has_save else None,
            "expires": "current_round_end_phase" if applies else None}


def contact_select(items, turned, strength, has_grip_skill=False, unarmed_reactions_this_combat=False):
    """Select carried items, applying any unarmed-only restriction for this reaction."""
    _integer(strength, "strength", 1)
    _check_flags(turned=turned, has_grip_skill=has_grip_skill,
                 unarmed_reactions_this_combat=unarmed_reactions_this_combat)
    _indexed(items)
    for i in items:
        _check_flags(contact=i["contact"], sidearm=i["sidearm"], cumbersome=i["cumbersome"])
    if unarmed_reactions_this_combat:
        items = []
    cumbersome = any(i["cumbersome"] for i in items)
    grip = SKILL_TABLES["m.skill_heavy_grip"](has_skill=has_grip_skill, cumbersome=cumbersome,
                                              use_single_hand=len(items) == 2)
    allowed = (len(items) <= 2 and all(i["contact"] or i["sidearm"] for i in items)
               and (len(items) <= 1 or not cumbersome or grip["applies"]))
    if not allowed:
        return {"allowed": False}
    return {"allowed": True, "items": [i["id"] for i in items], "facing_modifier": -int(turned),
            "unarmed_profile": {"strength": strength, "penetration": 0, "damage": 1}}


def profile_paired_contact_rating(attack_rating, charging):
    _integer(attack_rating, "attack rating", 0)
    _check_flags(charging=charging)
    base = 2 * attack_rating if charging else attack_rating
    return {"effective_attack_rating": base, "dual_item_bonus": 1, "total_dice": base + 1 + int(charging)}


def contact_dice(attack_rating, items, charging=False, odd_item=None, eligible_targets=None, assignments=None,
                 sidearm_supply=None, has_charge_die_skill=False, skilled_reaction=None):
    """Allocate dice, optionally checking the target selected for each die.

    Eligible targets must be engaged enemies in arc. Assignments map each item
    with dice to its list of targets, one ID per die, before any roll. When
    supplied, sidearm_supply maps each used sidearm to its shot_supply inputs.
    For the reply-to-misses skill, provide the reaction eligibility, opposing
    final hit outcomes, their recipients and the reacting unit in skilled_reaction.
    """
    _integer(attack_rating, "attack rating", 0)
    _check_flags(charging=charging)
    _indexed(items)
    if len(items) > 2 or any(i["id"] == "unarmed" for i in items):
        raise ValueError("Use up to two distinct selected item IDs")
    for i in items:
        _check_flags(sidearm=i["sidearm"], paired=i.get("paired", False))
    if any(i.get("paired", False) for i in items):
        total = profile_paired_contact_rating(attack_rating, charging)["total_dice"]
    else:
        total = attack_rating + int(charging) + int(len(items) == 2)
    skill = SKILL_TABLES["m.skill_charge_extra_die"](has_skill=has_charge_die_skill, charge_followup=charging)
    total += skill.get("extra_attack_dice", 0)
    if skilled_reaction is not None:
        from .skill_extensions import reply_to_misses
        if charging:
            raise ValueError("A reaction cannot also be a charge attack")
        reaction = reply_to_misses(ordinary_dice=total, **skilled_reaction)
        if "unresolved" in reaction:
            return reaction
        total = reaction["reaction_dice"]
        if not skilled_reaction["reaction_eligible"]:
            return {"total": 0, "allocation": {}}
    if not items:
        if sidearm_supply:
            raise ValueError("Unarmed attacks cannot consume sidearm supply")
        return _target_allocation(total, {"unarmed": total}, eligible_targets, assignments)
    if len(items) == 2 and total % 2 and odd_item not in [i["id"] for i in items]:
        return {"total": total, "request": "choose_item_for_odd_die"}
    allocation = {}
    extras = 0
    for i in items:
        assigned = total if len(items) == 1 else total // 2 + int(total % 2 and odd_item == i["id"])
        if i["sidearm"] and assigned > 1:
            extras += assigned - 1
            assigned = 1
        allocation[i["id"]] = assigned
    if extras:
        contact_item = next((i["id"] for i in items if not i["sidearm"]), "unarmed")
        allocation[contact_item] = allocation.get(contact_item, 0) + extras
    result = _target_allocation(total, allocation, eligible_targets, assignments)
    used = [i["id"] for i in items if i["sidearm"] and allocation[i["id"]]]
    if used:
        result["apply_shot_supply_to"] = used
    if sidearm_supply is not None:
        if set(sidearm_supply) != set(used):
            raise ValueError("Supply one profile observation for each used sidearm")
        result["supply_by_item"] = {key: shot_supply(**sidearm_supply[key]) for key in used}
    return result


def _target_allocation(total, allocation, eligible, assignments):
    result = {"total": total, "allocation": allocation}
    if assignments is None:
        return result
    if eligible is None or set(assignments) != {item for item, n in allocation.items() if n}:
        raise ValueError("Supply targets for every allocated item")
    for item, targets in assignments.items():
        if len(targets) != allocation[item] or not set(targets) <= set(eligible):
            raise ValueError("Assign each die to one engaged enemy in arc")
    result["targets_by_item"] = {i: list(targets) for i, targets in assignments.items()}
    return result


def contact_hit(accuracy, dice, claimed_assists, interference, turned=False, other_modifier=0,
                required_natural_reaction_hit=None, attacker_has_crowd_skill=False):
    """One distinct item/target group. Supply claimed helpers and enemies other than target.

    Each number counts engagements with the opposing side in addition to the
    required one (helper with target or interfering enemy with attacker).
    A helper record may specify additional_engagements and has_crowd_skill.
    """
    _integer(accuracy, "contact accuracy", 1)
    _integer(other_modifier, "other modifier")
    _check_flags(turned=turned, attacker_has_crowd_skill=attacker_has_crowd_skill)
    assists = 0
    for helper in claimed_assists:
        engagements = helper["additional_engagements"] if isinstance(helper, dict) else helper
        skilled = helper.get("has_crowd_skill", False) if isinstance(helper, dict) else False
        _integer(engagements, "additional engagements", 0)
        _check_flags(has_crowd_skill=skilled)
        assists += int(engagements == 0 or skilled)
    for n in interference:
        _integer(n, "additional engagements", 0)
    penalty = 0 if attacker_has_crowd_skill else interference.count(0)
    modifier = assists - penalty - int(turned) + other_modifier
    if required_natural_reaction_hit is None:
        successes = [d6(face) + modifier >= accuracy for face in dice]
    else:
        if d6(required_natural_reaction_hit) != 6:
            raise ValueError("Disrupted reactions require a natural six")
        successes = [d6(face) == required_natural_reaction_hit for face in dice]
    return {"modifier": modifier, "successful_dice": successes, "hits": sum(successes)}


def contact_deflection_trait(hits, deflectors, selections, has_deflection_skill=False):
    """Use a null item ID for the skill's additional, unpowered deflection."""
    by_hit = _indexed(hits)
    by_item = _indexed(deflectors)
    _check_flags(has_deflection_skill=has_deflection_skill)
    if sum(sel["item"] is not None for sel in selections) > 2:
        raise ValueError("At most two equipment deflections")
    seen_hits, seen_items = set(), set()
    results = {}
    for h in hits:
        _check_flags(rerolled=h["rerolled"], entangling=h["entangling"], powered=h["powered"])
        _integer(h["required"], "effective threshold")
        results[h["id"]] = d6(h["face"])
    for sel in selections:
        hit_id, item_id = sel["hit"], sel["item"]
        h = by_hit[hit_id]
        if item_id is None and not has_deflection_skill:
            raise ValueError("An item-free deflection requires the skill")
        powered = by_item[item_id]["powered"] if item_id is not None else False
        _check_flags(powered=powered)
        if (item_id in seen_items or hit_id in seen_hits or results[hit_id] < h["required"]
                or h["rerolled"] or h["entangling"] or (h["powered"] and not powered)):
            raise ValueError("Ineligible deflection")
        results[hit_id] = d6(sel["face"])
        seen_items.add(item_id)
        seen_hits.add(hit_id)
    return {"faces": results, "hit_ids": [i for i, face in results.items() if face >= by_hit[i]["required"]]}


def contact_reaction(opponents):
    """List every upright opponent still engaged; its participant decides whether to react."""
    _indexed(opponents)
    eligible = []
    for e in opponents:
        if e["posture"] in (None, "t.removed"):
            continue
        _posture(e["posture"])
        _check_flags(engaged=e["engaged_with_initiator"])
        if e["posture"] == UPRIGHT_ENGAGED and e["engaged_with_initiator"]:
            eligible.append(e["id"])
    return {"may_react": eligible, "reply_steps": ["m.contact_select", "m.contact_dice",
                                                    "m.contact_hit", "m.impact_wound", "m.impact_save", "m.impact_damage"]}


def contact_followup(original_opponents, choice=None, finish_target=None, move_inches=0,
                     attacker_posture="unobserved", has_long_followup_skill=False,
                     has_follow_finisher_skill=False):
    """Resolve the initiating unit's follow-up after reactions (pp21,45).

    Supply all original opponents' current postures. For a finish, also supply
    the attacker's current posture and each considered target's gap in inches
    (target_gap) and membership in its forward arc (target_in_forward_arc).
    A requested move only needs the p45 opponent-state check here; the board
    supplies a legal path. A removed initiator cannot take either follow-up.
    """
    _check_flags(has_follow_finisher_skill=has_follow_finisher_skill, has_long_followup_skill=has_long_followup_skill)
    opponents = _indexed(original_opponents)
    if not opponents:
        raise ValueError("Supply at least one original opponent")
    removed_states = (None, "t.removed")
    for row in original_opponents:
        if row["posture"] not in removed_states:
            _posture(row["posture"])
    if attacker_posture not in (*removed_states, "unobserved"):
        _posture(attacker_posture)
    actor_present = attacker_posture not in removed_states
    incapacitated = [r for r in original_opponents if r["posture"] == INCAPACITATED]
    departed = [r for r in original_opponents if r["posture"] in removed_states]
    may_move = (actor_present and len(departed) + len(incapacitated) == len(opponents)
                and all(r.get("departure") in (None, "casualty") for r in departed))
    missing = [r["id"] for r in departed if r.get("departure") is None]
    if may_move and missing and choice in (None, "move"):
        return {"request": "departure_reasons", "units": missing, "finish_targets": []}
    long_move = SKILL_TABLES["m.skill_long_followup"](has_skill=has_long_followup_skill, followup_move=may_move)
    maximum = long_move.get("max_inches", 2) if may_move else 0
    if choice == "move":
        if maximum and _distance(move_inches) <= maximum:
            return {"move_inches": move_inches}
        raise ValueError("Unavailable follow-up move")
    if choice not in (None, "finish"):
        raise ValueError("Unknown follow-up")
    targets = []
    pending = []
    if len(incapacitated) == len(opponents) and attacker_posture in ("unobserved", UPRIGHT_FREE):
        for row in incapacitated:
            unit = row["id"]
            if choice == "finish" and unit != finish_target:
                continue
            gap = row.get("target_gap")
            in_arc = row.get("target_in_forward_arc")
            if in_arc is not None:
                _check_flags(in_arc=in_arc)
            if in_arc is False or (gap is not None and _distance(gap) > 1):
                continue
            if attacker_posture == "unobserved" or gap is None or in_arc is None:
                pending.append(unit)
                continue
            permitted = finish_injured(engaged=False, enemy_incapacitated=True,
                                       target_gap=gap, target_in_forward_arc=in_arc)
            if permitted["remove_target"]:
                targets.append(unit)
    if choice == "finish" and not pending:
        if finish_target not in targets:
            raise ValueError("Unavailable finishing target")
        result = {"remove_as_casualty": finish_target}
        if has_follow_finisher_skill or move_inches:
            result.update(post_finish_move(True, has_follow_finisher_skill, move_inches, has_long_followup_skill))
        return result
    result = {"finish_targets": targets, "maximum_move": maximum}
    if targets and has_follow_finisher_skill:
        result["post_finish_move_limit"] = maximum
    if pending:
        result.update(request="attacker_posture_and_finishing_target_geometry", unverified_targets=pending)
    return result


def _ordinary_impacts(recipients, hits, ranged):
    """Apply declared numeric-damage hits in the supplied order to a copy of each unit.

    A hit row identifies its recipient, strength, damage, wound die, and optional
    save die, signed penetration, cover bonus and injury dice. Recipient records
    have id, posture, resistance and reserve; armour_target and suppression immunity
    are optional. A skilled recipient may carry has_injury_pool_skill and a hit
    may supply keep_index. Ranged hits may carry the damage_multiplier from the
    critical-hit procedure and armor_save_permitted from the precise-hit procedure;
    damage is the pre-multiplier value. Field effects resolve separately.
    """
    states = {i: dict(record) for i, record in _indexed(recipients).items()}
    events = []
    for hit in hits:
        target = states[hit["target"]]
        if target["posture"] in (None, "t.removed"):
            raise ValueError("Resolve subsequent hits against recipients still in play")
        event = {"target": hit["target"]}
        if ranged:
            pin = shot_pin(target["posture"], target.get("suppression_prevented", False))
            target["posture"] = pin["posture"]
            event["newly_suppressed"] = pin["newly_suppressed"]
        event["wounded"] = impact_wound(hit["strength"], target["resistance"], hit["wound_die"])["wounded"]
        if event["wounded"]:
            forbidden = hit.get("save_forbidden", False)
            if ranged and "armor_save_permitted" in hit:
                _check_flags(armor_save_permitted=hit["armor_save_permitted"])
                forbidden = forbidden or not hit["armor_save_permitted"]
            saving = impact_save(target.get("armour_target"), hit.get("penetration", 0),
                                 hit.get("save_bonus", 0), forbidden,
                                 hit.get("save_die"))
            event["saved"] = saving["saved"]
            if not saving["saved"]:
                damage = hit["damage"]
                if ranged and "damage_multiplier" in hit:
                    multiplier = hit["damage_multiplier"]
                    if type(multiplier) is not int or multiplier not in (1, 2):
                        raise ValueError("A critical ranged hit has a damage multiplier of one or two")
                    damage *= multiplier
                injury = impact_damage(target["reserve"], damage, target["posture"],
                                       target["resistance"], hit.get("injury_dice", []),
                                       target.get("has_injury_pool_skill", False), hit.get("keep_index"))
                for key in ("posture", "resistance", "reserve"):
                    target[key] = injury[key]
                event["removed"] = injury["removed"]
                if injury["removed"]:
                    target["departure"] = "casualty"
        events.append(event)
    return {"recipients": list(states.values()), "hits": events}


def contact_sequence(posture, reaction=False, granted=False, recipients=None, hits=None,
                     panicked=False, panic_contact_granted=False, disrupted=False):
    """Order contact procedures. A dedicated grant can require a panicked unit to attack."""
    _posture(posture)
    _check_flags(reaction=reaction, granted=granted, panicked=panicked,
                 panic_contact_granted=panic_contact_granted, disrupted=disrupted)
    if disrupted and not reaction:
        return {"allowed": False}
    if panicked and not reaction and not panic_contact_granted:
        return {"allowed": False}
    if posture != UPRIGHT_ENGAGED and not granted:
        return {"allowed": False}
    steps = ["m.contact_select", "m.contact_dice", "declare_engaged_targets_in_arc_and_allocate",
             "m.contact_hit", "m.impact_wound", "m.impact_save", "m.impact_damage"]
    if not reaction:
        steps.extend(["m.contact_reaction", "m.contact_followup"])
    result = {"allowed": True, "steps": steps}
    if reaction and panicked:
        result["reaction_hit_modifier"] = PANIC_REACTION_MODIFIER
    if disrupted:
        result["required_natural_reaction_hit"] = 6
    if hits is not None:
        result["resolved"] = _ordinary_impacts(recipients, hits, ranged=False)
    return result


def ranged_sequence(shape, hit=None, in_range=True, supply_rated=True, recipients=None, hits=None,
                    profile_properties=()):
    """Use the catalogue mode's properties to schedule thrown supply after all hits."""
    _check_flags(in_range=in_range, supply_rated=supply_rated)
    if hit is not None:
        _check_flags(hit=hit)
    if shape == "taper":
        steps = ["m.area_taper_place"]
    elif shape == "circle":
        steps = ["m.area_circle_declare", "m.shot_roll"]
    elif shape == "direct":
        steps = ["m.shot_declare", "m.shot_priority", "m.shot_range"]
        if in_range:
            steps.append("m.shot_roll")
        elif hit:
            raise ValueError("An out-of-range direct shot misses")
    else:
        raise ValueError("Unknown attack shape")
    thrown = "m.profile_throw_range" in profile_properties
    if supply_rated and not thrown:
        steps.append("m.shot_supply")
    if shape == "circle":
        steps.append("m.area_circle_scatter")
    cloud = "m.profile_sight_blocking_cloud" in profile_properties
    if cloud and hits:
        raise ValueError("A sight-blocking cloud cannot inflict unit hits")
    if not cloud and shape != "direct":
        steps.append("m.area_recipients")
    elif not cloud and (not in_range or hit is False):
        steps.append("m.shot_stray")
    result = {"steps": steps, "per_resulting_hit": ["m.shot_pin", "m.impact_wound", "m.impact_save", "m.impact_damage"]}
    if cloud:
        result["per_resulting_hit"] = []
        result["at_resolved_impact_point"] = {"rule": "m.profile_sight_blocking_cloud",
                                              "arguments": {"phase": "impact"}}
    elif "m.flash_effect" in profile_properties or "m.profile_direct_condition" in profile_properties:
        direct_injury = "m.profile_direct_condition" in profile_properties
        procedures = [] if direct_injury else ["m.shot_pin"]
        if "m.flash_effect" in profile_properties:
            procedures.append("m.flash_effect")
        if direct_injury:
            procedures.append("m.profile_direct_condition")
            if "m.property_panic_instead_of_injury" in profile_properties:
                result["replace_injury_roll_with"] = "m.property_panic_instead_of_injury"
        result["per_resulting_hit"] = procedures
        if hits:
            raise ValueError("Resolve these hits with the profile-specific procedures")
    if hits is not None:
        result["resolved"] = _ordinary_impacts(recipients, hits, ranged=True)
    if thrown:
        result["after_attack"] = [{"rule": "m.profile_throw_range",
                                   "arguments": {"single_use": "m.profile_single_use" in profile_properties}}]
    return result


RULES = {"m." + fn.__name__: fn for fn in (
    shot_cover, shot_cover_tile, shot_sight, shot_sight_tile, shot_hidden, shot_priority,
    shot_aim, shot_declare, shot_pair, shot_stray, area_circle_declare, area_circle_scatter,
    area_circle_misfire, area_recipients, area_taper_place, area_cover_save, area_defense_buff,
    contact_select, contact_dice, contact_hit, contact_deflection_trait, contact_reaction,
    contact_followup, contact_sequence, ranged_sequence,
)}
