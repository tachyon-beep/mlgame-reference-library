Reader coverage register
========================

Use `coverage.csv <coverage.csv>`_ to choose the next question for the private reader Page. The Page itself contains the original explanations and examples. The current handoff in the project’s sprint notes identifies it. This register records which parts have appeared and gives the editor somewhere to route every remaining mechanic.

Read the `offline guide <reader.md>`_ directly in this private checkout. It carries the saved reader Page’s title, section order and text. For each Page update, confirm the canonical saved blocks, refresh the offline guide, and run ``python scripts/wiki_check.py rules/wiki/reader.md`` with the PDF text extractor installed. Keep the Page title as the sole level-one Markdown heading and render its sections one level beneath it.

The corpus inventory was established at commit `ff62561`. The latest Page readback contains 20 section headings in 82 blocks. The register has **34 reader questions**. Eleven are published within the scope stated, four are partly answered and 19 are pending. The 15 questions with published material touch 56 named mechanics. For example, the worked shot uses equal strength and resistance; the rest of the strength comparison is still queued. A reference to a mechanic does not establish full treatment of that record or of its context.

Checking a lesson against its source
------------------------------------

Find the lesson heading in ``page_headings`` in the coverage register. Open the private `engineering review <../neutral/review.html>`_ and paste a matching ``page_ids`` value into **Search entries**. Each entry has links to the cited pages of the local PDF. A row can cover several headings, so choose the procedure that governs the particular claim.

For example, the two-roll charge exercise uses the `charge entry <../neutral/review.html#m.charge_in>`_ for the bonus distance and the one-inch stop. Its citations open PDF positions 21 and 27. The `engagement entry <../neutral/review.html#m.standing_contact_state>`_ covers why two nearby upright counters can remain unengaged. These links belong in the private review materials.

Choosing the next chapter
-------------------------

The open-board example shows how a side can win on presence despite scoring fewer points. Its campaign rewards remain queued in row 23. The withdrawal entries now distinguish ordinary breakaway, compelled escape and a campaign side leaving the battle. The charge exercise shows the boundary between reaching contact and stopping one inch short. The next example resolves a close attack and a reply with one profile per counter. Equipment choices, multiple targets and follow-up options remain queued. Keep special cases separate from the ordinary procedure.

Work one question, or a narrower part of it, per entry. For a large pending group, pick a single practical decision and give it its own row before drafting. For instance, separate market access from paying for an item, and separate an encounter’s deployment from its scoring. Keep optional choices, historical formats and unsettled interpretations tied to their conditions.

Reading and maintaining the CSV
-------------------------------

* ``order`` identifies the row. ``status`` is ``published``, ``partial`` or ``pending`` for the particular reader question and ``scope``.
* ``page_headings`` uses the visible saved section titles, separated by a vertical bar. ``page_ids`` identifies mechanics the saved text actually teaches, sometimes only one branch. ``queued_ids`` names specific mechanics to develop. A row can include both.
* ``other_contexts`` routes remaining records from the listed corpus contexts to that question. An explicit ID always wins. Every mechanic has one primary row; cross-topic relationships still belong in the reader explanation where relevant.
* ``assigned_count`` counts all records routed to the row. Of the 121 explicit assignments, 56 have published material and 65 are named in the queue. The remaining 2,265 use their context. All **2,386 mechanics** across 104 contexts are accounted for. This count measures inventory assignment only. Separate glossary, relationship, encounter and card-table rows are outside this denominator. Check those materials when an assigned mechanic depends on them.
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

    guide = Path("rules/wiki/reader.md").read_text()
    headings = [line[3:] for line in guide.splitlines() if line.startswith("## ")]
    registered = {h for row in rows for h in row["page_headings"].split(" | ") if h}
    assert len(set(headings)) == len(headings)
    assert set(headings) == registered, set(headings).symmetric_difference(registered)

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

Screening the searchable library
--------------------------------

Use the plain-text preflight above for the reader guide. For the separate searchable library, run this command from the project root with pypdfium2 installed in the chosen Python environment, Node, Playwright and Chromium available locally::

    python scripts/wiki_overlap_audit.py

The normal Playwright installation supplies Chromium. For an existing installation, set ``PLAYWRIGHT_MODULE`` to the Playwright package path and ``CHROMIUM_PATH`` to the browser executable, as for the viewer checks. Use ``--html PATH`` to check another build against the current registered inventory. The browser runs offline. The report gives rule IDs or catalogue page numbers, token positions, match lengths and source page numbers without printing the matched words.

The audit compares consecutive eight-token runs with the pinned 490-page source. It extends each hit to its full consecutive length at a source location. It checks the embedded JSON, individual string values, text visible on every article, and every unfiltered catalogue result page. It also applies the plain-text preflight’s known product and setting names and four verified two-word item headings to individual field values and rendered text. The shared name check also recognizes word boundaries inside identifiers such as underscore labels, dotted field names and namespace paths. The browser checks document titles, accessible labels, tooltips, image descriptions, placeholders and selectable option labels separately from the body text. Diagnostics identify the field or route and line without repeating the flagged name. The audit verifies the loaded file digest, article headings and IDs, and the IDs returned by pagination. Search-specific result permutations, image contents, other wording shorter than eight tokens and paraphrases fall outside this screen.

Opening an article with the keyboard focuses its heading. Browser Back restores the related link or the original filtered result, including on later catalogue pages. For library SHA-256 ``0b6036591a8f17db043392bf70e4caef20aab5ca3de7c659509798707e267b3c``, all 33,651 string values, 2,386 articles and 80 catalogue pages were checked. Twelve matching runs appear in the embedded table data. The rendered articles contain those twelve plus two further eight-number runs created by the displayed cell order. The longest run contains 48 numbers. One run includes a dice expression alongside eleven numbers. No run contained other words. The numbered catalogue pages produced no hits. The short-name and private-heading checks returned zero hits across the fields, articles, catalogue and interface labels.

Exit 0 means every reported match consists entirely of numbers or dice expressions. Exit 1 flags a checked name, a private item heading or another matched text run for editorial review. Exit 2 means the scan was incomplete. Numeric matches are reported for review of the tables themselves. The result is a textual screen with a specific source and scope.
