Reader coverage register
========================

Use `coverage.csv <coverage.csv>`_ to choose the next question for the private reader Page. The Page itself contains the original explanations and examples. The current handoff in the project’s sprint notes identifies it. This register records which parts have appeared and gives the editor somewhere to route every remaining mechanic.

The initial inventory used corpus commit `ff62561` and a direct read of the saved Page (10 headings in 33 blocks). It has **32 reader questions**. Six are published within the scope stated, five are partly answered and 21 are pending. The 11 questions with published material touch 23 named mechanics. For example, the worked shot uses equal strength and resistance; the rest of the strength comparison is still queued. A reference to a mechanic does not establish full treatment of that record or of its context.

Choosing the next chapter
-------------------------

Start with *When does each part of a round happen and who goes first?* The first example assumes a starting side. Explain how to establish it, then work a later tied round with the same two counters. Follow with *What can a downed counter do on its next activation?* so the recovery example has a playable next turn. Then cover sight and target selection on the two board types, followed by the phases of morale and individual flight. Those entries let a reader play through the introductory exchange. Tackle close contact and setup next.

Work one question, or a narrower part of it, per entry. For a large pending group, pick a single practical decision and give it its own row before drafting. For instance, separate market access from paying for an item, and separate an encounter’s deployment from its scoring. Keep optional choices, historical formats and unsettled interpretations tied to their conditions.

Reading and maintaining the CSV
-------------------------------

* ``order`` identifies the row. ``status`` is ``published``, ``partial`` or ``pending`` for the particular reader question and ``scope``.
* ``page_headings`` uses the visible saved section titles, separated by a vertical bar. ``page_ids`` identifies mechanics the saved text actually teaches, sometimes only one branch. ``queued_ids`` names specific mechanics to develop. A row can include both.
* ``other_contexts`` routes remaining records from the listed corpus contexts to that question. An explicit ID always wins. Every mechanic has one primary row; cross-topic relationships still belong in the reader explanation where relevant.
* ``assigned_count`` counts all records routed to the row. At the initial inventory, 114 were assigned explicitly (23 with published material and 91 named in the queue). The remaining 2,272 used their context. All **2,386 mechanics** across 104 contexts are accounted for. This count measures inventory assignment only. Separate glossary, relationship, encounter and card-table rows are outside this denominator. Check those materials when an assigned mechanic depends on them.
* Before writing, read the saved Page, the linked rules by ID and applicable private qualifications. Write an independent example and check it against an executable procedure when available. Keep citations, rule IDs, source-specific wording and visual material out of the reader draft. Use the editorial preflight described in the sprint handoff.
* Change a row’s published scope only after reading the saved Page back. Recheck its headings when they move or change. Move newly taught IDs from the queue or context group to their own explicit row if useful. Recalculate the counts when the corpus changes; a newly added record starts in the queue.

Integrity check
---------------

Run this from the project root. It reads the committed mechanics and the working register so an editor can check proposed register changes before committing them. If the inventory grows, compare each changed group with its question and update its recorded count::

    python3 - <<'PY'
    import csv
    import json
    import subprocess
    from collections import Counter
    from pathlib import Path

    raw = subprocess.check_output(["git", "show", "HEAD:rules/neutral/mechanics.json"])
    records = json.loads(raw)["mechanics"]
    rules = {record["id"]: record for record in records}
    contexts = {record["context"] for record in records}
    assert len(records) == len(rules)
    with Path("rules/wiki/coverage.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))

    ids, groups = {}, {}
    assert len({row["order"] for row in rows}) == len(rows)
    for row in rows:
        status = row["status"]
        assert status in {"published", "partial", "pending"}
        assert bool(row["page_headings"]) == bool(row["page_ids"]) == (status != "pending")
        if status == "published":
            assert not (row["queued_ids"] or row["other_contexts"])
        for field in ("page_ids", "queued_ids"):
            for key in row[field].split():
                assert key in rules and key not in ids, key
                ids[key] = row["order"]
        for context in row["other_contexts"].split():
            assert context in contexts and context not in groups, context
            groups[context] = row["order"]
    assert set(groups) == contexts, contexts.symmetric_difference(groups)
    counts = Counter(ids.get(key, groups[record["context"]]) for key, record in rules.items())
    assert counts == {row["order"]: int(row["assigned_count"]) for row in rows}
    print(len(rules), "mechanics assigned once across", len(rows), "reader questions")
    print(dict(Counter(row["status"] for row in rows)))
    PY
