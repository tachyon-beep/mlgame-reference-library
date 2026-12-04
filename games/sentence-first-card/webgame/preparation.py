"""Wandering actions, prices and hidden preparation in the base game."""

from itertools import combinations
import json
import re

from . import attempts, lifecycle, modifiers
from .catalog import CARDS, DOORS, FIGURES, PROFILES
from .common import RIBBON, choice, emit, spawn_piece

ALICE_PLACES = {
    "Which Way?": ["The Cat’s Bough"],
    "A Hand for Bill": ["Bill’s Chimney"],
    "Sit by Me": ["The Puppy’s Thistle"],
    "A Word in the King’s Ear": ["The King’s Pardon"],
    "A Friend in the Wood": [
        "The Dodo’s Circle",
        "The Top of the Mushroom",
        "The Cat’s Bough",
        "A Place at the Tea-Table",
        "The Duchess’s Arm",
        "The Gryphon’s Rock",
    ],
}
COURT_PLACES = {
    "The Gardeners at Work": "Rose-Garden",
    "A Seat for the Jury": "Jury-Box",
    "Fetch a Footman": "Duchess’s Kitchen",
}


def call_terms(name):
    line = PROFILES[name]["fields"]["Call On"]
    match = re.fullmatch(
        r"(\d+) Comfits? for (?:a bound )?(.+?)(?: at this Door)?\.", line
    )
    return int(match[1]), match[2]


def _printed_offers(s, seat):
    """One offer binds all public/private targets and the exact price before payment."""
    board, pieces = s["board"], s["pieces"]
    bank = [(k, p) for k, p in pieces.items() if p["loc"] == "riverbank"]
    places = [k for k, p in bank if p["kind"] == "place"]
    personages = [(k, p) for k, p in pieces.items() if p["kind"] == "personage"]
    movers = [(k, p) for k, p in pieces.items() if p["kind"] in ("personage", "figure")]
    ready = [a for a, v in s["aspects"].items() if v["composure"] > 0]

    def destinations(piece):
        return [
            d
            for d in board
            if d != piece["loc"] and lifecycle.has_room(s, d, piece["kind"])
        ]

    yield ("pass",), "Pass", 0, "Wandering"
    if seat == "alice":
        for d in board:
            if s["doors"][d]["hints"]:
                for uid in attempts.hint_targets(s, d):
                    yield (
                        ("hint", d, uid),
                        f"Spend a Hint at {d} to reveal {uid}",
                        0,
                        "Hints",
                    )
    if not s["turns"][seat]:
        return
    gain = modifiers.ordinary_amount(s, "ordinary_gain", 2)
    draws = modifiers.ordinary_amount(s, "ordinary_draw", 1)
    yield ("gain",), f"Take {gain} Comfits", 0, "Wandering"
    draw_label = "Draw one card" if draws == 1 else f"Draw {draws} cards"
    yield ("draw",), draw_label, 0, "Wandering"
    for uid, p in pieces.items():
        if p["owner"] != seat:
            continue
        if p["kind"] == "sleeve" and not p.get("rerun"):
            yield (
                ("reclaim", uid),
                f"Take back {p['name']} · {p['loc']} ({uid})",
                0,
                "Up a sleeve",
            )
        if p["kind"] == "place" and (
            (
                seat == "alice"
                and p["loc"] == "riverbank"
                and sum(v["kind"] == "companion" for _, v in bank) < 3
            )
            or (
                seat == "wonderland"
                and p["loc"] in board
                and lifecycle.has_room(s, p["loc"], "companion")
            )
        ):
            price, name = call_terms(p["name"])
            yield (
                ("call", uid, name),
                f"Call on {p['name']} for {name} · {p['loc']}",
                price,
                "Call On",
            )
    sleeves = sum(p["kind"] == "sleeve" and p["owner"] == seat for p in pieces.values())
    for cid in s["hands"][seat]:
        card = CARDS[cid]
        name, kind, price = card["name"], card["kind"], card["price"]
        group = name
        if kind in ("retort", "objection") and sleeves < 3 and not card.get("cannot_prepare"):
            for d in board:
                yield (
                    ("sleeve", cid, d),
                    f"Sleeve {name} at {d}",
                    price,
                    group,
                )
        elif kind == "item":
            yield ("item", cid), f"Set out {name} on the Riverbank", price, group
        elif kind == "trimming":
            if name == RIBBON:
                # During Wandering every Alice is at the Riverbank. The host is
                # chosen before payment and remains the piece's location in state.
                for host in s["aspects"]:
                    yield (
                        ("trimming", cid, host),
                        f"Set out {name} on {host}",
                        price,
                        group,
                    )
            else:
                for d in board:
                    yield ("trimming", cid, d), f"Set out {name} at {d}", price, group
        elif kind == "personage":
            existing = [(k, p) for k, p in personages if p["name"] == name]
            if existing:
                for k, p in existing:
                    if not p["card"] and p["loc"] in board:
                        yield (
                            ("replace", cid, k),
                            f"Replace the {name} token at {p['loc']}",
                            price,
                            group,
                        )
            else:
                for d in board:
                    if lifecycle.has_room(s, d, "personage"):
                        for face in (
                            ("open",) if s.get("open_placement") else ("open", "hidden")
                        ):
                            yield (
                                ("personage", cid, d, face),
                                f"Set out {name} at {d} · {face}",
                                price,
                                group,
                            )
        elif name in ALICE_PLACES:
            for place in ALICE_PLACES[name]:
                for discard in [""] if len(places) < 4 else ["lose", *places]:
                    suffix = (
                        f" in place of {pieces[discard]['name']}"
                        if discard in pieces
                        else " (lose the new Place)"
                        if discard
                        else ""
                    )
                    yield (
                        ("gain_place", cid, place, discard),
                        f"{name} · gain {place}{suffix}",
                        price,
                        group,
                    )
        elif name in COURT_PLACES:
            place = COURT_PLACES[name]
            for d in board:
                if lifecycle.has_room(s, d, "place"):
                    yield (
                        ("court_place", cid, d, place),
                        f"{name} · place {place} at {d}",
                        price,
                        group,
                    )
        elif name == "What Is the Use of a Book?":
            for d, e in combinations(
                [k for k in board if s["doors"][k]["hints"] < 2], 2
            ):
                yield (
                    ("two_hints", cid, d, e),
                    f"{name} · Hints at {d} and {e}",
                    price,
                    group,
                )
        elif name == "“All Must Have Prizes”":
            yield ("prizes", cid), f"Play {name} · gain 3 Comfits", price, group
        elif name == "“Mary Ann!”":
            for k, p in personages:
                for d in destinations(p):
                    yield (
                        ("mary", cid, k, d),
                        f"{name} · move {p['name']} to {d}",
                        price,
                        group,
                    )
    if seat == "alice":
        for a in ready:
            for d in board:
                targets = attempts.hint_targets(s, d)
                if s["doors"][d]["hints"] < 2:
                    targets = ["hint", *targets]
                for t in targets:
                    label = "take a Hint" if t == "hint" else "reveal " + t
                    yield ("peek", d, a, t), f"{a} Peeks at {d} · {label}", 0, "Peek"
            for k, p in pieces.items():
                if p["owner"] == "wonderland" and p["kind"] in (
                    "figure",
                    "companion",
                    "trimming",
                ):
                    yield (
                        ("shoo", a, k),
                        f"{a} shoos {p['name']} at {p['loc']} ({k})",
                        3,
                        "Shoo",
                    )
        for a, v in s["aspects"].items():
            if v["composure"] < 3:
                yield ("rest", a), f"Sit Down a Moment · {a}", 1, "Sit Down a Moment"
    else:
        for d in s["hall"][:2]:
            yield ("open", d), f"Open {d} · {DOORS[d]['name']}", 1, "Open a Door"
        for d in board:
            door, spec = s["doors"][d], DOORS[d]
            if (
                door["row"] > 1
                and not s["clock_used"]
                and not any(modifiers.active_panels(s, "bar_rewind", (d,)))
            ):
                yield (
                    ("rewind", d),
                    f"Put the Clock Back at {d}",
                    1,
                    "Put the Clock Back",
                )
            if any(
                p["kind"] == "place" and p["loc"] == d for p in pieces.values()
            ) and lifecycle.has_room(s, d, "figure"):
                for name in FIGURES:
                    yield (
                        ("hire", d, name),
                        f"Send for {name} at {d}",
                        2,
                        "Send For a Figure",
                    )
            if d.startswith("D"):
                tight = (
                    door["row"]
                    >= ("I", "II", "III", "IV").index(spec["tight_from"]) + 1
                )
                for stage in range(3):
                    if str(stage) in door["seals"]:
                        continue
                    for keep, close in [("A", "B"), ("B", "A")]:
                        if not tight or spec["tight_pattern"][stage] == keep:
                            yield (
                                ("seal", d, str(stage), close),
                                f"{d} · close {close} at stage {stage + 1}; keep {keep} open",
                                0,
                                "Invent a Rule",
                            )
        for k, p in movers:
            for d in destinations(p):
                yield (
                    ("move", k, d),
                    f"Send {p['name']} from {p['loc']} to {d} ({k})",
                    2 if p["kind"] == "personage" else 1,
                    "Send Round",
                )
        for k, p in personages:
            if p["temper"]:
                for n in range(1, min(2, p["temper"]) + 1):
                    yield (
                        ("soothe", k, n),
                        f"Soothe {p['name']} by {n} at {p['loc']}",
                        1,
                        "Soothe",
                    )
            else:
                yield ("excuse", k), f"Excuse {p['name']} from {p['loc']}", 1, "Excuse"


def offers(s, seat):
    for args, label, printed, group in _printed_offers(s, seat):
        op = args[0]
        if op in ("pass", "hint"):
            yield args, label, printed, group
            continue
        tags = {op, "wandering"}
        if printed > 0:
            tags.add("paid_wandering")
        targets = {a for a in args[1:] if a in s["doors"]}
        pieces = [a for a in args[1:] if a in s["pieces"]]
        targets.update(s["pieces"][uid]["loc"] for uid in pieces)
        cid = args[1] if len(args) > 1 and args[1] in CARDS else None
        if cid:
            card = CARDS[cid]
            if op == "sleeve":
                tags.update(("plan", "prepare", "prepare_" + card["kind"]))
                if card["text"].startswith("Verse."):
                    tags.add("prepare_verse")
            elif card["kind"] == "daytime":
                tags.update(("plan", "daytime"))
        cost, _ = modifiers.price(
            s, seat, printed, tags, targets, card=cid, piece=pieces[0] if pieces else None
        )
        yield args, label, cost, group


def choices(s, seat):
    if seat != s["actor"]:
        return []
    result = []
    for args, label, price, group in offers(s, seat):
        if price <= s["comfits"][seat]:
            action = choice(
                json.dumps(args, ensure_ascii=False, separators=(",", ":")),
                label,
                f"{price} Comfit" + ("s" if price != 1 else ""),
            )
            result.append(action | {"group": group})
    return result


def apply(s, seat, action_id):
    args = json.loads(action_id)
    op, *a = args
    _, label, price, _ = next(
        offer for offer in offers(s, seat) if list(offer[0]) == args
    )
    pieces = s["pieces"]
    if op == "hint":
        attempts.spend_hint(s, *a)
        return
    if op == "pass":
        lifecycle.after_turn(s, seat, passed=True)
        return
    s["comfits"][seat] -= price
    cid = a[0] if a and a[0] in CARDS else None
    known = cid in s["known_hand"]
    if cid:
        s["hands"][seat].remove(cid)
        if known:
            s["known_hand"].remove(cid)
        if CARDS[cid]["kind"] == "daytime":
            s["discards"][seat].append(cid)
    public = label
    if op == "gain":
        gain = modifiers.ordinary_amount(s, "ordinary_gain", 2)
        s["comfits"][seat] = min(12, s["comfits"][seat] + gain)
    elif op == "draw":
        lifecycle.draw(s, seat, modifiers.ordinary_amount(s, "ordinary_draw", 1))
    elif op == "open":
        s["hall"].remove(a[0])
        lifecycle.enter_door(s, a[0])
    elif op == "sleeve":
        uid = spawn_piece(
            s,
            CARDS[cid]["name"],
            "sleeve",
            seat,
            a[1],
            known=known,
            card=cid,
            paid=price,
        )
        public = (
            f"Sleeved {CARDS[cid]['name'] if known else 'a Notion'} at {a[1]} ({uid})"
        )
    elif op == "reclaim":
        p = pieces.pop(a[0])
        k = p["card"]
        s["hands"][seat].append(k)
        if p["known"]:
            s["known_hand"].append(k)
        public = f"Took back {p['name'] if p['known'] else 'a Notion'} from {p['loc']} ({a[0]})"
    elif op == "call":
        spawn_piece(s, a[1], "companion", seat, pieces[a[0]]["loc"])
    elif op in ("item", "trimming", "personage"):
        loc = "riverbank" if op == "item" else a[1]
        visible = op != "personage" or a[2] == "open"
        uid = spawn_piece(s, CARDS[cid]["name"], op, seat, loc, known=visible, card=cid)
        if not visible:
            public = f"Set out a face-down Personage at {loc} ({uid})"
    elif op == "replace":
        pieces[a[1]]["card"] = cid
        if not pieces[a[1]]["known"]:
            public = f"Replaced the Personage token at {pieces[a[1]]['loc']} ({a[1]})"
    elif op == "gain_place":
        lifecycle.gain_place(s, a[1], a[2] if a[2] in pieces else None)
    elif op == "court_place":
        spawn_piece(s, a[2], "place", seat, a[1], permanent=True)
    elif op == "two_hints":
        for d in a[1:]:
            s["doors"][d]["hints"] += 1
    elif op == "prizes":
        s["comfits"][seat] = min(12, s["comfits"][seat] + 3)
    elif op in ("move", "mary"):
        k, d = a[-2:]
        p = pieces[k]
        p["loc"] = d
        if not p["known"]:
            public = f"{'Mary Ann! moves' if op == 'mary' else 'Moved'} the hidden Personage ({k}) to {d}"
    elif op == "peek":
        attempts.paid_peek(s, *a)
    elif op == "shoo":
        s["aspects"][a[0]]["composure"] -= 1
        lifecycle.remove_piece(s, a[1])
    elif op == "rest":
        s["aspects"][a[0]]["composure"] += 1
    elif op == "rewind":
        s["doors"][a[0]]["row"] -= 1
        s["clock_used"] = True
    elif op == "hire":
        spawn_piece(s, a[1], "figure", seat, a[0])
    elif op == "seal":
        s["doors"][a[0]]["seals"][a[1]] = a[2]
    elif op == "soothe":
        p = pieces[a[0]]
        p["temper"] -= a[1]
        if not p["known"]:
            public = f"Soothed hidden Personage {a[0]} by {a[1]} at {p['loc']}"
    elif op == "excuse":
        lifecycle.remove_piece(s, a[0])
    else:
        raise ValueError("Unknown Wandering action")
    attachment = (
        {"host": a[1], "piece": uid, "card": cid}
        if op == "trimming" and CARDS[cid]["name"] == RIBBON
        else {}
    )
    emit(s, "wandering", public, seat=seat, action=op, price=price, **attachment)
    lifecycle.after_turn(s, seat)
