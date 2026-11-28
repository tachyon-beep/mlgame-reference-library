"""Boundary cases absent or rare in the fixed sample."""
import math
import unittest

from .run import ALL, ENDS, score, winners


class ClassifierTests(unittest.TestCase):
    def test_forced_choice_and_equal_prior(self):
        equal = (0.,)*5
        self.assertEqual(score(equal, [[1.]]*5, 0), equal)
        self.assertEqual(winners(equal, ALL), ALL)
        self.assertEqual(winners(equal, ENDS), ENDS)

    def test_zero_support_near_ties_and_binary_readout(self):
        prior = (-math.inf, -3., -2., -1., -4.)
        result = score(prior, [[1.], [0.], [1.], [1.], [1.]], 0)
        self.assertEqual(result, (-math.inf, -math.inf, -2., -1., -4.))
        self.assertEqual(winners(result, ALL), (3,))
        self.assertEqual(winners(result, ENDS), (4,))
        self.assertEqual(winners((-math.inf,)*5, ALL), ALL)
        self.assertEqual(winners((-5., -5. - 1e-13, -5. - 1e-11, -6., -7.), ALL), (0,1))
