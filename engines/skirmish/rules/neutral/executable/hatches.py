"""Agreed service-hatch terrain (p30), cover action (p23), and hatch procedures (p34).

Distances and overlaps are measured tabletop inputs. Hatch IDs identify features
designated before play. An optional hatch choice can always be declined.
A scenario-specific reserve such as p361 uses its own entry procedure.
"""
from .ambush import _count
from .cachebattle import _distance, _flag
from .checks import characteristic
from .combat_core import shot_cover, shot_cover_tile
from .impact import UPRIGHT_ENGAGED, UPRIGHT_FREE


def _hatch(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Supply the identifier of a designated hatch")
    return value


def _clear(nearest_enemy_gap, overlaps_friendly, overlaps_obstacle):
    return ((nearest_enemy_gap is None or _distance(nearest_enemy_gap) > 1)
            and not _flag(overlaps_friendly) and not _flag(overlaps_obstacle))


def hatch_cover(*, stage, posture=None, hatch_gap=None, has_cover=False, moved=None,
                attacker=None, angled_between=None, geometry=None, fraction=None):
    """Angle the hatch against one attacker, or track the repeatable action's benefit.

    Physical cover uses the agreed geometry observed from that attacker after
    angling the hatch. The fraction is obscured model for three-dimensional
    terrain or reachable base on a flat tile. Other terrain still applies.
    """
    if stage == "angle":
        if not isinstance(attacker, str) or not attacker:
            raise ValueError("Identify the attacker whose sight line is being assessed")
        if _distance(hatch_gap) != 0:
            return {"attacker": attacker, "can_angle": False}
        result = {"attacker": attacker, "can_angle": True}
        if angled_between is None:
            return {**result, "request": "hatch_between_unit_and_this_attacker"}
        if not _flag(angled_between):
            return {**result, "angled_between": False}
        if geometry is None:
            return {**result, "request": "attacker_view_or_flat_tile_geometry"}
        if geometry not in ("three_dimensional", "flat_tile"):
            raise ValueError("Choose three_dimensional or flat_tile geometry")
        if fraction is None:
            measure = "obscured_model_fraction" if geometry == "three_dimensional" else "reachable_base_fraction"
            return {**result, "request": measure}
        cover = shot_cover(fraction) if geometry == "three_dimensional" else shot_cover_tile(fraction)
        return {**result, "angled_between": True, **cover}
    if stage == "take":
        legal = posture in (UPRIGHT_FREE, UPRIGHT_ENGAGED) and _distance(hatch_gap) <= 1
        return {"legal": legal, "hatch_partial_cover": legal or _flag(has_cover)}
    if stage == "update":
        return {"hatch_partial_cover": _flag(has_cover) and not _flag(moved)}
    raise ValueError("Unknown cover stage")


def hatch_hide(*, stage, hatch, movement_ended=None, hatch_gap=None, attack_gap=None,
               opponent_movement=None, touching_marker=None, final_phase=None,
               at_marked_hatch=None, placement=None):
    """After entry, supply the marked hatch for this hiding unit on each call."""
    marker = _hatch(hatch)
    if stage == "enter":
        legal = _flag(movement_ended) and _distance(hatch_gap) <= 1
        return {"legal": True, "on_board": False, "mark": marker} if legal else {"legal": False}
    if stage == "inspect":
        return {"may_act": False, "hatch_blocks_ranged_targeting": _distance(attack_gap) > 3}
    if stage == "engage":
        if opponent_movement not in ("move", "charge") or not _flag(touching_marker):
            return {"engaged_from_hatch": False}
        return {"engaged_from_hatch": True, "on_board": True, "place_in_contact_with": "engager",
                "resolve": "normal_contact_combat"}
    if stage == "emerge":
        # The book specifies the marked hatch, but gives no emergence radius.
        if not _flag(final_phase) or not _flag(at_marked_hatch) or not _clear(**placement):
            return {"legal": False}
        return {"legal": True, "on_board": True, "emerge_from": marker}
    raise ValueError("Unknown hiding stage")


def _journey(entry, due, retry):
    if _count(due) < 2:
        raise ValueError("A journey cannot be due before round two")
    return {"entry": _hatch(entry), "due": due, "retry": _flag(retry)}


def hatch_transit(*, stage, round_number, movement=None, hatch=None, hatch_gap=None,
                  journey=None, final_phase=None, reasoning=None, faces=None,
                  exits=(), chosen=None, opponent_choice=None, decline_retry_return=False):
    """Exit candidates have id, hatch, gap, and measured placement clearance.

    On a failed first check the opponent can instead leave the unit absent.
    Failed-check placement restrictions beyond the one-inch radius are
    unstated. If they matter, return the unresolved interpretation to the table.
    """
    if _count(round_number) == 0:
        raise ValueError("Rounds start at one")
    if stage == "enter":
        if movement != "ordinary_move_finished" or _distance(hatch_gap) > 1:
            return {"legal": False}
        return {"legal": True, "on_board": False, "journey": _journey(hatch, round_number + 1, False)}
    if stage != "resolve":
        raise ValueError("Unknown transit stage")
    pending = _journey(**journey)
    if round_number != pending["due"] or not _flag(final_phase):
        return {"due_now": False, "journey": pending}
    check = characteristic("t.reasoning", reasoning, faces)
    result = {"due_now": True, "passed": check["passed"]}
    if not check["passed"]:
        if pending["retry"]:
            return {**result, "unresolved": "failed_repeat_check"}
        if opponent_choice is None:
            return {**result, "request": "opponent_places_or_defers"}
        if opponent_choice == "defer":
            return {**result, "on_board": False, "journey": _journey(pending["entry"], round_number + 1, True)}
        if opponent_choice != "place":
            raise ValueError("The opponent must choose placement or deferral")

    if _flag(decline_retry_return):
        if pending["retry"] and check["passed"]:
            # Retry wording permits placement but supplies no subsequent timing if declined.
            return {**result, "unresolved": "declining_successful_repeat_placement"}
        raise ValueError("Only a successful retry uses permissive return wording")

    options = {}
    for p in exits:
        if p["id"] in options:
            raise ValueError("Candidate endpoint IDs must be distinct")
        options[p["id"]] = p
    legal, disputed = [], []
    for key, p in options.items():
        location = _hatch(p["hatch"])
        if _distance(p["gap"]) > 1 or (check["passed"] and location == pending["entry"]):
            continue
        if _clear(**p["placement"]):
            legal.append(key)
        elif not check["passed"]:
            disputed.append(key)
    if chosen is None:
        if not legal and not disputed:
            return {**result, "unresolved": "no_legal_exit_supplied"}
        return {**result, "chooser": "controller" if check["passed"] else "opponent",
                "destinations": legal, "disputed_destinations": disputed}
    if chosen in disputed:
        return {**result, "unresolved": "failed_check_placement_restrictions"}
    if chosen not in legal:
        return {**result, "legal": False}
    return {**result, "legal": True, "on_board": True, "destination": chosen,
            "posture": "standing" if check["passed"] else "unspecified"}


RULES = {"m.terrain_hatch_cover": hatch_cover, "m.terrain_hatch_hide": hatch_hide,
         "m.terrain_hatch_transit": hatch_transit}
