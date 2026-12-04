"""Experiment 1: one candidate Objection in an isolated stock, through the normal Try window."""

import json
import unittest
from unittest.mock import patch

from tests.test_attempts import NERVE, POLITE, act, card, events, find, fixture, supply
from webgame import attempts
from webgame.catalog import CANDIDATE as CANDIDATE_EDITION
from webgame.catalog import CARDS, DATA, EXPERIMENTAL
from webgame.common import spawn_piece


CANDIDATE = "c08-7"


def prepared(s):
    return spawn_piece(
        s,
        "Overruled!",
        "sleeve",
        "wonderland",
        s["visit"]["door"],
        card=CANDIDATE,
        known=False,
        paid=3,
    )


class OverruledExperiment(unittest.TestCase):
    def setUp(self):
        edition = json.loads(
            DATA.with_name(f"stock-{CANDIDATE_EDITION}.json").read_text()
        )
        record = edition["cards"][CANDIDATE]
        self.assertEqual(
            (record["name"], record["kind"], record["price"]),
            ("Overruled!", "objection", 3),
        )
        self.enterContext(patch.dict(CARDS, {CANDIDATE: record}))

    def test_window_and_price(self):
        for door, row, stage, coins, eligible in (
            ("D17", 3, 2, 4, True),  # Heart switches on at III.
            ("D17", 2, 2, 8, False),  # Same printed heart below its active row.
            ("D17", 3, 0, 8, False),
            ("D17", 3, 1, 8, False),
            ("D04", 3, 2, 8, False),  # No printed heart.
            ("D17", 3, 2, 3, False),  # From hand costs 3 plus Toll 1.
            ("T1", 1, 2, 4, True),  # Trial heart is active from I.
        ):
            with self.subTest(door=door, row=row, stage=stage, coins=coins):
                s = fixture(door, row, stage)
                s["hands"]["wonderland"] = [CANDIDATE]
                s["comfits"]["wonderland"] = coins
                act(s, "try", attempts._routes(s)[0], NERVE)
                offered = [
                    o
                    for o in attempts.choices(s, "wonderland")
                    if o["label"].startswith("Overruled!")
                ]
                self.assertEqual(bool(offered), eligible)
                if offered:
                    self.assertEqual(offered[0]["detail"], "4 Comfits")

        s = fixture("D17", 3, 2)
        s["hands"]["wonderland"] = [CANDIDATE]
        cook = spawn_piece(s, "The Cook", "figure", "wonderland", "D17")
        act(s, "soft", cook, NERVE)
        self.assertFalse(
            any(
                o["label"].startswith("Overruled!")
                for o in attempts.choices(s, "wonderland")
            )
        )

    def test_survives_payment_drives_and_consumes_fleeting_item(self):
        s = fixture("D17", 3, 2)
        s["hands"]["wonderland"] = [CANDIDATE]
        king = spawn_piece(s, "The King of Hearts", "personage", "wonderland", "D17")
        pocket = supply(s, "A Clean Pocket", "item")
        act(s, "try", "A", NERVE)
        find(s, "object", lambda args: args[1] == CANDIDATE)
        self.assertEqual(s["phase"], "visit_retort")
        self.assertEqual(s["aspects"][NERVE]["composure"], 3)
        self.assertEqual(s["comfits"]["wonderland"], 4)
        self.assertEqual(s["visit"]["objections"], 2)
        act(s, "pass_retort")
        act(s, "pay", "Nerve", POLITE, "Manners", pocket, "Manners", NERVE)

        self.assertEqual(s["phase"], "visit_action")
        self.assertEqual((s["visit"]["stage"], s["visit"]["minute"]), (2, 1))
        self.assertEqual(s["aspects"][NERVE]["composure"], 2)
        self.assertEqual(s["aspects"][POLITE]["composure"], 2)
        self.assertTrue(s["aspects"][NERVE]["flustered"])
        self.assertEqual(s["pieces"][king]["temper"], 1)
        self.assertNotIn(pocket, s["pieces"])
        self.assertEqual(s["discards"]["wonderland"], [CANDIDATE])
        kinds = [e["kind"] for e in s["_events"]]
        order = (
            "objection",
            "retort_pass",
            "payment",
            "peeve",
            "overruled",
            "notion_discarded",
            "removed",
        )
        self.assertEqual(sorted(order, key=kinds.index), list(order))
        self.assertFalse(set(kinds) & {"speaking_up", "checked", "let_it_pass"})

    def test_stuff_cancels_and_retains_paid_objection(self):
        s = fixture("D17", 3, 2)
        s["hands"]["alice"] = [card("stuffandnonsense")]
        sleeve = prepared(s)
        s["comfits"]["wonderland"] = 0
        s["visit"]["hand_notion"] = True
        act(s, "try", "A", NERVE)
        find(s, "object", lambda args: args[1] == sleeve)
        find(s, "retort")
        self.assertTrue(s["attempt"]["objection"]["cancelled"])
        act(s, "pay", "Nerve", POLITE, "Manners", "", "", "")
        self.assertEqual(events(s, "objection")[0]["price"], 0)
        self.assertEqual(events(s, "objection")[0]["remaining"], 2)
        self.assertEqual(s["discards"]["wonderland"], [CANDIDATE])
        self.assertEqual(s["discards"]["alice"], [card("stuffandnonsense")])
        self.assertFalse(events(s, "overruled"))
        self.assertEqual(events(s, "checked")[0]["gaps"], [])
        self.assertEqual(events(s, "visit_end")[0]["reason"], "clean")

    def test_payment_tantrum_can_deactivate_heart_before_negate(self):
        s = fixture("D17", 3, 2)
        uid = prepared(s)
        spawn_piece(s, "The King of Hearts", "personage", "wonderland", "D17", temper=2)
        pocket = supply(s, "A Box of Comfits", "item")
        act(s, "try", "A", NERVE)
        find(s, "object", lambda args: args[1] == uid)
        act(s, "pass_retort")
        act(s, "pay", "Nerve", POLITE, "Manners", pocket, "Manners", "")
        self.assertEqual(events(s, "objection_lapsed")[0]["row"], 2)
        self.assertFalse(events(s, "overruled"))
        kinds = [e["kind"] for e in s["_events"]]
        order = (
            "payment",
            "peeve",
            "tantrum",
            "objection_lapsed",
            "speaking_up",
            "checked",
        )
        self.assertEqual(sorted(order, key=kinds.index), list(order))
        self.assertEqual(events(s, "checked")[0]["row"], 2)
        self.assertEqual(s["discards"]["wonderland"], [CANDIDATE])

    def test_sixth_minute_leaves_stage_unfinished_and_late(self):
        s = fixture("D17", 3, 2, minute=5)
        sleeve = prepared(s)
        act(s, "try", "A", NERVE)
        find(s, "object", lambda args: args[1] == sleeve)
        act(s, "pass_retort")
        act(s, "pay", "", "", "", "", "", "")
        self.assertTrue(events(s, "payment"))
        self.assertTrue(events(s, "overruled"))
        self.assertFalse(events(s, "checked") or events(s, "let_it_pass"))
        self.assertEqual(events(s, "visit_end")[0]["reason"], "late")
        income = events(s, "prize_income")[0]["ledger"]
        self.assertEqual(
            s["scores"]["wonderland"] - sum(entry["paid"] for entry in income), 1
        )


class OverruledControl(unittest.TestCase):
    def test_retained_witness_copies_still_raise_and_no_room_still_prevents(self):
        retained = ("c08-6",) if EXPERIMENTAL else ("c08-6", CANDIDATE)
        for cid in retained:
            s = fixture("D17", 3, 2)
            s["hands"]["wonderland"] = [cid]
            act(s, "try", "A", POLITE)
            find(s, "object")
            self.assertEqual(
                events(s, "objection")[0]["name"], "The Witness Must Sit Down"
            )
            self.assertEqual(s["attempt"]["objection"]["op"], "raise")
            self.assertEqual(s["attempt"]["objection"]["price"], 3)
        s = fixture("D13", 1, 0)
        s["hands"]["wonderland"] = [card("noroomnoroom")]
        act(s, "try", "A", POLITE)
        find(s, "object")
        act(s, "pass_retort")
        self.assertTrue(events(s, "turned_away"))
        self.assertFalse(events(s, "payment"))
        self.assertEqual(s["aspects"][POLITE]["composure"], 3)
