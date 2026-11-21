"""Three permanently captured sites (p385), and a rolling six-tile board (pp386–387).

Side zero attacks. The rolling board is three ordered rows of two tile IDs,
from rear to front. In the pursuit scenario the printed sole-side ending
conflicts with delayed attacker entry; the caller can inspect both readings.
"""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .rounds import d6
from .scenarios import _counts, _d3
from .walled import card_allowance


def _crews(pool, chosen, defenders, attack_size, defense_size):
    available, selected, deck = map(_unit_ids, (pool, chosen, defenders))
    if ((attack_size is not None and len(available) < attack_size) or len(deck) < defense_size):
        return {"unresolved": "undersized_crew", "required": [attack_size, defense_size]}
    if (attack_size is not None and len(selected) != attack_size) or not set(selected) <= set(available):
        raise ValueError("Choose the required number of eligible attackers")
    return {"attackers": selected.copy(), "defenders": deck[:defense_size]}


def site_setup(*, board, attacker_pool, chosen, shuffled_defenders, starting_values):
    layouts = {"tile": ["m.tile_place", "m.tile_deploy"], "open": ["m.terrain_open_board", "m.deploy_halves"]}
    if board not in layouts:
        raise ValueError("Choose tile or open")
    crews = _crews(attacker_pool, chosen, shuffled_defenders, 10, 10)
    if "unresolved" in crews:
        return crews
    return {**crews, "roles": "m.cross_ambush_roles", "board_and_deployment": layouts[board], "first_deployer": "attacker",
            "cards": card_allowance(starting_values, "ranked_departures")}


def landmarks(*, sites, pair_gaps):
    ids = _unit_ids(list(sites))
    if len(ids) != 3 or len(pair_gaps) != 3:
        raise ValueError("Supply all three centres and their three pairwise distances")
    permitted = all(_distance(gap) >= 12 for gap in pair_gaps)
    for site in sites.values():
        distance = _distance(site["board_centre_gap"])
        blocked = _flag(site["in_impassable"]) or _flag(site["surrounded_by_impassable"])
        permitted = permitted and distance <= 18 and not blocked
    return {"legal": permitted, "initial_owners": {uid: "defender" for uid in ids} if permitted else {}}


def capture(*, final_phase, current_owner, attacker_gaps, defender_gaps):
    if current_owner not in ("attacker", "defender"):
        raise ValueError("Supply the owner of the site")
    attackers = [uid for uid, gap in attacker_gaps.items() if _distance(gap) <= 3]
    defenders = [uid for uid, gap in defender_gaps.items() if _distance(gap) <= 3]
    captured = _flag(final_phase) and current_owner == "defender" and len(attackers) > len(defenders)
    return {"owner": "attacker" if captured else current_owner, "newly_captured": captured,
            "participants": attackers if captured else []}


def _boundary(round_number, boundary, on_board):
    if type(round_number) is not int or round_number < 1 or boundary not in ("start", "end"):
        raise ValueError("Supply a positive round number and a round boundary")
    counts = _counts(on_board, sides=2)
    return bool(counts[0]) != bool(counts[1]), counts[0] > 0 and counts[1] == 0


def site_result(*, captured, round_number, boundary, on_board, attackers_only_at_any_round_end=False):
    if _count(captured) > 3:
        raise ValueError("Only three sites exist")
    sole, attackers_only = _boundary(round_number, boundary, on_board)
    prior = _flag(attackers_only_at_any_round_end)
    ended = (boundary == "end" and (round_number == 10 or captured == 3)) or (boundary == "start" and sole)
    if not ended:
        return {"status": "ongoing", "attackers_only_at_any_round_end": prior or (boundary == "end" and attackers_only)}
    win = captured == 3 or prior or (boundary == "end" and attackers_only)
    return {"status": "win", "winner": "attacker" if win else "defender"}


def site_resources(*, phase, captured, defender_won, attacker_dice, defender_dice, opposing_casualties):
    count, defend = _count(captured), _flag(defender_won)
    if count > 3 or phase not in ("ordinary", "early", "late"):
        raise ValueError("Supply an encounter phase and site count")
    casualties = _counts(opposing_casualties, sides=2)
    expected = [count, 2 * int(defend)] if phase != "late" else [0, 0]
    if [len(attacker_dice), len(defender_dice)] != expected:
        raise ValueError("Supply one die per captured site and two only for a winning defender, outside the late phase")
    return {"currency": [10*sum(map(d6, attacker_dice)), 10*sum(map(d6, defender_dice))],
            "rations": casualties.copy() if phase == "late" else [0,0],
            "offered_salvage_rolls": [int(not defend), int(defend)] if phase == "late" else [0,0]}


def site_experience(*, participated, contributed_to_capture):
    played, credit = _flag(participated), _flag(contributed_to_capture)
    if credit and not played:
        raise ValueError("A contributor must have participated")
    return {"experience": int(played) + int(credit)}


def _board(rows):
    if not isinstance(rows, list) or len(rows) != 3 or any(not isinstance(row, list) or len(row)!=2 for row in rows):
        raise ValueError("Supply three ordered rows of two tiles")
    return _unit_ids([tile for row in rows for tile in row])


def pursuit_setup(*, rows, traversable, attacker_pool, chosen, shuffled_defenders, defender_size_d3,
                  starting_values, defender_edge_gaps):
    _board(rows)
    crews = _crews(attacker_pool, chosen, shuffled_defenders, None, _d3(defender_size_d3)+3)
    if "unresolved" in crews:
        return crews
    gaps = [_distance(gap) for gap in defender_edge_gaps]
    if len(gaps) != len(crews["defenders"]):
        raise ValueError("Measure every defender to the same selected short edge")
    return {"legal": _flag(traversable) and all(gap == 0 for gap in gaps), "attackers_initially_on_board": [],
            "attacker_entry_pool": crews["attackers"], "defenders": crews["defenders"],
            "trailing_edge": "defending_start_edge", "leading_edge": "opposite_short_edge",
            "cards": card_allowance(starting_values, "ranked_departures")}


def advance(*, final_phase, nearest_defender_to_leading, rows, new_row=None, replacement_traversable=None,
            attacker_tiles=None, defender_tiles=None, campaign=False):
    tiles = _board(rows)
    near = nearest_defender_to_leading is not None and _distance(nearest_defender_to_leading) <= 2
    if not (_flag(final_phase) and near):
        return {"advance": False}
    if new_row is None:
        return {"advance": True, "request": "two_new_leading_tiles", "removed_tiles": rows[0].copy()}
    if len(_unit_ids(new_row)) != 2 or set(new_row) & set(tiles[2:]) or not _flag(replacement_traversable):
        return {"advance": True, "legal_layout": False}
    if not isinstance(attacker_tiles,dict) or not isinstance(defender_tiles,dict):
        raise ValueError("Supply current unit locations for each side")
    if not (set(attacker_tiles.values()) | set(defender_tiles.values())) <= set(tiles):
        raise ValueError("All listed units must be on an existing tile")
    out_attack = [unit for unit,tile in attacker_tiles.items() if tile in rows[0]]
    out_defend = [unit for unit,tile in defender_tiles.items() if tile in rows[0]]
    return {"advance": True, "legal_layout": True, "rows": [rows[1].copy(), rows[2].copy(), new_row.copy()],
            "returnable_attackers": out_attack, "defending_casualties": out_defend,
            "persistent_injury_rolls": {unit:int(_flag(campaign)) for unit in out_defend},
            "may_add_doors_and_terrain": True}


def wave(*, round_number, at_round_start, available, take_wave=True, size_d3=None, selected_later=None):
    pool = _unit_ids(available)
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Round numbering begins at one")
    due = _flag(at_round_start) and round_number >= 2 and bool(pool)
    optional = _flag(take_wave)
    if round_number == 2 and due and not optional:
        raise ValueError("Initial entry is compulsory")
    if not due or not optional:
        return {"entering": [], "remaining": pool.copy()}
    count = _d3(size_d3) + (3 if round_number == 2 else 0)
    if round_number == 2:
        if len(pool) < count:
            return {"unresolved": "insufficient_initial_random_draw", "required": count}
        chosen = pool[:count]
    else:
        if selected_later is None:
            return {"request": "later_arrival_ids", "available_count": min(len(pool), count)}
        chosen = _unit_ids(selected_later)
        if len(chosen) != min(len(pool), count) or not set(chosen) <= set(pool):
            raise ValueError("Use the eligible remaining or recycled members for this wave")
    return {"entering": chosen.copy(), "remaining": [unit for unit in pool if unit not in chosen],
            "explicitly_ready_on_entry": round_number == 2}


def arrival_position(*, round_number, on_defender_edge, on_any_edge, nearest_deployed_friendly,
                     in_enemy_base_contact, otherwise_legal):
    if type(round_number) is not int or round_number < 2:
        raise ValueError("Only evaluate actual arrivals")
    own, edge, touching, legal = map(_flag, (on_defender_edge, on_any_edge, in_enemy_base_contact, otherwise_legal))
    if own and not edge:
        raise ValueError("The defender's edge is a board edge")
    if round_number == 2:
        return {"permitted": legal and own and not touching}
    near = nearest_deployed_friendly is not None and _distance(nearest_deployed_friendly) <= 8
    return {"permitted": legal and (own or (edge and near))}


def pursuit_result(*, round_number, boundary, on_board, attackers_only_at_any_round_end=False,
                   before_opening_wave=None, opening_reading=None):
    sole, attackers_only = _boundary(round_number,boundary,on_board)
    prior = _flag(attackers_only_at_any_round_end)
    if before_opening_wave is None:
        pending = boundary == "start" and round_number in (1, 2)
    else:
        pending = _flag(before_opening_wave)
        if round_number == 1 and boundary == "start" and not pending:
            raise ValueError("The first wave cannot precede the first round")
    if pending and (round_number > 2 or boundary != "start"):
        raise ValueError("Only indicate the opening-wave timing conflict at the first two round starts")
    if opening_reading not in (None, "literal", "defer_until_first_wave"):
        raise ValueError("Supply a listed opening interpretation")
    opening = pending and sole and not attackers_only
    if opening and opening_reading is None:
        return {"unresolved": "initial_absence_conflicts_with_entry", "possibilities": ["defender_win", "continue_to_first_wave"]}
    ended = (boundary == "end" and round_number == 9) or (
        boundary == "start" and sole and not (opening and opening_reading == "defer_until_first_wave"))
    new_history = prior or (boundary == "end" and attackers_only)
    if not ended:
        return {"status": "ongoing", "attackers_only_at_any_round_end": new_history}
    return {"status": "win", "winner": "attacker" if new_history else "defender"}


def pursuit_resources(*, phase, winner, opposing_casualties):
    counts = _counts(opposing_casualties,sides=2)
    if phase not in ("ordinary","early","late") or winner not in ("attacker","defender"):
        raise ValueError("Supply campaign phase and winner")
    return {"rations": counts.copy() if phase=="late" else [0,0],
            "offered_salvage_rolls": [int(winner=="attacker"),int(winner=="defender")] if phase=="late" else [0,0]}


def pursuit_experience(*, participated, side, personally_removed_defender=False, still_on_board=False):
    played, caused, remains = map(_flag, (participated, personally_removed_defender, still_on_board))
    if side not in ("attacker", "defender") or ((caused or remains) and not played):
        raise ValueError("Validate side and participation")
    return {"experience": int(played) + int(caused if side=="attacker" else remains)}


def pursuit_standing(*, won, face=None):
    if not _flag(won) and face is not None:
        raise ValueError("Only the winner rolls")
    return {"standing": _d3(face) if won else 0}


RULES = {
    "m.landmark_contest_setup": site_setup, "m.landmark_contest_place": landmarks, "m.landmark_contest_capture": capture,
    "m.landmark_contest_result": site_result, "m.landmark_contest_resources": site_resources, "m.landmark_contest_experience": site_experience,
    "m.rolling_board_setup": pursuit_setup, "m.rolling_board_advance": advance, "m.rolling_board_wave": wave,
    "m.rolling_board_arrival": arrival_position, "m.rolling_board_result": pursuit_result,
    "m.rolling_board_resources": pursuit_resources, "m.rolling_board_experience": pursuit_experience,
    "m.rolling_board_standing": pursuit_standing,
}
