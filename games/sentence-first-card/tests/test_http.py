"""Ordinary HTTP clients exercise the handler and SQLite without opening a network port."""

import contextlib
import io
import json
import tempfile
import unittest
from http.client import HTTPResponse
from pathlib import Path
from threading import BoundedSemaphore
from unittest.mock import Mock, patch
from zipfile import ZipFile

from webgame import server, store


class BufferedConnection:
    def __init__(self, data):
        self.incoming = io.BytesIO(data)
        self.outgoing = io.BytesIO()

    def makefile(self, *args):
        return self.incoming

    def settimeout(self, seconds):
        pass

    def sendall(self, data):
        self.outgoing.write(data)


class HTTPTable(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "table.db"
        with patch.object(server.ThreadingHTTPServer, "__init__", return_value=None):
            self.table = server.TableServer(("127.0.0.1", 0), self.path)

    def request(self, method, path, *, data=None, cookie="", headers=None):
        body = (
            data
            if isinstance(data, bytes)
            else (json.dumps(data).encode() if data is not None else b"")
        )
        fields = {"Host": "study.test"}
        if body:
            fields.update(
                {"Content-Type": "application/json", "Content-Length": str(len(body))}
            )
        if cookie:
            fields["Cookie"] = cookie
        fields.update(headers or {})
        start = f"{method} {path} HTTP/1.1\r\n"
        head = start + "".join(f"{k}: {v}\r\n" for k, v in fields.items()) + "\r\n"
        conn = BufferedConnection(head.encode("ascii") + body)
        server.Handler(conn, ("127.0.0.1", 80), self.table)
        response = HTTPResponse(
            BufferedConnection(conn.outgoing.getvalue()), method=method
        )
        response.begin()
        self.addCleanup(response.close)
        return response

    def register(self, name):
        result = self.request(
            "POST",
            "/api/register",
            data={"username": name, "password": "study-password"},
            headers={"Origin": "http://study.test"},
        )
        self.assertEqual(result.status, 200)
        cookie = result.getheader("Set-Cookie")
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Strict", cookie)
        return cookie.split(";", 1)[0]

    def test_browser_seats_and_resume_across_build_change(self):
        guest = self.request("GET", "/api/me")
        self.assertIsNone(json.loads(guest.read())["user"])
        alice, wonder = self.register("alice-test"), self.register("wonder-test")
        made = self.request(
            "POST", "/api/games", cookie=alice, data={"seat": "alice", "consent": True}
        )
        self.assertEqual(made.status, 201)
        game = json.loads(made.read())
        path = "/api/games/" + game["id"]
        joined = self.request(
            "POST",
            "/api/join",
            cookie=wonder,
            data={"invite": game["invite"], "consent": True},
        )
        self.assertEqual(joined.status, 200)
        self.assertEqual(self.request("GET", path).status, 401)
        self.table.export_slots = BoundedSemaphore(1)
        with self.table.export_slots:
            with self.assertLogs(level="ERROR"):
                busy = self.request("GET", path + "/export", cookie=alice)
            self.assertEqual((busy.status, busy.getheader("Retry-After")), (503, "1"))
            self.assertEqual(self.request("GET", path, cookie=wonder).status, 200)
        self.assertEqual(
            self.request("GET", path + "/export?scope=analysis", cookie=alice).status,
            409,
        )
        self.assertEqual(
            self.request("GET", path + "/export", cookie=alice).status, 200
        )
        poll = self.request("GET", path + "?after=1", cookie=alice)
        self.assertEqual(json.loads(poll.read()), {"unchanged": True, "revision": 1})
        note = {
            "text": "I expect a costly first visit.",
            "revision": 1,
            "id": "opening-note-1",
        }
        for _ in range(2):
            self.assertEqual(
                self.request("POST", path + "/notes", data=note, cookie=alice).status,
                201,
            )
        with contextlib.closing(store.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM notes").fetchone()[0], 1)
            db.execute(
                "UPDATE matches SET engine_build='older' WHERE id=?", (game["id"],)
            )
        self.assertEqual(
            self.request("GET", path + "?after=1", cookie=alice).status, 409
        )

    def test_screenshot_gallery_serves_documented_frames(self):
        gallery = self.request("GET", "/screenshots/")
        self.assertEqual(gallery.status, 200)
        self.assertIn(b"combined-967/r039-alice-decision.png", gallery.read())
        base = "/screenshots/combined-967/"
        receipt = json.loads(self.request("GET", base + "screenshots.json").read())
        image = self.request("GET", base + receipt["frames"][0]["file"])
        self.assertEqual(image.getheader("Content-Type"), "image/png")
        self.assertTrue(image.read().startswith(b"\x89PNG"))
        self.assertEqual(self.request("GET", base + "analysis.zip").status, 404)

    def test_published_manual_and_both_tea_offers(self):
        public = json.loads(self.request("GET", "/api/catalog").read())
        expected = (
            "0001-20261130T1249Z"
            if server.EDITION == server.EDITORIAL
            else server.EDITION
        )
        self.assertEqual(
            (public["alice"], public["manual"]), (server.EDITION, expected)
        )
        uses_beats = server.EDITION in (server.BEATS, server.HEARTS)
        self.assertEqual(public["visit_unit"], "Beat" if uses_beats else "Minute")
        for door in ("D26", "D27"):
            self.assertEqual(
                public["doors"][door]["heart_from"],
                "III" if server.EDITION == server.HEARTS else None,
            )
        if uses_beats:
            self.assertIn("The Beat and payments stand.", public["cards"]["c08-7"]["text"])
            self.assertIn(b"Beat", self.request("GET", "/reference.html").read())
        for copy in ("c07-1", "c07-2"):
            text = public["cards"][copy]["text"]
            self.assertEqual(text.count("Raise Manners by 1."), 1)
            self.assertIn(
                "Lower Manners by 1 and advance another live Door one row", text
            )
            self.assertIn("Never repeat the advance.", text)
            self.assertEqual(
                public["cards"][copy]["page"] + public["guide_pages"],
                81 if uses_beats or server.EDITION == server.EDITORIAL else 74,
            )
            if server.EDITION == server.HEARTS:
                self.assertEqual(text, server.STOCK["cards"][copy]["text"])
            else:
                self.assertTrue(
                    server.STOCK["cards"][copy]["text"].endswith("Alice chooses one offer.")
                )
        with ZipFile(
            server.ROOT / "releases" / f"Sentence-First-Playtest-Pack-{expected}.zip"
        ) as z:
            self.assertEqual(
                self.request("GET", "/rules.pdf").read(),
                z.read("Sentence-First-Illustrated.pdf"),
            )

    def test_http_contract_and_html_reference(self):
        page = self.request("HEAD", "/")
        self.assertEqual(page.status, 200)
        self.assertGreater(int(page.getheader("Content-Length")), 0)
        self.assertEqual(page.read(), b"")
        self.assertIn("script-src 'self'", page.getheader("Content-Security-Policy"))
        reference = self.request("GET", "/reference.html")
        self.assertIn(
            "style-src 'self' 'unsafe-inline'",
            reference.getheader("Content-Security-Policy"),
        )
        self.assertIn(b"Morning", reference.read())
        wrong_method = self.request("GET", "/api/register")
        self.assertEqual(
            (wrong_method.status, wrong_method.getheader("Allow")), (405, "POST")
        )
        for body, mime, expected in (
            (b"{", "application/json", 400),
            (b"[]", "application/json", 400),
            (b"hello", "text/plain", 415),
        ):
            result = self.request(
                "POST", "/api/login", data=body, headers={"Content-Type": mime}
            )
            self.assertEqual(result.status, expected)

    def test_proxy_origin_and_bounded_sign_in(self):
        self.table.secure_cookie = True
        credentials = {"username": "test-seat", "password": "study-password"}
        wrong_scheme = self.request(
            "POST",
            "/api/register",
            data=credentials,
            headers={"Origin": "http://study.test"},
        )
        self.assertEqual(wrong_scheme.status, 403)
        with contextlib.ExitStack() as stack:
            while self.table.password_slots.acquire(blocking=False):
                stack.callback(self.table.password_slots.release)
            with self.assertLogs(level="ERROR"):
                busy = self.request(
                    "POST",
                    "/api/register",
                    data=credentials,
                    headers={"Origin": "https://study.test"},
                )
            self.assertEqual((busy.status, busy.getheader("Retry-After")), (503, "1"))
        saved = self.request(
            "POST",
            "/api/register",
            data=credentials,
            headers={"Origin": "https://study.test"},
        )
        self.assertEqual(saved.status, 200)
        self.assertIn("; Secure", saved.getheader("Set-Cookie"))

    def test_worker_slot_lifetime(self):
        self.table.request_slots = BoundedSemaphore(1)
        connection, address = Mock(), ("127.0.0.1", 32123)
        with patch.object(
            server.ThreadingHTTPServer,
            "process_request",
            side_effect=RuntimeError("worker unavailable"),
        ):
            with self.assertRaises(RuntimeError):
                self.table.process_request(connection, address)
        self.assertTrue(self.table.request_slots.acquire(blocking=False))
        self.table.process_request(connection, address)
        connection.setblocking.assert_called_once_with(False)
        connection.sendall.assert_called_once_with(server.BUSY_RESPONSE)
        connection.close.assert_called_once()
        with (
            patch.object(self.table, "finish_request", side_effect=TimeoutError),
            patch.object(self.table, "handle_error") as failed,
        ):
            self.table.process_request_thread(Mock(), address)
        failed.assert_called_once()
        self.assertTrue(self.table.request_slots.acquire(blocking=False))
        self.table.request_slots.release()

    def test_socket_reads_observe_an_absolute_deadline(self):
        connection = Mock()
        with patch.object(server.time, "monotonic", side_effect=(0, 29, 31)):
            with server.DeadlineReader(io.BytesIO(b"next"), connection) as reader:
                self.assertEqual(reader.readinto(bytearray(1)), 1)
                connection.settimeout.assert_any_call(1)
                connection.settimeout.assert_called_with(server.SOCKET_TIMEOUT)
                with self.assertRaises(TimeoutError):
                    reader.readinto(bytearray(1))
