# The One Who Stayed (card game)

This folder is the one current copy of *The One Who Stayed* on the Docket card engine. Earlier builds are in git history.

| To | Use |
|---|---|
| Play or print | [print-and-play/](print-and-play/README.md): the Comprehensive Rulebook, print kits, How to Play, card reference and art library, built as `tows-card-0002-20261205T0830Z-*` |
| Settle a ruling | The [rules and card tables](playtest/rulebook.md) and the rest of [playtest/](playtest/) |
| Edit the book | [edition/](edition/) (manuscripts and build), [master-manual/](edition/master-manual/README.md) (typesetting) |
| See what changed since product 0001 | [CHANGES.md](CHANGES.md) |
| Check the product's parents | [SERIALS.md](SERIALS.md) (engine and lore pins) and [ENGINE-CONFORMANCE.md](ENGINE-CONFORMANCE.md) |
| Play online | [web-table/](web-table/) |
| Read the studies and reviews | [studies/](studies/): narrative review, print-art audit, lore audit |

For the whole setting, start with the [Bellweather Basin: World Guide](../../settings/bellweather-basin/bellweather-basin-0002-20261205T0126Z-world-guide.pdf). For the way a broadcast becomes a choice between two players, read the [Card Game Setting Guide](print-and-play/tows-card-0002-20261205T0830Z-setting-guide.pdf).

Product serial 0001 is the typeset edition 0001.20261128T1434Z (Docket 0001.20261128T1215Z, lore 0001, game text at commit `5dd1447`); see [SERIALS.md](SERIALS.md). The files here are product serial 0002, version 0002.20261205T0830Z, built on Docket 0002.20261205T0830Z and lore 0002.20261205T0126Z, and carry the changes in [CHANGES.md](CHANGES.md). Serial 0002 is open: later changes take new times within it until John closes it.

## Development record

The record below is the original development plan, kept as written. Edition names in it (r7 to r13, RC2) are historical labels.

The [r10 profile decisions](studies/narrative-review-2026-11-25/14-r10-profile-decisions.md) record the current revisions. The [ordinary r10 opening](studies/narrative-review-2026-11-25/14a-r10-ordinary-opening.md) follows two seats through a scored first Night at the edit suite. The [r9 panel review and reader results](studies/narrative-review-2026-11-25/12-r9-panel-audit-and-remediation.md) cover the r9 changes. The [r8 remediation results and reader checks](studies/narrative-review-2026-11-25/10-r8-remediation-results.md) record the issued changes. The r7 [editorial record and card ledger](studies/narrative-review-2026-11-25/07-editorial-record.md) accompanies the [narrative work plan](studies/narrative-review-2026-11-25/06-narrative-work-plan.md) and [Basin town census](studies/narrative-review-2026-11-25/town-census.md). See the [independent r8 narrative contract audit](studies/narrative-review-2026-11-25/11-independent-r8-narrative-contract-audit.md) for findings against that edition and the [r7 audit](studies/narrative-review-2026-11-25/08-r7-narrative-contract-audit.md) for the earlier baseline.

Opened 25 November 2026. **Status — iteration three reference set built and desk-checked. Independent two-player teaching and play observations are pending.** The destination is a standalone, printable, two-player Bellweather game at the level of the dated 24 November playtest edition of its walled sibling game.

## Iteration three • rules for the table

Use the [comprehensive rules](print-and-play/tows-card-0002-20261205T0830Z-rulebook.pdf) to settle timing and departures, the [card reference](playtest/card-reference.pdf) to look up a card, token or helper, and the [two-page quick reference](playtest/quick-reference.pdf) during play. The [ordinary card fronts](playtest/cards.pdf) still supply the draw decks and program panels.

Seven [worked rulings](playtest/worked-examples.md) are arranged positions from one sample game, set out for these rules. The [arranged rulings](playtest/rulings.md) cover sealing before or after tightening, breaking by a Drive during an anchor, changed requirements after allocation, and last-cue concessions. The comprehensive book combines the [ordinary rule text](playtest/rulebook.md), [lookup guide](playtest/lookup.md) and these examples. The card book builds from the deck, program and directory tables also used by the printable set. Its name index includes hire tokens and page references.

Terra reviewed the program stakes from both seats and the worked scenes for clarity. Sol reviewed timing against the dated baseline and tested the reachability of all 29 printed fixture and specialist anchors. Designer verification covered both deck counts, every reference ID and program panel, the printed index and the quick reference's pagination. These are desk checks. The independent teaching test is iteration four.

## Play an ordinary match

Print the [Comprehensive Rulebook](print-and-play/tows-card-0002-20261205T0830Z-rulebook.pdf) and the [two draw decks and program cards](playtest/cards.pdf). The cards PDF contains 40 crew cards, 40 World cards and 30 programs. The rules include ordinary setup and the counters needed. The [six-cycle deal](playtest/deal.md) records what each seat did from a reproducible shuffle through a 10–10 draw, followed by five arranged checks for ending and accounting rules.

Editable [rules](playtest/rulebook.md), [deck lists](playtest/decks.md), [station directory](playtest/directory.md) and [program panels](playtest/programmes.md) are the playtest sources. The [builder](playtest/build.py) renders the card and reference handouts. Original theme assets are project-authored text produced with AI assistance, CC BY 4.0. The builder uses MIT and the annotated deal follows the project’s CC BY 4.0 terms.

**Iteration two review.** Terra identified where the ordinary pool lost the library deadline and the difference between Vee’s outgoing feeds. The featured panels restore those facts. Sol compared all 30 route matrices with the baseline, reconstructed the deck and queue order and traced the match. Corrections included funding at Aftermath step 4, disposal of Replies after non-Challenge actions, and the precise window for a late-stage Reply. The full deal is a single-reviewer desk test with both hands visible to the reviewer. Whether two new players can teach themselves this edition remains open.

## Play iteration one

Print the [shared panels and turn sheet](first-broadcast/table.pdf), [crew seat](first-broadcast/crew.pdf) and [World seat](first-broadcast/world.pdf). Keep the [worked outcomes](first-broadcast/results.pdf) aside until morning. The editable sources sit alongside the PDFs. All four are original, text-only project material produced with AI assistance; the theme packet uses CC BY 4.0.

**Design record.** The World places the same two-Supply Plan in both runs. Its Day preparation adds a Hands 2 demand at either program. I chose a baseline Plan with a legal stage window at both because a Wiring-only intervention could never affect a stage at the studio. Its internal mechanical references to the dated baseline are kept in impaired/. The six capabilities preserve the baseline's six one for one, as Wiring, Privacy, Voice, Hands, Memory and Signal. The fixed late-Day deal is a guided exercise.

Terra read the player sheets. Its question about who runs the last cue exposed an omission. The table sheet now gives an unattended station a scheduled insert and gives Vee a working independent feed. The Friday listing survives either clean finish. I chose a prewritten cue to settle the example; a new adjudication window would have changed the rules. Its timing question also prompted a clearer distinction between the tape reaching IV at Dawn and concluding at a later Aftermath.

## What the players should be able to do

From the crew seat, build the town's capacity to help people and choose where a small group can make a difference tonight. From the World seat, program a channel worth watching and commit people, airtime and preparations before learning where the crew will go. Both seats should be able to describe a good play in their own terms. A resident can want the show and decline the next booking. A score measures which player achieved their game objectives. A person's answer belongs to them.

The mechanical baseline is the dated 24 November manuscript of the walled sibling game, including its card reference and worked examples. Its quick reference and print edition inventory establish the teaching and production benchmark (all in impaired/; see impaired/README.md before opening). The creative reference is the supplied *Consolidated Concept Bible*, especially pages 3–4 and 10–13. The repository also holds the [v2.1 bible](externalities/the-one-who-stayed-concept-bible-v2.1.pdf). Lore, sample nights and illustrations are candidate material. New rules cuts of the baseline game can be reviewed explicitly against this dated baseline.

## Authority and decisions

Baseline-equivalent mechanics are pre-approved. The designer can write original Bellweather terms, examples, card concepts and rulings that preserve legal choices, timing, information, costs and consequences. Keep a working crosswalk beside the theme during development, identifying each baseline section or card profile and the behavior its Bellweather counterpart must preserve. Use one starting card pool with equivalent profiles, quantities and rewards as the control.

Surface any proposed change to those behaviors, including changes confined to cards, directly to John at the iteration review, or sooner when it affects the current slice. Record the decision here with the baseline, proposed difference, player problem, smallest test, evidence, temporary assumption and affected components. John finalizes departures. When work would otherwise stop, label the smallest reversible assumption **provisional**, exercise it in an identified variant of the slice, and retain the baseline position for comparison. Record acceptance, revision or rejection and update the affected cards, rules and teaching examples together.

| Question raised by the fiction | Working design for the first slice | What would need a decision |
|---|---|---|
| Can a friend cover both the transfer and Vee's show? | Dusk fixes one party and one program. Several locations can feature in that program's three stages. | A second target, a remote assist from home, or moving the party mid-Night. |
| Who decides what Vee has agreed to? | Establish what she volunteered for in the public setup. Let outcomes settle the feed, listing and follow-up. A concession can leave an announcement uncorrected. | A consent resource, a player override, or a new veto or timing window. |
| Does programming a week or building a town add a phase? | Use the public queue, local preparations, holdings and their hires to express those ambitions during ordinary play. | Custom scheduling, town construction at setup or persistent campaign benefits that affect later games. |

These are boundaries to test. **No departure currently requires a decision.**

### Decision · Before the Schedule (prelude), 27 November 2026

**Baseline.** r13 opens on a shuffled deal of five minor programs. **Difference.** Every game first plays a fixed prelude of three opener programs (O1–O3) after a read-aloud prologue (O0), then sets up exactly as r13 prints. **Player problem.** New players learned the Night on random content, and the premise arrived as prose. **Approved by John:** read-aloud prologue; no points; Night-only rules with no Day or cards; parties of exactly two friends; one opener per desk (Line, Schedule, Archive); stakes of a crew Head start or a World residue of one helper or specialist, left to the designer to balance. **Provisional:** the residue is one helper, and the opener numbers are solver-checked but unplayed. **Smallest test.** Two new players play the prelude from the cards alone and then set up Dawn 1. **Affected components.** [Prelude source and cards](playtest/prelude.md), [rulebook](playtest/rulebook.md), [quick reference](playtest/quick-reference.md), [card builder](playtest/build.py), [start sheet](edition/start.md), [Learn to Play](edition/learn-to-play.md), the kit (new 05b Prelude Cards) and the master manual, which now runs to 95 pages. The web table has not been updated. A balance pass is expected.

### Creative and rules review

Use a Terra agent as a creative red-team when developing the first slice and when reviewing new program writing, seat briefs and teaching scenes. Give it the actual player-facing material, the relevant concept-bible scenes and the game position. Ask what each player might want, where a character's choice disappears in play, and which details deserve to survive revision. The designer weighs each consequential finding against the scene and the rules, records the reason to adopt, adapt or set it aside, and turns uncertain predictions into questions for players. Mechanical departures still go to John.

Use Sol for quality review of playable cuts. Give it the seat sheets, worked lines and dated rules so it can check legal timing, information, costs, scoring and next-cycle state. Reproduce each reported discrepancy against the source before changing the packet. Recheck the rendered handouts after corrections.

## Ordered backlog

Each iteration ends with something another pair can use. At review, record the version, position or deal, what each seat predicted, what actually happened, and the highest-priority correction. Distinguish scripted checks, designer-run games and independent player observations. Pull the next item once its prerequisite is met. If a player misreads the fiction, try a wording or component change first and repeat the same position before proposing a rules change.

| Iteration | Deliverable and dependency | Demonstration and acceptance |
|---|---|---|
| **1 · Two programs, one crew** | Under this directory, prepare a fixed midgame position, two program panels, both players' briefs, required card proxies, and a one-page outcome sheet. Use the setup below. | Another pair restores the same position, plays either target through Aftermath and reconciles scores, effort, spent resources, local pieces and next Dawn. Both can identify what the World risked before Dusk. |
| **2 · A complete match** | Starting with the slice vocabulary, assemble plain-text Bellweather proxies for the base pool and a concise playtest rulebook. Cover setup, all five phases, endings and the complete component inventory. Placeholder titles can carry a mechanically complete profile. | Play an ordinary deal from setup to a legal ending using the pack alone. Account for opening arrivals, the public queue and replacements, hidden identity slips, income and the winning score. Check threshold, cycle-limit and tied-score endings in fixed positions if the match misses them. |
| **3 · Rules and card reference** | Use match ambiguities to prioritize a standalone comprehensive manuscript, complete deck lists, lookup reference and quick reference. Give every program a public job, a reason for each seat to care and a visible cost of leaving it alone. | Reconcile six starters, two 40-card decks, the seed fixture, 30 programs, 16 specialist profiles, 28 holdings, four extra token-only fixture references and the other token and marker definitions against the inventory. Trace every arrival, hire, attachment and reward to a usable definition. Reproduce worked rulings for Intel, seals, anchors, reserve, breaking, concessions and simultaneous Aftermath awards. |
| **4 · Teach and revise** | With the full playable text, make a guided deal and an alternate line from the same position. Have fresh players learn from it, then swap seats or start an ordinary deal. Collect actual session notes when players are available. | A pair can set up, locate a timing ruling, resolve a disputed attempt and score the ending without designer adjudication. Log rules mistakes separately from legal moves whose purpose a player could not explain. Revise and replay the affected position. Report the observed sample and remaining issues. |
| **5 · Printable playtest edition** | After the text and inventory agree, package cards, panels, slips, counters, start sheet, comprehensive rules, quick reference and guided play. Keep editable theme sources here and put dated outputs in a distinct Stayed folder under the project's print-and-play area. | Open the A4 and US Letter kits, check cut lines, legibility and component counts, and play the guided deal from the printed components. Verify links, edition IDs, hashes, licenses and the AI-assistance note. Record the revision and unresolved playtest questions. |

## First iteration ready to pick up

1. **Build the public position.** Use the archive-recovery panel at III with unpaid Hold for *The Last Clean Copy*, and the hospitality panel at IV for *The Foldout Table*. The tape offers two points and an archive relationship for a Secure. The club offers zero points and a holding that can supply flexible help later. Specify all five live panels, the relevant queue, their order and the score so the other three panels and income are accounted for. Write down the date of the library refit, Vee's offer to host tonight and the unagreed Friday listing as public stakes.
2. **Deal both seats.** Fix hands, Supplies, fresh or tired crew, tools, local defenders and the available Day actions. Give the World a genuine choice of where to prepare before the crew commits. Supply a reference position with the fixture and prepared Plan at the tape, the local crowd at the club, and enough Intel to inspect the tape Plan. Keep private identities on the appropriate seat's sheet. Record an alternate placement at the club and check that the crew can read and respond to that choice too.
3. **Write three answer keys.** From the reference placement, a clean tape finish gives the crew two points and its reward while the unattended club concludes for zero. A completed tape Salvage with one conceded clause gives the World one concession point and the crew no award. A clean club finish grants the flexible holding while the unattended tape pays one Hold point and remains live. For each, record the permitted interventions, Replies, cues, effort, costs, departing pieces and surviving preparations. Carry the club line into next Dawn to show the tape becoming due. Check all three against the actual rules.
4. **Run the review.** Before Dusk, ask each player where they expect the crew to go and why. After Aftermath, ask the crew what was worth giving up and the World what its placement achieved. Ask both what Vee agreed to before and after play. If the players agree about her answer but disagree about which destination was better, capture their reasons. If the only credible move was dictated by the deal, adjust the position and try again.

### First creative review — 25 November 2026

| Terra finding | Designer's judgment for the slice |
|---|---|
| Ignoring the club could read as Vee accepting Friday. | Adopt. Put Vee's offer to host tonight and Mara's refusal on the public brief. For each branch, distinguish what aired, what remains in print and what each person actually agreed to. An unattended program can end with Friday's listing still on the counter. The repaired bike is Vee's to ride home. |
| The World needs a reason to want Vee on air. | Adopt. Give the World player a specific editorial stake before they place a Plan. Vee knows how to demonstrate the repair, and her classmates already have the link. Ask what the station gains from showing her work and what it risks by putting the reunion insert after it. |
| A dramatic reversal could make Heather's preparation feel pointless. | Adapt. Once the spare feed carries the agreed demonstration, a disputed Friday listing can still be on paper across town. At the tape, getting past the splice still leaves the missing ending in the Host's hands. Write intervention cues around those distinct problems. |
| The score and the holding might make either destination an obvious choice. | Test before drawing a balance conclusion. Restore the same deal with alternate legal World placements. Ask where the crew would use the club's flexible hire and what the World could do at the tape before it comes due. Trace an actual next-cycle line before adjusting rewards. |

One timing detail needs the designer's attention when writing the panels. The library workroom closes for its refit in the morning. If the unattended tape reaches IV next Dawn, name the remaining opportunity explicitly, such as a last transfer on the slower studio deck. The public deadline then changes what the players picture while the printed clock continues to govern play.

## Publication and evidence

Write Bellweather prose from scratch. Keep the baseline game's names and comparison material in internal design references inside impaired/. Use neutral IDs for any shared cases. Record source and license before putting an asset in a theme or print file. The project's original Stayed theme text and art use CC BY 4.0, and the release notes disclose AI assistance. Design analysis, neutral data and tooling follow their respective component terms. [Project licensing](../../LICENSING.md)

The milestone is rules, component, teaching and print parity with an identifiable playtest edition. Track balance findings and unknowns in the edition notes. A scripted walkthrough establishes that a line resolves. Evidence about how often either seat wins or what new players understand comes from recorded play. The baseline game has no TLA+ model. Formal verification is a separate future decision.

*The One Who Stayed*, by The One Who Stayed project. [Original source](https://github.com/tachyon-beep/ml_card_game). [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). When sharing, credit the project, include the source and license links, and indicate any changes. Retain notices of earlier changes. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation.
