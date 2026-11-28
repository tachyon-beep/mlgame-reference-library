"""Preregistered v5 Veteran Aim ablation on paired match seeds and seats."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import random

from engine import Game
from policy import _weights, choose
from policy_packs import load_policies, policy_path
from spectator_policies import sampler


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "aim-counterfactual-v5-protocol.rst"
PACK_HASH = "637a2c9b35372d16402df9f9c60e7934fb2cbb80b366fb8b0a2fa7aae43a19af"
PLAN_HASH = "726cb2508d58518ad3cf246b27b6341b7b7138f3fd26523e156273911431c4c1"


def fixtures():
    for j in range(256):
        yield "demo", 311000000 + j
    for i in range(24):
        for j in range(32):
            yield f"workshop-v1-{314100+i}", 312000000 + 1000*i + j


def excluded_aims(game, actions):
    shooters = {a["fighter"] for a in actions if a["kind"] == "shoot"} if game.active is None else set()
    return [a["kind"] == "aim" and a["fighter"] not in shooters for a in actions]


def draw_index(weights, total, uniform):
    threshold = uniform * total
    for i, weight in enumerate(weights):
        threshold -= weight
        if threshold < 0:
            return i
    return len(weights)-1


def sample(game, model, rng, filtered, stats):
    actions, weights, total = _weights(game, model)
    stats["decisions"] += 1
    exclude = excluded_aims(game, actions)
    if len(actions) == 1:
        assert not exclude[0]
        stats["singleton"] += 1
        return actions[0]
    uniform = rng.random()
    original = draw_index(weights, total, uniform)
    chosen = original
    if any(exclude):
        kept = [i for i, banned in enumerate(exclude) if not banned]
        kept_weights = [weights[i] for i in kept]
        dropped = sum(w for w, banned in zip(weights, exclude) if banned)
        if dropped > 0:
            stats["exposed_decisions"] += 1
            stats["removed_mass_sum"] += dropped / total
        if filtered:
            chosen = kept[draw_index(kept_weights, sum(kept_weights), uniform)]
            if exclude[original]:
                stats["direct_replacements"] += 1
                stats["replacement_" + actions[chosen]["kind"]] += 1
                stats["replacement_new_actor"] += int(actions[original]["fighter"] != actions[chosen]["fighter"])
            elif chosen != original:
                stats["permitted_reshuffles"] += 1
    if actions[chosen]["kind"] == "aim":
        stats["aims"] += 1
        stats["unfollowable_aims"] += int(exclude[chosen])
    return actions[chosen]


def play(arena, seed, seat, models, filtered):
    g = Game(arena=arena, seed=seed, rules_version=5)
    rng = [sampler(models["veteran" if s == seat else "reference"], seed, s) for s in (0, 1)]
    stats = Counter()
    while not g.done:
        side = g.turn
        if side == seat:
            action = sample(g, models["veteran"], rng[side], filtered, stats)
        else:
            action = choose(g, models["reference"], rng[side])
        g.step(action)
    stats["games_with_direct_replacement"] = int(stats["direct_replacements"] > 0)
    stats["games_with_any_changed_action"] = int(stats["direct_replacements"] + stats["permitted_reshuffles"] > 0)
    return ("D" if g.winner is None else "W" if g.winner == seat else "L"), stats


def paired(fixture):
    arena, seed = fixture
    return arena, seed, [[play(arena, seed, seat, MODELS, arm) for arm in (False, True)] for seat in (0, 1)]


def load_models():
    global MODELS
    MODELS = load_policies(rules_version=5)


def interval(values):
    ordered = sorted(values)
    def quantile(p):
        at = p * (len(ordered)-1)
        lower = int(at)
        if at == lower:
            return ordered[lower]
        return ordered[lower] + (at-lower)*(ordered[lower+1]-ordered[lower])
    return [quantile(.025), quantile(.975)]


def bounds(layouts, seed, workshop):
    rng = random.Random(seed)
    nmap, nseed = len(layouts), len(layouts[0])
    assert all(len(f) == nseed for f in layouts)
    scores, draws = [], []
    for _ in range(5000):
        score = draw = 0
        for _ in range(nmap):
            block = layouts[rng.randrange(nmap)] if workshop else layouts[0]
            for _ in range(nseed):
                s, d = block[rng.randrange(nseed)]
                score += s
                draw += d
        scores.append(score/(nmap*nseed))
        draws.append(draw/(nmap*nseed))
    return {"score": interval(scores), "draw_rate": interval(draws)}


def differences(transitions):
    scores = {"W": 1, "D": .5, "L": 0}
    count = sum(transitions.values())
    score = sum((scores[b]-scores[a])*n for (a,b), n in transitions.items())
    draws = sum(((b == "D")-(a == "D"))*n for (a,b), n in transitions.items())
    return score/count, draws/count


def summary(rows, workshop):
    stats = [[Counter(), Counter()] for _ in (0, 1)]
    trans = [Counter(), Counter()]
    blocks = defaultdict(list)
    for arena, seed, seats in rows:
        outcomes = Counter()
        for seat, arms in enumerate(seats):
            pair = "".join(result for result, counts in arms)
            trans[seat][pair] += 1
            outcomes[pair] += 1
            for arm, (_, counts) in enumerate(arms):
                stats[seat][arm].update(counts)
        blocks[arena].append(differences(outcomes))
    combined = trans[0]+trans[1]

    def describe(counter):
        s, d = differences(counter)
        return {"pair_count":sum(counter.values()), "transitions_baseline_to_filtered":dict(sorted(counter.items())),
                "baseline_wdl":[sum(n for (a,b),n in counter.items() if a == k) for k in "WDL"],
                "filtered_wdl":[sum(n for (a,b),n in counter.items() if b == k) for k in "WDL"],
                "score_delta":s, "draw_rate_delta":d}

    result = describe(combined)
    result["seats"] = [describe(t) for t in trans]
    result["paired_95ci"] = bounds(list(blocks.values()), 51488 if workshop else 51487, workshop)
    result["decision_counts"] = {label: dict(sorted((stats[0][arm]+stats[1][arm]).items()))
                                 for arm,label in enumerate(("baseline","filtered"))}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=HERE/"aim-counterfactual-v5.json")
    args = parser.parse_args()
    if (sha256(PROTOCOL.read_bytes()).hexdigest() != PLAN_HASH
            or sha256(policy_path(5).read_bytes()).hexdigest() != PACK_HASH):
        raise SystemExit("The preregistration or frozen pack digest differs.")
    if args.workers == 1:
        load_models()
        rows = list(map(paired, fixtures()))
    else:
        # Spawn uses pipes and also works in environments without a forkserver socket.
        with ProcessPoolExecutor(max_workers=args.workers, initializer=load_models,
                                 mp_context=multiprocessing.get_context("spawn")) as pool:
            rows = list(pool.map(paired, fixtures(), chunksize=4))
    data = {"protocol_sha256": PLAN_HASH, "pack_sha256": PACK_HASH, "rules_version": 5,
            "demo": summary([r for r in rows if r[0]=="demo"], False),
            "workshop": summary([r for r in rows if r[0]!="demo"], True)}
    data["passes_gate"] = data["workshop"]["paired_95ci"]["score"][0] > .05 and data["demo"]["paired_95ci"]["score"][0] > -.02
    args.output.write_text(json.dumps(data, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    main()
