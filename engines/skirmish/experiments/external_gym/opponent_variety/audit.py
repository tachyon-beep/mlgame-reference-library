"""Independently check the frozen packs, all coded outcomes and the registered interval."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np


def read(path):
    return json.loads(path.read_bytes())


def audit(out):
    report = read(out / "summary.json")
    hashes = {}
    for arm in ("fixed", "varied"):
        pack = out / f"{arm}.json"
        assert hashlib.sha256(pack.read_bytes()).hexdigest() == report["checkpoint_sha256"][arm]
        actors = read(pack)["actors"]
        assert set(actors) == {str(149930001 + 2*i) for i in range(12)}
        hashes[arm] = {}
        for seed, model in actors.items():
            encoded = json.dumps(model["trained"], separators=(",", ":"), allow_nan=False).encode()
            hashes[arm][seed] = hashlib.sha256(encoded).hexdigest()
    assert len({v for arm in hashes.values() for v in arm.values()}) == 24

    training = read(out / "training.json")
    assert len({(r["pair"], r["arm"]) for r in training}) == 24
    assert all(r["counts"]["complete_games"] == 1536 for r in training)
    rows = read(out / "evaluation.json")["rows"]
    assert len(rows) == len({(r["arm"],r["pair"],r["opponent"]) for r in rows}) == 48
    assert all(r["counts"]["complete_games"] == len(r["outcomes"]) == 256 for r in rows)
    assert all(r["counts"]["invalid_actions"] == r["counts"]["external_truncations"] == 0 for r in [*training,*rows])

    # Each pair/layout/seed cell has four games per arm (both seats and opponents).
    # Sum signed half-points in integers before converting to the mean score contrast.
    signed = np.zeros((12,16,8), dtype=np.int16)
    for row in rows:
        sign = 1 if row["arm"] == "varied" else -1
        for n, outcome in enumerate(row["outcomes"]):
            layout, within = divmod(n,16)
            signed[row["pair"],layout,within//2] += sign * {"w":2,"d":1,"l":0}[outcome]
    assert np.isclose(signed.mean()/8, report["gain"], rtol=0, atol=1e-15)
    rng = np.random.default_rng(956041024)
    distribution = []
    for _ in range(20000):
        pair_counts = np.bincount(rng.integers(12,size=12), minlength=12)
        layouts = rng.integers(16,size=16)
        seed_slots = rng.integers(8,size=(16,8))
        collapsed = (pair_counts @ signed.reshape(12,-1)).reshape(16,8)
        distribution.append(collapsed[layouts[:,None],seed_slots].sum()/(12*16*8*8))
    assert np.allclose(np.quantile(distribution,[.025,.975]), report["interval"], rtol=0, atol=1e-15)
    for arm in hashes:
        for opp, reported in report["wdl"][arm].items():
            counts = Counter("".join(row["outcomes"] for row in rows if row["arm"] == arm and row["opponent"] == opp))
            assert [counts[k] for k in "wdl"] == [reported[k] for k in ("wins","draws","losses")]
    for arm, example in read(out/"fixtures.json").items():
        assert example["actor_sha256"] == hashes[arm]["149930001"]

    return {"training_games":sum(r["counts"]["complete_games"] for r in training),
            "evaluation_games":sum(r["counts"]["complete_games"] for r in rows),
            "training_learner_decisions":{arm:sum(r["counts"]["learner_decisions"] for r in training if r["arm"]==arm)
                                          for arm in hashes},
            "evaluation_learner_decisions":{arm:sum(r["counts"]["learner_decisions"] for r in rows if r["arm"]==arm)
                                            for arm in hashes},
            "invalid_actions":0,"external_truncations":0,"actor_parameter_sha256":hashes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    out = parser.parse_args().results
    print(json.dumps(audit(out), indent=2))
