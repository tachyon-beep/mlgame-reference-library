"""Deterministic synthetic Wonderland reader. Inputs are its projection and offered choices.

The pressure estimate treats flexible capabilities independently, omits hypothetical
Retorts and foot-down bonuses, and does not simulate future play. Trial selection
compares fixed parties across the printed stages without forecasting future kit.
"""

import json
from itertools import combinations

from webgame.catalog import ASPECTS, CARDS, DOORS
from webgame.effects import gear_caps, requirements_after


ROWS = ("", "I", "II", "III", "IV")


def _stakes(view, door):
    live = view["doors"][door]
    spec = DOORS[door]
    due = spec["sentence_row"] == ROWS[live["row"]]
    return spec["clean"] + len(live["seals"]) + (live["tokens"] if due else 0)


def _heart(view, door):
    return DOORS[door]["heart_from"] in ROWS[1 : view["doors"][door]["row"] + 1]


def _trial(view, door):
    ready = [name for name, alice in view["aspects"].items() if alice["composure"]]
    rows = DOORS[door]["rows"]["I"]["single"]
    ranks = []
    for party in combinations(ready, min(3, len(ready))):
        missing = [
            sum(
                max((ASPECTS[name].get(cap, 0) for name in party), default=0) < value
                for cap, value in stage.items()
            )
            for stage in rows
        ]
        ranks.append((sum(bool(n) for n in missing), sum(missing)))
    return min(ranks)


def _pressure(view, needs):
    visit = view["visit"]
    party = [
        ASPECTS[name]
        for name in visit["visitors"]
        if view["aspects"][name]["composure"] and not view["aspects"][name]["shushed"]
    ]
    kit = [view["pieces"][uid] for uid in visit["kit"] if uid in view["pieces"]]
    items = [
        gear_caps(piece["name"], DOORS[visit["door"]]["quarter"])
        for piece in kit
        if not piece["used"] and not piece.get("shushed")
    ]
    pressure = 0
    for cap, value in needs.items():
        best = sorted((a.get(cap, 0) for a in party), reverse=True)
        pocket = max((item.get(cap, 0) for item in items), default=0)
        if sum(best[:2]) + pocket < value:
            pressure += 10
        elif max(best[:1] + [pocket]) < value:
            pressure += 3
        else:
            pressure += 1
    return pressure


def _object(view, option, rank):
    if option["id"] == "pass_objection":
        return (0,)
    label = option["label"].split(" · ")[1:]
    effect = label[0]
    requirements = view["attempt"]["requirements"]
    door = view["visit"]["door"]
    if effect.startswith("End the Try"):
        retreat = DOORS[door]["heart_from"] == ROWS[view["doors"][door]["row"]] and any(
            p["kind"] == "personage"
            and p["loc"] == door
            and p["temper"] == 2
            and not p["peeve"]
            for p in view["pieces"].values()
        )
        value = 6 if retreat else 15
    elif effect == "turned away":
        value = 14
    elif effect in (
        "raise",
        "insist",
        "heart insist",
        "exchange",
        "replace",
        "pepper",
        "pigeon",
    ):
        printed = {"op": effect.replace(" ", "_")}
        if effect in ("raise", "insist", "heart insist", "exchange", "replace"):
            printed["cap"] = label[1]
        if effect in ("raise", "insist"):
            printed["value"] = int(label[2])
        elif effect in ("exchange", "replace"):
            printed["other"] = label[2]
        elif effect == "pigeon" and len(label) > 1:
            printed["value"] = int(label[1])
        changed = requirements_after(requirements, printed, heart=_heart(view, door))
        value = _pressure(view, changed) - rank
    else:
        value = {
            "shush": 5,
            "ignore lessons": 3,
            "ignore item": 3,
            "block second": 2,
            "rule42": 2,
            "tea": 1,
            "lose coin": 1,
        }.get(effect, 0)
    if rank >= 10 and value < 10:
        value = 0
    if value <= 0:
        return (-1,)
    _, origin, _, cost, *_ = option["id"].split(":")
    return (value, origin == "sleeve", -int(cost))


def _day(view, option):
    op, *args = json.loads(option["id"])
    cost = int(option["detail"].split()[0])
    board = view["board"]
    if op == "sleeve":
        card, door = args
        name = CARDS[card]["name"]
        if name == "Overruled!" and not _heart(view, door):
            return (-1,)
        if any(
            p["kind"] == "sleeve" and p["loc"] == door and p["owner"] == "wonderland"
            for p in view["pieces"].values()
        ):
            return (-1,)
        return (8, _stakes(view, door), -board.index(door), name == "Overruled!", -cost)
    if op in ("personage", "hire", "call"):
        door = (
            args[1]
            if op == "personage"
            else args[0]
            if op == "hire"
            else view["pieces"][args[0]]["loc"]
        )
        return (7, _stakes(view, door), -board.index(door), -cost)
    if op in ("prizes", "gain") and view["comfits"]["wonderland"] < 8:
        return (5, op == "prizes")
    if op == "draw" and len(view["hand"]) < 7 and view["deck_sizes"]["wonderland"]:
        return (4,)
    return (1,) if op == "pass" else (-1,)


def choose(view, options):
    """Return one legal action ID for a pending Wonderland decision."""
    available = [o for o in options if o["id"] != "wake_up"]
    if not available:
        raise ValueError("No pending Wonderland decision")
    phase = view["phase"]
    if phase == "wandering":
        return max(available, key=lambda o: _day(view, o))["id"]
    if phase == "visit_objection":
        pressure = _pressure(view, view["attempt"]["requirements"])
        return max(available, key=lambda o: _object(view, o, pressure))["id"]

    def score(option):
        action = option["id"]
        op, _, tail = action.partition("/")
        if op in ("book", "admit"):
            if op == "book":
                return _trial(view, tail)
            routes = DOORS[tail]["rows"]["I"].values()
            burden = sum(
                min(sum(route[i].values()) for route in routes) for i in range(3)
            )
            return (burden, DOORS[tail]["sentence"])
        if op == "shut":
            return (-sum(_stakes(view, d) for d in tail.split(",")),)
        if op in ("figure", "place", "assign", "award"):
            door = tail.split("/")[-1] if op == "award" else tail.split("/")[0]
            if door == "offstage":
                return (0,)
            stationed = sum(
                p["loc"] == door and p["owner"] == "wonderland"
                for p in view["pieces"].values()
            )
            return (2, _stakes(view, door) - stationed, -view["board"].index(door))
        if phase == "hand_trim":
            return (
                3
                if action == "submit"
                else 2
                if option["label"].startswith("Discard ")
                else 0,
            )
        if phase == "visit_consider":
            return (int(action.split(":")[-1]),)
        return (0,)

    return max(available, key=score)["id"]
