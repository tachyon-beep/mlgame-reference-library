"""Prepared timing witnesses, scored separately from the natural model exposures."""

from copy import deepcopy
import json

from tests.test_attempts import SMALL, CURIOUS, card, fixture, sleeve
from webgame import attempts, engine
from webgame.catalog import EDITION


def move(s, action):
    return engine.advance(s, s["actor"], action)


def setup(scenario):
    s = fixture("D23", 1, 0, (SMALL, CURIOUS))
    if scenario in ("funded-hand", "unaffordable-hand"):
        s["hands"]["alice"] = [card("beginatthebeginning")]
        s["comfits"]["alice"] = 3 if scenario == "funded-hand" else 2
    elif scenario == "prepaid-sleeve":
        uid = sleeve(s, "beginatthebeginning", "alice")
        s["pieces"][uid]["paid"] = 3
        s["comfits"]["alice"] = 0
    elif scenario == "Shushed visitor":
        s["aspects"][CURIOUS]["shushed"] = True
    elif scenario == "spent visitor":
        s["aspects"][CURIOUS]["composure"] = 0
    return s


def declare(s):
    move(s, attempts._id("try", "B", SMALL))
    move(s, "pass_objection")


def payments(s):
    met = []
    for choice in engine.options(s, "alice"):
        action = choice["id"]
        if not action.startswith("pay:"):
            continue
        temp = deepcopy(s)
        events = move(temp, action)
        check = next(e["data"] for e in events if e["kind"] == "checked")
        if check["gaps"]:
            continue
        data = next(e["data"] for e in events if e["kind"] == "payment")
        spent = int(bool(data["second"])) + 1
        met.append((spent, action))
    return dict(
        legal_clean_payments=len(met),
        minimum_composure=min(met)[0] if met else None,
        representative_payment=min(met)[1] if met else None,
    )


def prepare():
    cases = []
    for name in (
        "absent",
        "funded-hand",
        "prepaid-sleeve",
        "unaffordable-hand",
        "Shushed visitor",
        "spent visitor",
    ):
        s = setup(name)
        declare(s)
        for c in engine.options(s, "alice"):
            if c["id"] == "wake_up":
                continue
            t = deepcopy(s)
            before = t["comfits"]["alice"]
            move(t, c["id"])
            cases.append(
                dict(
                    scenario=name,
                    response=c["id"],
                    paid_now=before - t["comfits"]["alice"],
                    **payments(t),
                )
            )
    s = setup("absent")
    declare(s)
    move(s, "pass_retort")
    events = move(s, attempts._id("pay", "Small", "", "", "", "", ""))
    gap = next(e["data"]["gaps"] for e in events if e["kind"] == "checked")
    again = None
    if gap:
        move(s, "retry")
        declare(s)
        move(s, "pass_retort")
        again = payments(s)
    return dict(
        edition=EDITION, cases=cases, paid_solo_gaps=gap, following_minute=again
    )


if __name__ == "__main__":
    print(json.dumps(prepare(), indent=2))
