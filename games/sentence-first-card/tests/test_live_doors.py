"""The live Door count (Docket OB-10, VA-02): four ordinarily, three easier, five harder."""

import tempfile
import unittest
from pathlib import Path

from webgame import history, lifecycle, referees, store


def main_deal(live):
    extra = {} if live is None else {"live": live}
    s = lifecycle.new_game(53, **extra)
    for _ in range(2):
        lifecycle.apply(s, "wonderland", "place/O2")
    for _ in range(2):
        lifecycle.apply(s, "alice", "decline")
    lifecycle.apply(s, "wonderland", "done")
    return s


class LiveDoorsTest(unittest.TestCase):
    def test_opening_deal_follows_the_count(self):
        for live, rows in ((None, [1, 2, 3, 1, 2]), (5, [1, 2, 3, 1, 2]), (4, [1, 2, 3, 1]), (3, [1, 2, 3])):
            s = main_deal(live)
            self.assertEqual([s["doors"][d]["row"] for d in s["board"]], rows)
            self.assertEqual(len(s["hall"]), 13)

    def test_recorded_games_keep_their_state(self):
        # A game made before the choice carries no "live" key, so stored snapshots match.
        self.assertNotIn("live", lifecycle.new_game(7))
        self.assertNotIn("live", lifecycle.new_game(7, live=5))
        self.assertEqual(lifecycle.new_game(7, live=4)["live"], 4)
        with self.assertRaises(ValueError):
            lifecycle.new_game(7, live=6)

    def test_history_replays_the_chosen_count(self):
        _, state, _ = next(history.positions(53, [], lifecycle_referee(), False, 3))
        self.assertEqual(state["live"], 3)
        with self.assertRaises(ValueError):
            next(history.positions(53, [], lifecycle_referee(), False, 6))

    def test_tables_record_the_choice(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "room.db"
        store.initialize(path)
        db = store.connect(path)
        self.addCleanup(db.close)
        store.authenticate(db, "alice-test", "study-password", True)
        legacy = referees.DEFAULT is referees.legacy
        g = store.create(db, 1, "alice", True)
        row = db.execute("SELECT live_doors FROM matches WHERE id=?", (g["id"],)).fetchone()
        self.assertEqual(row[0], 5 if legacy else 4)
        if not legacy:
            g = store.create(db, 1, "alice", True, live_doors=3)
            row = db.execute("SELECT live_doors FROM matches WHERE id=?", (g["id"],)).fetchone()
            self.assertEqual(row[0], 3)
        with self.assertRaises(store.Failure):
            store.create(db, 1, "alice", True, live_doors=6)


def lifecycle_referee():
    from webgame import engine
    return engine


if __name__ == "__main__":
    unittest.main()
