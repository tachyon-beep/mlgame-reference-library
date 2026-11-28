"""Run the preregistered one-versus-four-layout v5 training study in stage order."""
import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random

from engine import Game, feature_names
from experiments.arena_rotation import transformed_arena
from experiments.challenger import Replica, returns, sample_gradient
from experiments.selfplay_v5.fit import executor, sha
from policy import choose
from policy_packs import load_policies, policy_path
from train import save

HERE = Path(__file__).resolve().parent
PROTOCOL = "7e75d2a50c747ceb3bcdb20c3f18f6fb1e717901d225e16fc161abfa16c37840"
PACK = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
PAIRS = (14770101, 14770103, 14770107, 14770109, 14770113, 14770117)
ARMS = ("one", "four")
UPDATES, BATCH = 32, 96


def layout(seed):
    return f"workshop-v2-{seed}"


def bank(pair):
    return [layout(14772000 + 4 * pair + i) for i in range(4)]


def game_at(arena, seed):
    return Game(arena, seed, rules_version=5)


def signature(board):
    return {
        **{field: getattr(board, field) for field in ("routes", "distances", "hit", "long_range", "crawl", "aid", "starts")},
        "node_features": {key: (node["cover"], node["z"]) for key, node in board.nodes.items()},
    }


def opening(arena, side):
    game = game_at(arena, 0)
    for fighter, station in zip(game.fighters, ("a0", "a1", "b0", "b1"), strict=True):
        fighter["node"] = station
    game.turn = game.priority = side
    actions = game.legal_actions()
    return actions, [game.features(action) for action in actions]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def streams(seed):
    return [Random(seed * 8 + 1 + side) for side in (0, 1)]


def preflight(output):
    models = load_policies(rules_version=5)
    counts = Counter()
    comparisons = []
    for pair in range(len(PAIRS)):
        names = bank(pair)
        base = names[0]
        signatures = [signature(game_at(name, 0).map) for name in names]
        probes = [[opening(name, side) for side in (0, 1)] for name in names]
        pair_rows = []
        for left, right in combinations(range(4), 2):
            different = [key for key, value in signatures[left].items() if value != signatures[right][key]]
            check(different, f"Two training maps have identical effective tables: {names[left]}, {names[right]}")
            pair_rows.append({"board_slots": [left, right], "different_tables": different,
                              "different_opening_by_seat": [a != b for a, b in zip(probes[left], probes[right])]})
        comparisons.append({"layouts": names, "distinct_pairs": pair_rows})
        for quarter_turns, reflected in product(range(4), (False, True)):
            if not quarter_turns and not reflected:
                continue
            transformed = transformed_arena(base, quarter_turns, reflected)
            check(signatures[0] == signature(transformed), "Rigid transform changed effective map tables")
            counts["recompiled_variants"] += 1
            for side in (0, 1):
                seed = 2_834_000_000 + 2 * pair + side
                game, twin = game_at(base, seed), game_at(base, seed)
                twin.map = transformed
                rng, twin_rng = streams(seed), streams(seed)
                while not game.done:
                    legal = game.legal_actions()
                    check(legal == twin.legal_actions(), "Rotated action menu changed")
                    for action in legal:
                        check(game.features(action) == twin.features(action), "Rotated feature row changed")
                    model = models["reference" if game.turn == side else "rookie"]
                    action = choose(game, model, rng[game.turn])
                    other = choose(twin, model, twin_rng[twin.turn])
                    check(action == other, "Rotated policy sample changed")
                    counts["legal_rows"] += len(legal)
                    counts["decisions"] += 1
                    counts["movement_events"] += action["kind"] in ("move", "crawl")
                    check(game.step(action) == twin.step(other), "Rotated route/event changed")
                check(twin.done and (game.winner, game.reason) == (twin.winner, twin.reason), "Outcome changed")
                counts["match_pairs"] += 1
    save(output / "preflight.json", {"protocol_sha256": PROTOCOL, "counts": counts,
                                     "training_layout_comparisons": comparisons})


def train_one(job):
    pair, arm = job
    models = load_policies(rules_version=5)
    initial_rng = Random(PAIRS[pair])
    initial = [initial_rng.gauss(0, .05) for _ in feature_names(5)]
    scheduler = Random(14770201 + pair)
    learner = Replica(initial.copy(), scheduler, [initial.copy()])
    layouts = bank(pair)
    for epoch in range(1, UPDATES + 1):
        jobs = list(product(range(4), (0, 1), ("rookie", "veteran"))) * 6
        scheduler.shuffle(jobs)
        gradient = [0.0] * len(initial)
        outcomes = []
        focal_steps = opponent_steps = 0
        for index, (slot, side, opponent) in enumerate(jobs):
            seed = 2_835_000_000 + 10_000 * pair + BATCH * (epoch - 1) + index
            game = game_at(layouts[slot if arm == "four" else 0], seed)
            rngs = streams(seed)
            trajectory = [0.0] * len(initial)
            while not game.done:
                if game.turn == side:
                    action = sample_gradient(game, learner.weights, rngs[side], trajectory)
                    focal_steps += 1
                else:
                    action = choose(game, models[opponent], rngs[1-side])
                    opponent_steps += 1
                game.step(action)
            reward = returns(game, side)
            advantage = reward - learner.baseline.get((opponent, side), 0.)
            for k, eligibility in enumerate(trajectory):
                gradient[k] += advantage * eligibility
            outcomes.append((opponent, side, reward))
        learner.update(epoch, [gradient], outcomes)
        learner.trace[-1].update(focal_decisions=focal_steps, opponent_decisions=opponent_steps)
    return dict(pair=pair, seed=PAIRS[pair], arm=arm, layouts=layouts[:1] if arm == "one" else layouts,
                initial=initial, final=learner.weights, updates=learner.trace)


def fit(output, workers):
    pre = json.loads((output / "preflight.json").read_text())
    check(pre["protocol_sha256"] == PROTOCOL and pre["counts"]["match_pairs"] == 84,
          "Complete the orientation check first")
    jobs = list(product(range(len(PAIRS)), ARMS))
    with executor(workers) as pool:
        runs = []
        for model in pool.map(train_one, jobs):
            runs.append(model)
            print(f"Frozen training pair {model['pair'] + 1}, {model['arm']} layout(s)", flush=True)
    save(output / "training.json", {"protocol_sha256": PROTOCOL, "pack_sha256": PACK,
                                    "preflight_sha256": sha(output / "preflight.json"),
                                    "features": feature_names(5), "games_per_model": UPDATES * BATCH,
                                    "runs": runs})


def evaluate_map(job):
    weights, name, first, seeds = job
    reference = load_policies(rules_version=5)["reference"]
    results = []
    for seed in range(first, first + seeds):
        for side in (0, 1):
            game = game_at(name, seed)
            rngs = streams(seed)
            while not game.done:
                policy = weights if game.turn == side else reference
                game.step(choose(game, policy, rngs[game.turn]))
            results.append({1: "W", 0: "D", -1: "L"}[returns(game, side)])
    return "".join(results)


def evaluate(output, workers):
    from .statistics import summarize

    frozen = output / "training.json"
    digest = sha(frozen)
    training = json.loads(frozen.read_text())
    check(training["protocol_sha256"] == PROTOCOL and training["pack_sha256"] == PACK, "Unknown training provenance")
    runs = training["runs"]
    check([(run["pair"], run["arm"]) for run in runs] == list(product(range(6), ARMS)), "Missing training replica")
    raw = {}
    fixtures = [(layout(14773000 + i), 2_836_000_000 + 100 * i, 12) for i in range(40)]
    fixtures.append(("demo", 2_837_000_000, 64))
    with executor(workers) as pool:
        for run in runs:
            raw.setdefault(str(run["pair"]), {})[run["arm"]] = dict(zip(
                (name for name, _, _ in fixtures),
                pool.map(evaluate_map, [(run["final"], *fixture) for fixture in fixtures]), strict=True))
    check(sha(frozen) == digest, "Frozen weights changed during evaluation")
    save(output / "evaluation.json", {
        "protocol_sha256": PROTOCOL, "training_sha256": digest,
        "summary": summarize(raw, [f[0] for f in fixtures[:-1]]),
        "raw_key": "By training pair, arm and map. W/D/L from learner perspective, ordered by seed then learner seat 0,1.",
        "outcomes": raw,
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("preflight", "fit", "evaluate"))
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    p.add_argument("--output", type=Path, default=HERE / "results")
    args = p.parse_args()
    check(sha(HERE / "protocol.rst") == PROTOCOL and sha(policy_path(5)) == PACK,
          "The preregistration or opponent pack changed")
    args.output.mkdir(parents=True, exist_ok=True)
    target = {"preflight": "preflight.json", "fit": "training.json", "evaluate": "evaluation.json"}[args.stage]
    check(not (args.output / target).exists(), "Choose a fresh output directory to repeat this stage")
    if args.stage == "preflight":
        preflight(args.output)
    elif args.stage == "fit":
        fit(args.output, args.workers)
    else:
        evaluate(args.output, args.workers)


if __name__ == "__main__":
    main()
