"""Optional four-suit private objectives, pp273–281. Named inputs are observations
at the card timing. Each call settles one stage. Keep returned nominations,
counters, revealed cards and already-paid IDs for subsequent stages.
"""

from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag, _side
from .checks import characteristic
from .holdings import _draw, _roll
from .n147 import _pair, _rolloff
from .n181 import sites
from .rounds import d6
from .scenarios import _d3

SUITS = {
    "spades": "zone_streak zone_total improved_item terrain_damage five_casualties place_token hold_site four_in_zone remove_seniors caused_falls unarmed_removal clear_trainees fast_win".split(),
    "hearts": "random_enemy protect_junior hidden_object waive_wounds panic_total exposed_crew collect_in_contact falling_recipient injury_pool unwitnessed_removal unsuccessful_volley follow_target treatment_income".split(),
    "clubs": "limited_command injured_start added_reserves reserve_supply reduced_composure opposing_priority reverse_line finish_once block_group crowded_contact rally_once hazard_once ignore_minor".split(),
    "diamonds": "round_casualties isolated_contact half_absent failed_resolve three_sites cumulative_search all_prone record_and_exit centre_counter induce_exit courier_round three_incapacitated selected_casualty".split(),
}


def id_for(suit, rank):
    if suit not in SUITS or type(rank) is not int or not 1 <= rank <= 13:
        raise ValueError("unknown private card")
    return "m.private_" + SUITS[suit][rank - 1]


def deal(
    *, stage, agree=None, alliance_blocks=False, ratings=None, rolloff=None, remaining=None, shuffled=None
):
    if stage == "order":
        if not all(_flag(v) for v in _pair(agree)) or _flag(alliance_blocks):
            return {"enabled": False}
        a, b = (_count(v) for v in _pair(ratings))
        first = _rolloff(rolloff) if a == b else int(a > b)
        return (
            {"request": "roll_off_pair"} if first is None else {"enabled": True, "order": [first, 1 - first]}
        )
    if stage != "draw":
        raise ValueError("unknown stage")
    deck = [f"{s}.{r}" for s in SUITS for r in range(1, 14)] + ["joker.1", "joker.2"]
    pool = deck if remaining is None else _unit_ids(remaining)
    if not set(pool) <= set(deck) or set(_unit_ids(shuffled)) != set(pool):
        raise ValueError("supply shuffled remaining physical deck")
    hand = []
    shown = []
    owed = 1
    for ix, card in enumerate(shuffled):
        if card.startswith("joker."):
            shown.append(card)
            owed += 1
        else:
            hand.append(card)
            owed -= 1
        if owed == 0:
            return {"private_hand": hand, "public_wildcards": shown, "remaining": shuffled[ix + 1 :]}
    raise ValueError("not enough physical cards for outstanding draws")


def resolution(
    *, already_discarded, trigger_met, revealed, fully_resolved, persistent_effect=False,
    objective=None, elect_reveal=None
):
    if _flag(already_discarded):
        return {"active": False, "reveal_now": False, "discard": False}
    open_ = _flag(revealed)
    if not open_ and _flag(trigger_met):
        if objective in ("m.private_waive_wounds", "m.private_added_reserves"):
            if elect_reveal is None:
                return {"active": True, "reveal_now": False, "discard": False, "request": "elect_reveal"}
            open_ = _flag(elect_reveal)
        else:
            open_ = True
    discard = open_ and _flag(fully_resolved) and not _flag(persistent_effect)
    return {"active": not discard, "reveal_now": open_ and not revealed, "discard": discard}


def _sum(faces, count, sides):
    if not isinstance(faces, list) or len(faces) != count:
        raise ValueError("incorrect number of reward dice")
    return sum((_d3 if sides == 3 else d6)(v) for v in faces)


def _award(ok, kind, sides, faces, count=1, scale=1, add=0):
    if not ok:
        return {"completed": False}
    if faces is None:
        return {
            "completed": True,
            "request": {"dice": count, "sides": sides, "scale": scale, "add": add, "kind": kind},
        }
    return {"completed": True, kind: scale * _sum(faces, count, sides) + add}


def _standing(ok, faces, sides=3, count=1, add=0):
    return _award(ok, "standing", sides, faces, count, add=add)


def _currency(ok, faces, sides=6, count=1):
    return _award(ok, "currency", sides, faces, count, scale=10)


def _xp(ok, faces, sides=3):
    return _award(ok, "unit_xp", sides, faces)


def _tactic(ok, chosen=False):
    return {"completed": bool(ok), "tactic": "chosen" if ok and chosen else "random" if ok else None}


def _optional_tactic(completed, elect_draw):
    return {"completed": completed, "tactic": "random" if completed and _flag(elect_draw) else None}


def assign(pool, drawn):
    ids = _unit_ids(pool)
    if not ids:
        return {"unresolved": "empty_eligible_pool"}
    pending = _draw(ids, drawn)
    return pending or {"assigned": drawn}


def _per_xp(eligible, faces, sides):
    ids = _unit_ids(eligible)
    if faces is None:
        return {"request": "one_reward_face_per_unit", "eligible": ids, "sides": sides}
    if set(ids) != set(faces):
        raise ValueError("one XP reward die per qualifying unit")
    return {"unit_xp": {u: (_d3 if sides == 3 else d6)(faces[u]) for u in ids}}


def zone_streak(*, acting_unit, prior_unit, streak, in_enemy_zone, successful_double, reward_faces=None):
    n = (
        (_count(streak) if acting_unit == prior_unit else 0) + 1
        if _flag(in_enemy_zone) and _flag(successful_double)
        else 0
    )
    return {"streak": n, "unit": acting_unit, **_standing(n >= 3, reward_faces, add=1)}


def zone_total(*, stage, count, in_enemy_zone=False, successful_double=False, reward_faces=None):
    if stage == "action":
        return {"count": _count(count) + int(_flag(in_enemy_zone) and _flag(successful_double))}
    if stage == "battle_end":
        return _standing(_count(count) >= 3, reward_faces)
    raise ValueError("unknown stage")


def improved_item(
    *,
    stage,
    crew=None,
    drawn=None,
    selected_item=None,
    strength=None,
    damage=None,
    won=False,
    reward_faces=None,
):
    if stage == "battle_end":
        return _standing(_flag(won), reward_faces)
    if stage != "setup":
        raise ValueError("unknown stage")
    res = assign(crew, drawn)
    if "assigned" not in res:
        return res
    return {
        **res,
        "improved_item": selected_item,
        "strength": _count(strength) + 1,
        "damage": _count(damage) + 1,
    }


def terrain_damage(*, board_format, doors_destroyed=0, centre_gap=None, wounds_lost=0, reward_faces=None):
    if board_format == "walled":
        return _standing(_count(doors_destroyed) >= 3, reward_faces)
    if board_format != "open":
        raise ValueError("unknown board format")
    legal = _distance(centre_gap) <= 6
    return {
        "target_eligible": legal,
        "resistance": 8,
        "reserve": 8,
        "automatic_hits": True,
        "stays_on_board": True,
        **_standing(legal and _count(wounds_lost) >= 8, reward_faces),
    }


def five_casualties(*, casualties_excluding_fled, reward_faces=None):
    return _standing(_count(casualties_excluding_fled) >= 5, reward_faces, add=1)


def place_token(
    *,
    stage,
    enemy_crew=None,
    drawn=None,
    base_contact_with_assigned=False,
    successful_basic=False,
    placed=False,
    ever_incapacitated_or_removed=False,
    bonus_requires_placement=None,
    reward_faces=None,
):
    if stage == "setup":
        return assign(enemy_crew, drawn)
    if stage == "action":
        return _standing(_flag(base_contact_with_assigned) and _flag(successful_basic), reward_faces)
    if stage == "battle_end":
        if _flag(ever_incapacitated_or_removed):
            return _standing(False, reward_faces)
        if not _flag(placed) and bonus_requires_placement is None:
            return {"unresolved": "supplement_without_placement"}
        return _standing(placed or not _flag(bonus_requires_placement), reward_faces)
    raise ValueError("unknown stage")


def hold_site(*, site_kind, own_zone_distance, enemy_distances=None, enemies_on_tile=None, reward_faces=None):
    if site_kind == "feature":
        empty = all(_distance(v) > 6 for v in enemy_distances)
    elif site_kind == "tile":
        empty = _count(enemies_on_tile) == 0
    else:
        raise ValueError("choose a tile or feature")
    return _standing(_distance(own_zone_distance) >= 12 and empty, reward_faces)


def four_in_zone(*, own_in_enemy_zone, reward_faces=None):
    return _standing(_count(own_in_enemy_zone) >= 4, reward_faces, 6)


def remove_seniors(*, own_unit_removed_enemy_senior, enemy_seniors_on_board, reward_faces=None):
    return _standing(
        _flag(own_unit_removed_enemy_senior) and _count(enemy_seniors_on_board) == 0, reward_faces, 6
    )


def caused_falls(
    *,
    stage,
    own_action_caused_pit=False,
    own_action_caused_fall_casualty=False,
    revealed=False,
    qualifying_enemies=0,
    reward_faces=None,
):
    if stage == "initial":
        return _standing(_flag(own_action_caused_pit) or _flag(own_action_caused_fall_casualty), reward_faces)
    if stage == "battle_end":
        return _standing(_flag(revealed) and _count(qualifying_enemies) >= 3, reward_faces)
    raise ValueError("unknown stage")


def unarmed_removal(*, enemy_removed_unarmed, enemy_senior, reward_faces=None):
    return _standing(_flag(enemy_removed_unarmed), reward_faces, 6 if _flag(enemy_senior) else 3)


def clear_trainees(*, enemy_trainees, line_values, removed_by_own, matched_lowest=None, reward_faces=None):
    trainees = set(_unit_ids(enemy_trainees))
    removed = set(_unit_ids(removed_by_own))
    if trainees:
        return _standing(trainees <= removed, reward_faces, 6)
    if len(line_values) < 3:
        return {"completed": False, "reason": "fewer_than_three_line_members"}
    values = {u: _count(v) for u, v in line_values.items()}
    cut = sorted(values.values())[2]
    lower = {u for u, v in values.items() if v < cut}
    tied = {u for u, v in values.items() if v == cut}
    if len(lower | tied) == 3:
        targets = lower | tied
    elif matched_lowest is None:
        return {
            "unresolved": "tie_for_third_lowest",
            "mandatory": sorted(lower),
            "equal_at_cutoff": sorted(tied),
        }
    else:
        targets = set(_unit_ids(matched_lowest))
        if len(targets) != 3 or not lower <= targets <= lower | tied:
            raise ValueError("select three lowest after resolving cutoff tie")
    return _standing(targets <= removed, reward_faces, 6)


def fast_win(*, won, rounds, reward_faces=None):
    n = _count(rounds)
    return _standing(_flag(won) and n <= 10, reward_faces, 6, 2 if n <= 5 else 1)


def random_enemy(
    *,
    stage,
    enemy_crew=None,
    drawn=None,
    selected_removed=False,
    contact_item_or_finisher=False,
    reward_faces=None,
):
    if stage == "setup":
        return assign(enemy_crew, drawn)
    if stage == "battle_end":
        return _currency(
            _flag(selected_removed), reward_faces, count=2 if _flag(contact_item_or_finisher) else 1
        )
    raise ValueError("unknown stage")


def protect_junior(
    *,
    stage,
    trainees=None,
    line_members=None,
    drawn=None,
    suffered_wound=False,
    inflicted_wound=False,
    reward_faces=None,
):
    if stage == "setup":
        return assign(_unit_ids(trainees) or _unit_ids(line_members), drawn)
    if stage == "battle_end":
        if _flag(suffered_wound):
            return {"completed": False}
        if _flag(inflicted_wound):
            return _currency(True, reward_faces)
        return {"completed": True, "currency": 10}
    raise ValueError("unknown stage")


def hidden_object(
    *,
    board_format,
    unsearched,
    completed_double,
    duct_distance=None,
    on_upper_level=False,
    feature_roughly_12_or_less=False,
    last_unsearched=False,
    face=None,
    reward_faces=None,
):
    if board_format == "walled":
        eligible = _distance(duct_distance) <= 3
    elif board_format == "open":
        eligible = _flag(on_upper_level) and _flag(feature_roughly_12_or_less)
    else:
        raise ValueError("unknown board")
    if not (eligible and _flag(unsearched) and _flag(completed_double)):
        return {"searched": False}
    found = _flag(last_unsearched) or d6(face) >= 5
    return {"searched": True, "found": found, **_currency(found, reward_faces, count=2)}


def waive_wounds(*, contact_hits, enemy_commander, attacker_commander, elect_waive, reward_faces=None):
    ok = _count(contact_hits) > 0 and _flag(enemy_commander) and _flag(elect_waive)
    return {
        "end_attack_before_wounds": ok,
        **_currency(ok, reward_faces, count=2 if _flag(attacker_commander) else 1),
    }


def panic_total(*, distinct_enemies_panicked_by_own, reward_faces=None):
    n = _count(distinct_enemies_panicked_by_own)
    return _currency(n >= 2, reward_faces, 6 if n >= 3 else 3)


def exposed_crew(
    *,
    stage,
    ordinary_cover_modifier=None,
    other_hit_modifier=None,
    reduce_other_penalties=None,
    won=False,
    own_casualties=0,
    reward_faces=None,
):
    if stage == "coverage":
        if type(ordinary_cover_modifier) is not int or ordinary_cover_modifier > 0:
            raise ValueError("supply a nonpositive modifier")
        return {"cover_modifier": min(0, ordinary_cover_modifier + 1)}
    if stage == "other_penalty":
        if type(other_hit_modifier) is not int or other_hit_modifier >= 0:
            raise ValueError("supply a negative hit modifier")
        if reduce_other_penalties is None:
            return {"unresolved": "penalty_outside_cover"}
        return {"hit_modifier": other_hit_modifier + int(_flag(reduce_other_penalties))}
    if stage == "battle_end":
        return _currency(_flag(won), reward_faces, count=3 if _count(own_casualties) == 0 else 2)
    raise ValueError("unknown stage")


def collect_in_contact(*, base_contact_enemy, completed_basic, enemy_senior, reward_faces=None):
    return _currency(
        _flag(base_contact_enemy) and _flag(completed_basic), reward_faces, 6 if _flag(enemy_senior) else 3
    )


def falling_recipient(*, enemy_removed_under_falling_unit, enemy_senior, reward_faces=None):
    return _currency(
        _flag(enemy_removed_under_falling_unit), reward_faces, count=3 if _flag(enemy_senior) else 2
    )


def injury_pool(*, injury_faces, reward_faces=None):
    faces = [d6(f) for f in injury_faces]
    return _currency(len(faces) >= 3 and 6 in faces, reward_faces)


def unwitnessed_removal(
    *, enemy_removed, enemy_saw_actor, enemy_saw_recipient, contact_item, reward_faces=None
):
    return _currency(
        _flag(enemy_removed) and not _flag(enemy_saw_actor) and not _flag(enemy_saw_recipient),
        reward_faces,
        6 if _flag(contact_item) else 3,
    )


def unsuccessful_volley(*, qualifying_weapons_fired, wounds_caused, reward_faces=None):
    return _currency(
        _count(qualifying_weapons_fired) >= 5 and _count(wounds_caused) == 0, reward_faces, count=2
    )


def follow_target(
    *,
    stage,
    enemy_crew=None,
    drawn=None,
    gap=None,
    completed_double=False,
    shadowing=False,
    obstructed=False,
    reward_faces=None,
):
    if stage == "setup":
        return assign(enemy_crew, drawn)
    if stage == "action":
        return {"shadowing": _distance(gap) <= 12 and _flag(completed_double), "other_actions_this_turn": 0}
    if stage == "follow":
        return {"follow_to_remain_within_12": _flag(shadowing) and not _flag(obstructed)}
    if stage == "battle_end":
        return _standing(_flag(shadowing), reward_faces, 6)
    raise ValueError("unknown stage")


def treatment_income(*, casualties, reward_faces):
    if set(casualties) != set(reward_faces):
        raise ValueError("provide face or null for each casualty")
    total = 0
    for unit, category in casualties.items():
        if category == "immediate_death_66":
            continue
        if category not in ("survived", "medical_result"):
            raise ValueError("identify nonfatal or medical classification")
        total += 10 * (d6 if category == "medical_result" else _d3)(reward_faces[unit])
    return {"currency": total}


def limited_command(
    *,
    stage,
    visible_friendly=None,
    command=None,
    composure=None,
    won=False,
    participants=None,
    reward_faces=None,
):
    if stage == "play":
        worsened = int(not _flag(visible_friendly))
        return {
            "command_aura_inches": 6,
            "command_target": min(12, _count(command) + worsened),
            "composure_target": min(12, _count(composure) + worsened),
        }
    if stage == "battle_end":
        return _per_xp(participants if _flag(won) else [], reward_faces, 3)
    raise ValueError("unknown stage")


def injured_start(
    *,
    stage,
    crew=None,
    drawn=None,
    movement=None,
    contact_target=None,
    ranged_target=None,
    strength=None,
    ever_incapacitated_or_removed=False,
    reward_faces=None,
):
    if stage == "setup":
        res = assign(crew, drawn)
        if "assigned" not in res:
            return res
        return {
            **res,
            "movement": _count(movement) - 1,
            "contact_target": _count(contact_target) + 1,
            "ranged_target": _count(ranged_target) + 1,
            "strength": _count(strength) - 1,
        }
    if stage == "battle_end":
        return _xp(not _flag(ever_incapacitated_or_removed), reward_faces, 6)
    raise ValueError("unknown stage")


def added_reserves(*, stage, noncrew=None, face=None, drawn=None, lost=False):
    if stage == "battle_end":
        return {"suppress_all_game_experience": _flag(lost)}
    if stage != "round_start":
        raise ValueError("unknown stage")
    n = _d3(face)
    pool = _unit_ids(noncrew)
    if len(pool) < n:
        return {"unresolved": "short_random_pool", "required": n, "available": pool}
    if drawn is None:
        return {"request": "sample_without_replacement", "count": n, "pool": pool}
    chosen = _unit_ids(drawn)
    if len(chosen) != n or not set(chosen) <= set(pool):
        raise ValueError("invalid random selection")
    return {"place_in_own_zone_and_add_to_crew": chosen}


def reserve_supply(*, stage, incoming_ranged_damage=None, surviving_crew=None, reward_faces=None):
    if stage == "play":
        return {"may_retry_failed_supply": True, "ranged_hit_damage": _count(incoming_ranged_damage) + 1}
    if stage == "battle_end":
        return _per_xp(surviving_crew, reward_faces, 3)
    raise ValueError("unknown stage")


def reduced_composure(
    *, stage, composure=None, won=False, own_casualties=0, eligible_members=None, reward_faces=None
):
    if stage == "play":
        return {"composure_target": min(12, _count(composure) + 2)}
    if stage == "battle_end":
        return _per_xp(
            eligible_members if _flag(won) else [], reward_faces, 6 if _count(own_casualties) == 0 else 3
        )
    raise ValueError("unknown stage")


def opposing_priority(*, stage, surviving_crew=None, reward_faces=None):
    if stage == "predeployment":
        return {
            "deploy_entire_side_first": True,
            "opponent_first_priority": True,
            "opponent_later_priority_modifier": 1,
        }
    if stage == "battle_end":
        return _per_xp(surviving_crew, reward_faces, 3)
    raise ValueError("unknown stage")


def reverse_line(
    *,
    stage,
    first_line_casualty=False,
    starting_reserve=None,
    removed_by_original_side=False,
    reward_faces=None,
):
    if stage == "casualty":
        if not _flag(first_line_casualty):
            return {"replace_casualty": False}
        return {
            "replace_casualty": True,
            "clear_all_effects": True,
            "reserve": _count(starting_reserve),
            "control": "opponent",
            "persistent_roll": False,
        }
    if stage == "remove_replacement":
        return {"persistent_roll": False, **_xp(_flag(removed_by_original_side), reward_faces, 6)}
    raise ValueError("unknown stage")


def once_per_unit(*, unit, qualifies, already_awarded):
    paid = list(_unit_ids(already_awarded))
    new = _flag(qualifies) and unit not in paid
    return {"unit_xp": int(new), "awarded": paid + [unit] if new else paid}


def finish_once(*, unit, successful_finisher, already_awarded):
    return once_per_unit(unit=unit, qualifies=successful_finisher, already_awarded=already_awarded)


def block_group(*, stage, rank, removed=False, reward_faces=None):
    if rank not in ("commander", "deputy"):
        return {"eligible": False}
    if stage == "first_senior_activation":
        return {"eligible": True, "can_group_activate": False}
    if stage == "battle_end":
        return _xp(not _flag(removed), reward_faces, 6 if rank == "commander" else 3)
    raise ValueError("unknown stage")


def crowded_contact(
    *,
    stage,
    models_contacted=0,
    enemies_contacted=0,
    all_removed_this_activation=False,
    revealed_this_activation=False,
    reward_faces=None,
):
    if stage == "contact":
        return _xp(_count(models_contacted) >= 2, reward_faces)
    if stage == "end_activation":
        if _flag(revealed_this_activation) and _count(enemies_contacted) == 0:
            return {"unresolved": "no_enemies_contacted_for_supplement"}
        return _xp(
            _flag(revealed_this_activation)
            and _count(enemies_contacted) > 0
            and _flag(all_removed_this_activation),
            reward_faces,
        )
    raise ValueError("unknown stage")


def rally_once(*, unit, rallied, already_awarded):
    return once_per_unit(unit=unit, qualifies=rallied, already_awarded=already_awarded)


def hazard_once(
    *, unit, cleared_pit, survived_damaging_fall, survived_potentially_damaging_hazard, already_awarded
):
    ok = any(_flag(x) for x in (cleared_pit, survived_damaging_fall, survived_potentially_damaging_hazard))
    return once_per_unit(unit=unit, qualifies=ok, already_awarded=already_awarded)


def ignore_minor(*, stage, injury_pairs=None, alive_crew=None, reward_faces=None):
    if stage == "minor":
        return {"ignore_minor_injury_effects": True}
    if stage == "persistent":
        if len(injury_pairs) != 2:
            raise ValueError("supply two independent ordered D66 rolls")
        results = [10 * d6(t) + d6(u) for t, u in injury_pairs]
        return {"persistent_result": max(results)}
    if stage == "battle_end":
        return _per_xp(alive_crew, reward_faces, 3)
    raise ValueError("unknown stage")


def round_casualties(*, distinct_enemy_incapacitated_or_removed_this_round):
    return _tactic(_count(distinct_enemy_incapacitated_or_removed_this_round) >= 4)


def isolated_contact(*, enemy_contact_casualty, visible_to_own_allies, nearest_own_ally_gap=None):
    return _tactic(
        _flag(enemy_contact_casualty)
        and not _flag(visible_to_own_allies)
        and (nearest_own_ally_gap is None or _distance(nearest_own_ally_gap) > 12)
    )


def half_absent(*, enemy_crew, incapacitated, removed, reserves):
    crew = set(_unit_ids(enemy_crew))
    affected = set(_unit_ids(incapacitated)) | set(_unit_ids(removed)) | set(_unit_ids(reserves))
    if not affected <= crew:
        raise ValueError("unknown crew member")
    return _tactic(bool(crew) and len(affected) * 2 >= len(crew))


def failed_resolve(*, resolve_rating, faces, roll_modifier=0):
    result = characteristic("t.resolve", resolve_rating, faces, roll_modifier=roll_modifier)
    return _tactic(not result["passed"] and result["total"] >= 10)


def three_sites(
    *,
    stage,
    site_ids=None,
    zone_gaps=None,
    pair_gaps=None,
    completed_double=False,
    site=None,
    gap=None,
    successful_sites=None,
    reasoning=None,
    faces=None,
):
    if stage == "setup":
        return sites(site_ids, zone_gaps, pair_gaps)
    if stage != "action":
        raise ValueError("unknown stage")
    done = set(_unit_ids(successful_sites))
    all_sites = set(_unit_ids(site_ids))
    if len(all_sites) != 3 or not done <= all_sites:
        raise ValueError("supply three chosen sites and their completed subset")
    if (
        site in all_sites
        and _distance(gap) <= 1
        and _flag(completed_double)
        and characteristic("t.reasoning", reasoning, faces)["passed"]
    ):
        done.add(site)
    return {"successful_sites": sorted(done), **_tactic(done == all_sites)}


def cumulative_search(
    *, stage, qualifying_removal, previous_qualifying, face=None, repeat_reading=None, elect_draw=True
):
    if not _flag(qualifying_removal):
        return _tactic(False)
    if stage not in ("first", "later"):
        raise ValueError("unknown stage")
    if stage == "later" and repeat_reading is None:
        return {"unresolved": "later_attempt_not_explicit"}
    if stage == "later" and not _flag(repeat_reading):
        return _tactic(False)
    return _optional_tactic(d6(face) + _count(previous_qualifying) >= 6, elect_draw)


def all_prone(*, enemy_on_board, enemy_prone, empty_counts=None):
    board = set(_unit_ids(enemy_on_board))
    prone = set(_unit_ids(enemy_prone))
    if not prone <= board:
        raise ValueError("prone members must be on the board")
    if not board and empty_counts is None:
        return {"unresolved": "no_enemy_on_board"}
    return _tactic((bool(board) or _flag(empty_counts)) and board == prone)


def record_and_exit(
    *,
    stage,
    gap_to_commander=None,
    completed_double=False,
    recorded=False,
    starts_activation_in_own_zone=False,
    elect_exit=False,
):
    if stage == "record":
        return {"recorded": _flag(recorded) or (_distance(gap_to_commander) <= 6 and _flag(completed_double))}
    if stage == "exit":
        ok = all(map(_flag, (recorded, starts_activation_in_own_zone, elect_exit)))
        return {"remove_without_casualty": ok, **_tactic(ok)}
    raise ValueError("unknown stage")


def centre_counter(
    *,
    stage,
    crew=None,
    drawn=None,
    count=0,
    assigned_carrier=False,
    completed_double=False,
    centre_gap=None,
    elect_draw=True,
):
    if stage == "setup":
        return assign(crew, drawn)
    n = _count(count)
    if stage == "casualty":
        return {"trigger_area_hazard_at_carrier": _flag(assigned_carrier) and n < 3}
    if stage == "action":
        if n >= 3:
            return {"count": n, "completed": True, "tactic": None}
        total = n + int(_flag(assigned_carrier) and _flag(completed_double) and _distance(centre_gap) <= 6)
        return {"count": total, **_optional_tactic(total == 3, elect_draw)}
    raise ValueError("unknown stage")


def induce_exit(
    *, base_contact, rank, completed_basic, resolve_rating, faces, reward_faces=None, trainee_exits=None
):
    ok = _flag(base_contact) and rank in ("line", "specialist", "trainee") and _flag(completed_basic)
    if not ok:
        return _tactic(False)
    success = not characteristic("t.resolve", resolve_rating, faces)["passed"]
    if not success:
        return {"remove_without_casualty": False, **_tactic(False)}
    result = _tactic(True)
    if rank == "trainee" and trainee_exits is None:
        result["unresolved"] = "withdrawal_of_bribed_trainee"
    else:
        result["remove_without_casualty"] = rank != "trainee" or _flag(trainee_exits)
    if reward_faces is None:
        result["request"] = "opposing_currency_d3"
    else:
        result["opposing_currency"] = 10 * _sum(reward_faces, 1, 3)
    return result


def courier_round(*, stage, crew=None, drawn=None, assigned_in_enemy_zone=False, elect_exit=False):
    if stage == "setup":
        return assign(crew, drawn)
    if stage == "round_end":
        ok = _flag(assigned_in_enemy_zone) and _flag(elect_exit)
        return {"remove_without_casualty": ok, **_tactic(ok)}
    raise ValueError("unknown stage")


def three_incapacitated(*, stage, zone_gap=None, incapacitated_gaps=None):
    if stage == "setup":
        return {"valid": _distance(zone_gap) >= 12}
    if stage == "battle":
        return _tactic(sum(_distance(gap) <= 6 for gap in incapacitated_gaps) >= 3)
    raise ValueError("unknown stage")


def selected_casualty(
    *,
    stage,
    crew=None,
    drawn=None,
    assigned_removed_by_contact_item=False,
    assigned_senior=False,
    elect_choose=False,
):
    if stage == "setup":
        return assign(crew, drawn)
    if stage == "casualty":
        return _tactic(
            _flag(assigned_removed_by_contact_item), _flag(assigned_senior) and _flag(elect_choose)
        )
    raise ValueError("unknown stage")


HANDLERS = {
    "spades": (
        zone_streak,
        zone_total,
        improved_item,
        terrain_damage,
        five_casualties,
        place_token,
        hold_site,
        four_in_zone,
        remove_seniors,
        caused_falls,
        unarmed_removal,
        clear_trainees,
        fast_win,
    ),
    "hearts": (
        random_enemy,
        protect_junior,
        hidden_object,
        waive_wounds,
        panic_total,
        exposed_crew,
        collect_in_contact,
        falling_recipient,
        injury_pool,
        unwitnessed_removal,
        unsuccessful_volley,
        follow_target,
        treatment_income,
    ),
    "clubs": (
        limited_command,
        injured_start,
        added_reserves,
        reserve_supply,
        reduced_composure,
        opposing_priority,
        reverse_line,
        finish_once,
        block_group,
        crowded_contact,
        rally_once,
        hazard_once,
        ignore_minor,
    ),
    "diamonds": (
        round_casualties,
        isolated_contact,
        half_absent,
        failed_resolve,
        three_sites,
        cumulative_search,
        all_prone,
        record_and_exit,
        centre_counter,
        induce_exit,
        courier_round,
        three_incapacitated,
        selected_casualty,
    ),
}
RULES = {id_for(s, i): fn for s, fns in HANDLERS.items() for i, fn in enumerate(fns, 1)}
RULES["m.campaign_private_draw"] = deal
RULES["m.campaign_private_resolution"] = resolution
