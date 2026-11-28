"""Sample naturally occurring recovery choices, score paired checkpoints, and verify the first example."""

import argparse
from collections import Counter
from copy import deepcopy
import csv
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlencode
import sys

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from demo import Match, lineup_for, replay_observation, verify_replay
from engine import Game
from experiments.external_gym.actor import load_actor
from spectator_policies import local_checkpoint, model_provenance, sampler, select

PACK = ROOT / "experiments/external_gym/results/actors.json"
PACK_SHA = "80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef"
PROTOCOL_SHA = "75644340e7c7a6cb65ae13e80f71ee0c197aa7d4cc9cf6fc90ed4ad7b80013c8"
HASHES = {
    "reference": "0a665b8e27de626409afaae1614ad1076aa0ee24b844354131842dcb820c7ae6",
    "scale_75": "dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28",
    "initial": "b45f381a2393ef62e8c3c35b2bd6ab99fbe585c3ef9afbe4ce9ed1fbdef45453",
    "trained": "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3",
}
SEEDS = range(3568180000, 3568181024)
STAGES = ("initial", "trained")
CASE_FIELDS = ("seed", "reference_side", "decision", "acting_side", "fighter", "toughness", "die_0", "die_1",
               "surviving_slot", "surviving_status", "sampled_slot", "initial", "trained")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def write_csv(path, fields, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def branches(game, legal):
    patient = game.recovery["fighter"]
    toughness = game.fighters[patient]["toughness"]
    rolls = game.recovery["rolls"]
    assert len(legal) == len(rolls) == 2
    assert [(a["kind"], a["fighter"], a["target"]) for a in legal] == [
        ("choose_injury", patient, 0), ("choose_injury", patient, 1)
    ]
    result = []
    for roll, action in zip(rolls, legal):
        if 3 <= roll <= 5:
            predicted = "seriously_injured"
        elif roll <= 2 and toughness > 1:
            predicted = "pinned"
        else:
            predicted = "removed"
        alternate = deepcopy(game)
        event = alternate.step(action)
        fighter = alternate.fighters[patient]
        resolved = event["injuries"][0]
        assert resolved["chosen"] == action["target"] and resolved["fighter"] == patient
        assert resolved["removed"] == (not fighter["alive"]) == (predicted == "removed")
        if fighter["alive"]:
            assert fighter["seriously_injured"] == (predicted == "seriously_injured")
            assert fighter["pinned"] == (predicted == "pinned")
        result.append(dict(slot=action["target"], die=roll, status=predicted, toughness=fighter["toughness"]))
    return result


def play(seed, seat, lineup, actors):
    game = Game("demo", seed, rules_version=5)
    players = [lineup["reference" if side == seat else "scale_75"] for side in (0, 1)]
    rngs = [sampler(model, seed, side) for side, model in enumerate(players)]
    counts = dict(seed=seed, reference_side=seat, decisions=0, recovery_starts=0, two_die_menus=0, eligible_menus=0)
    case = None
    while not game.done:
        counts["decisions"] += 1
        side = game.turn
        legal = game.legal_actions()
        action, _ = select(game, players[side], rngs[side])
        if legal[0]["kind"] == "recover":
            counts["recovery_starts"] += 1
        if legal[0]["kind"] == "choose_injury":
            counts["two_die_menus"] += 1
            resolved = branches(game, legal)
            surviving = [r for r in resolved if r["status"] != "removed"]
            if len(surviving) == 1:
                counts["eligible_menus"] += 1
                if case is None:
                    survivor = surviving[0]
                    slot = survivor["slot"]
                    patient = legal[slot]["fighter"]
                    case = dict(seed=seed, reference_side=seat, decision=counts["decisions"],
                                acting_side=side, fighter=patient, toughness=game.fighters[patient]["toughness"],
                                die_0=resolved[0]["die"], die_1=resolved[1]["die"], surviving_slot=slot,
                                surviving_status=survivor["status"], sampled_slot=action["target"])
                    for stage, actor in actors.items():
                        choices = actor.distribution(game)
                        assert [r["action"] for r in choices] == legal
                        case[stage] = choices[slot]["probability"]
        game.step(action)
    return counts, case


def verify_example(case, lineup):
    seat, seed, decision = (case[k] for k in ("reference_side", "seed", "decision"))
    match = Match("scale_75", seed, lineup, reference_side=seat, rules_version=5)
    while not match.game.done:
        match.advance(None)
    replay = match.replay()
    assert verify_replay(replay).snapshot() == match.game.snapshot()
    observation = replay_observation(replay, decision)
    before = match.before_decision(decision)
    assert list(before.recovery["rolls"]) == [case["die_0"], case["die_1"]]
    assert observation["actions"] == before.legal_actions()
    resolved = branches(before, observation["actions"])
    survivor = resolved[case["surviving_slot"]]
    assert survivor["status"] == case["surviving_status"] != "removed"
    record = replay["decisions"][decision - 1]
    assert case["sampled_slot"] == record["action"]["target"]
    assert case["acting_side"] == observation["side"] == record["side"]
    for stage in STAGES:
        raw = load_actor(PACK, 516101, stage, expected_sha256=PACK_SHA)
        independent = float(raw.probabilities(observation)[case["surviving_slot"]])
        assert independent == case[stage]
    fields = ("actions", "action_mask", "feature_names", "features")
    inputs = {field: observation[field] for field in fields}
    observation_hash = sha(json.dumps(inputs, sort_keys=True, separators=(",", ":")).encode())
    _, viewer_catalog = lineup_for(5, "scales", add_opponents=[
        ["BeforeTraining", str(PACK), "516101:initial"], ["AfterTraining", str(PACK), "516101:trained"]])
    chosen = record["action"]
    query = urlencode(dict(opponent="scale_75", seed=seed, reference_side=seat, decision=decision,
                           choice=json.dumps([chosen["fighter"], chosen["kind"], chosen["target"]], separators=(",", ":")),
                           series_identity=viewer_catalog["series_identity"]))
    return dict(**case, branches=resolved, reference_west_or_east="west" if seat == 0 else "east",
                acting_policy="reference" if seat == case["acting_side"] else "scale_75",
                sampled_caption=record["event"]["text"], sampled_probabilities=record["choices"],
                inference_fields_sha256=observation_hash, hashed_observation_fields=fields,
                viewer_path="/?" + query, replay_decisions=len(replay["decisions"]))


def summarize(games, cases):
    totals = {key: sum(r[key] for r in games) for key in ("decisions", "recovery_starts", "two_die_menus", "eligible_menus")}
    base = dict(games=len(games), seeds=len(SEEDS), **totals, eligible_games=len(cases),
                eligible_seeds=len({r["seed"] for r in cases}),
                surviving_slots=dict(Counter(str(r["surviving_slot"]) for r in cases)),
                surviving_statuses=dict(Counter(r["surviving_status"] for r in cases)))
    if not cases:
        return dict(**base, paired_change_pp=None)
    blocks = np.zeros((len(SEEDS), 2))
    for row in cases:
        blocks[row["seed"] - SEEDS.start] += (100 * (row["trained"] - row["initial"]), 1)
    rng = np.random.default_rng(3568182024)
    estimates = []
    empty = 0
    for _ in range(50):
        indices = rng.integers(len(SEEDS), size=(200, len(SEEDS)))
        sums = blocks[indices].sum(axis=1)
        has_cases = sums[:, 1] > 0
        empty += int((~has_cases).sum())
        estimates.extend(sums[has_cases, 0] / sums[has_cases, 1])
    return dict(**base, mean_probability={stage: float(np.mean([r[stage] for r in cases])) for stage in STAGES},
                paired_change_pp=float(blocks[:, 0].sum() / len(cases)), empty_resamples=empty,
                interval_pp=np.quantile(estimates, [0.025, 0.975], method="linear").tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="An empty output directory")
    out = parser.parse_args().output
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()):
        parser.error("Choose an empty output directory")
    if sha(PACK.read_bytes()) != PACK_SHA or sha((HERE / "protocol.rst").read_bytes()) != PROTOCOL_SHA:
        raise ValueError("The registered protocol or actor pack has changed")
    lineup, _ = lineup_for(5, "scales")
    actors = {stage: local_checkpoint(PACK, f"516101:{stage}", 5)[0] for stage in STAGES}
    for key, model in {**actors, "reference": lineup["reference"], "scale_75": lineup["scale_75"]}.items():
        assert model_provenance(model)["model_sha256"] == HASHES[key]
    games, cases = [], []
    for seed in SEEDS:
        for seat in (0, 1):
            counts, case = play(seed, seat, lineup, actors)
            games.append(counts)
            if case is not None:
                cases.append(case)
    write_csv(out / "games.csv", games[0].keys(), games)
    write_csv(out / "cases.csv", CASE_FIELDS, cases)
    report = summarize(games, cases)
    report.update(protocol_sha256=PROTOCOL_SHA, models=HASHES, actor_pack_sha256=PACK_SHA,
                  example=verify_example(cases[0], lineup) if cases else None)
    (out / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
