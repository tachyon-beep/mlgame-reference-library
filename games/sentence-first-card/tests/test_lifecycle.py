import json
from collections import Counter
import unittest

from webgame import attempts, preparation
from webgame import lifecycle as game
from webgame.catalog import ASPECTS, CARDS, DOORS
from webgame.common import spawn_piece


def ready_prologue(seed=53):
    s = game.new_game(seed)
    for _ in range(2):
        game.apply(s, "wonderland", "place/O2")
    return s


def ready_main(seed=53):
    s = ready_prologue(seed)
    for _ in range(2):
        game.apply(s, "alice", "decline")
    game.apply(s, "wonderland", "done")
    game.apply(s, "wonderland", game.choices(s, "wonderland")[0]["id"])
    return s


def position(doors, chapter=1):
    s = ready_main()
    s.update(
        board=[], doors={}, pieces={}, hall=[], chapter=chapter, recovery_due=False
    )
    for d, row in doors:
        game._put_door(s, d, row)
    return s


def visit(s, door, kit=()):
    s["visit"] = dict(
        door=door,
        visitors=list(ASPECTS)[:2],
        kit=list(kit),
        minute=6,
        stage=2,
        objections=0,
        hand_notion=False,
        muddled=False,
    )


class LifecycleTests(unittest.TestCase):
    def test_prologue_hidden_main_and_one_recovery(self):
        s = ready_prologue()
        self.assertFalse(s["hands"]["alice"] or s["hall"] or s["decks"]["wonderland"])
        self.assertEqual(len(game._local(s, "O2", "companion")), 3)
        tired = next(iter(ASPECTS))
        s["aspects"][tired].update(composure=1, flustered=True)
        s["comfits"]["wonderland"] = 2
        game.apply(s, "alice", "decline")
        self.assertEqual(
            s["aspects"][tired], dict(composure=1, flustered=False, shushed=False)
        )
        self.assertEqual(s["comfits"]["wonderland"], 2)
        self.assertEqual([s["doors"][d]["row"] for d in s["board"]], [2, 2, 2])
        game.apply(s, "alice", "decline")
        self.assertEqual(s["phase"], "setup_figures")
        self.assertEqual(s["hands"], {"alice": [], "wonderland": []})
        self.assertEqual(
            (len(s["board"]), len(s["hall"]), len(s["set_aside"])), (5, 13, 9)
        )
        self.assertEqual(
            set(s["board"] + s["hall"] + s["set_aside"]),
            {d for d in DOORS if d.startswith("D")},
        )
        self.assertTrue(all(DOORS[d]["size"] == "Little" for d in s["board"]))

    def test_each_bonus_applied_once_to_main_setup(self):
        for bonus in game.OPENERS:
            with self.subTest(bonus=bonus):
                s = ready_prologue()
                visit(s, bonus)
                game.end_visit(s, "clean")
                game.apply(s, "wonderland", "done")
                self.assertEqual(s["comfits"], dict.fromkeys(game.SEATS, 8))
                self.assertEqual([len(s["hands"][r]) for r in game.SEATS], [6, 6])
                self.assertEqual([len(s["decks"][r]) for r in game.SEATS], [34, 34])
                self.assertEqual(s["turns"]["alice"], 5 if bonus == "O3" else 4)
                self.assertEqual(
                    sum(p.get("setup", False) for p in s["pieces"].values()),
                    int(bonus != "O3"),
                )
                self.assertEqual(s["phase"], "wandering")
                self.assertEqual(s["actor"], "wonderland")
                self.assertEqual(s, json.loads(json.dumps(s)))

    def test_initial_seat_draw_is_repeatable_and_disjoint(self):
        a, b = ready_main(1700), ready_main(1700)
        self.assertEqual(a, b)
        for role in game.SEATS:
            cards = a["hands"][role] + a["decks"][role]
            self.assertEqual(len(set(cards)), 40)
        self.assertFalse(set(a["decks"]["alice"]) & set(a["decks"]["wonderland"]))

    def test_pass_is_free_and_commitment_is_fixed_only_on_submit(self):
        s = ready_main()
        game.after_turn(s, "wonderland", passed=True)
        game.after_turn(s, "alice")
        self.assertEqual(s["turns"], {"alice": 3, "wonderland": 4})
        game.after_turn(s, "wonderland", passed=True)
        game.after_turn(s, "alice", passed=True)
        self.assertEqual(s["phase"], "commit")
        d = s["board"][1]
        game.apply(s, "alice", "door/" + d)
        game.apply(s, "alice", "aspect/" + next(iter(ASPECTS)))
        self.assertIsNone(s["visit"])
        game.apply(s, "alice", "back")
        game.apply(s, "alice", "door/" + d)
        who = list(ASPECTS)[1]
        game.apply(s, "alice", "aspect/" + who)
        game.apply(s, "alice", "commit")
        self.assertEqual(
            (s["phase"], s["visit"]["visitors"], s["visit"]["minute"]),
            ("visit_action", [who], 0),
        )
        self.assertEqual(s["pieces"][game._local(s, d, "personage")[0]]["temper"], 1)

    def test_simultaneous_discard_preserves_private_choice_until_both(self):
        s = ready_main()
        for seat in game.SEATS:
            game.draw(s, seat, 2)
        for role in ("wonderland", "alice"):
            game.after_turn(s, role, True)
        self.assertEqual(s["phase"], "hand_trim")
        chosen = {}
        for role in game.SEATS:
            cid = chosen[role] = s["hands"][role][0]
            game.apply(s, role, "card/" + cid)
            game.apply(s, role, "submit")
            if role == "alice":
                self.assertEqual(s["discards"]["alice"], [])
                self.assertEqual(len(s["hands"]["alice"]), 8)
        self.assertEqual(s["phase"], "commit")
        for role in game.SEATS:
            self.assertEqual(s["discards"][role], [chosen[role]])
            self.assertEqual(len(s["hands"][role]), 7)

    def test_crowded_prize_giving_cap_end_and_oldest_first(self):
        s = position([("D01", 4), ("D07", 4), ("D17", 1), ("D02", 3)], chapter=10)
        s["scores"].update(alice=7, wonderland=6)
        s["doors"]["D17"]["seals"]["2"] = "A"
        s["doors"]["D01"]["tokens"] = 3
        s["doors"]["D07"]["tokens"] = 2
        visit(s, "D17")
        game.end_visit(s, "clean")
        self.assertEqual(s["phase"], "prize_book")
        game.apply(s, "wonderland", "book/T1")
        self.assertEqual(s["result"], "draw")
        self.assertEqual(s["scores"], {"alice": 10, "wonderland": 10})
        self.assertTrue(s["doors"]["D02"]["notice"])
        ledger = next(
            e["data"]["ledger"] for e in s["_events"] if e["kind"] == "prize_income"
        )
        self.assertEqual(
            [(r["door"], r["paid"]) for r in ledger],
            [("D01", 3), ("D07", 1), ("D02", 0)],
        )
        self.assertEqual([r["age_rank"] for r in ledger], [1, 2, 4])
        self.assertEqual((ledger[1]["lost"], ledger[2]["deferred"]), (1, 1))
        self.assertNotIn("T1", s["board"])

    def test_unfinished_final_target_sentenced_late_consumes_helpers_only(self):
        s = position([("D02", 4)], chapter=10)
        item = spawn_piece(s, "A Clean Pocket", "item", "alice", "riverbank")
        helper = spawn_piece(s, "Dinah", "companion", "alice", "riverbank")
        visit(s, "D02", [item, helper])
        s["scores"]["wonderland"] = 1  # one already conceded clause
        game.end_visit(s, "late")
        self.assertEqual(s["scores"]["wonderland"], 3)
        self.assertNotIn(helper, s["pieces"])
        self.assertIn(item, s["pieces"])
        self.assertTrue(all(s["aspects"][n]["flustered"] for n in list(ASPECTS)[:2]))
        self.assertIn({"door": "D02", "reason": "sentence"}, s["resolved"])

    def test_prologue_late_zero_score_and_no_repeat_recovery(self):
        s = ready_prologue()
        visit(s, "O1")
        for n in s["visit"]["visitors"]:
            s["aspects"][n]["composure"] = 1
        game.end_visit(s, "late")
        self.assertEqual(s["scores"], dict.fromkeys(game.SEATS, 0))
        self.assertEqual(
            [s["aspects"][n]["composure"] for n in list(ASPECTS)[:2]], [1, 1]
        )

    def test_recovery_orders_and_both_private_notions(self):
        s = position([("D04", 1), ("D02", 1), ("D03", 1)])
        person = spawn_piece(
            s,
            "The Mouse",
            "personage",
            "wonderland",
            "D02",
            known=False,
            temper=2,
            peeve=True,
        )
        reg = spawn_piece(
            s,
            "A Slate for the Jury",
            "trimming",
            "wonderland",
            "D02",
            card=next(
                uid for uid, c in CARDS.items() if c["name"] == "A Slate for the Jury"
            ),
        )
        known = spawn_piece(s, "Very Good Advice", "sleeve", "alice", "D02", paid=1)
        secret = spawn_piece(
            s, "Another Cup", "sleeve", "wonderland", "D02", known=False, paid=2
        )
        game._departure(s, "D02", "muddled")
        self.assertEqual(s["pieces"][person]["loc"], "offstage")
        self.assertTrue(s["pieces"][person]["known"])
        self.assertNotIn(reg, s["pieces"])
        game._next_morning(s)
        self.assertEqual(s["pieces"][person]["loc"], "D04")
        self.assertEqual(s["pieces"][person]["temper"], 2)
        self.assertEqual(s["phase"], "recovery_notions")
        game.apply(s, "alice", "assign/D04")
        self.assertEqual(s["pieces"][known]["loc"], "loose")
        game.apply(s, "wonderland", "assign/D03")
        self.assertEqual(s["phase"], "wandering")
        self.assertFalse(s["pieces"][secret]["known"])
        self.assertEqual(
            (s["pieces"][secret]["loc"], s["pieces"][secret]["paid"]), ("D03", 2)
        )
        self.assertEqual(
            (s["pieces"][known]["loc"], s["pieces"][known]["paid"]), ("D04", 1)
        )
        self.assertFalse(s["recovery_due"])
        self.assertFalse(s["pieces"][person]["peeve"])

    def test_backstop_on_full_board_then_shut_protects_trial(self):
        s = position([(d, 1) for d in ("D01", "D02", "D03", "D04", "D05")], chapter=4)
        game._next_morning(s)
        self.assertEqual(s["phase"], "morning_book")
        game.apply(s, "wonderland", "book/T3")
        self.assertTrue(s["trial_entered"])
        self.assertEqual(len(s["board"]), 6)
        self.assertEqual(s["doors"]["T3"]["row"], 1)
        game.end_visit(s, "decline")
        self.assertEqual(s["phase"], "prize_shut")
        choices = game.choices(s, "wonderland")
        self.assertTrue(all("T3" not in opt["id"] for opt in choices))
        game.apply(s, "wonderland", choices[0]["id"])
        self.assertIn("T3", s["board"])
        self.assertEqual(sum(d in game.TRIALS for d in s["board"]), 1)
        self.assertEqual(s["chapter"], 6)

    def test_same_price_hidden_sleeves_and_revealed_identity_through_reclaim(self):
        from webgame import engine

        def command(state, seat, *args):
            return engine.advance(
                state, seat, json.dumps(args, ensure_ascii=False, separators=(",", ":"))
            )

        observations = []
        for name in ("Another Cup", "The Witness Must Sit Down"):
            s = position([("D01", 1), ("D03", 1)], chapter=2)
            s["actor"] = "wonderland"
            hand, deck = s["hands"]["wonderland"], s["decks"]["wonderland"]
            card = next(cid for cid in hand + deck if CARDS[cid]["name"] == name)
            if card not in hand:
                j = deck.index(card)
                hand[0], deck[j] = deck[j], hand[0]
            s["doors"]["D01"]["hints"] = 1
            s["_events"] = []
            events = command(s, "wonderland", "sleeve", card, "D01")
            uid = game._local(s, "D01", "sleeve")[0]
            self.assertEqual(
                engine.project(s, "wonderland")["pieces"][uid]["name"], name
            )
            observations.append(
                (engine.project(s, "alice"), engine.options(s, "alice"), events)
            )
            if name == "Another Cup":
                # Retain an independent, serialized observation before gameplay continues.
                observations[-1] = json.loads(json.dumps(observations[-1]))
                command(s, "alice", "hint", "D01", uid)
                self.assertEqual(
                    engine.project(s, "alice")["pieces"][uid]["name"], name
                )
                game._departure(s, "D01", "shut")
                game._begin_loose(s)
                game.apply(s, "wonderland", "assign/D03")
                command(s, "alice", "pass")
                command(s, "wonderland", "reclaim", uid)
                self.assertEqual(
                    engine.project(s, "alice")["known_hands"]["wonderland"], [card]
                )
                command(s, "alice", "pass")
                command(s, "wonderland", "sleeve", card, "D03")
                uid = game._local(s, "D03", "sleeve")[0]
                self.assertEqual(
                    engine.project(s, "alice")["pieces"][uid]["name"], name
                )
                self.assertEqual(
                    engine.project(s, "alice")["known_hands"]["wonderland"], []
                )
        self.assertEqual(observations[0], json.loads(json.dumps(observations[1])))

    def test_name_actual_concession_before_muddled_ending(self):
        from webgame import engine

        s = position([("D04", 1)], chapter=10)
        visit(s, "D04")
        s["visit"].update(muddled=True, conceded=["Manners", "Nerve"])
        s["_events"] = []
        game.end_visit(s, "muddled")
        self.assertEqual(s["phase"], "prize_muddle")
        self.assertEqual(
            [c["id"] for c in game.choices(s, "alice")], ["name/Manners", "name/Nerve"]
        )
        self.assertEqual(game.choices(s, "wonderland"), [])
        self.assertFalse(any(e["kind"] == "door_ending" for e in s["_events"]))
        with self.assertRaises(ValueError):
            game.apply(s, "alice", "name/Tall")
        replay = json.loads(json.dumps(s))
        for state in (s, replay):
            result = engine.advance(state, "alice", "name/Nerve")
            ordered = [x["kind"] for x in result]
            self.assertLess(
                ordered.index("concession_named"), ordered.index("door_ending")
            )
            self.assertEqual(
                next(e["text"] for e in result if e["kind"] == "door_ending"),
                DOORS["D04"]["outcomes"]["Muddled Through"],
            )
            self.assertEqual(state["result"], "draw")
        self.assertEqual(engine.digest(s), engine.digest(replay))

    def test_printed_cake_lesson_through_first_wandering(self):
        s = game.new_game(12)
        for _ in range(2):
            game.apply(s, "wonderland", "place/O1")
        for command in (
            "door/O2",
            "aspect/Curious Alice",
            "aspect/Alice, Nine Feet High",
            "commit",
        ):
            game.apply(s, "alice", command)
        actions = (
            ("alice", "Try B with Curious Alice"),
            ("wonderland", "Pass on the Objection"),
            ("alice", "Pay · Curious Alice: Curiosity"),
            ("alice", "Try A with Curious Alice"),
            ("wonderland", "Dripping Creature · raise · Curiosity · 1"),
            (
                "alice",
                "Pay · Curious Alice: Curiosity + Curious Alice puts her foot down",
            ),
            ("alice", "Try A with Alice, Nine Feet High"),
            ("wonderland", "Pass on the Objection"),
            ("alice", "Pay · Alice, Nine Feet High: Tall"),
        )
        for seat, label in actions:
            action = next(o for o in attempts.choices(s, seat) if o["label"] == label)
            attempts.apply(s, seat, action["id"])
        game.apply(s, "wonderland", "done")
        self.assertEqual((s["phase"], s["chapter"], s["bonus"]), ("wandering", 1, "O2"))
        self.assertEqual(
            len(
                [p for p in s["pieces"].values() if p["name"] == game.HEAD_STARTS["O2"]]
            ),
            1,
        )
        self.assertEqual(sum(p["flustered"] for p in s["aspects"].values()), 0)
        self.assertEqual(s["scores"], dict.fromkeys(game.SEATS, 0))

    def test_match_from_prologue_to_still_live_trial_ending(self):
        # Only public actions are submitted, with both seats independently discarding.
        # Choosing the first Hall entry yields the deterministic passive Chapters.
        s = game.new_game(0)
        for _ in range(300):
            phase = s["phase"]
            if phase == "ended":
                break
            referee = preparation if phase == "wandering" else game
            for seat in game.SEATS if s["actor"] == "both" else (s["actor"],):
                options = referee.choices(s, seat)
                if options:
                    break
            preferred = {
                "commit": "decline",
                "wandering": '["pass"]',
                "setup_figures": "done",
                "hand_trim": "submit",
                "recovery_pieces": "leave",
                "recovery_notions": "leave",
            }
            command = next(
                (o["id"] for o in options if o["id"] == preferred.get(phase)), None
            )
            if not command:
                if phase == "hand_trim":
                    command = next(
                        o["id"] for o in options if o["label"].startswith("Discard ")
                    )
                else:
                    command = options[0]["id"]
            referee.apply(s, seat, command)
            if s["chapter"]:
                cards = [
                    cid
                    for seat in game.SEATS
                    for zone in ("decks", "hands", "discards")
                    for cid in s[zone][seat]
                ]
                cards.extend(p["card"] for p in s["pieces"].values() if p.get("card"))
                self.assertEqual(Counter(cards), Counter(CARDS.keys()))
        self.assertEqual(s["phase"], "ended")
        self.assertTrue(s["trial_entered"])
        self.assertIn(s["trial"], s["board"])
        endings = [e for e in s["_events"] if e["kind"] in ("ending", "trial_ending")]
        self.assertEqual([e["kind"] for e in endings], ["ending", "trial_ending"])
        self.assertEqual(
            endings[-1]["text"], DOORS[s["trial"]]["outcomes"]["Still live"]
        )
        self.assertNotIn(
            "Still on the board", DOORS[s["trial"]]["outcomes"]["Sentenced"]
        )

    def test_clean_cleanup_and_four_place_choice(self):
        s = position([("D03", 1)], chapter=10)
        for n in [
            "Thoughts of Dinah",
            "Bill’s Chimney",
            "The King’s Pardon",
            "The Puppy’s Thistle",
        ]:
            spawn_piece(s, n, "place", "alice", "riverbank")
        stopped = spawn_piece(
            s, "The Mouse", "personage", "wonderland", "D03", temper=2, known=False
        )
        trim = spawn_piece(s, "test trimming", "trimming", "wonderland", stopped)
        bound = spawn_piece(s, "Footman", "companion", "wonderland", "D03")
        holding = spawn_piece(
            s, "Bank of the Pool", "place", "wonderland", "D03", permanent=True
        )
        sleeve = spawn_piece(
            s, "Very Good Advice", "sleeve", "alice", "D03", known=False, paid=1
        )
        visit(s, "D03")
        game.end_visit(s, "clean")
        self.assertEqual(s["phase"], "prize_place")
        self.assertFalse(s["pieces"][stopped]["known"])
        replaced = game._local(s, "riverbank", "place")[0]
        game.apply(s, "alice", "replace/" + replaced)
        self.assertTrue(s["pieces"][stopped]["known"])
        for gone in (trim, bound, holding):
            self.assertNotIn(gone, s["pieces"])
        self.assertEqual(
            (s["pieces"][stopped]["loc"], s["pieces"][stopped]["temper"]),
            ("offstage", 2),
        )
        self.assertEqual(s["pieces"][sleeve]["loc"], "loose")
        self.assertNotIn(replaced, s["pieces"])
        self.assertEqual(len(game._local(s, "riverbank", "place")), 4)
        self.assertIn("The Dodo’s Circle", [p["name"] for p in s["pieces"].values()])
        self.assertEqual(s["result"], "draw")


if __name__ == "__main__":
    unittest.main()
