"""Worked timing positions from the pinned Alice book, exercised through the visit commands."""

import copy
import unittest

from webgame import attempts, effects, lifecycle
from webgame.catalog import ASPECTS, CARDS, DOORS, PROFILES
from webgame.common import spawn_piece


SMALL, CURIOUS, LESSONS, TALL, NERVE, POLITE = ASPECTS


def card(key):
    return next(uid for uid, p in CARDS.items() if effects.name_key(p["name"]) == key)


def fixture(door="D04", row=2, stage=0, party=(TALL, NERVE, POLITE), minute=0):
    s = lifecycle.new_game(333)
    s.update(
        chapter=1,
        phase="visit_action",
        actor="alice",
        board=[door],
        pieces={},
        _events=[],
    )
    s["doors"] = {
        door: {
            "row": row,
            "tokens": DOORS[door]["sentence"],
            "notice": True,
            "hints": 0,
            "seals": {},
        }
    }
    s["comfits"] = {"alice": 8, "wonderland": 8}
    s["visit"] = dict(
        door=door,
        visitors=list(party),
        kit=[],
        minute=minute,
        stage=stage,
        objections=3,
        muddled=False,
        hand_notion=False,
    )
    for m in s["aspects"].values():
        m["composure"] = 3
    return s


def act(s, verb, *args):
    attempts.apply(s, s["actor"], attempts._id(verb, *args))


def find(s, verb, predicate=lambda args: True):
    option = next(
        e for e in attempts._options(s, s["actor"]) if e[1] == verb and predicate(e[2])
    )
    attempts.apply(s, s["actor"], option[0]["id"])


def events(s, kind):
    return [event["data"] for event in s["_events"] if event["kind"] == kind]


def supply(s, name, kind):
    uid = spawn_piece(s, name, kind, "alice", "riverbank")
    s["visit"]["kit"].append(uid)
    return uid


def sleeve(s, key, owner):
    uid = card(key)
    return spawn_piece(
        s,
        CARDS[uid]["name"],
        "sleeve",
        owner,
        s["visit"]["door"],
        card=uid,
        known=False,
        paid=2,
    )


class NightTiming(unittest.TestCase):
    def test_mouse_peeve_from_voiced_retort_unwinds_its_demand(self):
        s = fixture(stage=2)
        mouse = spawn_piece(s, "The Mouse", "personage", "wonderland", "D04", temper=2)
        sleeve(s, "alittlecourage", "alice")
        act(s, "try", "A", TALL)
        find(s, "object", lambda args: args[1] == mouse)
        self.assertIn("Lessons", attempts.requirements(s))
        find(s, "retort", lambda args: args[0] == "sleeve")
        self.assertEqual(s["doors"]["D04"]["row"], 1)
        self.assertEqual(attempts.requirements(s), {"Nerve": 2})
        act(s, "pay", "", "", "", "retort", "Nerve", "")
        self.assertEqual(s["aspects"][TALL]["composure"], 2)
        self.assertEqual([p["cause"] for p in events(s, "speaking_up")], ["notion"])
        self.assertEqual(events(s, "checked")[0]["gaps"], [])
        self.assertEqual(s["discards"]["alice"], [card("alittlecourage")])

    def test_cook_instant_loss_stands_once_after_paid_nerve_retreat(self):
        s = fixture(stage=2)
        spawn_piece(s, "The Mouse", "personage", "wonderland", "D04", temper=2)
        cook = spawn_piece(s, "The Cook", "figure", "wonderland", "D04")
        act(s, "try", "A", NERVE)
        find(s, "object", lambda a: a[1] == cook)
        act(s, "pass_retort")
        act(s, "pay", "Nerve", "", "", "", "", "")
        self.assertEqual(len(events(s, "comfit_lost")), 1)
        self.assertEqual(s["comfits"]["alice"], 7)
        self.assertEqual(events(s, "checked")[0]["requirements"], {"Nerve": 2})

    def test_cancelled_guest_and_free_item_pocket(self):
        s = fixture("D17", row=1, stage=2, party=(TALL, CURIOUS))
        guest = spawn_piece(s, "Guest", "companion", "wonderland", "D17")
        cake = supply(s, "A Cake Marked “EAT ME”", "item")
        s["hands"]["alice"] = [card("stuffandnonsense")]
        act(s, "try", "B", TALL)
        find(s, "object", lambda a: a[1] == guest)
        find(s, "retort")
        self.assertTrue(s["pieces"][guest]["used"])
        self.assertIn(guest, s["pieces"])
        act(s, "pay", "", "", "", cake, "Tall", "")
        self.assertNotIn(cake, s["pieces"])
        self.assertNotIn(guest, s["pieces"])
        types = [e["kind"] for e in s["_events"]]
        self.assertLess(types.index("notion_discarded"), types.index("removed"))
        self.assertEqual(events(s, "checked")[0]["gaps"], [])

    def test_paid_rabbit_peek_and_unpaid_hint_have_distinct_authorship(self):
        for by_hint in (True, False):
            s = fixture()
            rabbit = spawn_piece(
                s, "The White Rabbit", "personage", "wonderland", "D04", known=False
            )
            if by_hint:
                s["doors"]["D04"]["hints"] = 1
                attempts.spend_hint(s, "D04", rabbit)
            else:
                act(s, "peek", SMALL, rabbit)
            self.assertEqual(s["aspects"][SMALL]["composure"], 3 if by_hint else 2)
            self.assertEqual(events(s, "reveal")[0]["by_alice"], by_hint)
            self.assertEqual(s["pieces"][rabbit]["temper"], 0 if by_hint else 1)
            self.assertEqual(s["doors"]["D04"]["hints"], 0)
            self.assertEqual(len(events(s, "reveal")), 1)

    def test_turned_away_prevents_payment_and_used_retort_reserves_pocket(self):
        s = fixture("D13", row=1)
        s["hands"]["wonderland"] = [card("noroomnoroom")]
        a = supply(s, "A Box of Comfits", "item")
        act(s, "try", "A", POLITE)
        find(s, "object")
        act(s, "pass_retort")
        self.assertEqual(s["phase"], "visit_action")
        self.assertEqual(s["visit"]["minute"], 1)
        self.assertEqual(s["aspects"][POLITE]["composure"], 3)
        self.assertEqual(len(events(s, "payment")), 0)
        self.assertEqual(s["discards"]["wonderland"], [card("noroomnoroom")])
        s["hands"]["alice"] = [card("ifyoupleasesir")]
        act(s, "try", "A", POLITE)
        act(s, "pass_objection")
        find(s, "retort")
        payments = [args for _, _, args in attempts._options(s, "alice")]
        self.assertTrue(all(args[3] != a for args in payments))
        self.assertTrue(any(args[3] == "" for args in payments))
        self.assertTrue(any(args[3] == "retort" for args in payments))

    def test_overruled_synthetic_after_payment_peeve_before_speaking(self):
        s = fixture(stage=2)
        act(s, "try", "A", NERVE)
        act(s, "pass_objection")
        act(s, "pass_retort")
        s["attempt"]["objection"] = {"op": "overruled"}
        act(s, "pay", "Nerve", "", "", "", "", "")
        self.assertEqual(s["aspects"][NERVE]["composure"], 2)
        self.assertEqual(
            (
                len(events(s, "payment")),
                len(events(s, "speaking_up")),
                len(events(s, "checked")),
            ),
            (1, 0, 0),
        )

    def test_pool_bars_pocket_thing_and_allows_companion(self):
        s = fixture("D02", row=2)
        bottle = supply(s, "A Bottle Marked DRINK ME", "item")
        bill = supply(s, "Bill", "companion")
        act(s, "try", "A", POLITE)
        act(s, "pass_objection")
        act(s, "pass_retort")
        pockets = {args[3] for _, _, args in attempts._options(s, "alice")}
        self.assertNotIn(bottle, pockets)
        self.assertIn(bill, pockets)
        self.assertIn("", pockets)

    def test_shush_persists_on_retry_without_consuming_composure(self):
        s = fixture("D13", row=1, party=(TALL, NERVE, POLITE))
        s["hands"]["wonderland"] = [card("speakroughlytoyourlittleboy")]
        act(s, "try", "A", TALL)
        find(s, "object", lambda args: args[-1].get("target") == POLITE)
        act(s, "pass_retort")
        self.assertTrue(s["aspects"][POLITE]["shushed"])
        act(s, "pay", "", "", "", "", "", "")
        act(s, "retry")
        self.assertEqual(s["aspects"][POLITE]["composure"], 3)
        self.assertFalse(
            any(
                opt[1] == "try" and opt[2][1] == POLITE
                for opt in attempts._options(s, "alice")
            )
        )
        self.assertTrue(s["visit"]["hand_notion"])

    def test_step_choices_preserve_seat_information_and_reject_stale_source(self):
        s = fixture()
        p = spawn_piece(s, "The Duchess", "personage", "wonderland", "D04", used=True)
        s["hands"]["wonderland"] = [card("theduchess")]
        act(s, "try", "A", TALL)
        self.assertEqual(
            [x["id"] for x in attempts.choices(s, "wonderland")], ["pass_objection"]
        )
        original = copy.deepcopy(s)
        with self.assertRaises(ValueError):
            attempts.apply(s, "wonderland", attempts._id("object", "piece", p, 2, 0, 0))
        self.assertEqual(s, original)
        act(s, "pass_objection")
        self.assertEqual(s["phase"], "visit_retort")
        self.assertEqual(attempts.choices(s, "wonderland"), [])
        self.assertEqual(
            [a["id"] for a in attempts.choices(s, "alice")], ["pass_retort"]
        )

    def test_clean_soft_spot_increases_temper_in_place(self):
        s = fixture("D16", row=2)
        time = spawn_piece(s, "Time Himself", "personage", "wonderland", "D16")
        cat = supply(s, "The Cheshire Cat", "companion")
        act(s, "soft", time, POLITE)
        act(s, "pass_objection")
        act(s, "pass_retort")
        act(s, "pay", "Manners", "", "", cat, "Curiosity", POLITE)
        self.assertTrue(s["aspects"][POLITE]["flustered"])
        self.assertEqual(s["pieces"][time]["temper"], 3)
        self.assertEqual(s["doors"]["D16"]["row"], 2)
        self.assertNotIn(cat, s["pieces"])
        self.assertEqual(s["visit"]["stage"], 0)
        self.assertEqual(len(events(s, "tantrum")), 0)

    def test_tea_changes_another_door_only_once_and_may_be_cancelled(self):
        for cancel in (True, False):
            s = fixture("D13", row=1)
            s["board"].append("D01")
            s["doors"]["D01"] = {
                "row": 1,
                "tokens": 2,
                "notice": True,
                "hints": 0,
                "seals": {},
            }
            sleeve(s, "takesomemoretea", "wonderland")
            if cancel:
                s["hands"]["alice"] = [card("stuffandnonsense")]
            act(s, "try", "A", POLITE)
            find(s, "object")
            self.assertEqual(s["phase"], "visit_bargain")
            act(s, "bargain", "lower", "D01")
            self.assertEqual(s["doors"]["D01"]["row"], 1)
            if cancel:
                find(s, "retort")
            else:
                act(s, "pass_retort")
            self.assertEqual(s["doors"]["D01"]["row"], 1 if cancel else 2)
            for _ in range(3):
                self.assertEqual(
                    attempts.requirements(s)["Manners"], 2 if cancel else 1
                )
            self.assertEqual(len(events(s, "advanced")), 0 if cancel else 1)

    def test_sixth_minute_concession_scores_gap_then_late_or_finish(self):
        for stage, reason, amount in ((1, "late", 2), (2, "muddled", 1)):
            s = fixture("D04", row=1, stage=stage, minute=5)
            act(s, "try", "A", TALL)
            act(s, "pass_objection")
            act(s, "pass_retort")
            act(s, "pay", "", "", "", "", "", "")
            act(s, "concede")
            self.assertEqual(s["scores"]["wonderland"], amount)
            self.assertEqual(events(s, "let_it_pass")[0]["points"], 1)
            self.assertEqual(events(s, "visit_end")[0]["reason"], reason)

    def test_visit_remembers_only_the_distinct_conceded_gaps(self):
        s = fixture("D01", row=1)
        s["visit"]["conceded"] = ["Small"]
        act(s, "try", "A", TALL)
        act(s, "pass_objection")
        act(s, "pass_retort")
        act(s, "pay", "", "", "", "", "", "")
        act(s, "concede")
        self.assertEqual(s["visit"]["conceded"], ["Small", "Tall"])
        self.assertEqual(events(s, "let_it_pass")[0]["gaps"], ["Tall", "Small"])

    def test_entire_stock_has_a_reachable_local_effect(self):
        names = {p["name"] for p in CARDS.values() if p["kind"] == "objection"}
        names.update(
            n for n, p in PROFILES.items() if p["kind"] in ("personage", "figure")
        )
        remaining = set(names)
        for code in ("D01", "D04", "D13", "D17", "T1"):
            s = fixture(code, row=1, party=(LESSONS, TALL, NERVE))
            supply(s, "A Cake Marked EAT ME", "item")
            s["board"].append("D02")
            s["doors"]["D02"] = {
                "row": 1,
                "tokens": 1,
                "notice": True,
                "hints": 0,
                "seals": {},
            }
            spawn_piece(
                s, "The White Rabbit", "personage", "wonderland", "D02", temper=1
            )
            for stage in range(3):
                s["visit"]["stage"] = stage
                for route in attempts._routes(s):
                    s["attempt"] = {"route": route, "lead": TALL, "soft": ""}
                    req = attempts._base(s)
                    ctx = attempts._context(s)
                    for name in list(remaining):
                        if any(effects.objections(name, req, **ctx)):
                            remaining.remove(name)
        self.assertEqual(remaining, set())
