"""Cumulative counter encounter (388–389) and compulsory movement encounter (391)."""
from .ambush import _count, _unit_ids, assign_roles
from .cachebattle import _distance, _flag, _side
from .checks import characteristic
from .impact import injury_outcome
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


def roles(*, qualifying_sides, mode, chooser=None, roll_pairs=None, chosen_role=None):
    if len(qualifying_sides) != 2:
        raise ValueError("supply both roster eligibility flags")
    first, second = map(_flag, qualifying_sides)
    if first != second:
        return {"attacker": int(first), "defender": int(second), "pairs_used": 0}
    return assign_roles(mode=mode, chooser=chooser, roll_pairs=roll_pairs, chosen_role=chosen_role)


def channel_setup(*, available_attackers, chosen, shuffled_defenders, crew_values):
    attackers, chosen, deck = set(_unit_ids(available_attackers)), _unit_ids(chosen), _unit_ids(shuffled_defenders)
    if not set(chosen) <= attackers:
        raise ValueError("attacking selection contains an ineligible unit")
    if len(deck) < 10 or len(attackers) < 10:
        return {"unresolved": "undersized_eligible_crew"}
    if len(chosen) != 10:
        raise ValueError("choose ten attackers")
    return {"attackers": chosen.copy(), "defenders": deck[:10], "cards": card_allowance(crew_values, "ranked_departures")}


def channel_deploy(*, defender_distances, attacker_touches_edge):
    invalid_d = [uid for uid, d in defender_distances.items() if _distance(d) > 12]
    invalid_a = [uid for uid, touches in attacker_touches_edge.items() if not _flag(touches)]
    return {"first": 1, "invalid_defenders": invalid_d, "invalid_attackers": invalid_a,
            "permitted": not (invalid_d or invalid_a)}


def designate(*, crew, nominee, previous=None, previous_posture=None, following_round_start=False):
    if nominee not in _unit_ids(crew):
        raise ValueError("nominate a defending crew member")
    allowed = previous is None or (
        _flag(following_round_start) and nominee != previous and previous_posture in ("t.incapacitated", "removed"))
    return {"permitted": allowed, "designated": nominee if allowed else previous,
            "may_activate_while_designated": False, "may_take_actions_while_designated": False}


def channel_table(*, tokens, final_phase, leader_posture=None, die=None):
    count = _count(tokens)
    if not _flag(final_phase):
        return {"tokens": count, "roll_table": False}
    count += int(leader_posture == "t.upright_free")
    if not count:
        return {"tokens": 0, "roll_table": False}
    total = d6(die) + count
    return {"tokens": count, "roll_table": True, "total": total,
            "unstable_except_leader": total >= 4, "resolve_and_composure_modifier": -2 if total >= 7 else 0,
            "blocks_group_activations": total >= 7, "random_host": total >= 10,
            "check_all_attackers_then_end": total >= 13}


def host(*, onboard, random_index, already_occupied=None):
    units = _unit_ids(onboard)
    if not units:
        return {"unresolved": "no_unit_available_for_host_effect"}
    if type(random_index) is not int or not 0 <= random_index < len(units):
        raise ValueError("supply a random index across all on-board units")
    selected = units[random_index]
    if selected in _unit_ids(already_occupied or []):
        return {"host": selected, "unresolved": "selected_unit_already_occupied"}
    return {"host": selected, "effect": "manifested_host"}


def host_profile(*, ability_risk_total=None):
    return {"rating_improvements": {"t.strength": 3, "t.movement_allowance": 3, "t.attack_count": 3, "t.resolve": 3},
            "carried_ranged_items_permitted": False, "composure_auto_pass": True, "suppression_immune": True,
            "ability_status": "unlicensed", "template_ability": {"action": "t.once_action", "strength": 2,
            "penetration": 0, "damage": 1, "burning": True, "template": True},
            "replace_risk_with_surge": ability_risk_total is not None and 9 <= ability_risk_total <= 12}


def host_exit(*, trigger, host_affected=False, event_die=None, standing_distances=None, tie_die=None):
    if trigger not in ("final_phase", "ranged_hit", "contact_item", "finishing_action"):
        raise ValueError("supply the host transfer trigger")
    if trigger == "final_phase":
        if d6(event_die) < 5:
            return {"transfers": False}
    elif not _flag(host_affected):
        return {"transfers": False}
    elif trigger != "ranged_hit" and d6(event_die) >= 5:
        return {"transfers": False, "entity_removed": True}
    distances = {} if standing_distances is None else {
        uid: _distance(d) for uid, d in standing_distances.items() if d is not None}
    if not distances:
        return {"unresolved": "no_eligible_standing_host"}
    closest = min(distances.values())
    tied = [uid for uid, d in distances.items() if d == closest]
    if len(tied) > 1:
        if len(tied) != 2 or tie_die is None:
            return {"unresolved": "random_nearest_host", "candidates": tied}
        chosen = tied[int(d6(tie_die) >= 4)]
    else:
        chosen = tied[0]
    return {"transfers": True, "new_host": chosen, "prior_host_gains_instability": True}


def terminal_check(*, side, resolve, dice, posture, resistance, injury_face=None, other_modifier=0):
    if _side(side) != 0:
        return {"requires_check": False}
    passed = characteristic("t.resolve", resolve, dice, roll_modifier=other_modifier - 2)["passed"]
    if passed:
        return {"requires_check": True, "passed": True}
    face = d6(injury_face)
    return {"requires_check": True, "passed": False, "injury": injury_outcome(posture, resistance, [face])}


def ending(*, round_start, on_board, terminal_result=False):
    a, b = _counts(on_board, sides=2)
    if _flag(terminal_result):
        return {"ended": True, "winner": 1}
    if _flag(round_start) and bool(a) != bool(b):
        return {"ended": True, "winner": 0 if a else 1}
    return {"ended": False}


def compulsory_end(*, round_start, on_board):
    return ending(round_start=round_start, on_board=on_board)


def compulsory_setup(*, shuffled, dice, board, crew_values):
    if board not in ("open", "walled") or len(shuffled) != 2 or len(dice) != 2:
        raise ValueError("supply board type and two crew draws")
    decks, sizes = [_unit_ids(deck) for deck in shuffled], [_d3(d) + 7 for d in dice]
    if any(len(deck) < size for deck, size in zip(decks, sizes)):
        return {"unresolved": "undersized_eligible_crew", "requested": sizes}
    return {"crews": [deck[:size] for deck, size in zip(decks, sizes)],
            "deployment": "m.tile_deploy" if board == "walled" else "m.deploy_halves",
            "cards": card_allowance(crew_values, "ranked_departures")}


def ranged(*, declared_ranged_action, other_hit_modifier=0, resolve=None, dice=None):
    modifier = other_hit_modifier - 2
    if not _flag(declared_ranged_action):
        return {"hit_modifier": modifier, "requires_action_check": False}
    passed = characteristic("t.resolve", resolve, dice)["passed"]
    return {"hit_modifier": modifier, "requires_action_check": True, "may_resolve_attack": passed,
            "action_wasted": not passed}


def compelled(*, strength, dice, targets, chosen_nearest=None, posture=None, resistance=None, injury_face=None):
    """Targets have id, side_relative ('friend'/'enemy'), distance and a legal charge flag."""
    if len(dice) != 2:
        raise ValueError("supply two D6")
    total = sum(d6(d) for d in dice) + _count(strength)
    if total < 10:
        return {"total": total, "ordinary_activation": True}
    _unit_ids([item["id"] for item in targets])
    if any(item["side_relative"] not in ("friend", "enemy") for item in targets):
        raise ValueError("classify each other unit")
    severe = total >= 14
    considered = [item for item in targets if severe or item["side_relative"] == "enemy"]
    if severe and not any(_flag(item.get("in_charge_range", item["charge_possible"])) for item in considered):
        return {"total": total, "injury": injury_outcome(posture, resistance, [d6(injury_face)])}
    if not considered:
        return {"total": total, "unresolved": "no_enemy_target"}
    minimum = min(_distance(item["distance"]) for item in considered)
    nearest = [item for item in considered if item["distance"] == minimum]
    if chosen_nearest is None and len(nearest) != 1:
        return {"total": total, "unresolved": "tied_nearest", "candidates": [item["id"] for item in nearest]}
    if chosen_nearest is not None:
        nearest = [item for item in nearest if item["id"] == chosen_nearest]
        if not nearest:
            raise ValueError("choose only a tied nearest target")
    target = nearest[0]
    possible = _flag(target["charge_possible"])
    if severe:
        if not possible:
            return {"total": total, "unresolved": "nearest_unreachable_with_unit_in_charge_range"}
        return {"total": total, "charge_and_attack": target["id"]}
    options = ["charge", "spend_both_actions_approaching"] if possible else ["spend_both_actions_approaching"]
    return {"total": total, "nearest_enemy": target["id"], "options": options}


def resources(*, mode, opposing_casualties, won, elect_salvage):
    if mode not in ("ordinary", "series_early", "series_late"):
        raise ValueError("supply the campaign mode")
    late = mode == "series_late"
    return {"rations": _count(opposing_casualties) if late else 0,
            "salvage": int(late and _flag(won) and _flag(elect_salvage))}


def xp(*, encounter, participated, present_at_end, qualifying_removals, bonus_faces=None, multiple_reading=None):
    base = int(_flag(participated)) + int(_flag(present_at_end))
    if encounter not in ("counter", "compulsory"):
        raise ValueError("supply the encounter")
    n = _count(qualifying_removals)
    if n > 1 and multiple_reading is None:
        return {"known_experience": base, "unresolved": "repeat_award_count",
                "award_units_once": 1, "award_units_per_event": n}
    if multiple_reading is not None and multiple_reading not in ("once", "per_event"):
        raise ValueError("unknown repeat-award interpretation")
    count = min(n, 1) if multiple_reading == "once" else n
    if encounter == "counter":
        faces = [] if bonus_faces is None else bonus_faces
        if len(faces) != count:
            raise ValueError("supply one D3 per qualifying award")
        bonus = sum(_d3(value) for value in faces)
    else:
        bonus = count
    return {"experience": base+bonus}


RULES = {
    "m.counter_roles": roles, "m.counter_setup": channel_setup, "m.counter_deployment": channel_deploy,
    "m.counter_designation": designate, "m.counter_table": channel_table, "m.counter_host": host,
    "m.manifested_host_profile": host_profile, "m.manifested_host_exit": host_exit,
    "m.counter_terminal_check": terminal_check, "m.counter_end": ending,
    "m.compulsory_setup": compulsory_setup, "m.compulsory_ranged": ranged,
    "m.compulsory_activation": compelled, "m.compulsory_end": compulsory_end,
    "m.counter_compulsory_resources": resources, "m.counter_compulsory_experience": xp,
}
