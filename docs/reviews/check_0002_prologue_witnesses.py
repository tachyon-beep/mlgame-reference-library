# SPDX-License-Identifier: MIT
"""Check two round-one clean-finish strategies against every helper response.

This is a small witness checker, not a referee, minimax solver or full Docket
conformance proof. It reads the current printed routes and member profiles.
Scope: PL-02/03, CH-05/07/08; three stage attempts, no concessions, no items.
One ordinary helper can raise one existing clause by one per attempt, at most
three times in the round. Each member starts with effort 3 and no Fatigue.
Run from any directory with Python's standard library.
"""

from itertools import product
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


def clauses(text):
    return dict((name, int(level)) for name, level in
                re.findall(r"([A-Z][a-z]+) ([1-3])", text))


def row(text, prefix):
    return next(line.split("|")[1:-1] for line in text.splitlines()
                if line.startswith(prefix))


def inputs():
    alice = (ROOT / "games/sentence-first-card/alice/manual/manual.md").read_text()
    people = alice.split("### Down the Rabbit-Hole", 1)[1]
    profiles = {name: clauses(row(people, f"| {name} |")[1])
                for name in ("Curious Alice", "Alice, Nine Feet High")}
    panels = row(alice, '| O2 “EAT ME” |')[1:4]
    routes = [clauses(panels[0].split(" · or ")[1]),
              clauses(panels[1].split(" · or ")[0]),
              clauses(panels[2].split(" · or ")[0])]
    yield "Alice O2, routes B/A/A", profiles, routes, [
        [("Curious Alice", "Curiosity")],
        [("Curious Alice", "Curiosity")],
        [("Alice, Nine Feet High", "Tall")],
    ]

    prelude = (ROOT / "games/tows-card/playtest/prelude.md").read_text()
    directory = (ROOT / "games/tows-card/playtest/directory.md").read_text()
    profiles = {name: clauses(row(directory, f"| {name} |")[1])
                for name in ("Nadia", "Devon")}
    panels = row(prelude.split("## O2 —", 1)[1], "| I |")[1:4]
    routes = [clauses(panels[0].split("<br>")[1]),
              clauses(panels[1].split("<br>")[1]),
              clauses(panels[2].split("<br>")[0])]
    yield "TOWS O2, routes B/B/A", profiles, routes, [
        [("Nadia", "Hands")],
        [("Devon", "Memory")],
        [("Nadia", "Hands"), ("Devon", "Memory")],
    ]


def check(profiles, routes, plan, responses):
    effort = dict.fromkeys(profiles, 3)
    fatigued = set()
    for route, sources, raised in zip(routes, plan, responses, strict=True):
        demand = route.copy()
        if raised is not None:
            assert demand[raised] < 3
            demand[raised] += 1
        assert 1 <= len(sources) <= 2
        assert len({name for name, _ in sources}) == len(sources)
        supplied = dict.fromkeys(demand, 0)
        for name, capability in sources:  # first source leads, optional second assists
            assert effort[name] > 0
            assert capability in demand and profiles[name][capability] > 0
            effort[name] -= 1
            supplied[capability] += profiles[name][capability]
        deficits = [cap for cap in demand if supplied[cap] < demand[cap]]
        if deficits:
            assert len(deficits) == 1
            cap, = deficits
            assert demand[cap] - supplied[cap] == 1
            eligible = [name for name, ability in sources
                        if ability == cap and name not in fatigued]
            assert eligible, (demand, sources, fatigued)
            fatigued.add(eligible[0])
            supplied[cap] += 1
        assert all(supplied[cap] >= value for cap, value in demand.items())
    return True


def main():
    for title, profiles, routes, plan in inputs():
        assert len(routes) == 3 and len(profiles) == 2
        options = [[None] + [cap for cap, value in route.items() if value < 3]
                   for route in routes]
        totals = []
        for helpers in (1, 2, 3):
            count = 0
            for responses in product(*options):
                if sum(value is not None for value in responses) > helpers:
                    continue
                assert check(profiles, routes, plan, responses)
                count += 1
            totals.append(count)
        print(f"{title}: clean in 3 ticks against {totals} response sequences "
              "with 1/2/3 local helpers")
    # Negative control: the Alice witness needs the second-stage push.
    _, profiles, routes, plan = next(inputs())
    weakened = {name: values.copy() for name, values in profiles.items()}
    weakened["Curious Alice"]["Curiosity"] = 1
    try:
        check(weakened, routes, plan, (None, "Curiosity", None))
    except AssertionError:
        print("Negative control: insufficient contribution correctly rejected")
    else:
        raise AssertionError("Checker accepted an impossible contribution")


if __name__ == "__main__":
    main()
