"""Train and evaluate a separate v3 Veteran challenger. Run as python3 -m experiments.challenger."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
import hashlib
import json
import math
import multiprocessing
from pathlib import Path
from random import Random

from engine import FEATURE_NAMES, Game, RULES_VERSION
from policy import ARTIFACTS, choose, decision, distribution, load_policies, sumprod
from train import MatchAudit, save

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "challenger-protocol.rst"
MODEL_SHA = "c3e58429c69c1e9247017ceb6c917b729251d3cbd9cac94f054ca1571c2fae1b"
SEEDS = (813391, 813393, 813397)
EPOCHS = (32, 64, 96)
BATCH = 128
TRAIN_MAPS = range(11000, 11128)
CAL_MAPS = range(21000, 21012)
FINAL_MAPS = range(31000, 31024)
ROLES = ("reference", "veteran", "prior_challenger")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def production():
    if digest(ARTIFACTS / "policies.json") != MODEL_SHA or RULES_VERSION != 3:
        raise ValueError("This experiment requires its registered production v3 weights and rules")
    return load_policies()


def map_name(seed):
    return f"workshop-v1-{seed}"


def run_tasks(pool, func, jobs):
    return map(func, jobs) if pool is None else pool.map(func, jobs)


def returns(game, side):
    return 0 if game.winner is None else (1 if game.winner == side else -1)


def sample_gradient(game, model, rng, trajectory):
    action, options = decision(game, model, rng)
    if len(options) == 1:
        return action
    # grad log softmax(a | s) = features(a) - E_pi[features]. Policy selection
    # uses the actual shipped sampler, including its exact handling of forced actions.
    vectors = [game.features(row["action"]) for row in options]
    probabilities = [row["probability"] for row in options]
    selected = next(i for i, row in enumerate(options) if row["action"] == action)
    for i, column in enumerate(zip(*vectors)):
        trajectory[i] += vectors[selected][i] - sumprod(probabilities, column)
    return action


def gradient_batch(job):
    learner, assignments = job
    gradient = [0.] * len(learner)
    outcomes = []
    for map_seed, seed, side, role, opponent, baseline in assignments:
        game = Game(map_name(map_seed), seed)
        agents = (Random(seed * 8 + 1), Random(seed * 8 + 2))
        trajectory = [0.] * len(learner)
        while not game.done:
            if game.turn == side:
                action = sample_gradient(game, learner, agents[side], trajectory)
            else:
                action = choose(game, opponent, agents[1 - side])
            game.step(action)
        result = returns(game, side)
        outcomes.append((role, side, result))
        advantage = result - baseline
        for i, component in enumerate(trajectory):
            gradient[i] += advantage * component
    return gradient, outcomes


@dataclass
class Replica:
    weights: list
    rng: Random
    history: list
    baseline: dict = field(default_factory=dict)
    snapshots: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)

    def __post_init__(self):
        self.m = [0.] * len(self.weights)
        self.v = [0.] * len(self.weights)

    def assignments(self, run_index, epoch, models):
        batch = []
        # Independent per-replica million-seed bands, with no repeated training matches.
        # Random starting geometry and deployment are sampled separately.
        for j in range(BATCH):
            side = j % 2
            role = ROLES[(j // 2 + epoch) % len(ROLES)]
            opponent = self.rng.choice(self.history) if role == "prior_challenger" else models[role]
            map_seed = self.rng.choice(TRAIN_MAPS)
            seed = 81_000_000 + 1_000_000 * run_index + (epoch - 1) * BATCH + j
            baseline = self.baseline.get((role, side), 0.)
            batch.append((map_seed, seed, side, role, opponent, baseline))
        return [(self.weights, batch[i:i + 8]) for i in range(0, BATCH, 8)]

    def update(self, epoch, gradients, results):
        gradient = [sum(components) / len(results) for components in zip(*gradients)]
        norm = math.sqrt(sum(g * g for g in gradient))
        factor = min(1., 2. / max(norm, 1e-12))
        rate = .09 + (.035 - .09) * (epoch - 1) / (max(EPOCHS) - 1)
        for i, g in enumerate(gradient):
            g = 0. if abs(g) < 1e-12 else factor * g
            self.m[i] = .9 * self.m[i] + .1 * g
            self.v[i] = .99 * self.v[i] + .01 * g * g
            m_hat = self.m[i] / (1 - .9 ** epoch)
            v_hat = self.v[i] / (1 - .99 ** epoch)
            self.weights[i] += rate * m_hat / (math.sqrt(v_hat) + 1e-8)
        scores = defaultdict(list)
        for role, side, result in results:
            scores[(role, side)].append(result)
        for group, values in scores.items():
            recent = sum(values) / len(values)
            self.baseline[group] = .9 * self.baseline.get(group, 0.) + .1 * recent
        self.history.append(self.weights.copy())
        if epoch in EPOCHS:
            self.snapshots[epoch] = self.weights.copy()
        self.trace.append({"update": epoch, "mean_return": sum(r for _, _, r in results) / len(results),
                           "gradient_norm_before_clip": norm})


def train_replicas(pool, models):
    replicas = [Replica(list(models["veteran"]), Random(seed), [list(models["veteran"])]) for seed in SEEDS]
    for epoch in range(1, max(EPOCHS) + 1):
        jobs, owners = [], []
        for i, replica in enumerate(replicas):
            batch = replica.assignments(i, epoch, models)
            owners.extend([i] * len(batch))
            jobs.extend(batch)
        gradients = [[] for _ in replicas]
        outcomes = [[] for _ in replicas]
        for i, (gradient, results) in zip(owners, run_tasks(pool, gradient_batch, jobs)):
            gradients[i].append(gradient)
            outcomes[i].extend(results)
        for i, replica in enumerate(replicas):
            replica.update(epoch, gradients[i], outcomes[i])
        if epoch % 8 == 0:
            print(f"Finished update {epoch}/{max(EPOCHS)} in all three replicas", flush=True)
    return replicas


class Behaviour(MatchAudit):
    def record(self, game, action, event, beginning_activation):
        super().record(game, action, event, beginning_activation)
        side = event["team"]
        self.counts[side]["decisions"] += 1
        if action["kind"] != "choose_injury":
            return
        record = event["injuries"][0]
        before = record["toughness_before"]
        options = [game._injury_face(die) for die in record["rolls"]]
        removes = [face == "out_of_action" or (face == "flesh_wound" and before == 1) for face in options]
        if any(removes) and not all(removes):
            self.counts[side]["survival_decisions"] += 1
            if not record["removed"]:
                self.counts[side]["chosen_survival"] += 1


METRICS = ("decisions", "aim", "aim_offering_shot", "aim_followed_by_shot", "move", "move_offering_shot",
           "move_followed_by_shot", "survival_decisions", "chosen_survival", "recovery_resolved", "recovery_removed")


def matchup_job(job):
    first, second, map_seed, seeds, audit_behaviour = job
    rows = []
    metrics = Counter()
    for seed in seeds:
        result = []
        for side in (0, 1):
            game = Game(map_name(map_seed), seed)
            teams = (first, second) if side == 0 else (second, first)
            agents = [Random(seed * 8 + 1), Random(seed * 8 + 2)]
            audit = Behaviour(seed) if audit_behaviour else None
            while not game.done:
                who = game.turn
                action = choose(game, teams[who], agents[who])
                beginning = game.active is None
                event = game.step(action)
                if audit:
                    audit.record(game, action, event, beginning)
            result.append(returns(game, side))
            if audit:
                for k in METRICS:
                    metrics[k] += audit.counts[side][k]
        rows.append((map_seed, seed, *result))
    return rows, metrics


def tournament(pool, matches, layouts, seed_base, pairs, auditing=()):
    jobs, labels = [], []
    for label, (first, second) in matches.items():
        for i, layout in enumerate(layouts):
            seeds = range(seed_base + 1000 * i, seed_base + 1000 * i + pairs)
            for j in range(0, pairs, 8):
                jobs.append((first, second, layout, seeds[j:j + 8], label in auditing))
                labels.append(label)
    results = defaultdict(list)
    metrics = defaultdict(Counter)
    for label, (records, counts) in zip(labels, run_tasks(pool, matchup_job, jobs)):
        results[label].extend(records)
        metrics[label].update(counts)
    return results, metrics


def summary(rows):
    values = [outcome for _, _, a, b in rows for outcome in (a, b)]
    n = len(values)
    return {"games": n, "wins": values.count(1), "draws": values.count(0), "losses": values.count(-1),
            "score": .5 + sum(values) / (2 * n)}


def average_weights(vectors):
    return [sum(column) / len(column) for column in zip(*vectors)]


def fit(output, pool):
    models = production()
    replicas = train_replicas(pool, models)
    mixtures = {g: average_weights([r.snapshots[g] for r in replicas]) for g in EPOCHS}
    pairs = {"veteran_vs_reference": (models["veteran"], models["reference"])}
    for epoch, model in mixtures.items():
        for opp in ("reference", "veteran"):
            pairs[f"epoch_{epoch}_vs_{opp}"] = model, models[opp]
    results, _ = tournament(pool, pairs, CAL_MAPS, 91_000_000, 12)
    summaries = {k: summary(v) for k, v in results.items()}
    margins = {g: min(summaries[f"epoch_{g}_vs_reference"]["score"] - summaries["veteran_vs_reference"]["score"],
                      summaries[f"epoch_{g}_vs_veteran"]["score"] - .5) for g in EPOCHS}
    epoch = max(EPOCHS, key=lambda g: (margins[g], -g))
    replica_pairs = {f"replica_{seed}_vs_{opp}": (r.snapshots[epoch], models[opp])
                     for seed, r in zip(SEEDS, replicas) for opp in ("reference", "veteran")}
    individual, _ = tournament(pool, replica_pairs, CAL_MAPS, 91_000_000, 12)
    save(output / "fit.json", {"protocol_sha256": digest(PROTOCOL), "replica_seeds": SEEDS,
                                "training_games": len(replicas) * BATCH * max(EPOCHS),
                                "training": [{"seed": seed, "trace": r.trace, "snapshots": r.snapshots}
                                             for seed, r in zip(SEEDS, replicas)],
                                "calibration_maps": list(CAL_MAPS), "match_seed_base": 91_000_000,
                                "calibration": summaries, "criterion_by_epoch": margins, "selected_epoch": epoch,
                                "selected_epoch_replicas": {k: summary(v) for k, v in individual.items()}})
    checkpoint = {"format": 1, "rules_version": RULES_VERSION, "features": list(FEATURE_NAMES),
                  "production_sha256": MODEL_SHA, "protocol_sha256": digest(PROTOCOL),
                  "fit_sha256": digest(output / "fit.json"), "generator": "workshop-v1", "epoch": epoch,
                  "replica_seeds": SEEDS, "policies": {"challenger": {"weights": mixtures[epoch]}}}
    save(output / "challenger.json", checkpoint)
    print("Frozen mixture", epoch, digest(output / "challenger.json"), flush=True)


def load_frozen(output):
    model_path = output / "challenger.json"
    doc = json.loads(model_path.read_text())
    if (doc["production_sha256"] != MODEL_SHA or doc["protocol_sha256"] != digest(PROTOCOL)
            or doc["fit_sha256"] != digest(output / "fit.json")):
        raise ValueError("Frozen checkpoint does not match the protocol, production baseline or fit report")
    return load_policies(model_path)["challenger"]


def estimates(results):
    comparisons = ("challenger_vs_reference", "veteran_vs_reference", "challenger_vs_veteran")
    layouts = defaultdict(list)
    for triple in zip(*(results[key] for key in comparisons), strict=True):
        if len({r[:2] for r in triple}) != 1:
            raise ValueError("Mismatched evaluation fixture")
        # Scores are averaged over both sides before resampling.
        a, b, c = [(.5 + (row[2] + row[3]) / 4) for row in triple]
        layouts[triple[0][0]].append((a - b, c - .5))
    effects = [sum(v[j] for rows in layouts.values() for v in rows) / sum(map(len, layouts.values())) for j in (0, 1)]
    bootstrap = [[], []]
    rng = Random(10412021)
    keys = list(layouts)
    for _ in range(4000):
        summed = [0., 0.]
        samples = 0
        for layout in rng.choices(keys, k=len(keys)):
            rows = layouts[layout]
            draw = rng.choices(rows, k=len(rows))
            summed[0] += sum(v[0] for v in draw)
            summed[1] += sum(v[1] for v in draw)
            samples += len(draw)
        for j in (0, 1):
            bootstrap[j].append(summed[j] / samples)
    intervals = []
    for draws in bootstrap:
        draws.sort()
        intervals.append([draws[99], draws[3899]])
    return {key: {"difference": effects[j], "ci95": intervals[j]}
            for j, key in enumerate(("gain_vs_reference", "head_to_head_margin"))}


def behaviour_stats(counter):
    def ratio(n, d):
        return {"numerator": n, "denominator": d, "rate": n / d if d else None}
    return {
        "aim_without_followup_available_per_decision": ratio(counter["aim"] - counter["aim_offering_shot"], counter["decisions"]),
        "aimed_shot_per_aim": ratio(counter["aim_followed_by_shot"], counter["aim"]),
        "aim_follow_through_when_possible": ratio(counter["aim_followed_by_shot"], counter["aim_offering_shot"]),
        "move_follow_through_when_possible": ratio(counter["move_followed_by_shot"], counter["move_offering_shot"]),
        "survival_picked_when_outcomes_differ": ratio(counter["chosen_survival"], counter["survival_decisions"]),
        "recovery_removals_per_test": ratio(counter["recovery_removed"], counter["recovery_resolved"]),
    }


def evaluate(output, pool):
    models = production()
    challenger = load_frozen(output)
    pairs = {"challenger_vs_reference": (challenger, models["reference"]),
             "veteran_vs_reference": (models["veteran"], models["reference"]),
             "challenger_vs_veteran": (challenger, models["veteran"])}
    results, metrics = tournament(pool, pairs, FINAL_MAPS, 101_000_000, 32,
                                  auditing=("challenger_vs_reference", "veteran_vs_reference"))
    primary = estimates(results)
    report = {"checkpoint_sha256": digest(output / "challenger.json"), "production_sha256": MODEL_SHA,
              "layouts": list(FINAL_MAPS), "seed_base": 101_000_000, "seed_stride": 1000, "pairs_per_layout": 32,
              "score": "One point for a win and half for a draw, from the first policy's perspective.",
              "interval": "Percentile paired bootstrap of layouts and side-swapped seeds within each sampled layout.",
              "matchups": {k: summary(rows) for k, rows in results.items()},
              "by_layout": {layout: {k: summary([r for r in rows if r[0] == layout]) for k, rows in results.items()}
                            for layout in FINAL_MAPS},
              "primary": primary, "passed_primary_threshold": all(v["difference"] >= .05 and v["ci95"][0] > 0
                                                                   for v in primary.values()),
              "behaviour": {label: behaviour_stats(c) for label, c in metrics.items() if c},
              "raw_pair_codes": {"w": 1, "d": 0, "l": -1},
              "outcome_order": "Layout order above, then ascending seed, then first policy playing side 0 followed by side 1.",
              "outcomes": {key: "".join({1:"w", 0:"d", -1:"l"}[o] for row in rows for o in row[2:])
                           for key, rows in results.items()}}
    save(output / "evaluation.json", report)
    print(json.dumps({key: report[key] for key in ("matchups", "primary", "passed_primary_threshold")}, indent=2))


def inspect_fixture(output, layout, seed, side, step):
    """Recompute one live workshop game up to a candidate decision and compare the same state."""
    models = production()
    challenger = load_frozen(output)
    game = Game(map_name(layout), seed)
    rngs = (Random(seed * 8 + 1), Random(seed * 8 + 2))
    index = 0
    while not game.done:
        index += 1
        who = game.turn
        model = challenger if who == side else models["reference"]
        action, choices = decision(game, model, rngs[who])
        if index == step and who == side:
            other = distribution(game, models["veteran"])
            event = game.step(action)
            return {"arena": map_name(layout), "match_seed": seed, "challenger_side": side,
                    "decision": index, "action": action, "event": event,
                    "choices": [{"action": a["action"], "challenger_probability": a["probability"],
                                 "veteran_probability": b["probability"]} for a, b in zip(choices, other)]}
        if index == step:
            raise ValueError("That decision belongs to Reference; choose a challenger decision")
        game.step(action)
    raise ValueError(f"Match ended after {index} decisions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "evaluate", "run", "inspect"))
    parser.add_argument("--output", type=Path, default=HERE / "challenger-results")
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 9))
    parser.add_argument("--layout", type=int, help="Workshop layout seed for inspection")
    parser.add_argument("--seed", type=int, help="Match seed for inspection")
    parser.add_argument("--side", type=int, choices=(0, 1), help="Starting side of challenger for inspection")
    parser.add_argument("--decision", type=int, help="One-based decision number for inspection")
    args = parser.parse_args()
    if args.stage == "inspect":
        if None in (args.layout, args.seed, args.side, args.decision):
            parser.error("inspect requires --layout, --seed, --side and --decision")
        print(json.dumps(inspect_fixture(args.output, args.layout, args.seed, args.side, args.decision), indent=2))
        return
    def run(pool):
        if args.stage in ("fit", "run"):
            fit(args.output, pool)
        if args.stage in ("evaluate", "run"):
            evaluate(args.output, pool)
    if args.workers == 1:
        run(None)
    else:
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            run(pool)


if __name__ == "__main__":
    main()
