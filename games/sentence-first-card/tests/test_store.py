"""SQLite durability, secrecy and analysis contracts of the actual command entry point."""

import concurrent.futures
import contextlib
import io
import json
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


if __name__ == "__main__":
    unittest.main()
