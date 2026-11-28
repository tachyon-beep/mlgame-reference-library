"""Fit, freeze, and evaluate the v5 ammunition policy pack. No production default is changed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
from random import Random

from engine import Game, feature_names
from experiments.challenger import Replica, average_weights, digest, production, run_tasks, sample_gradient
from policy import ARTIFACTS, choose, decision, distribution
from policy_packs import load_policies
from train import by_arena, counts, flatten, save

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "ammo-v5-protocol.rst"
FEATURES = feature_names(5)
REPLICA_SEEDS = (862101, 862103, 862107)
CANDIDATES = (1, 3, 5, 12, 20, 32, 48, 64)
REFERENCE_EPOCH = 8
BATCH = 120
CAL_MAPS = tuple(f"workshop-v1-{i}" for i in range(180100, 180106))
TEST_MAPS = tuple(f"workshop-v1-{i}" for i in range(190100, 190124))
CAL_SEED, TEST_SEED, DEMO_SEED = 221_000_000, 231_000_000, 241_000_000
CAL_PAIRS, TEST_PAIRS, DEMO_GAMES = 24, 32, 128


def update_job(job):
    weights, assignments = job
    gradient = [0.0] * len(weights)
    outcomes = []
    for arena, seed, side, role, opponent, baseline in assignments:
        game = Game(arena, seed, rules_version=5)
        rngs = (Random(seed * 8 + 1), Random(seed * 8 + 2))
        eligibility = [0.0] * len(weights)
        while not game.done:
            action = (
                sample_gradient(game, weights, rngs[side], eligibility)
                if game.turn == side
                else choose(game, opponent, rngs[1 - side])
            )
            game.step(action)
        result = 0 if game.winner is None else (1 if game.winner == side else -1)
        outcomes.append((role, side, result))
        for j, value in enumerate(eligibility):
            gradient[j] += (result - baseline) * value
    return gradient, outcomes


def learn(pool):
    legacy = production()
    teachers = {key: tuple(legacy[key]) + (0.0,) * 4 for key in ("reference", "veteran")}
    runs = [Replica([0.0] * len(FEATURES), Random(seed), [[0.0] * len(FEATURES)]) for seed in REPLICA_SEEDS]
    for epoch in range(1, 65):
        jobs, owners = [], []
        for i, run in enumerate(runs):
            layouts = [f"workshop-v1-{170100 + i * 3 + slot % 3}" for slot in range(BATCH)]
            run.rng.shuffle(layouts)
            batch = []
            for j, arena in enumerate(layouts):
                role = ("reference", "veteran", "prior_v5")[(j // 2 + epoch) % 3]
                actor = run.rng.choice(run.history) if role == "prior_v5" else teachers[role]
                seed = 211_000_000 + 1_000_000 * i + (epoch - 1) * BATCH + j
                batch.append((arena, seed, j % 2, role, actor, run.baseline.get((role, j % 2), 0.0)))
            for j in range(0, BATCH, 8):
                jobs.append((run.weights, batch[j : j + 8]))
                owners.append(i)
        gradients = [[] for _ in runs]
        outcomes = [[] for _ in runs]
        for i, (gradient, results) in zip(owners, run_tasks(pool, update_job, jobs)):
            gradients[i].append(gradient)
            outcomes[i].extend(results)
        for i, run in enumerate(runs):
            run.update(epoch, gradients[i], outcomes[i])
        if epoch % 8 == 0:
            print(f"Finished update {epoch}/64 for all v5 replicas", flush=True)
    return runs


def battle(arena, seed, ref_side, reference, opponent, audit):
    game = Game(arena, seed, rules_version=5)
    models = (reference, opponent) if ref_side == 0 else (opponent, reference)
    mask = [tuple(w[:-4]) + (0.0,) * 4 for w in models]
    rngs = (Random(seed * 8 + 1), Random(seed * 8 + 2))
    totals = {"reference": Counter(), "opponent": Counter()}
    examples = {"reference": {}, "opponent": {}}
    sequence, previous = 0, None
    while not game.done:
        side = game.turn
        if not audit:
            game.step(choose(game, models[side], rngs[side]))
            continue
        sequence += 1
        role = "reference" if side == ref_side else "opponent"
        t = totals[role]
        action, choices = decision(game, models[side], rngs[side])
        kind, actor = action["kind"], action["fighter"]
        reloads = [row for row in choices if row["action"]["kind"] == "reload"]
        discretionary = bool(reloads) and len(reloads) < len(choices)
        t["decisions"] += 1
        if reloads:
            t["decisions_offering_reload"] += 1
            t["offered_with_nonreload_alternative"] += discretionary
            mass = sum(row["probability"] for row in reloads)
            masked_mass = sum(
                row["probability"]
                for row in distribution(game, mask[side])
                if row["action"]["kind"] == "reload"
            )
            t["sum_reload_probability"] += mass
            t["sum_masked_reload_probability"] += masked_mass
            t["reload_mass_changed_by_new_features"] += abs(mass - masked_mass) > 1e-6
        event = game.step(action)
        markers = []
        if previous == (side, actor) and kind in ("shoot", "blind_fire"):
            t["immediate_shots_after_reload"] += 1
            markers.append("immediate_shot_after_reload")
        previous = None
        ammo = event.get("ammo")
        if kind in ("shoot", "blind_fire"):
            t["shots"] += 1
            t["firepower_check_triggered"] += ammo["check"] is not None
            if ammo["out_of_ammo"]:
                t["rifle_emptied_by_shot"] += 1
                markers.append("rifle_emptied_by_shot")
        if kind == "reload":
            t["reloads"] += 1
            t["discretionary_reloads"] += discretionary
            t["successful_reloads"] += ammo["passed"]
            t["failed_reloads"] += not ammo["passed"]
            markers.append("successful_reload" if ammo["passed"] else "failed_reload")
            if discretionary:
                markers.append("discretionary_reload")
            if (
                ammo["passed"]
                and game.active == actor
                and game.turn == side
                and any(
                    a["fighter"] == actor and a["kind"] in ("shoot", "blind_fire")
                    for a in game.legal_actions()
                )
            ):
                previous = side, actor
                t["successful_reloads_offering_immediate_shot"] += 1
                markers.append("reload_offering_immediate_shot")
        for label in markers:
            examples[role].setdefault(
                label,
                {
                    "arena": arena,
                    "seed": seed,
                    "reference_side": ref_side,
                    "decision": sequence,
                    "round": event["round"],
                    "action": action,
                    "ammo": ammo,
                    "choice_probability": next(c["probability"] for c in choices if c["action"] == action),
                },
            )
    result = 0 if game.winner is None else (1 if game.winner == ref_side else -1)
    return result, totals, examples


def group_job(job):
    arena, seeds, sides, reference, opponent, audit = job
    rows, metrics, seen = [], defaultdict(Counter), defaultdict(dict)
    for seed in seeds:
        results = []
        for side in sides:
            outcome, tallies, examples = battle(arena, seed, side, reference, opponent, audit)
            results.append(outcome)
            for role, counts_ in tallies.items():
                metrics[role].update(counts_)
            for role, items in examples.items():
                for k, item in items.items():
                    seen[role].setdefault(k, item)
        rows.append((arena, seed, *results))
    return rows, metrics, seen


def tournament(pool, reference, opponents, arenas, seed_base, count, sides, audit=False):
    jobs, labels = [], []
    for name, model in opponents.items():
        for i, arena in enumerate(arenas):
            start = seed_base + 10000 * i
            for j in range(0, count, 8):
                jobs.append(
                    (
                        arena,
                        range(start + j, min(start + j + 8, start + count)),
                        sides,
                        reference,
                        model,
                        audit,
                    )
                )
                labels.append(name)
    records, metrics, seen = (
        defaultdict(list),
        defaultdict(lambda: defaultdict(Counter)),
        defaultdict(lambda: defaultdict(dict)),
    )
    for key, (rows, tallies, examples) in zip(labels, run_tasks(pool, group_job, jobs)):
        records[key].extend(rows)
        for role, counts_ in tallies.items():
            metrics[key][role].update(counts_)
        for role, items in examples.items():
            for k, item in items.items():
                seen[key][role].setdefault(k, item)
    return records, metrics, seen


def fit(output, pool):
    runs = learn(pool)
    candidates = {g: average_weights([r.history[g] for r in runs]) for g in CANDIDATES}
    reference = average_weights([r.history[REFERENCE_EPOCH] for r in runs])
    rows, _, _ = tournament(pool, reference, candidates, CAL_MAPS, CAL_SEED, CAL_PAIRS, (0, 1))
    stats = {g: counts(flatten(rows[g])) for g in candidates}
    order = sorted(candidates, key=lambda g: 1 - stats[g]["reference_score_rate"])
    weak, strong = order[0], order[-1]

    def cal_gap(a, b):
        return min(
            stats[b]["opponent_win_rate"] - stats[a]["opponent_win_rate"],
            stats[a]["reference_score_rate"] - stats[b]["reference_score_rate"],
        )

    middle = max(order[1:-1], key=lambda g: (min(cal_gap(weak, g), cal_gap(g, strong)), -g))
    selected = {"rookie": weak, "veteran": strong}
    if min(cal_gap(weak, middle), cal_gap(middle, strong)) >= 0.1:
        selected["regular"] = middle
    save(
        output / "training.json",
        {
            "rules_version": 5,
            "features": FEATURES,
            "protocol_sha256": digest(PROTOCOL),
            "train_match_base": 211_000_000,
            "training_games": len(runs) * BATCH * 64,
            "calibration_match_base": CAL_SEED,
            "calibration_layouts": CAL_MAPS,
            "pairs_per_layout": CAL_PAIRS,
            "replicas": [
                {
                    "seed": s,
                    "layouts": [f"workshop-v1-{170100 + i * 3 + j}" for j in range(3)],
                    "trace": r.trace,
                    "candidate_weights": {g: r.history[g] for g in (*CANDIDATES, REFERENCE_EPOCH)},
                }
                for i, (s, r) in enumerate(zip(REPLICA_SEEDS, runs))
            ],
            "calibration": stats,
            "selection": {"reference": REFERENCE_EPOCH, **selected},
        },
    )
    policies = {"reference": {"generation": REFERENCE_EPOCH, "weights": reference}}
    policies.update({k: {"generation": g, "weights": candidates[g]} for k, g in selected.items()})
    save(
        output / "policies.json",
        {
            "format": 1,
            "rules_version": 5,
            "features": FEATURES,
            "policies": policies,
            "training_sha256": digest(output / "training.json"),
            "protocol_sha256": digest(PROTOCOL),
        },
    )
    print("Frozen", selected, digest(output / "policies.json"), flush=True)


def samples(rows, fn):
    by_map = defaultdict(list)
    for a, _, *outcomes in rows:
        by_map[a].append(sum(fn(v) for v in outcomes) / len(outcomes))
    return by_map


def estimate(grouped):
    layouts = list(grouped)
    n = len(grouped[layouts[0]])
    rng = Random(51713)
    draws = []
    for _ in range(2000):
        total = 0.0
        for a in rng.choices(layouts, k=len(layouts)):
            total += sum(rng.choices(grouped[a], k=n))
        draws.append(total / (len(layouts) * n))
    draws.sort()
    return {
        "estimate": sum(map(sum, grouped.values())) / (len(layouts) * n),
        "ci95": [draws[49], draws[1949]],
    }


def difference(work, low, high, metric):
    pairs = {
        a: [v - u for u, v in zip(vals, work[high][metric][a], strict=True)]
        for a, vals in work[low][metric].items()
    }
    stats = estimate(pairs)
    return {"difference": stats["estimate"], "ci95": stats["ci95"]}


def ammunition(t):
    offered = t["decisions_offering_reload"]
    return {
        **t,
        "mean_reload_probability_when_offered": t["sum_reload_probability"] / offered if offered else None,
        "mean_reload_probability_when_offered_zero_ammo_weights": t["sum_masked_reload_probability"] / offered
        if offered
        else None,
    }


def evaluate(output, pool):
    models = load_policies(output / "policies.json", rules_version=5)
    pack = json.loads((output / "policies.json").read_text())
    if pack["protocol_sha256"] != digest(PROTOCOL) or pack["training_sha256"] != digest(
        output / "training.json"
    ):
        raise ValueError("Training pack and frozen protocol differ")
    opponents = {k: v for k, v in models.items() if k != "reference"}
    rows, metrics, _ = tournament(
        pool, models["reference"], opponents, TEST_MAPS, TEST_SEED, TEST_PAIRS, (0, 1), True
    )
    report = {
        "rules_version": 5,
        "policy_file_sha256": digest(output / "policies.json"),
        "protocol_sha256": digest(PROTOCOL),
        "arenas": TEST_MAPS,
        "seed_base": TEST_SEED,
        "pairs_per_arena": TEST_PAIRS,
        "fixture_rule": "seed_base + 10000 * layout index + pair index; Reference plays both sides",
        "interval_method": "Resample mirrored workshop layouts then matched side-swapped seeds within layout. Percentile 95% interval.",
        "outcome_codes": ["reference win +1", "draw 0", "reference loss -1"],
        "opponents": {},
    }
    work = {}
    for key, result in rows.items():
        stats = counts(flatten(result))
        work[key] = {
            m: samples(result, fn)
            for m, fn in (
                ("reference_win_rate", lambda x: x == 1),
                ("opponent_win_rate", lambda x: x == -1),
                ("reference_score_rate", lambda x: (1 + x) / 2),
                ("opponent_score_rate", lambda x: (1 - x) / 2),
            )
        }
        for m, values in work[key].items():
            val = estimate(values)
            stats[m] = val["estimate"]
            stats[m + "_ci95"] = val["ci95"]
        stats["side_swapped_outcomes"] = by_arena(result)
        stats["by_arena"] = {a: counts(flatten([r for r in result if r[0] == a])) for a in TEST_MAPS}
        stats["by_reference_side"] = [counts([r[i] for r in result]) for i in (2, 3)]
        stats["ammunition"] = {role: ammunition(t) for role, t in metrics[key].items()}
        report["opponents"][key] = stats
    win = difference(work, "rookie", "veteran", "opponent_win_rate")
    score = difference(work, "rookie", "veteran", "opponent_score_rate")
    report["veteran_minus_rookie_opponent_win_rate"] = win
    report["veteran_minus_rookie_opponent_score_rate"] = score
    report["rookie_minus_veteran_reference_win_rate"] = difference(
        work, "veteran", "rookie", "reference_win_rate"
    )
    report["rookie_minus_veteran_reference_score_rate"] = difference(
        work, "veteran", "rookie", "reference_score_rate"
    )
    checks = {
        "tier_win_gap": win["difference"] >= 0.15 and win["ci95"][0] >= 0.08,
        "tier_score_gap": score["difference"] >= 0.10 and score["ci95"][0] > 0,
    }
    adjacent = {}
    if "regular" in opponents:
        for low, high in (("rookie", "regular"), ("regular", "veteran")):
            for metric in ("opponent_win_rate", "opponent_score_rate"):
                label = high + "_minus_" + low + "_" + metric
                d = difference(work, low, high, metric)
                adjacent[label] = d
                checks[label] = d["difference"] >= 0.05 and d["ci95"][0] > 0
    v = metrics["veteran"]["opponent"]
    checks["veteran_discretionary_reloads"] = v["discretionary_reloads"] >= 50
    checks["veteran_reload_then_shots"] = v["immediate_shots_after_reload"] >= 15
    report["release_gate"] = {
        "passed": all(checks.values()),
        "checks": checks,
        "adjacent_contrasts": adjacent,
    }
    save(output / "evaluation.json", report)
    live, live_stats, examples = tournament(
        pool, models["reference"], opponents, ("demo",), DEMO_SEED, DEMO_GAMES, (0,), True
    )
    demo = {
        "rules_version": 5,
        "policy_file_sha256": report["policy_file_sha256"],
        "arena": "demo",
        "reference_side": 0,
        "first_seed": DEMO_SEED,
        "consecutive_seeds": DEMO_GAMES,
        "examples": "First event per category in ascending seed/decision order.",
        "opponents": {
            k: {
                **counts([r[2] for r in result]),
                "ammunition": {role: ammunition(t) for role, t in live_stats[k].items()},
                "examples": examples[k],
            }
            for k, result in live.items()
        },
    }
    save(output / "demo-audit.json", demo)
    for k, s in report["opponents"].items():
        print(k, s["reference_losses"], s["draws"], s["reference_wins"], "opponent W/D/L")
    print("Release gate", report["release_gate"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "evaluate", "run"))
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=4)
    parser.add_argument("--output", type=Path, default=ARTIFACTS / "v5")
    args = parser.parse_args()

    def run(pool):
        if args.stage in ("fit", "run"):
            fit(args.output, pool)
        if args.stage in ("evaluate", "run"):
            evaluate(args.output, pool)

    if args.workers == 1:
        run(None)
    else:
        with ProcessPoolExecutor(
            max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")
        ) as pool:
            run(pool)
