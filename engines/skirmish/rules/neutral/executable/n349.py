"""Narrow-board encounter with an approach, a synchronized activation sequence and standard rounds."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3, _result


def setup(*, board, end_to_end_sight, shuffled_decks, size_d3, tile_count=None, straight_corridor=None):
    if board not in ("walled", "open"):
        raise ValueError("Choose the walled or open board")
    clear = _flag(end_to_end_sight)
    if board == "walled":
        legal = clear and _count(tile_count) == 3 and _flag(straight_corridor)
        layout = {"tiles": 3, "straight": True}
    else:
        legal = clear
        layout = {"suggested_inches": [36, 12]}
    if len(shuffled_decks) != 2 or len(size_d3) != 2:
        raise ValueError("Supply both sides' randomized eligible decks and size dice")
    decks = [_unit_ids(deck) for deck in shuffled_decks]
    counts = [_d3(face)+1 for face in size_d3]
    out = {"board_legal": legal, "layout": layout, "tactical_cards_in_use": False}
    if any(len(deck) < count for deck, count in zip(decks, counts)):
        return {**out, "unresolved": "insufficient_cards_for_required_draw"}
    return {**out, "starting_crews": [deck[:n] for deck, n in zip(decks, counts)]}


def deploy(*, roll_pairs, crews, positions, crews_have_sight):
    """Positions include distance to the crew's chosen short edge and its nearest other friendly unit."""
    for pair in roll_pairs:
        if len(pair) != 2:
            raise ValueError("Provide a D6 from each participant")
        a, b = (d6(face) for face in pair)
        if a != b:
            first = int(b>a)
            break
    else:
        return {"request": "rolloff_pair"}
    if len(crews) != 2 or len(positions) != 2:
        raise ValueError("Provide both sides' setup data")
    invalid = []
    for crew, placed in zip(crews, positions):
        ids = _unit_ids(crew)
        if set(ids) != set(placed):
            raise ValueError("Supply positions for every selected unit")
        for uid in ids:
            p = placed[uid]
            ally = p["nearest_other_friendly"]
            if not (_flag(p["ground_level"]) and _distance(p["chosen_short_edge_distance"]) == 10
                    and ally is not None and _distance(ally) <= 1):
                invalid.append(uid)
    sight = _flag(crews_have_sight)
    return {"crew_order": [first, 1-first], "invalid_units": invalid,
            "crews_have_sight": sight, "permitted": sight and not invalid}


def approach_test(*, failures_by_unit, active_unit, composure_rating, dice, roll_modifier=0):
    """Count only this crew's failed approach checks; the map persists across activations and rounds."""
    counts = {uid: _count(n) for uid, n in failures_by_unit.items()}
    if active_unit not in counts or sum(counts.values()) >= 6:
        raise ValueError("Supply the active unit's crew while it is still approaching")
    passed = characteristic("t.composure", composure_rating, dice, roll_modifier=roll_modifier)["passed"]
    counts[active_unit] += int(not passed)
    total = sum(counts.values())
    return {"passed": passed, "failures_by_unit": counts, "crew_failures": total,
            "start_synchronized_activations_now": total == 6}


def approach_move(*, selected_action, path_length=0, approaches_opponents=False, enters_cover=False,
                  minimum_enemy_distance=None, ordinary_move_legal=True):
    if selected_action == "none":
        return {"permitted": True, "performed": None}
    if selected_action != "move":
        return {"permitted": False, "reason": "only_one_move_available"}
    if not _flag(ordinary_move_legal) or not _flag(approaches_opponents) or _flag(enters_cover) or _distance(path_length)>3:
        return {"permitted": False, "reason": "invalid_approach_move"}
    if minimum_enemy_distance is None:
        raise ValueError("Supply the smallest enemy separation along the proposed path")
    if _distance(minimum_enemy_distance) < 4:
        return {"permitted": True, "performed": None, "reason": "enemy_exclusion"}
    return {"permitted": True, "performed": "one_repeatable_move"}


def trigger(*, on_board_ids):
    return {"ready": _unit_ids(on_board_ids).copy(), "next": "test_reflex_for_each_unit"}


def reflex(*, reflex_rating, die, uses_sidearm=False, uses_cumbersome=False, cumbersome_reading=None):
    plus = int(_flag(uses_sidearm))
    heavy = _flag(uses_cumbersome)
    if cumbersome_reading not in (None, "signed_penalty", "literal_subtraction"):
        raise ValueError("Unknown reading for the cumbersome modifier")
    def test(modifier):
        res = characteristic("t.reflex", reflex_rating, [die], roll_modifier=modifier)
        return {"modifier": modifier, "total": res["total"], "passed": res["passed"]}
    if heavy and cumbersome_reading is None:
        return {"source_ambiguity": "cumbersome_modifier_sign", "signed_penalty": test(plus-2),
                "literal_subtraction": test(plus+2)}
    return test(plus + ((2 if cumbersome_reading == "literal_subtraction" else -2) if heavy else 0))


def activation_order(*, tested_units):
    _unit_ids([unit["unit"] for unit in tested_units])
    groups = {}
    for unit in tested_units:
        key = (not _flag(unit["passed"]), _count(unit["reflex_rating"]))
        groups.setdefault(key, []).append(unit["unit"])
    ordered = []
    for (failed, rating), members in sorted(groups.items()):
        ordered.append({"passed": not failed, "reflex_rating": rating, "simultaneous_units": members,
                        "action_precedence": [["shoot", "move"], ["shoot", "charge"]] if len(members)>1 else []})
    return {"activation_groups": ordered, "following_rounds": "ordinary"}


def moderator_roster(*, opponent_crews, marked_units):
    if not opponent_crews or len(opponent_crews) != len(marked_units):
        raise ValueError("Choose one target for each opposing crew")
    for crew, uid in zip(opponent_crews, marked_units):
        if uid not in _unit_ids(crew):
            raise ValueError("The designated unit must belong to that opponent's crew")
    n = len(opponent_crews)
    return {"specialist_hires": n, "ordinary_hires": 2*n, "marked_units": list(marked_units),
            "organizer_replaces_one_participant": n == 1}


def ending(*, round_end, on_board):
    present = _counts(on_board)
    left = [i for i, n in enumerate(present) if n]
    if not _flag(round_end) or len(left) == len(present):
        return _result("ongoing")
    if len(left) == 1:
        return _result("win", left[0])
    if not left:
        return _result("no_winner", reason="no_side_remains")
    return _result("unresolved", reason="multiside_termination_unspecified")


def income(*, won, enemy_casualties, dice):
    n = _count(enemy_casualties) if _flag(won) else 0
    if len(dice) != n:
        raise ValueError("Supply one D6 per qualifying enemy casualty of the winning side")
    return {"currency": 5*sum(d6(face) for face in dice)}


def experience(*, participated, approach_failures):
    if not _flag(participated):
        return {"participation": 0, "unfailed_bonus": 0, "experience": 0}
    bonus = int(_count(approach_failures) == 0)
    return {"participation": 1, "unfailed_bonus": bonus, "experience": 1+bonus}


def standing(*, crew_failures, drew_second):
    failures = _count(crew_failures)
    if failures > 6 or (_flag(drew_second) and failures >= 6):
        raise ValueError("The side drawing second has fewer than six failures")
    bonus = 6-failures if drew_second else 0
    return {"participation": 1, "second_side_bonus": bonus, "standing": 1+bonus}


RULES = {
    "m.narrow_approach_setup": setup, "m.narrow_approach_deploy": deploy,
    "m.narrow_approach_test": approach_test, "m.narrow_approach_move": approach_move,
    "m.narrow_approach_trigger": trigger, "m.narrow_reflex_check": reflex,
    "m.narrow_activation_order": activation_order, "m.narrow_moderator_roster": moderator_roster,
    "m.narrow_survivor_result": ending, "m.narrow_income": income, "m.narrow_experience": experience,
    "m.narrow_standing": standing,
}
