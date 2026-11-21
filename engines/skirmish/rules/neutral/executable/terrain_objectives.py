"""Optional tabletop objectives and participant rewards (p36). Distances are measured in inches.

Each call concerns one designated feature. Reward values are increments.
Ordinary activation eligibility and the board's deployment geometry are caller inputs.
"""
from .ambush import _count
from .cachebattle import _distance, _flag, _side
from .checks import characteristic
from .containers import carry
from .rounds import d6


def _currency_pair(faces):
    if not isinstance(faces, list) or len(faces) != 2:
        raise ValueError("Supply two D6 faces for the currency award")
    return 10 * sum(map(d6, faces))


def bonus_delivery(*, stage, nominated=True, at_centre=None, deployment_gaps=None, scenario=None,
                   carrier=None, side=None, final_phase=None, brought_to_own_deployment=None, claim=None,
                   standing_face=None, currency_faces=None):
    """Resolve nomination, scenario substitution, dragging, or a single End-phase claim."""
    if not _flag(nominated):
        return {"enabled": False}
    if stage == "placement":
        if not isinstance(deployment_gaps, list) or len(deployment_gaps) != 2:
            raise ValueError("Supply the distance to each deployment area")
        first, second = map(_distance, deployment_gaps)
        return {"available_to": [0, 1], "recommended_position": _flag(at_centre) or first == second}
    if stage == "substitution":
        # The optional substitutions do not define rules for activating the piece as a unit.
        roles = {"extraction": "m.protected_profile", "retrieval": "m.injured_search_state"}
        if scenario not in roles:
            raise ValueError("Use extraction or retrieval for the suggested substitution")
        return {"may_replace_subject_of": roles[scenario],
                "unresolved": "how_unit_specific_scenario_rules_apply_to_the_piece"}
    if stage == "drag":
        result = carry(object_kind="container", **carrier)
        if result["legal"]:
            result["place_in_base_contact_at_move_end"] = "prize"
        return result
    if stage == "claim":
        claimant = _side(side)
        if not _flag(final_phase) or not _flag(brought_to_own_deployment) or not _flag(claim):
            return {"claimed": False}
        return {"claimed": True, "side": claimant, "side_standing_gain": d6(standing_face),
                "side_currency_gain": _currency_pair(currency_faces)}
    raise ValueError("Unknown prize procedure")


def resolve_landmark(*, gap, opposed, resolve, faces, other_roll_modifier=0):
    """Apply the landmark once to a resolve roll, then adjudicate the usual check."""
    if type(other_roll_modifier) is not int:
        raise ValueError("The other roll modifier must be an integer")
    modifier = 0
    if _distance(gap) <= 6:
        modifier = -2 if _flag(opposed) else 2
    return {"landmark_modifier": modifier,
            "check": characteristic("t.resolve", resolve, faces, roll_modifier=other_roll_modifier + modifier)}


def single_use_terminal(*, inert, gap, available_actions, reasoning=None, check_faces=None,
                        reward_band=None, reward_face=None, bonus_faces=None):
    """Attempt a Double action on this terminal. Supply explicit faces for the applicable rolls."""
    if _flag(inert) or _distance(gap) > 1 or _count(available_actions) < 2:
        return {"legal": False, "inert": inert}
    check = characteristic("t.reasoning", reasoning, check_faces, roll_modifier=-2)
    result = {"legal": True, "inert": True, "actions_spent": 2, "check": check,
              "side_standing_gain": 0, "side_currency_gain": 0, "unit_experience_gain": 0}
    if check["passed"]:
        band = d6(reward_band)
        if band <= 2:
            result["side_standing_gain"] = d6(reward_face)
        elif band <= 4:
            result["side_currency_gain"] = 10 * d6(reward_face)
        else:
            result["unit_experience_gain"] = d6(reward_face)
        if check_faces[0] == check_faces[1]:
            result["side_currency_gain"] += _currency_pair(bonus_faces)
    return result


def uncontested_salvage(*, battle_end, nearest_by_side, currency_face=None):
    """Give one award for this piece. Null means that side has no unit in play."""
    if not isinstance(nearest_by_side, list) or len(nearest_by_side) != 2:
        raise ValueError("Supply the nearest unit distance for each side")
    present = [side for side, gap in enumerate(nearest_by_side) if gap is not None and _distance(gap) <= 1]
    if not _flag(battle_end) or len(present) != 1:
        return {"awarded_to": None, "additional_currency": 0}
    return {"awarded_to": present[0], "additional_currency": 10 * d6(currency_face)}


RULES = {"m.terrain_bonus_delivery": bonus_delivery, "m.terrain_resolve_landmark": resolve_landmark,
         "m.terrain_single_use_terminal": single_use_terminal, "m.terrain_uncontested_salvage": uncontested_salvage}
