"""Independently recount the fixture ledger and reconstruct its crossed bootstrap intervals."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np


def read(path):
    return json.loads(path.read_bytes())


def verified_counts(codes, stored):
    counted = Counter(codes)
    assert (counted["w"], counted["d"], counted["l"]) == (stored["wins"], stored["draws"], stored["losses"])
    assert np.isclose((counted["w"] + counted["d"]/2) * 100 / len(codes), stored["score_percent"])


def verify(out):
    freeze = read(out / "freeze.json")
    for name, expected in freeze["files"].items():
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == expected
    training = read(out / "training.json")
    geometry = read(out / "geometry.json")
    seen = {view: {entry[view] for entry in geometry["signatures"].values()} for view in ("geometry", "policy")}
    assert all(len(signatures) == 65 for signatures in seen.values())
    for arm in ("one", "four"):
        actors = read(out / f"{arm}.json")["actors"]
        for i, pair in enumerate(training):
            entry = pair[arm]
            init_seed = str(162810001 + 2*i)
            raw = json.dumps(actors[init_seed]["trained"], allow_nan=False, separators=(",", ":")).encode()
            assert hashlib.sha256(raw).hexdigest() == entry["trained_sha256"]
            assert pair["one"]["initial_sha256"] == pair["four"]["initial_sha256"]
            boards = geometry["training"][i][:1 if arm == "one" else 4]
            assert set(entry["exposure"]) == set(map(str, boards))
            assert set(v for group in entry["exposure"].values() for v in group.values()) == {768 // len(boards)}
            assert entry["counters"]["complete_games"] == 3072
    summary = read(out / "summary.json")
    rows = read(out / "evaluation.json")
    ledger = {(r["family"], r["arm"], r["pair"]): r["codes"] for r in rows}
    assert len(rows) == len(ledger) == 48
    assert all(len(r["codes"]) == r["counters"]["complete_games"] == 256 and set(r["codes"]) <= set("wdl") for r in rows)
    for family, rng_seed in (("demo", 162810201), ("workshop", 162810202)):
        result = summary[family]
        for arm in ("one", "four"):
            codes = "".join(ledger[family, arm, pair] for pair in range(12))
            verified_counts(codes, result["overall"][arm])
            for seat in (0, 1):
                verified_counts(codes[seat::2], result["by_seat"][arm][str(seat)])
        # Signed half-point scores per pair and matched seed, combining both seats.
        diff = np.zeros((12, 128), dtype=int)
        for pair in range(12):
            one, four = (ledger[family, arm, pair] for arm in ("one", "four"))
            halfpoints = {"w": 2, "d": 1, "l": 0}
            for game, (a, b) in enumerate(zip(one, four)):
                diff[pair, game // 2] += halfpoints[b] - halfpoints[a]
        np.testing.assert_allclose(result["paired_delta_pp"], 25 * diff.mean(), rtol=0, atol=1e-12)
        np.testing.assert_array_equal(result["per_pair_delta_pp"], 25 * diff.mean(axis=1))
        rng = np.random.default_rng(rng_seed)
        draws = []
        for _ in range(20000):
            pair_multiplicity = np.bincount(rng.integers(12, size=12), minlength=12)
            diffs = pair_multiplicity @ diff
            if family == "demo":
                seed_counts = np.bincount(rng.integers(128, size=128), minlength=128)
            else:
                map_ids = rng.integers(16, size=16)
                within_map = rng.integers(8, size=(16, 8))
                cells = 8 * map_ids[:, None] + within_map
                seed_counts = np.bincount(cells.ravel(), minlength=128)
            draws.append(25 * (seed_counts @ diffs) / (12 * 128))
        np.testing.assert_allclose(np.percentile(draws, [2.5, 97.5]), result["interval_pp"], rtol=0, atol=1e-12)
    print("Verified 24 frozen parameter digests, training exposures, both seats, 12,288 outcomes and both intervals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    verify(parser.parse_args().results)
