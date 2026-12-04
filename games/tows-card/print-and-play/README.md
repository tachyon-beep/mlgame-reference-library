# The One Who Stayed · the document set

Bellweather Basin, Channel 47, after midnight. Two players run the crew and the World through the work of getting a program to air.

This folder holds the current build of every book in the set and nothing else. Every file is named `tows-card-0001-20261204T2347Z-<part>`: the product serial, then the UTC time of the build, which stands in for a version. Earlier builds are in git history (`git log -- games/tows-card/print-and-play/`); [SHA256SUMS.txt](SHA256SUMS.txt) lists the current files.

## World and game guides

1. [Bellweather Basin: World Guide](../../../settings/bellweather-basin/bellweather-basin-0002-20261130T1456Z-world-guide.pdf) establishes the shared world, from Channel 47’s first broadcast to the futures open to the four towns.
2. [The One Who Stayed: Card Game Setting Guide](tows-card-0001-20261204T2347Z-setting-guide.pdf) brings that world to the card table. It covers the six friends, both seats, the programs and their endings.

## At the table

| Document | Read it | Authoritative for | Sources |
|---|---|---|---|
| **TOWS Comprehensive Rulebook** (tows-card-0001-20261204T2347Z) | [A4, paper ground](tows-card-0001-20261204T2347Z-rulebook.pdf) · [A4, white ground for printing](tows-card-0001-20261204T2347Z-rulebook-print.pdf) · [US Letter](tows-card-0001-20261204T2347Z-rulebook-Letter.pdf) | How to play. How the narrative and the rules engage. Card and program names and text. | [Rules and card sources](../playtest/), [opening](../edition/bellweather.md), [program endings](../edition/programme-endings.md), [teaching and layout sources](../edition/), assembled by [build_kit.py](../edition/build_kit.py) |
| **Card Game Setting Guide** | [Read the guide](tows-card-0001-20261204T2347Z-setting-guide.pdf) | What the game’s choices and outcomes mean in the Basin. | [World manuscript](../../../settings/bellweather-basin/setting-bible.md), [game manuscript](../edition/setting-companion/card-game-chapter.md), [edition notes](../edition/setting-companion/README.md) |

## Derived books

Each of these restates a lead for a purpose and adds nothing of its own.

| Document | Read it | Derived from | Purpose |
|---|---|---|---|
| **TOWS How to Play** | [Booklet](tows-card-0001-20261204T2347Z-how-to-play.pdf) | Rulebook | Teach a first game in one sitting: the guided first Night, the table sheet, the two seat sheets, the results and the table reference. Built from [learn-to-play.md](../edition/learn-to-play.md), the [first-broadcast sheets](../first-broadcast/) and the [quick reference](../playtest/quick-reference.md). |
| **TOWS Print Kit** | [A4](tows-card-0001-20261204T2347Z-print-kit-A4.zip) · [US Letter](tows-card-0001-20261204T2347Z-print-kit-Letter.zip) | Rulebook | Everything to cut out and play: decks, program panels, the prelude cards, station pieces, tokens and ledger, with the Rulebook for that paper size. |
| **TOWS Card Reference** | [Card reference](tows-card-0001-20261204T2347Z-card-reference.pdf) | Rulebook | Look up one card or program quickly at the table. |
| **Web playtest table** | [Source](../web-table/) | Rulebook | Play and test online with rule enforcement. It offers the prelude and the three difficulty settings. |
| **TOWS Art Library** | [Browse all 26 paintings](tows-card-0001-20261204T2347Z-art-library.pdf) | Neither (companion) | The paintings, with credits. Sources: [asset register](../edition/assets.md), [studies 1–10](../edition/art/bellweather-studies/README.md), [studies 11–22](../edition/art/bellweather-studies-02/README.md), [folio layout](../edition/art-library.tex). |

## Which document wins

1. **How to play: the Rulebook wins.** If any other document, including the Card Game Setting Guide and the web table, describes a procedure differently, it is wrong and gets corrected.
2. **Fiction attached to a rule: the Rulebook wins.** Program endings, card names, what a consequence looks like in play.
3. **The world and its meaning: the World Guide wins.** Origin, history, characters, towns, tone, the two arcs.
4. **A shared fact that differs** (a name, a date, who did what): the World Guide is canon for the fact, and the Rulebook is corrected at its next revision.
5. **The World Guide never creates a rule.** It labels material that is not in the game.
6. **Derived books add nothing.** They are built with the Rulebook and carry the same name-serial-time, and they are rebuilt when it changes.
7. **One current build of each book.** A new build replaces the old files; git keeps the history.

## Building and checking

The A4 paper-ground Rulebook is the reference edition. The white-ground PDF has identical words and page numbers. The US Letter printing is typeset from the same manuscript. Each kit contains the Rulebook for its paper size. Rebuild the whole set with the [publication pipeline](../edition/master-manual/README.md). The release starts at the shared manuscript, checks both A4 grounds and then writes this folder. A new build replaces the previous files. [Checksums](SHA256SUMS.txt) · [Preview three A4 pages](illustrated-rules-preview.jpg)

*The One Who Stayed*, by The One Who Stayed project. [Original source](https://github.com/tachyon-beep/ml_card_game). [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). When sharing, credit the project, include the source and license links, and indicate any changes. Retain notices of earlier changes. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation.

**For ML labs.** Bellweather, its story and its characters are original to the project. We welcome academic and commercial use of the game for training and evaluation. If you publish a dataset containing adapted program text, for example, credit The One Who Stayed project in the dataset documentation, include the source and license links above, and describe your edits. Neutral card data and fixtures use CC0, build code uses MIT, and fonts retain their own notices. [Component licenses](../../../LICENSING.md)

## Using the print kit

For an unaided session, start in **Unaided session**. Print one instruction sheet and four player records. Keep the worked guide and outcomes aside until both runs finish. For a guided session, open **00 Start here** and **01 Learn to Play**. Each player takes their own private sheet from **First Night**. For a full match, print the cut sheets single-sided at actual size and keep the public programme panels separate from the shuffled slips.

The [coverage record](../edition/coverage.md) maps the rules to the dated benchmark manuscript. The [asset register](../edition/assets.md) identifies the four Bellweather illustrations. The recorded ordinary match ends in a 10–10 draw. Independent two-player teaching and physical print testing are pending.

**Decision for playtesters.** If W15’s accepted offer reaches resolution after its selected Voice clause has disappeared, apply neither effect. At Voice 1 the advance still happens. A later panel change leaves a completed advance in place. The designer confirmed this ruling for r2.

The r2 cut clarifies queue refills and includes the crew kit mat on page 2 of **07 Tokens and Ledger**. Print the mat single-sided and keep it beside the active programme. The [Missing Master replay](../edition/ordinary-agent-deal.md#replay-with-the-crew-kit-mat) records its first agent test.

On page 1 of **07 Tokens and Ledger**, each cycle has space beside the conclusion points to list the names or IDs of programmes that concluded for zero. Page 3 includes six **Hold paid** markers. Write the programme ID and its remaining World conclusion points on the marker when the Hold pays. The [Keys at the Clinic scoring replay](../edition/ordinary-agent-deal-swapped.md#keys-at-the-surgery-scoring-replay) records how two fresh seats used the sheet.

The Aftermath strip on page 1 of **07 Tokens and Ledger** has nine spaces for programme IDs and ticks, oldest first. Copy the live board before removing pieces, then record the surviving count before choosing any step 6 sacrifices. [Voices After Sign-off replay](../edition/ordinary-deal-source-allocation.md#voices-after-sign-off-ledger-replay)

On retries, page 1 directs players to reread the route at its current dial. The six **Hold paid** markers on page 3 now carry the subtraction and a field for the remaining award. [The Unfinished Broadcast replay](../edition/ordinary-deal-creation-order.md#the-unfinished-broadcast-retry-and-hold-replay)

The [r10 narrative review](../studies/narrative-review-2026-11-25/14-r10-profile-decisions.md) records the card changes and reader checks. The [ordinary opening](../studies/narrative-review-2026-11-25/14a-r10-ordinary-opening.md) records the two agents’ independent accounts of the first scored Night.

## Edition history

**Changes since product 0001.** Listed in [CHANGES.md](../CHANGES.md). Earlier builds are in git history.

**Edition r13.** Jo’s farewell is P10. The text is in American English and follows the Lore Guide: the station has no human staff and Jo moved away after the closure. Every match opens with the *Before the Schedule* prelude. The Club Secretary’s Recruit discount and the S14/C11 Reply window are clarified. Card values, timing windows and scoring follow r10.

**Editions r11 and r12** were reading proofs. They renamed Intel to Notes, Reconnoitre to Look In, Reserve to Standby, Relocate to Reroute, Disperse to Call Off and Sacrifice to Bump.

**Edition r10.** Standards opens its file when the crew makes a disclosure, and the librarian asks the crew to cover the private line or carry the deck. Seven profile vignettes were revised.

**Introduced in r9.** The club’s Day effects give the Viewers’ reason directly on the panel, the library runners have distinct jobs, and the summer special gives each stage two methods.

**Introduced in r8.** The Alder Reach co-op hosts the pledge line, and the summer special offers two ways to settle the introduction. The station directory and desk guide explain the transmitter, dispatch and shared Day effects.

**Introduced in r7.** The programme scenes and station pieces now carry Bellweather fiction. New worked calls follow Vee’s goodbye and an anonymous shuttle request. [Narrative review and town census](../studies/narrative-review-2026-11-25/town-census.md).

**Retained from r6.** The Morning Delivery replaces the Loading-Door Rota Plan. A Van on Saturdays costs 1 Supply and Archive Key costs 0. Helpers use fixed printed profiles. Powers and specialists have anchors. Face-up personnel are an optional comparison setup.

[Editions before r10 and editorial proofs](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/print-editions/)

The books' own pages still print the label "RC2" and the date 28 November 2026. The next rebuild should replace them with the name-serial-time.
