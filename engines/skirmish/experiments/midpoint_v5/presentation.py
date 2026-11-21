"""Descriptive route and map-identity audit, separate from the frozen score experiment."""

import argparse
from collections import Counter
import csv
from pathlib import Path

from demo import Match, lineup_for
from engine import Game
from experiments.layout_identity.audit import (
    classify,
    fixtures as layout_banks,
    overlap,
)
from experiments.midpoint_v5.run import HERE, ORDER, models
from experiments.workshop_v2_tiers.validate_tiers import score_char
from policy import choose
from spectator_policies import sampler
from train import save

PAIRS = tuple(zip(ORDER, ORDER[1:]))


def map_audit(workshop):
    banks = layout_banks()
    banks = {
        k: banks[k]
        for k in (
            "tier_fit",
            "tier_calibration",
            "regular_calibration",
            "prior_teacher_fit",
            "tier_confirmation",
            "regular_confirmation",
            "demo",
        )
    }
    names = sorted(set(workshop).union(*banks.values()))
    view_reports = {}
    for view in ("geometry", "policy", "typed_movement"):
        ids = classify(names, view)
        view_reports[view] = {
            "distinct_study_maps": len({ids[x] for x in workshop}),
            "matches_by_bank": {
                k: overlap(workshop, arr, ids) for k, arr in banks.items()
            },
        }
    return {"banks": {k: len(v) for k, v in banks.items()}, "views": view_reports}


def route(seed, ref, key, policies):
    game = Game("demo", seed, rules_version=5)
    ms = [policies[key], policies[key]]
    ms[ref] = policies["reference"]
    rng = [sampler(m, seed, side) for side, m in enumerate(ms)]
    first = "none"
    opening = []
    while not game.done:
        side = game.turn
        action = choose(game, ms[side], rng[side])
        event = game.step(action)
        traversed = event["route"]
        if side != ref and first == "none" and traversed in ("ladder", "stairs"):
            first = traversed
        if len(opening) < 2:
            opening.append((side, action, traversed))
    return first, score_char(game.winner, ref), opening


def opener(seed, ref, traces):
    """Find a first divergence in the first two decisions with an identifiable route change."""
    best = None
    for a, b in PAIRS:
        for d, (x, y) in enumerate(zip(traces[a], traces[b]), 1):
            if x[1] == y[1]:
                continue
            categories = {x[2], y[2]}
            if (
                x[0] != ref
                and y[0] != ref
                and categories & {"stairs", "ladder"}
                and len(categories) > 1
            ):
                rank = (
                    0 if categories == {"stairs", "ladder"} else 1,
                    ref,
                    d,
                    seed,
                    a,
                    b,
                )
                if best is None or rank < best:
                    best = rank
            break
    return best


def live_check(best, policies):
    _, ref, d, seed, a, b = best
    live = [
        Match(k, seed, policies, reference_side=ref, rules_version=5) for k in (a, b)
    ]
    for _ in range(d - 1):
        frames = [match.advance(None) for match in live]
        assert live[0].history[-1]["action"] == live[1].history[-1]["action"]
        assert (
            frames[0]["event"] == frames[1]["event"]
            and frames[0]["state"] == frames[1]["state"]
        )
    assert live[0].game.snapshot() == live[1].game.snapshot()
    assert live[0].game.rng.getstate() == live[1].game.rng.getstate()
    assert all(live[0].rngs[i].getstate() == live[1].rngs[i].getstate() for i in (0, 1))
    versions = {}
    for key, match in zip((a, b), live):
        frame = match.advance(None)
        entry = match.history[-1]
        assert entry["side"] != ref
        versions[key] = {
            "action": entry["action"],
            "event": frame["event"]["text"],
            "route": frame["event"]["route"],
        }
    for candidate in versions.values():
        candidate["action_probabilities"] = {}
        for key in (a, b):
            options = live[0].compare(d, key, policies)["choices"]
            candidate["action_probabilities"][key] = next(
                row["probability"]
                for row in options
                if row["action"] == candidate["action"]
            )
    return {"seed": seed, "reference_side": ref, "decision": d, "policies": versions}


def main(output):
    with (HERE / "results/matches.csv").open() as stream:
        ledger = list(csv.DictReader(stream))
    workshop = sorted({r["arena"] for r in ledger if r["arena"] != "demo"})
    policies, catalog = lineup_for(5, "midpoints")
    assert all(list(v) == list(policies[k]) for k, v in models().items())
    totals = {key: [Counter(), Counter()] for key in ORDER}
    changes = {f"{a}/{b}": [0, 0] for a, b in PAIRS}
    best = None
    for row in (r for r in ledger if r["arena"] == "demo"):
        seed = int(row["seed"])
        for ref in (0, 1):
            first, traces = {}, {}
            for key in ORDER:
                first[key], score, traces[key] = route(seed, ref, key, policies)
                assert score == row[f"{key}_ref{ref}"]
                totals[key][ref][first[key]] += 1
            for a, b in PAIRS:
                changes[f"{a}/{b}"][ref] += int(first[a] != first[b])
            example = opener(seed, ref, traces)
            if example is not None and (best is None or example < best):
                best = example
    save(
        output,
        {
            "map_audit": map_audit(workshop),
            "first_vertical_by_reference_seat": totals,
            "paired_route_changes_by_reference_seat": changes,
            "matched_example": live_check(best, policies),
            "series_identity": catalog["series_identity"],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
