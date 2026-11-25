# Clause coverage for v26.03

[v26.03.csv](v26.03.csv) indexes numbered rules and their lettered paragraphs by one-based PDF page. Each ID occurs once. A parent row does not confer coverage on its children. Examples belong to their enclosing rules. The shorthand charts in §§11.2–11.6 are secondary references (§11.1.2) and receive no independent clause IDs. The first pass covers text interpretation. Recovered model checks are recorded alongside their assumptions. A text review or a passing bounded check does not certify a clause as proved.

The source is the [publisher PDF](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf), SHA-256 ffd36071034aeae240cb319b13be1dae1d265c4598b44fbbfb90c86297a4523e. The index was extracted from its layout-preserving text on pages 4–98. Validation checked uniqueness and sequential numbering within rule families and lettered subclauses.

## Chapter 1

[Game concepts](GAME-CONCEPTS.md) covers all 264 chapter 1 entries, including the ten earlier victory and agenda reviews. Eleven recovered TLA+ configurations were rerun. F-012 asks about impossible memory cleanup. F-013 and F-014 propose editorial corrections. A separate counter-host probe identifies a recovered-model defect. [Feedback register](UPSTREAM-FEEDBACK.md)

## Chapters 2–5

| Chapter | Review | Examples that distinguish readings |
|---|---|---|
| 2 | [Parts of a card](CARD-PARTS.md), 71 clauses | Neutral identities, unbounded influence, absent and zero fields, printed and effective subtypes. |
| 3 | [Card types](CARD-TYPES.md), 82 clauses | Baba Yaga before and after it gains Corroder’s interface ability. |
| 4 | [Zones](ZONES.md), 123 clauses | Search disclosure before or after shuffling, Lotus Haze moving an upgrade into the attacked server, host cleanup. |
| 5 | [Turn structure](TURN-STRUCTURE.md), 97 clauses | Corp-turn access priority, discards during encounters, a Terminal third action with MirrorMorph. |

These four reviews added 367 first reviews and retained the six earlier case references. F-015–F-021 distinguish one open referent question, five editorial corrections and one superseded card ruling. [Feedback register](UPSTREAM-FEEDBACK.md)

## Timing and checkpoint review

The TIMING analysis covers every numbered rule and lettered subclause of §§9.2 and 10.3, with five distinguishing traces. The score check also retains its SCORE analysis. [Clause findings](TIMING-CHECKPOINTS.md)

## First review

Each text-reviewed row points to a case family below. These are local deductions with ordinary rules in force. Named overrides and further dependencies retain independent coverage obligations. Use the [destination and victory walkthrough](../../DESTINATIONS-AND-VICTORY.md) alongside the table.

| ID | Position and first consequential step | Conclusion and derivation |
|---|---|---|
| HQ | One root upgrade, two hand cards, ordinary limit one. Choose the hand opportunity and replace the access. | The choice exhausts the hand allowance (§7.3.5c). The completed access count stays zero (§7.3.6). The root card remains eligible (§7.4.4). A menu that ends the breach or offers another hand draw is wrong. Under §7.3.4b the named override changes who selects the hand card. |
| DECK | In a two-selection breach, inspect the top card and leave it there. An effect now inserts a new card on top. | §7.4.7a recomputes the highest eligible object, so the next deck selection sees the inserted card. The Corp has no access-derived right to inspect either (§7.1.2). Reverse the traversal for the specific §7.4.7b override. |
| ARCHIVES | Trash an accessed Archives root upgrade into the discard pile. | The first object loses eligibility. Its new discard object becomes eligible (§7.4.5, including its example). If a card enters facedown after the initial flip, accessing it reveals it to the Runner while its facedown status persists (§7.3.2a). A second attempt to pay its trash cost from discard is unavailable (§7.1.5b). |
| REMOTE | Reach a remote protected by ice with an empty root. Compare with the same remote losing its last installed card before success. | In the first branch the server exists, success can be declared, and the breach ends with zero candidates. In the second branch apply checkpoint deletion and finish any open paid window. With neither prior declaration nor an extant target, the run ends with neither success nor failure (§§4.6.8d–e, 6.8.4, 7.5.4). |
| ACCESS | A new upgrade arrives in the root during access. Later, a second breach is requested during this breach. | Runner decides at the specified checkpoint whether to include the arrival (§7.4.6a). Finish each current access through its reactions, optional single mid-access ability and mandatory steal if still applicable. An additional steal cost can be declined. A location change ends that access. Recompute candidates and defer the second breach (§7.3.8). Previously accessed objects remain visible for the breach. |
| SCORE | At checkpoint step c the score totals are (7,6), then consider a separate fixture with (7,7). | First fixture awards the Corp victory, second awards a draw (§10.3.1c, seat order Corp then Runner). Current totals govern even if the last point arrived by direct transfer, which does not itself count as scoring or stealing (§1.17.3e–f). |
| DAMAGE | Two cards in grip. Compare two and three damage actually suffered. Separately consider negative maximum hand size when an effect skips the discard step. | Two leaves an empty grip, three flatlines immediately (§1.7.2b). The negative-maximum test belongs to the beginning of the discard step. Skipping it bypasses that check (§5.5.4a,d). A later actual discard step tests its then-current maximum. |
| DRAW | One card in R&D, required draw one. Compare an empty R&D with a required draw one. | The former completes normally, the latter awards the Runner victory (§1.7.2c). Accessing the last card gives no draw instruction. The oversized batch is derived below. |

## Ruling triage

**DRAW decision: resolved by textual derivation.** With one card in R&D, Daily Business Show modifies the mandatory draw to one batch of two. At §8.4.5a the Corp sets aside the one available card (§1.2.4); the remaining draw obligation cannot be fulfilled from empty R&D (§1.7.2c). Section 1.7.1 ends play when the win condition is met. The next procedural step, §8.4.5b, is never entered. The available card never reaches HQ and the return-to-bottom ability never resolves. This is one incomplete batch, with no intermediate checkpoint or player choice between its members (§§8.4.2, 8.4.5, 9.12.2a).

The broad end condition and the explicit order settle the observable trace. Agenda-point victory has its own checkpoint rule (§§1.17.2, 10.3.1c). There is no corresponding instruction delaying deck-out. Controls: a draw of one with one available reaches the checkpoint; a required draw of one with none available ends play immediately; reducing R&D to zero through access alone creates no draw obligation. Record the inferred set-aside in a referee trace if terminal state is retained. No ruling request is warranted on the present evidence.

### Published-ruling search, 22 November 2026

Searched the publisher’s comprehensive rules hub, card-text updates, and its card-data repository at revision 92d6c9a. The Daily Business Show file has one entry about stacking copies. Its rules-team verification flag is false. A keyword search across all 886 ruling records for draw and deck-shortage formulations surfaced Runner empty-stack rulings but no decision on this Corp checkpoint. The Class Act update expressly addresses a Runner drawing the final card and explains its two-card guard. The Runner has no empty-deck loss condition, so that ruling cannot settle the Corp ordering. Older Daily Business Show wording used an interrupt that replaced the draw and is unsuitable as the baseline. [Card ruling record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/daily_business_show.json) · [Publisher explanation](https://nullsignal.games/blog/card-text-updates-v1-2-released/) · [Rules hub](https://nullsignal.games/rules/comp-rules/)

The project decision above is a derivation from v26.03. No published Null Signal decision specifically addressing this sequence was located.

## Runs and upstream feedback

[Chapter 6 clause review](RUNS.md) covers all 141 chapter 6 entries. [Upstream feedback register](UPSTREAM-FEEDBACK.md) records reproducible discrepancies, the competing citations, the first observable difference, and the status of each finding.

[Chapter 7 clause review](BREACHES-AND-ACCESS.md) covers all 60 entries. Existing first-pass case references remain attached to their rows.

The [clean run chapter](../rules/RUNS.md) covers the procedure from initiation through return. The [clean breach chapter](../rules/BREACH-AND-ACCESS.md) follows the attacker through each access.

[Chapter 8 clause review](CARD-MANIPULATION.md) covers all 135 entries, preserving earlier DRAW evidence. F-004 documents a creation trigger observable on opposite sides of the install-cost checkpoint.

[Chapter 9 clause review](ABILITIES.md) covers 344 entries. It adds 297 referee consequences and carries forward the 47 TIMING rows for §9.2. The feedback register includes a synthetic forfeit case (F-005) and a playable Tracker encounter (F-006).

[Chapter 10 clause review](ADDITIONAL-RULES.md) covers all 101 entries. It adds first reviews for 82 entries, preserves the 18 checkpoint findings and supplements the earlier DAMAGE finding for §10.4.4. F-007 documents the uniqueness wording.

[Chapter 11 chart crosswalk](TIMING-CHARTS.md) reviews §§11.1.1–2 and compares every step in the five quick-reference charts with its governing procedure. F-009 through F-011 propose chart edits. The underlying chapter 5 clauses now have their own review. All **1,420 of 1,420** numbered entries across chapters 1–11 have a text review.

## Recovered-model checks for chapters 2–11

On 22 November 2026 the following 17 configurations ran against the unchanged [verified snapshot](RECOVERY-ASSESSMENT.md). Every row reached an empty queue and completed the configured checks. Counts are distinct states per configuration. A fixture with one initial state per rule block and a stuttering next step checks its finite assertions at depth one. Turn, run and breach procedure fixtures also explore transitions.

| Chapter | Configuration and distinct states |
|---|---|
| 2 | Section2MC 18 |
| 3 | Section3MC 10 |
| 4 | Section4MC 9 |
| 5 | Section5MC 7, Section5TurnsMC 1,329 |
| 6 | Section6MC 9, Section6RunsMC 3,396 |
| 7 | Section7MC 5, Section7BreachesMC 15,493 |
| 8 | Section8MC 8, Section8ProceduresMC 2,816 |
| 9 | Section9MC 12, Section9ProceduresMC 106 |
| 10 | Section10MC 14, Section10PersistentMC 75, Section10ProceduresMC 17 |
| 11 | TimingHandoutsMC 6 |

To reproduce, place the recovered top-level modules and matching configurations in a scratch directory. For each module M, run `java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -metadir states-M -config M.cfg M`, replacing M in each argument. The default here was tla2tools v1.7.4 (SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`). Three initial executions failed with that setup. Section9MC exhausted its heap, Section10MC hit a TLC value-cast exception, and Section10PersistentMC exhausted its stack. The reported successful runs for those three used v1.8.0 (SHA-256 `fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713`), `-Xmx1024m` and `-Xss16m`. Section8MC issued a warning about an update to a missing field at line 95. A [local regression with complete event records](../formal/face/README.md) reran the distinguishing case without warnings and checked which title the public projection exposes. The separate [draw probe](RECOVERY-ASSESSMENT.md#verified-velma-recovery-and-draw-check) describes the observable trace difference in that chapter.

Chapter 11's pointwise handout fixture checks selected chart expectations against the procedures. The [chart crosswalk](TIMING-CHARTS.md) compares the actual wording of each chart with the governing clauses. The distinction matters for F-010, where the procedure can correctly skip passing vanished ice while the summary chart still suggests counting a pass.

The [formal proof map](../formal/README.md) joins each clause to recovered checks, records where a ruling affects the outcome, and documents the first new equipment-admission case.

The [setup chapter](../rules/SETUP.md) has [bounded checks through first-turn handoff](../formal/setup/README.md) for ordinary play, the directive attacker and the secret-choice defender.

The [opening draw phase](../rules/OPENING-DRAW.md) continues the admitted board through §5.6.1f. Its [execution record](../formal/opening/README.md) compares the same physical draw against both recovered projections, including the terminal shortage.

The [defender’s action phase](../rules/DEFENDER-ACTIONS.md) follows that board to Discard. The [verification record](../formal/action/README.md) covers the last-click return window, a click gained during that window, and an explicit forced ending.

The player-facing continuations are [Defender discard](../rules/DEFENDER-DISCARD.md) and [Attacker turn](../rules/ATTACKER-TURN.md). The [independent discard expectations](../formal/discard/EXPECTATIONS.md) specify the observable behavior used to check the handoff.
