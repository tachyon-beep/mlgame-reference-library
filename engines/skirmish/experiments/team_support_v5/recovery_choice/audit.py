"""Recheck first eligible decision per sampled game from viewer histories and exported observations."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import sys

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from demo import Match, lineup_for, replay_observation
from experiments.external_gym.actor import load_actor


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def audit(folder):
    games = read_csv(folder / "games.csv")
    cases = read_csv(folder / "cases.csv")
    report = json.loads((folder / "summary.json").read_bytes())
    seeds = range(3568180000, 3568181024)
    case_keys = [(int(r["seed"]), int(r["reference_side"])) for r in cases]
    assert [(int(g["seed"]), int(g["reference_side"])) for g in games] == [
        (seed, side) for seed in seeds for side in (0, 1)]
    assert case_keys == [(int(g["seed"]), int(g["reference_side"])) for g in games if int(g["eligible_menus"])]
    assert report["eligible_games"] == len(case_keys) and report["eligible_seeds"] == len({seed for seed, _ in case_keys})
    for key in ("decisions", "recovery_starts", "two_die_menus", "eligible_menus"):
        assert report[key] == sum(int(g[key]) for g in games)
    pack = ROOT / "experiments/external_gym/results/actors.json"
    actors = {stage: load_actor(pack, 516101, stage, expected_sha256=report["actor_pack_sha256"])
              for stage in ("initial", "trained")}
    models, _ = lineup_for(5, "scales")
    differences = {}
    received = Counter()
    for (seed, seat), row in zip(case_keys, cases):
        match = Match("scale_75", seed, models, reference_side=seat, rules_version=5)
        while not match.game.done:
            match.advance(None)
        replay = match.replay()
        for index, d in enumerate(replay["decisions"]):
            if d["action"]["kind"] != "choose_injury":
                continue
            injury = d["event"]["injuries"][0]
            survival = [(3 <= die <= 5) or (die <= 2 and injury["toughness_before"] > 1) for die in injury["rolls"]]
            if sum(survival) != 1:
                continue
            slot = survival.index(True)
            assert (index + 1, slot) == (int(row["decision"]), int(row["surviving_slot"]))
            assert int(row["sampled_slot"]) == injury["chosen"] and int(row["fighter"]) == injury["fighter"]
            assert injury["rolls"] == [int(row["die_0"]), int(row["die_1"])]
            obs = replay_observation(replay, index + 1)
            probs = {stage: float(actor.probabilities(obs)[slot]) for stage, actor in actors.items()}
            for stage, prob in probs.items():
                assert prob == float(row[stage])
                received[stage] += prob
            differences.setdefault(seed, []).append(100 * (probs["trained"] - probs["initial"]))
            break
        else:
            raise AssertionError(f"No verified eligible menu in recorded game {seed}, seat {seat}")

    if not cases:
        assert report["paired_change_pp"] is None
        return
    for stage in actors:
        assert abs(received[stage] / len(cases) - report["mean_probability"][stage]) < 1e-13
    totals = np.array([sum(differences.get(seed, ())) for seed in seeds])
    observations = np.array([len(differences.get(seed, ())) for seed in seeds])
    rng = np.random.default_rng(3568182024)
    draws = []
    for _ in range(10000):
        weights = np.bincount(rng.integers(len(seeds), size=len(seeds)), minlength=len(seeds))
        n = weights @ observations
        if n:
            draws.append(weights @ totals / n)
    assert report["empty_resamples"] == 10000 - len(draws)
    np.testing.assert_allclose(np.percentile(draws, [2.5, 97.5]), report["interval_pp"], rtol=0, atol=1e-12)
    print(f"Verified {len(cases)} first choices via full spectator replays, both actors' exported-observation "
          "probabilities, the complete game ledger and the paired interval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    audit(parser.parse_args().results)
