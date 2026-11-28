import unittest
from collections import Counter
from types import SimpleNamespace

from .run import ARMS, schedule, training_batch, np


class BaselineTests(unittest.TestCase):
    def test_both_fixed_opponent_slots_use_their_own_baseline_and_reward_group(self):
        slots = schedule(np.random.default_rng(149930101))
        for arm in ARMS:
            observed = []
            groups = []
            learner = SimpleNamespace(actor=SimpleNamespace(params=None),
                baseline={(s,side):s+.1*side for s in (0,1) for side in (0,1)},
                update=lambda iteration,gradients,rewards:groups.extend(rewards))
            def batch(job):
                _, assignments = job
                observed.extend(assignments)
                return None, [(opp,side,1) for _,_,side,opp,_ in assignments], {}
            training_batch(learner,arm,0,1,slots,batch)
            self.assertEqual(Counter((s,side) for s,side,_ in groups),{(s,side):16 for s in (0,1) for side in (0,1)})
            for (_,side,s,_),(_,_,actual,opp,baseline),(group,_,_) in zip(slots,observed,groups):
                self.assertEqual((actual,group,baseline),(side,s,s+.1*side))
                self.assertEqual(opp,"scale_50" if arm=="fixed" else ("scale_0","scale_100")[s])
