"""Recount paired outcomes, next-menu observations and the registered score interval."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np


def audit(folder):
    checks = json.loads((folder / "checks.json").read_bytes())
    summary = json.loads((folder / "summary.json").read_bytes())
    raw = gzip.decompress((folder / "pairs.csv.gz").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == summary["ledger_sha256"]
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert [int(r["block"]) for r in rows] == list(range(3639100000, 3639104096))
    assert summary["blocks"] == len(rows)
    table = Counter((r["stairwell_outcome"], r["quay_outcome"]) for r in rows)
    for a in "WDL":
        for b in "WDL":
            assert table[a, b] == summary["stairwell_rows_quay_columns"][a][b]
    for arm in ("stairwell", "quay"):
        outcomes = Counter(row[arm+"_outcome"] for row in rows)
        assert set(outcomes) <= set("WDL")
        expected = summary["outcomes"][arm]
        assert (outcomes["W"], outcomes["D"], outcomes["L"]) == (expected["wins"], expected["draws"], expected["losses"])
        assert 50*(2*outcomes["W"] + outcomes["D"])/len(rows) == expected["score_percent"]
        menus = Counter((r[arm+"_next_west"], r[arm+"_eligible_fighters"], r[arm+"_elevation_move_legal"]) for r in rows)
        assert menus == {(str(m["next_decision"]), m["eligible_fighters"], str(m["elevation_move_legal"])): m["count"]
                         for m in summary["next_west_menu"][arm]}
        for row in rows[:2]:
            verified = checks["alternative_traces"][row["block"]][arm]
            assert row[arm+"_outcome"] == verified["outcome"] and int(row[arm+"_decisions"]) == verified["decisions"]

    # Each pair is one block. Use integer half-points and count resampling
    # multiplicities rather than averaging floating-point scores in batches.
    half = {"W": 2, "D": 1, "L": 0}
    delta = np.array([half[r["stairwell_outcome"]] - half[r["quay_outcome"]] for r in rows])
    assert delta.mean() * 50 == summary["stairwell_minus_quay_pp"]
    rng = np.random.default_rng(3639108192)
    bootstrap = []
    for _ in range(20000):
        mix = np.bincount(rng.integers(len(rows), size=len(rows)), minlength=len(rows))
        bootstrap.append(50 * (mix @ delta) / len(rows))
    np.testing.assert_allclose(np.percentile(bootstrap, [2.5, 97.5]), summary["paired_interval_pp"], atol=1e-12, rtol=0)
    print("Verified 4,096 matched pairs, both marginals, next menus, paired outcome table and interval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    audit(parser.parse_args().results)
