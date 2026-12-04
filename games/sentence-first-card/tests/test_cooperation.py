import unittest

from tests.test_attempts import CURIOUS, NERVE, POLITE, card, fixture
from webgame import attempts, cooperation, engine


class CooperationRecord(unittest.TestCase):
    def test_surplus_ignored_second_and_actual_retry_on_one_visit(self):
        s = fixture("D26", row=1, party=(POLITE, NERVE, CURIOUS))
        s.update(visit=None, phase="commit", actor="alice")
        s["hands"]["wonderland"] = [card("howdoththelittlecrocodile")]
        events = []
        revision = 1

        def choose(action):
            nonlocal revision
            revision += 1
            effects = engine.advance(s, s["actor"], action)
            events.extend(dict(e, revision=revision) for e in effects)

        def act(verb, *args):
            choose(attempts._id(verb, *args))

        choose("door/D26")
        for visitor in (POLITE, NERVE, CURIOUS):
            choose("aspect/" + visitor)
        choose("commit")
        act("try", "B", POLITE)
        act("pass_objection")
        act("pass_retort")
        act("pay", "Manners", NERVE, "Manners", "", "", "")

        act("try", "A", NERVE)
        croc = next(o for o, op, args in attempts._options(s, "wonderland")
                    if op == "object" and args[-1].get("target") == CURIOUS)
        choose(croc["id"])
        act("pass_retort")
        act("pay", "Nerve", CURIOUS, "Lessons", "", "", "")
        act("retry")

        act("try", "A", NERVE)
        act("pass_objection")
        act("pass_retort")
        act("pay", "Nerve", CURIOUS, "Lessons", "", "", "")
        act("slip", POLITE)

        surplus, ignored, repeated = cooperation.rows(events)
        self.assertEqual(surplus["visitors"], [POLITE, NERVE, CURIOUS])
        self.assertEqual(surplus["supplied"], {"Manners": 3})
        self.assertEqual(surplus["both_contributed"], 1)
        self.assertEqual(surplus["both_indispensable_fixed_allocation"], 0)
        self.assertEqual(ignored["both_paid"], 1)
        self.assertEqual(ignored["ignored_sources"], [CURIOUS])
        self.assertEqual(ignored["second_credited"], 0)
        self.assertEqual(ignored["both_contributed"], 0)
        self.assertEqual(ignored["both_indispensable_fixed_allocation"], "")
        self.assertEqual(ignored["outcome"], "stage_kept_open")
        self.assertEqual(ignored["retried_in_minute"], 3)
        self.assertEqual(repeated["retry_of_minute"], 2)
        self.assertEqual(repeated["both_contributed"], 1)
        self.assertEqual(repeated["both_indispensable_fixed_allocation"], 1)
        self.assertEqual(repeated["visit_outcome"], "slip")
