"""Founding two historical boxed rosters, applying their own prices and skill menus."""
from copy import deepcopy
from .ambush import _count, _distance
from .cachebattle import _flag
from .checks import _records, characteristic
from .rounds import d6


_TABLES = {r["id"]: r["parameters"] for r in _records() if r["id"] in
           {"m.legacy_box_profiles", "m.legacy_box_equipment", "m.legacy_box_skill_menu"}}


def profile(*, roster, role):
    return deepcopy(_TABLES["m.legacy_box_profiles"][roster][role])


def equipment(*, roster, role=None, items=(), offer=None):
    offers = _TABLES["m.legacy_box_equipment"][roster]
    if offer is not None:
        return deepcopy(offers[offer])
    rows = [offers[k] for k in items]
    restricted = [k for k in items if offers[k]["officers_only"] and role not in {"commander", "deputy"}]
    slots = sum(r["slots"] for r in rows)
    return {"eligible": not restricted and slots <= 3, "slots": slots, "cost": sum(r["price"] for r in rows)}


def skill_menu(*, roster, role, choice=None):
    menu = _TABLES["m.legacy_box_skill_menu"]
    allowed = dict(menu[roster]) if role in {"commander", "deputy"} else {}
    if role == "commander":
        allowed.update(menu["commander_only"])
    return {"allowed": list(allowed), "eligible": choice in allowed, "effects": list(allowed.get(choice, []))}


def found(*, roster, members):
    if roster not in {"c", "d"}:
        raise ValueError("Unknown boxed roster")
    roles = [r["role"] for r in members.values()]
    legal = (roles.count("commander") == 1 and roles.count("deputy") <= 2 and roles.count("line_member") >= 3
             and set(roles) <= {"commander", "deputy", "line_member"})
    if not legal:
        return {"eligible": False, "reason": "composition"}
    total = 0
    for record in members.values():
        role = record["role"]
        loadout = equipment(roster=roster, role=role, items=record["items"])
        chosen = record.get("skill")
        if not loadout["eligible"]:
            return {"eligible": False, "reason": "equipment"}
        if role == "line_member" and chosen is not None or role != "line_member" and not skill_menu(
                roster=roster, role=role, choice=chosen)["eligible"]:
            return {"eligible": False, "reason": "skill"}
        total += loadout["cost"] + profile(roster=roster, role=role)["cost"]
    if total > 1500:
        return {"eligible": False, "reason": "budget"}
    return {"eligible": True, "total": total, "unspent_lost": 1500-total, "reserve_currency": 0}


def charge_gate(*, composure, faces):
    return {"charge_proceeds": characteristic("t.composure", composure, faces)["passed"]}


def suppression(*, composure, faces):
    return {"suppress_after_ranged_hit": not characteristic("t.composure", composure, faces)["passed"]}


def recover(*, minor_injuries, face=None):
    count = _count(minor_injuries)
    return {"minor_injuries": count - int(count > 0 and d6(face) == 6)}


def rally(*, active, allies):
    if not _flag(active):
        return {"permitted": False}
    restored = [k for k, v in allies.items() if _flag(v["panicked"]) and _distance(v["gap"]) <= 8
                and characteristic("t.composure", v["composure"], v["faces"])["passed"]]
    return {"permitted": True, "rallied": restored}


def dive(*, end_of_action, chosen):
    return {"become_suppressed": _flag(end_of_action) and _flag(chosen), "action_cost": 0}


RULES = {"m.legacy_box_profiles": profile, "m.legacy_box_equipment": equipment,
         "m.legacy_box_skill_menu": skill_menu, "m.legacy_box_found": found,
         "m.legacy_box_charge_gate": charge_gate, "m.legacy_box_suppression": suppression,
         "m.legacy_box_recover": recover, "m.legacy_box_rally": rally, "m.legacy_box_dive": dive}
