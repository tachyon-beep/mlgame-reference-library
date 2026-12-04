"""SQLite durability, secrecy and analysis contracts of the actual command entry point."""

import concurrent.futures
import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from webgame import engine, export, lifecycle, replay, store
from webgame.catalog import CARDS
from webgame.common import spawn_piece


class StoreTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "room.db"
        store.initialize(self.path)
        self.db = store.connect(self.path)
        self.addCleanup(self.db.close)
        for name in ("alice-test", "wonder-test", "unseated"):
            store.authenticate(self.db, name, "study-password", True)
        g = store.create(self.db, 1, "alice", True)
        self.mid = g["id"]
        store.join(self.db, 2, g["invite"], True)

    def test_seats_and_passwords(self):
        token = store.authenticate(self.db, "ALICE-test", "study-password")
        self.assertEqual(store.user(self.db, token)["id"], 1)
        self.assertNotIn(
            token, repr(self.db.execute("SELECT token_hash FROM sessions").fetchall())
        )
        with self.assertRaises(store.Failure):
            store.authenticate(self.db, "alice-test", "wrong-study-password")
        with self.assertRaises(store.Failure):
            store.view(self.db, 3, self.mid)
        with self.assertRaises(store.Failure):
            export.archive(self.db, 3, self.mid, "public")
        with self.assertRaises(store.Failure):
            export.archive(self.db, 1, self.mid, "analysis")

    def test_failed_session_write_rolls_back_registration(self):
        self.db.execute("""CREATE TEMP TRIGGER unavailable BEFORE INSERT ON sessions
                           BEGIN SELECT RAISE(ABORT, 'storage unavailable'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            store.authenticate(self.db, "returning-player", "study-password", True)
        self.assertIsNone(self.db.execute(
            "SELECT id FROM accounts WHERE username='returning-player'"
        ).fetchone())
        self.db.execute("DROP TRIGGER unavailable")
        token = store.authenticate(self.db, "returning-player", "study-password", True)
        self.assertEqual(store.user(self.db, token)["username"], "returning-player")

    def test_duplicate_stale_and_restart(self):
        c = store.view(self.db, 2, self.mid)["choices"][0]["id"]

        def deliver(command):
            with contextlib.closing(store.connect(self.path)) as conn:
                try:
                    return store.submit(conn, 2, self.mid, command, 1, c)
                except store.Failure as e:
                    return e.status

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(
                list(pool.map(deliver, ["duplicate-1", "duplicate-1"])), [2, 2]
            )
        self.assertEqual(deliver("stale-123"), 409)
        with self.assertRaises(store.Failure):
            store.submit(self.db, 2, self.mid, "duplicate-1", 1, "wake_up")
        v = store.view(self.db, 1, self.mid)
        self.assertEqual(v["revision"], 2)
        with self.assertRaises(store.Failure):
            store.submit(
                self.db, 1, self.mid, "invalid-choice", 2, "an impossible move"
            )
        self.assertEqual(store.view(self.db, 1, self.mid), v)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM commands").fetchone()[0], 1
        )
        store.initialize(self.path)
        with contextlib.closing(store.connect(self.path)) as fresh:
            self.assertEqual(store.view(fresh, 1, self.mid), v)

    def test_real_ending_and_replay(self):
        # No concessions of the match. Run both opener rounds, then let clock income end it.
        for turn in range(400):
            actors = [store.view(self.db, uid, self.mid) for uid in (1, 2)]
            if actors[0]["status"] == "finished":
                break
            for uid, v in enumerate(actors, 1):
                moves = [o["id"] for o in v["choices"] if o["id"] != "wake_up"]
                if not moves:
                    continue
                # Drafts require toggling new options until the joint confirmation appears.
                preferred = ("decline", "done", '["pass"]', "submit", "confirm")
                move = next((a for a in preferred if a in moves), moves[0])
                store.submit(
                    self.db, uid, self.mid, f"command-{turn:04d}", v["revision"], move
                )
                break
            else:
                self.fail("No choice in a live match")
        else:
            self.fail("No normal ending")
        path = self.path.with_suffix(".zip")
        path.write_bytes(export.archive(self.db, 1, self.mid, "analysis"))
        result = replay.verify(path)
        self.assertEqual(result["winner"], "wonderland")
        self.assertEqual(result["scores"], actors[0]["state"]["scores"])
        with ZipFile(path) as z:
            self.assertIn(b"age_rank", z.read("income.csv"))
            self.assertIn(b"notice", z.read("income.csv"))
        public = export.archive(self.db, 1, self.mid, "public")
        with ZipFile(io.BytesIO(public)) as z:
            self.assertNotIn("replay.json", z.namelist())
            self.assertNotIn("hand", json.loads(z.read("position.json")))

    def test_hidden_observations(self):
        s = lifecycle.new_game(84)
        ids = [cid for cid, c in CARDS.items() if c["kind"] == "objection"][:3]

        def concealed(card):
            uid = spawn_piece(
                s,
                CARDS[card]["name"],
                "sleeve",
                "wonderland",
                "O1",
                known=False,
                card=card,
                paid=1,
            )
            s["hands"]["wonderland"] = [card]
            s["drafts"]["wonderland"] = {"discard": [card]}
            v = engine.project(s, "alice")
            self.assertNotIn(card, json.dumps(v, ensure_ascii=False))
            self.assertEqual(
                engine.project(s, "wonderland")["pieces"][uid]["name"],
                CARDS[card]["name"],
            )
            del s["pieces"][uid]
            s["next_piece"] -= 1
            return v

        self.assertEqual(concealed(ids[0]), concealed(ids[2]))

    def test_private_prediction_before_disclosure(self):
        store.record_note(self.db, 1, self.mid, "I expect a raised requirement.", 1)
        store.submit(self.db, 2, self.mid, "placed-0001", 1, "place/O1")
        with self.assertRaises(store.Failure):
            store.record_note(self.db, 1, self.mid, "Stale prediction", 1)
        for account, expected in [(1, True), (2, False)]:
            with ZipFile(io.BytesIO(export.archive(self.db, account, self.mid, "seat"))) as z:
                notes = [json.loads(line) for line in z.read("notes.jsonl").splitlines()]
                self.assertEqual(bool(notes), expected)
                if notes:
                    self.assertEqual(notes[0]["revision"], 1)
        store.submit(self.db, 1, self.mid, "early-0001", 2, "wake_up")
        with ZipFile(io.BytesIO(export.archive(self.db, 2, self.mid, "analysis"))) as z:
            self.assertEqual(json.loads(z.read("notes.jsonl"))["role"], "alice")
            codes = json.loads(z.read("manifest.json"))["participants"]
            self.assertEqual(len(set(codes.values())), 2)
        self.db.execute("UPDATE matches SET engine_build='different' WHERE id=?", (self.mid,))
        for scope in ("public", "seat", "analysis"):
            with self.assertRaises(store.Failure):
                export.archive(self.db, 1, self.mid, scope)

    def test_context_question_and_export_survive_retry_and_reopen(self):
        answer = ("The route changed.", 2, "answer-0001", "alice", "unclear-decision", 2)
        with self.assertRaises(store.Failure):
            store.record_note(self.db, 1, self.mid, "Too early", 1, "active-0001", "alice", "unclear-decision", 1)
        store.submit(self.db, 1, self.mid, "ending-0001", 1, "wake_up")
        prompt = store.view(self.db, 1, self.mid)["closing_prompt"]
        self.assertEqual((prompt["id"], prompt["revision"]), ("unclear-decision", 2))
        with self.assertRaises(store.Failure):
            store.record_note(self.db, 1, self.mid, *answer[:-1], 1)
        store.record_note(self.db, 1, self.mid, *answer)
        with contextlib.closing(store.connect(self.path)) as resumed:
            store.record_note(resumed, 1, self.mid, *answer)
            with self.assertRaises(store.Failure):
                store.record_note(resumed, 1, self.mid, *answer[:2], "second-id", *answer[3:])
            self.assertEqual(store.view(resumed, 2, self.mid)["my_notes"], [])
            with ZipFile(io.BytesIO(export.archive(resumed, 2, self.mid, "analysis"))) as archive:
                [response] = json.loads(archive.read("manifest.json"))["playtest_answers"]
                self.assertEqual(response, dict(role="alice", question_id="unclear-decision", context_revision=2, message=answer[0]))
                self.assertEqual(json.loads(archive.read("notes.jsonl"))["question_id"], prompt["id"])
            with ZipFile(io.BytesIO(export.archive(resumed, 2, self.mid, "public"))) as archive:
                self.assertNotIn("playtest_answers", json.loads(archive.read("manifest.json")))

    def test_end_prompt_refers_to_own_sleeve_or_latest_concession(self):
        events = [
            dict(kind="notion_voiced", revision=3, data=dict(seat="alice", name="A Little Courage", origin="sleeve")),
            dict(kind="let_it_pass", revision=5, data={}),
            dict(kind="notion_voiced", revision=6, data=dict(seat="wonderland", name="Overruled!", origin="hand")),
        ]
        alice = store.closing_prompt(events, "alice", 9)
        self.assertEqual((alice["id"], alice["revision"]), ("sleeve-expectation", 3))
        self.assertIn("A Little Courage", alice["question"])
        world = store.closing_prompt(events, "wonderland", 9)
        self.assertEqual((world["id"], world["revision"]), ("unmet-requirement", 5))

    def test_interrupted_note_acknowledgement_and_seat_privacy(self):
        with self.assertRaises(store.Failure) as wrong_seat:
            store.submit(self.db, 2, self.mid, "old-window", 1, "wake_up", "alice")
        self.assertEqual(wrong_seat.exception.status, 403)
        with self.assertRaises(store.Failure):
            store.record_note(self.db, 2, self.mid, "From another seat", 1, "tablet-note", "alice")
        store.record_note(self.db, 1, self.mid, "Before the reveal", 1, "tablet-note")
        store.submit(self.db, 2, self.mid, "placed-0001", 1, "place/O1")
        with contextlib.closing(store.connect(self.path)) as resumed:
            store.record_note(resumed, 1, self.mid, "Before the reveal", 1, "tablet-note")
            for text, rev in (("Other reading", 1), ("Before the reveal", 2)):
                with self.assertRaises(store.Failure):
                    store.record_note(resumed, 1, self.mid, text, rev, "tablet-note")
            notes = store.view(resumed, 1, self.mid)["my_notes"]
            self.assertEqual([(n["message"], n["revision"]) for n in notes], [("Before the reveal", 1)])
            self.assertEqual(store.view(resumed, 2, self.mid)["my_notes"], [])

    def test_replay_checks_study_files_and_old_export(self):
        store.submit(self.db, 1, self.mid, "early-0001", 1, "wake_up")
        with ZipFile(io.BytesIO(export.archive(self.db, 1, self.mid, "analysis"))) as archive:
            original = {name: archive.read(name) for name in archive.namelist()}

        def packed(files):
            stream = io.BytesIO()
            with ZipFile(stream, "w") as archive:
                for name, data in files.items():
                    archive.writestr(name, data)
            stream.seek(0)
            return stream

        trace = json.loads(original["replay.json"])
        trace["commands"][0]["phase"] = "ended"
        events = [json.loads(line) for line in original["events.jsonl"].splitlines()]
        events[-1]["seq"] += 1
        for name, changed in (
            ("position.json", "{}"),
            ("events.jsonl", export.lines(events)),
            ("replay.json", json.dumps(trace)),
            ("cooperation.csv", ""),
            ("visit-baselines.csv", ""),
            ("decisions.csv", ""),
            ("chapters.csv", ""),
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                replay.verify(packed(original | {name: changed}))
        manifest = json.loads(original["manifest.json"])
        manifest["schema"] = "sentence-first.study.1"
        del original["visit-baselines.csv"]
        self.assertEqual(
            replay.verify(packed(original | {"manifest.json": json.dumps(manifest)}))["winner"],
            "wonderland",
        )


if __name__ == "__main__":
    unittest.main()
