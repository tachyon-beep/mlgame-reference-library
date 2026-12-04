"""Shared rules vocabulary. State and events contain only replayable values."""

RIBBON = "A Ribbon for the Visit"


def other(seat):
    return "wonderland" if seat == "alice" else "alice"


def choice(id, label, detail=""):
    return {"id": id, "label": label, "detail": detail}


def emit(s, kind, text, visibility="public", **data):
    s.setdefault("_events", []).append(
        {
            "kind": kind,
            "text": text,
            "visibility": visibility,
            "chapter": s["chapter"],
            "phase": s["phase"],
            "data": data,
        }
    )


def spawn_piece(s, name, kind, owner, loc, **extra):
    uid = f"p{s['next_piece']}"
    s["next_piece"] += 1
    s["pieces"][uid] = (
        dict(
            name=name,
            kind=kind,
            owner=owner,
            loc=loc,
            known=True,
            used=False,
            temper=0,
            peeve=False,
            card="",
        )
        | extra
    )
    return uid
