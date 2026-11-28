"""Check each retained endpoint selection and the paired outcome and entropy intervals."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import random
import sys

import numpy as np


def audit(out):
    s=json.loads((out/"summary.json").read_bytes())
    with gzip.open(out/"fixtures.csv.gz","rt",newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==4096
    draw_rng=random.Random(978265001)
    blocks=np.zeros((2048,4))
    for i,row in enumerate(rows):
        draw=draw_rng.randrange(397)
        assert int(row["draw"])==draw and row["B_policy"]==("scale_100" if draw<214 else "scale_0")
        assert row["A_policy"]=="Calibrated" and (int(row["seed"]),int(row["reference_side"]))==(978260000+i//2,i%2)
        b=int(row["B_outcome"]=="W")
        a=int(row["A_outcome"]=="W")
        blocks[i//2,0]+=b
        blocks[i//2,1]+=b-a
        if row["opening_decision"]:
            x,y=map(float,(row["A_entropy"],row["B_entropy"]))
            assert 0<=x<=1+1e-14 and 0<=y<=1+1e-14
            if draw>=214:
                assert abs(y-1)<1e-14
            blocks[i//2,2]+=y-x
            blocks[i//2,3]+=1
    for arm in ("A","B"):
        counts=Counter(r[arm+"_outcome"] for r in rows)
        assert [counts[k] for k in "WDL"]==[s["arms"][arm][k] for k in ("wins","draws","losses")]
    rng=np.random.default_rng(978266144)
    sums=np.empty((20000,4))
    for n in range(len(sums)):
        multiplicities=np.bincount(rng.integers(2048,size=2048),minlength=2048)
        sums[n]=multiplicities@blocks
    for data,ci in ((sums[:,0]/4096,s["B_interval"]), (sums[:,1]/4096,s["secondary_B_minus_A"]["interval"]),
                    (sums[:,2]/sums[:,3],s["descriptive_entropy"]["interval"])):
        assert np.allclose(np.quantile(data,[.025,.975]),ci,rtol=0,atol=1e-13)
    print("Verified all lottery assignments, true identities, W/D/L counts and three paired intervals.")


if __name__=="__main__":
    audit(Path(sys.argv[1]))
