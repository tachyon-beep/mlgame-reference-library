"""Printed row effects, payment modifiers and Potent ratings (Docket PR-09, PK-01–05)."""

from .catalog import CARDS, DOORS, PROFILES
from .common import RIBBON, emit


# Published catalogues retain the original text; future content can supply the
# same records directly as panel_effects, price_modifiers and potent fields.
PRINTED_PANELS = {
    "Rows II-IV. When choosing contributions for Find the Way In here, Alice cannot use a pocket thing’s capabilities or abilities. Carried Companions and eligible Retorts work as usual.": [
        {
            "rows": [2, 3, 4],
            "scope": "local",
            "effect": "bar_carried",
            "stage": 1,
            "kinds": ["item"],
        }
    ],
    "At rows II-IV, Wonderland cannot use Put the Clock Back on this Door. A tantrum can still move it back one row.": [
        {"rows": [2, 3, 4], "scope": "local", "effect": "bar_rewind"}
    ],
}
PRINTED_PRICES = {
    "A Slate and Pencil": [
        {"scope": "riverbank", "payment": "prepare_retort", "hint": True, "cheap": 1}
    ],
    "A Slate for the Jury": [
        {"scope": "local", "payment": "prepare_verse", "cheap": 1}
    ],
    "The March Hare": [
        {
            "scope": "source",
            "payment": "intervention",
            "quarter": "Tea-Table",
            "cheap": 1,
        }
    ],
    "The Gardeners at Work": [
        {"scope": "source", "payment": "daytime", "quarter": "Croquet", "cheap": 1}
    ],
    "A Seat for the Jury": [
        {"scope": "source", "payment": "daytime", "quarter": "Court", "cheap": 1}
    ],
    "Fetch a Footman": [
        {"scope": "source", "payment": "daytime", "quarter": "Wood", "cheap": 1}
    ],
    RIBBON: [
        {
            "scope": "host_leads",
            "payment": "hand_retort",
            "stage": 3,
            "min_visitors": 2,
            "cheap": 1,
        }
    ],
}
PRINTED_POTENT = {"The Queen of Hearts": 2, "Time Himself": 2}


def active_panels(s, effect, targets=()):
    """Read only current rows of surviving Doors. Local effects need an affected target."""
    for source in s["board"]:
        spec = DOORS[source]
        # The revised manuscript typesets row ranges with an en dash.
        panel = (spec.get("panel") or "").replace("–", "-")
        for rule in spec.get("panel_effects", PRINTED_PANELS.get(panel, ())):
            if (
                rule["effect"] == effect
                and s["doors"][source]["row"] in rule["rows"]
                and (rule.get("scope", "local") == "global" or source in targets)
            ):
                yield source, rule


def barred_gear(s, door, stage, kind):
    return any(
        r["stage"] == stage and kind in r["kinds"]
        for _, r in active_panels(s, "bar_carried", (door,))
    )


def ordinary_amount(s, action, default):
    # These panel effects replace the ordinary action's amount; opening draws and card gains are distinct.
    amounts = {r["amount"] for _, r in active_panels(s, action)}
    if len(amounts) > 1:
        raise ValueError(f"Conflicting active {action} replacement amounts")
    return next(iter(amounts), default)


def _definitions(piece):
    return CARDS.get(piece.get("card"), {}), PROFILES.get(piece["name"], {})


def _source_rules(record, name):
    return record.get("price_modifiers", PRINTED_PRICES.get(name, ()))


def _eligible(s, rule, seat, tags, targets, source_kind):
    if rule.get("seat", seat) not in ("both", seat) or rule["payment"] not in tags:
        return False
    if "source_kind" in rule and source_kind != rule["source_kind"]:
        return False
    if "quarter" in rule and not any(
        DOORS[d]["quarter"] == rule["quarter"] for d in targets
    ):
        return False
    if rule.get("hint") and not any(s["doors"][d]["hints"] for d in targets):
        return False
    visit = s.get("visit") or {}
    if len(visit.get("visitors", ())) < rule.get("min_visitors", 0):
        return False
    if "stage" in rule:
        attempt = s.get("attempt") or {}
        if not attempt or attempt.get("soft") or visit["stage"] + 1 != rule["stage"]:
            return False
    return True


def price(s, seat, base, tags, targets=(), *, card=None, piece=None, hand_toll=0):
    """Return the payment and what the Ribbon saved against that same payment without it."""
    targets = {d for d in targets if d in s["doors"]}
    source_kind = s["pieces"][piece]["kind"] if piece else None
    rules = [(r, False) for _, r in active_panels(s, "price", targets)]
    if card:
        definition = CARDS[card]
        source_kind = definition["kind"]
        rules += [
            (r, False)
            for r in _source_rules(definition, definition["name"])
            if r.get("scope", "source") == "source"
        ]
    for uid, p in s["pieces"].items():
        if p["owner"] != seat or p["kind"] == "sleeve":
            continue
        definitions = (p, *_definitions(p))
        prices = next(
            (d["price_modifiers"] for d in definitions if "price_modifiers" in d),
            PRINTED_PRICES.get(p["name"], ()),
        )
        for rule in prices:
            scope = rule.get("scope", "source")
            loc = p["loc"]
            applies = (
                (scope == "source" and uid == piece)
                or (
                    scope == "host"
                    and piece
                    and loc == piece
                    and s["pieces"][piece]["loc"] in s["board"]
                )
                or (scope == "riverbank" and loc == "riverbank")
                or (scope == "local" and loc in targets)
                or (scope == "global" and (loc == "riverbank" or loc in s["board"]))
                or (
                    scope == "host_leads"
                    and loc == (s.get("attempt") or {}).get("lead")
                )
            )
            if applies:
                rules.append((rule, p["name"] == RIBBON))
    other_cheap, ribbon_cheap, costly = 0, 0, hand_toll
    for rule, from_ribbon in rules:
        if _eligible(s, rule, seat, tags, targets, source_kind):
            costly = max(costly, rule.get("costly", 0))
            if from_ribbon:
                ribbon_cheap = max(ribbon_cheap, rule.get("cheap", 0))
            else:
                other_cheap = max(other_cheap, rule.get("cheap", 0))
    without_ribbon = max(0, base - other_cheap + costly)
    payment = max(0, base - max(other_cheap, ribbon_cheap) + costly)
    return payment, without_ribbon - payment


def potent(s, uid):
    """The strongest printed or attached rating applies to this figure's own +1."""
    p = s["pieces"][uid]
    ratings = []
    for source in [
        p,
        *(
            a
            for a in s["pieces"].values()
            if a["kind"] == "trimming" and a["loc"] == uid
        ),
    ]:
        printed = [d["potent"] for d in _definitions(source) if "potent" in d]
        for rating in [
            source.get("potent", 1),
            *(printed or [PRINTED_POTENT.get(source["name"], 1)]),
        ]:
            ratings.extend(rating if isinstance(rating, list) else [rating])
    return max([1, *ratings])


def settlement_panels(s):
    """ST-01 step four, including once-per-problem grants even at the Supply cap."""
    for door, rule in active_panels(s, "settlement_gain", s["board"]):
        local = s["doors"][door]
        marker = rule.get("once")
        if marker:
            used = local.setdefault("spent_panel_effects", [])
            if marker in used:
                continue
            used.append(marker)
        seat = rule["seat"]
        before = s["comfits"][seat]
        s["comfits"][seat] = min(12, before + rule["amount"])
        gained = s["comfits"][seat] - before
        emit(
            s,
            "settlement_panel",
            f"{seat.title()} gains {gained} Comfits from {DOORS[door]['name']}.",
            door=door,
            seat=seat,
            amount=rule["amount"],
            gained=gained,
            once=marker,
        )
