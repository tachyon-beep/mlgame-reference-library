"""Audit routes on the fixed demo board. Run as python3 -m experiments.route_audit."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path

from demo import Match
from policy_packs import load_policies, policy_path


HERE = Path(__file__).resolve().parent
TIERS = ("rookie", "veteran")
PATTERNS = ("stationary", "flat_only", "stairs_without_ladder", "ladder_without_stairs",
            "both_stairs_first", "both_ladder_first")
MOVES = {"move", "crawl"}


@dataclass
class GangRoute:
    traversals: Counter = field(default_factory=Counter)
    paths: dict = field(default_factory=lambda: defaultdict(list))
    holds: int = 0
    whole_holds: int = 0
    first_vertical: str = ""
    first_ascent: dict | None = None

    def update(self, event, decision, activation_start, nodes):
        kind = event["kind"]
        if kind == "hold":
            self.holds += 1
            self.whole_holds += int(activation_start)
        if kind not in MOVES or event["from"] == event["to"]:
            return
        route, actor = event["route"], event["fighter"]
        self.traversals[route] += 1
        if route not in ("walk", "stairs", "ladder"):
            raise ValueError(f"Unknown movement route {route}")
        step = {"decision": decision, "from": event["from"], "to": event["to"], "route": route}
        self.paths[actor].append(step)
        if route in ("stairs", "ladder"):
            if not self.first_vertical:
                self.first_vertical = route
            if self.first_ascent is None and nodes[event["from"]]["z"] < nodes[event["to"]]["z"]:
                self.first_ascent = {"decision": decision, "round": event["round"], "fighter": actor,
                                     "route": route, "path": self.paths[actor].copy()}

    def row(self):
        counts = self.traversals
        if not counts:
            pattern = "stationary"
        elif not self.first_vertical:
            pattern = "flat_only"
        elif counts["stairs"] and counts["ladder"]:
            pattern = f"both_{self.first_vertical}_first"
        else:
            pattern = "stairs_without_ladder" if counts["stairs"] else "ladder_without_stairs"
        return {"stairs": counts["stairs"], "ladder": counts["ladder"], "flat": counts["walk"],
                "hold": self.holds, "whole_hold": self.whole_holds, "movers": len(self.paths), "pattern": pattern}


def run_fixture(models, version, tier, seed, reference_side):
    match = Match(tier, seed, models, arena="demo", reference_side=reference_side, rules_version=version)
    routes = [GangRoute(), GangRoute()]
    while not match.game.done:
        start = match.game.active is None and match.game.recovery is None
        frame = match.advance(None)
        event = frame["event"]
        routes[event["team"]].update(event, frame["sequence"], start, match.game.map.nodes)
    return match, routes


def first_disagreement(weak, strong):
    for i, (left, right) in enumerate(zip(weak.history, strong.history), 1):
        a, b = left["action"], right["action"]
        if a != b:
            if left["side"] != 1 or right["side"] != 1:
                raise AssertionError("Reference diverged first despite identical choices and game RNG")
            if a["fighter"] == b["fighter"] and a["kind"] in MOVES and b["kind"] in MOVES:
                rank = 0
            elif a["fighter"] == b["fighter"] and "hold" in (a["kind"], b["kind"]) and {a["kind"],b["kind"]} & MOVES:
                rank = 1
            else:
                rank = 2
            return rank, i
        if left["event"] != right["event"] or left["side"] != right["side"]:
            raise AssertionError("Same pre-divergence choices produced different events")
    return None


def verified_disagreement(models, version, seed, index):
    pair = [Match(t, seed, models, reference_side=0, rules_version=version) for t in TIERS]
    for _ in range(index - 1):
        frames = [m.advance(None) for m in pair]
        assert frames[0]["event"] == frames[1]["event"]
    left, right = pair
    side = left.game.turn
    state = left.game.snapshot()
    if not (side == right.game.turn == 1 and state == right.game.snapshot()
            and left.game.legal_actions() == right.game.legal_actions()
            and left.game.rng.getstate() == right.game.rng.getstate()
            and left.rngs[side].getstate() == right.rngs[side].getstate()):
        raise AssertionError("Matched decision failed the state/RNG equivalence check")
    chosen = {}
    for tier, m in zip(TIERS, pair):
        m.advance(None)
        record = m.history[-1]
        chosen[tier] = dict(action=record["action"], event=record["event"],
                            choice_probability=next(c["probability"] for c in record["choices"]
                                                    if c["action"] == record["action"]))
    return {"seed": seed, "decision": index, "round": state["round"], "reference_side": 0,
            "identical_preceding_events": index-1, "initial_priority_rolls": left.initial["priority_rolls"],
            "verified_same_state_mask_and_random_streams": True, "choices": chosen}


def summarize(rows):
    n = len(rows)
    patterns = Counter(r["pattern"] for r in rows)
    incidence = {k: sum(r[k] > 0 for r in rows) for k in ("stairs", "ladder", "flat", "hold", "whole_hold")}
    incidence["any_fighter_never_moved"] = sum(r["movers"] < 2 for r in rows)
    incidence["gang_never_moved"] = patterns["stationary"]
    if sum(patterns.values()) != n or set(patterns) - set(PATTERNS):
        raise AssertionError("Gang route patterns do not partition the games")
    different = sum(k * (n-k) for k in patterns.values()) / (n * (n-1))
    return {"games": n, "games_with": incidence, "patterns": {p: patterns[p] for p in PATTERNS},
            "observed_pattern_count": len(patterns), "probability_two_games_differ": different}


def route_audit(version, start_seed, seeds, evaluation_path=None, tiers=TIERS):
    if version not in (4, 5) or seeds < 2 or start_seed < 0 or start_seed + seeds > 2**53:
        raise ValueError("Use rules 4 or 5 and at least two consecutive safe nonnegative match seeds")
    path = policy_path(version)
    models = load_policies(rules_version=version)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    evaluation_path = Path(evaluation_path) if evaluation_path else path.with_name(
        "evaluation-v4.json" if version == 4 else "evaluation.json")
    evaluation = json.loads(evaluation_path.read_text())
    if evaluation.get("policy_file_sha256") != digest or evaluation.get("rules_version") != version:
        raise ValueError("The evaluation must certify the selected rules and exact checkpoint file")
    if len(set(tiers)) != len(tiers) or not set(TIERS) <= set(tiers):
        raise ValueError("Include Rookie and Veteran once each for the matched policy comparison")
    if not set(tiers) <= set(evaluation["opponents"]):
        raise ValueError("Evaluation does not cover all selected tiers")

    rows, ascents = [], defaultdict(list)
    strata, best_disagreement = defaultdict(list), None
    for seed in range(start_seed, start_seed+seeds):
        for seat in (0, 1):
            normal = {}
            for tier in tiers:
                m, routes = run_fixture(models, version, tier, seed, seat)
                row = {"seed": seed, "opponent": tier, "reference_side": seat}
                for side, route in enumerate(routes):
                    role = "reference" if side == seat else "opponent"
                    result = route.row()
                    strata[(tier, seat, role)].append(result)
                    row.update({f"{role}_{k}": v for k, v in result.items()})
                rows.append(row)
                if seat == 0:
                    normal[tier] = m
                    climb = routes[1].first_ascent
                    if climb:
                        ascents[tier, climb["fighter"], climb["route"]].append({"seed": seed, **climb})
            if normal:
                first = first_disagreement(normal["rookie"], normal["veteran"])
                if first:
                    candidate = (*first, seed)
                    if best_disagreement is None or candidate < best_disagreement:
                        best_disagreement = candidate

    best_pair = None
    for tier in tiers:
        for actor in (2, 3):
            firsts = []
            for route in ("stairs", "ladder"):
                examples = ascents[tier, actor, route]
                if examples:
                    firsts.append(min(examples, key=lambda e: (e["decision"], e["seed"])))
            if len(firsts) == 2:
                indices = [e["decision"] for e in firsts]
                key = (max(indices), sum(indices), tier != "veteran", actor, *(e["seed"] for e in firsts))
                if best_pair is None or key < best_pair[0]:
                    best_pair = key, {"tier": tier, "reference_side": 0, "fighter": actor, "games": firsts}
    matched = verified_disagreement(models, version, best_disagreement[2], best_disagreement[1]) if best_disagreement else None
    summary = [{"opponent": tier, "reference_side": seat, "role": role,
                "model": "reference" if role == "reference" else tier, "side": seat if role == "reference" else 1-seat,
                **summarize(group)} for (tier, seat, role), group in sorted(strata.items())]
    report = {"rules_version": version, "arena": "demo", "policy_file_sha256": digest, "tiers": list(tiers),
              "first_seed": start_seed, "last_seed": start_seed+seeds-1, "games": len(rows),
              "strata": summary, "same_tier_presenter_pair": best_pair[1] if best_pair else None,
              "matched_seed_policy_difference": matched}
    return report, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules-version", type=int, choices=(4, 5), default=4)
    parser.add_argument("--first-seed", type=int, required=True)
    parser.add_argument("--seeds", type=int, default=256)
    parser.add_argument("--evaluation", type=Path)
    parser.add_argument("--tiers", nargs="+", default=TIERS, help="Include both endpoints and optionally a calibrated intermediate tier")
    parser.add_argument("--output-prefix", type=Path, required=True)
    args = parser.parse_args()
    report, rows = route_audit(args.rules_version, args.first_seed, args.seeds, args.evaluation, args.tiers)
    prefix = args.output_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    data = prefix.with_name(prefix.name + "-games.csv")
    with data.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report["game_csv_sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
    prefix.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(f'{report["games"]} complete matches, rules v{report["rules_version"]}, written to {prefix}')


if __name__ == "__main__":
    main()
