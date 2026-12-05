"""Docket 0002.20261205T0204Z at the candidate table: income is uncapped (F1) and an
invented rule adds nothing to a clean award (F3). Recorded 0001 games keep the cap."""

import tempfile
import unittest
from pathlib import Path

from webgame import lifecycle, store


def main_deal(**extra):
    s = lifecycle.new_game(53, live=4, **extra)
    for _ in range(2):
        lifecycle.apply(s, "wonderland", "place/O2")
    for _ in range(2):
        lifecycle.apply(s, "alice", "decline")
    lifecycle.apply(s, "wonderland", "done")
    return s


def income(s, offered):
    doors = s["board"][: len(offered)]
    s["settlement"] = {
        "sentences": list(zip(doors, offered)),
        "age_rank": {d: i for i, d in enumerate(s["board"], start=1)},
    }
    before = s["scores"]["wonderland"]
    lifecycle._pay_income(s)
    return s["scores"]["wonderland"] - before


def notices(s):
    from webgame.lifecycle import DOORS, ROWS
    return sum(
        1
        for d in s["board"]
        if DOORS[d]["notice_row"] and s["doors"][d]["notice"] and s["doors"][d]["row"] >= ROWS.index(DOORS[d]["notice_row"])
    )


class Docket0002Test(unittest.TestCase):
    def test_rules_key_only_when_chosen(self):
        self.assertNotIn("rules", lifecycle.new_game(7))
        self.assertEqual(lifecycle.new_game(7, rules="0002")["rules"], "0002")
        with self.assertRaises(ValueError):
            lifecycle.new_game(7, rules="0003")

    def test_income_is_uncapped_under_0002(self):
        self.assertEqual(income(main_deal(), [3, 3]), 4)
        self.assertEqual(income(main_deal(rules="0002"), [3, 3]), 6 + notices(main_deal(rules="0002")))

    def test_new_candidate_tables_record_0002(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "games.sqlite"
            store.initialize(path)
            with store.connect(path) as db:
                cols = [r[1] for r in db.execute("PRAGMA table_info(matches)")]
                self.assertIn("docket_rules", cols)
                self.assertEqual(store.live_option(4, "0002"), {"live": 4, "rules": "0002"})
                self.assertEqual(store.live_option(5, "0001"), {})


if __name__ == "__main__":
    unittest.main()
