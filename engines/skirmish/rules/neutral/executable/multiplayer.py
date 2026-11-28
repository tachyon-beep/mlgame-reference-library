"""Two independent multi-side encounters, pages 392 and 393."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .rounds import d6
from .scenarios import _counts, _d3


def conference_setup(commander, shuffled_others, size_die):
    others = _unit_ids(shuffled_others)
    size = 5 + _d3(size_die)
    if commander in others:
        raise ValueError("Deal the commander separately")
    if len(others) < size:
        return {"unresolved": "insufficient_eligible_crew", "required_others": size}
    return {"crew": [commander] + others[:size], "initially_ready": [commander], "random_cards": 2}


def conference_deploy(is_commander, centre_distance=None, commander_distance=None, previous_distance=None):
    if _flag(is_commander):
        return {"legal": _distance(centre_distance) <= 6}
    return {"legal": _distance(commander_distance) >= 12 and _distance(previous_distance) >= 6}


def alert(ready, survived, direct_contact_attack=False, ranged_hit=False, other_shooter=False,
          quiet=False, distance=None, reasoning=None, faces=None):
    if not _flag(survived):
        return {"ready": False}
    if _flag(ready) or _flag(direct_contact_attack) or _flag(ranged_hit):
        return {"ready": True}
    if _flag(other_shooter) and not _flag(quiet) and _distance(distance) <= 12:
        if faces is None:
            return {"ready": False, "optional_reasoning_check": True}
        return {"ready": characteristic("t.reasoning", reasoning, faces)["passed"]}
    return {"ready": False}


def reposition(ready, move_elected):
    return {"movement_allowance": 6 if not _flag(ready) and _flag(move_elected) else 0}


def conference_result(present, commander_present, commander_incapacitated, round_end):
    counts = _counts(present)
    if not _flag(round_end) or sum(n > 0 for n in counts) != 1:
        return {"ended": False}
    if len(commander_present) != len(counts) or len(commander_incapacitated) != len(counts):
        raise ValueError("Supply commander status for each side")
    side = next(i for i, n in enumerate(counts) if n)
    wins = _flag(commander_present[side]) and not _flag(commander_incapacitated[side])
    return {"ended": True, "winner": side if wins else None}


def conference_awards(participated, enemy_removals, last_commander_on_board, last_commander_die=None):
    bonus = d6(last_commander_die) if _flag(last_commander_on_board) else 0
    return {"experience": int(_flag(participated)) + _count(enemy_removals) + bonus}


def conference_standing(attended, removed_enemy_commander, last_commander_standing):
    return {"standing": int(_flag(attended)) + 2 * int(_flag(removed_enemy_commander))
            + 3 * int(_flag(last_commander_standing))}


def arena_setup(chosen_deputy, touches_edge, previous_deputy_distance=None):
    return {"crew": [chosen_deputy], "chosen_cards_max": 1, "suggested_max_dimensions": [24, 24],
            "placement_legal": _flag(touches_edge) and (previous_deputy_distance is None or
                                                        _distance(previous_deputy_distance) >= 12)}


def arena_injury(faces):
    outcomes = {"minor_injury": "ignored", "incapacitated": "minor_injury", "casualty": "casualty"}
    if not faces or any(x not in outcomes for x in faces):
        raise ValueError("Supply one or more injury die outcomes")
    return {"outcomes": [outcomes[x] for x in faces], "finishing_action_permitted": False}


def arena_item(round_number, ranged, throwable, cumbersome):
    if _count(round_number) == 0:
        raise ValueError("Rounds start at one")
    restricted = _flag(throwable) or (_flag(ranged) and (round_number <= 2 or _flag(cumbersome)))
    return {"permitted": round_number >= 5 or not restricted}


def arena_result(present, round_end, all_casualties):
    sides = [i for i, n in enumerate(_counts(present)) if n]
    if len(sides) == 1:
        return {"ended": True, "winner": sides[0]}
    if not sides and _flag(round_end) and _flag(all_casualties):
        return {"ended": True, "winner": None}
    return {"ended": False}


def arena_awards(participated, enemy_removals, reached_six, won, currency_dice, opponents,
                 experience_die=None, currency_reading=None):
    xp = int(_flag(participated)) + _count(enemy_removals)
    standing = int(participated) + 2 * int(_flag(reached_six))
    if not _flag(won):
        return {"currency": 0, "experience": xp, "standing": standing}
    opponents = _count(opponents)
    if opponents < 1:
        raise ValueError("A winner needs at least one opponent")
    result = {"experience": xp + _d3(experience_die), "standing": standing + 4}
    if currency_reading is None and opponents > 1:
        return dict(result, unresolved="currency_roll_grouping")
    if currency_reading == "single_roll_scaled":
        if len(currency_dice) != 1:
            raise ValueError("Supply one currency D6")
        return dict(result, currency=5 * opponents * d6(currency_dice[0]))
    if currency_reading not in (None, "roll_per_opponent") or len(currency_dice) != opponents:
        raise ValueError("Supply one currency D6 per other participant")
    return dict(result, currency=5 * sum(d6(d) for d in currency_dice))


def moderator(encounter, option):
    choices = {"conference": ("off", "extra_crew_at_meeting", "reserve_crew_seeking_commanders"),
               "arena": ("off", "board_setup", "final_phase_add_feature")}
    if encounter not in choices or option not in choices[encounter]:
        raise ValueError("Unknown moderator option")
    return {"option": option, "requires_moderator": option != "off"}


RULES = {"m.conference_setup": conference_setup, "m.conference_deploy": conference_deploy,
         "m.parley_alert": alert, "m.parley_reposition": reposition, "m.conference_result": conference_result,
         "m.conference_experience": conference_awards, "m.conference_standing": conference_standing,
         "m.arena_setup": arena_setup, "m.arena_injury": arena_injury, "m.arena_item": arena_item,
         "m.arena_result": arena_result, "m.arena_awards": arena_awards, "m.multiplayer_moderator": moderator}
