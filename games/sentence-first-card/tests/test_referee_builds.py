"""Persist and resume games whose referee, stock and setup predate the running server."""

import io
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from tests.test_attempts import fixture
from webgame import engine, export, referees, replay, store
from webgame.catalog import CANDIDATE, CARDS, EDITION, ROOT


class RefereeBuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "table.sqlite3"
        # Actual v4 table schema including a pre-upgrade, outstanding invitation.
        with closing(sqlite3.connect(self.path)) as db, db:
            for filename in (
                "schema.sql",
                "schema-v2.sql",
                "schema-v3.sql",
                "schema-v4.sql",
            ):
                db.executescript(store.SCHEMA.with_name(filename).read_text())
            db.executemany(
                "INSERT INTO accounts(username,salt,password_hash) VALUES(?,X'00',X'00')",
                [("alice",), ("wonderland",)],
            )
            db.execute("INSERT INTO participants(account) SELECT id FROM accounts")
            db.execute(
                """INSERT INTO matches(id,invite,status,alice_version,docket_version,content_hash,
                                       engine_build,seed,created,updated)
                   VALUES('historical','legacy-token','waiting',?,?,?,?,14,'start','start')""",
                (
                    EDITION,
                    store.EDITIONS["docket"],
                    store.CONTENT_HASH,
                    referees.legacy.BUILD,
                ),
            )
            db.execute("INSERT INTO seats VALUES('historical','alice',1,'start')")
        store.initialize(self.path)
        self.db = store.connect(self.path)
        self.addCleanup(self.db.close)

    def finish_and_replay(self, mid, *, historical, open_placement):
        v = store.view(self.db, 2, mid)
        expected = referees.legacy if historical else engine
        self.assertEqual((v["engine"], v["legacy"]), (expected.BUILD, historical))
        self.assertEqual(v["open_placement"], open_placement)
        self.assertTrue(
            store.submit(
                self.db, 2, mid, "first-move", 1, v["choices"][0]["id"], "wonderland"
            )
        )
        with closing(store.connect(self.path)) as resumed:
            next_view = store.view(resumed, 1, mid)
            self.assertEqual(next_view["engine"], expected.BUILD)
            store.submit(resumed, 1, mid, "stop-playtest", 2, "wake_up")
            blob = export.archive(resumed, 1, mid, "analysis")
        with ZipFile(io.BytesIO(blob)) as z:
            manifest = json.loads(z.read("manifest.json"))
            self.assertEqual(manifest["engine"], expected.BUILD)
            self.assertEqual(manifest.get("open_placement", False), open_placement)
            events = [json.loads(line) for line in z.read("events.jsonl").splitlines()]
            if historical:
                self.assertTrue(all("docket_refs" not in e["data"] for e in events))
        self.assertEqual(replay.verify(io.BytesIO(blob))["winner"], "wonderland")

    def test_both_builds_and_agreement_share_one_database(self):
        with patch.object(referees, "DEFAULT", engine):
            fresh = store.create(self.db, 1, "alice", True, True)
        with self.assertRaisesRegex(store.Failure, "Select Open placement"):
            store.join(self.db, 2, fresh["invite"], True)
        self.assertEqual(store.view(self.db, 1, fresh["id"])["revision"], 0)
        store.join(self.db, 2, fresh["invite"], True, True)
        store.join(self.db, 2, "legacy-token", True)
        self.finish_and_replay("historical", historical=True, open_placement=False)
        self.finish_and_replay(fresh["id"], historical=False, open_placement=True)

    def test_open_placement_identifies_personages_and_preserves_private_sleeves(self):
        personage = next(cid for cid, c in CARDS.items() if c["kind"] == "personage")
        plan = next(cid for cid, c in CARDS.items() if c["kind"] == "objection")
        for enabled in (False, True):
            with self.subTest(open_placement=enabled):
                s = fixture()
                s.update(
                    phase="wandering",
                    actor="wonderland",
                    visit=None,
                    open_placement=enabled,
                    turns={"wonderland": 3, "alice": 3},
                )
                s["hands"]["wonderland"] = [personage, plan]
                s["known_hand"] = []
                options = engine.options(s, "wonderland")
                placements = {
                    json.loads(o["id"])[-1]: o["id"]
                    for o in options
                    if o["id"].startswith('["personage",')
                }
                self.assertEqual(
                    set(placements), {"open"} if enabled else {"open", "hidden"}
                )
                if enabled:
                    with self.assertRaisesRegex(ValueError, "unavailable"):
                        engine.advance(
                            s,
                            "wonderland",
                            placements["open"].replace('"open"', '"hidden"'),
                        )
                events = engine.advance(
                    s, "wonderland", placements["open" if enabled else "hidden"]
                )
                alice = engine.project(s, "alice")
                figure = next(
                    p for p in alice["pieces"].values() if p["kind"] == "personage"
                )
                self.assertEqual(
                    figure["name"],
                    CARDS[personage]["name"] if enabled else "Face-down Personage",
                )
                self.assertNotIn("reveal", [event["kind"] for event in events])
                self.assertNotIn(plan, alice["hand"])
                engine.advance(
                    s,
                    "alice",
                    next(
                        o["id"]
                        for o in engine.options(s, "alice")
                        if o["label"] == "Pass"
                    ),
                )
                sleeve = next(
                    o["id"]
                    for o in engine.options(s, "wonderland")
                    if o["id"].startswith('["sleeve",')
                )
                engine.advance(s, "wonderland", sleeve)
                marker = next(
                    p
                    for p in engine.project(s, "alice")["pieces"].values()
                    if p["kind"] == "sleeve"
                )
                self.assertEqual(marker["name"], "Sleeved Notion")
                self.assertNotIn("card", marker)

    @unittest.skipUnless(
        EDITION == CANDIDATE, "Historical archives use the candidate stock"
    )
    def test_original_scored_archives_replay_and_project_under_original_engine(self):
        for seed, events in ((708, 191), (967, 240)):
            views = []
            path = ROOT / f"webgame/study/stock-experiment-replays/combined-{seed}.zip"
            result = replay.verify(
                path, lambda rev, view: views.append(view), view="public"
            )
            self.assertEqual(result["events"], events)
            self.assertIn("temper", next(iter(views[0]["pieces"].values())))
            self.assertNotIn("hands", views[0])
