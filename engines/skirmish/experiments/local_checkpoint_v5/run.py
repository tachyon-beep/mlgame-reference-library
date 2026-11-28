"""Fit one optional linear checkpoint and test its outright wins against Reference."""
import argparse
import json
from collections import Counter
from pathlib import Path
from random import Random

from engine import Game, feature_names
from experiments.challenger import Replica, average_weights, digest, sample_gradient
from experiments.layout_count_v5.run import evaluate_map, streams
from experiments.layout_identity.audit import classify
from experiments.selfplay_v5.fit import executor
from policy import choose
from policy_packs import load_policies, policy_path
from spectator_policies import local_checkpoint
from train import save

HERE = Path(__file__).resolve().parent
PROTOCOL = "7328d5ec5d40e528ec753dfdc913b14c7c3ef63ce18bea46b0fe36740e47a2e1"
PACK = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
INITIAL_SEEDS = (39671001, 39671003, 39671007)
UPDATES = (32, 48, 64)
BATCH = 96


def train_replica(index):
    reference = load_policies(rules_version=5)["reference"]
    rng = Random(INITIAL_SEEDS[index])
    initial = [rng.gauss(0, .05) for _ in feature_names(5)]
    actor = Replica(initial.copy(), rng, [initial.copy()])
    saved = {}
    for epoch in range(1, 65):
        gradient = [0.0] * len(initial)
        scores = []
        for j in range(BATCH):
            side = j % 2
            seed = 3968000000 + 10000 * index + BATCH * (epoch - 1) + j
            game = Game("demo", seed, rules_version=5)
            rngs = streams(seed)
            eligibility = [0.0] * len(initial)
            while not game.done:
                if game.turn == side:
                    action = sample_gradient(game, actor.weights, rngs[side], eligibility)
                else:
                    action = choose(game, reference, rngs[1-side])
                game.step(action)
            reward = int(game.winner == side)
            advantage = reward - actor.baseline.get(("reference", side), 0.0)
            for i, component in enumerate(eligibility):
                gradient[i] += advantage * component
            scores.append(("reference", side, reward))
        actor.update(epoch, [gradient], scores)
        if epoch in UPDATES:
            saved[epoch] = actor.weights.copy()
    return dict(initial_seed=INITIAL_SEEDS[index], snapshots=saved, updates=actor.trace)


def fit(output, pool):
    runs = list(pool.map(train_replica, range(3)))
    candidates = {u: average_weights([r["snapshots"][u] for r in runs]) for u in UPDATES}
    fixtures = [(candidates[u], "demo", 3969000000, 256) for u in UPDATES]
    calibration = dict(zip(UPDATES, pool.map(evaluate_map, fixtures), strict=True))
    selected = max(UPDATES, key=lambda u: (calibration[u].count("W"), -u))
    save(output / "fit.json", dict(protocol_sha256=PROTOCOL, release_sha256=PACK, training_games=18432,
                                   replicas=runs, calibration=calibration, selected_update=selected))
    save(output / "candidate.json", {"format": 1, "rules_version": 5, "features": feature_names(5),
                                     "policies": {"candidate": {"weights": candidates[selected]}}})


def rates(outcomes):
    c = Counter(outcomes)
    return {**{s: c[s] for s in "WDL"}, "score": (c["W"] + c["D"]/2) / len(outcomes)}


def delta(v, c):
    n = len(v)
    assert n == len(c) and n > 0
    diff = tuple((c.count(e)-v.count(e))/n for e in "WDL")
    return (*diff, diff[0] + .5*diff[1])


def percentile(sorted_values, fraction):
    i, rem = divmod(fraction * (len(sorted_values)-1), 1)
    i = int(i)
    return sorted_values[i] + rem*(sorted_values[i+1]-sorted_values[i])


def summarize(ledger, fixed):
    v = "".join(e["veteran"] for e in ledger.values())
    c = "".join(e["candidate"] for e in ledger.values())
    if fixed:
        clusters = [delta(v[i:i+2], c[i:i+2]) for i in range(0, len(v), 2)]
    else:
        clusters = [delta(e["veteran"], e["candidate"]) for e in ledger.values()]
    # The cluster delta sufficient statistics repeat frequently, especially on
    # fixed-board pairs. Sampling their indices preserves the paired bootstrap.
    rng = Random(39672001 if fixed else 39672003)
    draws = [[], [], [], []]
    for _ in range(8000):
        counts = Counter(rng.choices(clusters, k=len(clusters)))
        for j in range(4):
            draws[j].append(sum(stat[j]*count for stat, count in counts.items()) / len(clusters))
    differences = {}
    for name, point, values in zip(("win","draw","loss","score"), delta(v,c), draws, strict=True):
        values.sort()
        differences[name] = dict(point=point, lo=percentile(values, .025), hi=percentile(values, .975))
    win = differences["win"]
    return dict(veteran=rates(v), candidate=rates(c), differences=differences,
                meets_gate=win["lo"] > 0 and (not fixed or win["point"] >= .05),
                seats=[dict(focal_seat=i, veteran=rates(v[i::2]), candidate=rates(c[i::2])) for i in (0,1)])


def evaluate(output, pool):
    # Bind the exported payload to its original fit/calibration result.
    fit_record = json.loads((output / "fit.json").read_text())
    if fit_record["protocol_sha256"] != PROTOCOL or fit_record["release_sha256"] != PACK:
        raise ValueError("The fit uses different registered inputs")
    selected = max(UPDATES, key=lambda u: (fit_record["calibration"][str(u)].count("W"), -u))
    weights, meta = local_checkpoint(output / "candidate.json", None, 5)
    if selected != fit_record["selected_update"] or list(weights) != average_weights(
            [r["snapshots"][str(selected)] for r in fit_record["replicas"]]):
        raise ValueError("Checkpoint differs from calibrated average")
    models = {"veteran": load_policies(rules_version=5)["veteran"], "candidate": weights}
    names = [f"workshop-v2-{39673000+i}" for i in range(24)]
    historical_fit = json.loads(policy_path(5).with_name("training.json").read_text())["replicas"]
    training_maps = ["demo", *(a for r in historical_fit for a in r["layouts"])]
    for view in ("geometry", "policy"):
        classes = classify(training_maps + names, view)
        if len({classes[n] for n in names}) != len(names) or {classes[n] for n in names} & {
                classes[n] for n in training_maps}:
            raise ValueError(f"Held-out {view} collision")
    batches = [("demo", 3970000000 + i, 64) for i in range(0, 1024, 64)]
    batches += [(name, 3971000000 + 100*i, 16) for i, name in enumerate(names)]
    games = {"demo": {}, "workshop": {}}
    for model, vector in models.items():
        chunks = pool.map(evaluate_map, [(vector, *b) for b in batches])
        for (name, _, _), chunk in zip(batches, chunks, strict=True):
            bank = games["demo" if name == "demo" else "workshop"].setdefault(name, {})
            bank[model] = bank.get(model, "") + chunk
    save(output / "evaluation.json", dict(protocol_sha256=PROTOCOL, release_sha256=PACK,
         checkpoint=meta["checkpoint"], evaluation_games=sum(len(s) for bank in games.values()
             for row in bank.values() for s in row.values()), geometry_verified_layout_count=len(names),
         metrics={k: summarize(rows, k=="demo") for k, rows in games.items()},
         workshop_win_deltas={n: delta(r["veteran"], r["candidate"])[0] for n,r in games["workshop"].items()},
         raw_order="Focal policy perspective, increasing match seed then focal seats 0 and 1.", outcomes=games))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["fit","evaluate"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=[1,2], default=2)
    args = parser.parse_args()
    if digest(HERE/"protocol.rst") != PROTOCOL or digest(policy_path(5)) != PACK:
        raise ValueError("Locked design or release checksum changed")
    with executor(args.workers) as pool:
        (fit if args.stage=="fit" else evaluate)(args.output, pool)


if __name__ == "__main__":
    main()
