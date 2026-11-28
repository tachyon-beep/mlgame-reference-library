"""Numerical regressions for the public, finite-float64 checkpoint interface."""

import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "External actor requires NumPy")
class FiniteCheckpointInferenceTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from experiments.external_gym.actor import MaskedActor

        self.np = np
        self.actor = MaskedActor
        self.limit = float(np.finfo(np.float64).max)
        self.matrix = np.zeros((32, 16))
        self.bias = np.zeros(16)
        self.output = np.zeros(16)
        self.rows = np.zeros((3, 32))
        self.observation = {"features": self.rows, "action_mask": [1, 0, 1]}

    def test_public_loader_and_sampler_with_one_saturated_winner(self):
        from experiments.external_gym.actor import load_actor

        self.matrix[0, :] = 40
        self.output[:] = self.limit
        self.rows[:, 0] = [1, 1, -1]
        params = self.actor((self.matrix, self.bias, self.output)).export()
        document = {"format": 1, "rules_version": 5, "actors": {"7": {"trained": params}}}
        with TemporaryDirectory() as folder:
            path = Path(folder) / "actor.json"
            path.write_text(json.dumps(document, allow_nan=False))
            loaded = load_actor(path, 7)
        with self.np.errstate(all="raise"):
            self.np.testing.assert_array_equal(loaded.probabilities(self.observation), [1, 0, 0])
            self.assertEqual(loaded.draw(self.observation, self.np.random.default_rng(7)), 0)

    def test_common_score_offset_preserves_the_unit_difference(self):
        # These logits are N*max_float + 1 and N*max_float - 1. Subtracting
        # individually rounded logits would lose the difference even for N=1.
        self.matrix[0, -1] = 40
        self.rows[:, 0] = [1, 0, -1]
        self.output[-1] = 1
        first = 1 / (1 + self.np.exp(-2))
        for signs in ((1,), (1, 1), (1, 1, -1, -1)):
            with self.subTest(signs=signs), self.np.errstate(all="raise"):
                self.output[:len(signs)] = [sign*self.limit for sign in signs]
                self.bias[:len(signs)] = 40
                actor = self.actor((self.matrix, self.bias, self.output))
                self.np.testing.assert_allclose(actor.probabilities(self.observation), [first, 0, 1-first])

    def test_hidden_dot_products_cancel_before_applying_tanh(self):
        # Four enormous products cancel, leaving just the fifth feature.
        self.matrix[:4, 0] = [self.limit, self.limit, -self.limit, -self.limit]
        self.matrix[4, 0] = self.output[0] = 1
        self.rows[:, 4] = [1, 0, -1]
        actor = self.actor((self.matrix, self.bias, self.output))
        first = 1 / (1 + self.np.exp(-2*self.np.tanh(1)))
        for multiplier in (1, 2):
            with self.subTest(multiplier=multiplier), self.np.errstate(all="raise"):
                self.rows[:, :4] = multiplier
                self.np.testing.assert_allclose(actor.probabilities(self.observation), [first, 0, 1-first])

    def test_in_place_training_updates_cross_the_safe_range(self):
        actor = self.actor((self.matrix, self.bias, self.output))
        self.rows[:, 0] = [1, 0, -1]
        self.np.testing.assert_array_equal(actor.probabilities(self.observation), [.5, 0, .5])
        matrix, bias, output = actor.params
        matrix[0, 2] = 40
        bias[:2] = 40
        output[:3] = [self.limit, self.limit, 1]
        first = 1 / (1 + self.np.exp(-2))
        with self.np.errstate(all="raise"):
            self.np.testing.assert_allclose(actor.probabilities(self.observation), [first, 0, 1-first])
        output[:] = 0
        self.np.testing.assert_array_equal(actor.probabilities(self.observation), [.5, 0, .5])

    def test_invalid_inputs_are_rejected_before_scoring(self):
        actor = self.actor((self.matrix, self.bias, self.output))
        for mask in ([-1, 2, 0], [0, .5, 1], [1, self.np.nan, 0]):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                actor.probabilities({**self.observation, "action_mask": mask})
        self.rows[1, 0] = self.np.nan
        with self.assertRaises(ValueError):
            actor.probabilities(self.observation)
