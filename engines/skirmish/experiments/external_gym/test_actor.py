import unittest

try:
    import numpy as np
    from .actor import MaskedActor
except ModuleNotFoundError as error:
    if error.name != "numpy":
        raise
    raise unittest.SkipTest("optional NumPy learner dependency") from error


class MaskedActorTests(unittest.TestCase):
    def test_noncontiguous_mask_and_forced_decision(self):
        actor = MaskedActor.initialize(91)
        observation = {"features": [[0] * 32 for _ in range(4)], "action_mask": [0, 1, 0, 1]}
        np.testing.assert_allclose(actor.probabilities(observation), [0, 0.5, 0, 0.5])
        for seed in range(15):
            self.assertIn(actor.draw(observation, np.random.default_rng(seed)), (1, 3))
        observation["action_mask"] = [0, 0, 1, 0]
        rng = np.random.default_rng(104)
        state = rng.bit_generator.state
        self.assertEqual(actor.draw(observation, rng), 2)
        self.assertEqual(state, rng.bit_generator.state)

    def test_masked_log_probability_gradient_matches_finite_difference(self):
        rng = np.random.default_rng(17)
        actor = MaskedActor.initialize(88)
        observation = {"features": rng.normal(size=(5, 32)), "action_mask": [1, 1, 0, 1, 0]}
        grads = [np.zeros_like(a) for a in actor.params]
        sampled = actor.draw(observation, rng, grads)
        for tensor, gradient, index in zip(actor.params, grads, ((2, 3), (4,), (3,))):
            old = tensor[index]
            tensor[index] = old + 1e-5
            upper = np.log(actor.probabilities(observation)[sampled])
            tensor[index] = old - 1e-5
            lower = np.log(actor.probabilities(observation)[sampled])
            tensor[index] = old
            self.assertAlmostEqual((upper - lower) / 2e-5, gradient[index], places=7)

    def test_empty_mask_rejected_before_sampling(self):
        actor = MaskedActor.initialize(91)
        with self.assertRaisesRegex(ValueError, "No legal actions"):
            actor.draw({"features": np.zeros((4, 32)), "action_mask": [0] * 4}, np.random.default_rng(1))


if __name__ == "__main__":
    unittest.main()
