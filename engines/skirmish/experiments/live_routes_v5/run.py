"""Audit route choices and three calibrated tiers. --inspect isolates one fixed-board seed."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
import hashlib
import json
from math import ceil
import multiprocessing
from pathlib import Path
from random import Random
from statistics import stdev
from urllib.parse import urlencode, urlsplit, urlunsplit

from calibrated_lineup import load_lineup, POLICIES_SHA256
from demo import Match, verify_replay
from engine import Game
from policy import choose, decision

HERE = Path(__file__).resolve().parent
FIRST = 641000000
N = 384
TIERS = ("rookie", "regular", "veteran")
PAIRS = (("rookie", "regular"), ("regular", "veteran"))
ROUTES = ("stairs", "ladder", "flat", "hold", "other")
VERTICAL = {"stairs", "ladder"}
SOURCES = ("normal", "game", "reference", "opponent")
PROTOCOL = "3484ce3f25016bed3010f280971ae59949b7baa8e8a0a0f242fc13f81f361afb"
PACK = "5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache
def models():
    if sha(HERE / "protocol.rst") != PROTOCOL or POLICIES_SHA256 != PACK:
        raise ValueError("Frozen design or checkpoints differ")
    return load_lineup()[0]


def category(game, action):
    if action["kind"] in ("move", "crawl"):
        source = game.fighters[action["fighter"]]["node"]
        route = game.map.routes[source][action["target"]]
        return "flat" if route == "walk" else route
    return "hold" if action["kind"] == "hold" else "other"


def score_state(game, rng):
    record = {}
    for tier in TIERS:
        copy = Random(0)
        copy.setstate(rng.getstate())
        selected, choices = decision(game, models()[tier], copy)
        mass = Counter()
        for item in choices:
            mass[category(game, item["action"])] += item["probability"]
        record[tier] = {"mass": dict(mass), "selected": category(game, selected), "action": selected}
    return record


def play(seed, seat, tier, source):
    env_seed = seed + 10_000_000 if source == "game" else seed
    game = Game("demo", env_seed, rules_version=5)
    rngs = []
    for side in (0, 1):
        offset = (
            20_000_000
            if source == "reference" and side == seat
            else 30_000_000
            if source == "opponent" and side != seat
            else 0
        )
        rngs.append(Random((seed + offset) * 8 + 1 + side))
    first = "none"
    trace = []
    state = None
    count = 0
    while not game.done:
        count += 1
        side = game.turn
        if state is None and source == "normal" and tier == "regular" and side != seat:
            cats = {category(game, a) for a in game.legal_actions()}
            if cats & VERTICAL and cats - VERTICAL:
                state = {"decision": count, "round": game.round, "predictions": score_state(game, rngs[side])}
        a = choose(game, models()["reference" if side == seat else tier], rngs[side])
        if state and state["decision"] == count and a != state["predictions"]["regular"]["action"]:
            raise ValueError("Same-state rescoring altered the live sampled action")
        cat = category(game, a)
        if side != seat and first == "none" and cat in VERTICAL:
            first = cat
        if source == "normal" and seat == 0:
            trace.append((a, cat, side, game.round))
        game.step(a)
    result = "D" if game.winner is None else "L" if game.winner == seat else "W"
    return first, result, trace, state


def one_seed(seed):
    rows = []
    probes = []
    examples = []
    for seat in (0, 1):
        runs = {}
        for tier in TIERS:
            row = {"seed": seed, "reference_seat": seat, "tier": tier}
            for source in SOURCES:
                route, result, trace, state = play(seed, seat, tier, source)
                row[source] = route
                if source == "normal":
                    row["opponent_result"] = result
                    runs[tier] = trace
                    if state:
                        probes.append((seat, state))
            rows.append(row)
        if seat == 0:
            for a, b in PAIRS:
                for d, (x, y) in enumerate(zip(runs[a], runs[b]), 1):
                    if x[0] == y[0]:
                        continue
                    if (
                        x[2] == y[2] == 1
                        and x[0]["fighter"] == y[0]["fighter"]
                        and x[1] != y[1]
                        and {x[1], y[1]} & VERTICAL
                    ):
                        examples.append((a, b, d, seed))
                    break
    return rows, probes, examples


def verified_examples(best):
    examples = {}
    for (a, b), (d, seed) in best.items():
        pair = {}
        for tier in (a, b):
            match = Match(tier, seed, models(), reference_side=0, rules_version=5)
            for _ in range(d - 1):
                match.advance(None)
            prefix = (
                match.game.snapshot(),
                match.game.legal_actions(),
                match.game.rng.getstate(),
                [r.getstate() for r in match.rngs],
                [(h["action"], h["event"], h["legal"], h["state"]) for h in match.history],
            )
            if tier == a:
                same = prefix
            elif same != prefix:
                raise ValueError("Live state, random stream, or preceding game events differ")
            board = match.game
            choices = score_state(board, match.rngs[board.turn])
            row = choices[tier]
            act = row["action"]
            frm = board.fighters[act["fighter"]]["node"]
            target = act["target"]
            frame = match.advance(None)
            if match.history[-1]["action"] != act:
                raise ValueError("Live scoring differs")
            pair[tier] = {
                "choice": act,
                "route": row["selected"],
                "route_probability": row["mass"][row["selected"]],
                "action_probability": next(x["probability"] for x in frame["choices"] if x["action"] == act),
                "from_label": board.map.nodes[frm]["label"],
                "target_label": board.map.nodes[target]["label"]
                if isinstance(target, str) and target in board.map.nodes
                else None,
                "text": frame["event"]["text"],
                "round": frame["event"]["round"],
            }
            while not match.game.done:
                match.advance(None)
            if verify_replay(match.replay()).snapshot() != match.game.snapshot():
                raise ValueError("Archived replay verification failed")
        # Use the same spectator comparison shown under Inspect decision.
        for scored_tier in (a, b):
            comparison = match.compare(d, scored_tier, models())["choices"]
            for outcome in pair.values():
                option = next(item for item in comparison if item["action"] == outcome["choice"])
                outcome.setdefault("same_state_action_probabilities", {})[scored_tier] = option["probability"]
            if (
                pair[scored_tier]["action_probability"]
                != pair[scored_tier]["same_state_action_probabilities"][scored_tier]
            ):
                raise ValueError("Spectator comparison and sampled action probability disagree")
        examples[f"{a}_vs_{b}"] = {
            "seed": seed,
            "decision": d,
            "same_prior_events": d - 1,
            "reference_side": 0,
            "policies": pair,
        }
    return examples


def summarize(rows, probes, best):
    strata = {}
    matrix = {}
    for seat in (0, 1):
        matrix[seat] = {}
        for tier in TIERS:
            group = [r for r in rows if r["reference_seat"] == seat and r["tier"] == tier]
            outcomes = Counter(r["opponent_result"] for r in group)
            n = len(group)
            strata[f"{tier}_ref{seat}"] = {
                "games": n,
                "wins": outcomes["W"],
                "draws": outcomes["D"],
                "losses": outcomes["L"],
                "win_rate": outcomes["W"] / n,
                "score": (outcomes["W"] + 0.5 * outcomes["D"]) / n,
                "first_vertical": dict(Counter(r["normal"] for r in group)),
                "first_vertical_changed": {s: sum(r[s] != r["normal"] for r in group) for s in SOURCES[1:]},
            }
            matrix[seat][tier] = group
    state_stats = {}
    swap = {}
    for seat in (0, 1):
        p = [v["predictions"] for _, s, v in probes if s == seat]
        state_stats[seat] = {
            "opportunities": len(p),
            "games": N,
            "mean_vertical_mass": {
                tier: sum(sum(st[tier]["mass"].get(cat, 0) for cat in VERTICAL) for st in p) / len(p)
                for tier in TIERS
            },
            "pairs": {},
        }
        swap[seat] = {}
        for a, b in (*PAIRS, ("rookie", "veteran")):
            tag = f"{a}_vs_{b}"
            state_stats[seat]["pairs"][tag] = {
                "mean_category_total_variation": sum(
                    sum(abs(st[a]["mass"].get(c, 0) - st[b]["mass"].get(c, 0)) for c in ROUTES) * 0.5
                    for st in p
                )
                / len(p),
                "common_draw_disagreements": sum(st[a]["selected"] != st[b]["selected"] for st in p),
            }
            swap[seat][tag] = sum(
                x["normal"] != y["normal"] for x, y in zip(matrix[seat][a], matrix[seat][b], strict=True)
            )
    # Effects in half-point integer units per matched baseline fixture; a learner win counts 2.
    column = {}
    for seat in (0, 1):
        for a, b in PAIRS:
            for metric, score in (
                ("win_rate", {"W": 2, "D": 0, "L": 0}),
                ("score", {"W": 2, "D": 1, "L": 0}),
            ):
                col = [
                    score[y["opponent_result"]] - score[x["opponent_result"]]
                    for x, y in zip(matrix[seat][a], matrix[seat][b], strict=True)
                ]
                column[f"ref{seat}_{b}_minus_{a}_{metric}"] = col
    point = {k: sum(v) / (2 * N) for k, v in column.items()}
    rng = Random(641077)
    draws = {k: [] for k in column}
    for _ in range(4000):
        idx = rng.choices(range(N), k=N)
        for k, col in column.items():
            draws[k].append(sum(col[i] for i in idx) / (2 * N))
    se = {k: stdev(v) for k, v in draws.items()}
    peak = sorted(
        max((abs(draws[k][i] - point[k]) / se[k] for k in column if se[k]), default=0) for i in range(4000)
    )[ceil(0.95 * 4000) - 1]
    ci = {
        k: {"estimate": value, "simultaneous_ci95": [value - peak * se[k], value + peak * se[k]]}
        for k, value in point.items()
    }
    return {
        "protocol_sha256": PROTOCOL,
        "policies_sha256": PACK,
        "strata": strata,
        "first_route_mismatch_on_tier_swap": swap,
        "seat_contrasts": ci,
        "positive_all_lower_bounds": all(v["simultaneous_ci95"][0] > 0 for v in ci.values()),
        "same_state": state_stats,
        "live_examples": verified_examples(best),
    }


def presenter(output, viewer_url):
    base = urlsplit(viewer_url)
    if base.scheme not in ("http", "https") or not base.netloc:
        raise ValueError("Supply the HTTP or HTTPS address of the running spectator")
    report = json.loads((output / "summary.json").read_text())
    if report["policies_sha256"] != PACK or report["protocol_sha256"] != PROTOCOL:
        raise ValueError("The example report does not match this experiment")
    cases = report["live_examples"]
    chosen = {tuple(label.split("_vs_")): (row["decision"], row["seed"]) for label, row in cases.items()}
    checked = verified_examples(chosen)
    if checked != cases:
        raise ValueError("A reported example no longer matches the live spectator")
    for row in checked.values():
        print(f"Seed {row['seed']} · decision {row['decision']} · Reference west")
        for tier, outcome in row["policies"].items():
            params = urlencode({"opponent": tier, "seed": row["seed"], "reference_side": 0})
            link = urlunsplit((base.scheme, base.netloc, base.path or "/", params, ""))
            print(f"  {tier.title()}   {outcome['text']}   {link}")
        print()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "results")
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    p.add_argument(
        "--inspect", type=int, help="Inspect stream swaps and the first common-state opportunity on one seed"
    )
    p.add_argument(
        "--present", action="store_true", help="Verify and print links to two ordinary live route comparisons"
    )
    p.add_argument(
        "--viewer-url",
        default="http://127.0.0.1:8000/",
        help="Base URL of the running spectator for --present",
    )
    args = p.parse_args()
    if args.present:
        presenter(args.output, args.viewer_url)
        return
    if args.inspect is not None:
        if not 0 <= args.inspect < 2**53 - 30_000_000:
            p.error("Use a nonnegative safe seed")
        rows, probes, examples = one_seed(args.inspect)
        print(
            json.dumps(
                {
                    "stream_results": rows,
                    "common_states": probes,
                    "live_examples": verified_examples({(a, b): (d, s) for a, b, d, s in examples}),
                },
                indent=2,
            )
        )
        return
    rows = []
    probes = []
    best = {}
    ctx = multiprocessing.get_context(
        "fork" if "fork" in multiprocessing.get_all_start_methods() else "spawn"
    )
    with ProcessPoolExecutor(args.workers, mp_context=ctx) as pool:
        for seed, (cases, states, examples) in zip(
            range(FIRST, FIRST + N), pool.map(one_seed, range(FIRST, FIRST + N)), strict=True
        ):
            rows.extend(cases)
            probes.extend((seed, s, v) for s, v in states)
            for a, b, d, seed in examples:
                key = (a, b)
                if key not in best or (d, seed) < best[key]:
                    best[key] = (d, seed)
    report = summarize(rows, probes, best)
    args.output.mkdir(parents=True, exist_ok=True)
    ledger = args.output / "fixtures.csv"
    with ledger.open("w", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report["fixture_sha256"] = sha(ledger)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["live_examples"], flush=True)


if __name__ == "__main__":
    main()
