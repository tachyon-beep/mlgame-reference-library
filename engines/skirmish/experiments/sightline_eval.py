"""Release evaluation for opt-in finite-cylinder sight rules (v4), using the shipped v3 weights."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import copy
import hashlib
import json
import multiprocessing
from pathlib import Path
from random import Random

from engine import Game
from policy import ARTIFACTS, choose, load_policies
from train import by_arena, confidence, counts, flatten, save


ARENAS = ("relay", "spillway", "cistern", "hoist")
SEED_BASE = 181_000_000
PAIRS_PER_ARENA = 96
DEMO_SEED = 191_000_000
DEMO_GAMES = 192
WEIGHTS_SHA = "c3e58429c69c1e9247017ceb6c917b729251d3cbd9cac94f054ca1571c2fae1b"
PURPOSE = "The unchanged shipped v3 Reference, Rookie and Veteran weights play under v4 sight rules; this release runs no training or checkpoint selection."


def lanes(arena):
    v3 = Game(arena, 0, rules_version=3).map
    v4 = Game(arena, 0, rules_version=4).map
    if v3.nodes != v4.nodes or v3.edges != v4.edges or v3.pillars != v4.pillars or v3.starts != v4.starts:
        raise ValueError(f"Physical setup differs on {arena}")
    old = {(a, b) for a, targets in v3.hit.items() for b in targets}
    new = {(a, b) for a, targets in v4.hit.items() for b in targets}
    return {"newly_blocked_directed": sorted(old - new), "newly_open_directed": sorted(new - old),
            "changed_undirected": len({tuple(sorted(edge)) for edge in (old ^ new)})}


def shots(actions):
    return {(a["fighter"], a["kind"], a["target"]) for a in actions if a["kind"] in ("shoot", "blind_fire")}


def play_version(arena, seed, ref_side, models, version):
    game = Game(arena, seed, rules_version=version)
    teams = models if ref_side == 0 else models[::-1]
    rngs = (Random(seed * 8 + 1), Random(seed * 8 + 2))
    old_map = Game(arena, seed, rules_version=3).map if version == 4 else None
    history = []
    totals = Counter()
    example = None
    while not game.done:
        if old_map is not None:
            # Ask the legacy sight table about the exact current v4 position.
            # No simulation is advanced and the shadow's legal-action cache is private.
            shadow = copy(game)
            shadow.rules_version, shadow.map = 3, old_map
            shadow._actions = None
            old = shots(shadow.legal_actions())
            new = shots(game.legal_actions())
            totals["decisions"] += 1
            totals["states_with_a_shot_under_either_rule"] += bool(old or new)
            if old != new:
                totals["states_with_changed_legal_shots"] += 1
                if example is None:
                    def describe(changes):
                        return [{"fighter": a, "kind": kind, "target": b, "from": game.fighters[a]["node"],
                                 "to": game.fighters[b]["node"]} for a, kind, b in sorted(changes)]
                    example = {"arena": arena, "seed": seed, "reference_side": ref_side,
                               "decision": len(history) + 1, "round": game.round,
                               "newly_blocked": describe(old - new), "newly_opened": describe(new - old)}
        team = game.turn
        action = choose(game, teams[team], rngs[team])
        history.append((action["fighter"], action["kind"], action["target"]))
        game.step(action)
    result = 0 if game.winner is None else (1 if game.winner == ref_side else -1)
    return result, history, totals, example


def block(job):
    arena, seeds, sides, models = job
    records = []
    totals = Counter(dict.fromkeys(("decisions", "states_with_a_shot_under_either_rule",
                                    "states_with_changed_legal_shots", "games", "games_with_changed_legal_shots",
                                    "games_with_changed_action_sequence", "games_with_changed_winner_or_draw"), 0))
    example = None
    for seed in seeds:
        old_rows, new_rows = [], []
        for side in sides:
            old, old_trace, _, _ = play_version(arena, seed, side, models, 3)
            new, new_trace, states, first = play_version(arena, seed, side, models, 4)
            old_rows.append(old)
            new_rows.append(new)
            totals.update(states)
            totals["games"] += 1
            totals["games_with_changed_legal_shots"] += first is not None
            totals["games_with_changed_action_sequence"] += old_trace != new_trace
            totals["games_with_changed_winner_or_draw"] += old != new
            if example is None and first:
                example = first
        records.append((arena, seed, old_rows, new_rows))
    return records, totals, example


def rate_samples(rows, outcome):
    groups = defaultdict(list)
    for arena, _, *pair in rows:
        groups[arena].append(sum(outcome(v) for v in pair) / len(pair))
    return groups


def version_stats(rows, detailed):
    summary = counts([v for row in rows for v in row[2:]])
    if detailed:
        summary["side_swapped_outcomes"] = by_arena(rows)
        summary["by_arena"] = {a: counts(flatten([r for r in rows if r[0] == a])) for a in ARENAS}
        summary["by_reference_side"] = [counts([row[i] for row in rows]) for i in (2, 3)]
    for key, outcome in (("reference_win_rate", lambda x: x == 1), ("opponent_win_rate", lambda x: x == -1),
                         ("reference_score_rate", lambda x: (1 + x) / 2)):
        summary[key + "_ci95"] = confidence(rate_samples(rows, outcome))
    return summary


def paired(first, second):
    if first.keys() != second.keys():
        raise ValueError("Delta layout mismatch")
    subs = {arena: [a - b for a, b in zip(first[arena], second[arena], strict=True)] for arena in first}
    return {"difference": sum(sum(s) for s in subs.values()) / sum(map(len, subs.values())),
            "ci95": confidence(subs)}


def contrast(rows, detailed=False):
    v3 = [(a, seed, *old) for a, seed, old, _ in rows]
    v4 = [(a, seed, *new) for a, seed, _, new in rows]
    result = {"v3": version_stats(v3, False), "v4": version_stats(v4, False)}
    for field, fn in (("opponent_win_rate", lambda x: x == -1), ("opponent_score_rate", lambda x: (1-x)/2),
                      ("draw_rate", lambda x: x == 0)):
        result[field + "_delta"] = paired(rate_samples(v4, fn), rate_samples(v3, fn))
    if detailed:
        result["by_arena"] = {a: {"v3": counts(flatten([r for r in v3 if r[0] == a])),
                                  "v4": counts(flatten([r for r in v4 if r[0] == a]))} for a in ARENAS}
    return result


def run(output, pool):
    models = load_policies()
    model_file = ARTIFACTS / "policies.json"
    model_sha = hashlib.sha256(model_file.read_bytes()).hexdigest()
    if model_sha != WEIGHTS_SHA or json.loads(model_file.read_text())["rules_version"] != 3:
        raise ValueError("This release evaluation uses unchanged v3-trained weights")
    jobs, labels = [], []
    terrain = {a: lanes(a) for a in (*ARENAS, "demo")}
    for key, candidate in models.items():
        if key == "reference":
            continue
        match = (models["reference"], candidate)
        for ix, arena in enumerate(ARENAS):
            base = SEED_BASE + ix * 10_000
            for i in range(0, PAIRS_PER_ARENA, 8):
                jobs.append((arena, range(base + i, base + i + 8), (0, 1), match))
                labels.append(key)
        for i in range(0, DEMO_GAMES, 8):
            jobs.append(("demo", range(DEMO_SEED + i, DEMO_SEED + i + 8), (0,), match))
            labels.append(key)
    records, counters, examples = defaultdict(list), defaultdict(Counter), {}
    for key, (rows, counts_, sample) in zip(labels, map(block, jobs) if pool is None else pool.map(block, jobs)):
        arena = rows[0][0]
        records[key].extend(rows)
        counters[key, arena].update(counts_)
        if sample:
            examples.setdefault((key, arena), sample)
    release = {"rules_version": 4, "weights_trained_rules_version": 3, "policy_file_sha256": model_sha,
               "purpose": PURPOSE, "arenas": list(ARENAS), "seed_base": SEED_BASE, "pairs_per_arena": PAIRS_PER_ARENA,
               "fixture_rule": "seed_base + 10000 * arena_index + pair_index; reference plays both sides",
               "interval_method": "95% percentile bootstrap of matched seed pairs within each fixed layout",
               "outcome_codes": ["reference win +1", "draw 0", "reference loss -1"], "opponents": {}}
    delta = {"versions": [3,4], "policy_file_sha256": model_sha, "purpose": PURPOSE, "lanes": terrain,
             "demo_fixture": {"first_seed": DEMO_SEED, "games_per_tier_per_version": DEMO_GAMES, "reference_side": 0},
             "legal_shot_measurement": "At every v4 decision, query v3 and v4 legal shots on the same state and acting gang. Count each decision once.",
             "version_contrast": "v4 minus v3 on matched arena, seed, policies and starting side. Both sides stay together in each held-out seed-pair bootstrap. Fixed demo bootstraps its single-side seeds.",
             "opponents": {}}
    all_held = {}
    for key, rows in records.items():
        held = [r for r in rows if r[0] != "demo"]
        demo = [r for r in rows if r[0] == "demo"]
        v4 = [(a, s, *new) for a, s, _, new in held]
        all_held[key] = v4
        release["opponents"][key] = version_stats(v4, True)
        measurements = {}
        for arena in (*ARENAS, "demo"):
            values = counters[key,arena]
            if terrain[arena]["changed_undirected"] == 0 and values["games_with_changed_action_sequence"]:
                raise ValueError(f"Trajectories diverged on negative control {arena}")
            measurements[arena] = {**values, "first_example": examples.get((key, arena))}
        delta["opponents"][key] = {"held_out": contrast(held, True), "fixed_demo": contrast(demo),
                                   "trajectory_and_shot_counts": measurements}
    for name, first, second, fn in (
        ("rookie_minus_veteran_reference_win_rate","rookie","veteran",lambda v:v==1),
        ("veteran_minus_rookie_opponent_win_rate","veteran","rookie",lambda v:v==-1),
        ("rookie_minus_veteran_reference_score_rate","rookie","veteran",lambda v:(1+v)/2)):
        release[name] = paired(rate_samples(all_held[first],fn),rate_samples(all_held[second],fn))
    save(output / "evaluation-v4.json", release)
    save(output / "sightline-v4.json", delta)
    for key, stats in release["opponents"].items():
        print(key, stats["reference_losses"], "opponent wins;", stats["draws"], "draws;",
              stats["reference_wins"], "reference wins in", stats["games"], "v4 games")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ARTIFACTS)
    parser.add_argument("--workers", type=int, choices=range(1,9), default=4)
    args = parser.parse_args()
    if args.workers == 1:
        run(args.output,None)
    else:
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")) as executor:
            run(args.output,executor)
