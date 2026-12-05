# RC2 changes

RC1 is the set at main `a2900e0`. This file lists what the `rc2` branch changes on top of it. The branch is prepared for a later merge and is not part of RC1.

## RC2-01 The finale

**Rule.** Three finale programs (P10, P28, P30) sit face up beside the listings from setup and stay out of the shuffle. The first time the crew Secures or Salvages a program with a Familiar mark in its header, at any position, the World books one finale and the other two leave the match. From Dawn 3 a booked finale takes the first empty place before any listing. If no finale has entered by the Dawn 5 refill, the World books one and it enters then, as a sixth program if the board is full. A finale can't be bumped and never books another.

**Why.** In RC1, P28 The Reunion Arrives is among the 12 unseen programs in 12 deals out of 25.

**Cards.**

- P10, P28 and P30 are marked Finale and run three positions: Ratings at II, Secured 3, Airs 3. Each prints one route for each stage, and a finale can't be sealed (see RC2-06).
- P02, P05 and P19 gain "Familiar from III" and P16 gains "Familiar from II". Eight marked programs remain in the shuffle: P02, P03, P05, P24 (minors) and P12, P16, P19, P27 (majors).
- Setup shuffles 22 programs after the opening five, lists 13 and puts 9 away.

**Engine.** `FINALE` is added to the shared engine terms. Each game supplies its finale cards, trigger and two Dawns as data, or has none.

**Web table.** Finales zone, the World's booking step, refill and bump checks, the Dawn 5 entry, a logged table option in which the World bumping a marked program also books a finale, and finale fields in the game log.

**Evidence and its limits.** A one-Night solver (fresh three-friend parties, one carried item, two World helper raises) gives these shares of parties that can force a Secure:

| Finale | I | II | III |
|---|---|---|---|
| P28 | 60% | 60% | 10% |
| P30 | 60% | 60% | 10% |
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

## RC2-06 Fixes from the outside review of the draft

**Finale routes (card change).** The first draft gave P28 and P30 an easy marked route and a much heavier alternative at I. The solver confirms the review's point: with both routes open, 85% and 80% of parties could force a Secure at I, and one World Seal on the marked route (one Day action, no Supplies, +1 to a Secure) cut that to 25% and 35%; two seals to 5% and 10%. P10 was tight from I, so its alternatives could never open. All three finales now print one route for each stage, the route that was marked, and the Rulebook says a finale can't be sealed. Odds at I become 60%, 60% and 70%, the same as at II. The web table refuses a Seal at a finale.

**Rules desk.** RD-3 and RD-10 now carry the finale's Dawn entry, the Dawn 5 schedule, the sixth program and the bump exemption. "What to mark" has a finale row.

**Errata confirmed and fixed.** The desk guide's P10 example used the old dial (III and IV, now II and III). A worked example named C25 for a Voice contribution (now C11 Somebody on the Other Line). "Clerk" for the TV Shop Owner. A doubled "payment". Friend cards drew two effort dots (now three). The sample W01 card read "Power" (now "Fixture"). The dial box overlapped the effect text on P17, P10 and P16 panels.

**Labels.** Print sources read "RC2" and 28 November 2026 in place of r13 and 27 November. `check/release.py` still recognizes only `rNN` names when it moves an older revision aside.

**Kit.** Start Here tells players to take the three finale slips out of the shuffle. The draw slips themselves do not say Finale.

## RC2-07 Full set built

`npm run release` passes on this branch: Rulebook (103 pages; paper, print and Letter), both print kits, How to Play, Card Reference and Art Library. The Lore Guide (65 pages) and Playtest Manual (13 pages) build through the Lore Guide tools. The built files are with the project files, not committed here.

## RC2-08 Route descriptions

Every route on every program now has a short description of what the route is in the story, for example "isolate the library deck" beside Wiring 2 and Privacy 1 on P02. There are 171 of them: two per stage on 27 programs and one per stage on the three finales. No requirement, number or rule changed.

**Source.** Each program in `playtest/programmes.md` carries one `**Routes:**` line after its Arrivals line. A description is at most 32 characters, belongs to the route letter (it does not change as the dial advances), and names what a friend does there in the program's own terms.

**Where they print.** Rulebook panels (under each stage heading), kit panel cards (in the column headings), the Card Reference (as the Routes line), and the web table (under each route's requirement). The Rulebook's Take step has one sentence saying the words change no requirement. The P24-only route table and its desk guide read-aloud passage were replaced by the new lines.

**Weak fits.** A few routes ask for a capability the program's story does not naturally supply. John's lens for these (28 Nov): the two routes on a stage can differ as the quick, improvised way and the planned, lasting way, without any change to the requirement. Lines written that way: P04 Undertaking B "do tonight's setup yourselves", P22 Undertaking B "rig a waiting room alarm" (John's wording, shortened to fit), P30 Securing A "fix the modem, pay checked bills". P17 Securing B carries three capabilities in one line. Privacy is read loosely as "out of public view" on P11 Approach B, P19 Approach B and P26 Approach A.

## RC2-09 The Crew win, seen from the station

John passed on an outside write-up of the Crew victory's intent and asked for it to be judged idea by idea, not quoted. Three ideas went into the Lore Guide in fresh wording; the rest were declined.

**Adopted.** *The station never saw a contest.* Section 3, "What a Crew win means", now says the friends held a line for ten evenings while the booth had ten evenings on air, some fuller than others, so it holds no grudge. *The arrangement can come undone without anyone quitting.* The same section says one ordinary change in the town (a roster changing hands, a club losing its room, a shift moving) leaves something undone, and the station picks it up without having changed at all.

**Adapted.** *The station's limits.* The write-up calls the station "not sentient". The guide keeps open whether anything sits at the Host's microphone, so this went in as writer guidance in the design notes: it learns and arranges, never asks why it wants what it wants, and misses what a call means to the people in it; written warm, never cold. The Crew-win design note adds that it doesn't sulk, scheme or grieve, and that a later story needs no stronger station to reopen the trouble.

**Declined.** The dam-and-river image (it makes the win sound like a mistake, and the win is real). A statement of what the game is not about (already implied, and the larger fix stays unprinted). The note on the 11 to 20 arc (already in the guide). The reworded Handover is not applied: it swaps "it has stopped reaching for the town" for rising audience figures and an extra half-hour, which changes John's canon that the station is satisfied. John chose the lighter touch (28 Nov): the station stays satisfied, and the Handover gains one sentence in which Booking has penciled in an extra half-hour (and one sentence was tightened so the Rulebook stays at 103 pages).

The Lore Guide is 66 pages with these additions.

## RC2-10 Split the Lore Guide: setting bible plus card-game chapter (drafted, not adopted)

John's decision (28 Nov): the product line is a grid. One axis is engine-only reference rules with no setting; the other is setting-only bibles (The One Who Stayed, the walled sibling setting, Alice). Each crossing is a game someone can download. So the Lore Guide becomes a setting bible that names no game, plus a chapter that belongs to the card game. The Lore Guide stays canon until the split lands. This entry is the map; no text has moved yet.

**The bible is shared, not copied.** A first draft exists on the necro repository (branch `claude/project-thread-fpult3`, `rules/neutral/future/basin-bible.md`), taken from the Lore Guide section by section. It needs to be checked against this branch, because the Lore Guide here has changed since main: the register cleanup (RC2-03), "What the station promised" (RC2-01) and the Crew-win additions (RC2-09).

**Map of the current guide (about 20,700 words).**

| Goes to | Sections |
|---|---|
| Setting bible, as is or nearly | Start here; 1 The story so far; 2 What Channel 47 is now; 4 The six friends; 5 The Basin and its four towns; Who's who; Deliberately left open; Credits |
| Setting bible, after game terms are taken out | 3 The station's arc and Partway up (the 1 to 10 and 11 to 20 counts are the card game's score; the bible needs the stages named without numbers); Why the friends go back; Same night, two futures; What a Crew win means and The first evening after (the idea is setting, "reaching 10" is not); 7 One future: the station wins; Design notes |
| Card-game chapter | Reading the final score; Points are not verdicts; How the score works; 6 How a program plays out (the five worked evenings, by program number); Story words and their rules terms; Tone calibration by program power; How program endings carry weight; The opening: Before the Schedule; Desks, card factions and World fixtures |

About a quarter of the guide (roughly 5,000 words) is card-game chapter. The rest is setting, of which about 3,500 words need game terms removed first.

**Open points.** Where the one shared copy of the bible lives, since the two games are in different repositories. Whether the card game still ships one bound Lore Guide (bible plus chapter) or two files. Program numbers (P10, P28) appear in setting passages as shorthand and need plain names there.

**Drafted 28 Nov, beside the Lore Guide.** John: go ahead, but do not break the card game until the split is ready. So the Lore Guide is unchanged and still builds. `rc2/tools/split_lore.py` reads it and writes two new files: `settings/bellweather-basin/setting-bible.md` (about 14,500 words, no game terms) and `edition/lore-guide/card-game-chapter.md` (about 5,800 words). Each rewrite in the script names the exact Lore Guide sentence it replaces, so if the Lore Guide changes the script stops and says where.

**What the rewrites do.** World scores became named stages (a novelty, a habit, the first call, indispensable, then the second arc as backdrop). "Crew win" and "World win" became "if the friends hold" and "if the station has the town". The friends' card ratings became plain descriptions. Player roles, what a point is, program cards, the Familiar mark, the three rules words for a bad night and the pointers to the Rulebook moved to the chapter, which opens with a table matching each stage to its World score. The bible gained a Tone section holding the parts of tone calibration that depend on no game.

**Checked.** No card-game term is left in the bible (scanned for score, points, Crew, World, card, player, Rulebook, program numbers and the counts). The bible builds as a 50-page proof with the Lore Guide tools. The chapter is Markdown only so far.

**Two bibles exist.** The skirmish work has a 3,400-word digest of the same setting; this one is the Lore Guide's full setting text. John chose (28 Nov): the full text is the bible, and the short one becomes its primer.

**No fixed sides (John, 28 Nov).** The settings are reference settings for any kind of game, from match-3 to grand strategy, so the bible must not assume cards, a board or two opponents. The bible's opening now says so, "what each side wants" became what the station wants and what the friends want, "the win" became "what they have done", and the writer notes gained "No fixed sides": the town is not a prize either holds, and a game may put its player with the friends, one townsperson, the station, or above all of it. "If the friends hold" and "if the station has the town" stay, as two ways the world can go.

**World facts or card-game residue (28 Nov).** An outside review John forwarded asked five questions of the bible. Each was judged on whether the detail is true of the world or only of the card game.

| Question | Verdict | What changed |
|---|---|---|
| Exactly three saved productions (reunion, farewell, payday) | Residue. The reunion and the farewell are history; the count of three and payday's place among them are the finale rule | The bible says the station is saving a few bigger productions, the reunion and the farewell among them. The chapter keeps the three |
| Three opening programs | Residue in the count. That the station's first asks were small jobs for Mara is a world fact | "Its first small jobs" in the bible; the chapter names the three openers |
| Second arc as backdrop only | Residue. "Never played" is a card-game limit | The bible no longer calls it backdrop and says a story may be set there. "Do not write the far end as happiness" stays |
| Sections 1 to 5 all fixed fact | Fair. Some passages are imagined evenings | The bible now says which kinds of passage are possibilities |
| Mara as an agent who never agreed | Fair, and already canon | One sentence added: the station needs a yes to each thing it asks, never to being the one it asks |

The review also asked for the setting's invariants in one place. The bible's reference section now opens with "What every game keeps": sixteen short lines (four added at the skirmish work's suggestion: it came back by itself, the fixed desks, no cure, only the friends say it aloud), each restating something the guide already says.

**John's ruling on the threes (28 Nov).** A discrete event in the canon can have three named consequences without those being the only three. So the bible keeps the three saved productions and the three first jobs, and says the other desks had plans and beginnings of their own that nobody listed. This replaces the first two verdicts above.

Nothing was removed only because it came from the card game. The station saving productions for the right night, and stopping a promised program having a cost, both stay as facts of the world.

**A gap is not a rule (John, 28 Nov).** Something a game leaves unsaid, such as the librarian's name, is a gap and not an invariant. The setting can fill it, provided every game set in the Basin can take the addition unchanged. Added to the bible's writer notes.

**What the bible is for (John, 28 Nov).** It no longer aims to describe just enough setting for its games. It aims to describe the Basin as fully as is practical, so there is material to draw on when a game needs something filled in or adjusted. The bible's opening and the gap note now say so.

### RC2-11 · How the station gathered its desks (John, 28 Nov)

John's clarification, written fresh into the Lore Guide's "What the station is" and "The Host and its desks" and carried to the setting bible by the generator. No rule or card text changes.

- **Order.** The Host came first, from Mara's letter. The other desks gathered to it in the years the building stood dark, as the town went without things it was owed.
- **The list is not closed.** If the Basin came to need something new, the station would grow a desk for it. The three local desks were already an instance of this.
- **Why the desks get along.** Each desk knows only that something is needed and could be supplied better, in the terms of its own job. To all of them it is the same work, so no desk works against another's project. Added to the writer note "What the station can't do".
- **Unchanged.** What first took the obligation up stays unexplained in print. Each desk keeps its "left undone in 1997" line as its seed.
- **Each desk stands where a person once did more than their job** (John, same day). The pre-1997 floor manager's weekly ring-around had knock-on effects in all four towns that stopped when they left; Booking fills that place. Written as the worked example, with one sentence extending it to the other desks.

### RC2-12 · Two station buildings and the detective show (John, 28 Nov)

Lore Guide and setting bible only. No card or rule text changes, and no printed card conflicts.

- **Two buildings.** The town studio (one room behind the cable counter in Bellweather, walk-in community slots, where *The Lantern Room* was made; now the laundromat) and the main building (past the last houses, below the low dam: transmitter and broadcast equipment, phone room, tape library, larger studios for the news and professional programs). This names what was already printed: the laundromat's painted-over studio door, "the working studio out past the last houses", X04 The Transmitter Below the Dam, the phones ringing in an empty building, and Studio Three.
- **"The studio" and "the old studio"** in programs and endings now mean the main building, stated once in the Lore Guide.
- **The wealth.** Channel 47 was built when the Basin had the money to cable all four towns.
- **The detective show** is a real 1980s series from the station's own library, in crates of tapes that mostly still play. This replaces "cheap bought-in television ... arrive in crates", which implied new deliveries.
- **Judgement calls of mine.** The main building is placed below the low dam so it agrees with X04. Mail for every program came to the main building, which is how Mara's letter is in the building that came back.
- **The mast** (John, decided on a card, same day). The main building stays below the low dam. The relay mast above the Garnet Crossing fire station was the old station's link to the outside, which ties the two towns without moving anything printed. John's follow-up: the mast is the valley's general transmission site because it is the highest point, and it relays Channel 47 over the air to houses off the cable. This squares with X04 (the station's own transmitter below the dam feeds the cable and the mast) and with the printed sign-off scene where a neighbor up by the mast flips the breaker.
- **Echoes** (John, same day). Writer note added: town habits a desk carries further are welcome, never in the station's voice, never blaming the town, and spread so no town becomes an argument about one issue.
- **Still open with John:** which building *The Lantern Room* was made in. RC2-12 says the town studio; the printed evidence is mixed and it is one sentence to flip.
- **No off switch** (writer note). The mast, cable and power can be interrupted for an evening but never stop the station. The printed breaker scene is World card W33 Please Stand By: the station itself rings a neighbor and asks, and the slate is the station on air.
- **The Lantern Room was made at the town studio** (John ruled, same day), and the obligation began there. The split is professional work at the dam site, amateur and public-access work in town. Mara's letter is now left on the desk in the town studio (timeline, origin paragraphs). Squared with the laundromat: the room behind the painted fire door was never let and nobody has a key, and the Host is heard on that block more than anywhere, including on the set over the dryers. The unlet room is my call.
- **The two arcs and the sites.** New paragraph in the second-arc section: in the first arc the station works where people can be met (the laundromat set, the shop window, a studio chair) because every step needs a yes; after ten it has less reason to be met, and the work is done below the dam and sent from the mast.
- **The reunion's seats.** Knock-on from the town-studio ruling: the reunion is "back on the set" (was "back in the studio"), and the Lore Guide now says the town room never held more than a dozen chairs, so the Host is laying out the reunion at the main building. Guests still drive out, as printed.

### RC2-13 · One setting bible (John, 28 Nov)

John's direction: three primary documents. Neutral rules, one setting bible, and the game that combines them. The setting had several documents doing one job, and this entry reduces them to one. It completes RC2-10, which had drafted the split without adopting it.

- **The source.** `settings/bellweather-basin/setting-bible.md` is now the only setting manuscript and is edited directly.
- **Retired.** `edition/lore-guide/lore-guide.md` and `rc2/tools/split_lore.py` are removed from rc2. The last Lore Guide manuscript is on `main` and in history. RC1's published Lore Guide is untouched.
- **Kept, as part of the game.** `edition/lore-guide/card-game-chapter.md`, which joins the setting to the card game and states no fact about the world.
- **Print.** `Bellweather-Basin-Setting-Bible.pdf` (55 pages) is the setting book. `TOWS-Lore-Guide.pdf` keeps its file name for the pipeline and is now the bible with the card-game chapter bound in (70 pages).
- **Build.** The Rulebook build read the Lore Guide manuscript for its word list; it now reads the bible and the chapter. The Rulebook is still 103 pages.
- **Outside this repository.** The skirmish game's short primer (`basin-bible.md` on the necro branch) is the remaining duplicate and is with its owner to redirect.
- **Where the chapter prints** (John chose, 28 Nov). The game ships a companion volume assembled at release from the bible plus the card-game chapter (`edition/lore-guide/tools/bind.py`). The Rulebook is untouched, the game keeps its full setting, and there is one setting manuscript. The bible itself stays game-agnostic.
- **Open with John.** The companion volume's name, now that "Lore Guide" is retired.

### RC2-14 · What a World point is (proof note, 28 Nov)

An outside proof note was right on the fact and its wording was not used. The card-game chapter said every station point "is something that aired", while the same chapter and the Rulebook also give the station points when the friends let part of a job go or run out of time. The sentence now reads: "Each of those points is something that aired, or part of a job the friends had to let go. What aired stays aired, and what was let go stays undone." Companion volume rebuilt (70 pages). The typesetting base file is now kept in `edition/lore-guide/tools/base.json`.

### RC2-15 · The Floor Manager is not a person (John, 28 Nov)

The bible already said nobody is employed at Channel 47 and that its faces are the station itself. After RC2-11 introduced the human floor manager of the 1990s, that needed saying outright. Three additions to the setting bible: the faces are not people (in "What Channel 47 is now"); the Floor Manager is Booking answering the way a floor manager would, not the old employee returned; and a writer note that the station's own staff can talk, ask, remember and act but never get a home, a past or a life outside the job. The chapter and the cards needed no change.

### RC2 master documents rebuilt (28 Nov)

Built in the library layout with the master-manual pipeline. The Rulebook is 103 pages and passed the release checks (overflow, links, plates). The setting bible is 55 pages and the companion volume 70, both with every change through RC2-15. The published set in `print-and-play/` on this branch is now the RC2 set, with r13 moved to `old-versions/`.

### RC2-16 · The Setting Companion (John, 28 Nov)

The game's companion volume is named **TOWS Setting Companion**, replacing the retired "Lore Guide" name. File `TOWS-Setting-Companion.pdf`, folder `edition/setting-companion/`, cover subtitle and PDF title all changed, and the publication index and build scripts follow. "Setting Bible" stays the name of the game-agnostic book. The full set was rebuilt after the rename: Rulebook 103 pages, Setting Companion 70, Setting Bible 55.

### RC2-17 · The Basin in detail: the lore handoff adjudicated (28 Nov)

John made the setting bible's owner the adjudicator of lore changes from other games, with one test: a reasonable change that breaks nothing else is allowed, and once accepted it is canon for every game. The skirmish lane's expansion proposal (about 75 entries) was read against the bible, the card game's programs, endings and card fiction. Accepted entries are written fresh into a new chapter 8 of the setting bible, "The Basin in detail", with a roster of 37 people. The companion's card-game chapter becomes chapter 9. No card or rule text changes.

**Accepted as proposed (own wording):** 1.1, 1.2, 1.4 to 1.8, 2.1 to 2.9, 2.11, 3.1 to 3.7, 4.1 to 4.4, 4.6, 4.8 to 4.10, 5.2 (without its tie-break, which is a rule), 5.3 to 5.6, 5.9, 6.2 to 6.4, 6.6 to 6.8, 6.10 to 6.12, 6.14, 6.16, 7.1 to 7.3, 7.5 to 7.8, 7.10 to 7.12, and the cast. 5.7 and 6.13 are writer notes, not world text.

**Rulings on the entries that touched print:**

| Entry | Ruling |
|---|---|
| 1.1 | Bellweather was the township seat (the council met above its hall). Which town is largest now stays open. |
| 1.3 | Water Board and Winter Line agreement accepted; the Winter Line matches the printed phone line Nadia shares with Bea. Cemetery Board declined. |
| 1.7, 2.7 | The hall has no staff or regular bookings but opens for an evening by key. The cards already have people waiting and setting out chairs at the old hall. |
| Counts | Kept as "about": forty poles, eighty chairs, seven marks. Letters are "hundreds". |
| 2.2 | Accepted. Three key holders don't undo the ending where nobody can say the road was closed: in that ending nobody shuts the gate. |
| 2.4, 4.1 | The block layout and "circle" (lower case) are setting vocabulary. Heather's bench is behind the TV shop. |
| 2.8 | Accepted without the clinic line, which now sits under the clinics ruling. |
| 3.7 | The Wednesday supper is weekly in Bellweather and is not Sam's church kitchen. |
| 4.7 | Accepted, softened: the man is told that night and can rub his name out. |
| 5.8 | "Mara's card is the only one anybody knows of." |
| 6.1 | Settled in one place: the bulletin board crawl fills the time between programs, a card comes up at each join, and the weather loop covers any blank. |
| 6.5 | The co-op's own board carried no names. Names are on it once Channel 47 reads it, from the habit stage. |
| 6.9 | Kept the knock and the spare set. Dropped streets turning blue together and anyone counting. |
| 6.15 | Window and rug kept. Where the small chairs went is left open, because the reunion has a chair for each child. |
| 7.1 | Order accepted, dates left open. |
| 7.4 | The capped pumps belong to Garnet Crossing's shop, which a card ending later moves. The claim that its forecourt is the one place a cell phone works is declined: the bible prints the reception at the mast above the fire station. |
| 7.9 | Changed. The weekly paper still comes out, because a card has a man selling its ads. The street box outside the diner is kept. |
| Depots | Placed: the county road depot at the foot of the upper road, and Noel's bus depot at Morrow Flat. |
| Clinics | Placed: the mine's day clinic with the doctor at Morrow Flat, and the night clinic of P22 in Bellweather. |

**Open hooks.** The bible's "Deliberately left open" list is now the open hooks annex John suggested. It gains the four unnamed figures, the colleague in Ines's scene, the room behind the laundromat's fire door, the small chairs, the dates of the decline, what first took up the obligation, and a note that a game may fix an open number for itself but not for the whole Basin.

**Writer notes added:** the laundromat stays small and its people are never witnesses or clues; small private facts never add up to a mystery; left out with care.

Bible 68 pages, Setting Companion 83, Rulebook 103.

### RC2-19 · Invariants formalised (John, 28 Nov)

John's ruling: every setting bible lists its invariants formally, and invariants have no exceptions; anything not listed has room for maneuver. The Basin bible takes the single-list form, in the Reference chapter, so there is one place to check. "What every game keeps" becomes "Invariants: what every game keeps", grouped as the station, the people, and the place and time, and it now states the rule. Added to the list: the station's staff are not people; the Host came first; no desk works against another; its feelings are never told; no off switch; the six by name; Jo never worked for the station; the town is never to blame; four towns and three sites; 1997. Chapter 8 is deliberately not on the list: it is detail, true but with room in it.

### RC2-20 · Lore serial 0001 (John, 28 Nov)

John's ruling on authority: each game book carries an engine serial and a lore serial tying it to the exact parent books, and is authoritative only for that pairing. The Basin setting bible now has a register, `settings/bellweather-basin/SERIALS.md`, and serial 0001 is issued for the bible as it stood after RC2-19. TOWS RC2 is paired with lore 0001 and card engine rules 0001. Not yet done: printing both serials in the front matter of the Rulebook and the Setting Companion, which waits for the engine rules branch to merge so the two can be stated together.

Follow-up the same evening (John): serials are formal releases and are never cut automatically. Updates are tracked as timestamped versions, `0001.<UTC time>`. The register now lists versions of serial 0001, starting with 0001.20261128T1120Z.

### RC2-18 · Every printed setting fact captured in the bible (28 Nov)

John asked for every setting fact the card game prints to be in the setting bible as well, after a skirmish change was rightly refused on the strength of one card line. Four readers went through the Rulebook (all 103 pages), the Card Reference, How to Play, the Companion's chapter, the endings and the prelude, and checked each fact against the bible: 1,039 rows, 564 of them missing and 44 conflicting. The standing facts, about 200 once duplicates are merged, are written fresh into chapter 8 in five new sections: "The first night, close up", "Inside the main building", "How the desks sound", "Jobs the station has in hand" and "The six and their neighbors, close up". Three small additions sit elsewhere: the invitation's third sentence, the test card, and Ellen Brandt in the roster. Endings and "Years later" lines stay possibilities. Only the standing facts they take for granted were captured. Station money, the station acting with hands, and the other conflicts are not resolved: they are listed with both sources in [lore-audit-2026-11-28.md](studies/lore-audit-2026-11-28.md) for a ruling. No card, rule or chapter text changed. Bible 76 pages, Setting Companion 91. The Rulebook was rebuilt as a check: it is still 103 pages, its text is identical, and its files are unchanged.

### RC2-21 · Rulings on the lore audit (28 Nov)

The RC2-18 capture left its conflicts for a ruling in [lore-audit-2026-11-28.md](studies/lore-audit-2026-11-28.md). Each is ruled here and written into the bible. Where the printed cards and the bible disagreed about a plain fact of place, the print wins, because the bible's version was a placement made the same day and nothing rested on it. No card, rule or chapter text changed.

| Item | Ruling |
|---|---|
| A. Hands and keys | The invariant is refined, not dropped: **no hands outside its own building.** Inside the main building the desks work their own equipment (lights, the loading door, a chalk mark, a sealed room). Anything that leaves the building leaves with a person, and every van, camera and cable outside it is driven or carried by someone who said yes. The station holds no keys to anything in town; the keys to its own desks and rooms are its own. |
| B. Station money | New canon, in "Inside the main building". The station handles money: sponsors, fees, rates, an Advertising Office, Billing, Accounts, an Underwriters' Desk and a payroll computer. All of it comes from Basin people and goes back to Basin people. None of it is wages or rent, so "nobody signed a lease and nobody is on a payroll" stands. Sponsors are another face of Booking. Whether the station needs the money, and who pays its power, is an open hook. *(Revised the same evening, see below.)* |
| C. Pledge drive | Both stand. The board belongs to the Ledger and the slot belongs to Booking. |
| D. Saturday bus | There is no public bus on Saturday. Noel's company bus makes a Saturday run down the valley and stops at the laundromat, and that is what people now mean by the Saturday bus. |
| E. TV shop | Print wins. The shop stands at the far end of Main Street, where the street bends, so its window faces back down the block. |
| F. Does she wonder | Both, in order. In the first weeks she wondered and said so to the friends. She has stopped. |
| G. Dispatcher | Print wins. The county road depot is in Garnet Crossing and shares a yard with the fire shed, and one dispatcher takes the calls for both. The swing gate stays at the foot of the upper road. |
| H. The bench | Print wins. Heather's bench is behind the laundromat. |
| I. Reunion Hall and the hall | The reunion is still laid out in a studio at the main building; the listings call that studio the Reunion Hall. The old hall has bookings again from the habit stage, which is what the card shows. |
| J. The custodian and Ines | Two people. The library's custodian offered to take the blame, and Ines is trying to talk the county out of letting him. |
| K. Travis on the late run | An ending, so a possibility. New writer note "Endings are possibilities": an ending or a "Years later" line never becomes a standing fact, and the bible's Crew win already allows one of the six to take on work. |

**Softer tensions.** O1 stands: pulling one phone's jack quiets one phone for one night and stops nothing. The upper-road ending is a possibility under the new note. P14's loop is not asserted: what runs behind the out-of-order door, and since when, is an open hook. Sam is "they", now a writer note.

**Open hooks added:** the box under Studio Three, Engineering hearing its own goodnight, what runs behind the out-of-order door, and whether the station needs its money.

**Queued for the Rulebook's next revision** (wording only, no mechanics; not edited now):

- Rulebook p. 41 calls specialists "the station's own hands", but they are townspeople.
- How to Play: "a viewer who missed the goodbye the first time" (the show never said goodbye) and "waiting online" (no social media in the setting).
- P10: the knee on the stuck frame reads as Jo, and it was the woman who worked the window. P10 also gives the "Which Saturday?" note to two different authors.
- P09 has two titles ("Before the Transmitter Switches" and "Transmitter Changeover").
- W23 is filed under Engineering, but its flavor names Booking.
- P14's chapter text says the loop has run "ever since" 1997; soften to match the open hook.

The bible and Setting Companion PDFs need one rebuild from this version.

**Revised by John the same evening (A and B).**

- *Favors.* In town the station runs on favors and nothing else. In the early stages they are small. Later it can draw on them for large results, such as the bus being there, but it is always somebody's own bus and somebody's own evening. The station does not mind who does it or why, only that it gets done with Channel 47 involved. The bible gains a paragraph, "It runs on favors", and an invariant, "Favors, not purchases". "No hands outside its own building" stands unchanged: it was checked against this and the two agree.
- *Money.* The books are kept because a station keeps books, and the money was never the point. Sponsors pay or don't, and the ads run either way. The station's own bills are always paid, because the transmitter needs power, and the desks can make and move money from inside the building through their own equipment. The earlier line that all station money comes from and returns to Basin people is withdrawn. The open hook is now which desk keeps the money moving: one desk's whole job, or shared between a desk that keeps records and a desk that works them.
- *Pledge drive (C).* John's reason for the split: the pledge board is the Ledger's because it tracks obligation, and Booking's sheet tracks participation and attendance. The bible's paragraph now says so.
- *What it owes and what it is owed (John, sharpening the money ruling).* The station pays outside suppliers in full and on time, and hardly ever collects what the Basin owes it. Accounts run on, and the owing is what is kept. The bible gains a paragraph under that name. P29 *The Sponsors Pull Out* is re-read in that light with no text change: a sponsor leaving matters because a name leaves the book, not because an invoice is unpaid.
- *What a sponsor brings (John, on P29).* When sponsors pull out the station loses two things. One is tangible: what the sponsor's name brought with it, such as the mine's toolkit for the repair club. The other is being able to say on air that somebody paid it to carry a message. The bible gains a paragraph under that name, and this is the reading of P29, replacing the line above about a name leaving the book. No card text changed.
- *Why the debts are never called in (John).* An open account means the person always answers and the next small ask is easy to grant: the shop that owes for its spots puts the show's card in its window. Added to "What it owes and what it is owed".
- *The same pattern, larger (John).* The open account is the station's whole relationship with people in small: it does not set out to help and be done, or to be liked, but to go on being needed. Added as a paragraph with a one-question test for writers.

### RC2-22 · Lore serial 0001 cut (John, 28 Nov)

John cut serial 0001: the Bellweather Basin setting bible as it stands at version 0001.20261128T1154Z (commit d040230) is the first official bible for the setting. TOWS RC2 is paired with it. The bible and Setting Companion PDFs are rebuilt from it. Still to do: print the lore and engine serials in the front matter of the Rulebook and the Setting Companion, once the engine rules branch has merged.

### RC2-23 · Engine 0001 errata matched in the Rulebook (28 Nov, landed 4 Dec)

The neutral rules thread pinned TOWS to card engine version 0001.20261128T1215Z and listed two errata for the book. Both are wording fixes that bring the book in line with the engine; no play changes.

- **Stand Down.** John ruled that Stand Down works on a fixture on standby, as Contain does. The Contain / Stand Down row now says "at zero Strain, also on standby".
- **Prelude Dawn.** The book read as if effort is raised only on the second Night. Effort is raised and Fatigue cleared every Night; the second Night also moves each opener to II and resets helper uses. The order now matches the engine, in both the Rulebook and the prelude source.

Not taken: the optional note that a reclaimed Plan of known identity is the one visible exception to hand privacy. The engine states it, and the book doesn't need to repeat it. Rulebook re-released at 103 pages.

### RC2-24 · The prelude is part of every match (4 Dec)

John ruled that the prelude is core to every 0001 game, and the Docket engine makes it core (AU-04, SU-09). The rc2 book still printed *Before the Schedule* as optional for a first match, with a way to skip it. Every mention now says every match opens with it, and the skip wording is gone: the Rulebook's setup and prelude sections, the quick reference, the prelude sheet, the kit's start guide, and the "How it plays" line in the Card Game Setting Guide. No other rule changed. Rulebook re-released at 103 pages; the Card Game Setting Guide was rebuilt at 26 pages.

### Docket 0001.20261204T1950Z and 0001.20261204T2000Z in the book (4 Dec)

John adopted two engine changes and the book errata from Gemini's conformance audit ([verdict](../../docs/reviews/docket-0001-20261128T1215Z-gemini-audit-verdict.md)). The working copy now follows Docket 0001.20261204T2000Z. No card text changes.

- **Difficulty (FLOW-BACK E1).** Four programs stay live in the standard game; three makes it easier for the crew and five harder, agreed before the prelude. Setup deals I, II, III, I for four, and all the other programs (leftover minors included) go into the listings shuffle, with the rest put away. Refill, Introduce, the bump and the Dawn 5 finale read the live count. Rulebook, quick reference, rules desk, glossary, start sheet, prelude, lookup and the setting companion's card-game chapter. Awards were tuned for five live programs; retuning for four waits for a test run.
- **When a break retreats (FLOW-BACK E2).** A fixture that breaks during a Take or anchor stops obstructing at once, but its program moves back only when the attempt closes, so the attempt finishes on the panel it started on. Rulebook timing, quick reference, rules desk and glossary. Three arranged rulings are rewritten to match: the anchor Drive, the Red Tally Light (its crew now falls one short unless Heather pushes) and the S16 exchange (the exchange stands; Devon needs a push). The recorded deals in `playtest/deal.md` and the agent-deal studies were played under the old timing and are left as records.
- **Errata.** RD-8 now says specialist profiles are picked in public, since specialists always enter face up. The quick reference lists Contain among the World's Day actions at 1 Supply. P10's ending note reads "On Securing A": a finale prints one route per stage. The quick reference already said "Prelude (every match)".

### Follow-up to the 2000Z change (4 Dec)

An independent review of the change found leftovers. The working copy now follows Docket 0001.20261204T2320Z (a wording erratum to PC-02).

- **W15 adjudication** (coverage, rules desk). At P14 III the W01 break no longer drops the panel to II during the attempt, so Voice 1 is still present: the named program advances and Voice stays at 1, and P14 retreats when the attempt closes. The one-offer ruling stands for any card that changes the panel mid-attempt.
- **Learn to play.** The first broadcast is a fixed teaching position, so it now uses the easier three-program board: the club, the tape and the Weather Desk. The Night Bus and Keys at the Clinic are gone from the table sheet, results and learn-to-play text. Neither paid anything in this position.
- **Smaller fixes.** Rulebook step 7 closes the attempt with any waiting retreat. The rules desk says only the move back may wait after a break. The playtest manual's "sixth program" question reads "a program over the live count". Two rulings no longer speak of the retreat as already made. The conformance record no longer says every later 0001 version is wording only.

### Monograph errata QA-04 and QA-05 (5 Dec)

- **QA-04.** The Card Game Setting Guide's story-to-rules table said "Call In and Stand Down (World helpers)". Call In brings a station specialist, Stand Down removes a World fixture, and either player Asks for a helper, so the row now reads "Ask (helpers, for either player); Call In (World specialists)".
- **QA-05.** Already fixed on 4 Dec: P10's ending note reads "On Securing A" (see the errata above).

### Promoted into serial 0002 (5 Dec)

- **Serial 0002, version 0002.20261205T0126Z.** John promoted the working copy into product serial 0002 without closing it. The books were rebuilt as `tows-card-0002-20261205T0126Z-*`. Their parents are Docket 0002.20261205T0126Z (0001.20261204T2320Z promoted with no change to play) and Bellweather Basin lore 0002.20261205T0126Z. The Rulebook credits and the Card Game Setting Guide name both. No rule or card text changes.

### Docket 0002.20261205T0204Z rule changes (5 Dec)

John approved these after the agent test games (FLOW-BACK F). The books are rebuilt as `tows-card-0002-20261205T0204Z-*`, on Docket 0002.20261205T0204Z and lore 0002.20261205T0126Z.

- **No income cap.** Sign-Off pays every airing and Ratings point in full. Big single-Sign-Off swings are now a design constraint on program data.
- **Ratings flag.** A program with a Ratings mark carries one flag in place of its point tokens. Ratings pays 1 and flips it; an airing pays its printed award, less 1 if flipped.
- **Seal.** Still free, and no longer adds 1 to a Secure award.
- **Revealed Plans.** A revealed Plan stays revealed, even when it is placed at another program after a departure.
- **Teaching game.** Four live programs stays standard; three is described as the teaching game. The How to Play board already uses three.
- Salvage +1 Supply was tested and is not adopted. No card text changes.

### Docket 0002.20261205T0830Z: conformance errata (5 Dec)

A mechanical review checked the Rulebook against Docket 0002 rule by rule (every Appendix B constant, the step orders, the invariants, the variants and the card data against GD-03). The rules text matched; these worked examples and statements did not, and follow Docket now. The books are rebuilt as `tows-card-0002-20261205T0830Z-*`, on Docket 0002.20261205T0830Z and lore 0002.20261205T0126Z. No change to play and no card text changes.

- **Rulings from an ordinary deal.** The calls are arranged positions, not one continuous record. *Which pieces return after a Secure?* moves from P30, now a finale with one route per stage, to P29 The Sponsors Pull Out at III. *Can a tired friend take the last cue?* puts S02's intervention before the crew's C16 Reply (attempt step order); the result is unchanged.
- **Sample opening.** The table plan is named as a harder game with five live programs.
- **What reaches the desk.** Nadia and Devon start at 2 effort, as the example needs.
- **Night ledger.** The print kit's ledger asks the table to circle its live count (3, 4 or 5), so a record of a match names its mode.
- **Setup and cards.** There is no mulligan; each draw deck holds exactly 40 cards with at most two copies of any card. The list of rules no card can change names the steps of an anchor attempt as well as a Take.

### Docket 0002.20261205T0415Z: the four layers (5 Dec)

John accepted P1 to P8 of the card-data review as the introduction to Docket 0002 (FLOW-BACK G). The books are rebuilt as `tows-card-0002-20261205T0415Z-*`, on Docket 0002.20261205T0415Z and lore 0002.20261205T0126Z. No change to play and no card text changes.

- **Cards and the rules.** A new entry in the Rulebook's timing reference: a card wins over a rule only while its own text is carried out, a short list of rules no card can change, and what to do with a card printed against one. Dead Carrier's Rerun is the worked example.
- **Choose a difficulty.** The live count is always the table's choice; the book suggests three for a first match but never requires a count.
- **Card check.** Every card was checked against the invariants list before the change. None breaks one; the closest cases are listed in ENGINE-CONFORMANCE.md.


### Docket 0002.20261205T1900Z: pre-lock Carbon review (5 Dec UTC)

Docket PP-12 drops an unreachable sentence about a face-down Disperse target. Clear Out already states the correct public targets, so TOWS has no rules or card-data change. The document set moves to the new engine pin; lore remains 0002.20261205T0126Z. The [review](../../docs/reviews/docket-0002-20261205T0830Z-carbon-verdict.md) independently checks a guaranteed three-cue Secure of O2 and evaluates its lore and teaching purpose. The prologue is unchanged; 0002 remains open.
