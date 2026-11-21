Neutral rules corpus
====================

Start with `terms.json <terms.json>`_. Its concepts supply the preferred vocabulary for `relationships.json <relationships.json>`_ and `mechanics.json <mechanics.json>`_. Each file contains an object with one array named for its collection. IDs are stable across label edits. The `source concordance <source-concordance.csv>`_ maps every concept back to a short lookup cue and pages in the local book. The generated `source index <source-index.csv>`_ pairs each citation with its printed page, PDF position and direct page link. For a term it includes the concordance lookup cue. For a relationship it includes the cues for its role endpoints. These cues identify concepts across the book and can differ from the heading on the cited page.

For example, an incapacitated unit still occupies the board. Casualty removal takes it off the board. Campaign injury absence prevents participation in a later battle. Flight is another way to leave and can count as a casualty for scenario purposes. These concepts have different effects on recovery eligibility, scoring and roster availability.

Building the reviewed Markdown rulebook
--------------------------------------

The `Skirmish Rulebook <rulebook/README.md>`_ is generated from the neutral collections. Edit mechanical fields and lookup values in the corresponding rule records. Update the callable procedure and its cases in ``executable/`` when its behavior changes. The `edition outline <rulebook-edition.json>`_ holds chapter order, reviewed discussions, examples and the revision register. Each mechanic has one chapter placement.

From the repository root, regenerate the Markdown and verify a separate clean build::

    python3 rules/neutral/build_rulebook.py
    python3 rules/neutral/build_rulebook.py --check

Use ``--output DIRECTORY`` for a separate edition. The corpus validator also runs the clean-build comparison. Run ``python3 -m rules.neutral.executable check`` to check the procedures and ``python3 -m rules.neutral.executable replay`` to replay the worked battle.

Playing and querying
--------------------

`battle-slice.json <battle-slice.json>`_ contains the setup, ordered rule IDs, original decisions and dice, expected states and boundary examples for a two-side open-board battle. Use the profile, positions and cards from its setup, then follow the procedure with chosen actions and rolled dice. Its worked example gives a second way to use it as a test fixture. Both sides field ten line members from existing rosters. The example resolves movement, opposed attacks and saves, incapacitation, recovery, collective morale, individual flight and round-end victory. A separate boundary example covers a directly opposed ability check.

A mechanic names its actor, timing, conditions, optional choice and check, state change, exceptions, references and pages. Null means that step is absent. Context identifies the kind of procedure. Its conditions and the invoking profile, card, scenario or campaign determine whether it applies. Numeric parameter tables are included for selected reusable rules. Relationship cardinality counts participants in one relationship instance. For example, a one-to-one attacker/recipient pair can occur many times during a battle. Cross-references can be cyclic because trigger and response rules link in both directions.

Open the `offline review <review.html>`_ to search by words, a stable rule ID or an exact PDF page such as ``p. 28``. Select “Only rules with source ambiguities” to review unresolved wording. This filter works with page and text searches. A page search also shows the coverage status for its section and opens that PDF page even if it has no extracted entries. Each result links to its source. To retrieve a rule from the machine-readable collection with Python, run from this directory::

    import json
    from pathlib import Path

    rules = json.loads(Path("mechanics.json").read_text())["mechanics"]
    by_id = {rule["id"]: rule for rule in rules}
    print(by_id["m.recovery_outcome"])

Encounter collections
---------------------

The `walled encounter collection <walled-encounters.json>`_ maps the six encounters on pages 330–336 to their setup, battle events, ending and campaign rewards. The argument map supplies encounter-specific parameters for shared procedures. When the late scarcity phase applies, pass the regular rewards through ``m.scarcity_reward_override`` after resolving ownership and victory. Use the collection with the ordinary battle sequence. Page 332, for example, counts containers to determine victory, but uses objective points when awarding command experience. Page 335 mentions a point leader without providing a scoring system. Its experience procedure reports the unresolved award.

The `open-board encounter collection <open-encounters.json>`_ covers pages 337–343. Look up a sequence with ``python3 -m rules.neutral.executable encounter scenario.open_presence``. Its verdict uses the remaining units on the board while its currency wording combines objective points and the battle result. When those give different rankings the currency procedure reports the mismatch. For the container raid, the ending procedure can settle the transfer from the defender’s available currency. For the captive release, standing uses the number freed and commander experience uses the number who also left the board.

The `narrative encounters <narrative-encounters.json>`_ cover all thirteen configurations on pages 344–364. For the central defence, inspect ``m.holdout_wave`` for the two reserve instructions, their differing timing, and the multiplayer exception. For the moving cargo encounter, a carrier that fled still contributes its markers to income. A carrier removed as a casualty loses them.

Page 352 supplies its own six-entry ability table. Its second entry applies burning to a ranged item, while the general version on page 52 applies it to a contact item. Each has its own stable mechanic ID. The `environment encounter collection <environment-encounters.json>`_ covers all five encounters on pages 365–371. Each entry connects deployment, in-battle decisions, termination and rewards. For example, an escaped unit in the opposite-edge crossing leaves both the crew size and casualty count used by later morale tests.

The page 372 selector maps all 18 roll outcomes to neutral scenario identifiers and destination pages. The `twelve campaign encounters <campaign-encounters.json>`_ and `six multiplayer campaign encounters <campaign-multiplayer-encounters.json>`_ link every selector result to its setup, decisions, ending and rewards. Pages 392–393 supply two `additional multiplayer encounters <multiplayer-encounters.json>`_. The `retiring-roster encounter <retirement-encounter.json>`_ on pages 404–405 ends the attacking roster’s campaign whatever the outcome.

Tactical cards
--------------

The `card index <tactical-cards.json>`_ preserves the printed order of all 217 rows on pages 419–433. Each copy links to its neutral rule, deck and any printed board restriction. A repeated copy has its own ID. Roster deck keys use the first page of the corresponding roster. A pack symbol identifies the printing, while the table heading determines access. The `card concordance <review-data/card-concordance.json>`_ keeps original lookup names and pack symbols in provenance.

From the project root, run ``python3 -m rules.neutral.executable card 425 13`` to inspect the second hire card, or ``python3 -m rules.neutral.executable describe m.card_deck`` for default deck construction. Card procedures take resolved board measurements, choices and dice as inputs. When a procedure implements several cards, the index supplies its fixed arguments alongside the rule ID.

Skill acquisition
-----------------

The `skill selection table <skill-sets.json>`_ links ten groups of six die faces to individual effects. A single acquired skill can invoke multiple mechanics. Two logistics slots substitute different effects in the changing-resource campaign. Pages 90 and 144 give the roll order, with the two additional groups present on page 144. Pages 90–95 define the effects; pages 170 and 205 supply the alternative advancement procedures. The executable lookup returns the acquired slot, its applicable effect IDs and the number of dice consumed.

Executable procedures
---------------------

The independent `rules-as-code package <executable/README.rst>`_ runs selected mechanics with supplied choices and dice. Each callable uses the same stable ID as its plain-English procedure. Run ``python3 -m rules.neutral.executable coverage`` from the project root for the current per-rule implementation ledger.

Scope and verification
----------------------

`coverage.csv <coverage.csv>`_ accounts for all 490 pages in contiguous ranges. Each range records its review status and outstanding work. The equipment tables on pages 55–61 and 63–65 store 291 selectable profiles under the stable rule prefix ``m.profile_catalogue_``. Each named mode has a printed data-row number, range bands, accuracy modifiers, attack ratings, ammunition target and linked properties. A range may be numeric, ``engagement``, ``template`` or an object with ``user_strength_multiplier``. A relative rating uses ``user_modifier``. A printed asterisk becomes ``special`` and follows the linked procedure or source qualification. An absent range, rating or supply target is JSON null. A dash in an accuracy or penetration modifier means zero. Pages 23–26 map all 52 conditional-action headings. The movement review on pages 27–29 covers terrain, involuntary movement and falls, including the community barricade convention and the unspecified fragile-floor die threshold. Every printed heading and table entry on pages 47–51 has been checked, including all campaign injury results and all five ability-risk outcomes. The 22 ability listings on pages 52–54 have all been checked, with source uncertainties marked in their records. Pages 325–326 cover battlefield setup, campaign reward changes, crew selection and tactical cards. Their review includes the recommended open-board size and the repeated card in the 13-card compensation deck. The source index includes historical page 466, which the current action summary on page 26 explicitly references for one encounter. A citation establishes evidence for the individual entry. A completed range records completion of the initial extraction. The independent review can reopen it when a missing operation or parameter table is found. The executable coverage command separately lists every rule awaiting a callable procedure. A citation into a historical range preserves that range’s historical disposition. Bibliographic pages are indexed separately.

Every mechanic has two findings in `rule-audit.csv <rule-audit.csv>`_. The mechanical review checks the complete operation within its stated scope, including roll direction, timing, thresholds, actor or recipient, exceptions and state changes. The expression review checks the labels against the glossary, removes setting names and fiction, and checks that descriptions and examples use original wording. The record digest binds both findings to the exact reviewed JSON object. Run the validator for the current number of passes and qualified records. The ledger distinguishes the two sets. Review text and lookups live outside the neutral entries.

The `whole-book review <review-data/whole-book-review.json>`_ records an independent check of the 490-page inventory, direct comparisons across all eight active parts, the individual boundary probes and corrections. The snapshot hashes identify the versions examined before corrections.

The `integration source review <review-data/integration-source-review.json>`_ records the final combat, roster, skills and equipment checks, the terminology scan, and the tested corpus hashes. That checkpoint covered the 2,208 English mechanics inventoried at revision f114396. The current registry also includes independently reviewed historical variants. Individual audit records identify where a source qualification or participant decision affects a result.

The `source-first chapter review <review-data/chapters/README.md>`_ tracks the current migration. Each chapter has a JSON Lines ledger keyed by PDF page and source location. Follow its rule IDs or exclusion reason, mechanical disposition and terminology disposition to verify coverage. Superseded rules are playable under their historical context. Run the validator for current counts of signed chapters and open findings. Independent random source samples follow chapter signoff.

The supplementary source checks cover `28 sampled entries <review-data/sample-audit.csv>`_ and `12 movement and activation entries <review-data/movement-sample.csv>`_. The `compilation notes <review-data/compilation-notes.json>`_ contain 8 entries for clarifications labelled YAQ by the source. The offline reviewer attaches each to the relevant mechanic and identifies its origin.

For maintenance, identify the glossary concept before writing a rule. Reuse its ID for the same state or quantity. Introduce a new concept when substitution would change an actor, permissible action, check, timing or outcome. Record its source lookup and reconcile affected records before reviewing them. Check both review questions again after changing a mechanic.

After an edit, regenerate the reviewer and source index from the project directory, then run the dependency-free verification::

    python3 rules/neutral/build_review.py
    python3 rules/neutral/validate.py

The validator checks that the published reviewer and its page index match the reviewed data. It also checks the PDF fingerprint, preferred-term uniqueness, ID and role integrity, reference endpoints, page coverage, glossary concordance, audit digests and worked battle arithmetic. The check for textual overlap during preparation also compared the active descriptions against all pages of the source. The individual expression reviews cover shorter names and labels that phrase matching can miss.

Source and boundaries
---------------------

The supplied `local PDF <../necromunda_Official-Rules.pdf>`_ is the *Necromunda Comprehensive Rulebook* compilation. Page 1 retains revision 6.02.5 dated 27 October 2019. The governing title on page 2 gives revision 7.03 dated 26 November 2019, confirmed by the change entry on page 490. The compilation combines published material, errata and marked community interpretations. All page numbers here use the one-based PDF position and the corresponding printed page. The printed page body is the locator. For example, the contents lists the open-board encounter at 336 and its text is on page 337.

The `audit <rule-audit.csv>`_ records ambiguities at the point of use. On page 327 the patrol detection paragraph and table differ about facing. Pages 47 and 68 use different timing and granularity for ordinary protection and special fields. Page 337 determines victory by board presence and awards several campaign benefits by objective points. Its income wording leaves a case open when the side leading on points differs from the winner. Pages 143, 169 and 204 give two distinct treatments of excess experience at a line-member improvement, so their procedures identify the campaign mode.

Optional modules require their stated enabling conditions. The alternate profiles on pages 410–412 identify editorial adaptations. Pages 434–489 preserve historical procedures. One concrete version difference is patrol movement on a tie. Page 327 changes facing and then permits the defender to move, while page 481 changes facing alone. Page 481 also limits a non-tied move by the lower die. The active patrol procedure cites page 327.

The project’s `requirements register <../../requirements.csv>`_ and `earlier coverage register <../coverage.csv>`_ provided leads for the initial battle checks. Demo adaptations remain in the requirements register. Examples include graph-edge movement (D06), a range mask (D07), an 18-round episode limit (D09) and graph-based recovery assistance (D13). The neutral corpus uses inch measurements, source target declaration, the one-inch helper radius and the scenario’s end-of-round presence check.
