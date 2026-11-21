"""Two-market campaign assignment cards, pages 181–186.

A claim result gives eligibility and the reward for declaring that card once.
Record declared cards in the participant's hand; resolving an event again does
not grant repeat payments. Distances are measured on the board in inches.
Random IDs and die faces are supplied by the caller.
"""
from .ambush import _count
from .cachebattle import _flag
from .checks import characteristic
from .holdings import _draw
from .impact import INCAPACITATED, SUPPRESSED, UPRIGHT_ENGAGED, UPRIGHT_FREE
from .rounds import d6
from .skill_data import groups

# Face order is ace, two through ten, jack, queen, king.
DECK = {
    "diamonds": [
        ("mission_visit_counter", 1), ("mission_visit_counter", 1),
        ("mission_zone_hazard", 2), ("mission_centre_charge", 3), ("mission_remove_seniors", 2),
        ("mission_empty_enemy_zone", 2), ("mission_contact_collection", 1), ("mission_crew_reversal", 2),
        ("mission_isolated_senior", 2), ("mission_ignore_minor_injury", 3),
        ("mission_return_member", 4), ("mission_crew_doses", 2), ("site_interact", 2),
    ],
    "spades": [
        ("mission_place_evidence", 2), ("mission_sponsored_concession", 1), ("mission_contact_removals", 2),
        ("mission_clear_feature", 2), ("mission_six_removals", 2), ("mission_zone_presence", 2),
        ("mission_rank_reward", 2), ("mission_shadow_target", 3), ("mission_remove_seniors", 4),
        ("mission_record_commander", 1), ("mission_courier_exit", 1), ("mission_casualty_currency", 4),
        ("mission_extract_reversal", 3),
    ],
}


def deck(suit, rank):
    if type(rank) is not int or not 1 <= rank <= 13:
        raise ValueError("Supply an integer rank from 1 (ace) through 13 (king)")
    if suit not in DECK:
        return {"in_deck": False}
    name, dice = DECK[suit][rank - 1]
    return {"in_deck": True, "rule": "m." + name, "classification": 2 if suit == "diamonds" else 1,
            "conflict_d6": dice, "rank": rank}


def claim(eligible, **reward):
    return {"claim": bool(eligible), "reward": reward if eligible else {}}


def distance(value):
    if type(value) not in (int, float) or value < 0:
        raise ValueError("Supply a nonnegative measured distance")
    return value


def action_counter(rank, count, in_enemy_zone, upright, completed_action, standard_zone):
    if rank not in (1, 2):
        raise ValueError("Choose the first or second card of class two")
    total = _count(count) + int(all(map(_flag, (in_enemy_zone, upright, completed_action))))
    return {"uses": total, "optional_redraw": not _flag(standard_zone),
            **claim(total >= 2, standing=2 if rank == 2 and total >= 4 else 1)}


def zone_hazard(count, in_enemy_zone, completed_basic_action):
    added = _flag(in_enemy_zone) and _flag(completed_basic_action)
    total = _count(count) + int(added)
    return {"uses": total, "place_marker_touching_unit": added, **claim(total >= 2, standing=3 if total >= 4 else 2)}


def hazard_hit(placement_round, current_round, unit_moved, nearest_distance):
    if min(_count(placement_round), _count(current_round)) < 1:
        raise ValueError("Rounds begin at one")
    hit = _flag(unit_moved) and current_round > placement_round and distance(nearest_distance) <= 3
    return {"automatic_hit": {"strength": 3, "penetration": 0, "damage": 1} if hit else None}


def centre_charge(event, planted=False, assigned_carrier=False, upright=False, centre_distance=None,
                  completed_double=False, distances=None):
    if event == "carrier_action":
        placed = all(map(_flag, (assigned_carrier, upright, completed_double))) and distance(centre_distance) <= 6
        return {"planted": _flag(planted) or placed}
    if event == "casualty":
        return {"replace_with_fragmentation_marker": _flag(assigned_carrier) and not _flag(planted)}
    if event == "battle_end":
        casualties = [uid for uid, value in (distances or {}).items() if planted and distance(value) <= 6]
        return {"casualties": casualties, **claim(_flag(planted), standing=4)}
    raise ValueError("Unknown centre assignment event")


def seniors(card_class, opponent_class, battle_end, commander_removed_by_side,
            participating_deputies, removed_by_side):
    if card_class not in (1, 2) or opponent_class not in (1, 2):
        raise ValueError("Supply numeric classifications 1 or 2")
    redraw = card_class == 1 and opponent_class != 2
    success = (not redraw and _flag(battle_end) and _flag(commander_removed_by_side)
               and set(participating_deputies) <= set(removed_by_side))
    return {"optional_redraw": redraw, **claim(success, standing=4, opposing_standing=-2)}


def empty_zone(battle_end, opposing_units_in_own_zone):
    return claim(_flag(battle_end) and _count(opposing_units_in_own_zone) == 0, currency=200)


def contact_collection(engaged_enemy, completed_double_instead_of_fight):
    return claim(_flag(engaged_enemy) and _flag(completed_double_instead_of_fight), currency=100)


def reversal_pool(crew_roles, drawn_unit):
    pool = [uid for uid, role in crew_roles.items() if role not in ("t.commander", "t.deputy")]
    if not pool:
        return {"unresolved": "no_eligible_crew_member"}
    pending = _draw(pool, drawn_unit)
    return pending or {"switched_unit": drawn_unit, "duration": "rest_of_battle"}


def crew_reversal(event, crew_roles=None, drawn_unit=None, round_number=None, after_priority_before_ready=False,
                  removed_after_reveal=False, removed_by_original_side=False):
    if event == "selection":
        if round_number != 3 or not _flag(after_priority_before_ready):
            return {"selection_due": False}
        return reversal_pool(crew_roles, drawn_unit)
    if event == "casualty":
        removed = _flag(removed_after_reveal)
        return {"skip_original_unit_lasting_roll": removed,
                **claim(removed and _flag(removed_by_original_side), currency=150)}
    raise ValueError("Unknown reversal step")


def isolated_senior(opposing_member, participated, rank, battle_end, personal_enemy_removals, selected_is_casualty):
    valid = _flag(opposing_member) and _flag(participated) and rank in ("t.commander", "t.deputy")
    success = valid and _flag(battle_end) and _count(personal_enemy_removals) >= 3 and not _flag(selected_is_casualty)
    return {"selected_unit_cannot_group_activate": valid, **claim(success, standing=3, chosen_enemy_skill="m.skill_charge_gate")}


def ignore_minor(readiness_step, announce):
    return claim(_flag(readiness_step) and _flag(announce), ignore_minor_injury_effects="rest_of_battle",
                 optional_discard_existing_minor_injuries=True)


def return_member(event, announce=False, post_step=None, claimed=False, died_this_campaign=False, original_equipment=None,
                  resistance=None, already_has_skill=False):
    if event == "declare":
        return claim(post_step == "wrap" and _flag(announce), optional_return_at_step=6)
    if event != "restore":
        raise ValueError("Unknown return event")
    if not (post_step == 6 and _flag(claimed) and _flag(died_this_campaign)):
        return {"restored": False}
    return {"restored": True, "equipment": list(original_equipment), "resistance": _count(resistance)-1,
            "new_skill": None if _flag(already_has_skill) else "m.skill_charge_gate"}


def crew_doses(event, crew=None, selected=None, readiness_step=False, announce=False, post_step=None, claimed=False, die=None):
    if event == "declare":
        if not (_flag(readiness_step) and _flag(announce)):
            return claim(False)
        if len(set(crew)) < 3:
            return {"unresolved": "fewer_than_three_crew_members"}
        if len(selected) != 3 or len(set(selected)) != 3 or not set(selected) <= set(crew):
            raise ValueError("Select exactly three distinct members of the crew")
        return claim(True, immediate_doses=list(selected), dose_rule="m.consumable_draw_ability")
    if event == "stock":
        if not (post_step == 2 and _flag(claimed)):
            return {"add_doses": 0}
        return {"request": "d6"} if die is None else {"add_doses": d6(die)+1}
    raise ValueError("Unknown dose step")


def sites(site_ids, distances_from_zone, pairwise_distances):
    if len(site_ids) != 3 or len(set(site_ids)) != 3 or len(distances_from_zone) != 3 or len(pairwise_distances) != 3:
        return {"valid": False}
    return {"valid": all(distance(v) >= 6 for v in distances_from_zone) and
            all(distance(v) >= 8 for v in pairwise_distances)}


def site_interact(count, standing_free, chosen_site, site_distance, completed_double, reasoning=None, dice=None):
    eligible = all(map(_flag, (standing_free, chosen_site, completed_double))) and distance(site_distance) <= 1
    if eligible and dice is None:
        return {"request": "two_d6"}
    success = eligible and characteristic("t.reasoning", reasoning, dice)["passed"]
    total = _count(count) + int(success)
    return {"count": total, **claim(total >= 3, currency=150)}


def evidence(count, upright, enemy_incapacitated, target_distance, completed_basic,
             eligibility_reading="card", eligible_to_finish=None, engaged=None):
    if eligibility_reading not in ("card", "finishing_action", "action_heading"):
        raise ValueError("Supply a supported interpretation of the action")
    eligible = all(map(_flag, (upright, enemy_incapacitated, completed_basic))) and distance(target_distance) <= 1
    if eligibility_reading == "finishing_action":
        eligible = eligible and _flag(eligible_to_finish)
    if eligibility_reading == "action_heading":
        eligible = eligible and _flag(engaged)
    total = _count(count) + int(eligible)
    return {"uses": total, **claim(total >= 2, currency=100)}


def concession(readiness_step, offer, accept):
    taken = all(map(_flag, (readiness_step, offer, accept)))
    return {"opponent_forfeits": taken, "opponent_currency": 250 if taken else 0,
            "offering_side_debit": 0, **claim(taken, standing=4)}


def contact_removals(removal_events):
    qualifying = {e["unit"] for e in removal_events if e["attack"]=="contact" and _flag(e["contact_trait"])}
    return claim(len(qualifying)>=3, standing=2)


def six_removals(removal_events):
    qualifying = {e["unit"] for e in removal_events if e["attack"] in ("contact", "ranged")}
    return claim(len(qualifying)>=6, standing=4)


def clear_feature(distance_from_own_zone, battle_end, enemy_distances, reward, unclaimed_asset=None):
    if reward not in ("standing", "asset"):
        raise ValueError("Select standing or one currently unclaimed asset")
    success = distance(distance_from_own_zone)>=12 and _flag(battle_end) and all(distance(d)>6 for d in enemy_distances)
    if success and reward == "asset" and not unclaimed_asset:
        return {"request": "unclaimed_asset_or_select_standing"}
    return claim(success, **({"standing": 2} if reward=="standing" else {"claim_asset":unclaimed_asset}))


def zone_presence(battle_end, postures_in_enemy_zone):
    count = sum(p in (UPRIGHT_ENGAGED, UPRIGHT_FREE) for p in postures_in_enemy_zone)
    return claim(_flag(battle_end) and count>=4, currency=150)


def rank_reward(battle_end, enemy_commander_removed, enemy_deputies_removed):
    award=2*int(_flag(enemy_commander_removed)) + _count(enemy_deputies_removed)
    return claim(_flag(battle_end) and award>0, standing=award)


def shadow(event, readiness_step=False, opposing_crew=None, drawn_unit=None, upright=False, subject_distance=None,
           completed_double=False, subject_moved=False, obstructed=False, battle_end=False, following=False,
           participant_id=None, participating_units=None, skill_face=None):
    if event=="choose":
        if not _flag(readiness_step):
            return {"selection_due":False}
        return _draw(opposing_crew,drawn_unit) or {"subject":drawn_unit}
    if event=="start":
        valid=_flag(upright) and _flag(completed_double) and distance(subject_distance)<=12
        return {"tracking":valid,"no_other_action_this_turn":valid}
    if event=="follow":
        moved=_flag(following) and _flag(subject_moved)
        return {"follow_to_within_inches":12 if moved else None,"stop_at_obstruction":moved and _flag(obstructed)}
    if event=="battle_end":
        if not (_flag(battle_end) and _flag(following)):
            return claim(False)
        if participant_id not in (participating_units or []) or skill_face is None:
            return {"request":"participating_recipient_and_concealment_skill"}
        return claim(True,currency=50,recipient=participant_id,skill=groups()["concealment"][d6(skill_face)-1]["id"])
    raise ValueError("Unknown tracking event")


def record_commander(event, upright=False, start_distance=None, completed_double=False, recorded_on_earlier_activation=False,
                     elect_exit=False, previously_extracted=False):
    if event=="record":
        return {"recorded":_flag(upright) and _flag(completed_double) and distance(start_distance)<=6}
    if event=="exit":
        departed=_flag(recorded_on_earlier_activation) and _flag(elect_exit) and distance(start_distance)<=1
        return {"extracted":departed,"casualty":False}
    if event=="battle_end":
        return claim(_flag(previously_extracted), standing=2)
    raise ValueError("Unknown recording event")


def courier(is_assigned_crew_member, round_end, in_enemy_zone, elect_exit):
    escaped=all(map(_flag,(is_assigned_crew_member,round_end,in_enemy_zone,elect_exit)))
    return {"remove_without_casualty":escaped,**claim(escaped,standing=2)}


def casualty_currency(opponent_class, wrap, removed_enemy_count):
    if opponent_class not in (1,2):
        raise ValueError("Supply class one or two")
    amount=50*_count(removed_enemy_count)
    return {"optional_redraw":opponent_class!=2,**claim(opponent_class==2 and _flag(wrap) and amount>0,currency=amount)}


def extract_reversal(event, crew_roles=None, drawn_unit=None, battle_end=False, posture=None, in_own_zone=False,
                     switched_unit_is_casualty=False):
    if event=="selection":
        return reversal_pool(crew_roles,drawn_unit)
    if event=="casualty":
        return {"skip_original_unit_lasting_roll":_flag(switched_unit_is_casualty)}
    if event=="battle_end":
        return claim(_flag(battle_end) and posture==UPRIGHT_FREE and _flag(in_own_zone),currency=150)
    raise ValueError("Unknown switched-member event")


RULES={
    "m.mission_deck_key":deck,"m.mission_visit_counter":action_counter,"m.mission_zone_hazard":zone_hazard,
    "m.mission_zone_hazard_hit":hazard_hit,"m.mission_centre_charge":centre_charge,"m.mission_remove_seniors":seniors,
    "m.mission_empty_enemy_zone":empty_zone,"m.mission_contact_collection":contact_collection,"m.mission_crew_reversal":crew_reversal,
    "m.mission_isolated_senior":isolated_senior,"m.mission_ignore_minor_injury":ignore_minor,
    "m.mission_return_member":return_member,"m.mission_crew_doses":crew_doses,"m.setup_objective_sites":sites,
    "m.site_interact":site_interact,"m.mission_place_evidence":evidence,"m.mission_sponsored_concession":concession,
    "m.mission_contact_removals":contact_removals,"m.mission_six_removals":six_removals,"m.mission_clear_feature":clear_feature,
    "m.mission_zone_presence":zone_presence,"m.mission_rank_reward":rank_reward,"m.mission_shadow_target":shadow,
    "m.mission_record_commander":record_commander,"m.mission_courier_exit":courier,"m.mission_casualty_currency":casualty_currency,
    "m.mission_extract_reversal":extract_reversal,
}
