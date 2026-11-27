# RC2 changes

RC1 is the set at main `a2900e0`. This file lists what the `rc2` branch changes on top of it. The branch is prepared for a later merge and is not part of RC1.

## RC2-01 The finale

**Rule.** Three finale programs (P10, P28, P30) sit face up beside the listings from setup and stay out of the shuffle. The first time the crew Secures or Salvages a program with a Familiar mark in its header, at any position, the World books one finale and the other two leave the match. From Dawn 3 a booked finale takes the first empty place before any listing. If no finale has entered by the Dawn 5 refill, the World books one and it enters then, as a sixth program if the board is full. A finale can't be bumped and never books another.

**Why.** In RC1, P28 The Reunion Arrives is among the 12 unseen programs in 12 deals out of 25.

**Cards.**

- P10, P28 and P30 are marked Finale and run three positions: Ratings at II, Secured 3, Airs 3. P28 and P30 are tight from II with harder alternative routes at I. P10 is tight from I.
- P02, P05 and P19 gain "Familiar from III" and P16 gains "Familiar from II". Eight marked programs remain in the shuffle: P02, P03, P05, P24 (minors) and P12, P16, P19, P27 (majors).
- Setup shuffles 22 programs after the opening five, lists 13 and puts 9 away.

**Engine.** `FINALE` is added to the shared engine terms. Each game supplies its finale cards, trigger and two Dawns as data, or has none.

**Web table.** Finales zone, the World's booking step, refill and bump checks, the Dawn 5 entry, a logged table option in which the World bumping a marked program also books a finale, and finale fields in the game log.

**Evidence and its limits.** A one-Night solver (fresh three-friend parties, one carried item, two World helper raises) gives these shares of parties that can force a Secure:

| Finale | I | II | III |
|---|---|---|---|
| P28 | 85% | 60% | 10% |
| P30 | 80% | 60% | 10% |
| P10 | 70% | 70% | 25% |

A toy board-flow simulation suggested the timing and the number of marks. Neither models hands, Plans or a choosing World, and no human game has been played with this rule. The solver and simulation scripts are kept with the project files, not in this repository.

**Open for playtest.** Finale difficulty at I, whether a finale that enters on the Dawn 5 schedule should enter at II, the bump option, and whether C13, S04 and W34 need a change now that more programs are marked.

**Not yet done.** The printed rulebook, card sheets and Card Reference are not rebuilt. `playtest/deal.md` and the worked examples record matches played under earlier rules and are unchanged.

## RC2-03 Register cleanup of the two books

**What.** A read of the Lore Guide and the Rulebook sources against what each book is for: the Rulebook teaches and settles play, and the Lore Guide is the canon reference for writers. The pass looked for wording that reached print straight from design conversation instead of being written for the book. No rule, number or canon fact changes.

**Lore Guide.**

- The station's reach during the game is now shown as what it does (it asks, reminds, and lets the neighbors know who was asked) in place of an abstract phrase repeated in five places.
- What the station gives the town is shown in Basin particulars (a Friday show, the ice warning, a phone call that runs long) in place of a list of abstract nouns.
- "Arc one" and "arc two" are gone as labels. The stages table now reads "The game" and "After the game", and other passages say "during the game" or "past 10".
- The origin passages no longer use "catalyst", "bent out of shape" or "dependent". The Host's aim is stated as what it gives and arranges.
- The far end at 20 is described as the station counting by the town and never by the person, with a direct instruction to writers not to write it as a happy town.
- The Crew-win passages no longer say the station "is satisfied". They say it leaves the work with the friends.
- "Reading the final score" says what stays in place after a Crew win in concrete terms.
- Two process remarks are removed: "need a story" and the pointer to "what this edition changed".

**Rulebook.** One line in the Crew-win ending frame changes to match ("the station leaves it with them"). The rules text, teaching text, front matter and program endings needed no other change.

**Kept on purpose.** The package glimpse stays in both books. It began as a design example and is now one of six World-win glimpses.

**Not yet done.** The printed PDFs are not rebuilt.

## RC2-04 Book builds and layout

**What.** The Rulebook and Lore Guide build from this branch, and the pipeline understands the finale cards.

- The Rulebook's program importer reads the "Finale" header. Finale panels show "Major · Finale" and all three dial positions.
- Program panels now show "Familiar from …" in their header line, because booking the finale reads that mark off the card.
- The program list at the head of the Program reference marks the three finales and the eight Familiar programs, and the program key says so.
- The panel's World award chip reads "Airs" where it still said "Concludes".
- Lore Guide tables of three or more columns run the full page width, like the plates. Text keeps its measure. The book is 65 pages, down from 67, and the six-column tables no longer stack one word to a line.
- The Lore Guide's sketch map is plate 27, because the Rulebook's plate set now uses 26. The map image is kept with the project files and must be copied to `manual/plates/plate-27.jpg` before a Lore Guide build.
- The footer and cover of builds from this branch read "28 November 2026 / RC2 draft". Set the release name in `content/build_book.py` when RC2 is cut.

**Not done.** The built PDFs are not committed here and the print-and-play folder is unchanged. The Letter edition, play kits, How to Play and Card Reference were not checked for this build. The Rulebook still names the r13 play kit, which has no finale cards.

## RC2-05 Playtest manual

`rc2/playtest-manual.md` is new: what the playtest is for, how a table should play and report, and for each area under test the good sign and the bad sign. It covers RC1 and the finale rule as a separate batch. It typesets through the Lore Guide tools.
