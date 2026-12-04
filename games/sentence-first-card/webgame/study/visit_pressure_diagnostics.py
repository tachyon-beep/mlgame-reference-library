"""Matched, unopposed sensitivity checks for the TOWS and Alice visit-pressure study."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from webgame.study import visit_pressure as base


# The cyclic order follows printed 2 -> 1 capability pairs, not narrative equivalence.
CAPS = dict(
    zip(
        ("Wiring", "Signal", "Memory", "Hands", "Voice", "Privacy"),
        ("Small", "Curiosity", "Lessons", "Tall", "Nerve", "Manners"),
    )
)


def roster_equivalence(tows, alice):
    alice_by_profile = {profile: name for name, profile in alice.items()}
    renamed = {
        name: alice_by_profile[
            tuple(sorted((CAPS[cap], level) for cap, level in profile))
        ]
        for name, profile in tows.items()
    }
    if len(renamed) != 6 or len(set(renamed.values())) != 6:
        raise ValueError(
            "The issued rosters do not have the stated one-to-one correspondence"
        )
    return renamed


def level_one(stages):
    return tuple(
        tuple(tuple((cap, 1) for cap, _ in line) for line in stage) for stage in stages
    )


def either_clause(stages):
    # Choosing one clause as sufficient is a deliberately large, diagnostic relaxation.
    # It keeps the capability names and printed levels of every currently open route.
    return tuple(
        tuple(sorted({(clause,) for line in stage for clause in line}))
        for stage in stages
    )


def conversion_reason(stages, party, cost_at_level_one):
    if cost_at_level_one is None:
        return "clause_coverage"
    # Repeat each stage with fresh boost allowances, then check whether all those
    # individual successes could coexist under the actual once-per-visitor rule.
    individually_possible = all(
        any(
            not card
            for route in stage
            for _, _, card in base.route_options(route, party)
        )
        for stage in stages
    )
    return "shared_boosts" if individually_possible else "single_stage_levels"


@cache
def bare_route_gaps(required, party):
    """Minimum number of unmet clauses on one route for each choice of who boosts."""
    result = {0: len(required)}  # A leader may pay without contributing.
    needed = dict(required)
    for count in (1, 2):
        for members in combinations(range(len(party)), count):
            choices = [
                [(cap, n) for cap, n in party[i] if cap in needed] for i in members
            ]
            for values in product(*choices):
                # Any positive contributor may lead. A second one may only assist.
                for booster in (None, *members):
                    supplied = Counter()
                    for member, (cap, value) in zip(members, values):
                        supplied[cap] += value + (member == booster)
                    gaps = sum(supplied[cap] < threshold for cap, threshold in required)
                    mask = 0 if booster is None else 1 << booster
                    result[mask] = min(result.get(mask, len(required)), gaps)
    return tuple(result.items())


def minimum_bare_concessions(stages, party):
    """Count missed stage clauses directly without modelling a Reply."""
    totals = {0: 0}
    for stage in stages:
        following = {}
        for line in stage:
            for boost, gaps in bare_route_gaps(line, party):
                for spent, total in totals.items():
                    if spent & boost:
                        continue
                    mask = spent | boost
                    if mask not in following or total + gaps < following[mask]:
                        following[mask] = total + gaps
        totals = following
    return min(totals.values())


def examine(profiles, rows):
    result = Counter()
    for (target, _), stages in rows.items():
        modified = {
            "level_one": level_one(stages),
            "either_clause": either_clause(stages),
            "both_relaxations": either_clause(level_one(stages)),
        }
        always_multi = all(all(len(route) > 1 for route in stage) for stage in stages)
        for size in (1, 2, 3):
            for party in combinations(profiles.values(), size):
                bare, funded = base.minimum_spend(stages, party)
                gaps = minimum_bare_concessions(stages, party)
                if (gaps == 0) != (bare is not None) or (gaps <= 1) != (
                    funded is not None
                ):
                    raise ValueError(
                        "Direct concession minimum disagrees with bare/funded feasibility"
                    )
                result[f"minimum_conceded_clauses_{gaps}"] += 1
                if gaps == 1 and target in {"P10", "P28", "P30", "T1", "T2", "T3"}:
                    result["minimum_one_on_finale_or_trial"] += 1
                result["cases"] += 1
                result["bare_feasible"] += bare is not None
                result["bare_six"] += bare == 6
                for label, counterfactual in modified.items():
                    cost, _ = base.minimum_spend(counterfactual, party)
                    if bare is not None and (cost is None or cost > bare):
                        raise ValueError(f"{label} made a bare case harder")
                    result[f"{label}_feasible"] += cost is not None
                    result[f"{label}_six"] += cost == 6
                    result[f"baseline_six_still_six_{label}"] += bare == cost == 6
                    if label == "level_one" and bare is None and funded is not None:
                        reason = conversion_reason(stages, party, cost)
                        result[f"funded_conversions_{reason}"] += 1
                if bare is None:
                    continue
                result["six_forced_by_printed_multi_at_all_three"] += (
                    bare == 6 and always_multi
                )
                if always_multi and bare != 6:
                    raise ValueError(
                        "A no-kit clean line cannot use one source on a route with multiple clauses"
                    )
                failures = 0
                failures_with_card = 0
                for stage in range(3):
                    alone, supported = base.minimum_spend(
                        stages, party, unassisted_stage=stage
                    )
                    failures += alone is None
                    failures_with_card += supported is None
                    result[f"bare_fails_when_stage_{stage + 1}_unassisted"] += (
                        alone is None
                    )
                result[f"baseline_fails_{failures}_of_three_unassisted_stages"] += 1
                result[
                    "baseline_survives_all_three_separate_restrictions_with_reply"
                ] += failures_with_card == 0
                if (failures == 3) != (bare == 6):
                    raise ValueError(
                        "Fully assistant-dependent cases must have minimum effort six"
                    )
    # Include explicit zeros for the stage-dependence table.
    for n in range(4):
        result.setdefault(f"baseline_fails_{n}_of_three_unassisted_stages", 0)
    return dict(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "tows",
        type=Path,
        help="supplied TOWS PDF or its extracted embedded manuscripts",
    )
    parser.add_argument(
        "--alice", type=Path, default=base.ROOT / "webgame/data/stock.json"
    )
    args = parser.parse_args()
    tows, alice = base.tows_stock(args.tows), base.alice_stock(args.alice)
    findings = {
        "source_digests": {
            "Alice stock": sha256(args.alice.read_bytes()).hexdigest(),
            **base.SOURCES,
        },
        "equivalent_rosters": roster_equivalence(tows[0], alice[0]),
        "TOWS": examine(*tows),
        "Alice": examine(*alice),
    }
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
