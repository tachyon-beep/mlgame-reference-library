# Clause coverage for v26.03

[v26.03.csv](v26.03.csv) indexes numbered rules and their lettered paragraphs by one-based PDF page. Each ID occurs once. A parent row does not confer coverage on its children. Examples belong to their enclosing rules. The shorthand charts in §§11.2–11.6 are secondary references (§11.1.2) and receive no independent clause IDs. The first pass covers text interpretation. Formal model, executable conformance and proof evidence are outstanding for every row.

The source is the [publisher PDF](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf), SHA-256 ffd36071034aeae240cb319b13be1dae1d265c4598b44fbbfb90c86297a4523e. The index was extracted from its layout-preserving text on pages 4–98. Validation checked uniqueness and sequential numbering within rule families and lettered subclauses.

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

[Chapter 8 clause review](CARD-MANIPULATION.md) covers all 135 entries, preserving earlier DRAW evidence. F-004 documents a creation trigger observable on opposite sides of the install-cost checkpoint.

[Chapter 9 clause review](ABILITIES.md) covers 344 entries. It adds 297 referee consequences and carries forward the 47 TIMING rows for §9.2. The feedback register includes a synthetic forfeit case (F-005) and a playable Tracker encounter (F-006).

[Chapter 10 clause review](ADDITIONAL-RULES.md) covers all 101 entries. It adds first reviews for 82 entries, preserves the 18 checkpoint findings and supplements the earlier DAMAGE finding for §10.4.4. F-007 documents the uniqueness wording.

[Chapter 11 chart crosswalk](TIMING-CHARTS.md) reviews §§11.1.1–2 and compares every step in the five quick-reference charts with its governing procedure. F-009 through F-011 propose chart edits. The comparisons do not confer first-pass coverage on the underlying chapter 5 clauses. Across the pinned NSG reference, 799 of 1,420 entries now have a text review.
