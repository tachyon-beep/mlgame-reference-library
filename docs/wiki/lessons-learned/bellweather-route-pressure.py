"""Count parties with a clean line within a cue budget against Cable Wranglers.

Run directly with Python 3. The restricted Dusk position and limits are
described in bellweather-route-pressure.md. SPDX-License-Identifier: MIT
"""
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import re
import csv
import sys

PACK = Path(__file__).resolve().parents[2] / "themes/the-one-who-stayed/playtest"
CAPS = "Wiring Privacy Voice Hands Memory Signal".split()


def requirements(text):
    return tuple((CAPS.index(name), int(level)) for name, level in
                 re.findall(r"(Wiring|Privacy|Voice|Hands|Memory|Signal) ([1-3])", text))


def read_panels():
    for block in (PACK / "programmes.md").read_text().split("\n## ")[1:]:
        ident = block.split()[0]
        for row in block.splitlines():
            if not re.match(r"^\| [IV]+[ (]", row):
                continue
            dial, *stages, _ = row.strip("|").split("|")
            routes = tuple(tuple(requirements(route) for route in cell.split("<br>")
                                 if "~~" not in route) for cell in stages)
            assert len(routes) == 3 and all(routes)
            yield ident, dial.strip(), routes


def add_hands(route):
    needs = dict(route)
    hands = CAPS.index("Hands")
    if needs.get(hands) == 3 or (hands not in needs and len(needs) == 3):
        return None
    needs[hands] = needs.get(hands, 0) + 1
    return tuple(needs.items())


def party_solver(skills):
    @lru_cache(None)
    def payments(route, leader, effort, tired, reserve):
        needs = dict(route)
        answers = set()
        for helper in [None, *(i for i in range(3) if i != leader and effort[i])]:
            people = [leader] if helper is None else [leader, helper]
            choices = [[k for k in skills[i] if k in needs] for i in people]
            choices[0].append(None)  # A leader may pay effort without contributing.
            for assignment in product(*choices):
                supplied = dict.fromkeys(needs, 0)
                for i, k in zip(people, assignment):
                    if k is not None:
                        supplied[k] += skills[i][k]
                gaps = [k for k in needs if supplied[k] < needs[k]]
                paid = tuple(v - (i in people) for i, v in enumerate(effort))
                if not gaps:
                    answers.add((paid, tired, reserve))
                elif len(gaps) == 1 and supplied[gaps[0]] + 1 == needs[gaps[0]]:
                    for i, k in zip(people, assignment):
                        if k != gaps[0]:
                            continue
                        if not tired & (1 << i):
                            answers.add((paid, tired | (1 << i), reserve))
                        if k == CAPS.index("Signal") and reserve:
                            answers.add((paid, tired, reserve - 1))
        return answers

    @lru_cache(None)
    def clean(stages, effort, tired, reserve, wrangler, cues):
        if not stages:
            return True
        if cues < len(stages):
            return False
        if cues > len(stages):
            for i in range(3):
                cap = 1 if tired & (1 << i) else 2
                if effort[i] < cap:
                    restored = tuple(v + (i == j) for j, v in enumerate(effort))
                    if clean(stages, restored, tired, reserve, wrangler, cues - 1):
                        return True
        for route in stages[0]:
            changed = add_hands(route) if wrangler else None
            for leader in range(3):
                if effort[leader] == 0:
                    continue
                # Route and leader are fixed before the World chooses. Allocation follows.
                options = [(route, wrangler)]
                if changed is not None:
                    options.append((changed, wrangler - 1))
                def continuation(req, remains):
                    if any(clean(stages[1:], *state, remains, cues - 1)
                           for state in payments(req, leader, effort, tired, reserve)):
                        return True
                    # A spent intervention expires. The crew can pay just its leader,
                    # fail, and retry. Failing without consuming a threat
                    # only loses effort and a cue in this restricted position.
                    if remains < wrangler and cues > len(stages):
                        paid = tuple(v - (i == leader) for i, v in enumerate(effort))
                        return clean(stages, paid, tired, reserve, remains, cues - 1)
                    return False

                if all(continuation(req, remains) for req, remains in options):
                    return True
        return False
    return clean


def main():
    team = {}
    for row in (PACK / "directory.md").read_text().split("## The six friends")[1].split("## Powers")[0].splitlines():
        if row.startswith("|") and requirements(row.split("|")[2]):
            team[row.split("|")[1].strip()] = dict(requirements(row.split("|")[2]))
    panels = list(read_panels())
    assert len(team) == 6 and len({p[0] for p in panels}) == 30
    conditions = [(3, 0), (3, 1), (6, 0), (6, 1), (6, 2), (6, 3)]
    headers = [f"cues{cues}_wranglers{count}" for cues, count in conditions]
    counts = [[0] * len(conditions) for _ in panels]
    print("party", *headers, sep=",")
    for party in combinations(team, 3):
        solver = party_solver([team[name] for name in party])
        totals = [0] * len(conditions)
        for panel, (_, _, routes) in enumerate(panels):
            results = [solver(routes, (2, 2, 2), 0, 2, enemy, cues)
                       for cues, enemy in conditions]
            assert results[0] >= results[1] and results[2] >= results[3] >= results[4] >= results[5]
            assert results[2] >= results[0] and results[3] >= results[1]
            for col, success in enumerate(results):
                counts[panel][col] += success
                totals[col] += success
        print("+".join(party), *totals, sep=",")
        solver.cache_clear()
    print("programme,dial", *headers, sep=",")
    for (ident, dial, _), totals in zip(panels, counts):
        csv.writer(sys.stdout).writerow((ident, dial, *totals))


if __name__ == "__main__":
    main()
