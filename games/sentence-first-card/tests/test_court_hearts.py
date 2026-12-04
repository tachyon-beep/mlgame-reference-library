"""Replays for the printed hearts on The Jurors and The Hatter Gives Evidence."""

import contextlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_attempts import NERVE, TALL, card, fixture
from webgame import attempts, engine, store
from webgame.catalog import BEATS, DOORS, EDITION, EXPERIMENTAL, HEARTS, ROOT


def run_commands(position, actions):
    """Replay the commands after a save/load and compare every receipt and state."""
    resumed = json.loads(json.dumps(position))
    events = []
    for action in actions:
        receipt = engine.advance(position, position["actor"], action)
        replay = engine.advance(resumed, resumed["actor"], action)
        if (receipt, engine.digest(position)) != (replay, engine.digest(resumed)):
            raise AssertionError(f"Replay diverged on {action}")
        events.extend(receipt)
    return events


def old_table(path, mid=None):
    """Called in a fresh interpreter running the issued Beat catalogue."""
    store.initialize(path)
    with contextlib.closing(store.connect(path)) as db:
        if mid is None:
            for name in ("alice-court", "wonder-court"):
                store.authenticate(db, name, "study-password", True)
            room = store.create(db, 1, "alice", True)
            mid = room["id"]
            store.join(db, 2, room["invite"], True)
            for uid in (1, 2):
                view = store.view(db, uid, mid)
                moves = [c["id"] for c in view["choices"] if c["id"] != "wake_up"]
                if moves:
                    store.submit(
                        db, uid, mid, "historic-move", view["revision"], moves[0]
                    )
                    break
            else:
                raise AssertionError("No opening move available")
        view = store.view(db, 1, mid)
        pins = db.execute(
            "SELECT alice_version, docket_version, content_hash, engine_build FROM matches WHERE id=?",
            (mid,),
        ).fetchone()
        return [mid, list(pins), view["revision"], engine.digest(view["state"])]


class CourtHeartReplays(unittest.TestCase):
    @unittest.skipUnless(EXPERIMENTAL, "Overruled! belongs to the experimental deck")
    def test_overruled_card_eligibility_and_resolution(self):
        for door in ("D26", "D27"):
            for row in (2, 3):
                with self.subTest(door=door, row=row):
                    s = fixture(door, row, stage=2)
                    s["hands"] = {"wonderland": ["c08-7"], "alice": []}
                    run_commands(s, [attempts._id("try", "A", NERVE)])
                    offered = [
                        c["id"]
                        for c in engine.options(s, "wonderland")
                        if c["label"].startswith("Overruled!")
                    ]
                    self.assertEqual(bool(offered), EDITION == HEARTS and row == 3)
                    if offered:
                        events = run_commands(
                            s,
                            [
                                offered[0],
                                "pass_retort",
                                attempts._id("pay", "Nerve", TALL, "Tall", "", "", ""),
                            ],
                        )
                        self.assertIn("overruled", [e["kind"] for e in events])
                        self.assertNotIn("checked", [e["kind"] for e in events])
                    else:
                        run_commands(s, ["pass_objection", "pass_retort"])

    def test_heart_strength_on_other_printed_cards(self):
        for door in ("D26", "D27"):
            for row in (2, 3):
                with self.subTest(door=door, row=row):
                    active = EDITION == HEARTS and row == 3
                    s = fixture(door, row, stage=0)
                    s["hands"] = {"wonderland": [card("offwithherhead")], "alice": []}
                    run_commands(s, [attempts._id("try", "A", NERVE)])
                    (objection,) = [
                        c["id"]
                        for c in engine.options(s, "wonderland")
                        if c["label"].startswith("“Off With Her Head!”")
                    ]
                    events = run_commands(s, [objection, "pass_retort"])
                    (requirements,) = [
                        e["data"]["requirements"]
                        for e in events
                        if e["kind"] == "requirements"
                    ]
                    self.assertEqual(requirements["Nerve"], 2 if active else 1)

                    s = fixture(door, row, stage=2)
                    retort = card("nothingbutapackofcards")
                    s["hands"] = {"wonderland": [], "alice": [retort]}
                    run_commands(
                        s,
                        [
                            attempts._id("try", "A", NERVE),
                            "pass_objection",
                            attempts._id("retort", "hand", retort),
                        ],
                    )
                    value = 3 if active else 2
                    self.assertEqual(
                        s["attempt"]["retort"]["caps"], {"Nerve": value, "Tall": value}
                    )

    def test_finish_below_active_row_and_book_once(self):
        for door in ("D26", "D27"):
            for muddled in (False, True):
                for already_booked in (False, True):
                    with self.subTest(
                        door=door, muddled=muddled, booked=already_booked
                    ):
                        s = fixture(door, 2, stage=2)
                        s["trial"] = "T3" if already_booked else None
                        s["hands"] = {"wonderland": [], "alice": []}
                        actions = [
                            attempts._id("try", "A", NERVE),
                            "pass_objection",
                            "pass_retort",
                        ]
                        if muddled:
                            actions.extend(
                                [
                                    attempts._id("pay", "Nerve", "", "", "", "", ""),
                                    "concede",
                                    "name/Tall",
                                ]
                            )
                        else:
                            actions.append(
                                attempts._id("pay", "Nerve", TALL, "Tall", "", "", "")
                            )
                        events = run_commands(s, actions)
                        endings = [
                            e["text"] for e in events if e["kind"] == "door_ending"
                        ]
                        outcome = "Muddled Through" if muddled else "Kept Her Head"
                        self.assertIn(DOORS[door]["outcomes"][outcome], endings)
                        should_book = EDITION == HEARTS and not already_booked
                        self.assertEqual(s["phase"] == "prize_book", should_book)
                        if should_book:
                            self.assertEqual(s["actor"], "wonderland")
                            events.extend(run_commands(s, ["book/T1"]))
                        self.assertEqual(
                            [
                                e["data"]["door"]
                                for e in events
                                if e["kind"] == "trial_booked"
                            ],
                            ["T1"] if should_book else [],
                        )
                        self.assertEqual(
                            s["trial"],
                            "T1" if should_book else "T3" if already_booked else None,
                        )

    def test_sentence_at_row_iv_cannot_book_a_trial(self):
        for door in ("D26", "D27"):
            with self.subTest(door=door):
                s = fixture(door, 4, stage=2)
                events = run_commands(s, [attempts._id("slip", NERVE)])
                self.assertTrue(
                    any(
                        e["kind"] == "departure" and e["data"]["reason"] == "sentence"
                        for e in events
                    )
                )
                self.assertNotEqual(s["phase"], "prize_book")
                self.assertIsNone(s["trial"])
                self.assertFalse(any(e["kind"] == "trial_booked" for e in events))

    @unittest.skipUnless(
        EDITION == HEARTS, "the new edition must preserve an existing Beat save"
    )
    def test_previous_sqlite_match_reopens_on_original_pin(self):
        def previous_process(*args):
            result = subprocess.check_output(
                [
                    sys.executable,
                    "-c",
                    (
                        "import json, sys; from tests.test_court_hearts import old_table; "
                        "print(json.dumps(old_table(*sys.argv[1:])))"
                    ),
                    *args,
                ],
                cwd=ROOT,
                env=os.environ | {"SENTENCE_FIRST_EDITION": BEATS},
                text=True,
            )
            return json.loads(result)

        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "room.sqlite3")
            original = previous_process(db_path)
            mid = original[0]
            self.assertEqual(original[1][0], BEATS)
            with (
                contextlib.closing(store.connect(db_path)) as db,
                self.assertRaisesRegex(store.Failure, "requires its original rules"),
            ):
                store.view(db, 1, mid)
            self.assertEqual(previous_process(db_path, mid), original)
