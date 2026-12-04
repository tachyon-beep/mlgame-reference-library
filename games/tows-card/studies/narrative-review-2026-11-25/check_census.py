# SPDX-License-Identifier: MIT
"""Check the structured claims in the Bellweather editorial census."""
from collections import defaultdict
from graphlib import TopologicalSorter
from pathlib import Path

sections = Path(__file__).with_name("census-claims.md").read_text().split("\n\n")

def rows(header):
    table = next(part for part in sections if part.startswith(header))
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines()[2:]]

members = defaultdict(set)
lineage = TopologicalSorter()
for first, relation, second, occasion, source in rows("| First person"):
    assert first != second, (first, relation, source)
    if relation == "parent":
        lineage.add(second, first)
        roles = ("children", "parents")
    else:
        assert relation == "sister", relation
        roles = ("siblings", "siblings")
    members[first, occasion, roles[0]].add(second)
    members[second, occasion, roles[1]].add(first)
list(lineage.static_order())

ages = {}
for person, occasion, value, source in rows("| Person | Occasion | Age,"):
    age = int(value)
    assert age >= 0 and ages.setdefault((person, occasion), age) == age, (person, occasion, source)

exact_totals = {}
for person, occasion, role, minimum, exact, source in rows("| Person | Occasion | Role"):
    known = len(members[person, occasion, role])
    assert int(minimum) >= 0, (person, source)
    if exact:
        key = (person, occasion, role)
        total = int(exact)
        assert exact_totals.setdefault(key, total) == total, (key, source)
        assert total >= max(known, int(minimum)), (key, source)

for person, occasion, role, minimum, _, source in rows("| Person | Occasion | Role"):
    key = (person, occasion, role)
    if key in exact_totals:
        assert exact_totals[key] >= int(minimum), (key, source)

print("Age and family claim checks passed.")
