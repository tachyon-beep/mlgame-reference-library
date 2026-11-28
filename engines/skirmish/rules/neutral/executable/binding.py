"""Binding from an item hit, subsequent recovery, and battle-end release."""
from .impact import INCAPACITATED, _check_flags, _posture, recovery_outcome


def hit(posture, wound_succeeded, already_bound=False):
    _posture(posture)
    _check_flags(wound_succeeded=wound_succeeded, already_bound=already_bound)
    if already_bound and posture != INCAPACITATED:
        raise ValueError("A bound unit has incapacitated posture")
    return {"bound": wound_succeeded or already_bound,
            "posture": INCAPACITATED if wound_succeeded else posture,
            "reserve_loss": 0, "protection_rolls": 0, "injury_dice": 0}


def recovery(resistance, selected_face, campaign):
    _check_flags(campaign=campaign)
    state = recovery_outcome(resistance, selected_face)
    persistent = None
    if campaign and state["removed"]:
        persistent = "no_lasting_effect" if selected_face == 6 else "m.injury_persistent_roll"
    return {**state, "bound": 3 <= selected_face <= 5, "persistent": persistent}


def wrap(bound_enemy_ids):
    if not isinstance(bound_enemy_ids, list) or any(type(unit) is not str or not unit for unit in bound_enemy_ids):
        raise ValueError("Supply a list of opposing unit identifiers")
    if len(bound_enemy_ids) != len(set(bound_enemy_ids)):
        raise ValueError("List each bound enemy once")
    return {"recover_automatically": bound_enemy_ids.copy(), "wrap_injury_checks": 0,
            "custody_modifier": len(bound_enemy_ids), "additional_candidates": bound_enemy_ids.copy()}


RULES = {"m.binding_hit": hit, "m.binding_recovery": recovery, "m.binding_wrap": wrap}
