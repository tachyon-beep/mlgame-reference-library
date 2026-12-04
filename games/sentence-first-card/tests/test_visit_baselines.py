import unittest

from tests.test_attempts import CURIOUS, NERVE, POLITE, card, fixture
from webgame import engine, visit_baselines
from webgame.common import spawn_piece


class VisitBaselines(unittest.TestCase):
    def test_chosen_row_before_tantrum_and_wake_up_mid_attempt(self):
        party = (POLITE, NERVE, CURIOUS)
        state = fixture("D26", row=3, party=party)
        state.update(visit=None, phase="commit", actor="alice")
        state["aspects"][POLITE].update(composure=1, flustered=True)
        state["hands"]["alice"] = [card("beginatthebeginning")]
        spawn_piece(
            state, "The Queen of Hearts", "personage", "wonderland", "D26", temper=2
        )

        def positions():
            moves = [
                "door/D26",
                *("aspect/" + p for p in party),
                "commit",
                "try:B:Polite%20Alice",
                "wake_up",
            ]
            for revision, move in enumerate(moves, 2):
                effects = engine.advance(state, state["actor"], move)
                yield revision, state, effects

        (row,) = visit_baselines.rows(positions())
        self.assertEqual((state["doors"]["D26"]["row"], row["chosen_row"]), (2, "III"))
        self.assertEqual(
            (row["fresh_bare_minimum"], row["fresh_funded_begin_minimum"]), (None, 5)
        )
        self.assertEqual(
            (row["starting_composure"][POLITE], row["starting_flustered"]),
            (1, [POLITE]),
        )
        self.assertEqual(row["fresh_begin_rescue_constraint"], "clause_coverage")
        self.assertEqual((row["begin_in_hand"], row["begin_voiced"]), (1, 0))
        self.assertEqual(
            (row["stage_tries"], row["stage_tries_with_second_paid"], row["outcome"]),
            (1, 0, "wake_up"),
        )
