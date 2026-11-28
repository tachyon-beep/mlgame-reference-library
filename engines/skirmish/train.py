"""Train, calibrate, and evaluate gang policy checkpoints using only the standard library."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
import multiprocessing
from pathlib import Path
from random import Random

from engine import EVAL_ARENAS, FEATURE_NAMES, Game, RULES_VERSION, TRAIN_ARENAS
from policy import ARTIFACTS, choose, load_policies

TRAIN_SEED = 73012
TRAIN_FIXTURE_SEED = 41_000_000
CALIBRATION_SEED = 51_000_000
EVALUATION_SEED = 61_000_000
DEMO_AUDIT_SEED = 71_000_000
DEMO_AUDIT_GAMES = 96
GENERATIONS = 24
CANDIDATE_GENERATIONS = (1, 2, 4, 6, 8, 12, 16, 20, 24)
REFERENCE_GENERATION = 3
DIRECTIONS = 16
PAIRS_PER_DIRECTION = 4
CALIBRATION_PAIRS_PER_ARENA = 40
EVALUATION_PAIRS_PER_ARENA = 96


# Per-match presence and total counts have different denominators. Keep both so
# a tier that aims fifty times and fires once is visible in the audit.
AUDITED_EVENTS = (
    "stairs", "ladder", "hold_entire_activation", "move", "aim", "aimed_shot",
    "move_offering_shot", "move_followed_by_shot", "aim_offering_shot", "aim_followed_by_shot",
    "stand_up", "blind_fire", "pin_surviving_target", "crawl", "shot_serious_injury",
    "recover", "recover_assisted", "choose_injury", "recovery_resolved",
    "recovery_flesh_wound", "recovery_serious_injury", "recovery_out_of_action", "recovery_removed",
)


class MatchAudit:
    def __init__(self, seed):
        self.seed = seed
        self.sequence = 0
        self.counts = [Counter(), Counter()]
        self.examples = [{}, {}]
        self.previous = None

    def record(self, game, action, event, beginning_activation):
        self.sequence += 1
        side, actor, kind = event["team"], action["fighter"], action["kind"]

        def note(label, team=side):
            self.counts[team][label] += 1
            self.examples[team].setdefault(label, {"seed": self.seed, "decision": self.sequence,
                                                   "round": event["round"], "action": action})

        if self.previous is not None:
            prev_side, prev_actor, prev_kind = self.previous
            if side == prev_side and actor == prev_actor and kind in ("shoot", "blind_fire"):
                note(prev_kind + "_followed_by_shot")
        self.previous = None
        if kind in ("aim", "move", "stand_up", "blind_fire", "crawl", "recover", "choose_injury"):
            note(kind)
        if kind in ("aim", "move") and game.active == actor and game.turn == side:
            if any(a["kind"] in ("shoot", "blind_fire") and a["fighter"] == actor for a in game.legal_actions()):
                note(kind + "_offering_shot")
                self.previous = side, actor, kind
        if event["route"] in ("stairs", "ladder"):
            note(event["route"])
        if beginning_activation and kind == "hold":
            note("hold_entire_activation")
        if event.get("aimed_shot"):
            note("aimed_shot")
        if event.get("pinned") is not None and game.fighters[event["pinned"]]["pinned"]:
            note("pin_surviving_target")
        if kind == "recover" and action["target"] is not None:
            note("recover_assisted")
        for injury in event["injuries"]:
            if injury["source"] == "shot" and injury["result"] == "serious_injury":
                note("shot_serious_injury")
            if injury["source"] == "recovery" and injury["chosen"] is not None:
                patient_side = game.fighters[injury["fighter"]]["team"]
                note("recovery_resolved", patient_side)
                note("recovery_" + injury["result"], patient_side)
                if injury["removed"]:
                    note("recovery_removed", patient_side)


def play(arena, seed, left, right, left_side, audit=None):
    game = Game(arena=arena, seed=seed)
    policies = (left, right) if left_side == 0 else (right, left)
    # The environment and both gang policies have independent random streams.
    # Comparing two checkpoints on the same side shares dice and sampler seeds.
    agents = (Random(seed * 8 + 1), Random(seed * 8 + 2))
    while not game.done:
        side = game.turn
        action = choose(game, policies[side], agents[side])
        beginning_activation = game.active is None
        event = game.step(action)
        if audit is not None:
            audit.record(game, action, event, beginning_activation)
    if game.winner is None:
        return 0
    return 1 if game.winner == left_side else -1


def play_block(task):
    left, right, fixtures = task
    return [(arena, seed, play(arena, seed, left, right, 0), play(arena, seed, left, right, 1))
            for arena, seed in fixtures]


def blocks(tasks, workers):
    if workers is None:
        return list(map(play_block, tasks))
    return list(workers.map(play_block, tasks))


def outcome_mean(rows):
    return sum(a + b for _, _, a, b in rows) / (2 * len(rows))


def learn(executor):
    """Antithetic parameter search with side-swapped games and a terminal-only objective."""
    rng = Random(TRAIN_SEED)
    weights = [0.0] * len(FEATURE_NAMES)
    history = [list(weights)]
    trace = []
    for generation in range(1, GENERATIONS + 1):
        directions = [[rng.gauss(0, 1) for _ in weights] for _ in range(DIRECTIONS)]
        tasks = []
        for direction in directions:
            # Each +/- comparison shares the opponent, arena, seed and both starting sides.
            opponent = rng.choice(history)
            fixtures = [(rng.choice(TRAIN_ARENAS), TRAIN_FIXTURE_SEED + rng.randrange(1_000_000))
                        for _ in range(PAIRS_PER_DIRECTION)]
            for sign in (1, -1):
                candidate = [w + sign * 1.15 * d for w, d in zip(weights, direction)]
                tasks.append((candidate, opponent, fixtures))
        scores = [outcome_mean(rows) for rows in blocks(tasks, executor)]
        contrasts = [upper - lower for upper, lower in zip(scores[::2], scores[1::2])]
        gradient = [sum(diff * direction[i] for diff, direction in zip(contrasts, directions))
                    for i in range(len(weights))]
        norm = math.sqrt(sum(g * g for g in gradient))
        if norm:
            weights = [w + 1.05 * g / norm for w, g in zip(weights, gradient)]
        history.append(list(weights))
        trace.append({"generation": generation, "mean_probe_return": sum(scores) / len(scores),
                      "contrast_norm": norm, "weights": list(weights)})
        print(f"Generation {generation}/{GENERATIONS}", flush=True)
    return history, trace


def fixtures(arenas, seed_base, pairs_per_arena):
    return [(arena, seed_base + arena_index * 10_000 + offset)
            for arena_index, arena in enumerate(arenas) for offset in range(pairs_per_arena)]


def run_tournament(reference, opponents, schedule, executor):
    # Small tasks keep worker utilization high even with only two opponents.
    tasks, keys = [], []
    for name, weights in opponents.items():
        for start in range(0, len(schedule), 4):
            tasks.append((reference, weights, schedule[start:start + 4]))
            keys.append(name)
    rows = defaultdict(list)
    for name, result in zip(keys, blocks(tasks, executor)):
        rows[name].extend(result)
    return dict(rows)


def counts(outcomes):
    w = outcomes.count(1)
    d = outcomes.count(0)
    l = outcomes.count(-1)
    return {"games": len(outcomes), "reference_wins": w, "draws": d,
            "reference_losses": l, "opponent_win_rate": l / len(outcomes), "reference_win_rate": w / len(outcomes),
            "reference_score_rate": (w + 0.5 * d) / len(outcomes)}


def flatten(rows):
    return [outcome for _, _, a, b in rows for outcome in (a, b)]


def calibrate(history, executor):
    reference = history[REFERENCE_GENERATION]
    schedule = fixtures(TRAIN_ARENAS, CALIBRATION_SEED, CALIBRATION_PAIRS_PER_ARENA)
    candidates = {g: history[g] for g in CANDIDATE_GENERATIONS}
    records = run_tournament(reference, candidates, schedule, executor)
    summaries = {g: counts(flatten(rows)) for g, rows in records.items()}
    ranked = sorted(summaries, key=lambda g: summaries[g]["reference_score_rate"], reverse=True)
    weak, strong = ranked[0], ranked[-1]
    selected = {"reference": REFERENCE_GENERATION, "rookie": weak, "veteran": strong}
    midpoint = (summaries[weak]["opponent_win_rate"] + summaries[strong]["opponent_win_rate"]) / 2
    medium = min(ranked[1:-1], key=lambda g: abs(summaries[g]["opponent_win_rate"] - midpoint))

    def gap(first, second):
        return min(summaries[second]["opponent_win_rate"] - summaries[first]["opponent_win_rate"],
                   summaries[first]["reference_score_rate"] - summaries[second]["reference_score_rate"])
    if gap(weak, medium) >= 0.12 and gap(medium, strong) >= 0.12:
        selected["regular"] = medium
    return selected, summaries


def by_arena(rows):
    result = defaultdict(list)
    for arena, seed, a, b in rows:
        result[arena].append((seed, a, b))
    return result


def confidence(paired_values):
    """Stratified paired-seed bootstrap. Layouts are fixed; both side swaps stay together."""
    rng = Random(96319)
    n = sum(len(values) for values in paired_values.values())
    rates = []
    for _ in range(2000):
        total = sum(sum(rng.choices(values, k=len(values))) for values in paired_values.values())
        rates.append(total / n)
    rates.sort()
    return [rates[49], rates[1949]]


def evaluation(models, executor, model_sha):
    opponents = {key: weights for key, weights in models.items() if key != "reference"}
    schedule = fixtures(EVAL_ARENAS, EVALUATION_SEED, EVALUATION_PAIRS_PER_ARENA)
    results = run_tournament(models["reference"], opponents, schedule, executor)
    report = {"rules_version": RULES_VERSION, "policy_file_sha256": model_sha, "arenas": list(EVAL_ARENAS),
              "seed_base": EVALUATION_SEED, "pairs_per_arena": EVALUATION_PAIRS_PER_ARENA,
              "fixture_rule": "seed_base + 10000 * arena_index + pair_index; reference plays both sides",
              "interval_method": "95% percentile bootstrap within each held-out layout, resampling seed pairs together",
              "outcome_codes": ["reference win +1", "draw 0", "reference loss -1"],
              "opponents": {}}
    win_samples = {}
    opponent_win_samples = {}
    score_samples = {}
    for key, rows in results.items():
        stats = counts(flatten(rows))
        arena_rows = by_arena(rows)
        win_samples[key] = {arena: [(int(a == 1) + int(b == 1)) / 2 for _, a, b in pairs]
                            for arena, pairs in arena_rows.items()}
        opponent_win_samples[key] = {arena: [(int(a == -1) + int(b == -1)) / 2 for _, a, b in pairs]
                                     for arena, pairs in arena_rows.items()}
        score_samples[key] = {arena: [(2 + a + b) / 4 for _, a, b in pairs]
                              for arena, pairs in arena_rows.items()}
        stats["opponent_win_rate_ci95"] = confidence(opponent_win_samples[key])
        stats["reference_score_rate_ci95"] = confidence(score_samples[key])
        stats["reference_win_rate_ci95"] = confidence(win_samples[key])
        stats["by_arena"] = {arena: counts([v for _, a, b in pairs for v in (a, b)])
                             for arena, pairs in arena_rows.items()}
        stats["by_reference_side"] = [counts([row[i] for row in rows]) for i in (2, 3)]
        stats["side_swapped_outcomes"] = arena_rows
        report["opponents"][key] = stats
    def paired_difference(samples, first, second):
        pairs = {arena: [a - b for a, b in zip(samples[first][arena], samples[second][arena])]
                 for arena in EVAL_ARENAS}
        diff = sum(sum(values) for values in pairs.values()) / sum(len(v) for v in pairs.values())
        return {"difference": diff, "ci95": confidence(pairs)}

    report["rookie_minus_veteran_reference_win_rate"] = paired_difference(win_samples, "rookie", "veteran")
    report["veteran_minus_rookie_opponent_win_rate"] = paired_difference(opponent_win_samples, "veteran", "rookie")
    report["rookie_minus_veteran_reference_score_rate"] = paired_difference(score_samples, "rookie", "veteran")
    return report


def audit_demo(models, model_sha):
    """Audit the fixed live deployment with reference on side 0 after freezing all weights."""
    report = {"rules_version": RULES_VERSION, "policy_file_sha256": model_sha, "arena": "demo", "reference_side": 0,
              "first_seed": DEMO_AUDIT_SEED, "consecutive_seeds": DEMO_AUDIT_GAMES,
              "metric": "For each gang: match counts, event counts, and conditional action frequencies. Pin counts a newly pinned target still pinned after this shot. Shot-caused serious injury is attributed to the shooter; resolved recovery outcomes to the patient.",
              "follow_through_definition": "A move or aim offers a shot when its fighter can immediately fire in the same activation. Follow-through requires that shot as the very next decision. The opportunity ratio is null if no shot was offered.",
              "recovery_definition": "One resolved test per patient after any die choice. A flesh wound can also remove a patient at zero toughness. Removed counts all recovery deaths regardless of die face.",
              "example_selection": "First occurrence, in ascending seed and decision order, from the frozen-model audit.",
              "opponents": {}}
    for key, opponent in models.items():
        if key == "reference":
            continue
        usage = [Counter(dict.fromkeys(AUDITED_EVENTS, 0)) for _ in range(2)]
        totals = [Counter(dict.fromkeys(AUDITED_EVENTS, 0)) for _ in range(2)]
        examples = [{}, {}]
        outcomes = []
        for seed in range(DEMO_AUDIT_SEED, DEMO_AUDIT_SEED + DEMO_AUDIT_GAMES):
            audit = MatchAudit(seed)
            outcomes.append(play("demo", seed, models["reference"], opponent, 0, audit))
            for side in (0, 1):
                usage[side].update(audit.counts[side].keys())
                totals[side].update(audit.counts[side])
                for mechanic, first_seen in audit.examples[side].items():
                    examples[side].setdefault(mechanic, first_seen)
        stats = counts(outcomes)
        stats["games_using_action"] = dict(zip(("reference", "opponent"), usage))
        stats["event_totals"] = dict(zip(("reference", "opponent"), totals))
        stats["examples"] = dict(zip(("reference", "opponent"), examples))
        stats["follow_through"] = {}
        for role, counter in stats["event_totals"].items():
            stats["follow_through"][role] = {}
            for kind in ("move", "aim"):
                offers = counter[kind + "_offering_shot"]
                shots = counter[kind + "_followed_by_shot"]
                stats["follow_through"][role][kind] = {
                    "actions": counter[kind], "offered_shot": offers, "followed_by_shot": shots,
                    "fraction_of_actions": shots / counter[kind] if counter[kind] else None,
                    "fraction_of_offers": shots / offers if offers else None,
                }
        report["opponents"][key] = stats
    return report


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def run(output, evaluate_only, executor):
    if RULES_VERSION != 3:
        raise ValueError("This training protocol requires version 3 of the demo rules")
    if set(TRAIN_ARENAS) & set(EVAL_ARENAS) or "demo" in set(TRAIN_ARENAS) | set(EVAL_ARENAS):
        raise ValueError("Training, evaluation, and demo arenas must be disjoint")
    model_path = output / "policies.json"
    if not evaluate_only:
        history, trace = learn(executor)
        selected, summaries = calibrate(history, executor)
        save(output / "training.json", {
            "rules_version": RULES_VERSION, "features": list(FEATURE_NAMES),
            "method": "Antithetic episodic parameter search against previous checkpoints; terminal returns win +1 / draw 0 / loss -1.",
            "selection": "Reference generation fixed before training. Rank candidates on fresh training-layout seeds by reference score (half credit for draws). Include a middle tier only with 12 percentage points between adjacent opponent win and score rates on calibration fixtures.",
            "train_seed": TRAIN_SEED, "training_fixture_seed_range": [TRAIN_FIXTURE_SEED, TRAIN_FIXTURE_SEED + 999999],
            "arenas": list(TRAIN_ARENAS), "generations": GENERATIONS,
            "directions": DIRECTIONS, "side_swapped_pairs_per_direction": PAIRS_PER_DIRECTION,
            "training_games": GENERATIONS * DIRECTIONS * PAIRS_PER_DIRECTION * 4,
            "calibration_seed_base": CALIBRATION_SEED, "calibration_pairs_per_arena": CALIBRATION_PAIRS_PER_ARENA,
            "trace": trace, "calibration": summaries, "selected_generations": selected,
        })
        save(model_path, {"format": 1, "rules_version": RULES_VERSION, "features": list(FEATURE_NAMES),
                          "policies": {key: {"generation": g, "weights": history[g]} for key, g in selected.items()}})
        print("Selected generations", selected, flush=True)
    digest = hashlib.sha256(model_path.read_bytes()).hexdigest()
    models = load_policies(model_path)
    report = evaluation(models, executor, digest)
    save(output / "demo-audit.json", audit_demo(models, digest))
    save(output / "evaluation.json", report)
    for key, item in report["opponents"].items():
        print(key, item["reference_wins"], item["draws"], item["reference_losses"], item["reference_win_rate_ci95"])
    print("Paired opponent win-rate difference", report["veteran_minus_rookie_opponent_win_rate"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=ARTIFACTS)
    parser.add_argument("--evaluate-only", action="store_true", help="evaluate an existing policies.json")
    options = parser.parse_args()
    if options.workers < 1:
        parser.error("--workers must be positive")
    if options.workers == 1:
        run(options.output, options.evaluate_only, None)
    else:
        with ProcessPoolExecutor(max_workers=options.workers, mp_context=multiprocessing.get_context("spawn")) as executor:
            run(options.output, options.evaluate_only, executor)
