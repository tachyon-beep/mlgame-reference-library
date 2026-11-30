"""Run the two-seat Sentence First table with a local SQLite database."""

import argparse
import contextlib
import functools
import json
import logging
import mimetypes
import re
import sqlite3
import time
from collections import defaultdict, deque
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

from . import store
from .catalog import EDITIONS, FIGURES, ROOT, STOCK
from .export import archive

STATIC = Path(__file__).with_name("static")
FILES = {
    "/": STATIC / "index.html",
    "/style.css": STATIC / "style.css",
    "/app.js": STATIC / "app.js",
    "/assets/cover-alice-and-the-cards.png": STATIC
    / "assets"
    / "cover-alice-and-the-cards.png",
    "/reference.html": ROOT / "alice" / "aids" / "Large-Type-Table-Reference.html",
}


@functools.cache
def book():
    pack = ROOT / "releases" / f"Sentence-First-Playtest-Pack-{EDITIONS['alice']}.zip"
    with ZipFile(pack) as z:
        return z.read("Sentence-First-Illustrated.pdf")


class TableServer(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True

    def __init__(self, address, database, secure_cookie=False):
        store.initialize(database)
        self.database = database
        self.secure_cookie = secure_cookie
        self.auth_lock = Lock()
        self.attempts = defaultdict(deque)
        super().__init__(address, Handler)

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


class Handler(BaseHTTPRequestHandler):
    server_version = "SentenceFirst/1"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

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
        self.wfile.write(data)

    def json(self, data, status=200, headers=None):
        self.send_bytes(
            store.dumps(data).encode(),
            "application/json; charset=utf-8",
            status,
            headers,
        )

    def request_data(self):
        origin = self.headers.get("Origin")
        if origin and urlsplit(origin).netloc != self.headers.get("Host"):
            raise store.Failure(403, "Use the same site to submit this request.")
        if self.headers.get_content_type() != "application/json":
            raise store.Failure(415, "Send a JSON object.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise store.Failure(400, "Invalid request length.") from None
        if not 0 < length <= 16384:
            raise store.Failure(413, "Invalid request size.")
        try:
            data = json.loads(self.rfile.read(length))
        except (UnicodeError, ValueError):
            raise store.Failure(400, "Invalid JSON.") from None
        if not isinstance(data, dict):
            raise store.Failure(400, "Send a JSON object.")
        return data

    def route(self, is_post):
        url = urlsplit(self.path)
        path = url.path
        query = parse_qs(url.query)
        if not is_post:
            if path in FILES:
                typ = (
                    mimetypes.guess_type(FILES[path].name)[0]
                    or "application/octet-stream"
                )
                return self.send_bytes(FILES[path].read_bytes(), typ, cache="no-cache")
            if path == "/rules.pdf":
                return self.send_bytes(
                    book(), "application/pdf", cache="private, max-age=3600"
                )
            if path == "/api/catalog":
                return self.json(STOCK | {"figures": FIGURES})
        if not path.startswith("/api/"):
            raise store.Failure(404, "Page unavailable.")
        data = self.request_data() if is_post else {}
        cookies = SimpleCookie()
        cookies.load(self.headers.get("Cookie", ""))
        token = cookies["sf_session"].value if "sf_session" in cookies else ""
        cookie_flags = "; HttpOnly; SameSite=Strict; Path=/" + (
            "; Secure" if self.server.secure_cookie else ""
        )
        with contextlib.closing(store.connect(self.server.database)) as db:
            if is_post and path in ("/api/register", "/api/login"):
                self.server.limit_auth(self.client_address[0])
                token = store.authenticate(
                    db,
                    data.get("username"),
                    data.get("password"),
                    path == "/api/register",
                )
                return self.json(
                    {"ok": True},
                    headers={
                        "Set-Cookie": f"sf_session={token}; Max-Age={store.SESSION_TTL}"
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
                    headers={"Set-Cookie": "sf_session=; Max-Age=0" + cookie_flags},
                )
            if path == "/api/games" and is_post:
                return self.json(
                    store.create(db, uid, data.get("seat"), data.get("consent")), 201
                )
            if path == "/api/join" and is_post:
                return self.json(
                    store.join(db, uid, data.get("invite"), data.get("consent"))
                )
            match = re.fullmatch(
                r"/api/games/([A-Za-z0-9_-]{12})(?:/(commands|export|notes))?", path
            )
            if match:
                mid, resource = match.groups()
                if not is_post and resource is None:
                    if "after" in query:
                        row = store.member(db, uid, mid)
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
                    )
                    return self.json(store.view(db, uid, mid) | {"receipt": accepted})
                if not is_post and resource == "export":
                    scope = query.get("scope", ["public"])[0]
                    payload = archive(db, uid, mid, scope)
                    return self.send_bytes(
                        payload,
                        "application/zip",
                        headers={
                            "Content-Disposition": f'attachment; filename="Sentence-First-{mid}-{scope}.zip"'
                        },
                    )
                if is_post and resource == "notes":
                    store.record_note(
                        db, uid, mid, data.get("text"), data.get("revision")
                    )
                    return self.json({"ok": True}, 201)
        raise store.Failure(404, "Endpoint unavailable.")

    def handle_request(self, is_post):
        try:
            self.route(is_post)
        except store.Failure as err:
            self.json({"error": str(err)}, err.status)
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

    def do_GET(self):
        self.handle_request(False)

    def do_POST(self):
        self.handle_request(True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--db", type=Path, default=ROOT / "var" / "sentence-first.sqlite3")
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
