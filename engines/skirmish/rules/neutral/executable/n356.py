"""Recovery encounter. Side 0 attacks and owns the injured unit. Side 1 defends."""
from .ambush import _count, _unit_ids, assign_roles
from .cachebattle import _distance, _flag, _side
from .rounds import d6
from .scenarios import _counts, _d3, _result, _round_end
from .walled import card_allowance


def setup(*, board, mode, chooser=None, roll_pairs=None, chosen_role=None):
    if board not in ("open", "walled"):
        raise ValueError("Use the ordinary open or walled board setup")
    roles = assign_roles(mode=mode, chooser=chooser, roll_pairs=roll_pairs, chosen_role=chosen_role)
    if "request" in roles:
        return roles
    return {**roles, "board_rule": "m.terrain_open_board" if board == "open" else "m.tile_place",
            "ordinary_deployment_rule": "m.deploy_halves" if board == "open" else "m.tile_deploy"}


def crews(*, eligible_attacking_ranks, randomly_drawn_target, shuffled_other_attackers,
          shuffled_defenders, attacker_d3, defender_d3):
    """The target draw precedes the shuffled remainder and fills one starting slot."""
    a_count = _d3(attacker_d3) + 2
    d_count = _d3(defender_d3) + 2
    target = randomly_drawn_target
    if eligible_attacking_ranks.get(target) not in ("t.line_member", "t.trainee"):
        raise ValueError("Draw the target from eligible attacking line members and trainees")
    a = _unit_ids(shuffled_other_attackers)
    d = _unit_ids(shuffled_defenders)
    if set(a) != set(eligible_attacking_ranks) - {target}:
        raise ValueError("Shuffle every other available attacker once")
    if len(a) < a_count-1 or len(d) < d_count:
        return {"unresolved": "insufficient_cards_for_required_draw"}
    return {"target": target, "starting_crews": [[target, *a[:a_count-1]], d[:d_count]],
            "reserve_pools": [a[a_count-1:], d[d_count:]]}


def cards(*, crew_values):
    return card_allowance(crew_values, "injured_search")


def injured_state(*, distance_to_centre, face_down):
    ok = _flag(face_down) and _distance(distance_to_centre) <= 8
    if not ok:
        return {"deployment_legal": False}
    return {"deployment_legal": True, "incapacitated": True, "ordinary_recovery_roll": False,
            "crawl_rule": "m.prone_crawl", "eligible_finishing_rule": "m.finish_injured"}


def carry(*, friendly, distance_at_activation_start, available_slots, movement_rating,
          distance_travelled, legal_path):
    slots = _count(available_slots)
    eligible = _flag(friendly) and _distance(distance_at_activation_start) <= 1 and slots >= 2
    allowed = eligible and _flag(legal_path) and _distance(distance_travelled) <= _distance(movement_rating)
    return {"permitted": allowed, "slots_spent": 2 if allowed else 0,
            "moved_together": allowed, "target_incapacitated": True}


def exit_board(*, event, distance_to_correct_edge=None, elect_exit=False):
    if event == "carrier_crossing":
        return {"status": "unresolved", "reason": "separate_carrier_exit_timing_unspecified"}
    if event != "target_activation_start":
        return {"eligible": False, "escaped": False}
    close = _distance(distance_to_correct_edge) <= 1
    return {"eligible": close, "escaped": close and _flag(elect_exit)}


def entity_profile():
    return {"movement_allowance": 6, "contact_accuracy": 5, "ranged_accuracy": 6,
            "strength": 3, "resistance": 3, "reserve_points": 1, "reflex": 3, "attack_count": 1,
            "command": 9, "composure": 7, "resolve": 9, "reasoning": 11,
            "contact_item": "unarmed"}


def place_entities(*, priority_side, die, positions, moderator_free_placement=False):
    first = _side(priority_side)
    count = d6(die) + 3
    free = _flag(moderator_free_placement)
    if len(positions) != count:
        raise ValueError("Supply one setup position for each rolled external unit")
    legal = [free or _distance(p["nearest_fighter_including_target"]) >= 12 for p in positions]
    return {"count": count, "placers": ["organizer" if free else (first+i)%2 for i in range(count)],
            "legal_positions": legal}


def move_entities(*, priority_side, entity_ids, chosen_move_order, organizer_controls=False):
    first = _side(priority_side)
    entities = _unit_ids(entity_ids)
    order = _unit_ids(chosen_move_order)
    if set(entities) != set(order):
        raise ValueError("Provide the external units in the chosen movement order")
    return {"moves": [{"unit": uid, "controller": "organizer" if _flag(organizer_controls)
                       else (first+i)%2} for i, uid in enumerate(order)]}


def entity_contact(*, ends_in_contact, target=None, contact_resolved=False, separation_d3=None):
    if not _flag(ends_in_contact):
        return {"contact_action": False}
    if target is None:
        return {"request": "contact_target"}
    out = {"contact_action": "once_per_activation_unarmed", "target": target, "target_reactions": False}
    if not _flag(contact_resolved):
        return out
    if separation_d3 is None:
        return {**out, "request": "separation_d3"}
    return {**out, "move_directly_away_inches": _d3(separation_d3)}


def organizer(*, controls_external=False, substitutes_profiles=False, places_anywhere=False,
              hides_identities=False, nearest_fighter=None, previously_revealed=False,
              plays_defender=False, uses_optional_roster=False):
    controls, substitutes, places, hides, known, defends, alt = [
        _flag(v) for v in (controls_external, substitutes_profiles, places_anywhere, hides_identities,
                           previously_revealed, plays_defender, uses_optional_roster)]
    if defends and (controls or substitutes or places or hides):
        raise ValueError("The organizer-controlled defender is an alternative to the external-unit variant")
    if alt and not defends:
        raise ValueError("The optional roster models the organizer-controlled defending side")
    within = nearest_fighter is not None and _distance(nearest_fighter) <= 3
    return {"external_controller": "organizer" if controls else "alternating",
            "external_profiles": "organizer_supplied" if substitutes else "standard",
            "placement": "anywhere" if places else "ordinary",
            "identity_revealed": not hides or known or within,
            "defender": "organizer" if defends else "participant", "optional_roster_used": alt}


def reserves(*, round_number, reserve_pools, count_d3=None):
    if type(round_number) is not int or round_number < 1 or len(reserve_pools) != 2:
        raise ValueError("Provide a positive round number and both shuffled reserve pools")
    decks = [_unit_ids(pool) for pool in reserve_pools]
    if round_number < 2:
        return {"arrivals": [[], []], "remaining": [list(deck) for deck in decks]}
    if count_d3 is None or len(count_d3) != 2:
        return {"request": "one_d3_per_side"}
    counts = [_d3(face) for face in count_d3]
    return {"arrivals": [deck[:n] for deck,n in zip(decks,counts)],
            "remaining": [deck[n:] for deck,n in zip(decks,counts)]}


def reserve_position(*, side, edge_distance, nearest_already_placed_attacker=None, otherwise_legal=True):
    """Use attacking-side units as the exclusion set for arrivals of either side."""
    owner = _side(side)
    clear = nearest_already_placed_attacker is None or _distance(nearest_already_placed_attacker) > 12
    return {"placer": owner, "legal": _flag(otherwise_legal) and _distance(edge_distance) <= 1 and clear}


def ending(*, target_state, round_end, on_board):
    if target_state not in ("incapacitated", "escaped", "casualty"):
        raise ValueError("Unknown objective state")
    present = _counts(on_board, sides=2)
    if target_state == "casualty":
        return _result("win", 1)
    if target_state == "escaped" or _round_end(_flag(round_end), present):
        return _result("win", 0)
    return _result("ongoing")


def experience(*, participated, personally_removed_target):
    base = int(_flag(participated))
    removal = int(_flag(personally_removed_target))
    return {"participation": base, "removal": removal, "experience": base+removal}


def standing(*, attacker_extracted_target, defender_caused_casualty, failed_side_morale, escape_d3=None):
    escaped = _flag(attacker_extracted_target)
    removed = _flag(defender_caused_casualty)
    if escaped and removed:
        raise ValueError("The target cannot be both extracted and removed as a casualty")
    if len(failed_side_morale) != 2:
        raise ValueError("Supply both sides' morale results")
    a,d = [int(_flag(v)) for v in failed_side_morale]
    return {"standing_delta": [(_d3(escape_d3) if escaped else 0)-a, int(removed)-d]}


RULES = {
    "m.injured_search_setup": setup, "m.injured_search_crews": crews, "m.injured_search_cards": cards,
    "m.injured_search_state": injured_state, "m.injured_search_carry": carry, "m.injured_search_exit": exit_board,
    "m.injured_search_profile": entity_profile, "m.injured_search_place": place_entities,
    "m.injured_search_moves": move_entities, "m.injured_search_contact": entity_contact,
    "m.injured_search_organizer": organizer, "m.injured_search_reserves": reserves,
    "m.injured_search_reserve_position": reserve_position, "m.injured_search_result": ending,
    "m.injured_search_experience": experience, "m.injured_search_standing": standing,
}
