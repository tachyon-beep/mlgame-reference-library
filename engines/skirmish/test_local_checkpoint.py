"""Play actual training-pack exports and verify portable checkpoint identity."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import Match, Server, verify_replay
from spectator_policies import local_checkpoint

ROOT = Path(__file__).resolve().parent
PACK = ROOT / 'experiments/middle_v5/results/policies.json'


def server(checkpoint=None, key=None):
    with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
        return Server(('127.0.0.1', 0), checkpoint=checkpoint, policy_key=key)


class LocalCheckpointTests(unittest.TestCase):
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
