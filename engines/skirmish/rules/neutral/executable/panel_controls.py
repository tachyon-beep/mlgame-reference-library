"""Access one agreed terrain feature. Each feature keeps its own shutdown deadline."""
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic
from .impact import UPRIGHT_ENGAGED, UPRIGHT_FREE


def panel_use(*, stage, round_number, effects, shutdown_until=None, module_enabled=True,
              linked_panel=None, posture=None, panel_gap=None, reasoning=None, faces=None,
              action_available=True, choice=None, effect=None):
    """effects are the agreed extra rule IDs for this piece, including passive effects.

    The caller sends end_phase at the deadline. When another effect is also due
    that phase, this rule supplies no relative ordering. Ordinary geometry is
    outside this list and stays on the board. Each triggered rule resolves its
    own affected pieces, rolls and duration.
    """
    if _count(round_number) == 0:
        raise ValueError("Rounds start at one")
    if shutdown_until is not None and _count(shutdown_until) == 0:
        raise ValueError("Use a positive round for the shutdown deadline")
    effects = _unit_ids(effects)
    enabled = _flag(module_enabled)
    if stage not in ("effects", "end_phase", "access"):
        raise ValueError("Expected effects, end_phase or access")
    if shutdown_until is not None and (round_number > shutdown_until or
                                       stage == "end_phase" and round_number == shutdown_until):
        shutdown_until = None
    state = {"shutdown_until": shutdown_until,
             "available_effects": list(effects) if enabled and shutdown_until is None else []}
    if stage != "access":
        return state
    if (not enabled or not _flag(linked_panel) or posture not in (UPRIGHT_FREE, UPRIGHT_ENGAGED)
            or _distance(panel_gap) > 1 or not _flag(action_available)):
        return {**state, "legal": False}
    result = {**state, "legal": True, "action": "once"}
    if faces is None:
        return {**result, "request": "reasoning_2d6"}
    check = characteristic("t.reasoning", reasoning, faces, roll_modifier=-2)
    result["check"] = check
    if not check["passed"]:
        return result
    # The effect is optional. A successful access can also leave the piece alone.
    if choice == "decline":
        return result
    if choice is None:
        choices = ["restart"] if shutdown_until is not None else (["trigger"] if effects else []) + ["shutdown"]
        return {**result, "choices": choices + ["decline"]}
    if choice == "restart" and shutdown_until is not None:
        return {**result, "shutdown_until": None, "available_effects": list(effects)}
    if choice == "shutdown" and shutdown_until is None:
        return {**result, "shutdown_until": round_number + 1, "available_effects": []}
    if choice == "trigger" and shutdown_until is None and effect in effects:
        return {**result, "trigger_now": effect}
    raise ValueError("Choose one available operation or a linked effect for this feature")


RULES = {"m.panel_use": panel_use}
