"""Small positions with known outcomes for the matched visit-pressure diagnostics."""

import unittest

from webgame.study import visit_pressure as visits
from webgame.study import visit_pressure_diagnostics as diagnostics


class VisitPressureTests(unittest.TestCase):
    def test_one_clause_counts_once_per_occurrence_regardless_of_level(self):
        party = ((("X", 2),),)
        missing_three = ((("Y", 3),),)
        existing = ((("X", 2),),)
        self.assertEqual(
            diagnostics.minimum_bare_concessions(
                (missing_three, existing, existing), party
            ),
            1,
        )
        self.assertEqual(
            diagnostics.minimum_bare_concessions((missing_three,) * 3, party), 3
        )

    def test_two_distinct_clauses_need_two_people_even_at_level_one(self):
        stage = ((("X", 2), ("Y", 1)),)
        rows = (stage,) * 3
        party = ((("X", 2),), (("Y", 1),))
        self.assertEqual(visits.minimum_spend(rows, party), (6, 5))
        self.assertEqual(
            visits.minimum_spend(diagnostics.level_one(rows), party), (6, 5)
        )
        self.assertEqual(
            visits.minimum_spend(diagnostics.either_clause(rows), party), (3, 3)
        )
        for stage_index in range(3):
            self.assertEqual(
                visits.minimum_spend(rows, party, unassisted_stage=stage_index),
                (None, 5),
            )

    def test_funded_conversions_have_distinct_reasons(self):
        x2, x3, y1 = ((("X", 2),),), ((("X", 3),),), ((("Y", 1),),)
        party = ((("X", 2),),)
        for stages, team, reason in [
            ((x2, x2, y1), party, "clause_coverage"),
            ((x3, y1, y1), ((("X", 1), ("Y", 2)),), "single_stage_levels"),
            ((x3, x3, x2), party, "shared_boosts"),
        ]:
            with self.subTest(reason=reason):
                self.assertEqual(visits.minimum_spend(stages, team), (None, 3))
                self.assertEqual(diagnostics.minimum_bare_concessions(stages, team), 1)
                relaxed, _ = visits.minimum_spend(diagnostics.level_one(stages), team)
                self.assertEqual(
                    diagnostics.conversion_reason(stages, team, relaxed), reason
                )

    def test_both_rosters_map_with_the_same_capability_permutation(self):
        alice, _ = visits.alice_stock(visits.ROOT / "webgame/data/stock.json")
        tows = {
            "Heather": (("Wiring", 2), ("Signal", 1)),
            "Mara": (("Signal", 2), ("Memory", 1)),
            "Devon": (("Memory", 2), ("Hands", 1)),
            "Nadia": (("Hands", 2), ("Voice", 1)),
            "Sam": (("Voice", 2), ("Privacy", 1)),
            "Travis": (("Privacy", 2), ("Wiring", 1)),
        }
        mapped = diagnostics.roster_equivalence(tows, alice)
        self.assertEqual(set(mapped.values()), set(alice))
        self.assertEqual(mapped["Mara"], "Curious Alice")
