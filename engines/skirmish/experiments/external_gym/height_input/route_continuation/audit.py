"""Reconstruct score differences from integer half-points in the compressed ledger."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

import numpy as np


def audit(path):
    with gzip.open(path/"paired.csv.gz","rt",newline="") as stream:
        rows=list(csv.DictReader(stream))
    assert [int(r["continuation_id"]) for r in rows] == list(range(967150000,967154096))
    summary=json.loads((path/"summary.json").read_bytes())
    checks=json.loads((path/"checks.json").read_bytes())
    expected_models={"reference":"4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3",
                     "scale_0":"3cde888313ada27104fd8f84df2c43b5e20476dc4ca9e1402d93a4f75b13e6e4"}
    assert {k:v["model_sha256"] for k,v in checks["model_provenance"].items()} == expected_models
    assert checks["ordinary_fixture"]["outcome"] == dict(outcome="D", decisions=89, rounds=18, reason="round_limit")
    assert checks["prefix"] == ["A2 takes aim.", "A2 holds position.", "B1 moves to East stairwell via walk."]
    counts=Counter((r["stairs_outcome"],r["barricade_outcome"]) for r in rows)
    half={"W":2,"D":1,"L":0}
    total=sum((half[a]-half[b])*n for (a,b),n in counts.items())
    assert total/(2*len(rows)) == summary["stairs_minus_barricade"]
    for arm,axis in (("stairs",0),("barricade",1)):
        for outcome,key in (("W","wins"),("D","draws"),("L","losses")):
            assert summary["arms"][arm][key] == sum(v for k,v in counts.items() if k[axis]==outcome)
    for a in half:
        for b in half:
            assert counts[a,b] == summary["stairs_rows_barricade_columns"][a][b]
    points=np.array([half[r["stairs_outcome"]]-half[r["barricade_outcome"]] for r in rows],dtype=np.int8)
    rng=np.random.default_rng(967158192)
    totals=np.empty(20000,dtype=np.int32)
    for i in range(len(totals)):
        copies=np.bincount(rng.integers(len(points),size=len(points)),minlength=len(points))
        totals[i]=copies @ points
    assert np.allclose(np.quantile(totals,[.025,.975])/(2*len(rows)),summary["paired_interval"],rtol=0,atol=1e-14)
    print(f"Reconciled all {len(rows)} pairs, both arm scores, all nine outcome cells and the complete interval.")


if __name__=="__main__":
    audit(Path(sys.argv[1]))
