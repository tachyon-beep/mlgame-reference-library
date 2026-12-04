"""Deterministic synthetic Alice seat. Only the seat view and offered choices enter choose().

Planning greedily allocates printed capabilities over three stages against passes.
It estimates gear value, but omits future Retorts, panel changes and opponent play.
At the actual Retort/payment windows it uses the public attempt and offered options.
No sampling, opponent hand, referee state or game seed enters the policy.
"""

from functools import lru_cache
from itertools import combinations, product
import json
from urllib.parse import unquote

from webgame.catalog import ASPECTS, CARDS, DOORS
from webgame.common import RIBBON
from webgame.effects import VERSES, gear_caps, name_key, retort_effect

ROWS = ("I", "II", "III", "IV")


def routes(view, door, stage):
    form, live = DOORS[door], view["doors"][door]
    row = ROWS[live["row"] - 1]
    printed = form["rows"][row]
    closed = live["seals"].get(str(stage))
    tight = form["tight_from"]
    return {
        route: stages[stage]
        for route, stages in printed.items()
        if route != closed
        and (
            closed
            or not tight
            or live["row"] <= ROWS.index(tight)
            or route == form["tight_pattern"][stage]
        )
    }


def roster(view, names):
    return tuple(
        (a, view["aspects"][a]["composure"], view["aspects"][a]["flustered"])
        for a in names
        if not view["aspects"][a]["shushed"] and view["aspects"][a]["composure"]
    )


def pockets(view, door, ids):
    return tuple(
        (uid, tuple(gear_caps(p["name"], DOORS[door]["quarter"]).items()))
        for uid in ids
        if (p := view["pieces"].get(uid)) and not p["used"] and not p.get("shushed")
    )


@lru_cache(maxsize=32768)
def cover(required, party, gear, lead=None):
    """Choose up to two contributors, a pocket and at most one foot down."""
    need = dict(required)
    best = None
    for size in (1, 2):
        for pair in combinations(party, size):
            if lead and all(a != lead for a, _, _ in pair):
                continue
            names = tuple(a for a, _, _ in pair)
            skills = [
                [(cap, val) for cap, val in ASPECTS[a].items() if cap in need]
                or [("", 0)]
                for a in names
            ]
            for contribution in product(*skills):
                base = dict.fromkeys(need, 0)
                for cap, val in contribution:
                    if cap:
                        base[cap] += val
                for item, caps in (("", (("", 0),)), *gear):
                    for cap, val in caps:
                        if item and cap not in need:
                            continue
                        missing = {
                            c: max(0, n - base[c] - (val if c == cap else 0))
                            for c, n in required
                        }
                        foot = next(
                            (
                                a
                                for (a, _, flustered), (c, _) in zip(pair, contribution)
                                if not flustered and missing.get(c) == 1
                            ),
                            "",
                        )
                        if foot:
                            missing[contribution[names.index(foot)][0]] -= 1
                        score = (
                            -sum(v > 0 for v in missing.values()),
                            -sum(missing.values()),
                            -bool(foot),
                            -bool(item),
                            -size,
                            min(n for _, n, _ in pair),
                        )
                        if best is None or score > best[0]:
                            best = score, names, item, foot
    return best or ((-len(required), -sum(need.values()), 0, 0, 0, 0), (), "", "")


def plan(view, candidates):
    available = roster(view, ASPECTS)
    bank = [
        uid
        for uid, p in view["pieces"].items()
        if p["owner"] == "alice"
        and p["loc"] == "riverbank"
        and p["kind"] in ("item", "companion")
    ]
    best = None
    for door in candidates:
        form, live = DOORS[door], view["doors"][door]
        kit = pockets(view, door, bank)
        for size in (1, 2, 3) if view["chapter"] else (2,):
            for team in combinations(available, size):
                party, remaining = team, kit
                gaps = steps = feet = 0
                carried = []
                final_lead = ""
                for stage in range(3):
                    score, paid, item, foot = max(
                        (
                            cover(tuple(req.items()), party, remaining)
                            for req in routes(view, door, stage).values()
                        ),
                        key=lambda ans: ans[0],
                    )
                    gaps -= score[0]
                    steps += score[0] == 0
                    feet += bool(foot)
                    final_lead = paid[0] if paid else ""
                    party = tuple(
                        (a, n - (a in paid), tired or a == foot)
                        for a, n, tired in party
                        if n > (a in paid)
                    )
                    if item:
                        carried.append(item)
                        remaining = tuple(
                            entry for entry in remaining if entry[0] != item
                        )
                        if len(carried) == 2:
                            remaining = ()
                points = (
                    form["clean"]
                    + len(live["seals"])
                    + live["tokens"]
                    + bool(form.get("clean_place") or form.get("sentence_place_reward"))
                )
                threats = sum(
                    p["loc"] == door
                    and p["owner"] == "wonderland"
                    and p["kind"] in ("personage", "figure", "companion", "sleeve")
                    for p in view["pieces"].values()
                )
                score = (
                    steps,
                    -gaps,
                    points,
                    -feet,
                    -len(carried),
                    -threats,
                    live["row"],
                    -size,
                )
                if best is None or score > best[0]:
                    best = score, door, [a for a, _, _ in team], carried, final_lead
    return best


def wander(view, options):
    offers = {tuple(json.loads(o["id"])): o["id"] for o in options}
    best = plan(view, view["board"])
    if best:
        score, door, party, _, lead = best
        for action, aid in offers.items():
            op = action[0]
            if op not in ("item", "call"):
                continue
            name = CARDS[action[1]]["name"] if op == "item" else action[2]
            piece = dict(
                name=name,
                owner="alice",
                loc="riverbank",
                used=False,
                kind="item" if op == "item" else "companion",
            )
            augmented = dict(view, pieces={**view["pieces"], "candidate": piece})
            improved = plan(augmented, [door])
            if improved and improved[0][:4] > score[:4]:
                return aid
        final = routes(view, door, 2)
        threats = any(
            p["loc"] == door
            and p["owner"] == "wonderland"
            and not p["used"]
            and p["kind"] in ("sleeve", "personage", "figure", "companion")
            for p in view["pieces"].values()
        )
        for action, aid in offers.items():
            if action[0] != "trimming" or CARDS[action[1]]["name"] != RIBBON:
                continue
            if len(party) < 2 or action[2] != lead or not lead:
                continue
            for cid in view["hand"]:
                card = CARDS[cid]
                if card["kind"] != "retort" or card["price"] > view["comfits"]["alice"]:
                    continue
                effect = retort_effect(
                    card["name"],
                    stage=3,
                    soft=False,
                    lead_caps=ASPECTS[lead],
                    solo=False,
                    heart=active_heart(view, door),
                    pending=threats,
                    verse=False,
                )
                if effect and (
                    threats
                    and effect["op"] == "cancel"
                    or score[0] < 3
                    and (
                        effect["op"] == "satisfy"
                        or any(
                            set(req) & effect.get("caps", {}).keys()
                            for req in final.values()
                        )
                    )
                ):
                    return aid
    for op, condition in (
        ("draw", len(view["hand"]) < 7 and view["deck_sizes"]["alice"]),
        ("gain", view["comfits"]["alice"] < 10),
        ("pass", True),
    ):
        if condition and (op,) in offers:
            return offers[(op,)]


def active_heart(view, door):
    heart = DOORS[door]["heart_from"]
    return bool(heart and view["doors"][door]["row"] > ROWS.index(heart))


def parts(aid):
    return [unquote(p) for p in aid.split(":")]


def night(view, options):
    v, attempt = view["visit"], view.get("attempt", {})
    door, stage = v["door"], v["stage"]
    party, gear = roster(view, v["visitors"]), pockets(view, door, v["kit"])
    choices = [parts(o["id"]) for o in options]
    phase = view["phase"]
    if phase == "visit_action":
        tries = []
        for o, args in zip(options, choices):
            if args[0] == "try":
                req = routes(view, door, stage)[args[1]]
                value = cover(tuple(req.items()), party, gear, args[2])[0]
                ribbon = any(
                    p.get("host") == args[2] and p["name"] == RIBBON
                    for p in view["pieces"].values()
                )
                tries.append(((*value, stage == 2 and ribbon), o["id"]))
        if tries and 6 - v["minute"] >= 3 - stage:
            return max(tries, key=lambda x: x[0])[1]
        slips = [
            (
                view["aspects"][a[1]]["flustered"],
                view["aspects"][a[1]]["composure"],
                o["id"],
            )
            for o, a in zip(options, choices)
            if a[0] == "slip"
        ]
        return max(slips, key=lambda x: x[:2])[2]
    if phase == "visit_gaps":
        recoverable = any(
            cover(tuple(req.items()), party, gear)[0][0] == 0
            for req in routes(view, door, stage).values()
        )
        return "retry" if recoverable and 6 - v["minute"] >= 3 - stage else "concede"
    if phase not in ("visit_retort", "visit_payment"):
        return options[0]["id"]
    lead = attempt["lead"]
    obj = attempt.get("objection") or {}
    req = attempt["requirements"]
    if phase == "visit_retort":
        ordinary = cover(tuple(req.items()), party, gear, lead)[0]
        disruptive = obj.get("op") in (
            "overruled",
            "turned_away",
            "ignore_lessons",
            "ignore_item",
            "suppress_keyed",
            "shush",
            "block_second",
        )
        choices = []
        for o in options:
            if not o["id"].startswith("retort:"):
                continue
            name = o["label"].removeprefix("Voice ")
            effect = retort_effect(
                name,
                stage=stage + 1,
                soft=False,
                lead_caps=ASPECTS[lead],
                solo=len(v["visitors"]) == 1,
                heart=active_heart(view, door),
                pending=bool(obj),
                verse=name_key(obj.get("name", "")) in VERSES,
            )
            if effect["op"] == "cancel":
                raw = routes(view, door, stage)[attempt["route"]]
                good = (
                    disruptive
                    or cover(tuple(raw.items()), party, gear, lead)[0][:2]
                    > ordinary[:2]
                )
            else:
                caps = effect.get("caps", {c: 3 for c in req})
                assisted = cover(
                    tuple(req.items()), party, (("retort", tuple(caps.items())),), lead
                )
                good = ordinary[0] < 0 and assisted[0][0] == 0 and not disruptive
            if good:
                choices.append((int(o["detail"].split()[0]), o["id"]))
        return min(choices, key=lambda x: x[0])[1] if choices else "pass_retort"
    reply = attempt.get("retort") or {}

    def pay_score(args):
        _, first, second, second_cap, pocket, cap, foot = args
        total = dict.fromkeys(req, 0)
        for source, capability in ((lead, first), (second, second_cap), (pocket, cap)):
            if not capability:
                continue
            if not obj.get("cancelled") and (
                obj.get("op") == "suppress_keyed"
                and obj["cap"] == capability
                or obj.get("target") == source
                and (
                    obj.get("op") == "ignore_item"
                    or obj.get("op") == "ignore_lessons"
                    and capability == "Lessons"
                )
            ):
                continue
            if source in ASPECTS:
                n = ASPECTS[source][capability] + (source == foot)
            elif source == "satisfy":
                n = req[capability]
            elif source == "retort":
                n = reply["caps"][capability]
            else:
                n = gear_caps(view["pieces"][source]["name"], DOORS[door]["quarter"])[
                    capability
                ]
            total[capability] += n
        missing = [max(0, n - total[c]) for c, n in req.items()]
        return (
            -sum(bool(n) for n in missing),
            -sum(missing),
            -bool(foot),
            -(bool(pocket) and pocket not in ("satisfy", "retort")),
            -bool(second),
            view["aspects"][second]["composure"] if second else 0,
        )

    return max(options, key=lambda o: pay_score(parts(o["id"])))["id"]


def choose(view, options):
    """Return an offered Alice action ID. Wake Up Early is never a policy move."""
    options = [o for o in options if o["id"] != "wake_up"]
    if not options:
        raise ValueError("Alice has no decision in this projection")
    phase = view["phase"]
    if phase == "wandering":
        return wander(view, options)
    if phase.startswith("visit_"):
        return night(view, options)
    ids = {o["id"] for o in options}
    if phase == "commit":
        draft = view.get("your_selection", {})
        target = draft.get("door")
        best = plan(
            view,
            [target] if target else [d for d in view["board"] if "door/" + d in ids],
        )
        if not best:
            return "decline"
        _, door, team, kit, _ = best
        if not target:
            return "door/" + door
        for prefix, desired, selected in (
            ("aspect/", team, draft["visitors"]),
            ("kit/", kit, draft["kit"]),
        ):
            for uid in desired:
                if uid not in selected and prefix + uid in ids:
                    return prefix + uid
        return "commit"
    if phase == "hand_trim":
        if "submit" in ids:
            return "submit"
        return next(o["id"] for o in options if o["label"].startswith("Discard "))
    return options[0]["id"]
