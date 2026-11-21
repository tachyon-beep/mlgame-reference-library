import copy
import importlib.util
import json
from pathlib import Path
from random import Random
import unittest
from unittest.mock import patch

from engine import Game
import external_lineup as lineup
from policy import choose


HAS_NUMPY = importlib.util.find_spec("numpy") is not None
HAS_GYM = importlib.util.find_spec("gymnasium") is not None


class OptionalRuntimeTests(unittest.TestCase):
    def test_missing_numpy_has_install_instruction(self):
        with patch.dict("sys.modules", {"numpy": None}):
            with self.assertRaisesRegex(ValueError, "pip install numpy"):
                lineup.load_lineup()


@unittest.skipUnless(HAS_NUMPY, "NumPy required for external networks")
class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.catalog = lineup.load_lineup()

    def test_embedded_replay_does_not_read_checkpoints(self):
        game = Game("demo", 7, rules_version=5)
        model = self.models["trained"]
        document = json.loads(json.dumps(model.descriptor()))
        with patch.object(Path, "read_bytes", side_effect=AssertionError("Unexpected checkpoint read")):
            rebuilt = lineup.from_descriptor(document)
            self.assertEqual(rebuilt.distribution(game), model.distribution(game))
            self.assertEqual(rebuilt.decision(game, rebuilt.rng(313)), model.decision(game, model.rng(313)))

    def test_rejects_invalid_or_unbounded_descriptor(self):
        doc = self.models["trained"].descriptor()
        bad = []
        for key, value in (
            ("type", "unsupported"),
            ("replica_seed", True),
            ("stage", "initial"),
            ("rules_version", 4),
            ("checkpoint_sha256", "unknown"),
            ("parameters_sha256", "0" * 64),
        ):
            changed = {**doc, key: value}
            bad.append(changed)
        bad.append({**doc, "parameters": [doc["parameters"][0] * 2, *doc["parameters"][1:]]})
        for sample in (float("nan"), float("inf"), True, 1_000_001, 10**5000, [1]):
            changed = copy.deepcopy(doc)
            changed["parameters"][0][0][0] = sample
            bad.append(changed)
        for changed in bad:
            with self.assertRaises(ValueError):
                lineup.from_descriptor(changed)

    def test_catalog_reports_reference_seat_perspective(self):
        initial, trained = self.catalog["opponents"]
        self.assertEqual(
            self.catalog["study"],
            {"replica_seed": 516101, "training_games_per_replica": 3072, "held_out_layouts": 16},
        )
        self.assertEqual(
            (initial["games"], initial["wins"], initial["draws"], initial["losses"]), (384, 121, 252, 11)
        )
        self.assertEqual(
            (trained["games"], trained["wins"], trained["draws"], trained["losses"]), (384, 72, 243, 69)
        )
        self.assertEqual(self.models["initial"].rules_version, 5)
        with self.assertRaisesRegex(ValueError, "requires rules v5"):
            self.models["trained"].distribution(Game(rules_version=4))

    def test_training_stage_benchmark_identifies_models_including_named_aliases(self):
        from demo import lineup_for

        actors = lineup.RESULTS / "actors.json"
        midpoint = lineup.RESULTS.parent / "training_stages/results/midpoint.json"
        aliases = [("Middle", midpoint, "516101:trained"), ("Copy", actors, "516101:initial"),
                   ("Halfway", actors, "516103:trained")]
        options = dict(reference_checkpoint=actors, add_opponents=aliases)
        _, catalog = lineup_for(5, "gym", reference_key="516101:trained", **options)
        study = catalog["study"]
        self.assertEqual((study["kind"], study["arena"], study["held_out_seeds"], study["counts_perspective"]),
                         ("training_stages", "demo", 2048, "reference"))
        rows = {row["id"]: row for row in catalog["opponents"]}
        fields = ("training_stage", "training_games", "games", "wins", "draws", "losses")
        for key, expected in [
            ("initial", ("initial", 0, 4096, 938, 3082, 76)),
            ("Copy", ("initial", 0, 4096, 938, 3082, 76)),
            ("Middle", ("midpoint", 1536, 4096, 780, 2937, 379)),
            ("trained", ("final", 3072, 4096, 611, 2874, 611)),
        ]:
            self.assertEqual(tuple(rows[key][field] for field in fields), expected)
        self.assertTrue(set(fields).isdisjoint(rows["Halfway"]))
        _, other = lineup_for(5, "gym", reference_key="516101:initial", **options)
        self.assertNotIn("study", other)
        self.assertTrue(all(set(fields).isdisjoint(row) for row in other["opponents"]))

    @unittest.skipUnless(HAS_GYM, "Gymnasium required for public API trajectory comparison")
    def test_public_gym_actions_probabilities_rng_and_full_trajectories(self):
        import gymnasium as gym
        import numpy as np
        from experiments.external_gym.actor import load_actor

        for stage in ("initial", "trained"):
            live_model = self.models[stage]
            raw = load_actor(lineup.RESULTS / "actors.json", lineup.REPLICA_SEED, stage)
            for layout_ix, seed_ix in ((0, 0), (15, 11)):
                for side in (0, 1):
                    seed = 311_000_000 + 1000 * layout_ix + seed_ix
                    arena = f"workshop-v1-{720000 + layout_ix}"
                    live = Game(arena, seed, rules_version=5)
                    reference_rng = Random(seed * 8 + 1 + (1 - side))
                    rng = live_model.rng(seed * 8 + 1 + side)
                    raw_rng = np.random.default_rng(seed * 8 + 1 + side)

                    def reference_turns():
                        events = []
                        while not live.done and live.turn != side:
                            action = choose(live, self.models["reference"], reference_rng)
                            events.append(live.step(action))
                        return events

                    with gym.make(
                        "gymnasium_env:Underhive/StandOff-v0",
                        rules_version=5,
                        side=side,
                        arena=arena,
                        opponent="reference",
                    ) as env:
                        obs, info = env.reset(seed=seed)
                        self.assertEqual(reference_turns(), info["events"])
                        while not live.done:
                            index = raw.draw(obs, raw_rng)
                            expected = raw.probabilities(obs)[obs["action_mask"].astype(bool)]
                            action, choices = live_model.decision(live, rng)
                            self.assertEqual(action, info["actions"][index])
                            self.assertEqual([c["action"] for c in choices], info["actions"])
                            np.testing.assert_array_equal([c["probability"] for c in choices], expected)
                            self.assertEqual(rng.bit_generator.state, raw_rng.bit_generator.state)
                            step = [live.step(action), *reference_turns()]
                            obs, reward, terminated, truncated, info = env.step(index)
                            self.assertEqual(step, info["events"])
                            self.assertFalse(truncated)
                            self.assertEqual(terminated, live.done)
                        self.assertEqual(
                            reward, 0 if live.winner is None else (1 if live.winner == side else -1)
                        )


if __name__ == "__main__":
    unittest.main()
