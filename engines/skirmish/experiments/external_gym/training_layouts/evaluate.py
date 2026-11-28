"""Evaluate both frozen arms on the demo and fresh Workshop boards, then verify the first fixture."""

from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from fit import ARMS, PAIRS, PROTOCOL_SHA, arguments, digest, init_seed, pool, read, save
import numpy as np

DEMO_FIRST = 3628400000
WORKSHOP_FIRST = 3628500000
OPPONENT = "scale_75"
VETERAN_SHA = "dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28"


def verify_freeze(out):
    from experiments.external_gym import parameter_digest
    from demo import lineup_for
    from spectator_policies import model_provenance
    model = lineup_for(5, "scales")[0][OPPONENT]
    assert model_provenance(model)["model_sha256"] == VETERAN_SHA
    freeze = read(out / "freeze.json")
    assert freeze["protocol_sha256"] == PROTOCOL_SHA
    for name, expected in freeze["files"].items():
        assert digest(out / name) == expected
    geometry = read(out / "geometry.json")
    training = read(out / "training.json")
    geometry_keys = list(geometry["signatures"].values())
    assert all(len({k[view] for k in geometry_keys}) == 65 for view in ("policy", "geometry"))
    assert len(geometry["training"]) == len(training) == PAIRS
    packs = {arm: read(out / f"{arm}.json")["actors"] for arm in ARMS}
    expected_seeds = {str(init_seed(i)) for i in range(PAIRS)}
    assert all(set(pack) == expected_seeds for pack in packs.values())
    for i, (bank, pair) in enumerate(zip(geometry["training"], training)):
        assert pair["one"]["initial_sha256"] == pair["four"]["initial_sha256"]
        assert len({geometry["signatures"][str(m)]["typed_movement"] for m in bank}) == 4
        for arm in ARMS:
            expected_boards = bank[:1] if arm == "one" else bank
            expected = {str(m): {f"{s}/{op}": 3072 // len(expected_boards) // 4
                                 for s in (0, 1) for op in ("rookie", "reference")} for m in expected_boards}
            assert pair[arm]["exposure"] == expected and len(pair[arm]["trace"]) == 48
            assert pair[arm]["trained_sha256"] == parameter_digest(packs[arm][str(init_seed(i))]["trained"])
    return packs, geometry["workshop"]


def test_pair(job):
    from experiments.external_gym.actor import MaskedActor
    from experiments.external_gym import run as trainer
    i, final, holdout = job
    # The released episode implementation handles both arena families identically.
    # Its default environment factory formats integer IDs as Workshop boards.
    for seat in (0, 1):
        key = ("demo", seat, OPPONENT)
        if key not in trainer.ENVS:
            trainer.ENVS[key] = trainer.gym.make(trainer.ENV_ID, rules_version=5, arena="demo", side=seat, opponent=OPPONENT)
    ledger = []
    for arm in ARMS:
        actor = MaskedActor(final[arm])
        for family, layouts, count, first in (("demo", ["demo"], 128, DEMO_FIRST),
                                              ("workshop", holdout, 8, WORKSHOP_FIRST)):
            codes = []
            counters = Counter()
            for j, layout in enumerate(layouts):
                for seed in range(first + count*j, first + count*(j+1)):
                    for seat in (0, 1):
                        reward, events = trainer.episode(actor, layout, seed, seat, OPPONENT)
                        codes.append({-1: "l", 0: "d", 1: "w"}[reward])
                        counters.update(events)
            ledger.append(dict(pair=i, arm=arm, family=family, codes="".join(codes), counters=dict(counters)))
    return ledger


def outcomes(values):
    return dict(wins=int((values == 1).sum()), draws=int((values == 0.5).sum()), losses=int((values == 0).sum()),
                score_percent=float(100 * values.mean()))


def bootstrap(family, delta):
    # delta is training pair by seed for demo, or training pair by map by seed
    # for Workshop. Every cell is already paired across arms and both seats.
    rng = np.random.default_rng(162810201 if family == "demo" else 162810202)
    estimates = []
    for _ in range(20000):
        pairs = rng.integers(PAIRS, size=PAIRS)
        if family == "demo":
            seeds = rng.integers(128, size=128)
            sample = delta[pairs[:, None], seeds[None, :]]
        else:
            maps = rng.integers(16, size=16)
            seeds = rng.integers(8, size=(16, 8))
            sample = delta[pairs[:, None, None], maps[None, :, None], seeds[None, :, :]]
        estimates.append(sample.mean())
    return np.quantile(estimates, (0.025, 0.975), method="linear").tolist()


def describe(family, ledger):
    lookup = {(row["arm"], row["pair"]): row["codes"] for row in ledger if row["family"] == family}
    shape = (128, 2) if family == "demo" else (16, 8, 2)
    score = np.array([[np.array([{"w": 1, "d": 0.5, "l": 0}[code] for code in lookup[arm, i]]).reshape(shape)
                       for i in range(PAIRS)] for arm in ARMS])
    delta = (score[1] - score[0]).mean(axis=-1) * 100
    interval = bootstrap(family, delta)
    result = dict(overall={arm: outcomes(values) for arm, values in zip(ARMS, score)},
                  by_seat={arm: {str(s): outcomes(values[..., s]) for s in (0, 1)} for arm, values in zip(ARMS, score)},
                  paired_delta_pp=float(delta.mean()), interval_pp=interval,
                  outright_win_delta_pp=float(100 * ((score[1] == 1).mean() - (score[0] == 1).mean())),
                  per_pair_delta_pp=delta.reshape(PAIRS, -1).mean(axis=1).tolist())
    if family == "workshop":
        result["per_map_delta_pp"] = delta.mean(axis=(0, 2)).tolist()
    else:
        lo, hi = interval
        if lo > 3:
            result["recommendation"] = "four_for_score"
        elif hi < -3:
            result["recommendation"] = "one_for_score"
        elif lo > -3 and hi < 3:
            result["recommendation"] = "one_for_simplicity"
        else:
            result["recommendation"] = "unsettled_retain_current_recipe"
    return result


def verify_examples(source, out, ledger):
    data = {}
    with TemporaryDirectory() as directory:
        for arm in ARMS:
            path = Path(directory) / f"{arm}.json"
            model = out / f"{arm}.json"
            base = [sys.executable, "demo.py"]
            opts = ["--lineup", "scales", "--reference-checkpoint", str(model), "--reference-key",
                    f"{init_seed(0)}:trained", "--play", OPPONENT, "--seed", str(DEMO_FIRST),
                    "--reference-side", "0", "--output", str(path)]
            subprocess.run(base + opts, cwd=source, check=True, capture_output=True)
            verified = subprocess.run(base + ["--verify", str(path)], cwd=source, check=True,
                                      text=True, capture_output=True).stdout.strip()
            replay = read(path)
            final = replay["decisions"][-1]["state"]
            recorded = next(row["codes"][0] for row in ledger
                            if row["pair"] == 0 and row["arm"] == arm and row["family"] == "demo")
            assert final["done"] and {None: "d", 0: "w", 1: "l"}[final["winner"]] == recorded
            assert replay["models"][0]["checkpoint_sha256"] == digest(model)
            assert replay["models"][0]["parameters_sha256"] == read(out / "training.json")[0][arm]["trained_sha256"]
            from spectator_policies import model_provenance
            assert model_provenance(replay["models"][1]["weights"])["model_sha256"] == VETERAN_SHA
            data[arm] = dict(viewer_verified=verified, replay_sha256=digest(path), outcome=recorded,
                             decision_count=len(replay["decisions"]), first_event=replay["decisions"][0]["event"]["text"])
    return data


def main():
    a = arguments(__doc__)
    if any((a.output / name).exists() for name in ("evaluation.json", "summary.json", "viewer.json")):
        raise ValueError("Evaluation files already exist in this output directory")
    packs, holdout = verify_freeze(a.output)
    jobs = [(i, {arm: packs[arm][str(init_seed(i))]["trained"] for arm in ARMS}, holdout) for i in range(PAIRS)]
    with pool(a.workers) as workers:
        ledger = [row for batch in workers.map(test_pair, jobs) for row in batch]
    assert len(ledger) == 48 and all(len(row["codes"]) == 256 for row in ledger)
    save(a.output / "evaluation.json", ledger)
    results = {family: describe(family, ledger) for family in ("demo", "workshop")}
    save(a.output / "summary.json", results)
    save(a.output / "viewer.json", verify_examples(a.source, a.output, ledger))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
