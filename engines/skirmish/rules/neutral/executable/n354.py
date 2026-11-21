"""Objective-entry encounter using a controllable auxiliary and an off-board area."""
from copy import deepcopy

from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag, _side
from .checks import characteristic
from .rounds import d6
from .scenarios import _compare, _counts, _d3
from .walled import card_allowance


def setup(*, board, crew_dice, eligible, chosen, crew_values):
    if board not in ("walled", "open") or any(len(pair) != 2 for pair in [crew_dice, eligible, chosen]):
        raise ValueError("supply one board type and crew data for each of two sides")
    for die, available, selection in zip(crew_dice, eligible, chosen):
        requested = _d3(die) + 7
        avail = set(_unit_ids(available))
        selected = set(_unit_ids(selection))
        if not selected <= avail:
            raise ValueError("chosen unit unavailable")
        if len(avail) < requested:
            return {"unresolved": "insufficient_eligible_units", "requested": requested}
        if len(selected) != requested:
            raise ValueError("choose the rolled number of eligible units")
    return {"crews": deepcopy(chosen), "cards": card_allowance(crew_values, "ranked_departures"),
            "board_rule": "m.tile_place" if board == "walled" else "m.terrain_open_board",
            "deployment_rule": "m.tile_deploy" if board == "walled" else "m.deploy_halves"}


def markers(*, eligible_edges, random_index=None, feasible_midpoint_offsets=None):
    """The caller filters edges using both deployment areas and supplies the random index."""
    edges = _unit_ids(eligible_edges)
    if not edges:
        return {"unresolved": "no_eligible_edge"}
    if type(random_index) is not int or not 0 <= random_index < len(edges):
        raise ValueError("supply an index randomly selected among eligible edges")
    positions = {} if feasible_midpoint_offsets is None else feasible_midpoint_offsets
    offsets = {key: _distance(distance) for key, distance in positions.items()}
    if not offsets:
        return {"edge": edges[random_index], "unresolved": "no_feasible_door_position"}
    nearest = min(offsets.values())
    return {"edge": edges[random_index], "allowed_positions": [key for key, d in offsets.items() if d == nearest],
            "device_position": "board_centre"}


RATINGS = {
    "t.movement_allowance": 4, "t.contact_accuracy": 4, "t.ranged_accuracy": 5,
    "t.strength": 5, "t.resistance": 5, "t.reserve_points": 5, "t.reflex": 6,
    "t.attack_count": 3, "t.command": 12, "t.composure": 2, "t.resolve": 6, "t.reasoning": 10,
}
LOADOUT = {
    "save_target": 4,
    "ranged": {"ranges_in": [6, 12], "accuracy": [1, 0], "strength": 8, "penetration": -4,
               "damage": 3, "supply_target": 4, "short_band_zero_reserve_removes": True, "reloadable": False},
    "contact": {"strength_bonus": 4, "penetration": -4, "damage": 3, "occupies_both_hands": True},
}


def profile(*, referee=False, replacement_ratings=None, replacement_loadout=None):
    if (replacement_ratings is not None or replacement_loadout is not None) and not _flag(referee):
        raise ValueError("replacement profiles or equipment require the refereed variant")
    ratings = RATINGS.copy()
    if replacement_ratings is not None:
        if not set(replacement_ratings) <= ratings.keys():
            raise ValueError("unknown characteristic")
        ratings.update(replacement_ratings)
    return {"ratings": ratings, "loadout": deepcopy(LOADOUT if replacement_loadout is None else replacement_loadout),
            "suppression_immune": True}


def device_start(*, mode, operation, powered=False, side=None, distance=None, base_contact=False,
                 slots=0, reasoning=None, dice=None):
    if mode not in ("ordinary", "refereed"):
        raise ValueError("mode must be ordinary or refereed")
    if operation == "initial":
        return {"powered": mode == "refereed", "controller": None,
                "defends_objective": mode == "refereed"}
    if operation != "attempt":
        raise ValueError("choose initial or attempt")
    contested = mode == "refereed"
    eligible = (_flag(powered) and _flag(base_contact)) if contested else (
        not _flag(powered) and _count(slots) >= 1 and _distance(distance) <= 1)
    if not eligible:
        return {"permitted": False}
    operator = _side(side)
    passed = characteristic("t.reasoning", reasoning, dice)["passed"]
    result = {"permitted": True, "passed": passed, "slots_spent": None if contested else 1}
    if not passed:
        return result
    return {**result, "powered": True, "controller": operator,
            "ready_immediately": None if contested else True,
            "duration": "one_round" if contested else "until_final_phase"}


def shutdown(*, mode, final_phase=False, temporary_round_elapsed=False):
    if mode == "ordinary" and _flag(final_phase):
        return {"changed": True, "powered": False, "controller": None}
    if mode == "refereed" and _flag(temporary_round_elapsed):
        return {"changed": True, "powered": True, "controller": None, "defends_objective": True}
    if mode not in ("ordinary", "refereed"):
        raise ValueError("mode must be ordinary or refereed")
    return {"changed": False}


def door(*, is_device, powered, opened, activation_start_distance, slots):
    opened = _flag(opened)
    allowed = not opened and _flag(is_device) and _flag(powered) and _count(slots) >= 2 and _distance(activation_start_distance) <= 1
    return {"permitted": allowed, "opened": opened or allowed, "slots_spent": 2 if allowed else 0}


def enter(*, opened, moving_off_board_via_door, on_board, entered):
    allowed = _flag(opened) and _flag(moving_off_board_via_door) and _flag(on_board) and not _flag(entered)
    return {"entered": entered or allowed, "on_board": on_board and not allowed, "new_entry": allowed}


def ending(*, round_end, on_board, inside, voluntary_flight=None, count_inside_as_present=None):
    board, area = _counts(on_board, sides=2), _counts(inside, sides=2)
    if voluntary_flight is not None:
        return {"status": "win", "winner": 1 - _side(voluntary_flight), "withdrawal": True}
    if not _flag(round_end):
        return {"status": "ongoing"}
    by_board = 0 in board
    by_combined = any(a + b == 0 for a, b in zip(board, area))
    if by_board != by_combined and count_inside_as_present is None:
        return {"status": "unresolved", "reason": "vault_presence_in_end_test",
                "excluding_entrants": _compare(area), "including_entrants": {"status": "ongoing"}}
    ended = by_combined if count_inside_as_present is not None and _flag(count_inside_as_present) else by_board
    return _compare(area) if ended else {"status": "ongoing"}


def income(*, inside_count, entry_dice, opponent_voluntarily_fled, on_board,
           incapacitated_on_board, withdrawal_dice):
    count = _count(inside_count)
    aboard, down = _count(on_board), _count(incapacitated_on_board)
    if down > aboard:
        raise ValueError("incapacitated on-board count exceeds on-board count")
    bonus_count = aboard - down if _flag(opponent_voluntarily_fled) else 0
    if len(entry_dice) != count or len(withdrawal_dice) != bonus_count:
        raise ValueError("supply one D6 per qualifying unit for each award")
    entry = 10 * sum(d6(face) for face in entry_dice)
    bonus = 10 * sum(d6(face) for face in withdrawal_dice)
    return {"entry_currency": entry, "withdrawal_currency": bonus, "total": entry + bonus}


def experience(*, participated, entered, referee, devices_removed, bonus_faces=None, multi_award=None):
    count = _count(devices_removed) if _flag(referee) else 0
    base = int(_flag(participated)) + int(_flag(entered))
    if count > 1:
        if multi_award is None:
            return {"known_experience": base, "unresolved": "multiple_auxiliaries_same_unit",
                    "award_dice_if_per_unit": 1, "award_dice_if_per_removal": count}
        if multi_award not in ("per_unit", "per_removal"):
            raise ValueError("identify the agreed award rule")
        count = 1 if multi_award == "per_unit" else count
    dice = [] if bonus_faces is None else bonus_faces
    if len(dice) != count:
        raise ValueError("supply a D3 for each qualifying bonus")
    return {"experience": base + sum(_d3(face) for face in dice)}


def standing(*, participated, own_inside, opponent_inside, bonus_die=None):
    more = _count(own_inside) > _count(opponent_inside)
    return {"standing": int(_flag(participated)) + (_d3(bonus_die) if more else 0)}


RULES = {
    "m.vault_setup": setup, "m.vault_markers": markers, "m.vault_profile": profile,
    "m.device_start": device_start, "m.device_shutdown": shutdown, "m.device_door": door,
    "m.vault_enter": enter, "m.vault_end": ending, "m.vault_income": income,
    "m.vault_experience": experience, "m.vault_standing": standing,
}
