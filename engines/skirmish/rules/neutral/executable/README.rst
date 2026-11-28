Running a single rule
=====================

From the repository root, give the runner a mechanic ID and a JSON object. The two-side priority procedure consumes die pairs in order. With no previous holder, the first two ties in this example require fresh rolls::

    python3 -m rules.neutral.executable run m.priority_duel '{"previous_holder":null,"pairs":[[4,4],[6,6],[5,2]]}'

The result gives side A priority and reports three consumed pairs. Use `describe` to read any English mechanic and its mechanical and neutral-terminology review notes. For an executable mechanic the record also includes named inputs, default values, fixtures and a module revision hash. An English-only record has `executable` set to false and `inputs` set to null. Card, territory and encounter lookups include both review results for their associated mechanics.

Example commands::

    python3 -m rules.neutral.executable describe m.recovery_roll
    python3 -m rules.neutral.executable describe m.campaign_line_upgrade
    python3 -m rules.neutral.executable list
    python3 -m rules.neutral.executable encounter scenario.guarded_supplies
    python3 -m rules.neutral.executable coverage
    python3 -m rules.neutral.executable coverage --pending
    python3 -m rules.neutral.executable check
    python3 -m rules.neutral.executable replay

The coverage command returns one status for every plain-English mechanic. An implemented rule resolves its stated operation. For example, the ordinary hit rule expects an eligible target in range. Scheduling, measuring that range and processing downstream injuries are separate operations. Some scenario procedures return an unresolved result when the source omits a tiebreak. Inspect the examples before composing operations. The replay command runs the specific decisions and dice in the worked battle.

Portable decision tables
------------------------

The JSON in `decision_tables.json <decision_tables.json>`_ is executable data. Version 1 declares each required boolean input. A row matches when all listed inputs equal their specified values. Read rows in order and return a copy of the first matching row's ``emit`` object. An empty predicate matches every input. An ``applies`` value of false leaves the ordinary rule available. Slot costs, modifiers and action-class IDs are returned as data for the calling procedure. The supplied interpreter and fixtures allow another language to check the same tables.

The Python procedures use named JSON-compatible inputs and fresh result objects. Their modules expose a ``RULES`` dictionary. Randomness enters through explicit die faces and participants' choices. The per-module case files join each input and expected output to its rule ID and source pages. The corpus validator covers the plain-English records and their reviews. The executable check verifies every registered procedure has cases, that its cases cite supporting pages, and that their actual results match the specified outputs.

Campaign lookups
----------------

A territory card identifies its benefits and the roster eligible for enhancements. For example, the six of diamonds gives the ordinary profile by default. Supply a roster identifier to apply any matching enhancement::

    python3 -m rules.neutral.executable territory diamonds 6 --roster roster_099

For a two-market enterprise, list the owner's card keys (suit initial and rank, ace through king numbered 1–13). The following operation resolves control of the ace of hearts with both its linked enterprises. The income procedure uses that same portfolio and accepts the actual die faces::

    python3 -m rules.neutral.executable run m.enterprise_card_h1 '{"controlled":["h1","h2","h3"],"classification":1}'
    python3 -m rules.neutral.executable run m.enterprise_link_income '{"card":"h1","controlled":["h1","h2","h3"],"classification":1,"faces":[3,4,6]}'

Both markets have page-indexed offers with neutral item keys. Row numbers start at one on each printed page. A variable price takes the base item price or the requisite dice as additional inputs::

    python3 -m rules.neutral.executable run m.market_list_226 '{"row":6,"roster":"roster_105"}'

A separately sold load on page 225 identifies its host with ``requires_host_profile`` and names the attack options it unlocks. For example, row 13 costs 10 currency and unlocks the penetration mode of the repeating sidearm. These two commands follow that purchase through to its short-range profile::

    python3 -m rules.neutral.executable run m.market_list_225 '{"row":13}'
    python3 -m rules.neutral.executable run m.profile_catalogue_burst '{"mode":"penetration","distance_inches":4}'

For page 230 rows 35 and 36 the market gives a price but the corresponding page 56 host table has no row for that load. The quotation reports this in ``mode_status``. A caller can record the purchase and leave attack resolution open.

Doors and movement
------------------

Use ``m.site_access_controls`` at setup and pass its lock result to ``m.door_state``.
The latter returns a door state with opening, lock and remaining wounds. Its
inspection stage reports whether it currently obstructs sight, movement and
measurement on either board. For example, an upright, unengaged unit beside
the correct terminal can open a locked door even when the door itself is far
away::

    python3 -m rules.neutral.executable run m.door_remote '{"door":{"opened":false,"locked":true,"wounds":4},"posture":"t.upright_free","terminal_gap":1,"linked":true,"reasoning":7,"faces":[4,5]}'

This roll totals seven after the terminal penalty. The returned door is open
and unlocked. Reuse the returned state when closing, forcing or attacking
the passage. Closing flags the opening for an occupant check. For
``m.door_collision``, supply the eligible tabletop escape endpoints. On a
failed test or an obstructed escape, supply three injury faces. For a
survivor supply measured clear endpoints on both sides and, if requested,
the random side. An endpoint's ``near_enemy`` flag records whether it is within
one inch of an opposing fighter. A successful emergency escape must avoid
every such endpoint. Forced displacement uses one only if unavoidable.

The printed rules on pages 17 and 21 make forcing or terminal unlocking
permanent. The ordinary defending side's access code has no explicit
permanent lock result. The door procedure reports that decision when needed.
The independent source-linked cases are in `doors_cases.json <doors_cases.json>`_.
