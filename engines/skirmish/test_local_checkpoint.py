"""Play actual training-pack exports and verify portable checkpoint identity."""
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import Match, Server, verify_replay
from spectator_policies import local_checkpoint

ROOT = Path(__file__).resolve().parent
PACK = ROOT / 'experiments/middle_v5/results/policies.json'
ACTORS = ROOT / 'experiments/external_gym/results/actors.json'


def server(checkpoint=None, key=None):
    with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
        return Server(('127.0.0.1', 0), checkpoint=checkpoint, policy_key=key)


class LocalCheckpointTests(unittest.TestCase):
    def test_gym_checkpoint_selection_schema_and_dependency(self):
        from engine import feature_names
        data = json.loads(ACTORS.read_bytes())
        with self.assertRaisesRegex(ValueError, '--policy-key.*516103:trained'):
            local_checkpoint(ACTORS, None, 5)
        with self.assertRaisesRegex(ValueError, 'rules version'):
            local_checkpoint(ACTORS, '516103:trained', 3)
        with patch.dict('sys.modules', {'numpy': None}):
            with self.assertRaisesRegex(ValueError, 'pip install numpy'):
                local_checkpoint(ACTORS, '516103:trained', 5)
            self.assertIsNotNone(local_checkpoint(PACK, 'regular', 5))
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'actors.json'
            for invalid in [
                {'actors': []}, {'actors': {'7': {'arbitrary': []}}}, {'policies': {}},
                {'features': list(reversed(feature_names(5)))}, {'input_features': 32.0}, {'hidden_units': 15},
                {'registered_environment': 'other-environment'}, {'actors': {'516103': {'trained': [[], [], []]}}},
            ]:
                with self.subTest(fields=list(invalid)):
                    path.write_text(json.dumps(dict(data, **invalid)))
                    with self.assertRaises(ValueError):
                        local_checkpoint(path, '516103:trained', 5)
            for value in [True, float('nan'), 1_000_001, 10**500]:
                data['actors']['516103']['trained'][0][0][0] = value
                path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, 'parameter value'):
                    local_checkpoint(path, '516103:trained', 5)

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'NumPy required for a local Gym actor')
    def test_real_nondefault_actor_and_standalone_replay(self):
        import numpy as np
        from experiments.external_gym.actor import load_actor
        from gym_env import action_observation
        for stage in ('initial', 'trained'):
            entry = '516103:' + stage
            loaded = server(ACTORS, entry)
            independent = load_actor(ACTORS, 516103, stage)
            key = loaded.catalog['local_opponent']
            row = loaded.catalog['opponents'][-1]
            self.assertNotIn('games', row)
            self.assertEqual(loaded.models[key].descriptor()['parameters'], independent.export())
            self.assertEqual(row['checkpoint']['model_sha256'], loaded.models[key].descriptor()['parameters_sha256'])
            for side in (0, 1):
                seed = 42
                match = loaded.add_match({'opponent': key, 'reference_side': 1-side, 'seed': seed})
                guest_rng = np.random.default_rng(seed*8 + 1 + side)
                count = 0
                while not match.game.done:
                    if match.game.turn == side:
                        obs = action_observation(match.game)
                        obs['features'] = np.asarray(obs['features'], dtype=np.float32)
                        legal = match.game.legal_actions()
                        expected = legal[independent.draw(obs, guest_rng)]
                        match.advance(None)
                        self.assertEqual(match.history[-1]['action'], expected)
                        count += 1
                    else:
                        match.advance(None)
                    if len(match.history) == 3:
                        partial = match.replay()
                        fresh = server(ACTORS, entry)
                        self.assertTrue(fresh.replay_request(partial)['can_continue'])
                        resumed = fresh.match(fresh.replay_request(partial, continue_live=True)['id'])
                        self.assertFalse(server(ACTORS, '516107:'+stage).replay_request(partial)['can_continue'])
                self.assertGreater(count, 0)
                while not resumed.game.done:
                    resumed.advance(None)
                self.assertEqual(match.replay(), resumed.replay())
                with patch.object(Path, 'open', side_effect=AssertionError('read the source pack')):
                    verify_replay(match.replay())

    def test_local_export_preserves_release_and_replays(self):
        baseline = server()
        loaded = server(PACK, 'regular')
        row = loaded.catalog['opponents'][-1]
        key = loaded.catalog['local_opponent']
        self.assertEqual(key, row['id'])
        self.assertEqual(row['checkpoint']['file_sha256'], hashlib.sha256(PACK.read_bytes()).hexdigest())
        self.assertNotIn('games', row)
        self.assertEqual(loaded.catalog['opponents'][:-1], baseline.catalog['opponents'])
        self.assertEqual(loaded.models[key], baseline.models['regular'])
        for name, model in baseline.models.items():
            self.assertEqual(model, loaded.models[name])
        for side in (0, 1):
            original = loaded.add_match({'opponent': key, 'reference_side': side, 'seed': 42})
            released = Match('regular', 42, baseline.models, reference_side=side, rules_version=5)
            for _ in range(3):
                self.assertEqual(original.advance(None), released.advance(None))
            partial = original.replay()
            different = server(PACK, 'veteran')
            self.assertNotEqual(loaded.catalog['series_identity'], different.catalog['series_identity'])
            self.assertFalse(different.replay_request(partial)['can_continue'])
            self.assertFalse(baseline.replay_request(partial)['can_continue'])
            restored_server = server(PACK, 'regular')
            restored = restored_server.replay_request(partial, continue_live=True)
            resumed = restored_server.match(restored['id'])
            while not original.game.done:
                event = original.advance(None)
                self.assertEqual(event, resumed.advance(None))
                self.assertEqual(event, released.advance(None))
            self.assertEqual(original.replay(), resumed.replay())
            verify_replay(original.replay())

    def test_file_repack_and_selected_entry(self):
        single = ROOT / 'experiments/challenger-results/challenger.json'
        model, info = local_checkpoint(single, None, 3)
        self.assertEqual(info['checkpoint']['key'], 'challenger')
        data = json.loads(single.read_bytes())
        with TemporaryDirectory() as directory:
            p = Path(directory) / 'relocated.json'
            data['policies']['renamed'] = {'weights': list(model)}
            p.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, '--policy-key.*challenger.*renamed'):
                local_checkpoint(p, None, 3)
            with self.assertRaisesRegex(ValueError, '--policy-key'):
                local_checkpoint(p, 'missing', 3)
            _, renamed = local_checkpoint(p, 'renamed', 3)
            self.assertEqual(renamed['id'], info['id'])
            self.assertNotEqual(renamed['checkpoint']['file_sha256'], info['checkpoint']['file_sha256'])

    def test_malformed_weights_and_schema(self):
        data = json.loads(PACK.read_bytes())
        with TemporaryDirectory() as directory:
            p = Path(directory) / 'bad.json'
            for value in ([], True, {}, float('inf'), float('nan'), 10**400):
                with self.subTest(weight=value):
                    bad = dict(data, policies={'one':{'weights':[value]*len(data['features'])}})
                    p.write_text(json.dumps(bad))
                    with self.assertRaisesRegex(ValueError, 'weight'):
                        local_checkpoint(p, None, 5)
            for bad in ([], dict(data, format=True), dict(data, rules_version=5.0), dict(data, rules_version=3),
                        dict(data, features=data['features'][::-1]), dict(data, policies={}),
                        dict(data, policies={'one':{}}), dict(data, policies={'one':{'weights':[]}})):
                p.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    local_checkpoint(p, None, 5)
            p.write_bytes(b' '*(2*1024*1024+1))
            with self.assertRaisesRegex(ValueError, '2 MiB'):
                local_checkpoint(p, None, 5)
