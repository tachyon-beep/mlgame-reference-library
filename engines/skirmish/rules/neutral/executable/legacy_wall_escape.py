"""Historical wall and board-edge encounters, PDF pages 466–468.

Side pairs are ordered attacker, defender. Distances are tabletop inches.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .n147 import _pair
from .panic import panic_nearby
from .rounds import d6
from .scenarios import _d3


def _encounter(value):
    if value not in ("wall", "escape"):
        raise ValueError("Choose wall or escape")
    return value


def wall_layout(*, board, edge_gap=None, space_behind=None, impassable_line=None,
                central_gate_closed_locked=None, wall_tiles=None, connecting_tunnels=None,
                locked_tunnel_ends=None, other_access_blocked=None, outer_rows=None,
                intervening_rows=1, strip_depth=12):
    if board == "open":
        legal = (_distance(edge_gap) <= 6 and _flag(space_behind) and _flag(impassable_line)
                 and _flag(central_gate_closed_locked) and _distance(strip_depth) == 12)
        return {"legal": legal, "sparse_strip_depth": 12, "outer_setup": "m.legacy_setup_layout",
                "routes": ["breach_gate", "m.scenario_scale_wall"]}
    if board == "walled":
        legal = (_count(wall_tiles) >= 3 and _count(connecting_tunnels) == 1
                 and _count(locked_tunnel_ends) == 2 and _flag(other_access_blocked)
                 and _count(intervening_rows) == 1 and _count(outer_rows) >= 1)
        return {"legal": legal, "intervening_open_row": 1, "open_areas_if_possible": True,
                "outer_setup": "m.legacy_setup_layout", "routes": ["breach_both_doors", "passage_card_duct"],
                "firing_openings": "all_doors_and_solid_barriers_blocking_wall_access"}
    raise ValueError("Unknown board format")


def wall_deploy(*, attacker_gaps_from_farthest_edge, defender_positions):
    return {"legal": all(_distance(gap) <= 6 for gap in attacker_gaps_from_farthest_edge)
            and all(position in ("on_wall", "behind_wall") for position in defender_positions),
            "crew_selection": "chosen"}


def wall_defence(*, position, attack="ranged", gap=0, circular_area=False):
    if position not in ("on_top", "using_opening_directly_behind", "other"):
        raise ValueError("Unknown defender position")
    if attack not in ("ranged", "contact"):
        raise ValueError("Unknown attack type")
    if position != "using_opening_directly_behind":
        return {"cover": "full" if position == "on_top" else "ordinary"}
    return {"may_be_engaged": False, "incoming_attack_allowed": attack == "ranged",
            "incoming_ranged_accuracy": -3, "outgoing_ranged_allowed":
            _distance(gap) <= 12 and not _flag(circular_area)}


def edge_setup(*, board):
    if board not in ("open", "walled"):
        raise ValueError("Unknown board format")
    return {"board": board, "layout": "m.legacy_setup_layout", "crew_selection": "chosen",
            "deployment": "m.legacy_setup_deploy", "exit_edge": "opposite_attacker_zone",
            "suggested_terrain": "tunnel_chokepoints" if board == "walled" else "gaps_between_impassable_features"}


def exit_moderation(*, encounter, attacking_sides=1):
    if _count(attacking_sides) < 1:
        raise ValueError("Supply at least one attacking side")
    if _encounter(encounter) == "wall":
        return {"defender": "moderator_created_roster", "optional_defences": ["m.harvest_defences",
                "thermal_trap", "fragmentation_trap", "gas_trap"], "trap_area": "sparse_strip",
                "optional_rival_race": attacking_sides >= 2,
                "expanded_layout_options": ["several_gates", "separate_wall_boards"] if attacking_sides >= 2 else []}
    return {"recommended_guarded_exits_min": 3, "options": ["covered_sentries", "fixed_defences", "patrols",
            "reserves", "guard_companions", "stealth_before_alarm"]}


def exit_unit(*, encounter, attacker, start_final_phase, touches_defender_edge, choose_exit,
              engaged=False, reflex=None, die=None):
    variant = _encounter(encounter)
    if not (_flag(attacker) and _flag(start_final_phase) and _flag(touches_defender_edge) and _flag(choose_exit)):
        return {"exits": False}
    if variant == "escape" and _flag(engaged):
        if die is None:
            return {"request": "reflex_check"}
        if not characteristic("t.reflex", reflex, [die])["passed"]:
            return {"exits": False}
    result = {"exits": True, "casualty": False}
    if variant == "wall":
        result["remove_from_morale_starting_count"] = True
        result["set_aside_for_loot"] = True
    return result


def exit_pressure(*, attacker, start_gap, end_gap, immune=False, already_panicked=False,
                  composure=None, neighbours=(), dice=None, modifier=0):
    if not _flag(attacker) or _distance(end_gap) < _distance(start_gap):
        return {"tested": False}
    if not _flag(immune) and dice is None:
        return {"request": "nearby_casualty_panic_check", "rule": "m.panic_nearby"}
    return panic_nearby(event="casualty", friendly=True, distance=3, immune=immune,
                        already_panicked=_flag(already_panicked), composure=composure,
                        neighbours=neighbours, dice=dice, modifier=modifier)


def _deficit_bonus(values):
    a, b = (_count(v) for v in _pair(values))
    return [max(0, (b - a) // 100), max(0, (a - b) // 100)]


def exit_cards(*, fighter_values):
    return {"base_chosen": [2, 0], "base_random": [0, 2],
            "extra_chosen_up_to": _deficit_bonus(fighter_values)}


def exit_result(*, round_end, on_board, exited):
    counts = [_count(n) for n in _pair(on_board)]
    departures = _count(exited)
    if not _flag(round_end) or min(counts) > 0:
        return {"ends": False, "winner": None}
    return {"ends": True, "winner": "attacker" if departures >= 3 else "defender"}


def wall_income(*, exited, currency_faces, area_face=None):
    count = _count(exited)
    if count < 3:
        if len(currency_faces) != 1:
            raise ValueError("Supply one defender income die")
        return {"currency": [0, 10 * d6(currency_faces[0])], "attacker_area_gain": 0}
    if len(currency_faces) != count:
        raise ValueError("Supply one income die per escaped attacker")
    return {"currency": [10 * sum(d6(face) for face in currency_faces), 0], "attacker_area_gain": _d3(area_face)}


def exit_experience(*, encounter, participants, escaped, bonus_faces=None):
    variant = _encounter(encounter)
    roster, exits = _unit_ids(participants), _unit_ids(escaped)
    if not set(exits) <= set(roster):
        raise ValueError("Every escaping attacker must be a participant")
    if variant == "wall" and set(bonus_faces or {}) != set(exits):
        raise ValueError("Supply one D3 by escaped attacker")
    rewards = dict.fromkeys(roster, 1)
    for unit in exits:
        rewards[unit] += _d3(bonus_faces[unit]) if variant == "wall" else 1
    return {"experience": rewards}


def exit_standing(*, encounter, escaped, roster_values, failed_morale, crossed=None, defender_face=None):
    variant = _encounter(encounter)
    exits = set(_unit_ids(escaped))
    standings = _deficit_bonus(roster_values)
    for side, failed in enumerate(_pair(failed_morale)):
        standings[side] -= int(_flag(failed))
    if variant == "wall":
        past = set(_unit_ids(crossed))
        standings[0] += len(past & exits)
        if not past:
            standings[1] += d6(defender_face)
        elif not exits:
            standings[1] += _d3(defender_face)
    else:
        standings[0] += len(exits)
        if not exits:
            standings[1] += _d3(defender_face)
    return {"standing_change": standings}


RULES = {"m.legacy_" + f.__name__: f for f in (
    wall_layout, wall_deploy, wall_defence, edge_setup, exit_moderation, exit_unit,
    exit_pressure, exit_cards, exit_result, wall_income, exit_experience, exit_standing
)}
