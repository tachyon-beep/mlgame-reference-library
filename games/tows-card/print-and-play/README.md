# The One Who Stayed · the document set

Bellweather Basin, Channel 47, after midnight. Two players run the crew and the World through the work of getting a program to air.

This folder holds the current edition of every book in the set and nothing else. Earlier editions are in [old-versions](old-versions/).

## Lead documents

| Document | Read it | Authoritative for | Sources |
|---|---|---|---|
| **TOWS Comprehensive Rulebook** r13 RC1, 27 November 2026 | [A4, paper ground](TOWS-Comprehensive-Rulebook-r13.pdf) · [A4, white ground for printing](TOWS-Comprehensive-Rulebook-r13-print.pdf) · [US Letter](TOWS-Comprehensive-Rulebook-r13-Letter.pdf) | How to play. How the narrative and the rules engage. Card and program names and text. | [Rules and card sources](../../themes/the-one-who-stayed/playtest/), [opening](../../themes/the-one-who-stayed/edition/bellweather.md), [program endings](../../themes/the-one-who-stayed/edition/programme-endings.md), [teaching and layout sources](../../themes/the-one-who-stayed/edition/), assembled by [build_kit.py](../../themes/the-one-who-stayed/edition/build_kit.py) |
| **TOWS Lore Guide** | [Read the Lore Guide](TOWS-Lore-Guide.pdf) | The setting and its history. The meaning and tone of the game. Everything not yet implemented. | [Manuscript](../../themes/the-one-who-stayed/edition/lore-guide/lore-guide.md), [how it is kept current](../../themes/the-one-who-stayed/edition/lore-guide/README.md) |

## Derived books

Each of these restates a lead for a purpose and adds nothing of its own.

| Document | Read it | Derived from | Purpose |
|---|---|---|---|
| **TOWS How to Play** | [Booklet](TOWS-How-to-Play.pdf) | Rulebook r13 | Teach a first game in one sitting: the guided first Night, the table sheet, the two seat sheets, the results and the table reference. Built from [learn-to-play.md](../../themes/the-one-who-stayed/edition/learn-to-play.md), the [first-broadcast sheets](../../themes/the-one-who-stayed/first-broadcast/) and the [quick reference](../../themes/the-one-who-stayed/playtest/quick-reference.md). |
| **TOWS Print Kit** | [A4](TOWS-Print-Kit-r13-A4.zip) · [US Letter](TOWS-Print-Kit-r13-Letter.zip) | Rulebook r13 | Everything to cut out and play: decks, program panels, the prelude cards, station pieces, tokens and ledger, with the Rulebook for that paper size. |
| **TOWS Card Reference** | [Card reference](TOWS-Card-Reference.pdf) | Rulebook r13 | Look up one card or program quickly at the table. |
| **Web playtest table** | [Source](../../themes/the-one-who-stayed/web-table/) | Rulebook r13 | Play and test online with rule enforcement. It has no prelude mode yet. |
| **TOWS Art Library** | [Browse all 26 paintings](TOWS-Art-Library.pdf) | Neither (companion) | The paintings, with credits. Sources: [asset register](../../themes/the-one-who-stayed/edition/assets.md), [studies 1–10](../../themes/the-one-who-stayed/edition/art/bellweather-studies/README.md), [studies 11–22](../../themes/the-one-who-stayed/edition/art/bellweather-studies-02/README.md), [folio layout](../../themes/the-one-who-stayed/edition/art-library.tex). |

## Which document wins

1. **How to play: the Rulebook wins.** If any other document, including the Lore Guide and the web table, describes a procedure differently, it is wrong and gets corrected.
2. **Fiction attached to a rule: the Rulebook wins.** Program endings, card names, what a consequence looks like in play.
3. **The world and its meaning: the Lore Guide wins.** Origin, history, characters, towns, tone, the two arcs.
4. **A shared fact that differs** (a name, a date, who did what): the Lore Guide is canon for the fact, and the Rulebook is corrected at its next revision.
5. **The Lore Guide never creates a rule.** It labels material that is not in the game.
6. **Derived books add nothing.** They state on their first page which Rulebook revision they were built from, and they are rebuilt when it changes.
7. **One current edition of each lead.** Each carries a revision and a date. Anything older moves to old-versions.

## Building and checking

The A4 paper-ground Rulebook is the reference edition. The white-ground PDF has identical words and page numbers. The US Letter printing is typeset from the same manuscript. Each kit contains the Rulebook for its paper size. Rebuild the whole set with the [publication pipeline](../../themes/the-one-who-stayed/edition/master-manual/README.md). The release starts at the shared manuscript, checks both A4 grounds and then writes this folder. When a new revision is released, the previous revision's files move to old-versions. [Release checksums](SHA256SUMS.txt) · [Preview three A4 pages](illustrated-rules-preview.jpg)

*The One Who Stayed*, by The One Who Stayed project. [Original source](https://github.com/tachyon-beep/ml_card_game). [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). When sharing, credit the project, include the source and license links, and indicate any changes. Retain notices of earlier changes. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation.

**For ML labs.** Bellweather, its story and its characters are original to the project. We welcome academic and commercial use of the game for training and evaluation. If you publish a dataset containing adapted program text, for example, credit The One Who Stayed project in the dataset documentation, include the source and license links above, and describe your edits. Neutral card data and fixtures use CC0, build code uses MIT, and fonts retain their own notices. [Component licenses](../../../LICENSING.md)

## Using the print kit

For an unaided session, start in **Unaided session**. Print one instruction sheet and four player records. Keep the worked guide and outcomes aside until both runs finish. For a guided session, open **00 Start here** and **01 Learn to Play**. Each player takes their own private sheet from **First Night**. For a full match, print the cut sheets single-sided at actual size and keep the public programme panels separate from the shuffled slips.

The [coverage record](../../themes/the-one-who-stayed/edition/coverage.md) maps the rules to the dated Wernford benchmark. The [asset register](../../themes/the-one-who-stayed/edition/assets.md) identifies the four Bellweather illustrations. The recorded ordinary match ends in a 10–10 draw. Independent two-player teaching and physical print testing are pending.

**Decision for playtesters.** If W15’s accepted offer reaches resolution after its selected Voice clause has disappeared, apply neither effect. At Voice 1 the advance still happens. A later panel change leaves a completed advance in place. The designer confirmed this ruling for r2.

The r2 cut clarifies queue refills and includes the crew kit mat on page 2 of **07 Tokens and Ledger**. Print the mat single-sided and keep it beside the active programme. The [Missing Master replay](../../themes/the-one-who-stayed/edition/ordinary-agent-deal.md#replay-with-the-crew-kit-mat) records its first agent test.

On page 1 of **07 Tokens and Ledger**, each cycle has space beside the conclusion points to list the names or IDs of programmes that concluded for zero. Page 3 includes six **Hold paid** markers. Write the programme ID and its remaining World conclusion points on the marker when the Hold pays. The [Keys at the Clinic scoring replay](../../themes/the-one-who-stayed/edition/ordinary-agent-deal-swapped.md#keys-at-the-surgery-scoring-replay) records how two fresh seats used the sheet.

The Aftermath strip on page 1 of **07 Tokens and Ledger** has nine spaces for programme IDs and ticks, oldest first. Copy the live board before removing pieces, then record the surviving count before choosing any step 6 sacrifices. [Voices After Sign-off replay](../../themes/the-one-who-stayed/edition/ordinary-deal-source-allocation.md#voices-after-sign-off-ledger-replay)

On retries, page 1 directs players to reread the route at its current dial. The six **Hold paid** markers on page 3 now carry the subtraction and a field for the remaining award. [The Unfinished Broadcast replay](../../themes/the-one-who-stayed/edition/ordinary-deal-creation-order.md#the-unfinished-broadcast-retry-and-hold-replay)

The [r10 narrative review](../../themes/the-one-who-stayed/narrative-review-2026-11-25/14-r10-profile-decisions.md) records the card changes and reader checks. The [ordinary opening](../../themes/the-one-who-stayed/narrative-review-2026-11-25/14a-r10-ordinary-opening.md) records the two agents’ independent accounts of the first scored Night.

## Edition history

**Edition r13.** Jo’s farewell is P10. The text is in American English and follows the Lore Guide: the station has no human staff and Jo moved away after the closure. Every match opens with the *Before the Schedule* prelude. The Club Secretary’s Recruit discount and the S14/C11 Reply window are clarified. Card values, timing windows and scoring follow r10.

**Editions r11 and r12** were reading proofs. They renamed Intel to Notes, Reconnoitre to Look In, Reserve to Standby, Relocate to Reroute, Disperse to Call Off and Sacrifice to Bump.

**Edition r10.** Standards opens its file when the crew makes a disclosure, and the librarian asks the crew to cover the private line or carry the deck. Seven profile vignettes were revised.

**Introduced in r9.** The club’s Day effects give the Viewers’ reason directly on the panel, the library runners have distinct jobs, and the summer special gives each stage two methods.

**Introduced in r8.** The Alder Reach co-op hosts the pledge line, and the summer special offers two ways to settle the introduction. The station directory and desk guide explain the transmitter, dispatch and shared Day effects.

**Introduced in r7.** The programme scenes and station pieces now carry Bellweather fiction. New worked calls follow Vee’s goodbye and an anonymous shuttle request. [Narrative review and town census](../../themes/the-one-who-stayed/narrative-review-2026-11-25/town-census.md).

**Retained from r6.** The Morning Delivery replaces the Loading-Door Rota Plan. A Van on Saturdays costs 1 Supply and Archive Key costs 0. Helpers use fixed printed profiles. Powers and specialists have anchors. Face-up personnel are an optional comparison setup.

[Editions before r10 and editorial proofs](../../../archive/the-one-who-stayed/print-editions/)
