"""ALICE 0001 main-game and prologue visits. Each command crosses one real choice window."""

from itertools import product
from urllib.parse import quote

from .catalog import ASPECTS, CARDS, DOORS
from .common import RIBBON, choice, emit
from . import effects

ROMAN = ("I", "II", "III", "IV")
STAGES = ("Find the Way In", "Make Sense of It", "Have the Last Word")


def _phase(s, name, actor):
    s["phase"] = "visit_" + name
    s["actor"] = actor


def hint_targets(s, door_id):
    return [
        uid
        for uid, p in s["pieces"].items()
        if p["loc"] == door_id
        and p["kind"] in ("personage", "sleeve")
        and not p["known"]
    ]


def reveal(s, uid, by_alice=True):
    p = s["pieces"][uid]
    if p["known"]:
        return
    p["known"] = True
    emit(
        s,
        "reveal",
        f"{p['name']} is now public.",
        door=p["loc"],
        piece=uid,
        name=p["name"],
        by_alice=by_alice,
    )


def spend_hint(s, door_id, uid):
    d = s["doors"][door_id]
    if d["hints"] < 1 or uid not in hint_targets(s, door_id):
        raise ValueError("The Hint needs an unknown identity at that Door.")
    d["hints"] -= 1
    emit(s, "hint_spent", "Alice spends a Hint.", door=door_id, target=uid)
    reveal(s, uid)


def peeve(s, door, event):
    for uid, person in s["pieces"].items():
        if (
            person["loc"] != door
            or person["kind"] != "personage"
            or person["peeve"]
            or person["temper"] >= 3
        ):
            continue
        if effects.PEEVES.get(effects.name_key(person["name"])) != event:
            continue
        reveal(s, uid, by_alice=False)
        person["peeve"] = True
        person["temper"] += 1
        emit(
            s,
            "peeve",
            f"{person['name']} takes offence.",
            door=door,
            piece=uid,
            cause=event,
            temper=person["temper"],
        )
        if person["temper"] == 3:
            old = s["doors"][door]["row"]
            s["doors"][door]["row"] = max(1, old - 1)
            pending = (s.get("attempt") or {}).get("objection") or {}
            if pending.get("source") == uid:
                pending["cancelled"] = True
            emit(
                s,
                "tantrum",
                f"{person['name']} throws a tantrum.",
                door=door,
                piece=uid,
                old_row=old,
                row=s["doors"][door]["row"],
            )


def _ready(s, member):
    a = s["aspects"][member]
    return a["composure"] > 0 and not a.get("shushed", False)


def paid_peek(s, door_id, aspect_name, target):
    """A paid daytime or night Peek. Its target was fixed before the Rabbit's Peeve."""
    d = s["doors"][door_id]
    if not _ready(s, aspect_name) or (target == "hint" and d["hints"] >= 2):
        raise ValueError("That Peek is unavailable.")
    if target != "hint" and target not in hint_targets(s, door_id):
        raise ValueError("That target is already known or unavailable.")
    s["aspects"][aspect_name]["composure"] -= 1
    emit(
        s,
        "peek_paid",
        f"{aspect_name} spends one Composure to Peek.",
        door=door_id,
        target=target,
        payer=aspect_name,
    )
    peeve(s, door_id, "peek")
    if target == "hint":
        d["hints"] += 1
        emit(s, "hint_gained", "Alice takes a Hint.", door=door_id, hints=d["hints"])
    elif not s["pieces"][target]["known"]:
        reveal(s, target)


def _routes(s):
    v = s["visit"]
    code, stage = v["door"], v["stage"]
    door, form = s["doors"][code], DOORS[code]
    row = ROMAN[door["row"] - 1]
    printed = form["rows"][row]
    closed = door["seals"].get(str(stage))
    if closed:
        return [route for route in printed if route != closed]
    if form.get("tight_from") and door["row"] >= ROMAN.index(form["tight_from"]) + 1:
        return [form["tight_pattern"][stage]]
    return list(printed)


def _base(s):
    v, attempt = s["visit"], s["attempt"]
    if attempt["soft"]:
        return effects.SOFT_SPOTS[effects.name_key(attempt["soft_name"])]
    code = v["door"]
    return DOORS[code]["rows"][ROMAN[s["doors"][code]["row"] - 1]][attempt["route"]][
        v["stage"]
    ]


def _active_heart(s):
    code = s["visit"]["door"]
    form = DOORS[code]
    return bool(
        form.get("heart_from")
        and s["doors"][code]["row"] >= ROMAN.index(form["heart_from"]) + 1
    )


def _objection(s):
    return s["attempt"].get("objection") or {}


def requirements(s):
    obj = _objection(s)
    if obj.get("cancelled"):
        return dict(_base(s))
    return effects.requirements_after(_base(s), obj, heart=_active_heart(s))


def _gear(s):
    v, out = s["visit"], {}
    code = v["door"]
    for uid in v["kit"]:
        p = s["pieces"].get(uid)
        if not p or p["used"] or p.get("shushed"):
            continue
        if (
            code == "D02"
            and s["doors"][code]["row"] >= 2
            and v["stage"] == 0
            and not s["attempt"]["soft"]
            and p["kind"] == "item"
        ):
            continue
        out[uid] = effects.gear_caps(p["name"], DOORS[code]["quarter"])
    return out


def _context(s):
    a, v = s["attempt"], s["visit"]
    lead = a["lead"]
    code = v["door"]
    party = {m: ASPECTS[m] for m in v["visitors"]}
    eligible = {m: caps for m, caps in party.items() if _ready(s, m)}
    others = {m: caps for m, caps in eligible.items() if m != lead}
    gear = _gear(s)
    return dict(
        stage=v["stage"] + 1,
        soft=bool(a["soft"]),
        quarter=DOORS[code]["quarter"],
        heart=_active_heart(s),
        lead_caps=ASPECTS[lead],
        visitors=party,
        eligible_visitors=eligible,
        second_caps={c for caps in others.values() for c in caps},
        gear=gear,
        shush={**others, **gear},
        other_doors=_advance_targets(s),
        heated_persons=[
            uid
            for uid, p in s["pieces"].items()
            if p["loc"] in s["board"]
            and p["loc"] != code
            and p["kind"] == "personage"
            and p["temper"] > 0
        ],
        alice_coins=s["comfits"]["alice"],
    )


def _advance_targets(s):
    v = s["visit"]
    return [
        code
        for code in s["board"]
        if code != v["door"]
        and DOORS[code].get("sentence_row")
        and s["doors"][code]["row"] < ROMAN.index(DOORS[code]["sentence_row"]) + 1
    ]


def _voice_sources(s, seat):
    v = s["visit"]
    if s["chapter"] == 0:
        return
    if seat == "alice" or not v["hand_notion"]:
        for card in s["hands"][seat]:
            if CARDS[card]["kind"] != ("retort" if seat == "alice" else "objection"):
                continue
            yield ("hand", card, card, CARDS[card]["price"] + int(seat == "wonderland"))
    for uid, p in s["pieces"].items():
        if (
            p["owner"] == seat
            and p["loc"] == v["door"]
            and p["kind"] == "sleeve"
            and CARDS[p["card"]]["kind"]
            == ("retort" if seat == "alice" else "objection")
        ):
            yield ("sleeve", uid, p["card"], 0)


def _id(*args):
    return ":".join(quote(str(arg), safe="") for arg in args)


def _off(op, args, label, detail=""):
    return choice(_id(op, *args), label, detail), op, args


def _hint_actions(s):
    code = s["visit"]["door"]
    if s["doors"][code]["hints"]:
        for uid in hint_targets(s, code):
            p = s["pieces"][uid]
            yield _off("hint", (uid,), f"Spend a Hint on {p['kind']} {uid}")


def _visit_actions(s):
    v = s["visit"]
    available = [m for m in v["visitors"] if _ready(s, m)]
    for route in _routes(s):
        for m in available:
            yield _off("try", (route, m), f"Try {route} with {m}", STAGES[v["stage"]])
    if s["chapter"]:
        for uid, p in s["pieces"].items():
            if (
                p["loc"] == v["door"]
                and p["known"]
                and p["kind"] in ("figure", "personage")
                and p.get("temper", 0) < 3
                and effects.name_key(p["name"]) in effects.SOFT_SPOTS
            ):
                for m in available:
                    yield _off(
                        "soft", (uid, m), f"Work {p['name']}’s soft spot with {m}"
                    )
        d = s["doors"][v["door"]]
        for target in (["hint"] if d["hints"] < 2 else []) + hint_targets(s, v["door"]):
            for m in s["aspects"]:
                if _ready(s, m):
                    label = (
                        "gain a Hint"
                        if target == "hint"
                        else f"reveal {s['pieces'][target]['kind']} {target}"
                    )
                    yield _off("peek", (m, target), f"Peek with {m} · {label}")
    for m in v["visitors"]:
        yield _off("slip", (m,), f"Slip Away · fluster {m}")


def _effect_label(effect):
    if effect["op"] == "overruled":
        return "End the Try after payment if the heart is still active"
    return " · ".join(
        str(effect[key])
        for key in ("op", "cap", "other", "value", "target")
        if key in effect
    ).replace("_", " ")


def _objection_actions(s):
    yield _off("pass_objection", (), "Pass on the Objection")
    v = s["visit"]
    if not v["objections"]:
        return
    sources = []
    for uid, p in s["pieces"].items():
        if p["loc"] != v["door"] or p["used"] or p["owner"] != "wonderland":
            continue
        key = effects.name_key(p["name"])
        if p["kind"] == "personage" and p["temper"] < 3:
            sources.append(("piece", uid, p["name"], 2, False))
            if p["temper"] <= 1:
                sources.append(("piece", uid, p["name"], 1, True))
        elif p["kind"] == "companion" or p["kind"] == "figure":
            price = effects.FIGURE_COST.get(key, 1)
            if key == "themarchhare" and DOORS[v["door"]]["quarter"] == "Tea-Table":
                price = 0
            sources.append(("piece", uid, p["name"], price, False))
    for origin, uid, card, price in _voice_sources(s, "wonderland"):
        sources.append((origin, uid, CARDS[card]["name"], price, False))
    context = _context(s)
    for origin, uid, name, price, cheap in sources:
        if s["comfits"]["wonderland"] < price:
            continue
        for i, effect in enumerate(effects.objections(name, _base(s), **context)):
            args = (origin, uid, price, int(cheap), i)
            label = f"{name} · {_effect_label(effect)}"
            detail = f"{price} Comfits" + (" and 1 Temper" if cheap else "")
            yield (
                choice(_id("object", *args), label, detail),
                "object",
                (origin, uid, name, price, cheap, effect),
            )


def _retort_options(s):
    yield _off("pass_retort", (), "Pass on the Retort")
    v, a, obj = s["visit"], s["attempt"], _objection(s)
    wearer_leads = (
        v["stage"] == 2
        and not a["soft"]
        and len(v["visitors"]) > 1
        and any(
            p["kind"] == "trimming"
            and p["name"] == RIBBON
            and p["owner"] == "alice"
            and p["loc"] == a["lead"]
            for p in s["pieces"].values()
        )
    )
    for origin, uid, card, price in _voice_sources(s, "alice"):
        favour = wearer_leads and origin == "hand"
        price = max(0, price - int(favour))
        if s["comfits"]["alice"] < price:
            continue
        name = CARDS[card]["name"]
        effect = effects.retort_effect(
            name,
            stage=v["stage"] + 1,
            soft=bool(a["soft"]),
            lead_caps=ASPECTS[a["lead"]],
            solo=len(v["visitors"]) == 1,
            heart=_active_heart(s),
            pending=bool(obj and not obj.get("cancelled")),
            verse=effects.name_key(obj.get("name", "")) in effects.VERSES,
        )
        if not effect or (
            effect["op"] == "contribute"
            and not (requirements(s).keys() & effect["caps"].keys())
        ):
            continue
        detail = f"{price} Comfits"
        if favour:
            detail = f"{price} {'Comfit' if price == 1 else 'Comfits'} · Favour 1 from {RIBBON}"
        yield (
            choice(_id("retort", origin, uid), f"Voice {name}", detail),
            "retort",
            (origin, uid, name, price, effect, favour),
        )


def _allocations(s):
    v, a, obj = s["visit"], s["attempt"], _objection(s)
    req = requirements(s)
    lead = a["lead"]
    lead_options = [""] + [cap for cap in ASPECTS[lead] if cap in req]
    seconds = [("", "")]
    for m in v["visitors"]:
        if m != lead and _ready(s, m):
            for cap in ASPECTS[m]:
                blocked = (
                    not obj.get("cancelled")
                    and obj.get("op") == "block_second"
                    and cap == obj["cap"]
                )
                if cap in req and not blocked:
                    seconds.append((m, cap))
    pockets = [("", "")]
    reply = a.get("retort") or {}
    if reply.get("op") == "satisfy":
        pockets = [("satisfy", cap) for cap in req]
    elif reply.get("op") == "contribute":
        # A package such as Pack of Cards derives its printed level from the current row.
        caps = _retort_caps(s)
        pockets.extend(("retort", cap) for cap in caps if cap in req)
    else:
        pockets.extend(
            (uid, cap) for uid, caps in _gear(s).items() for cap in caps if cap in req
        )
    for lead_cap, (second, sec_cap), (pocket, pcap) in product(
        lead_options, seconds, pockets
    ):
        feet = [""]
        if lead_cap and not s["aspects"][lead]["flustered"]:
            feet.append(lead)
        if second and not s["aspects"][second]["flustered"]:
            feet.append(second)
        for foot in feet:
            fields = (lead_cap, second, sec_cap, pocket, pcap, foot)
            parts = [f"{lead}: {lead_cap or 'no capability'}"]
            if second:
                parts.append(f"{second}: {sec_cap}")
            if pocket:
                pname = (
                    pocket
                    if pocket in ("satisfy", "retort")
                    else s["pieces"][pocket]["name"]
                )
                parts.append(f"{pname}: {pcap}")
            if foot:
                parts.append(f"{foot} puts her foot down")
            yield _off("pay", fields, "Pay · " + " + ".join(parts))


def _retort_caps(s):
    a = s["attempt"]
    retort = a.get("retort") or {}
    caps = retort.get("caps", {})
    if effects.name_key(retort.get("name", "")) == "nothingbutapackofcards":
        return {k: 3 if _active_heart(s) else 2 for k in caps}
    return caps


def _options(s, seat):
    if s.get("actor") != seat:
        return
    phase = s["phase"]
    if phase == "visit_action":
        yield from _visit_actions(s)
    elif phase == "visit_hints":
        yield from _hint_actions(s)
        yield _off("declare_done", (), "Finish declaration")
    elif phase == "visit_objection":
        yield from _objection_actions(s)
    elif phase == "visit_bargain":
        if _objection(s)["op"] == "tea":
            yield _off("bargain", ("raise",), "Raise Manners by one")
            for dest in _advance_targets(s):
                yield _off(
                    "bargain",
                    ("lower", dest),
                    f"Lower Manners and advance {DOORS[dest]['name']}",
                )
        else:
            yield _off("bargain", ("stand",), "Stand her ground · Insist Tall 2")
            yield _off("bargain", ("leave",), "Leave this Try · Turned Away")
    elif phase == "visit_retort":
        yield from _retort_options(s)
    elif phase == "visit_payment":
        yield from _allocations(s)
    elif phase == "visit_gaps":
        yield _off(
            "retry",
            (),
            "Keep the stage open",
            "The spent Minute and earlier payments stand.",
        )
        yield _off("concede", (), "Let It Pass", "Concede every unmet requirement.")


def choices(s, seat):
    return [entry[0] for entry in _options(s, seat)]


def _begin(s, op, args):
    v = s["visit"]
    target, lead = args
    v["minute"] += 1
    a = {
        "lead": lead,
        "route": target if op == "try" else "",
        "soft": target if op == "soft" else "",
        "soft_name": s["pieces"][target]["name"] if op == "soft" else "",
        "row_at_declaration": s["doors"][v["door"]]["row"],
        "objection": None,
        "retort": None,
        "voiced": [],
        "consumed": [],
        "paid": [],
        "gaps": [],
    }
    s["attempt"] = a
    stage = v["stage"]
    caption = a["soft_name"] if a["soft"] else STAGES[stage]
    if op == "try":
        captions = DOORS[v["door"]].get("captions")
        if captions:
            caption = captions[stage].get(target, caption)
    emit(
        s,
        "declared",
        f"{lead} reserves one Composure for {caption}.",
        door=v["door"],
        stage=stage,
        minute=v["minute"],
        route=a["route"],
        soft=a["soft"],
        lead=lead,
        row=a["row_at_declaration"],
        requirements=dict(_base(s)),
        caption=caption,
    )
    if s["chapter"] and next(_hint_actions(s), None):
        _phase(s, "hints", "alice")
    else:
        _phase(s, "objection", "wonderland")


def _voice(s, seat, origin, uid):
    a, v = s["attempt"], s["visit"]
    if origin == "sleeve":
        card = s["pieces"].pop(uid)["card"]
    else:
        card = uid
        s["hands"][seat].remove(card)
        if card in s["known_hand"]:
            s["known_hand"].remove(card)
        if seat == "wonderland":
            v["hand_notion"] = True
    name = CARDS[card]["name"]
    key = effects.name_key(name)
    a["voiced"].append({"seat": seat, "card": card})
    emit(
        s,
        "notion_voiced",
        f"{seat.title()} voices {name}.",
        seat=seat,
        card=card,
        name=name,
        origin=origin,
        door=v["door"],
    )
    if seat == "wonderland":
        peeve(s, v["door"], "wonderland_voice")
        if key in effects.VERSES:
            peeve(s, v["door"], "wonderland_verse")
    else:
        emit(s, "alice_reveal", f"Alice reveals {name}.", card=card, door=v["door"])
    # CH-11 reads the printed keyword, including its timing at invocation.
    if CARDS[card]["text"].startswith("Speaking Up "):
        emit(
            s,
            "speaking_up",
            f"{seat.title()} speaks up when voicing {name}.",
            seat=seat,
            cause="notion",
            door=v["door"],
        )
        if seat == "alice":
            peeve(s, v["door"], "alice_speaking")


def _object(s, args):
    origin, uid, name, price, cheap, effect = args
    a, v = s["attempt"], s["visit"]
    v["objections"] -= 1
    s["comfits"]["wonderland"] -= price
    a["objection"] = dict(
        effect, source=uid, name=name, origin=origin, price=price, cancelled=False
    )
    if origin == "piece":
        p = s["pieces"][uid]
        reveal(s, uid, by_alice=False)
        p["used"] = True
        if cheap:
            p["temper"] += 1
        if effects.name_key(name) in effects.FLEETING:
            a["consumed"].append(uid)
    emit(
        s,
        "objection",
        f"{name} objects.",
        source=uid,
        name=name,
        origin=origin,
        price=price,
        temper_paid=int(cheap),
        effect=effect.copy(),
        remaining=v["objections"],
    )
    if origin != "piece":
        _voice(s, "wonderland", origin, uid)
    if effect["op"] in ("rule42", "tea"):
        _phase(s, "bargain", "alice")
    else:
        _after_objection(s)


def _after_objection(s):
    if s["chapter"] == 0:
        _apply_effect(s)
    else:
        # Always offer this window, including when no private card matches.
        _phase(s, "retort", "alice")


def _apply_effect(s):
    from . import lifecycle

    a, obj, v = s["attempt"], _objection(s), s["visit"]
    op = obj.get("op") if not obj.get("cancelled") else None
    condition = obj.get("condition")
    turn_away_legal = (
        (condition == "manners" and "Manners" in _base(s))
        or (condition == "tall" and effects.can_raise(_base(s), "Tall", True))
        or condition is None
    )
    if op == "turned_away" and turn_away_legal:
        emit(
            s,
            "turned_away",
            "Alice is Turned Away. Release the lead’s reserved point.",
            lead=a["lead"],
        )
        _close(s)
        _next(s)
        return
    if op == "lose_coin" and s["comfits"]["alice"] > 0:
        s["comfits"]["alice"] -= 1
        emit(s, "comfit_lost", "Alice loses one Comfit to the Cook.", amount=1)
    elif op == "soothe":
        p = s["pieces"].get(obj["target"])
        if p and p["loc"] in s["board"] and p["loc"] != v["door"] and p["temper"] > 0:
            p["temper"] = max(0, p["temper"] - 2)
            emit(
                s,
                "soothed",
                "The named Personage loses up to two Temper.",
                target=obj["target"],
                temper=p["temper"],
            )
    elif op == "shush":
        target = obj["target"]
        caps = _context(s)["shush"].get(target, {})
        if caps.keys() & _base(s).keys():
            piece = s["aspects"].get(target) or s["pieces"][target]
            piece["shushed"] = True
            emit(
                s,
                "shushed",
                "The named target is Shushed until Morning.",
                target=target,
            )
    elif op == "tea" and obj["choice"] == "lower":
        dest = obj["advance"]
        if _base(s).get("Manners") == 2 and dest in _advance_targets(s):
            s["doors"][dest]["row"] += 1
            row = s["doors"][dest]["row"]
            emit(
                s,
                "advanced",
                f"{DOORS[dest]['name']} advances one row.",
                door=dest,
                row=row,
            )
            lifecycle.arrivals(s, dest, row)
        else:
            # The whole two-part offer must qualify when first applied.
            obj["cancelled"] = True
    emit(
        s,
        "requirements",
        "Read the current requirements before payment.",
        door=v["door"],
        row=s["doors"][v["door"]]["row"],
        requirements=requirements(s),
    )
    _phase(s, "payment", "alice")


def _close(s):
    from . import lifecycle

    a = s["attempt"]
    for card in a["voiced"]:
        s["discards"][card["seat"]].append(card["card"])
        emit(
            s,
            "notion_discarded",
            f"Discard {CARDS[card['card']]['name']}.",
            seat=card["seat"],
            card=card["card"],
        )
    for uid in a["consumed"]:
        lifecycle.remove_piece(s, uid)
    s["attempt"] = None


def _next(s):
    from . import lifecycle

    v = s["visit"]
    if v["stage"] == 3:
        lifecycle.end_visit(s, "muddled" if v["muddled"] else "clean")
    elif v["minute"] == 6:
        lifecycle.end_visit(s, "late")
    else:
        _phase(s, "action", "alice")


def _lock_payment(s, args):
    v, a = s["visit"], s["attempt"]
    lead_cap, second, sec_cap, pocket, pcap, foot = args
    lead = a["lead"]
    paid = []
    if lead_cap:
        paid.append(
            {
                "source": lead,
                "kind": "aspect",
                "cap": lead_cap,
                "value": ASPECTS[lead][lead_cap] + int(foot == lead),
            }
        )
    if second:
        paid.append(
            {
                "source": second,
                "kind": "aspect",
                "cap": sec_cap,
                "value": ASPECTS[second][sec_cap] + int(foot == second),
            }
        )
    if pocket == "retort":
        paid.append(
            {
                "source": pocket,
                "kind": "retort",
                "cap": pcap,
                "value": _retort_caps(s)[pcap],
            }
        )
    elif pocket == "satisfy":
        a["satisfied"] = pcap
    elif pocket:
        p = s["pieces"][pocket]
        paid.append(
            {
                "source": pocket,
                "kind": "item",
                "cap": pcap,
                "value": _gear(s)[pocket][pcap],
            }
        )
        p["used"] = True
        if effects.name_key(p["name"]) in effects.FLEETING:
            a["consumed"].append(pocket)
    s["aspects"][lead]["composure"] -= 1
    if second:
        s["aspects"][second]["composure"] -= 1
    if foot:
        s["aspects"][foot]["flustered"] = True
    a["paid"] = paid
    emit(
        s,
        "payment",
        "Alice locks in her contributions.",
        lead=lead,
        second=second,
        pocket=pocket,
        foot_down=foot,
        paid=[p.copy() for p in paid],
        satisfied=a.get("satisfied"),
        row=s["doors"][v["door"]]["row"],
    )
    for part in paid:
        peeve(s, v["door"], "commit_" + part["cap"])
        if part["kind"] == "item":
            peeve(s, v["door"], "commit_item")
    obj = _objection(s)
    if obj.get("op") == "overruled" and not obj.get("cancelled"):
        if obj.get("condition") != "active_heart" or _active_heart(s):
            emit(s, "overruled", "The paid attempt is Overruled.", lead=lead)
            _close(s)
            _next(s)
            return
        emit(
            s,
            "objection_lapsed",
            "The heart is no longer active. The paid Try continues.",
            name=obj["name"],
            door=v["door"],
            row=s["doors"][v["door"]]["row"],
        )
    if any(p["cap"] == "Nerve" and p["kind"] != "retort" for p in paid):
        emit(
            s,
            "speaking_up",
            "Alice speaks up through a contribution.",
            seat="alice",
            cause="contribution",
            door=v["door"],
        )
        peeve(s, v["door"], "alice_speaking")
    obj, req = _objection(s), requirements(s)
    amounts = dict.fromkeys(req, 0)
    ignored = []
    for part in paid:
        cap = part["cap"]
        if cap not in req:
            continue
        if (
            not obj.get("cancelled")
            and obj.get("target") == part["source"]
            and (
                obj.get("op") == "ignore_item"
                or obj.get("op") == "ignore_lessons"
                and cap == "Lessons"
            )
        ):
            ignored.append(part["source"])
        else:
            amounts[cap] += part["value"]
    gaps = [
        cap for cap, n in req.items() if amounts[cap] < n and cap != a.get("satisfied")
    ]
    a["gaps"] = gaps
    emit(
        s,
        "checked",
        "Check the paid sources against the final requirements.",
        door=v["door"],
        route=a["route"],
        stage=v["stage"],
        minute=v["minute"],
        row=s["doors"][v["door"]]["row"],
        requirements=req,
        supplied=amounts,
        ignored=ignored,
        gaps=gaps.copy(),
        satisfied=a.get("satisfied"),
    )
    if a["soft"]:
        if not gaps:
            _soft_success(s, a["soft"])
        _close(s)
        _next(s)
    elif gaps:
        _phase(s, "gaps", "alice")
    else:
        v["stage"] += 1
        _close(s)
        _next(s)


def _soft_success(s, uid):
    from . import lifecycle

    p = s["pieces"].get(uid)
    if p is None:
        return
    emit(s, "soft_spot", f"Alice meets {p['name']}’s soft spot.", target=uid)
    if p["kind"] == "figure":
        lifecycle.remove_piece(s, uid)
    else:
        p["temper"] = 3
        p["known"] = True


def _run(s, op, args):
    from . import lifecycle

    v = s["visit"]
    if op in ("try", "soft"):
        _begin(s, op, args)
    elif op == "peek":
        v["minute"] += 1
        paid_peek(s, v["door"], *args)
        _next(s)
    elif op == "slip":
        v["minute"] += 1
        s["aspects"][args[0]]["flustered"] = True
        emit(
            s,
            "slip",
            f"Alice Slips Away. Fluster {args[0]}.",
            minute=v["minute"],
            target=args[0],
        )
        lifecycle.end_visit(s, "slip")
    elif op == "hint":
        spend_hint(s, v["door"], args[0])
        if not next(_hint_actions(s), None):
            _phase(s, "objection", "wonderland")
    elif op == "declare_done":
        _phase(s, "objection", "wonderland")
    elif op == "pass_objection":
        emit(s, "objection_pass", "Wonderland passes on its Objection.")
        _after_objection(s)
    elif op == "object":
        _object(s, args)
    elif op == "bargain":
        obj = _objection(s)
        answer = args[0]
        obj["choice"] = answer
        if obj["op"] == "tea" and answer == "lower":
            obj["advance"] = args[1]
        if obj["op"] == "rule42":
            if answer == "leave":
                obj.update(op="turned_away", condition="tall")
            else:
                obj.update(op="insist", cap="Tall", value=2)
        emit(
            s,
            "bargain",
            "Alice chooses the offered terms.",
            answer=answer,
            door=obj.get("advance"),
        )
        _phase(s, "retort", "alice")
    elif op in ("retort", "pass_retort"):
        if op == "retort":
            origin, uid, name, price, effect, favour = args
            s["comfits"]["alice"] -= price
            discount = (
                {"favour": 1, "favour_source": RIBBON, "wearer": s["attempt"]["lead"]}
                if favour
                else {}
            )
            s["attempt"]["retort"] = dict(effect, name=name, price=price, **discount)
            _voice(s, "alice", origin, uid)
            if effect["op"] == "cancel":
                _objection(s)["cancelled"] = True
            emit(
                s,
                "retort",
                f"Alice resolves {name}."
                + (
                    f" {RIBBON} gives Favour 1, for a price of {price}."
                    if favour
                    else ""
                ),
                name=name,
                price=price,
                effect=effect["op"],
                pocket_reserved=effect["op"] in ("contribute", "satisfy"),
                **discount,
            )
        else:
            emit(s, "retort_pass", "Alice passes on her Retort.")
        _apply_effect(s)
    elif op == "pay":
        _lock_payment(s, args)
    elif op in ("retry", "concede"):
        gaps = s["attempt"]["gaps"]
        if op == "concede":
            points = len(gaps) if s["chapter"] else 0
            s["scores"]["wonderland"] += points
            v["muddled"] = True
            conceded = v.setdefault("conceded", [])
            for cap in gaps:
                if cap not in conceded:
                    conceded.append(cap)
            v["stage"] += 1
            emit(
                s,
                "let_it_pass",
                "Alice lets every missing requirement pass.",
                gaps=gaps.copy(),
                points=points,
            )
        else:
            emit(
                s,
                "retry",
                "The stage remains open for a later Minute.",
                gaps=gaps.copy(),
            )
        _close(s)
        _next(s)


def apply(s, seat, action_id):
    for option, op, args in _options(s, seat):
        if option["id"] == action_id:
            _run(s, op, args)
            return
    raise ValueError("This action is unavailable in the current visit window.")
