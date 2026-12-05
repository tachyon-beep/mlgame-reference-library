"""SQLite owns credentials, seats, command receipts, effects and a resumable snapshot."""

import contextlib
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

from . import engine, referees
from .catalog import CONTENT_HASH, EDITION, EDITIONS, HEARTS

SCHEMA = Path(__file__).with_name("schema.sql")
SESSION_TTL = 30 * 86400


class Failure(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def dumps(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def connect(path):
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize(path):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not path.exists():
        path.touch(mode=0o600, exist_ok=True)
    with contextlib.closing(connect(path)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            db.executescript("BEGIN IMMEDIATE;\n" + SCHEMA.read_text() + "\nCOMMIT;")
            version = 1
        for target in (2, 3, 4, 5, 6, 7, 8):
            if version == target - 1:
                migration = SCHEMA.with_name(f"schema-v{target}.sql").read_text()
                db.executescript("BEGIN IMMEDIATE;\n" + migration + "\nCOMMIT;")
                version = target
        if version != 8:
            raise RuntimeError(f"Unsupported database schema {version}")


def closing_prompt(visible_events, seat, revision):
    # Each seat answers about a decision it could see. Prefer its own sleeved
    # card, then a concession. A short or conceded match still has a question.
    for event in reversed(visible_events):
        data = event["data"]
        if event["kind"] == "notion_voiced" and data.get("origin") == "sleeve" and data.get("seat") == seat:
            return dict(id="sleeve-expectation", revision=event["revision"],
                        question=f'When you voiced {data["name"]} from a sleeve, what did you expect it to do?')
    for event in reversed(visible_events):
        if event["kind"] == "let_it_pass":
            return dict(id="unmet-requirement", revision=event["revision"],
                        question="When Alice let a requirement pass, which requirement did you expect her to meet, and why?")
    return dict(id="unclear-decision", revision=revision,
                question="Which decision, if any, would you like the table to explain more clearly?")


def record_note(db, uid, mid, text, revision, request_id=None, expected_seat=None,
                question_id=None, context_revision=None):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 4000:
        raise Failure(400, "A note must contain 1–4000 characters.")
    if revision is not None and type(revision) is not int:
        raise Failure(400, "Supply the revision at which the note was written.")
    if request_id is not None and not valid_request_id(request_id):
        raise Failure(400, "Invalid note ID.")
    if (question_id is None) != (context_revision is None) or (
        question_id is not None and (not isinstance(question_id, str) or type(context_revision) is not int)
    ):
        raise Failure(400, "Supply the closing question and its event revision together.")
    message = text.strip()
    with transaction(db):
        row = member(db, uid, mid, expected_seat)
        if request_id is not None:
            previous = db.execute(
                "SELECT message, revision, question_id, context_revision FROM notes WHERE match_id=? AND role=? AND request_id=?",
                (mid, row["seat"], request_id),
            ).fetchone()
            if previous:
                expected = (message, row["revision"] if revision is None else revision, question_id, context_revision)
                if tuple(previous) != expected:
                    raise Failure(
                        409, "This note ID belongs to a different observation."
                    )
                return
        if row["status"] == "waiting":
            raise Failure(409, "Notes open when both seats join.")
        check_version(row)
        if (row["status"] == "active" or revision is not None) and revision != row[
            "revision"
        ]:
            raise Failure(
                409,
                "The table changed. Review the current position before saving this note.",
            )
        if question_id is not None:
            if row["status"] != "finished":
                raise Failure(409, "This question opens when play finishes.")
            prompt = closing_prompt(events(db, mid, row["seat"]), row["seat"], row["revision"])
            if (question_id, context_revision) != (prompt["id"], prompt["revision"]):
                raise Failure(409, "Reopen the ending to see your closing question.")
            if db.execute("SELECT 1 FROM notes WHERE match_id=? AND role=? AND question_id=?",
                          (mid, row["seat"], question_id)).fetchone():
                raise Failure(409, "Your answer has already been saved.")
        db.execute(
            "INSERT INTO notes(match_id,role,message,recorded,revision,request_id,question_id,context_revision) VALUES(?,?,?,?,?,?,?,?)",
            (mid, row["seat"], message, now(), row["revision"], request_id, question_id, context_revision),
        )


@contextlib.contextmanager
def transaction(db, write=True):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def token_hash(token):
    return hashlib.sha256(token.encode()).digest()


def password_hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1, dklen=32)


def authenticate(db, username, password, register=False):
    if not isinstance(username, str) or not re.fullmatch(
        r"[A-Za-z0-9_.-]{2,40}", username
    ):
        raise Failure(
            400,
            "Choose a username of 2–40 letters, digits, dots, dashes or underscores.",
        )
    if not isinstance(password, str) or not 8 <= len(password) <= 256:
        raise Failure(400, "Use a password of 8–256 characters.")
    if register:
        salt = secrets.token_bytes(16)
        digest = password_hash(password, salt)
    else:
        row = db.execute(
            "SELECT * FROM accounts WHERE username=?", (username,)
        ).fetchone()
        candidate = password_hash(password, row["salt"] if row else bytes(16))
        if not row or not hmac.compare_digest(candidate, row["password_hash"]):
            raise Failure(401, "Username or password was incorrect.")
        user_id = row["id"]
    token = secrets.token_urlsafe(32)
    with transaction(db):
        if register:
            row = db.execute(
                "INSERT INTO accounts(username,salt,password_hash) VALUES(?,?,?) "
                "ON CONFLICT(username) DO NOTHING RETURNING id",
                (username, salt, digest),
            ).fetchone()
            if row is None:
                raise Failure(409, "Choose a different username.")
            user_id = row["id"]
            db.execute("INSERT INTO participants(account) VALUES(?)", (user_id,))
        db.execute("DELETE FROM sessions WHERE expires<=?", (int(time.time()),))
        db.execute(
            "INSERT INTO sessions VALUES(?,?,?)",
            (token_hash(token), user_id, int(time.time()) + SESSION_TTL),
        )
    return token


def user(db, token):
    return (
        db.execute(
            "SELECT a.id,a.username FROM sessions s JOIN accounts a ON a.id=s.account WHERE s.token_hash=? AND expires>?",
            (token_hash(token), int(time.time())),
        ).fetchone()
        if token
        else None
    )


def list_games(db, uid):
    return [
        dict(r)
        for r in db.execute(
            """
      SELECT m.id,m.status,m.revision,s.role AS seat,a.username AS opponent
      FROM seats s JOIN matches m ON m.id=s.match_id
      LEFT JOIN seats o ON o.match_id=m.id AND o.role!=s.role LEFT JOIN accounts a ON a.id=o.account
      WHERE s.account=? ORDER BY m.updated DESC""",
            (uid,),
        )
    ]


def create(db, uid, seat, consent, open_placement=False, live_doors=None):
    if seat not in engine.SEATS or consent is not True:
        raise Failure(400, "Choose a seat and accept recording to make a table.")
    # The live Door count: four by default at the current table; the historical
    # control table plays the five its rules were written for.
    legacy = referees.DEFAULT is referees.legacy
    if live_doors is None:
        live_doors = 5 if legacy else 4
    if type(live_doors) is not int or live_doors not in (3, 4, 5) or (legacy and live_doors != 5):
        raise Failure(400, "Choose three, four or five live Doors (the control table plays five).")
    if type(open_placement) is not bool or (
        open_placement and referees.DEFAULT is referees.legacy
    ):
        raise Failure(
            400, "Open placement is available at the corrected candidate table."
        )
    mid, invite = secrets.token_urlsafe(9), secrets.token_urlsafe(18)
    stamp = now()
    with transaction(db):
        db.execute(
            """INSERT INTO matches(id,invite,status,alice_version,docket_version,content_hash,engine_build,seed,created,updated,open_placement,live_doors,docket_rules)
                      VALUES(?,?,'waiting',?,?,?,?,?,?,?,?,?,?)""",
            (
                mid,
                invite,
                EDITIONS["alice"],
                EDITIONS["docket"],
                CONTENT_HASH,
                referees.DEFAULT.BUILD,
                secrets.randbits(62),
                stamp,
                stamp,
                int(open_placement),
                live_doors,
                # Docket 0002.20261205T0204Z rules (FLOW-BACK F1, F3) only at the current
                # HEARTS table, whose manuscript prints them; study editions keep the
                # 0001 rules their own manuals print.
                "0002" if EDITION == HEARTS else "0001",
            ),
        )
        db.execute("INSERT INTO seats VALUES(?,?,?,?)", (mid, seat, uid, stamp))
    return {"id": mid, "invite": invite}


def live_option(live_doors, docket_rules="0001"):
    """Pass the live Door count only when it differs from the recorded five, and the
    Docket rules only when they are 0002, so referees and histories from before
    either choice are called exactly as before."""
    extra = {} if live_doors == 5 else {"live": live_doors}
    if docket_rules == "0002":
        extra["rules"] = "0002"
    return extra


def check_version(row):
    if (
        row["alice_version"],
        row["docket_version"],
        row["content_hash"],
    ) != (EDITIONS["alice"], EDITIONS["docket"], CONTENT_HASH):
        raise Failure(409, "This table requires its original rules and server build.")
    try:
        return referees.for_build(row["engine_build"])
    except ValueError:
        raise Failure(
            409, "This table requires its original rules and server build."
        ) from None


def join(db, uid, invite, consent, open_placement=False):
    if not isinstance(invite, str) or consent is not True:
        raise Failure(400, "Accept recording and supply the invitation.")
    with transaction(db):
        row = db.execute(
            "SELECT * FROM matches WHERE invite=? AND status='waiting'", (invite,)
        ).fetchone()
        if not row:
            raise Failure(
                404,
                "This invitation is unavailable. Check your saved tables if you already joined.",
            )
        referee = check_version(row)
        if type(open_placement) is not bool or open_placement != bool(
            row["open_placement"]
        ):
            mode = "Select" if row["open_placement"] else "Clear"
            raise Failure(400, f"{mode} Open placement to agree to this table’s rules.")
        host = db.execute(
            "SELECT * FROM seats WHERE match_id=?", (row["id"],)
        ).fetchone()
        if host["account"] == uid:
            raise Failure(409, "A different account must take the other seat.")
        mid, stamp = row["id"], now()
        db.execute(
            "INSERT INTO seats VALUES(?,?,?,?)",
            (mid, engine.other(host["role"]), uid, stamp),
        )
        state = referee.lifecycle.new_game(
            row["seed"], bool(row["open_placement"]), **live_option(row["live_doors"], row["docket_rules"])
        )
        effects = state.pop("_events", [])
        db.execute(
            "UPDATE matches SET status='active',invite=NULL,revision=1,snapshot=?,updated=? WHERE id=?",
            (dumps(state), stamp, mid),
        )
        append_events(db, mid, 1, effects, stamp)
    return {"id": mid}


def append_events(db, mid, rev, effects, stamp):
    last = db.execute(
        "SELECT COALESCE(MAX(seq),0) FROM events WHERE match_id=?", (mid,)
    ).fetchone()[0]
    db.executemany(
        "INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?,?)",
        [
            (
                mid,
                last + n,
                rev,
                e["visibility"],
                e["chapter"],
                e["phase"],
                e["kind"],
                e["text"],
                dumps(e["data"]),
                stamp,
            )
            for n, e in enumerate(effects, 1)
        ],
    )


def member(db, uid, mid, expected_seat=None):
    row = db.execute(
        """SELECT m.*,s.role AS seat FROM matches m JOIN seats s ON s.match_id=m.id
                      WHERE m.id=? AND s.account=?""",
        (mid, uid),
    ).fetchone()
    if not row:
        raise Failure(404, "Table unavailable.")
    if expected_seat is not None and row["seat"] != expected_seat:
        raise Failure(403, "The signed-in seat has changed. Reopen your table.")
    return row


def events(db, mid, seat):
    filters = "match_id=?"
    args = [mid]
    if seat != "analysis":
        filters += " AND visibility IN ('public',?)"
        args.append(seat or "public")
    rows = db.execute(
        f"SELECT seq,revision,visibility,chapter,phase,kind,message AS text,data,recorded FROM events WHERE {filters} ORDER BY seq",
        args,
    )
    return [dict(r) | {"data": json.loads(r["data"])} for r in rows]


def view(db, uid, mid):
    with transaction(db, write=False):
        row = member(db, uid, mid)
        referee = check_version(row)
        seat = row["seat"]
        opp = db.execute(
            "SELECT a.username FROM seats s JOIN accounts a ON a.id=s.account WHERE s.match_id=? AND s.role!=?",
            (mid, seat),
        ).fetchone()
        result = {
            "id": mid,
            "seat": seat,
            "opponent": opp[0] if opp else None,
            "status": row["status"],
            "revision": row["revision"],
            "engine": referee.BUILD,
            "legacy": referee is referees.legacy,
            "open_placement": bool(row["open_placement"]),
            "live_doors": row["live_doors"],
            "docket_rules": row["docket_rules"],
            "my_notes": [
                dict(note)
                for note in db.execute(
                    "SELECT revision,message,recorded,question_id,context_revision FROM notes WHERE match_id=? AND role=? ORDER BY id",
                    (mid, seat),
                )
            ],
            "editions": {
                "alice": row["alice_version"],
                "docket": row["docket_version"],
            },
        }
        if not row["snapshot"]:
            return result | {
                "invite": row["invite"],
                "state": {},
                "choices": [],
                "events": [],
            }
        s = json.loads(row["snapshot"])
        visible = events(db, mid, seat)
        if row["status"] == "finished":
            result["closing_prompt"] = closing_prompt(visible, seat, row["revision"])
        return result | {
            "state": referee.project(s, seat),
            "choices": referee.options(s, seat),
            "events": visible,
        }


def valid_request_id(value):
    return isinstance(value, str) and re.fullmatch(r"[\w.-]{8,100}", value) is not None


def submit(db, uid, mid, cmd, revision, action, expected_seat=None):
    if (
        not valid_request_id(cmd)
        or type(revision) is not int
        or not isinstance(action, str)
        or len(action) > 1600
    ):
        raise Failure(400, "Supply a command ID, revision and choice.")
    with transaction(db):
        row = member(db, uid, mid, expected_seat)
        past = db.execute(
            "SELECT * FROM commands WHERE match_id=? AND role=? AND command_id=?",
            (mid, row["seat"], cmd),
        ).fetchone()
        if past:
            if (past["action"], past["expected_revision"]) != (action, revision):
                raise Failure(
                    409, "The command ID already belongs to a different choice."
                )
            return past["revision"]
        if row["revision"] != revision or row["status"] != "active":
            raise Failure(409, "The table has moved on. Refresh its current decision.")
        referee = check_version(row)
        state = json.loads(row["snapshot"])
        phase, chapter = state["phase"], state["chapter"]
        try:
            effects = referee.advance(state, row["seat"], action)
        except ValueError as e:
            raise Failure(422, str(e)) from None
        rev, stamp = revision + 1, now()
        db.execute(
            "INSERT INTO commands VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                mid,
                rev,
                row["seat"],
                cmd,
                action,
                revision,
                chapter,
                phase,
                stamp,
                engine.digest(state),
            ),
        )
        append_events(db, mid, rev, effects, stamp)
        db.execute(
            "UPDATE matches SET revision=?,snapshot=?,updated=?,status=? WHERE id=?",
            (
                rev,
                dumps(state),
                stamp,
                "finished" if state["result"] else "active",
                mid,
            ),
        )
        return rev
