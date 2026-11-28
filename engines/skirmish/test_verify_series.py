"""Verify portable partial and complete browser series against actual frozen policy play."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import MAX_SERIES_BYTES, ApiError, Server, lineup_for, play_fixture, verify_series

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "experiments/middle_v5/results/policies.json"
ACTORS = ROOT / "experiments/external_gym/results/actors.json"


def report(rules=5, lineup="tiers", planned=2, seeds=(716,), opponents=None, **options):
    models, cat = lineup_for(rules, lineup, **options)
    if opponents is None:
        opponents = [x["id"] for x in cat["opponents"]][:2]
    ids = ["reference", *opponents]
    fixtures = [dict(play_fixture(models, opponents, seed, rules), series_identity=cat["series_identity"])
                for seed in seeds]
    counts = {key: dict(wins=0, draws=0, losses=0) for key in opponents}
    for f in fixtures:
        for game in f["games"]:
            k = {"opponent": "wins", "reference": "losses", None: "draws"}[game["winner"]]
            counts[game["opponent"]][k] += 1
    return dict(format="underhive-series-v1", rules_version=rules, arena="demo", lineup=lineup,
                first_seed=seeds[0], planned_seeds=planned, completed_seeds=len(seeds), completed_games=4*len(seeds),
                opponents=opponents, series_identity=cat["series_identity"],
                policies={k: cat["policy_provenance"][k] for k in ids}, standings=counts, fixtures=fixtures)


class VerifySeriesTests(unittest.TestCase):
    def test_partial_complete_and_earlier_fixture_details(self):
        for version, kind in [(3, "legacy"), (4, "tiers"), (5, "tiers")]:
            doc = report(version, kind, seeds=(716, 717))
            self.assertEqual(verify_series(doc), dict(completed_games=8, completed_seeds=2, planned_seeds=2,
                                                      unrecorded_source_packs=[]))
            partial = report(version, kind)
            del partial["fixtures"][0]["first_differences"]
            self.assertEqual(verify_series(partial)["completed_games"], 4)
            for d in doc["fixtures"][0]["first_differences"]:
                if d:
                    del d["actions"]
            doc["policies"]["reference"]["checkpoint_sha256"] = None
            self.assertEqual(verify_series(doc)["unrecorded_source_packs"], ["reference"])

    def test_tampering_and_malformed_data(self):
        source = report()
        fixture = source["fixtures"][0]
        i = next(i for i, x in enumerate(fixture["first_differences"]) if x)
        edits = [
            (["first_seed"], 717), (["first_seed"], 2**53-1), (["planned_seeds"], 25), (["planned_seeds"], 0),
            (["completed_seeds"], True), (["completed_games"], 4.0), (["completed_games"], 5),
            (["opponents"], ["rookie", "rookie"]), (["opponents"], ["rookie", []]),
            (["fixtures"], []), (["fixtures", 0, "games"], fixture["games"][:3]),
            (["fixtures", 0, "games", 0, "winner"], "wrong"),
            (["fixtures", 0, "games", 0, "reference_side"], False), (["fixtures", 0, "games", 0, "decisions"], 0),
            (["fixtures", 0, "rules_version"], 4), (["fixtures", 0, "series_identity"], "bad"),
            (["fixtures", 0, "first_differences", i, "round"], 98),
            (["standings", "rookie", "wins"], 98), (["policies", "reference", "model_sha256"], "bad"),
            (["policies", "rookie", "checkpoint_sha256"], "bad"), (["series_identity"], "bad"),
        ]
        for path, value in edits:
            with self.subTest(path=path, value=value):
                data = copy.deepcopy(source)
                parent = data
                for key in path[:-1]:
                    parent = parent[key]
                parent[path[-1]] = value
                with self.assertRaises(ValueError):
                    verify_series(data)
        with self.assertRaisesRegex(ValueError, "Selected lineup"):
            verify_series(source, 4)
        with self.assertRaisesRegex(ValueError, "Selected lineup"):
            verify_series(source, lineup="gym")

    def test_cli_custom_checkpoints_and_caps(self):
        def cli(path, *args):
            return subprocess.run([sys.executable, str(ROOT / "demo.py"), "--verify-series", str(path), *args],
                                  capture_output=True, text=True)
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            alias = directory / "relocated.json"
            alias.write_bytes(PACK.read_bytes())
            opts = dict(checkpoint=PACK, policy_key="veteran", reference_checkpoint=PACK, reference_key="regular")
            _, cat = lineup_for(5, "tiers", **opts)
            doc = report(planned=1, opponents=[cat["local_opponent"], "rookie"], **opts)
            file = directory / "series.json"
            file.write_text(json.dumps(doc))
            self.assertEqual(cli(file).returncode, 1)
            args = ["--checkpoint", str(alias), "--policy-key", "veteran",
                    "--reference-checkpoint", str(alias), "--reference-key", "regular"]
            result = cli(file, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Verified 4 games in 1 of 1 planned seeds", result.stdout)
            # A repacked source can have identical linear weights and overall series identity.
            alias.write_bytes(alias.read_bytes() + b"\n")
            mismatch = cli(file, *args)
            self.assertEqual(mismatch.returncode, 1)
            self.assertIn("provenance differs", mismatch.stderr)
            file.write_bytes(b" " * (MAX_SERIES_BYTES+1))
            self.assertIn("byte limit", cli(file).stderr)

    def test_participants_only_allows_only_the_unused_checkpoint_to_change(self):
        unused = dict(checkpoint=PACK, policy_key="regular")
        for export_options, installed in ((unused, {}), ({}, unused)):
            with self.subTest(installed=installed):
                partial = report(planned=2, opponents=["rookie", "veteran"], **export_options)
                with self.assertRaisesRegex(ValueError, "Installed checkpoints differ"):
                    verify_series(partial, **installed)
                result = verify_series(partial, participants_only=True, **installed)
                self.assertEqual(result["verification_scope"], "participants_only")
                self.assertEqual((result["completed_games"], result["planned_seeds"]), (4, 2))
                with self.assertRaisesRegex(ValueError, "provenance differs for reference"):
                    verify_series(partial, participants_only=True, reference_checkpoint=PACK, reference_key="regular")
        _, catalog = lineup_for(5, "tiers", **unused)
        custom_plays = report(opponents=["rookie", catalog["local_opponent"]], **unused)
        with self.assertRaisesRegex(ValueError, "installed opponent"):
            verify_series(custom_plays, participants_only=True)
        with self.assertRaisesRegex(ValueError, "installed opponent"):
            verify_series(custom_plays, participants_only=True, checkpoint=PACK, policy_key="rookie")
        self.assertEqual(verify_series(custom_plays, participants_only=True, **unused)["completed_games"], 4)

    def test_participants_only_requires_consistent_identity_sources_and_results(self):
        series = report(planned=2, seeds=(716,717), opponents=["rookie","veteran"], checkpoint=PACK,
                        policy_key="regular")
        for digest in (None, 1, "z"*64, "a"*63, "A"*64):
            bad = copy.deepcopy(series)
            bad["series_identity"] = digest
            for fixture in bad["fixtures"]:
                fixture["series_identity"] = digest
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_series(bad, participants_only=True)
        for path, value in [
            (["fixtures", 1, "series_identity"], "a"*64), (["fixtures", 1, "seed"], 718),
            (["policies","rookie","checkpoint_sha256"], None), (["policies","rookie","checkpoint_sha256"], "a"*64),
            (["policies","veteran","model_sha256"], "a"*64), (["fixtures", 0, "games", 0, "decisions"], 0),
            (["standings","veteran","wins"], 101), (["completed_seeds"], 1)
        ]:
            with self.subTest(path=path, value=value):
                bad = copy.deepcopy(series)
                parent = bad
                for k in path[:-1]:
                    parent = parent[k]
                parent[path[-1]] = value
                with self.assertRaises(ValueError):
                    verify_series(bad, participants_only=True)

    def test_participants_only_cli_states_verification_scope(self):
        options = dict(checkpoint=PACK, policy_key="regular")
        data = report(opponents=["rookie","veteran"], **options)
        cmd = [sys.executable, str(ROOT / "demo.py")]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "series.json"
            path.write_text(json.dumps(data))
            strict = subprocess.run([*cmd, "--verify-series", str(path)], capture_output=True, text=True)
            self.assertNotEqual(strict.returncode, 0)
            scoped = subprocess.run([*cmd, "--verify-series", str(path), "--participants-only"],
                                    capture_output=True, text=True)
            self.assertEqual(scoped.returncode, 0, scoped.stderr)
            self.assertIn("full lineup was not verified", scoped.stdout)
            self.assertIn("4 games in 1 of 2", scoped.stdout)
        invalid = subprocess.run([*cmd, "--participants-only", "--play", "rookie"], capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("requires --verify-series", invalid.stderr)

    def test_fixture_request_preflight_checks_source_pack_and_weights(self):
        opts = dict(reference_checkpoint=PACK, reference_key="regular")
        doc = report(**opts)
        args = dict(opponents=doc["opponents"], seed=716, series_identity=doc["series_identity"],
                    policies=doc["policies"])
        with patch("demo.ThreadingHTTPServer.__init__", return_value=None):
            server = Server(("127.0.0.1", 0), **opts)
        self.assertEqual(server.series_fixture(args), doc["fixtures"][0])
        wrong_source = copy.deepcopy(args)
        wrong_source["policies"]["reference"]["checkpoint_sha256"] = "1" * 64
        for bad in (wrong_source, dict(args, series_identity="another"), dict(args, policies=None)):
            with patch("demo.play_fixture", side_effect=AssertionError("began mismatched fixture")), \
                    self.assertRaises(ApiError) as result:
                server.series_fixture(bad)
            self.assertEqual(result.exception.status, 409)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "Optional network inference requires NumPy")
    def test_gym_reference_and_two_network_opponents(self):
        opts = dict(reference_checkpoint=ACTORS, reference_key="516107:trained")
        doc = report(lineup="gym", **opts)
        self.assertEqual(verify_series(doc, **opts)["completed_games"], 4)
        self.assertEqual(doc["policies"]["initial"]["stage"], "initial")
        doc["policies"]["trained"]["replica_seed"] += 1
        with self.assertRaisesRegex(ValueError, "provenance differs for trained"):
            verify_series(doc, **opts)
