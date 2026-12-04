"""Three distinguishing positions for AU-06, OB-06 and AU-02."""

import io
import json
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from tests.test_attempts import CURIOUS, POLITE, TALL, fixture
from webgame import attempts, engine, export, lifecycle, referees, replay, store
from webgame.common import spawn_piece
from webgame.vocabulary import docket_refs


def consider_position(temper, retort=False):
    state = fixture("D17", row=1, party=(TALL, CURIOUS, POLITE))
    lifecycle._put_door(state, "D05", 1)
    target = spawn_piece(
        state,
        "The White Rabbit",
        "personage",
        "wonderland",
        "D05",
        temper=temper,
        known=False,
    )
    state["hands"]["wonderland"] = ["c07-3"]
    state["hands"]["alice"] = ["c02-3"] if retort else []
    engine.advance(state, "alice", attempts._id("try", "A", TALL))
    return state, target


def voice_consider(state):
    action = next(
        o["id"]
        for o in engine.options(state, "wonderland")
        if o["id"].startswith("object:hand:c07-3:")
    )
    return engine.advance(state, "wonderland", action)


class ConsiderMyDear(unittest.TestCase):
    def test_another_legal_personage_cannot_be_substituted_after_the_retort(self):
        s, rabbit = consider_position(2)
        lifecycle._put_door(s, "D08", 1)
        mouse = spawn_piece(s, "The Mouse", "personage", "wonderland", "D08", temper=1)
        offers = [
            o
            for o in engine.options(s, "wonderland")
            if o["id"].startswith("object:hand:c07-3:")
        ]
        self.assertEqual(len(offers), 2)
        selected = next(o for o in offers if "The Mouse" in o["label"])
        engine.advance(s, "wonderland", selected["id"])
        self.assertEqual(s["attempt"]["objection"]["target"], mouse)
        engine.advance(s, "alice", "pass_retort")
        self.assertEqual(
            [o["id"] for o in engine.options(s, "wonderland") if o["id"] != "wake_up"],
            ["soothe_amount:0", "soothe_amount:1"],
        )
        engine.advance(s, "wonderland", "soothe_amount:1")
        self.assertEqual(
            (s["pieces"][rabbit]["temper"], s["pieces"][mouse]["temper"]), (2, 0)
        )

    def test_name_target_at_invocation_then_choose_amount_after_retort(self):
        for temper in (1, 2, 3):
            with self.subTest(temper=temper):
                s, target = consider_position(temper)
                lifecycle._put_door(s, "D08", 1)
                spawn_piece(s, "The Mouse", "personage", "wonderland", "D08")
                spawn_piece(
                    s,
                    "The King of Hearts",
                    "personage",
                    "wonderland",
                    "offstage",
                    temper=1,
                )
                spawn_piece(s, "The Cook", "personage", "wonderland", "D17", temper=1)
                offers = [
                    o
                    for o in engine.options(s, "wonderland")
                    if o["id"].startswith("object:hand:c07-3:")
                ]
                self.assertEqual(len(offers), 1)
                self.assertIn("The White Rabbit", offers[0]["label"])
                announced = voice_consider(s)
                self.assertEqual(s["attempt"]["objection"]["target"], target)
                self.assertNotIn("amount", s["attempt"]["objection"])
                self.assertTrue(
                    all("The White Rabbit" not in e["text"] for e in announced)
                )
                self.assertEqual(s["phase"], "visit_retort")
                engine.advance(s, "alice", "pass_retort")
                self.assertEqual(
                    (s["phase"], s["actor"]), ("visit_consider", "wonderland")
                )
                amounts = range(min(temper, 2) + 1)
                self.assertEqual(
                    [
                        o["id"]
                        for o in engine.options(s, "wonderland")
                        if o["id"] != "wake_up"
                    ],
                    [f"soothe_amount:{n}" for n in amounts],
                )
                for seat, n in (("alice", 1), ("wonderland", max(amounts) + 1)):
                    original = engine.digest(s)
                    with self.assertRaises(ValueError):
                        engine.advance(s, seat, f"soothe_amount:{n}")
                    self.assertEqual(engine.digest(s), original)
                for amount in amounts:
                    branch, resumed = deepcopy(s), json.loads(json.dumps(s))
                    action = f"soothe_amount:{amount}"
                    events = engine.advance(branch, "wonderland", action)
                    self.assertEqual(
                        events, engine.advance(resumed, "wonderland", action)
                    )
                    self.assertEqual(engine.digest(branch), engine.digest(resumed))
                    self.assertEqual(
                        branch["pieces"][target]["temper"], temper - amount
                    )
                    self.assertEqual(
                        (
                            branch["comfits"]["wonderland"],
                            branch["visit"]["objections"],
                        ),
                        (6, 2),
                    )
                    self.assertEqual(branch["phase"], "visit_payment")
                    applied = [e for e in events if e["kind"] == "soothed"]
                    self.assertEqual([e["data"]["amount"] for e in applied], [amount])
                    self.assertNotIn("The White Rabbit", applied[0]["text"])

    def test_cancellation_and_ineligible_target_give_no_amount_or_refund(self):
        for reason in ("cancel", "cooled", "moved", "missing"):
            with self.subTest(reason=reason):
                s, target = consider_position(2, retort=True)
                voice_consider(s)
                action = "pass_retort"
                if reason == "cancel":
                    action = "retort:hand:c02-3"
                elif reason == "cooled":
                    s["pieces"][target]["temper"] = 0
                elif reason == "moved":
                    s["pieces"][target]["loc"] = "offstage"
                else:
                    del s["pieces"][target]
                remaining = deepcopy(s["pieces"].get(target))
                events = engine.advance(s, "alice", action)
                self.assertEqual(s["phase"], "visit_payment")
                self.assertFalse(any(e["kind"] == "soothed" for e in events))
                self.assertEqual(s["pieces"].get(target), remaining)
                self.assertEqual(
                    (s["comfits"]["wonderland"], s["visit"]["objections"]), (6, 2)
                )


class MissingFigureValues(unittest.TestCase):
    def test_only_a_personage_has_temper_or_peeve_before_and_after_refresh(self):
        s = fixture()
        person = spawn_piece(
            s, "The Mouse", "personage", "wonderland", "D04", known=False
        )
        kinds = ("figure", "companion", "item", "place", "trimming", "sleeve")
        examples = [spawn_piece(s, kind, kind, "alice", "riverbank") for kind in kinds]
        for field, value in (("temper", 0), ("peeve", False)):
            with self.assertRaises(ValueError):
                spawn_piece(
                    s,
                    "An invalid helper",
                    "companion",
                    "alice",
                    "riverbank",
                    **{field: value},
                )
        for refreshed in (False, True):
            if refreshed:
                s["pieces"][person]["peeve"] = True
                lifecycle._refresh(s)
            views = [
                s,
                *(engine.project(s, seat) for seat in (None, "alice", "wonderland")),
            ]
            for view in views:
                for uid in examples:
                    self.assertNotIn("temper", view["pieces"][uid])
                    self.assertNotIn("peeve", view["pieces"][uid])
                self.assertEqual(view["pieces"][person]["temper"], 0)
                self.assertIs(view["pieces"][person]["peeve"], False)
            self.assertEqual(
                engine.project(s, "alice")["pieces"][person]["name"],
                "Face-down Personage",
            )


class NeutralEvents(unittest.TestCase):
    def test_shared_terms_distinguish_mechanical_outcomes(self):
        for kind, ref in (
            ("overruled", "NEGATE"),
            ("turned_away", "PREVENT"),
            ("peek_paid", "SCOUT"),
            ("slip", "Withdraw"),
            ("plan_rerun", "RERUN"),
        ):
            self.assertEqual(docket_refs(kind, {}), [ref])
        for reason, ref in (
            ("sentence", "CONCLUDE"),
            ("shut", "BUMP"),
            ("clean", "Secure"),
            ("muddled", "Salvage"),
        ):
            self.assertEqual(
                docket_refs("departure", {"reason": reason}), ["PROBLEM", ref]
            )
        self.assertEqual(
            docket_refs("wandering", {"action": "call"}), ["PHASE_PREPARATION", "HIRE"]
        )
        self.assertEqual(
            docket_refs("wandering", {"action": "hire"}),
            ["PHASE_PREPARATION", "RECRUIT"],
        )
        self.assertNotIn(
            "NEGATE", docket_refs("objection", {"effect": {"op": "overruled"}})
        )
        self.assertNotIn("SUPPRESS", docket_refs("checked", {"ignored": []}))
        self.assertIn("SUPPRESS", docket_refs("checked", {"ignored": ["p3"]}))
        self.assertIn(
            "REPLY_SATISFACTION", docket_refs("payment", {"satisfied": "Nerve"})
        )
        self.assertNotIn("REWIND", docket_refs("tantrum", {"old_row": 1, "row": 1}))

    def test_sql_scopes_and_replay_respect_the_match_build(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.sqlite3"
            store.initialize(path)
            with closing(store.connect(path)) as db:
                for name in ("alice-test", "wonder-test"):
                    store.authenticate(db, name, "study-password", True)
                for referee in (engine, referees.legacy):
                    with patch.object(referees, "DEFAULT", referee):
                        game = store.create(db, 1, "alice", True)
                    mid = game["id"]
                    store.join(db, 2, game["invite"], True)
                    store.submit(db, 2, mid, "finish-game", 1, "wake_up")
                    for scope in ("public", "seat", "analysis"):
                        blob = export.archive(db, 1, mid, scope)
                        with ZipFile(io.BytesIO(blob)) as archive:
                            manifest = json.loads(archive.read("manifest.json"))
                            events = [
                                json.loads(line)
                                for line in archive.read("events.jsonl").splitlines()
                            ]
                            prologue = next(
                                e for e in events if e["kind"] == "prologue"
                            )
                            if referee is engine:
                                self.assertEqual(
                                    prologue["data"]["docket_refs"], ["PROLOGUE"]
                                )
                                self.assertEqual(
                                    manifest["event_vocabulary"],
                                    {
                                        "docket": manifest["docket"],
                                        "field": "data.docket_refs",
                                    },
                                )
                            else:
                                self.assertNotIn("event_vocabulary", manifest)
                                self.assertTrue(
                                    all("docket_refs" not in e["data"] for e in events)
                                )
                        if scope == "analysis":
                            self.assertEqual(
                                replay.verify(io.BytesIO(blob))["winner"], "alice"
                            )
