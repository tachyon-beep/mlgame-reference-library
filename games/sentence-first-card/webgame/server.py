"""Run the two-seat Sentence First table with a local SQLite database."""

import argparse
import contextlib
import functools
import io
import json
import logging
import mimetypes
import re
import sqlite3
import time
from collections import defaultdict, deque
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore, Lock
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

from . import effects, referees, store
from .catalog import (
    EDITION,
    EDITORIAL,
    BEATS,
    HEARTS,
    VISIT_UNIT,
    EXPERIMENTAL,
    EDITIONS,
    FIGURES,
    ROOT,
    STOCK,
    VARIANT,
)
from .export import archive
from alice.packs import pack as pack_path

SESSION_COOKIE = "sf_session_candidate" if EXPERIMENTAL else "sf_session"
DEFAULT_PORT = 8766 if EXPERIMENTAL else 8765
if EDITION == EDITORIAL:
    SESSION_COOKIE = "sf_session_editorial"
    DEFAULT_PORT = 8767
elif EDITION == BEATS:
    SESSION_COOKIE = "sf_session_beats"
    DEFAULT_PORT = 8768
elif EDITION == HEARTS:
    SESSION_COOKIE = "sf_session_hearts"
    DEFAULT_PORT = 8769
CONTROL_DB = ROOT / "var" / "sentence-first.sqlite3"
STATIC = Path(__file__).with_name("static")
GALLERY = Path(__file__).parent / "study" / "screenshots"
FILES = {
    "/": STATIC / "index.html",
    "/style.css": STATIC / "style.css",
    "/app.js": STATIC / "app.js",
    "/assets/cover-alice-and-the-cards.png": STATIC
    / "assets"
    / "cover-alice-and-the-cards.png",
    "/reference.html": ROOT / "alice" / "aids" / "Large-Type-Table-Reference.html",
    "/screenshots/": GALLERY / "index.html",
}
# Only the curated synthetic-game images and their public frame records are served.
for series in ("d23-", "ordinary-", "combined-"):
    for receipt in GALLERY.glob(series + "*/screenshots.json"):
        frames = json.loads(receipt.read_text())["frames"]
        base = "/screenshots/" + receipt.parent.name + "/"
        FILES[base + receipt.name] = receipt
        for frame in frames:
            name = frame["file"]
            if re.fullmatch(
                r"r[0-9]+-(alice|wonderland)-(decision|record|board|hand)\.png", name
            ):
                FILES[base + name] = receipt.with_name(name)
GAME_PATH = re.compile(r"/api/games/([A-Za-z0-9_-]{12})(?:/(commands|export|notes))?")
WRITE_PATHS = {"/api/register", "/api/login", "/api/logout", "/api/games", "/api/join"}
PAGE_POLICY = "default-src 'self'; script-src 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'; form-action 'self'"
BUSY_RESPONSE = (
    b"HTTP/1.0 503 Service Unavailable\r\nRetry-After: 1\r\n"
    b"Connection: close\r\nContent-Length: 0\r\nCache-Control: no-store\r\n\r\n"
)
SOCKET_TIMEOUT = 15
REQUEST_READ_LIMIT = 30


def same_origin(origin, host, secure):
    scheme = "https" if secure else "http"
    default_port = 443 if secure else 80
    try:
        supplied = urlsplit(origin)
        expected = urlsplit(f"{scheme}://{host}")
        for site in (supplied, expected):
            if (
                site.scheme != scheme
                or not site.hostname
                or site.username is not None
                or site.path
                or site.query
                or site.fragment
            ):
                return False
        supplied_port = default_port if supplied.port is None else supplied.port
        expected_port = default_port if expected.port is None else expected.port
        return (supplied.hostname, supplied_port) == (expected.hostname, expected_port)
    except ValueError:
        return False


# The paper proof has its own issue date; saved games retain their stock pins.
MANUAL_EDITION = "0001-20261130T1249Z" if EDITION == EDITORIAL else EDITION


@functools.cache
def published_catalog():
    cards = dict(STOCK["cards"])
    # These issued stock files omit the separately typeset paragraphs on sheet 7.
    # The copy served to readers can be completed without changing the replay input.
    continuation = (
        "Raise Manners by 1.\n"
        "Lower Manners by 1 and advance another live Door one row, resolving its arrivals. "
        "Alice names a Door below Sentence now.\n"
        "Apply the chosen offer if the Objection survives and still qualifies. "
        "On later row changes, recheck only Manners 2 for the modifier. Never repeat the advance."
    )
    for copy in ("c07-1", "c07-2"):
        card = cards[copy]
        if card["name"] == "“Take Some More Tea”" and card["text"].endswith(
            "Alice chooses one offer."
        ):
            cards[copy] = card | {"text": card["text"] + "\n" + continuation}
    return STOCK | {
        "cards": cards,
        "figures": FIGURES,
        "peeve_triggers": {
            name: effects.PEEVES[effects.name_key(name)] for name in STOCK["profiles"]
            if effects.name_key(name) in effects.PEEVES
        },
        "manual": MANUAL_EDITION,
        "guide_pages": 7 if EDITION in (EDITORIAL, BEATS, HEARTS) else 0,
        "visit_unit": VISIT_UNIT,
    }


@functools.cache
def pack_file(name):
    with ZipFile(pack_path(MANUAL_EDITION)) as z:
        return z.read(name)


class TableServer(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True

    def __init__(self, address, database, secure_cookie=False):
        if EXPERIMENTAL and Path(database).resolve() == CONTROL_DB.resolve():
            raise ValueError("Use a separate database for the stock experiment.")
        store.initialize(database)
        self.database = database
        self.secure_cookie = secure_cookie
        self.auth_lock = Lock()
        self.attempts = defaultdict(deque)
        self.password_slots = BoundedSemaphore(4)
        self.request_slots = BoundedSemaphore(128)
        self.export_slots = BoundedSemaphore(2)
        super().__init__(address, Handler)

    def process_request(self, request, client_address):
        if not self.request_slots.acquire(blocking=False):
            # Admission runs on the listener. A client that stopped reading cannot stall it.
            try:
                request.setblocking(False)
                request.sendall(BUSY_RESPONSE)
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.request_slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.request_slots.release()

    def limit_auth(self, source):
        with self.auth_lock:
            now = time.monotonic()
            for key in list(self.attempts):
                if not self.attempts[key] or self.attempts[key][-1] < now - 60:
                    del self.attempts[key]
            attempts = self.attempts[source]
            while attempts and attempts[0] < now - 60:
                attempts.popleft()
            if len(attempts) >= 30:
                raise store.Failure(
                    429, "Too many sign-in attempts. Try again in a minute."
                )
            attempts.append(now)


class DeadlineReader(io.RawIOBase):
    """Apply an idle and a total budget to every underlying socket read."""

    def __init__(self, raw, connection):
        self.raw = raw
        self.connection = connection
        self.deadline = time.monotonic() + REQUEST_READ_LIMIT

    def readable(self):
        return True

    def readinto(self, buffer):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Request read deadline reached.")
        self.connection.settimeout(min(SOCKET_TIMEOUT, remaining))
        try:
            return self.raw.readinto(buffer)
        finally:
            self.connection.settimeout(SOCKET_TIMEOUT)

    def close(self):
        try:
            self.raw.close()
        finally:
            super().close()


class Handler(BaseHTTPRequestHandler):
    server_version = "SentenceFirst/1"
    sys_version = ""
    rbufsize = 0

    def setup(self):
        super().setup()
        self.connection.settimeout(SOCKET_TIMEOUT)
        self.rfile = io.BufferedReader(DeadlineReader(self.rfile, self.connection))

    def log_message(self, fmt, *args):
        # Avoid logging invites, cookies, usernames or study content.
        if len(args) > 1 and str(args[1]).isdigit() and int(args[1]) >= 500:
            logging.error("Request failed with HTTP %s", args[1])

    def send_bytes(self, data, typ, status=200, headers=None, cache="no-store"):
        self.send_response(status)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def json(self, data, status=200, headers=None):
        self.send_bytes(
            store.dumps(data).encode(),
            "application/json; charset=utf-8",
            status,
            headers,
        )

    def request_data(self):
        origins = self.headers.get_all("Origin", [])
        hosts = self.headers.get_all("Host", [])
        if self.headers.get("Sec-Fetch-Site") == "cross-site" or (
            origins
            and (
                len(origins) != 1
                or len(hosts) != 1
                or not same_origin(origins[0], hosts[0], self.server.secure_cookie)
            )
        ):
            raise store.Failure(403, "Use the same site to submit this request.")
        if self.headers.get_content_type() != "application/json":
            raise store.Failure(415, "Send a JSON object.")
        lengths = self.headers.get_all("Content-Length", [])
        if self.headers.get_all("Transfer-Encoding") or len(lengths) > 1:
            raise store.Failure(400, "Send one fixed-length request body.")
        if not lengths:
            raise store.Failure(411, "Supply the request body length.")
        if not re.fullmatch(r"[0-9]{1,18}", lengths[0]):
            raise store.Failure(400, "Invalid request length.")
        length = int(lengths[0])
        if not 0 < length <= 16384:
            raise store.Failure(413, "Invalid request size.")
        try:
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError
            data = json.loads(raw.decode("utf-8"))
            # SQLite stores Unicode text and the study archives contain standard JSON.
            json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (UnicodeError, ValueError, RecursionError):
            raise store.Failure(400, "Invalid JSON.") from None
        if not isinstance(data, dict):
            raise store.Failure(400, "Send a JSON object.")
        return data

    def route(self):
        try:
            url = urlsplit(self.path)
            query = parse_qs(url.query, max_num_fields=16)
        except ValueError:
            raise store.Failure(400, "Invalid request URL.") from None
        path = url.path
        match = GAME_PATH.fullmatch(path)
        if path in WRITE_PATHS or (match and match[2] in ("commands", "notes")):
            allowed = ("POST",)
        elif (
            path in FILES or path in ("/rules.pdf", "/api/catalog", "/api/me") or match
        ):
            allowed = ("GET", "HEAD")
        else:
            raise store.Failure(404, "Endpoint unavailable.")
        if self.command not in allowed:
            return self.json(
                {"error": "Method unavailable for this endpoint."},
                405,
                {"Allow": ", ".join(allowed)},
            )
        is_post = self.command == "POST"
        if not is_post:
            if path in FILES:
                typ = (
                    mimetypes.guess_type(FILES[path].name)[0]
                    or "application/octet-stream"
                )
                headers = {}
                if typ == "text/html":
                    style = (
                        "style-src 'self' 'unsafe-inline'"
                        if path in ("/reference.html", "/screenshots/")
                        else "style-src 'self'"
                    )
                    headers["Content-Security-Policy"] = f"{PAGE_POLICY}; {style}"
                return self.send_bytes(
                    pack_file("Large-Type-Table-Reference.html")
                    if EXPERIMENTAL and path == "/reference.html"
                    else FILES[path].read_bytes(),
                    typ,
                    headers=headers,
                    cache="no-cache",
                )
            if path == "/rules.pdf":
                return self.send_bytes(
                    pack_file("Sentence-First-Illustrated.pdf"),
                    "application/pdf",
                    cache="private, max-age=3600",
                )
            if path == "/api/catalog":
                return self.json(published_catalog())
        data = self.request_data() if is_post else {}
        cookies = SimpleCookie()
        try:
            cookies.load(self.headers.get("Cookie", ""))
        except CookieError:
            cookies.clear()
        token = cookies[SESSION_COOKIE].value if SESSION_COOKIE in cookies else ""
        cookie_flags = "; HttpOnly; SameSite=Strict; Path=/" + (
            "; Secure" if self.server.secure_cookie else ""
        )
        with contextlib.closing(store.connect(self.server.database)) as db:
            if is_post and path in ("/api/register", "/api/login"):
                self.server.limit_auth(self.client_address[0])
                if not self.server.password_slots.acquire(blocking=False):
                    raise store.Failure(503, "Sign-in is busy. Try again shortly.")
                try:
                    token = store.authenticate(
                        db,
                        data.get("username"),
                        data.get("password"),
                        path == "/api/register",
                    )
                finally:
                    self.server.password_slots.release()
                return self.json(
                    {"ok": True},
                    headers={
                        "Set-Cookie": f"{SESSION_COOKIE}={token}; Max-Age={store.SESSION_TTL}"
                        + cookie_flags
                    },
                )
            user = store.user(db, token)
            if path == "/api/me" and not is_post:
                return self.json(
                    {
                        "user": user["username"] if user else None,
                        "games": store.list_games(db, user["id"]) if user else [],
                        "editions": EDITIONS,
                        "variant": VARIANT,
                        "open_placement_available": referees.DEFAULT
                        is not referees.legacy,
                        "engine": referees.DEFAULT.BUILD,
                    }
                )
            if user is None:
                raise store.Failure(401, "Sign in to your playtest account.")
            uid = user["id"]
            if path == "/api/logout" and is_post:
                db.execute(
                    "DELETE FROM sessions WHERE token_hash=?",
                    (store.token_hash(token),),
                )
                return self.json(
                    {"ok": True},
                    headers={
                        "Set-Cookie": f"{SESSION_COOKIE}=; Max-Age=0" + cookie_flags
                    },
                )
            if path == "/api/games" and is_post:
                return self.json(
                    store.create(
                        db,
                        uid,
                        data.get("seat"),
                        data.get("consent"),
                        data.get("open_placement", False),
                        data.get("live_doors"),
                    ),
                    201,
                )
            if path == "/api/join" and is_post:
                return self.json(
                    store.join(
                        db,
                        uid,
                        data.get("invite"),
                        data.get("consent"),
                        data.get("open_placement", False),
                    )
                )
            if match:
                mid, resource = match.groups()
                if not is_post and resource is None:
                    if "after" in query:
                        row = store.member(db, uid, mid)
                        if row["snapshot"]:
                            store.check_version(row)
                        if query["after"] == [str(row["revision"])]:
                            return self.json(
                                {"unchanged": True, "revision": row["revision"]}
                            )
                    return self.json(store.view(db, uid, mid))
                if is_post and resource == "commands":
                    accepted = store.submit(
                        db,
                        uid,
                        mid,
                        data.get("id"),
                        data.get("revision"),
                        data.get("action"),
                        data.get("seat"),
                    )
                    return self.json(store.view(db, uid, mid) | {"receipt": accepted})
                if not is_post and resource == "export":
                    scope = query.get("scope", ["public"])[0]
                    if not self.server.export_slots.acquire(blocking=False):
                        raise store.Failure(
                            503, "Both export slots are busy. Try again shortly."
                        )
                    try:
                        payload = archive(db, uid, mid, scope)
                        return self.send_bytes(
                            payload,
                            "application/zip",
                            headers={
                                "Content-Disposition": f'attachment; filename="Sentence-First-{mid}-{scope}.zip"'
                            },
                        )
                    finally:
                        self.server.export_slots.release()
                if is_post and resource == "notes":
                    store.record_note(
                        db,
                        uid,
                        mid,
                        data.get("text"),
                        data.get("revision"),
                        data.get("id"),
                        data.get("seat"),
                        data.get("question_id"),
                        data.get("context_revision"),
                    )
                    return self.json({"ok": True}, 201)
        raise store.Failure(404, "Endpoint unavailable.")

    def handle_request(self):
        try:
            self.route()
        except store.Failure as err:
            retry = {429: "60", 503: "1"}.get(err.status)
            self.json(
                {"error": str(err)},
                err.status,
                {"Retry-After": retry} if retry else None,
            )
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except sqlite3.OperationalError:
            logging.exception("Database operation failed")
            self.json(
                {
                    "error": "Database temporarily unavailable. Retry your original request."
                },
                503,
            )
        except Exception:
            logging.exception("Uncaught request failure")
            self.json({"error": "The server could not complete this request."}, 500)

    do_GET = do_HEAD = do_POST = do_OPTIONS = do_PUT = do_PATCH = do_DELETE = (
        handle_request
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument(
        "--db",
        type=Path,
        default=ROOT / "var" / f"sentence-first-{EDITION}.sqlite3"
        if EXPERIMENTAL
        else CONTROL_DB,
    )
    p.add_argument(
        "--secure-cookie",
        action="store_true",
        help="Require HTTPS for login cookies when using a TLS reverse proxy.",
    )
    a = p.parse_args()
    with TableServer((a.host, a.port), a.db, a.secure_cookie) as http:
        print(
            f"Sentence First listening at http://{a.host}:{http.server_address[1]} using {a.db}",
            flush=True,
        )
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
