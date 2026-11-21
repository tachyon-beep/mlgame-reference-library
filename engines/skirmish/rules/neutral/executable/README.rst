Running a single rule
=====================

From the repository root, give the runner a mechanic ID and a JSON object. The two-side priority procedure consumes die pairs in order. With no previous holder, the first two ties in this example require fresh rolls::

    python3 -m rules.neutral.executable run m.priority_duel '{"previous_holder":null,"pairs":[[4,4],[6,6],[5,2]]}'

The result gives side A priority and reports three consumed pairs. Each procedure accepts its own named inputs. The runner's description includes the source-linked English entry, input names, default values, fixtures, review qualification and revision hashes::

    python3 -m rules.neutral.executable describe m.recovery_roll
    python3 -m rules.neutral.executable describe m.campaign_line_upgrade
    python3 -m rules.neutral.executable list
    python3 -m rules.neutral.executable encounter scenario.guarded_supplies
    python3 -m rules.neutral.executable coverage
    python3 -m rules.neutral.executable check
    python3 -m rules.neutral.executable replay

The coverage command returns one status for every plain-English mechanic. An implemented rule resolves its stated operation. For example, the ordinary hit rule expects an eligible target in range. Scheduling, measuring that range and processing downstream injuries are separate operations. Some scenario procedures return an unresolved result when the source omits a tiebreak. Inspect the examples before composing operations. The replay command runs the specific decisions and dice in the worked battle.

Portable decision tables
------------------------

The JSON in `decision_tables.json <decision_tables.json>`_ is executable data. Version 1 declares each required boolean input. A row matches when all listed inputs equal their specified values. Read rows in order and return a copy of the first matching row's ``emit`` object. An empty predicate matches every input. An ``applies`` value of false leaves the ordinary rule available. Slot costs, modifiers and action-class IDs are returned as data for the calling procedure. The supplied interpreter and fixtures allow another language to check the same tables.

The Python procedures use named JSON-compatible inputs and fresh result objects. Their modules expose a ``RULES`` dictionary. Randomness enters through explicit die faces and participants' choices. The per-module case files join each input and expected output to its rule ID and source pages. The corpus validator covers the plain-English records and their reviews. The executable check verifies every registered procedure has cases, that its cases cite supporting pages, and that their actual results match the specified outputs.
