"""Reproduce the fixed-board paired checkpoint audit with Python and NumPy."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import demo
from engine import Game
from experiments.external_gym.actor import load_actor
from gym_env import action_observation
from policy import choose
from spectator_policies import sampler

SEEDS = range(4187600000, 4187600256)
REPLICAS = (516101, 516103, 516107)
STAGES = ("initial", "trained")
PACK = ROOT / "experiments/external_gym/results/actors.json"
DIGEST = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"


def paired_estimates(observation, legal, actors):
    helpers = [i for i, a in enumerate(legal) if a["target"] is not None]
    assert helpers and len(helpers) < len(legal) and all(a["kind"] == "recover" for a in legal)
    return {f"{replica}_{stage}": float(actor.probabilities(observation)[helpers].sum())
            for (replica, stage), actor in actors.items()}


def sample_game(seed, reference_side, lineup, actors, counts):
    game = Game("demo", seed, rules_version=5)
    models = [lineup["reference" if seat == reference_side else "veteran"] for seat in (0, 1)]
    rngs = [sampler(model, seed, seat) for seat, model in enumerate(models)]
    first, first_obs = None, None
    sequence = 0
    while not game.done:
        sequence += 1
        side = game.turn
        legal = game.legal_actions()
        action = choose(game, models[side], rngs[side])
        if legal[0]["kind"] == "recover":
            counts["recovery_menus"] += 1
            if len(legal) > 1:
                counts["optional_menus"] += 1
                if first is None:
                    observation = action_observation(game)
                    observation["features"] = np.asarray(observation["features"], dtype=np.float32)
                    first = {"seed": seed, "reference_side": reference_side, "decision": sequence,
                             "acting_side": side, "acting_policy": "reference" if side == reference_side else "veteran",
                             "actual_assisted": int(action["target"] is not None),
                             **paired_estimates(observation, legal, actors)}
                    first_obs = {"actions": legal, "features": observation["features"].tolist(),
                                 "action_mask": observation["action_mask"]}
        game.step(action)
    return first, first_obs


def verify_example(row, inputs, lineup, actors):
    match = demo.Match("veteran", row["seed"], lineup, "demo", row["reference_side"], 5)
    while not match.game.done:
        match.advance(None)
    replay = match.replay()
    sequence = row["decision"]
    checked = demo.replay_observation(replay, sequence)
    for name, value in inputs.items():
        assert checked[name] == value, name
    assert checked["side"] == row["acting_side"]
    actual = replay["decisions"][sequence - 1]["action"]
    assert int(actual["target"] is not None) == row["actual_assisted"]
    paired = paired_estimates(checked, checked["actions"], actors)
    assert all(row[key] == value for key, value in paired.items())
    rows = np.asarray(checked["features"][:len(checked["actions"])])
    different = [name for i, name in enumerate(checked["feature_names"]) if np.ptp(rows[:, i]) > 0]
    return {"seed": row["seed"], "reference_side": row["reference_side"], "decision": sequence,
            "replay_decisions": len(replay["decisions"]), "side": row["acting_side"],
            "actions": checked["actions"], "chosen_by_shipped_policy": actual,
            "feature_columns_differing_between_legal_rows": different, "helper_probabilities": paired,
            "inspected_observation_sha256": hashlib.sha256(
                json.dumps(checked, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}


def summarize(rows):
    if not rows:
        return {"eligible_games": 0, "result": "undefined"}
    individual = {}
    changes = np.zeros((len(SEEDS), 2))
    for replica in REPLICAS:
        means = {stage: float(np.mean([r[f"{replica}_{stage}"] for r in rows])) for stage in STAGES}
        individual[replica] = {**means, "delta": means["trained"] - means["initial"]}
    for row in rows:
        i = row["seed"] - SEEDS.start
        changes[i, 0] += np.mean([row[f"{r}_trained"] - row[f"{r}_initial"] for r in REPLICAS])
        changes[i, 1] += 1
    draws = np.random.default_rng(761105).integers(0, len(SEEDS), size=(5000, len(SEEDS)))
    sums = changes[draws].sum(axis=1)
    assert np.all(sums[:, 1] > 0)
    interval = np.quantile(sums[:, 0] / sums[:, 1], [0.025, 0.975]).tolist()
    return {"eligible_games": len(rows), "eligible_seeds": int((changes[:, 1] > 0).sum()),
            "acting_policies": dict(Counter(r["acting_policy"] for r in rows)), "by_replica": individual,
            **{k: float(np.mean([m[k] for m in individual.values()])) for k in ("initial", "trained", "delta")},
            "delta_cluster_percentile_95": interval}


def main():
    actors = {(r, stage): load_actor(PACK, r, stage, expected_sha256=DIGEST)
              for r in REPLICAS for stage in STAGES}
    lineup, _ = demo.lineup_for(5, "tiers")
    counts = Counter()
    rows = []
    example = None
    for seed in SEEDS:
        for seat in (0, 1):
            row, observation = sample_game(seed, seat, lineup, actors, counts)
            if row is not None:
                rows.append(row)
                if example is None:
                    example = verify_example(row, observation, lineup, actors)
    report = {"games": 2 * len(SEEDS), **counts, "solo_only_menus": counts["recovery_menus"] - counts["optional_menus"],
              **summarize(rows), "verified_example": example, "actors_sha256": DIGEST,
              "protocol_sha256": hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest()}
    (HERE / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    if rows:
        with (HERE / "sample.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
