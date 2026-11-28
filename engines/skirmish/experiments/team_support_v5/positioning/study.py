"""Run the registered fixed-board movement measurement and verify its browser fixture."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from experiments.team_support_v5.audit import DIGEST, PACK, REPLICAS, STAGES
from experiments.external_gym.actor import load_actor
import demo
from engine import Game
from gym_env import ACTION_SLOTS, action_observation
from policy import choose
from spectator_policies import sampler

SEEDS = range(878460000, 878460256)


def graph(game):
    board = game.snapshot()
    heights = {node["id"]: node["z"] for node in board["nodes"]}
    routes = {node: set() for node in heights}
    for edge in board["edges"]:
        a, b = edge["a"], edge["b"]
        routes[a].add(b)
        routes[b].add(a)
    aid = {node: {n for n in connected if heights[n] == heights[node]} for node, connected in routes.items()}
    assert aid == game.map.aid
    return routes, aid


def opportunity(game, legal, routes, aid, totals):
    team = [f for f in game.fighters if f["team"] == game.turn and f["alive"]]
    patients = [f for f in team if f["seriously_injured"]]
    helpers = [f for f in team if not f["seriously_injured"] and not f["pinned"]]
    if len(patients) != 1 or len(helpers) != 1:
        return
    patient, helper = patients[0], helpers[0]
    reach = aid[patient["node"]]
    if helper["node"] in reach:
        return
    totals["outside_menus"] += 1
    moves = {i: a["target"] for i, a in enumerate(legal) if a["fighter"] == helper["id"] and a["kind"] == "move"}
    can_act = game.active == helper["id"] if game.active is not None else helper["ready"]
    occupied = {f["node"] for f in game.fighters if f["alive"]}
    destinations = routes[helper["node"]] - occupied if can_act else set()
    assert set(moves.values()) == destinations and len(moves) == len(destinations)
    column = game.feature_names.index("ally_aid_position")
    indices = []
    for i, target in moves.items():
        qualifies = target in reach
        assert game.features(legal[i])[column] == int(qualifies)
        totals["checked_move_rows"] += 1
        if qualifies:
            indices.append(i)
    if indices and len(indices) < len(legal):
        return helper, patient, indices


def masses(actors, obs, indices):
    return {key: float(actor.probabilities(obs)[indices].sum()) for key, actor in actors.items()}


def canonical_hash(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def sample(seed, seat, lineup, actors):
    game = Game("demo", seed, rules_version=5)
    routes, aid = graph(game)
    models = [lineup["reference" if seat == s else "veteran"] for s in (0, 1)]
    rngs = [sampler(m, seed, s) for s, m in enumerate(models)]
    totals = dict.fromkeys(("decisions", "action_menus", "outside_menus", "checked_move_rows", "qualifying_menus"), 0)
    first = None
    while not game.done:
        totals["decisions"] += 1
        legal = game.legal_actions()
        action = choose(game, models[game.turn], rngs[game.turn])
        if not game.recovery:
            totals["action_menus"] += 1
            candidate = opportunity(game, legal, routes, aid, totals)
            if candidate:
                totals["qualifying_menus"] += 1
                if first is None:
                    helper, patient, indices = candidate
                    observation = action_observation(game)
                    matrix = np.asarray(observation["features"], dtype=np.float32)
                    observation["features"] = matrix
                    assert observation["action_mask"] == [int(i < len(legal)) for i in range(ACTION_SLOTS)]
                    assert np.array_equal(matrix[:len(legal)], np.asarray([game.features(a) for a in legal], dtype=np.float32))
                    assert not matrix[len(legal):].any()
                    exported = demo.export_observation(game, totals["decisions"])
                    assert exported["actions"] == legal and exported["features"] == matrix.tolist()
                    first = dict(seed=seed, reference_side=seat, decision=totals["decisions"],
                                 acting_side=game.turn, acting_policy="reference" if game.turn == seat else "veteran",
                                 helper=helper["name"], patient=patient["name"], helper_station=helper["node"],
                                 patient_station=patient["node"], slots=" ".join(map(str, indices)),
                                 destinations=" ".join(legal[i]["target"] for i in indices),
                                 legal_count=len(legal), chosen_slot=legal.index(action),
                                 chosen_qualifies=int(legal.index(action) in indices),
                                 chosen_action=json.dumps(action, sort_keys=True, separators=(",", ":")),
                                 observation_sha256=canonical_hash(exported), **masses(actors, observation, indices))
        game.step(action)
    return dict(seed=seed, reference_side=seat, **totals), first


def summarize(games, samples):
    totals = {key: sum(g[key] for g in games) for key in games[0] if key not in ("seed", "reference_side")}
    results = dict(games=len(games), **totals, sampled_games=len(samples), seeds_with_sample=len({r["seed"] for r in samples}),
                   acting_policy_counts=dict(Counter(r["acting_policy"] for r in samples)),
                   chosen_qualifies=sum(r["chosen_qualifies"] for r in samples))
    if not samples:
        return {**results, "estimate": None, "omitted_bootstrap_draws": 10000}
    by_replica = {}
    changes = np.zeros((len(SEEDS), 2))
    for replica in REPLICAS:
        levels = {s: float(np.mean([r[f"{replica}_{s}"] for r in samples])) for s in STAGES}
        by_replica[replica] = {**levels, "delta": levels["trained"] - levels["initial"]}
    for row in samples:
        delta = np.mean([row[f"{r}_trained"] - row[f"{r}_initial"] for r in REPLICAS])
        changes[row["seed"] - SEEDS.start] += (delta, 1)
    rng = np.random.default_rng(878461024)
    draws = changes[rng.integers(0, len(SEEDS), (10000, len(SEEDS)))].sum(axis=1)
    nonempty = draws[:, 1] > 0
    interval = np.quantile(draws[nonempty, 0] / draws[nonempty, 1], [.025, .975]).tolist()
    return {**results, "by_replica": by_replica,
            **{k: float(np.mean([v[k] for v in by_replica.values()])) for k in ("initial", "trained", "delta")},
            "delta_ci95": interval, "omitted_bootstrap_draws": int((~nonempty).sum())}


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        if rows:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def verify(observation_file, out, actors):
    observation = json.loads(observation_file.read_text())
    chosen = json.loads(Path(str(observation_file) + ".action.json").read_text())
    with (out / "samples.csv").open() as stream:
        row = next(csv.DictReader(stream))
    assert canonical_hash(observation) == row["observation_sha256"]
    assert int(row["decision"]) == observation["decision"] and int(row["acting_side"]) == observation["side"]
    assert chosen == json.loads(row["chosen_action"]) == observation["actions"][int(row["chosen_slot"])]
    indices = list(map(int, row["slots"].split()))
    assert [observation["actions"][i]["target"] for i in indices] == row["destinations"].split()
    scores = masses(actors, observation, indices)
    assert all(float(row[k]) == p for k, p in scores.items())
    save(out / "browser.json", dict(seed=int(row["seed"]), reference_side=int(row["reference_side"]),
         decision=observation["decision"], legal_actions=len(observation["actions"]), helper=row["helper"],
         helper_station=row["helper_station"], patient=row["patient"], patient_station=row["patient_station"],
         candidates=[observation["node_labels"][t] for t in row["destinations"].split()], actual=chosen,
         masses=scores, observation_sha256=row["observation_sha256"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=HERE / "results")
    ap.add_argument("--verify-download", type=Path)
    args = ap.parse_args()
    actors = {f"{r}_{s}": load_actor(PACK, r, s, expected_sha256=DIGEST) for r in REPLICAS for s in STAGES}
    if args.verify_download:
        verify(args.verify_download, args.output, actors)
        return
    models, _ = demo.lineup_for(5, "tiers")
    games, samples = [], []
    for seed in SEEDS:
        for seat in (0, 1):
            game, first = sample(seed, seat, models, actors)
            games.append(game)
            if first:
                samples.append(first)
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    write_csv(out / "games.csv", games)
    write_csv(out / "samples.csv", samples)
    results = summarize(games, samples)
    results.update(actor_sha256=DIGEST, sampling_weight_digests={k: canonical_hash(models[k]) for k in ("reference","veteran")},
                   protocol_sha256=hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest())
    save(out / "summary.json", results)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
