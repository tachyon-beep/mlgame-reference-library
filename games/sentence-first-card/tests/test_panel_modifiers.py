"""Docket PR-09/ST-01 and PK-01–05 through settlement, Wandering and Try actions.

TOWS programme references P05, P08, P10, P16 and P17 and attachment W25
supply independent rule examples. They are fixture records on live Alice
Doors/pieces. Neither game's published stock changes.
"""

import json
import unittest
from unittest.mock import patch

from tests.test_attempts import NERVE, act, events, find, fixture, sleeve, supply
from tests.test_lifecycle import position
from webgame import attempts, effects, engine, lifecycle, modifiers, preparation
from webgame.catalog import DOORS, PROFILES
from webgame.common import spawn_piece


def panel(kind, rows, scope="global", **values):
    return dict(effect=kind, rows=rows, scope=scope, **values)


def daytime(doors, seat):
    s = position(doors)
    s.update(actor=seat, phase="wandering", _events=[])
    s["hands"] = {"alice": [], "wonderland": []}
    s["turns"] = {"alice": 4, "wonderland": 4}
    s["comfits"][seat] = 6
    return s


def price_of(s, seat, *args):
    return next(
        price for action, _, price, _ in preparation.offers(s, seat) if action == args
    )


def day(s, seat, *args):
    return engine.advance(s, seat, json.dumps(args, separators=(",", ":")))


class RowPanels(unittest.TestCase):
    def test_printed_pool_and_clock_restrictions_follow_the_panel(self):
        # Mirror the actual printed panel, then replace the original's selection with none.
        for original, effect in (("D02", "bar_carried"), ("D16", "bar_rewind")):
            with (
                self.subTest(door=original),
                patch.dict(DOORS["D04"], panel=DOORS[original]["panel"]),
                patch.dict(DOORS[original], panel_effects=[]),
            ):
                s = daytime([(original, 2), ("D04", 2)], "wonderland")
                self.assertFalse(list(modifiers.active_panels(s, effect, [original])))
                self.assertEqual(
                    [d for d, _ in modifiers.active_panels(s, effect, ["D04"])], ["D04"]
                )
                if original == "D16":
                    offered = {a for a, *_ in preparation.offers(s, "wonderland")}
                    self.assertIn(("rewind", original), offered)
                    self.assertNotIn(("rewind", "D04"), offered)
                    s["doors"]["D04"]["row"] = 1
                    self.assertFalse(list(modifiers.active_panels(s, effect, ["D04"])))
                else:
                    v = fixture("D04", stage=0)
                    tool = supply(v, "The Little Golden Key", "item")
                    helper = supply(v, "The Puppy", "companion")
                    act(v, "try", "A", NERVE)
                    self.assertNotIn(tool, attempts._gear(v))
                    self.assertIn(helper, attempts._gear(v))
                    v["visit"]["stage"] = 1
                    self.assertIn(tool, attempts._gear(v))

    def test_tows_p17_blocks_tools_and_carried_helpers_only_at_securing(self):
        rule = panel(
            "bar_carried", [3, 4], "local", stage=3, kinds=["item", "companion"]
        )
        with patch.dict(DOORS["D04"], panel_effects=[rule]):
            s = fixture("D04", row=3, stage=2)
            tool = supply(s, "The Little Golden Key", "item")
            helper = supply(s, "Dinah", "companion")
            paid = sleeve(s, "beginatthebeginning", "alice")
            act(s, "try", attempts._routes(s)[0], NERVE)
            self.assertEqual(attempts._gear(s), {})
            self.assertEqual(
                {
                    uid
                    for origin, uid, *_ in attempts._voice_sources(s, "alice")
                    if origin == "sleeve"
                },
                {paid},
            )
            s["visit"]["stage"] = 1
            self.assertEqual(set(attempts._gear(s)), {tool, helper})

    def test_tows_p05_changes_only_the_ordinary_action_and_reads_current_row(self):
        rules = [
            panel("ordinary_gain", [1], amount=3),
            panel("ordinary_draw", [3], amount=2),
        ]
        with patch.dict(DOORS["D04"], panel_effects=rules):
            for seat in ("alice", "wonderland"):
                with self.subTest(seat=seat):
                    s = daytime([("D04", 1)], seat)
                    before = s["comfits"][seat]
                    day(s, seat, "gain")
                    self.assertEqual(s["comfits"][seat] - before, 3)
                    s["actor"] = seat
                    s["doors"]["D04"]["row"] = 3
                    self.assertEqual(len(lifecycle.draw(s, seat)), 1)
                    count = len(s["hands"][seat])
                    day(s, seat, "draw")
                    self.assertEqual(len(s["hands"][seat]) - count, 2)
                    s["actor"] = seat
                    s["doors"]["D04"]["row"] = 2
                    before = s["comfits"][seat]
                    day(s, seat, "gain")
                    self.assertEqual(s["comfits"][seat] - before, 2)

    def test_tows_p08_funding_occurs_after_departures_before_income_and_only_once(self):
        rule = panel(
            "settlement_gain",
            [2, 3],
            "local",
            seat="wonderland",
            amount=2,
            once="funding",
        )
        with patch.dict(DOORS["D04"], panel_effects=[rule]):
            for initial in (5, 11, 12):
                with self.subTest(initial=initial):
                    s = position([("D01", 4), ("D07", 4), ("D04", 2)], chapter=10)
                    s["_events"] = []
                    s["comfits"]["wonderland"] = initial
                    expected = min(initial + 2, 12)
                    lifecycle.end_visit(s, "decline")
                    kinds = [e["kind"] for e in s["_events"]]
                    self.assertLess(
                        max(i for i, k in enumerate(kinds) if k == "departure"),
                        kinds.index("settlement_panel"),
                    )
                    self.assertLess(
                        kinds.index("settlement_panel"), kinds.index("prize_income")
                    )
                    self.assertEqual(
                        events(s, "settlement_panel")[0]["gained"], expected - initial
                    )
                    self.assertEqual(s["comfits"]["wonderland"], expected)
                    self.assertEqual(s["scores"]["wonderland"], 4)
                    self.assertEqual(
                        s["doors"]["D04"]["spent_panel_effects"], ["funding"]
                    )
                    s["doors"]["D04"]["row"] = 3
                    s["comfits"]["wonderland"] = 0
                    lifecycle.end_visit(s, "decline")
                    self.assertEqual(s["comfits"]["wonderland"], 0)
            s = position([("D04", 2)], chapter=10)
            s["_events"] = []
            s["visit"] = {"door": "D04", "objections": 0, "visitors": [], "kit": []}
            lifecycle.end_visit(s, "clean")
            self.assertFalse(events(s, "settlement_panel"))


class PricesAndPotency(unittest.TestCase):
    def test_tows_p10_p16_maxima_both_seats_and_pre_move_price(self):
        p10 = [
            panel("price", [2], payment="plan", cheap=1),
            panel("price", [3], payment="plan", costly=1),
        ]
        # The P16 surcharge is on row II only. Steering III -> II cannot reprice its own action.
        p16 = [panel("price", [2], payment="paid_wandering", costly=1)]
        with (
            patch.dict(DOORS["D04"], panel_effects=p10),
            patch.dict(DOORS["D05"], panel_effects=p16),
        ):
            for seat, card in (("alice", "c05-3"), ("wonderland", "c08-8")):
                with self.subTest(seat=seat):
                    s = daytime([("D04", 2), ("D05", 2), ("D03", 1)], seat)
                    s["hands"][seat] = [card]
                    op = ("sleeve", card, "D03")
                    self.assertEqual(price_of(s, seat, *op), 2)
                    self.assertEqual(price_of(s, seat, "gain"), 0)
                    s["doors"]["D04"]["row"] = 3
                    self.assertEqual(price_of(s, seat, *op), 3)
                    money = s["comfits"][seat]
                    day(s, seat, *op)
                    self.assertEqual(s["comfits"][seat], money - 3)
                    s["visit"] = {"door": "D03", "hand_notion": False}
                    self.assertEqual(
                        [
                            cost
                            for origin, _, _, cost in attempts._voice_sources(s, seat)
                            if origin == "sleeve"
                        ],
                        [0],
                    )
                    s["hands"][seat] = [card]
                    self.assertEqual(
                        next(
                            cost
                            for origin, _, _, cost in attempts._voice_sources(s, seat)
                            if origin == "hand"
                        ),
                        3,
                    )
            s = daytime([("D04", 1), ("D05", 3)], "wonderland")
            money = s["comfits"]["wonderland"]
            self.assertEqual(price_of(s, "wonderland", "rewind", "D05"), 1)
            day(s, "wonderland", "rewind", "D05")
            self.assertEqual(
                (s["doors"]["D05"]["row"], s["comfits"]["wonderland"]), (2, money - 1)
            )
            # The now-active panel prices the next paid Day action, including at another Door.
            member = next(iter(s["aspects"]))
            s["aspects"][member]["composure"] = 1
            self.assertEqual(price_of(s, "alice", "rest", member), 2)

    def test_w25_attached_discount_targets_its_host_actual_safe_and_overdrive(self):
        rule = {"scope": "host", "payment": "intervention", "cheap": 1}
        s = fixture()
        queen = spawn_piece(s, "The Queen of Hearts", "personage", "wonderland", "D04")
        hare = spawn_piece(s, "The March Hare", "figure", "wonderland", "D04")
        for _ in range(2):
            spawn_piece(
                s,
                "Expenses Envelope",
                "trimming",
                "wonderland",
                queen,
                price_modifiers=[rule],
            )
        act(s, "try", "A", NERVE)
        actions = [
            (a[1], a[3], a[4])
            for _, op, a in attempts._objection_actions(s)
            if op == "object"
        ]
        self.assertCountEqual(
            actions, [(queen, 1, False), (queen, 0, True), (hare, 1, False)]
        )
        find(s, "object", lambda a: a[1] == queen and a[4])
        self.assertEqual(s["pieces"][queen]["temper"], 1)
        self.assertEqual(s["comfits"]["wonderland"], 8)
        self.assertEqual(s["visit"]["objections"], 2)

    def test_own_and_attached_potent_ratings_highest_only_clamp_and_non_additive_exceptions(
        self,
    ):
        s = fixture("D05", row=2)
        queen = spawn_piece(
            s, "The Queen of Hearts", "personage", "wonderland", "D05", potent=1
        )
        time = spawn_piece(s, "Time Himself", "personage", "wonderland", "D05")
        pigeon = spawn_piece(s, "The Pigeon", "personage", "wonderland", "D05")
        self.assertEqual(
            (modifiers.potent(s, queen), modifiers.potent(s, time)), (2, 2)
        )
        spawn_piece(s, "Loudspeaker", "trimming", "wonderland", queen, potent=[2, 3])
        spawn_piece(s, "Lapel Mic", "trimming", "wonderland", queen, potent=2)
        # Even a physical figure with its own card takes an applicable profile rating.
        s["pieces"][pigeon]["card"] = "c08-8"
        with patch.dict(PROFILES["The Pigeon"], potent=2):
            self.assertEqual(modifiers.potent(s, pigeon), 2)
            act(s, "try", "A", NERVE)
            rows = {
                args[1]: args[-1]
                for _, op, args in attempts._objection_actions(s)
                if op == "object"
            }
            self.assertEqual(rows[queen]["value"], 3)
            self.assertEqual(rows[time]["value"], 2)
            self.assertEqual(
                effects.requirements_after({"Nerve": 2}, rows[queen]), {"Nerve": 3}
            )
            self.assertEqual(
                effects.requirements_after({"Tall": 3, "Manners": 2}, rows[pigeon]),
                {"Tall": 2, "Manners": 3},
            )
            for name, req, expected in (
                ("The Cook", {"Tall": 1}, {"op": "lose_coin"}),
                (
                    "The Dormouse",
                    {"Tall": 1, "Small": 2},
                    {"op": "exchange", "cap": "Tall", "other": "Small"},
                ),
                (
                    "Two, Five and Seven",
                    {"Tall": 1},
                    {"op": "replace", "cap": "Tall", "other": "Small"},
                ),
            ):
                ctx = attempts._context(s)
                self.assertIn(
                    expected, list(effects.objections(name, req, potent=3, **ctx))
                )

    def test_only_matching_payment_earns_local_hint_or_discount_and_floor_is_zero(self):
        s = daytime([("D03", 2), ("D04", 2)], "alice")
        uid = "c05-3"
        s["doors"]["D04"]["hints"] = 1
        s["hands"]["alice"] = [uid]
        for _ in range(2):
            spawn_piece(s, "A Slate and Pencil", "item", "alice", "riverbank")
        self.assertEqual(price_of(s, "alice", "sleeve", uid, "D03"), 2)
        self.assertEqual(price_of(s, "alice", "sleeve", uid, "D04"), 1)
        with patch.dict(
            DOORS["D03"],
            panel_effects=[
                panel("price", [2], "local", payment="prepare_retort", cheap=4)
            ],
        ):
            s["comfits"]["alice"] = 0
            day(s, "alice", "sleeve", uid, "D03")
            self.assertEqual(s["comfits"]["alice"], 0)
            (prepared,) = [p for p in s["pieces"].values() if p["kind"] == "sleeve"]
            self.assertEqual(prepared["paid"], 0)
