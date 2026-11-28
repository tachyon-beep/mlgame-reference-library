"""Compile the registered arena banks, then train and freeze twelve paired Gym teams."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
from itertools import product
import json
import multiprocessing
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ("one", "four")
PAIRS = 12
OPPONENTS = ("rookie", "reference")
PROTOCOL_SHA = "1ecf5f2c16cf71db8dde88f68c6a8215e969a3dfdd1020eec83034406c1649f9"
SOURCE = {
    "engine.py": "0a065d0d22d839d8c03f9fff643a438099ba1ec2cd05f3b127de9671053a842b",
    "gym_env.py": "e269a0bf11adbc2ee883f5dd015df5c4762368de0af7889a0f20999c429b69c1",
    "gymnasium_env.py": "ce21bb3da8f3fd9ea1d5d75e4817b5b6145e928cd57ced11421b452f2ec8d171",
    "policy.py": "5f449ced8ed72ffc7980af0ca3ea26cc4068d760058dcc5a9f0074224faac181",
    "experiments/external_gym/actor.py": "190966ff0e1bc1afd5ec142273c73b48c38e8cab1a44f24c61ea73322aba1e34",
    "experiments/external_gym/run.py": "3a77cc80b9e8c7e98d320c4f3427f85b2b2b901238a3ac2a5f2690acb16dc5f7",
    "experiments/layout_identity/audit.py": "0e8c20c1e2da89e0970224133a53b8a79c10bba0e697eb8b621d5ca735036c55",
    "artifacts/v5/policies.json": "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af",
    "experiments/policy_scale_v5/results/policies.json": "77755cc94feea36dcdcdcb4f6fe326f87ca18cf93d4f49445aee9a255b9f9c9e",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def read(path):
    return json.loads(path.read_bytes())


def arguments(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--source", required=True, type=Path, help="Clean source tree exported at 17b51ca")
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--workers", type=int, choices=(1, 2), default=2)
    a = p.parse_args()
    a.source = a.source.resolve()
    a.output = a.output.resolve()
    if digest(HERE / "protocol.rst") != PROTOCOL_SHA:
        p.error("The registered protocol differs")
    for rel, expected in SOURCE.items():
        if digest(a.source / rel) != expected:
            p.error(f"Frozen source file differs: {rel}")
    sys.path.insert(0, str(a.source))
    return a


def pool(workers):
    return ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn"))


def board_keys(name):
    from engine import Game
    from experiments.layout_identity.audit import exact_key, graph
    board = Game(name, seed=0, rules_version=5).map
    return {view: exact_key(graph(board, view)) for view in ("geometry", "policy", "typed_movement")}


def signature(key):
    raw = json.dumps(key, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def preflight():
    demo = board_keys("demo")
    seen = {v: {demo[v]} for v in ("geometry", "policy")}
    retained = {"demo": {view: signature(key) for view, key in demo.items()}}
    banks = []
    rejected = []

    def bank(first, n, require_routes):
        selected = []
        routes = set()
        for candidate in range(first, first + 100):
            keys = board_keys(f"workshop-v1-{candidate}")
            duplicate = [view for view in seen if keys[view] in seen[view]]
            if require_routes and keys["typed_movement"] in routes:
                duplicate.append("typed_movement_within_bank")
            if duplicate:
                rejected.append(dict(layout=candidate, duplicate=duplicate))
                continue
            for view in seen:
                seen[view].add(keys[view])
            routes.add(keys["typed_movement"])
            retained[str(candidate)] = {v: signature(k) for v, k in keys.items()}
            selected.append(candidate)
            if len(selected) == n:
                return selected
        raise ValueError(f"Registered bank starting at {first} could not supply {n} distinct layouts")

    for i in range(PAIRS):
        banks.append(bank(27781000 + 100 * i, 4, True))
    holdout = bank(27881000, 16, False)
    train_routes = {retained[str(layout)]["typed_movement"] for b in banks for layout in b}
    holdout_routes = [retained[str(layout)]["typed_movement"] for layout in holdout]
    return dict(training=banks, workshop=holdout, signatures=retained, rejected=rejected,
                distinct_training_routes=len(train_routes), distinct_holdout_routes=len(set(holdout_routes)),
                holdouts_sharing_any_training_route=sum(route in train_routes for route in holdout_routes))


def init_seed(pair):
    return 162810001 + 2 * pair


def train_pair(job):
    from experiments.external_gym import parameter_digest
    from experiments.external_gym.run import Learner, batch_gradient
    i, bank = job
    learners = {arm: Learner(init_seed(i)) for arm in ARMS}
    assert learners["one"].initial == learners["four"].initial
    rng = np.random.default_rng(162810101 + i)
    metrics = {arm: Counter() for arm in ARMS}
    exposures = {arm: Counter() for arm in ARMS}
    for update in range(1, 49):
        slots = list(product(range(4), (0, 1), OPPONENTS, range(4)))
        rng.shuffle(slots)
        for arm, learner in learners.items():
            gradients, rewards = [], []
            for start in range(0, 64, 8):
                assignments = []
                for j, (layout_slot, side, opponent, _repeat) in enumerate(slots[start:start + 8]):
                    layout = bank[0 if arm == "one" else layout_slot]
                    seed = 3628100000 + 10000 * i + 64 * (update - 1) + start + j
                    assignments.append((layout, seed, side, opponent, learner.baseline.get((opponent, side), 0.0)))
                    exposures[arm][layout, side, opponent] += 1
                gradient, outcomes, counts = batch_gradient((learner.actor.params, assignments))
                assert [(a[3], a[2]) for a in assignments] == [(op, s) for op, s, _ in outcomes]
                gradients.append(gradient)
                rewards.extend(outcomes)
                metrics[arm].update(counts)
            learner.update(update, gradients, rewards)
    result = {}
    for arm, learner in learners.items():
        expected_layouts = bank[:1] if arm == "one" else bank
        exposure = {str(layout): {f"{side}/{op}": exposures[arm][layout, side, op]
                                  for side in (0, 1) for op in OPPONENTS} for layout in expected_layouts}
        assert len(exposures[arm]) == 4 * len(expected_layouts)
        assert set(exposures[arm].values()) == {3072 // (4 * len(expected_layouts))}
        assert metrics[arm]["complete_games"] == 3072
        result[arm] = dict(parameters=learner.actor.export(), counters=dict(metrics[arm]), exposure=exposure,
                           initial_sha256=parameter_digest(learner.initial), trace=learner.trace)
    return result


def main():
    a = arguments(__doc__)
    a.output.mkdir(parents=True, exist_ok=True)
    if any(a.output.iterdir()):
        raise ValueError("Fit requires an empty output directory")
    arena = preflight()
    save(a.output / "geometry.json", arena)
    print("Froze 48 training and 16 held-out boards", flush=True)
    packs = {arm: dict(format=1, rules_version=5, input_features=32, hidden_units=16,
                       registered_environment="gymnasium_env:Underhive/StandOff-v0", actors={}) for arm in ARMS}
    training = []
    from experiments.external_gym import parameter_digest
    with pool(a.workers) as workers:
        for i, pair in enumerate(workers.map(train_pair, enumerate(arena["training"]))):
            for arm in ARMS:
                entry = pair[arm]
                parameters = entry.pop("parameters")
                entry["trained_sha256"] = parameter_digest(parameters)
                packs[arm]["actors"][str(init_seed(i))] = {"trained": parameters}
            training.append(pair)
            print(f"Trained pair {i + 1}/{PAIRS}", flush=True)
    for arm, pack in packs.items():
        save(a.output / f"{arm}.json", pack)
    save(a.output / "training.json", training)
    freeze = dict(protocol_sha256=PROTOCOL_SHA, source_hashes=SOURCE,
                  files={n: digest(a.output / n) for n in ("geometry.json", "training.json", "one.json", "four.json")})
    save(a.output / "freeze.json", freeze)
    print(json.dumps(freeze["files"]))


if __name__ == "__main__":
    main()
