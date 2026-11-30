"""Single command boundary, canonical replay digest and seat-specific read models."""

import hashlib
import json

from . import attempts, lifecycle, preparation
from .catalog import EDITION, EXPERIMENTAL
from .common import choice, emit, other

BUILD = (
    f"sentence-first-table.{EDITION}"
    if EXPERIMENTAL
    else "sentence-first-table.0001.20261130T0541Z"
)
SEATS = ("alice", "wonderland")


def digest(s):
    return hashlib.sha256(
        json.dumps(
            s, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def rules(s):
    if s["phase"].startswith("visit_"):
        return attempts
    return preparation if s["phase"] == "wandering" else lifecycle


def options(s, seat):
    if not seat or s["result"]:
        return []
    return rules(s).choices(s, seat) + [
        choice(
            "wake_up", "Wake Up Early", "Concede the whole game to the other player."
        )
    ]


def advance(s, seat, action):
    if seat not in SEATS or not any(c["id"] == action for c in options(s, seat)):
        raise ValueError("That choice is unavailable at this decision.")
    if action == "wake_up":
        s["result"] = other(seat)
        s["phase"], s["actor"] = "ended", None
        emit(
            s,
            "ending",
            f"{seat.title()} wakes up early. {other(seat).title()} wins.",
            winner=other(seat),
            reason="wake_up",
        )
    else:
        rules(s).apply(s, seat, action)
    return s.pop("_events", [])


def project(s, seat=None):
    always = (
        "phase",
        "actor",
        "chapter",
        "prologue_round",
        "bonus",
        "trial",
        "trial_entered",
        "result",
        "board",
        "opener_extra",
        "setup_left",
        "doors",
        "hall",
        "scores",
        "comfits",
        "turns",
        "aspects",
        "discards",
        "passes",
        "clock_used",
        "visit",
        "resolved",
    )
    view = {k: s[k] for k in always if k in s}
    view["hand_sizes"] = {role: len(s["hands"][role]) for role in SEATS}
    view["deck_sizes"] = {role: len(s["decks"][role]) for role in SEATS}
    view["known_hands"] = {
        role: [c for c in s["hands"][role] if c in s["known_hand"]] for role in SEATS
    }
    view["pieces"] = {}
    for uid, p in s["pieces"].items():
        piece = {
            k: p[k]
            for k in (
                "kind",
                "owner",
                "loc",
                "known",
                "used",
                "temper",
                "peeve",
                "paid",
                "shushed",
                "temporary",
                "permanent",
            )
            if k in p
        }
        piece["name"] = (
            p["name"]
            if p["known"] or p["owner"] == seat
            else (
                "Face-down Personage" if p["kind"] == "personage" else "Sleeved Notion"
            )
        )
        if p["known"] or p["owner"] == seat:
            piece["card"] = p["card"]
        if p["kind"] == "trimming" and p["loc"] in s["aspects"]:
            # An attachment's authoritative location is its host, even when its
            # host travels. Both seats see the wearer and her physical location.
            host = p["loc"]
            visit = s["visit"]
            piece["host"] = host
            piece["loc"] = (
                visit["door"] if visit and host in visit["visitors"] else "riverbank"
            )
        view["pieces"][uid] = piece
    if seat:
        view["hand"] = s["hands"][seat]
        if s.get("drafts", {}).get(seat):
            view["your_selection"] = s["drafts"][seat]
    if s.get("attempt"):
        a = s["attempt"]
        view["attempt"] = {
            k: a[k]
            for k in (
                "lead",
                "route",
                "soft",
                "soft_name",
                "row_at_declaration",
                "paid",
                "gaps",
                "objection",
                "retort",
            )
            if k in a
        }
        view["attempt"]["requirements"] = attempts.requirements(s)
    return view
