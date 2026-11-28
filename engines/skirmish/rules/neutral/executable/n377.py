"""Neutral-marker extraction encounter, on source pages 378–379."""
from copy import deepcopy

from .ambush import _count, _unit_ids, assign_roles
from .cachebattle import _distance, _flag, _side
from .checks import characteristic
from .open338 import reserve_deploy
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


def roles(*, qualifying_sides, mode, chooser=None, roll_pairs=None, chosen_role=None):
    if len(qualifying_sides) != 2:
        raise ValueError("supply one eligibility flag for each roster")
    first, second = map(_flag, qualifying_sides)
    if first != second:
        return {"attacker": int(second), "defender": int(first), "pairs_used": 0}
    return assign_roles(mode=mode, chooser=chooser, roll_pairs=roll_pairs, chosen_role=chosen_role)


def setup(*, board, shuffled, crew_dice, crew_values):
    if board not in ("open", "walled") or len(shuffled) != 2 or len(crew_dice) != 2:
        raise ValueError("supply a board configuration and two eligible roster decks")
    decks = [_unit_ids(deck) for deck in shuffled]
    counts = [_d3(die) + 2 for die in crew_dice]
    if any(len(deck) < count for deck, count in zip(decks, counts)):
        return {"unresolved": "undersized_eligible_crew", "requested": counts}
    return {"crews": [deck[:count] for deck, count in zip(decks, counts)],
            "reserves": [deck[count:] for deck, count in zip(decks, counts)],
            "placement": "m.deploy_halves" if board == "open" else "m.tile_deploy",
            "cards": card_allowance(crew_values, "bystander_collection")}


def placement(*, already_placed, side, nearest_edge):
    count = _count(already_placed)
    if count > 12:
        raise ValueError("there are twelve markers")
    if count == 12:
        return {"complete": True}
    actor = count % 2
    return {"acting_side": actor, "permitted": _side(side) == actor and _distance(nearest_edge) > 8}


def impact(*, event, attacking_side, face, retreat_die=None, award_scope=None):
    if event not in ("area_touch", "template_touch", "ranged_hit", "contact_hit"):
        raise ValueError("identify the printed trigger")
    contact = event == "contact_hit"
    lost = d6(face) >= (3 if contact else 5)
    if not lost:
        return {"removed": False, "away_from_origin_in": d6(retreat_die) if contact else 0,
                "attacker_points": 0}
    if not _flag(attacking_side):
        return {"removed": True, "attacker_points": 0}
    if contact:
        return {"removed": True, "attacker_points": 1}
    if award_scope is None:
        return {"removed": True, "unresolved": "noncontact_removal_credit", "possible_attacker_points": [0, 1]}
    if award_scope not in ("all_listed_events", "contact_only"):
        raise ValueError("choose a reading of the removal-credit clause")
    return {"removed": True, "attacker_points": int(award_scope == "all_listed_events")}


def drift(*, final_phase, nearest_defender, direction=None, dice=None, impassable_contact_at=None,
          fighter_boundary_at=None):
    if not _flag(final_phase) or (nearest_defender is not None and _distance(nearest_defender) <= 2):
        return {"moves": False}
    if not isinstance(direction, str) or not direction or not isinstance(dice, list) or len(dice) != 2:
        raise ValueError("supply the direction die indication and two D6")
    limits = [sum(d6(die) for die in dice)]
    limits.extend(_distance(d) for d in (impassable_contact_at, fighter_boundary_at) if d is not None)
    return {"moves": True, "direction": direction, "inches": min(limits)}


def guide(*, side, action_available, command, check_dice, distances, movement_dice=None):
    if _side(side) != 1 or not _flag(action_available):
        return {"permitted": False}
    passed = characteristic("t.command", command, check_dice)["passed"]
    if not passed:
        return {"permitted": True, "passed": False, "slots_spent": 1}
    in_range = [uid for uid, d in distances.items() if d is not None and _distance(d) <= 8]
    dice = {} if movement_dice is None else movement_dice
    shared = isinstance(dice, list)
    if not shared and set(dice) != set(in_range):
        return {"permitted": True, "passed": True, "slots_spent": 1, "require_distances_for": in_range}
    movement = {}
    for uid in in_range:
        faces = dice if shared else dice[uid]
        if len(faces) != 2:
            raise ValueError("supply two D6 for each requested movement")
        movement[uid] = sum(d6(d) for d in faces)
    return {"permitted": True, "passed": True, "slots_spent": 1, "toward_actor_rolls_in": movement}


def extract(*, final_phase, in_defending_zone, nearest_defender, elect):
    eligible = (_flag(final_phase) and _flag(in_defending_zone) and nearest_defender is not None
                and _distance(nearest_defender) <= 2)
    removed = eligible and _flag(elect)
    return {"eligible": eligible, "removed_to_safety": removed, "defender_points": 2 if removed else 0}


def reserves(*, round_number, final_phase_end, shuffled_reserves, placement_dice=None):
    if type(round_number) is not int or round_number < 1 or len(shuffled_reserves) != 2:
        raise ValueError("supply round number and one reserve deck per side")
    pools = [_unit_ids(x) for x in shuffled_reserves]
    if not _flag(final_phase_end) or round_number < 2:
        return {"arriving": [[], []], "reserve_decks": deepcopy(pools)}
    faces = [None, None] if placement_dice is None else placement_dice
    if len(faces) != 2:
        raise ValueError("supply one placement roll per side with an arrival")
    return {"by_side": [reserve_deploy(count=1, reserve_deck=deck, placement_die=die)
                        for deck, die in zip(pools, faces)]}


def ending(*, present, remaining_markers, credited_removals, extractions, series_campaign, advantaged):
    counts = _counts(present, sides=2)
    left, credited, saved = map(_count, (remaining_markers, credited_removals, extractions))
    if left + credited + saved > 12:
        raise ValueError("these populations cannot exceed the original twelve")
    if left and sum(n > 0 for n in counts) != 1:
        return {"ended": False}
    scores = [credited, 2 * saved]
    if scores[0] != scores[1]:
        return {"ended": True, "points": scores, "winner": int(scores[1] > scores[0])}
    if not _flag(series_campaign):
        return {"ended": True, "points": scores, "winner": None}
    if len(advantaged) != 2:
        raise ValueError("supply one current affiliation-advantage flag per side")
    a, b = map(_flag, advantaged)
    if a and b:
        return {"ended": True, "points": scores, "unresolved": "both_sides_share_advantage"}
    return {"ended": True, "points": scores, "winner": int(b) if a != b else None}


def rewards(*, mode, credited_removals, extractions, opposing_casualties, winner,
            elect_salvage=False, payment_dice=None):
    if mode not in ("ordinary", "series_early", "series_late"):
        raise ValueError("choose a campaign phase")
    credited, saved = _count(credited_removals), _count(extractions)
    if credited + saved > 12:
        raise ValueError("credited markers cannot exceed twelve")
    casualties = _counts(opposing_casualties, sides=2)
    if mode == "series_late":
        salvage = [0, saved]
        if winner is not None and _flag(elect_salvage):
            salvage[_side(winner)] += 1
        return {"currency": [0, 0], "rations": [casualties[0]+credited, casualties[1]], "salvage": salvage}
    if not isinstance(payment_dice, list) or [len(x) for x in payment_dice] != [credited, saved]:
        raise ValueError("supply one D3 per credited attacker removal and one D6 per defender extraction")
    return {"currency": [10*sum(_d3(face) for face in payment_dice[0]), 10*sum(d6(face) for face in payment_dice[1])],
            "rations": [0, 0], "salvage": [0, 0]}


def experience(*, participated):
    return {"experience": int(_flag(participated))}


RULES = {
    "m.guided_roles": roles, "m.guided_setup": setup, "m.guided_placement": placement,
    "m.guided_impact": impact, "m.guided_drift": drift, "m.guided_action": guide,
    "m.guided_extraction": extract, "m.guided_reserves": reserves, "m.guided_end": ending,
    "m.guided_resources": rewards, "m.guided_experience": experience,
}
