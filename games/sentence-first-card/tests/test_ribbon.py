"""Experiment 3. A visiting member's attachment modifies the unpaid Retort price."""

from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from tests.test_attempts import NERVE, POLITE, TALL, act, card, events, find, fixture
from tests.test_lifecycle import position
from webgame import attempts, engine, lifecycle, preparation
from webgame.catalog import ASPECTS, CANDIDATE, CARDS, DATA, DOORS
from webgame.common import RIBBON, spawn_piece


COPY = "c03-6"
BEGIN = "c03-1"


def attach(s, host, copy=COPY):
    return spawn_piece(s, RIBBON, "trimming", "alice", host, card=copy)


def visit_retort(s, lead, soft=None):
    act(s, "soft" if soft else "try", soft or attempts._routes(s)[0], lead)
    act(s, "pass_objection")


def retort_for(s, uid, origin="hand"):
    action = attempts._id("retort", origin, uid)
    return next((c for c in engine.options(s, "alice") if c["id"] == action), None)


class RibbonTests(unittest.TestCase):
    def setUp(self):
        candidate = json.loads(DATA.with_name(f"stock-{CANDIDATE}.json").read_text())
        record = candidate["cards"][COPY]
        self.assertEqual(
            (record["name"], record["kind"], record["side"], record["price"]),
            (RIBBON, "trimming", "alice", 1),
        )
        self.enterContext(patch.dict(CARDS, {COPY: record}))

    def test_ribbon_receipt_counts_only_the_saving_after_other_modifiers_and_the_floor(
        self,
    ):
        from webgame.study.combined_replay import observations

        for base, other_cheap, costly, expected in (
            (3, 1, 0, 2),
            (3, 4, 0, 0),
            (0, 0, 0, 0),
            (3, 0, 2, 4),
        ):
            with self.subTest(base=base, other_cheap=other_cheap, costly=costly):
                s = fixture("D04", row=2, stage=2, party=(NERVE, TALL))
                wearer = attach(s, NERVE)
                s["hands"]["alice"] = [BEGIN]
                panel = dict(
                    effect="price",
                    scope="local",
                    rows=[2],
                    payment="hand_retort",
                    cheap=other_cheap,
                    costly=costly,
                )
                with (
                    patch.dict(DOORS["D04"], panel_effects=[panel]),
                    patch.dict(CARDS[BEGIN], price=base),
                ):
                    visit_retort(s, NERVE)
                    without = deepcopy(s)
                    del without["pieces"][wearer]
                    prices = []
                    for branch in (without, s):
                        offer = retort_for(branch, BEGIN)
                        events = engine.advance(branch, "alice", offer["id"])
                        receipt = next(e for e in events if e["kind"] == "retort")
                        prices.append(receipt["data"]["price"])
                saving = prices[0] - prices[1]
                self.assertEqual(prices[1], expected)
                self.assertEqual(receipt["data"].get("favour", 0), saving)
                self.assertEqual(RIBBON in offer["detail"], saving > 0)
                records = observations([dict(receipt, revision=1)])
                self.assertEqual(
                    [r["paid"] for r in records], [expected] if saving else []
                )

    def test_set_out_names_host_before_ordinary_price_and_turn(self):
        s = position([("D04", 1)])
        s.update(actor="alice", phase="wandering")
        s["hands"]["alice"] = [COPY, "c03-5"]
        s["comfits"]["alice"] = 1
        s["aspects"][TALL].update(composure=0, flustered=True)
        offers = {
            args: price
            for args, _, price, _ in preparation.offers(s, "alice")
            if len(args) > 1 and args[1] == COPY
        }
        self.assertEqual(offers, {("trimming", COPY, host): 1 for host in ASPECTS})
        self.assertIn(
            ("item", "c03-5"), [args for args, *_ in preparation.offers(s, "alice")]
        )
        coin, turns = s["comfits"]["alice"], s["turns"]["alice"]
        for invalid_host in ("D04", "riverbank", "offstage"):
            before = deepcopy(s)
            with self.assertRaises(ValueError):
                engine.advance(
                    s,
                    "alice",
                    json.dumps(["trimming", COPY, invalid_host], separators=(",", ":")),
                )
            self.assertEqual(s, before)
        chosen = next(
            c
            for c in engine.options(s, "alice")
            if json.loads(c["id"]) == ["trimming", COPY, TALL]
        )
        s["comfits"]["alice"] = 0
        self.assertNotIn(chosen["id"], [c["id"] for c in engine.options(s, "alice")])
        s["comfits"]["alice"] = coin
        ev = engine.advance(s, "alice", chosen["id"])
        self.assertIn(TALL, next(e["text"] for e in ev if e["kind"] == "wandering"))
        self.assertEqual((s["comfits"]["alice"], s["turns"]["alice"]), (0, turns - 1))
        (uid,) = s["pieces"]
        self.assertEqual(s["pieces"][uid]["loc"], TALL)
        self.assertNotIn(COPY, s["hands"]["alice"] + s["discards"]["alice"])
        for seat in (None, "alice", "wonderland"):
            piece = engine.project(s, seat)["pieces"][uid]
            self.assertEqual(
                (piece["host"], piece["loc"], piece["card"], piece["known"]),
                (TALL, "riverbank", COPY, True),
            )

    def test_member_follows_real_commit_only_and_returns_for_each_ending(self):
        for ending in ("clean", "muddled", "late", "slip", "decline"):
            with self.subTest(ending=ending):
                s = position([("D04", 1), ("D01", 1)])
                wearer = attach(s, NERVE)
                other = attach(s, POLITE, copy="")
                kit = [
                    spawn_piece(s, "A Slate and Pencil", "item", "alice", "riverbank")
                    for _ in range(2)
                ]
                lifecycle._begin_commit(s)
                engine.advance(s, "alice", "door/D04")
                for member in (NERVE, TALL):
                    engine.advance(s, "alice", "aspect/" + member)
                for uid in kit:
                    engine.advance(s, "alice", "kit/" + uid)
                self.assertFalse(
                    any(c["id"] == "kit/" + wearer for c in engine.options(s, "alice"))
                )
                self.assertEqual(
                    engine.project(s, "wonderland")["pieces"][wearer]["loc"],
                    "riverbank",
                )
                if ending == "decline":
                    engine.advance(s, "alice", "back")
                    engine.advance(s, "alice", "decline")
                else:
                    engine.advance(s, "alice", "commit")
                    self.assertEqual(s["visit"]["kit"], kit)
                    for seat in (None, "alice", "wonderland"):
                        view = engine.project(s, seat)["pieces"]
                        self.assertEqual(
                            (view[wearer]["loc"], view[other]["loc"]),
                            ("D04", "riverbank"),
                        )
                    s = json.loads(json.dumps(s))
                    if ending == "muddled":
                        s["visit"].update(muddled=True, conceded=["Nerve"])
                    lifecycle.end_visit(s, ending)
                self.assertEqual(
                    engine.project(s, "wonderland")["pieces"][wearer]["loc"],
                    "riverbank",
                )
                self.assertEqual(s["pieces"][wearer]["loc"], NERVE)
                self.assertNotIn(COPY, s["discards"]["alice"])
                lifecycle.remove_piece(s, wearer)
                self.assertIn(NERVE, s["aspects"])
                self.assertIn(other, s["pieces"])
                self.assertEqual(s["discards"]["alice"].count(COPY), 1)

    def test_retort_requires_third_stage_wearer_lead_and_a_fellow_visitor(self):
        for stage, party, lead, wears, eligible in (
            (0, (NERVE, TALL), NERVE, NERVE, False),
            (1, (NERVE, TALL), NERVE, NERVE, False),
            (2, (NERVE,), NERVE, NERVE, False),
            (2, (NERVE, TALL), NERVE, TALL, False),
            (2, (NERVE, TALL), NERVE, POLITE, False),
            (2, (NERVE, TALL), NERVE, NERVE, True),
        ):
            with self.subTest(stage=stage, party=party, wears=wears):
                s = fixture(stage=stage, party=party)
                attach(s, wears)
                s["hands"]["alice"] = [BEGIN]
                s["comfits"]["alice"] = 2
                visit_retort(s, lead)
                self.assertEqual(retort_for(s, BEGIN) is not None, eligible)
        s = fixture(stage=2, party=(NERVE, TALL))
        attach(s, NERVE)
        mouse = spawn_piece(s, "The Mouse", "personage", "wonderland", "D04")
        retort = card("ifyoupleasesir")
        s["hands"]["alice"] = [retort]
        s["comfits"]["alice"] = 0
        visit_retort(s, NERVE, soft=mouse)
        self.assertIsNone(retort_for(s, retort))
        s["comfits"]["alice"] = 1
        self.assertIsNotNone(retort_for(s, retort))

    def test_sleeving_keeps_its_own_price_and_court_trimming_its_door_host(self):
        s = position([("D04", 1)])
        attach(s, NERVE)
        s["hands"]["alice"] = [BEGIN]
        sleeve = ("sleeve", BEGIN, "D04")

        def price():
            return next(
                cost
                for action, _, cost, _ in preparation.offers(s, "alice")
                if action == sleeve
            )

        self.assertEqual(price(), 3)
        spawn_piece(s, "A Slate and Pencil", "item", "alice", "riverbank")
        s["doors"]["D04"]["hints"] = 1
        self.assertEqual(price(), 2)
        slate = card("aslateforthejury")
        s["hands"]["wonderland"] = [slate]
        s.update(phase="wandering", actor="wonderland")
        offers = [
            action
            for action, *_ in preparation.offers(s, "wonderland")
            if action[0] == "trimming"
        ]
        self.assertEqual(offers, [("trimming", slate, "D04")])
        engine.advance(s, "wonderland", json.dumps(offers[0], separators=(",", ":")))
        uid = next(uid for uid, p in s["pieces"].items() if p["card"] == slate)
        self.assertNotIn("host", engine.project(s)["pieces"][uid])
        lifecycle._departure(s, "D04", "clean")
        self.assertIn(slate, s["discards"]["wonderland"])
        self.assertNotIn(COPY, s["discards"]["alice"])

    def test_discount_needs_no_second_payment_and_does_not_stack(self):
        s = fixture("D17", row=1, stage=2, party=(NERVE, TALL))
        attach(s, NERVE)
        attach(s, NERVE, copy="")
        s["aspects"][TALL].update(composure=0, shushed=True)
        s["hands"]["alice"] = [BEGIN]
        s["comfits"]["alice"] = 1
        visit_retort(s, NERVE)
        self.assertIsNone(retort_for(s, BEGIN))
        s["comfits"]["alice"] = 2
        offer = retort_for(s, BEGIN)
        self.assertIn("2 Comfits · Favour 1", offer["detail"])
        resumed = json.loads(json.dumps(s))
        ev = engine.advance(s, "alice", offer["id"])
        self.assertEqual(engine.advance(resumed, "alice", offer["id"]), ev)
        self.assertEqual(engine.digest(s), engine.digest(resumed))
        self.assertEqual(s["comfits"]["alice"], 0)
        receipt = next(e["data"] for e in ev if e["kind"] == "retort")
        self.assertEqual(
            (receipt["price"], receipt["favour"], receipt["wearer"]), (2, 1, NERVE)
        )
        act(s, "pay", "", "", "", "satisfy", "Nerve", "")
        self.assertEqual(events(s, "payment")[-1]["second"], "")
        self.assertEqual(s["aspects"][NERVE]["composure"], 2)
        self.assertEqual(s["aspects"][TALL]["composure"], 0)

    def test_zero_cost_still_voices_and_prepaid_sleeve_is_never_refunded(self):
        for sleeved in (False, True):
            with self.subTest(sleeved=sleeved):
                s = fixture(row=1, stage=2, party=(NERVE, TALL))
                attach(s, NERVE)
                cid = card("herowntwofeet")
                if sleeved:
                    uid = spawn_piece(
                        s,
                        CARDS[cid]["name"],
                        "sleeve",
                        "alice",
                        "D04",
                        card=cid,
                        paid=1,
                        known=False,
                    )
                else:
                    s["hands"]["alice"] = [cid]
                    uid = cid
                s["comfits"]["alice"] = 0
                visit_retort(s, NERVE)
                offer = retort_for(s, uid, "sleeve" if sleeved else "hand")
                self.assertEqual("Favour 1" in offer["detail"], not sleeved)
                find(s, "retort")
                self.assertEqual(s["comfits"]["alice"], 0)
                self.assertEqual(events(s, "notion_voiced")[-1]["card"], cid)
                self.assertEqual(events(s, "retort")[-1]["price"], 0)
                self.assertEqual("favour" in events(s, "retort")[-1], not sleeved)
