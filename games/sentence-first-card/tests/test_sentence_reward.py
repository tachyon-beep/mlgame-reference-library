"""Docket PR-11 and ST-01, checked against the opt-in D09 Sentence reward."""

from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from webgame import engine, lifecycle, preparation
from webgame.common import spawn_piece


KITCHEN = "Duchess’s Kitchen"


def position(*rows):
    s = lifecycle.new_game(2)
    s.update(board=[], doors={}, pieces={}, hall=[], chapter=10, _events=[])
    for door, row in rows:
        lifecycle._put_door(s, door, row)
    return s


def choices(s):
    return [c["id"] for c in lifecycle.choices(s, "wonderland")]


def rewards(s):
    return [e for e in s["_events"] if e["kind"] == "sentence_place_reward"]


class SentenceRewardTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(
            patch.dict(lifecycle.DOORS["D09"], sentence_place_reward=KITCHEN)
        )

    def test_choice_after_all_departures_before_income_including_wholly_unpaid(self):
        s = position(
            ("D01", 4), ("D07", 4), ("D09", 4), ("D12", 2), ("T1", 1), ("D02", 1)
        )
        occupied = spawn_piece(
            s, "Rose-Garden", "place", "wonderland", "D12", permanent=True
        )
        lifecycle.end_visit(s, "decline")
        self.assertEqual(
            (s["phase"], s["actor"]), ("prize_sentence_place", "wonderland")
        )
        self.assertEqual(choices(s), ["award/D09/T1", "award/D09/D02"])
        self.assertEqual(lifecycle.choices(s, "alice"), [])
        self.assertEqual(s["board"], ["D12", "T1", "D02"])
        self.assertEqual(s["scores"]["wonderland"], 0)
        before = deepcopy(s)
        for seat, action in (
            ("alice", "award/D09/T1"),
            ("wonderland", "award/D09/D12"),
            ("wonderland", "award/D09/offstage"),
            ("wonderland", "award/D09/D01"),
        ):
            with self.assertRaises(ValueError):
                engine.advance(s, seat, action)
            self.assertEqual(before, s)

        resumed = json.loads(json.dumps(s))
        ev = engine.advance(s, "wonderland", "award/D09/T1")
        self.assertEqual(ev, engine.advance(resumed, "wonderland", "award/D09/T1"))
        self.assertEqual(engine.digest(s), engine.digest(resumed))
        (reward,) = [e for e in ev if e["kind"] == "sentence_place_reward"]
        self.assertEqual(reward["visibility"], "public")
        self.assertEqual(
            (
                reward["data"]["door"],
                reward["data"]["seat"],
                reward["data"]["destination"],
            ),
            ("D09", "wonderland", "T1"),
        )
        uid = reward["data"]["piece"]
        self.assertEqual(
            (
                s["pieces"][uid]["name"],
                s["pieces"][uid]["owner"],
                s["pieces"][uid]["loc"],
                s["pieces"][uid]["permanent"],
            ),
            (KITCHEN, "wonderland", "T1", True),
        )
        self.assertIn(occupied, s["pieces"])
        self.assertFalse(any(p["kind"] == "companion" for p in s["pieces"].values()))
        types = [e["kind"] for e in ev]
        self.assertLess(
            max(i for i, kind in enumerate(types) if kind == "departure"),
            types.index("sentence_place_reward"),
        )
        self.assertLess(
            types.index("sentence_place_reward"), types.index("prize_income")
        )
        ledger = next(e["data"]["ledger"] for e in ev if e["kind"] == "prize_income")
        d09 = next(x for x in ledger if x["door"] == "D09")
        self.assertEqual(
            (s["scores"]["wonderland"], d09["offered"], d09["paid"], d09["lost"]),
            (4, 1, 0, 1),
        )
        self.assertFalse(lifecycle.choices(s, "wonderland"))

    def test_no_eligible_slot_uses_offstage_without_displacement_or_helper(self):
        for survivors in ([], [("D06", 1)]):
            s = position(("D09", 4), *survivors)
            if survivors:
                host = spawn_piece(
                    s, "Rocks", "place", "wonderland", "D06", temporary=True
                )
            lifecycle.end_visit(s, "decline")
            data = rewards(s)[0]["data"]
            self.assertEqual(data["destination"], "offstage")
            self.assertEqual(s["pieces"][data["piece"]]["loc"], "offstage")
            self.assertTrue(s["pieces"][data["piece"]]["permanent"])
            self.assertFalse(any(p["name"] == "Footman" for p in s["pieces"].values()))
            if survivors:
                self.assertEqual(s["pieces"][host]["loc"], "D06")

    def test_reward_order_and_last_available_slot_belong_to_wonderland(self):
        with patch.dict(lifecycle.DOORS["D05"], sentence_place_reward="Rocks"):
            s = position(("D09", 4), ("D05", 4), ("D08", 1))
            lifecycle.end_visit(s, "decline")
            self.assertCountEqual(choices(s), ["award/D09/D08", "award/D05/D08"])
            lifecycle.apply(s, "wonderland", "award/D05/D08")
        self.assertEqual(
            [(e["data"]["name"], e["data"]["destination"]) for e in rewards(s)],
            [("Rocks", "D08"), (KITCHEN, "offstage")],
        )

    def test_prior_notice_payment_still_awards_offstage_then_recovers(self):
        s = position(("D09", 4))
        s.update(chapter=1, hall=["D06"])
        s["doors"]["D09"].update(tokens=0, notice=False)
        lifecycle.end_visit(s, "decline")
        data = rewards(s)[0]["data"]
        uid = data["piece"]
        self.assertEqual(data["destination"], "offstage")
        ledger = next(
            e["data"]["ledger"] for e in s["_events"] if e["kind"] == "prize_income"
        )
        self.assertEqual((ledger[0]["offered"], ledger[0]["paid"]), (0, 0))
        lifecycle.apply(s, "wonderland", "admit/D06")
        self.assertEqual(s["phase"], "recovery_pieces")
        lifecycle.apply(s, "wonderland", "assign/D06")
        self.assertEqual((s["phase"], s["pieces"][uid]["loc"]), ("wandering", "D06"))
        self.assertEqual(len(rewards(s)), 1)

    def test_clean_muddle_and_bump_never_produce_sentence_reward(self):
        for why in ("clean", "muddled"):
            s = position(("D09", 4), ("D06", 1))
            s["visit"] = dict(
                door="D09", visitors=[], kit=[], objections=0, conceded=["Small"]
            )
            lifecycle.end_visit(s, why)
            if why == "muddled":
                lifecycle.apply(s, "alice", "name/Small")
            self.assertEqual(s["phase"], "prize_book")
            lifecycle.apply(s, "wonderland", "book/T2")
            self.assertEqual(s["resolved"], [{"door": "D09", "reason": why}])
            self.assertEqual(rewards(s), [])
            self.assertFalse(any(p["name"] == KITCHEN for p in s["pieces"].values()))

        s = position(*[(f"D{i:02}", 1) for i in (9, 1, 2, 3, 4, 5)])
        lifecycle.end_visit(s, "decline")
        lifecycle.apply(s, "wonderland", "shut/D09")
        self.assertEqual(s["resolved"], [{"door": "D09", "reason": "shut"}])
        self.assertEqual(rewards(s), [])

    def test_reward_on_later_bumped_host_survives_offstage(self):
        s = position(("D09", 4), *[(f"D{i:02}", 1) for i in range(1, 7)])
        lifecycle.end_visit(s, "decline")
        lifecycle.apply(s, "wonderland", "award/D09/D06")
        data = rewards(s)[0]["data"]
        self.assertEqual(s["phase"], "prize_shut")
        lifecycle.apply(s, "wonderland", "shut/D06")
        self.assertEqual(s["pieces"][data["piece"]]["loc"], "offstage")
        self.assertEqual(len(rewards(s)), 1)

    def test_kitchen_call_on_remains_a_separate_funded_action(self):
        s = position(("D09", 4), ("D06", 1))
        s["chapter"] = 1
        lifecycle.end_visit(s, "decline")
        lifecycle.apply(s, "wonderland", "award/D09/D06")
        uid = rewards(s)[0]["data"]["piece"]
        self.assertEqual((s["chapter"], s["actor"]), (2, "alice"))
        self.assertFalse(any(p["name"] == "Footman" for p in s["pieces"].values()))
        engine.advance(s, "alice", '["pass"]')
        before = s["comfits"]["wonderland"]
        (call,) = [
            o
            for o in preparation.choices(s, "wonderland")
            if json.loads(o["id"]) == ["call", uid, "Footman"]
        ]
        engine.advance(s, "wonderland", call["id"])
        (footman,) = [p for p in s["pieces"].values() if p["name"] == "Footman"]
        self.assertEqual((footman["loc"], footman["owner"]), ("D06", "wonderland"))
        self.assertEqual(
            (s["turns"]["wonderland"], s["comfits"]["wonderland"]), (3, before - 1)
        )
