"""Resolve optional on-board salvage; the caller tracks each piece and its turn boundary."""

from functools import cache

from .ambush import _count
from .cachebattle import _flag
from .checks import _records
from .containers import contents
from .dice import three
from .impact import injury_outcome
from .rounds import d6


def fixed_cargo(*, event, opened=False, looted_this_turn=False, forced_opening_loot=False,
                guarded_objective=False, face=None, currency_face=None):
    if event == "carry":
        return {"legal": False}
    if event != "loot":
        raise ValueError("Choose carry or loot")
    if not _flag(opened):
        return {"legal": False, "opening_actions": ["m.container_open_access", "m.container_open_force"]}
    if _flag(guarded_objective):
        return {"next": "m.container_fixed"}
    if _flag(looted_this_turn):
        return {"legal": False}
    result = contents(forced=forced_opening_loot, face=face, currency_face=currency_face)
    if "request" in result:
        return result
    if "currency_to_opening_side" in result:
        result["currency_to_looting_side"] = result.pop("currency_to_opening_side")
    output = {"legal": True, "looted_this_turn": True, "contents": result}
    if "replace_with" in result:
        output["unresolved"] = "ordinary_table_replaces_marker_but_fixed_piece_allows_repeat_looting"
    return output


@cache
def _personal_equipment():
    # Page 228 is the ordinary market; page 231 belongs to a separate market.
    offers = next(r["parameters"]["offers"] for r in _records() if r["id"] == "m.market_list_228")
    return frozenset(row["item"] for row in offers if row["category"] == "personal")


def rare_chest(*, opened, forced=False, guarded_objective=False, face=None, injury_face=None,
               posture=None, resistance=None, item=None):
    if not _flag(opened):
        return {"legal": False, "opening_actions": ["m.container_open_access", "m.container_open_force"]}
    if _flag(guarded_objective):
        return {"next": "m.container_fixed"}
    if face is None:
        return {"request": "contents_d6"}
    result = max(1, d6(face) - int(_flag(forced)))
    if result == 1:
        output = {"result": result, "recipient": "opener", "save_allowed": False}
        if injury_face is None:
            return {**output, "request": "injury_die"}
        return {**output, "injury": injury_outcome(posture, resistance, [injury_face])}
    if result <= 3:
        return {"result": result, "recipient": "looter", "item": "formal_outfit",
                "income_rule": "m.status_item_income"}
    if result <= 5:
        outcome = {"result": result, "recipient": "looter", "choice_from": "m.market_list_228",
                   "category": "personal"}
        if item is None:
            return {**outcome, "request": "choose_personal_equipment"}
        if item not in _personal_equipment():
            return {**outcome, "legal_choice": False}
        return {**outcome, "legal_choice": True, "item": item}
    return {"result": result, "unresolved": "replacement_table_has_no_six"}


def vat_salvage(*, event, reserve, pending=0, faces=None):
    """Keep pending currency per trapped fighter; only an actual climb-out releases it."""
    reserve = _count(reserve)
    if type(pending) is not int or pending not in {0, 1, 2, 3, 4, 6, 9}:
        raise ValueError("Supply the carried product of two D3, or zero for no pending salvage")
    if event == "fall":
        if pending:
            raise ValueError("Resolve the previous fall before starting a new one")
        if faces is None:
            return {"reserve": reserve, "request": "two_d3_from_d6_faces"}
        if not isinstance(faces, list) or len(faces) != 2:
            raise ValueError("Supply the two D6 faces used for the D3 rolls")
        pending = three(faces[0]) * three(faces[1])
    elif event == "climbed_out":
        reserve += pending
        pending = 0
    elif event != "still_trapped":
        raise ValueError("Choose fall, still_trapped or climbed_out")
    return {"reserve": reserve, "pending": pending}


RULES = {
    "m.terrain_fixed_cargo": fixed_cargo,
    "m.terrain_rare_chest": rare_chest,
    "m.terrain_vat_salvage": vat_salvage,
}
