"""Diagnose the final three rounds of matched v5 time-limit draws, without changing play."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from math import dist
from pathlib import Path

from demo import Match
from policy_packs import load_policies, policy_path


HERE = Path(__file__).resolve().parent
V5 = 5
TIERS = ("rookie", "veteran")
SHOT = {"shoot", "blind_fire"}
MOVE = {"move", "crawl"}
TACTICAL_FIELDS = ("id", "team", "node", "alive", "ready", "hp", "toughness",
                   "flesh_wounds", "pinned", "seriously_injured", "out_of_ammo")
TAIL_CLASSES = ("shot_injury", "shots_without_injury", "movement_without_shots", "no_moves_or_shots")


def fixtures():
    for i in range(96):
        yield "demo", 287000000 + i
    for i in range(12):
        for j in range(8):
            yield f"workshop-v1-{286100+i}", 288000000 + 1000*i + j


def action_key(a):
    return (a["fighter"], a["kind"], a["target"])


def tactical_key(g, legal):
    recovery = None
    if g.recovery:
        r = g.recovery
        recovery = (r["fighter"], r["helper"], tuple(r["rolls"]))
    return (g.turn, g.priority, g.active, g.actions_left, g.shot_used, g.aimed, recovery,
            tuple(tuple(f[k] for k in TACTICAL_FIELDS) for f in g.fighters),
            tuple(action_key(a) for a in legal))


def geometry(g):
    left, right = ([f["node"] for f in g.fighters if f["team"] == side and f["alive"]] for side in (0, 1))
    if not left or not right:
        return "no_opponents"
    if any(b in g.map.hit[a] or a in g.map.hit[b] for a in left for b in right):
        return "lane"
    if any(dist(tuple(g.map.nodes[a][k] for k in "xyz"), tuple(g.map.nodes[b][k] for k in "xyz")) <= 5
           for a in left for b in right):
        return "blocked"
    return "out_of_range"


def structural_lane(g):
    for f in g.fighters:
        if not f["alive"]:
            continue
        targets = [e["node"] for e in g.fighters if e["alive"] and e["team"] != f["team"]]
        if any(t in g.map.hit[n] for n in g.map.distances[f["node"]] for t in targets):
            return True
    return False


def repetition(trace):
    starts = defaultdict(list)
    revisit = False
    for i, (state, _) in enumerate(trace):
        for j in starts[state]:
            revisit = True
            period = i-j
            if j >= period and trace[j-period:j] == trace[j:i]:
                return revisit, True
        starts[state].append(i)
    return revisit, False


def inspect_match(models, arena, seed, tier, ref_side):
    match = Match(tier, seed, models, arena=arena, reference_side=ref_side, rules_version=V5)
    g = match.game
    stats = {"reference": Counter(), "opponent": Counter()}
    trace, geo, injury_events = [], Counter(), []
    last_injury = 0
    tail_start = None
    while not g.done:
        late = g.round >= 16
        role = "reference" if g.turn == ref_side else "opponent"
        side_counts = stats[role]
        if late:
            tail_start = tail_start or len(match.history)+1
            legal = g.legal_actions()
            state = tactical_key(g, legal)
            final_action = g.active is not None and g.actions_left == 1
            seriously_injured = {f["id"] for f in g.fighters if f["alive"] and f["seriously_injured"]}
            if not g.recovery:
                geo[geometry(g)] += 1
                side_counts["decisions"] += 1
                if any(a["kind"] in SHOT for a in legal):
                    side_counts["offered_shot"] += 1
        frame = match.advance(None)
        event = frame["event"]
        action = match.history[-1]["action"]
        kind = action["kind"]
        applied = [r for r in event["injuries"] if r["chosen"] is not None]
        if any(r["source"] == "shot" for r in applied):
            last_injury = event["round"]
        if not late:
            continue
        trace.append((state, action_key(action)))
        side_counts["shots"] += int(kind in SHOT)
        side_counts["hits"] += int(kind in SHOT and event["hit"])
        side_counts["moves"] += int(kind in MOVE and event["from"] != event["to"])
        side_counts["aims"] += int(kind == "aim")
        side_counts["aim_as_last_action"] += int(kind == "aim" and final_action)
        if kind == "aim" and g.active == event["fighter"] and any(a["kind"] == "shoot" for a in g.legal_actions()):
            side_counts["aims_offering_shot"] += 1
        side_counts["aims_followed_by_shot"] += int(kind == "shoot" and event["aimed_shot"])
        side_counts["recovery_decisions"] += int(kind in ("recover", "choose_injury"))
        for r in applied:
            side_counts[r["source"]+"_injuries"] += 1
            side_counts["removals"] += int(r["removed"])
            side_counts[r["source"]+"_removals"] += int(r["removed"])
            if r["source"] == "shot" and r["result"] == "serious_injury" and r["fighter"] in seriously_injured:
                side_counts["shot_repeated_serious_injury"] += 1
            injury_events.append({"decision": frame["sequence"], "round": event["round"], "source": r["source"],
                                  "result": r["result"], "removed": r["removed"], "fighter": r["fighter"]})
    row = {"arena": arena, "tier": tier, "reference_side": ref_side, "seed": seed, "end": g.reason}
    if g.reason != "round_limit":
        return row
    both = stats["reference"] + stats["opponent"]
    cls = next((label for key, label in zip(("shot_injuries", "shots", "moves"), TAIL_CLASSES)
                if both[key]), TAIL_CLASSES[-1])
    revisit, repeated = repetition(trace)
    live = [sum(f["alive"] and f["team"] == side for f in g.fighters) for side in (ref_side, 1-ref_side)]
    row.update(activity=cls, stats=stats, totals=both, geo=geo, terminal_geometry=geometry(g),
               structural_lane=structural_lane(g), revisit=revisit, repeated_cycles=repeated,
               final_live=f"{live[0]}v{live[1]}", last_shot_injury_round=last_injury, tail_first=tail_start,
               final_decision=len(match.history), injuries=injury_events)
    return row


def summarize(rows):
    draws = [r for r in rows if r["end"] == "round_limit"]
    classes = Counter(r["activity"] for r in draws)
    no_shot = [r for r in draws if not r["totals"]["shots"]]
    def total(rows, role=None):
        result=Counter()
        for r in rows:
            result.update(r["totals"] if role is None else r["stats"][role])
        return result
    return {
        "games":len(rows), "round_limit":len(draws), "elimination":len(rows)-len(draws),
        "tail_activity":{k:classes[k] for k in TAIL_CLASSES}, "tail_decisions":total(draws),
        "tail_by_model":{role:total(draws,role) for role in ("reference","opponent")},
        "tail_recovery":sum(r["totals"]["recovery_injuries"] > 0 for r in draws),
        "tail_any_removal":sum(r["totals"]["removals"] > 0 for r in draws),
        "no_shot_tail": {"games":len(no_shot),
                         "ever_lane":sum(r["geo"]["lane"]>0 for r in no_shot),
                         "ever_offered_shot":sum(r["totals"]["offered_shot"]>0 for r in no_shot),
                         "all_decisions_out_of_range":sum(set(r["geo"])=={"out_of_range"} for r in no_shot),
                         "all_decisions_blocked":sum(set(r["geo"])=={"blocked"} for r in no_shot)},
        "terminal_geometry":Counter(r["terminal_geometry"] for r in draws),
        "no_reachable_firing_station":sum(not r["structural_lane"] for r in draws),
        "tail_any_equal_tactical_state":sum(r["revisit"] for r in draws),
        "tail_two_consecutive_equal_cycles":sum(r["repeated_cycles"] for r in draws),
        "terminal_fighters_reference_vs_opponent":Counter(r["final_live"] for r in draws),
        "last_shot_injury_round_zero_means_none":Counter(r["last_shot_injury_round"] for r in draws),
    }


def examples(rows):
    candidates=[r for r in rows if r["arena"]=="demo" and r["reference_side"]==0 and r["end"]=="round_limit"]
    def select(active):
        choices=[]
        for r in candidates:
            label=r["activity"]
            if active and label=="shot_injury":
                preference=0
            elif not active and label=="no_moves_or_shots":
                preference=int(r["totals"]["recovery_decisions"]>0)
            elif not active and label=="movement_without_shots":
                preference=2
            else:
                continue
            choices.append(((preference,r["seed"],TIERS.index(r["tier"])),r))
        return min(choices,key=lambda e:e[0])[1] if choices else None
    return {"active":select(True),"quiet":select(False)}


def run():
    models = load_policies(rules_version=V5)
    pack = policy_path(V5)
    model_sha=hashlib.sha256(pack.read_bytes()).hexdigest()
    eval_doc=json.loads(pack.with_name("evaluation.json").read_text())
    if eval_doc["rules_version"] != V5 or model_sha != eval_doc["policy_file_sha256"]:
        raise ValueError("Frozen evaluation differs from selected rules or weights")
    rows = [inspect_match(models, arena, seed, tier, seat) for arena, seed in fixtures()
            for tier in TIERS for seat in (0,1)]
    report = {"rules_version":V5, "policy_file_sha256":model_sha,
              "fixture_count":len(rows), "families":{}, "strata":[], "by_layout":[], "examples":examples(rows)}
    for family in ("demo","workshop"):
        subset=[r for r in rows if (r["arena"]=="demo")==(family=="demo")]
        report["families"][family]=summarize(subset)
        for tier in TIERS:
            pair=[r for r in subset if r["tier"]==tier]
            for seat in (None,0,1):
                group=[r for r in pair if seat is None or r["reference_side"]==seat]
                report["strata"].append({"family":family,"tier":tier,"reference_side":seat,**summarize(group)})
    for arena in sorted({r["arena"] for r in rows}):
        for tier in TIERS:
            group=[r for r in rows if r["arena"]==arena and r["tier"]==tier]
            draws=[r for r in group if r["end"]=="round_limit"]
            report["by_layout"].append({"arena":arena,"tier":tier,"games":len(group),"draws":len(draws),
                                        "activity":Counter(r["activity"] for r in draws)})
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"draw-diagnosis-v5.json")
    args=parser.parse_args()
    report=run()
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print(f'Wrote {report["fixture_count"]} checked matches to {args.output}')
