"""Compare physical layouts and rules-v5 board tables, ignoring station names."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path

from engine import Game

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads((ROOT / path).read_text())


def bank(prefix, start, n):
    return [f"workshop-v{prefix}-{i}" for i in range(start, start + n)]


def fixtures():
    pack = read("artifacts/v5/training.json")
    runs = read("experiments/layout_count_v5/results/training.json")["runs"]
    evaluation = read("experiments/layout_count_v5/results/evaluation.json")["outcomes"]
    with (ROOT / "experiments/workshop_v2_tiers/per_layout.csv").open() as f:
        survey = [f"workshop-v2-{r['layout']}" for r in csv.DictReader(f)]
    one = {r["pair"]: r["layouts"] for r in runs if r["arm"] == "one"}
    four = {r["pair"]: r["layouts"] for r in runs if r["arm"] == "four"}
    assert len(one) == len(four) == 6 and all(one[i] == four[i][:1] for i in one)
    eval_names = set(evaluation["0"]["four"])
    assert all(set(rows) == eval_names for arms in evaluation.values() for rows in arms.values())
    # The Regular-calibration and external fit files report totals; the map schedules
    # for those two banks are specified in the corresponding checked-in run.py.
    return {
        "demo": ["demo"],
        "prior_teacher_fit": read("artifacts/training.json")["arenas"],
        "tier_fit": [a for r in pack["replicas"] for a in r["layouts"]],
        "tier_calibration": pack["calibration_layouts"],
        "tier_confirmation": read("artifacts/v5/evaluation.json")["arenas"],
        "regular_calibration": bank(1, 880000, 24),
        "regular_confirmation": list(read("experiments/middle_v5/results/evaluation.json")
                                     ["workshop"]["opponent_outcomes"]),
        "external_fit": bank(1, 710000, 9),
        "external_confirmation": [f"workshop-v1-{n}" for n in
                                  read("experiments/external_gym/results/evaluation.json")["layouts"]],
        "external_crossplay": list(read("experiments/crossplay_v5/results/games.json")["outcomes"]["workshop"]),
        "one_layout_fit": [one[i][0] for i in sorted(one)],
        "four_layout_fit": [a for i in sorted(four) for a in four[i]],
        "layout_count_holdout": sorted(eval_names - {"demo"}),
        "tier_survey": survey,
    }


@dataclass
class Graph:
    labels: tuple
    relations: tuple


def hundredths(value):
    exact = Decimal(str(value)) * 100
    if exact != int(exact):
        raise ValueError("The physical fingerprint requires hundredth-unit coordinates")
    return int(exact)


def graph(board, view):
    # No start colouring, node identity, action enumeration or left/right tag
    # participates. Any equality of the actual full games implies equality
    # here; disjointness here is therefore stronger than a starting-seat check.
    nodes = list(board.nodes)
    labels = []
    positions = []
    if view == "geometry":
        for k in nodes:
            n = board.nodes[k]
            labels.append(("station", n["z"], int(n["cover"])))
            positions.append(tuple(hundredths(n[c]) for c in ("x", "y")))
        for p in board.pillars:
            labels.append(("pillar", hundredths(p["radius"])))
            positions.append(tuple(hundredths(p[c]) for c in ("x", "y")))
    elif view == "policy":
        labels = [(board.nodes[k]["z"], int(board.nodes[k]["cover"])) for k in nodes]
    else:
        labels = [(0,)] * len(nodes)
    rows = []
    for i in range(len(labels)):
        row = []
        for j in range(len(labels)):
            is_station_pair = i < len(nodes) and j < len(nodes)
            if is_station_pair:
                a, b = nodes[i], nodes[j]
                edge = board.routes[a].get(b, "")
            if view == "geometry":
                delta = sum((x-y)**2 for x, y in zip(positions[i], positions[j]))
                row.append((delta, edge if is_station_pair else ""))
            elif view == "policy":
                row.append((bool(edge), board.distances[a][b], board.hit[a].get(b, 0),
                            (a, b) in board.long_range, b in board.crawl[a], b in board.aid[a]))
            elif view == "movement":
                row.append((bool(edge),))
            elif view == "typed_movement":
                row.append((edge,))
            else:
                raise ValueError(view)
        rows.append(tuple(row))
    return Graph(tuple(labels), tuple(rows))


def exact_key(g):
    """Canonical labelled directed matrix using partition refinement and individualization."""
    def refine(colors):
        while True:
            profiles = [(colors[i], tuple(sorted((colors[j], g.relations[i][j], g.relations[j][i])
                                                  for j in range(len(colors)))))
                        for i in range(len(colors))]
            palette = {key: i for i, key in enumerate(sorted(set(profiles)))}
            refined = tuple(palette[key] for key in profiles)
            if refined == colors:
                return colors
            colors = refined

    def visit(colors):
        colors = refine(colors)
        buckets = defaultdict(list)
        for i, color in enumerate(colors):
            buckets[color].append(i)
        tied = [(len(ids), color, ids) for color, ids in buckets.items() if len(ids) > 1]
        if tied:
            # Every member of a tied cell is tried; this is exact, including in
            # cases where color refinement alone cannot distinguish two graphs.
            _, _, ids = min(tied)
            branches = []
            for i in ids:
                individual = list(colors)
                individual[i] = max(colors) + 1
                branches.append(visit(tuple(individual)))
            return min(branches)
        order = sorted(range(len(colors)), key=colors.__getitem__)
        return (tuple(g.labels[i] for i in order), tuple(tuple(g.relations[i][j] for j in order) for i in order))

    colors = {label: i for i, label in enumerate(sorted(set(g.labels)))}
    return visit(tuple(colors[x] for x in g.labels))


def classify(names, view):
    ids = {}
    seen = {}
    for name in names:
        g = graph(Game(name, rules_version=5).map, view)
        key = exact_key(g)
        # Check equality of full canonical values before assigning class IDs.
        if key not in seen:
            seen[key] = len(seen)
        ids[name] = seen[key]
    return ids


def overlap(left, right, ids):
    """Count cross-bank pairs and distinct maps that have a mate in the opposite bank."""
    l, r = Counter(ids[n] for n in left), Counter(ids[n] for n in right)
    return {"pairs": sum(l[k] * r[k] for k in l.keys() & r.keys()),
            "left_maps": sum(l[k] for k in l.keys() & r.keys()),
            "right_maps": sum(r[k] for k in l.keys() & r.keys())}


VIEWS = ("geometry", "policy", "typed_movement", "movement")


def controls():
    from experiments.arena_rotation import transformed_arena

    def keys(board):
        return {v: exact_key(graph(board, v)) for v in VIEWS}

    def compare(left, right):
        return {v: left[v] == right[v] for v in VIEWS}

    nominal = "workshop-v2-170100"
    original = Game(nominal, rules_version=5).map
    base = keys(original)
    rotated = transformed_arena(nominal, 1, True)
    # Reordering forces every graph view to encounter a different vertex order.
    rotated.nodes = dict(reversed(list(rotated.nodes.items())))
    result = {"rotated_reflected_reordered": compare(base, keys(rotated)),
              "same_seed_other_compiler": compare(base, keys(Game("workshop-v1-170100", rules_version=5).map)),
              "known_tangent_other_compiler": compare(keys(Game("workshop-v1-512056", rules_version=5).map),
                                                      keys(Game("workshop-v2-512056", rules_version=5).map))}
    assert all(result["rotated_reflected_reordered"].values())
    assert all(result["same_seed_other_compiler"].values())
    assert result["known_tangent_other_compiler"] == {v: v != "policy" for v in VIEWS}
    return result


def repeated_route_example():
    names = ["workshop-v1-170100", "workshop-v1-890037"]
    boards = [Game(n, rules_version=5).map for n in names]
    assert boards[0].routes == boards[1].routes
    return {"maps": names, "same_named_typed_routes": True,
            "covered_stations": [sum(n["cover"] for n in b.nodes.values()) for b in boards],
            "directed_shot_pairs": [sum(map(len, b.hit.values())) for b in boards],
            "directed_crawl_steps": [sum(map(len, b.crawl.values())) for b in boards],
            "ramp_can_shoot_east": ["east" in b.hit["ramp"] for b in boards]}


def run():
    banks = fixtures()
    assert all(len(names) == len(set(names)) for names in banks.values())
    names = sorted(set().union(*banks.values()))
    classes = {v: classify(names, v) for v in VIEWS}
    within = {k: {"n": len(ns), **{v: len({ids[n] for n in ns}) for v, ids in classes.items()}}
              for k, ns in banks.items()}
    across = []
    for left, right in combinations(banks, 2):
        pairs = [overlap(banks[left], banks[right], classes[v])["pairs"] for v in VIEWS]
        if any(pairs):
            across.append([left, right, len(set(banks[left]) & set(banks[right])), *pairs])
    groups = {}
    for v, ids in classes.items():
        by_class = defaultdict(list)
        for n, idx in ids.items():
            by_class[idx].append(n)
        groups[v] = {"distinct": len(by_class), "pairs": sum(len(ns)*(len(ns)-1)//2 for ns in by_class.values()),
                     "example": next((ns[:2] for ns in by_class.values() if len(ns) > 1), None)}
    own_banks = []
    for i in range(6):
        fit = banks["four_layout_fit"][4*i:4*i+4]
        own_banks.append({arm: {v: overlap(fs, banks["layout_count_holdout"], classes[v])["right_maps"]
                               for v in VIEWS} for arm, fs in (("one", fit[:1]), ("four", fit))})
    return dict(rules_version=5, unique_identifiers=len(names), distinct_boards=groups, within=within,
                cross_bank_pair_columns=["left", "right", "same_identifiers", *VIEWS],
                cross_bank_nonzero_pairs=across, holdout_maps_matching_own_fit=own_banks,
                positive_and_negative_controls=controls(),
                repeated_route_example=repeated_route_example(),
                bank_membership_sha256=hashlib.sha256(json.dumps(banks, sort_keys=True).encode()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(run(), indent=2) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end="")
