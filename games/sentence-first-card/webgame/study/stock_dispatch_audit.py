"""Exercise one legal use of each deck copy and public profile in the selected Alice edition.

Run from the repository root with python -m webgame.study.stock_dispatch_audit.
These composed positions cover activation and dispatch. They do not enumerate every timing interaction.
"""

import json
from collections import Counter
from copy import deepcopy
from urllib.parse import unquote

from tests.test_attempts import CURIOUS, POLITE, TALL, fixture
from tests.test_lifecycle import position
from webgame import referees
from webgame.catalog import CARDS, CONTENT_HASH, DOORS, EDITION, PROFILES

# Use the same adjudicator and piece constructor as a newly created match on this table.
engine = referees.DEFAULT
lifecycle = engine.lifecycle
spawn_piece = lifecycle.spawn_piece


def advance(s, action):
    return engine.advance(s, s["actor"], action)


def matching(s, predicate):
    return next(
        (c["id"] for c in engine.options(s, s["actor"]) if predicate(c["id"])), None
    )


def parts(action):
    return tuple(unquote(part) for part in action.split(":"))


def prep_position(seat):
    s = position([("D04", 1), ("D17", 1)])
    s.update(actor=seat, phase="wandering", _events=[])
    s["comfits"][seat] = 7
    s["hands"][seat] = []
    return s


def prep_action(s, predicate):
    return matching(s, lambda a: a.startswith("[") and predicate(json.loads(a)))


def deploy(cid, card):
    s = prep_position(card["side"])
    s["hands"][card["side"]] = [cid]
    if card["name"] == "“Mary Ann!”":
        spawn_piece(s, "The Queen of Hearts", "personage", "wonderland", "D04")
    action = prep_action(s, lambda a: len(a) > 1 and a[1] == cid and a[0] != "sleeve")
    if action is None:
        return False
    args = json.loads(action)
    ev = advance(s, action)
    assert cid not in s["hands"][card["side"]]
    if card["kind"] == "daytime":
        assert cid in s["discards"][card["side"]]
        if args[0] in ("gain_place", "court_place"):
            place, dest = (
                (args[2], "riverbank")
                if args[0] == "gain_place"
                else (args[3], args[2])
            )
            assert any(
                p["name"] == place and p["loc"] == dest for p in s["pieces"].values()
            )
        elif args[0] == "two_hints":
            assert all(s["doors"][d]["hints"] == 1 for d in args[2:])
        elif args[0] == "mary":
            assert s["pieces"][args[2]]["loc"] == args[3]
        elif args[0] == "prizes":
            assert s["comfits"]["wonderland"] == 10
        else:
            raise ValueError(f"Unrecognised daytime effect {args}")
    else:
        assert any(p["card"] == cid for p in s["pieces"].values())
    return any(
        e["kind"] == "wandering" and e["data"]["action"] == json.loads(action)[0]
        for e in ev
    )


def positions():
    # Distinct printed stages and quarters, a heart on its active row, a second
    # target Door, multiple ready members and carried gear. No out-of-window invocation.
    for door, row in [
        ("D01", 1),
        ("D17", 1),
        ("D04", 1),
        ("D13", 1),
        ("D17", 3),
        ("D07", 1),
    ]:
        for stage in range(3):
            for route in DOORS[door]["rows"][("I", "II", "III")[row - 1]]:
                s = fixture(door, row, stage, (TALL, CURIOUS, POLITE))
                lifecycle._put_door(s, "D05", 1)
                s["hands"] = {"alice": [], "wonderland": []}
                s["comfits"] = {"alice": 12, "wonderland": 12}
                s["visit"]["kit"] = [
                    spawn_piece(
                        s, "A Cake Marked “EAT ME”", "item", "alice", "riverbank"
                    )
                ]
                tr = matching(s, lambda a: parts(a) == ("try", route, TALL))
                if tr:
                    yield s, tr


def close_bargain(s):
    if s["phase"] == "visit_bargain":
        advance(s, matching(s, lambda a: a.startswith("bargain:")))


def night_use(kind, name, cid=None):
    for s, tr in positions():
        if kind == "objection" and cid == "c07-3":
            spawn_piece(
                s, "The White Rabbit", "personage", "wonderland", "D05", temper=2
            )
        if kind in ("personage", "figure", "bound"):
            source = spawn_piece(
                s,
                name,
                "companion" if kind == "bound" else kind,
                "wonderland",
                s["visit"]["door"],
                card=cid or "",
            )
        elif kind in ("item", "carried"):
            source = spawn_piece(
                s,
                name,
                "item" if kind == "item" else "companion",
                "alice",
                "riverbank",
                card=cid or "",
            )
            s["visit"]["kit"] = [source]
        elif kind == "retort":
            s["hands"]["alice"] = [cid]
            s["hands"]["wonderland"] = [
                "c06-3"
            ]  # Father William is a Verse eligible on these opening rows.
        else:
            source = cid
            s["hands"]["wonderland"] = [cid]
        advance(s, tr)
        if kind in ("item", "carried"):
            advance(s, "pass_objection")
            advance(s, "pass_retort")
            pay = matching(s, lambda a: a.startswith("pay:") and parts(a)[4] == source)
            if pay:
                ev = advance(s, pay)
                return any(
                    e["kind"] == "payment" and e["data"]["pocket"] == source for e in ev
                )
        elif kind == "retort":
            obj = matching(s, lambda a: a.startswith("object:hand:c06-3:"))
            advance(s, obj or "pass_objection")
            action = matching(s, lambda a: parts(a) == ("retort", "hand", cid))
            if action:
                ev = advance(s, action)
                resolution = s["attempt"]["retort"]["op"]
                if resolution == "cancel":
                    assert s["attempt"]["objection"]["cancelled"]
                else:
                    pocket = "satisfy" if resolution == "satisfy" else "retort"
                    pay = matching(
                        s, lambda a: a.startswith("pay:") and parts(a)[4] == pocket
                    )
                    assert pay, f"{name} supplied no allocation"
                    paid = advance(s, pay)
                    assert any(
                        e["kind"] == "payment" and e["data"]["pocket"] == pocket
                        for e in paid
                    )
                return any(
                    e["kind"] == "retort" and e["data"]["name"] == name for e in ev
                )
        else:
            action = matching(
                s, lambda a: a.startswith("object:") and parts(a)[2] == source
            )
            if action:
                ev = advance(s, action)
                close_bargain(s)
                advance(s, "pass_retort")
                if s["phase"] == "visit_consider":
                    resolved = advance(s, "soothe_amount:2")
                    assert any(
                        e["kind"] == "soothed" and e["data"]["amount"] == 2
                        for e in resolved
                    )
                return any(
                    e["kind"] == "objection" and e["data"]["name"] == name for e in ev
                )
    return False


def public_profile(name, p):
    if p["kind"] == "place":
        seat = "alice" if p["heading"].startswith("ALICE") else "wonderland"
        s = prep_position(seat)
        source = spawn_piece(
            s, name, "place", seat, "riverbank" if seat == "alice" else "D04"
        )
        a = prep_action(s, lambda args: args[0] == "call" and args[1] == source)
        if a:
            helper = json.loads(a)[2]
            advance(s, a)
            return helper in PROFILES and any(
                q["kind"] == "companion" and q["name"] == helper
                for q in s["pieces"].values()
            )
        return False
    if p["kind"] == "companion":
        return night_use(
            "carried" if p["heading"].startswith("ALICE") else "bound", name
        )
    return night_use(p["kind"], name)


def printed_choices():
    """Record the target outcomes, so a later change in the allowed amounts is visible."""
    s = fixture("D17", row=1, stage=0, party=(TALL, CURIOUS, POLITE))
    lifecycle._put_door(s, "D05", 1)
    target = spawn_piece(
        s, "The White Rabbit", "personage", "wonderland", "D05", temper=2
    )
    s["hands"]["wonderland"] = ["c07-1", "c07-3"]
    advance(s, matching(s, lambda a: parts(a) == ("try", "A", TALL)))
    outcomes = []
    for c in engine.options(s, "wonderland"):
        if c["id"].startswith("object:hand:c07-3:"):
            branch = deepcopy(s)
            advance(branch, c["id"])
            advance(branch, "pass_retort")
            if branch["phase"] == "visit_payment":
                outcomes.append(branch["pieces"][target]["temper"])
            for amount in engine.options(branch, "wonderland"):
                if amount["id"].startswith("soothe_amount:"):
                    resolved = deepcopy(branch)
                    advance(resolved, amount["id"])
                    outcomes.append(resolved["pieces"][target]["temper"])
    assert outcomes == ([0] if engine is referees.legacy else [2, 1, 0]), outcomes
    advance(s, matching(s, lambda a: a.startswith("object:hand:c07-1:")))
    tea = []
    for c in engine.options(s, "alice"):
        if c["id"].startswith("bargain:"):
            branch = deepcopy(s)
            advance(branch, c["id"])
            ev = advance(branch, "pass_retort")
            req = next(
                e["data"]["requirements"] for e in ev if e["kind"] == "requirements"
            )
            tea.append((c["id"], req["Manners"], branch["doors"]["D05"]["row"]))
    return {
        "consider_remaining_temper_from_two": outcomes,
        "tea_choice_manners_and_other_row": tea,
    }


def audit():
    by_kind = Counter()
    failed = []
    for cid, c in CARDS.items():
        kind = c["kind"]
        ok = kind in ("objection", "retort") or deploy(cid, c)
        if ok and kind in ("item", "personage", "objection", "retort"):
            ok = night_use(kind, c["name"], cid)
        if ok:
            by_kind[kind] += 1
        else:
            failed.append(cid)
    profiles = {name: public_profile(name, p) for name, p in PROFILES.items()}
    return {
        "alice": EDITION,
        "referee": engine.BUILD,
        "stock_sha256": CONTENT_HASH,
        "deck_distinct_names": len({c["name"] for c in CARDS.values()}),
        "deck_copy_dispatch": dict(sorted(by_kind.items())),
        "unexercised_deck_copies": failed,
        "profile_dispatch": dict(
            Counter(PROFILES[n]["kind"] for n, ok in profiles.items() if ok)
        ),
        "unexercised_profiles": [n for n, ok in profiles.items() if not ok],
        **printed_choices(),
    }


if __name__ == "__main__":
    result = audit()
    print(json.dumps(result, indent=2))
    raise SystemExit(
        bool(result["unexercised_deck_copies"] or result["unexercised_profiles"])
    )
