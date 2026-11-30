"""Unstocked Docket Plan branches, using synthetic cards on the corrected referee."""

import copy
import json
import unittest
from unittest.mock import patch

from tests.test_attempts import (
    NERVE,
    POLITE,
    SMALL,
    TALL,
    act,
    card,
    events,
    find,
    fixture,
)
from webgame import attempts, engine, lifecycle, preparation
from webgame.catalog import CARDS
from webgame.common import spawn_piece


SCOUT = "fixture-scout"
LOCAL_SCOUT = "fixture-preparable-scout"
PREVENT = "fixture-rerun-prevent"
CONTRIBUTION = "fixture-rerun-reply"
W10 = "fixture-tows-w10"
C15 = "fixture-tows-c15"


def plan_at(s, cid, loc, seat="alice", **extra):
    return spawn_piece(
        s,
        CARDS[cid]["name"],
        "sleeve",
        seat,
        loc,
        card=cid,
        known=False,
        paid=CARDS[cid]["price"],
        **extra,
    )


def prep_offers(s, seat):
    return [args for args, *_ in preparation.offers(s, seat)]


class DocketPlanRules(unittest.TestCase):
    def setUp(self):
        # Test-only metadata on local card dictionaries. Neither deck is extended.
        self.enterContext(
            patch.dict(
                CARDS,
                {
                    SCOUT: {
                        "name": "Scout Reply Fixture",
                        "text": "On a Scout, gain 2 Supplies.",
                        "kind": "retort",
                        "price": 1,
                        "cannot_prepare": True,
                        "scout_reply": {"op": "gain_supplies", "amount": 2},
                    },
                    LOCAL_SCOUT: {
                        "name": "Preparable Scout Reply",
                        "text": "On a Scout, gain 2 Supplies.",
                        "kind": "retort",
                        "price": 1,
                        "scout_reply": {"op": "gain_supplies", "amount": 2},
                    },
                    PREVENT: dict(CARDS[card("noroomnoroom")], keywords=["RERUN"]),
                    CONTRIBUTION: dict(
                        CARDS[card("alittlecourage")], keywords=["RERUN"]
                    ),
                    # The One Who Stayed 0001.20261128T1434Z, p. 49 W10 and p. 45 C15.
                    # Map its keyed Signal to Alice's Nerve, Notes to Hints, and programs to Doors.
                    W10: {
                        "name": "Dead Carrier",
                        "text": "Broadcast. Suppress Signal at the transmission step.",
                        "kind": "objection",
                        "price": 2,
                        "keywords": ["KEYED", "RERUN"],
                        "intervention": {"op": "suppress_keyed", "cap": "Nerve"},
                    },
                    C15: {
                        "name": "A Note in the Switchboard Book",
                        "text": "Add a prepared Plan reveal to a Notes-mode Look In.",
                        "kind": "retort",
                        "price": 1,
                        "scout_reply": {"op": "reveal_prepared"},
                    },
                },
            )
        )

    def test_cannot_prepare_and_immediate_plan_offer_no_sleeve_but_hand_still_invokes(
        self,
    ):
        s = fixture("D13", row=1)
        s["turns"] = dict(alice=4, wonderland=4)
        regular = card("alittlecourage")
        immediate = next(
            c for c, p in CARDS.items() if p["name"] == "What Is the Use of a Book?"
        )
        s["hands"]["alice"] = [SCOUT, immediate, regular]
        self.assertEqual(
            [a for a in prep_offers(s, "alice") if a[0] == "sleeve"],
            [("sleeve", regular, "D13")],
        )
        act(s, "peek", SMALL, "hint")
        act(s, "scout_retort", "hand", SCOUT)
        self.assertEqual(s["discards"]["alice"], [SCOUT])

    def test_scout_before_payment_one_reply_no_intervention_and_private_hand(self):
        s = fixture("D13", row=1)
        rabbit = spawn_piece(
            s, "The White Rabbit", "personage", "wonderland", "D13", known=False
        )
        lifecycle.enter_door(s, "D12")
        s["_events"].clear()
        other = plan_at(s, LOCAL_SCOUT, "D12")
        ordinary = card("stuffandnonsense")
        s["hands"]["alice"] = [SCOUT, ordinary]
        s["comfits"]["alice"] = 12
        hidden = copy.deepcopy(s)
        hidden["hands"]["alice"] = [ordinary, card("verygoodadvice")]
        for game in (s, hidden):
            act(game, "peek", SMALL, rabbit)
            self.assertEqual(game["phase"], "visit_scout_retort")
            self.assertEqual(game["aspects"][SMALL]["composure"], 3)
            self.assertEqual(game["visit"]["minute"], 1)
            self.assertEqual(attempts.choices(game, "wonderland"), [])
        self.assertEqual(
            engine.project(s, "wonderland"), engine.project(hidden, "wonderland")
        )
        self.assertEqual(
            [o["id"] for o in attempts.choices(hidden, "alice")], ["pass_scout_retort"]
        )
        offered = [o["id"] for o in attempts.choices(s, "alice")]
        self.assertEqual(
            offered, ["pass_scout_retort", attempts._id("scout_retort", "hand", SCOUT)]
        )
        self.assertNotIn(attempts._id("scout_retort", "sleeve", other), offered)
        act(s, "scout_retort", "hand", SCOUT)
        self.assertEqual(s["phase"], "visit_action")
        self.assertEqual(s["comfits"]["alice"], 12)
        self.assertEqual(events(s, "retort")[0]["amount"], 1)
        self.assertEqual(s["aspects"][SMALL]["composure"], 2)
        self.assertEqual(s["visit"]["objections"], 3)
        self.assertNotIn("scout", s["visit"])
        self.assertEqual(
            [e["kind"] for e in s["_events"]],
            [
                "peek_declared",
                "notion_voiced",
                "alice_reveal",
                "retort",
                "peek_paid",
                "reveal",
                "peeve",
                "notion_discarded",
            ],
        )
        self.assertFalse(events(s, "reveal")[0]["by_alice"])
        before = copy.deepcopy(s)
        with self.assertRaises(ValueError):
            act(s, "scout_retort", "hand", SCOUT)
        self.assertEqual(s, before)
        act(hidden, "pass_scout_retort")
        self.assertEqual(hidden["aspects"][SMALL]["composure"], 2)
        self.assertEqual(hidden["comfits"]["alice"], 12)

    def test_scout_sleeve_can_be_its_own_reveal_target_and_sixth_tick_is_late(self):
        s = fixture("D13", row=1, minute=5)
        s["chapter"] = 10
        s["comfits"]["alice"] = 0
        uid = plan_at(s, LOCAL_SCOUT, "D13")
        act(s, "peek", SMALL, uid)
        with self.assertRaises(ValueError):
            act(s, "scout_retort", "hand", SCOUT)
        act(s, "scout_retort", "sleeve", uid)
        self.assertEqual(s["comfits"]["alice"], 2)
        self.assertEqual(events(s, "retort")[0]["price"], 0)
        self.assertEqual(s["discards"]["alice"], [LOCAL_SCOUT])
        self.assertEqual(events(s, "reveal"), [])
        self.assertEqual(s["aspects"][SMALL]["composure"], 2)
        self.assertEqual(s["scores"]["wonderland"], 1)
        self.assertEqual(events(s, "visit_end")[0]["reason"], "late")

    def test_rerun_from_hand_returns_publicly_and_reuses_for_free_once(self):
        s = fixture("D13", row=1)
        s["hands"]["wonderland"] = [PREVENT]
        s["hands"]["alice"] = []
        original = s["comfits"]["wonderland"]
        for origin in ("hand", "sleeve"):
            act(s, "try", "A", POLITE)
            find(s, "object", lambda a: a[0] == origin)
            self.assertFalse(any(p["card"] == PREVENT for p in s["pieces"].values()))
            act(s, "pass_retort")
            self.assertEqual(s["phase"], "visit_action")
            if origin == "hand":
                returned = events(s, "plan_rerun")[0]
                uid = returned["piece"]
                p = s["pieces"][uid]
                self.assertTrue(p["known"] and p["rerun"])
                self.assertEqual(
                    (p["loc"], p["paid"]), ("D13", CARDS[PREVENT]["price"] + 1)
                )
                public = engine.project(s, "alice")["pieces"][uid]
                self.assertEqual(public["card"], PREVENT)
                self.assertTrue(public["rerun"])
                s["turns"]["wonderland"] = 2
                self.assertNotIn(("reclaim", uid), prep_offers(s, "wonderland"))
        self.assertEqual(
            s["comfits"]["wonderland"], original - CARDS[PREVENT]["price"] - 1
        )
        self.assertEqual(s["discards"]["wonderland"], [PREVENT])
        self.assertNotIn(uid, s["pieces"])
        self.assertEqual(len(events(s, "plan_rerun")), 1)
        self.assertEqual(s["visit"]["minute"], 2)
        self.assertEqual(s["visit"]["objections"], 1)

    def test_prepared_rerun_preserves_marker_and_discards_on_zone_departure(self):
        s = fixture("D04", row=2, stage=2)
        uid = plan_at(s, CONTRIBUTION, "D04")
        ordinary = plan_at(s, card("stuffandnonsense"), "D04")
        act(s, "try", "A", NERVE)
        act(s, "pass_objection")
        act(s, "retort", "sleeve", uid)
        self.assertEqual(s["phase"], "visit_payment")
        self.assertEqual(s["pieces"][uid]["paid"], CARDS[CONTRIBUTION]["price"])
        self.assertTrue(s["pieces"][uid]["rerun"])
        self.assertEqual(s["attempt"]["voiced"], [])
        act(s, "pay", "Nerve", "", "", "retort", "Nerve", "")
        self.assertEqual(events(s, "departure")[0]["reason"], "clean")
        self.assertEqual(s["discards"]["alice"], [CONTRIBUTION])
        self.assertNotIn(uid, s["pieces"])
        self.assertEqual(s["pieces"][ordinary]["loc"], "loose")

    def test_cancelled_first_invocation_discards_and_limit_includes_loose_sleeves(self):
        for cancelled in (True, False):
            with self.subTest(cancelled=cancelled):
                s = fixture("D13", row=1)
                s["hands"]["wonderland"] = [PREVENT]
                s["hands"]["alice"] = [card("stuffandnonsense")] if cancelled else []
                if not cancelled:
                    for cid in [
                        c for c, p in CARDS.items() if p["kind"] == "objection"
                    ][:3]:
                        plan_at(s, cid, "loose", seat="wonderland")
                act(s, "try", "A", POLITE)
                find(s, "object", lambda a: a[0] == "hand")
                if cancelled:
                    find(s, "retort")
                    act(s, "pay", "", "", "", "", "", "")
                    act(s, "retry")
                else:
                    act(s, "pass_retort")
                self.assertEqual(s["discards"]["wonderland"], [PREVENT])
                self.assertEqual(events(s, "plan_rerun"), [])

    def test_scout_reply_pass_replays_after_serialization_and_never_opens_during_wandering(
        self,
    ):
        s = fixture("D13", row=1)
        s["hands"]["alice"] = [SCOUT]
        s["comfits"]["alice"] = 0
        act(s, "peek", SMALL, "hint")
        self.assertEqual(
            [o["id"] for o in attempts.choices(s, "alice")], ["pass_scout_retort"]
        )
        resumed = json.loads(json.dumps(s))
        for game in (s, resumed):
            act(game, "pass_scout_retort")
            self.assertEqual(game["doors"]["D13"]["hints"], 1)
        self.assertEqual(s, resumed)
        s.update(phase="wandering", actor="alice", turns={"alice": 4, "wonderland": 4})
        command = json.dumps(["peek", "D13", SMALL, "hint"], separators=(",", ":"))
        preparation.apply(s, "alice", command)
        self.assertEqual((s["phase"], s["actor"]), ("wandering", "wonderland"))
        self.assertEqual(s["doors"]["D13"]["hints"], 2)

    def test_tows_w10_replays_at_step_six_after_keyed_event_and_drive(self):
        s = fixture("D04", row=2, stage=2)
        s["hands"]["wonderland"] = [W10]
        mouse = spawn_piece(
            s, "The Mouse", "personage", "wonderland", "D04", known=False
        )
        for origin in ("hand", "sleeve"):
            s["_events"] = []
            act(s, "try", "A", NERVE)
            find(s, "object", lambda a: a[0] == origin and a[2] == "Dead Carrier")
            act(s, "pass_retort")
            self.assertFalse(any(p["card"] == W10 for p in s["pieces"].values()))
            act(s, "pay", "Nerve", TALL, "Nerve", "", "", "")
            self.assertEqual(events(s, "checked")[0]["ignored"], [NERVE, TALL])
            self.assertEqual(events(s, "checked")[0]["supplied"]["Nerve"], 0)
            self.assertEqual(
                [e["seat"] for e in events(s, "speaking_up")], ["wonderland", "alice"]
            )
            marks = [e["kind"] for e in s["_events"]]
            self.assertLess(marks.index("keyed_suppression"), marks.index("checked"))
            self.assertEqual(
                events(s, "keyed_suppression")[0]["docket_refs"], ["SUPPRESS"]
            )
            last = "plan_rerun" if origin == "hand" else "notion_discarded"
            self.assertLess(marks.index("keyed_suppression"), marks.index(last))
            self.assertLess(marks.index(last), marks.index("checked"))
            if origin == "hand":
                self.assertEqual(s["pieces"][mouse]["temper"], 1)
                self.assertLess(marks.index("peeve"), marks.index("keyed_suppression"))
                self.assertEqual(events(s, "plan_rerun")[0]["paid"], 3)
                self.assertEqual(s["discards"]["wonderland"], [])
            else:
                self.assertEqual(s["discards"]["wonderland"], [W10])
            act(s, "retry")
        self.assertEqual((s["comfits"]["wonderland"], s["visit"]["objections"]), (5, 1))
        self.assertEqual(s["aspects"][NERVE]["composure"], 1)

        wrong_route = fixture("D04", row=2, stage=2)
        wrong_route["hands"]["wonderland"] = [W10]
        act(wrong_route, "try", "B", NERVE)
        self.assertFalse(
            any(
                o["label"].startswith("Dead Carrier")
                for o in attempts.choices(wrong_route, "wonderland")
            )
        )

    def test_tows_c15_names_local_face_down_plan_only_in_notes_mode(self):
        for mode in ("hint", "reveal"):
            with self.subTest(mode=mode):
                s = fixture("D13", row=1)
                s["hands"]["alice"] = [C15]
                rabbit = spawn_piece(
                    s, "The White Rabbit", "personage", "wonderland", "D13", known=False
                )
                target = plan_at(s, card("noroomnoroom"), "D13", "wonderland")
                lifecycle.enter_door(s, "D12")
                other = plan_at(s, card("considermydear"), "D12", "wonderland")
                act(s, "peek", SMALL, "hint" if mode == "hint" else rabbit)
                ids = [o["id"] for o in attempts.choices(s, "alice")]
                self.assertNotIn(attempts._id("scout_retort", "hand", C15, other), ids)
                if mode == "reveal":
                    self.assertEqual(ids, ["pass_scout_retort"])
                    continue
                offered = attempts._id("scout_retort", "hand", C15, target)
                self.assertEqual(ids, ["pass_scout_retort", offered])
                attempts.apply(s, "alice", offered)
                self.assertEqual(s["comfits"]["alice"], 7)
                self.assertEqual(s["doors"]["D13"]["hints"], 1)
                self.assertEqual(s["discards"]["alice"], [C15])
                self.assertEqual(
                    [(e["piece"], e["by_alice"]) for e in events(s, "reveal")],
                    [(rabbit, False), (target, True)],
                )
                marks = [e["kind"] for e in s["_events"]]
                self.assertLess(marks.index("retort"), marks.index("peek_paid"))
                self.assertLess(
                    marks.index("hint_gained"),
                    len(marks) - 1 - marks[::-1].index("reveal"),
                )


if __name__ == "__main__":
    unittest.main()
