# Open calls

Decisions waiting on John, each with what it is, why it matters and a recommendation. The recommendations are Claude's and are not decisions. When a call is decided, its row is moved to "Decided" with the date and the ruling in a line, and the document it belongs to is updated.

Recorded 28 November 2026.

## A. The Basin expansion proposal

Source: [`settings/bellweather-basin/proposals/basin-expansion-proposal.md`](../settings/bellweather-basin/proposals/basin-expansion-proposal.md). The numbers are the proposal's own.

| # | The call | Why it matters | Recommendation |
|---|---|---|---|
| A4 | Kin ties between printed people (entry 5.3): Cal and Donna Tolliver as in-laws, Bea Niemi and Etta Saari as sisters, Lupe Morales as Rudy Salazar's mother-in-law. | Ties make the valley feel like one place. Bea and Etta also join two towns' local-desk stories in one family, and the bible keeps each local desk to its own town. | Accept the Tollivers and Lupe and Rudy. Drop Bea and Etta as sisters. |
| A5 | The cast of about forty (entry 5.1): an appendix to draw from, and whether any are promoted into the bible's main text. | The bible is meant to be as detailed as practicable, but a main text with forty more names is harder to use. | Keep all of them in the bible as a roster appendix. Promote a name into the main text only when a game uses it. |
| A6 | The second arc: may a game be set there, and must every addition stay true there? | The bible says nothing stops a second-arc story. Several additions are only true while the station still needs a yes. | Yes, a game may be set there. No, an addition need not hold there, provided it is tagged with its stage. |
| A7 | The four figures the bible lists as unnamed: the woman at the TV shop, the woman in Morrow Flat and her brother, the night driver, the mail carrier. Gaps to fill, or left unnamed on purpose? | A game's silence is a gap. A bible that prints "Unnamed" is not silent. The woman at the TV shop is the pattern for the whole town, and a name makes her one person. | Leave all four unnamed, and have the bible say it is on purpose. Accept Ines as the Bellweather librarian. |
| A8 | What a game may fix for itself: populations, distances and set sizes are open or approximate. | A strategy or puzzle game has to pick numbers, and without a rule every such game is one invented figure from a contradiction. | Accept the proposed rule: a game may fix an open number for itself if it says so and keeps the relative order the bible gives. It becomes a line in ADR-0001. |
| A9 | Where the township's papers are (entry 1.1). | In the county records office they are in Devon's hands. That is a good hook for a friend who wants the record accurate, and a risk only if the cable company's papers are among them. | Put them in the county records office, and say the cable company's papers went with the sale. |
| A10 | Whether the old hall can still be used (entries 1.7, 2.7). | The bible and a card use "since the hall closed" as a loss. A hall anyone can book undoes that. | Keep the current wording: no staff and no regular use, but the key holder will open it for a single evening. The loss is the regular use. |
| A11 | Whether "circle" and the Main Street block layout become setting vocabulary (entries 2.4, 4.1). | Both came from a game. ADR-0003 allows that if every game can take it. | Accept both, with "circle" as an ordinary lower-case word. |
| A12 | Whether Bellweather was the township seat (entry 1.1). | It quietly answers which town was biggest. | Accept. It already had the hall, the cable counter and the street-door studio. Say it was the largest then, and leave open which is largest now. |
| A13 | New institutions and counts: the Water Board, the Cemetery Board, the Winter Line agreement, the day-room four, the weekly paper (7.9); and forty poles, eighty chairs, seven weather marks, "a couple of hundred" letters. | Institutions are structure under ADR-0003 and so are John's. Counts must read as facts that are not limits. | Keep the Water Board, the Winter Line agreement, the day-room four (without the tie-break rule) and the paper. Drop the Cemetery Board. Accept the counts, each written as "about". |

Decided already (28 November 2026): A1 two studio sites, with The Lantern Room recorded in town; A2 grow and cut back; A3 echoes allowed, with three limits; A14 the mast as the valley's transmission site, the main site below the dam.

## B. Questions the ADRs leave open

Source: [`adr/ADR-0001-rules-lore-and-games.md`](adr/ADR-0001-rules-lore-and-games.md), "Open".

| # | The call | Why it matters | Recommendation |
|---|---|---|---|
| B2 | Whether a setting's lore invariants are printed in its bible. | The Basin bible already prints "What every game keeps". Some invariants are writers' limits a reader should not see stated. | Keep every invariant in the bible's source, each marked public, writers only, deliberately open, or tone. Print the public ones. |
| B3 | When an engine's reference book, its executable checks and its formal spec disagree, which is taken as right once the defect is raised. | Today nobody may pick the convenient reading, which is right, but the engine's owner still needs a default. | The reference book, because it is the thing people cite. The checks and the spec are corrected to it, unless the book contradicts itself. |
| B4 | Who writes down what each engine lets a game configure. | Neither engine states in one place what is a rule and what is game data. ADR-0001's line between them depends on it. | The engine's owner lane, as a section of each engine reference titled for what a game may set. |
| B5 | What the kinds of book are called. | The names appear on every cover. | "Engine reference", "setting bible" and "game", with companions and primers named as such. |

Decided already: B1 where the ADRs and bibles live (this library).

## C. Main Street

Source: [`games/tows-skirmish/main-street-mockup.md`](../games/tows-skirmish/main-street-mockup.md), "Open calls".

| # | The call | Why it matters | Recommendation |
|---|---|---|---|
| C1 | Six town circles with the station as the Window: keep as the main framing? | It is the idea the whole mock-up stands on: the station is where pieces end up, not a team. | Keep. |
| C2 | The six circle identities, and the friends on list A. List C (fast, talkative, easily rattled) is the other honest fit. | It decides how the friends play against their neighbors. | List A. |
| C3 | Should a campaign sheet keep a running count of who has been at the Window? | It has no effect on play, so it is presentation, but it is the one place a player sees the town leaning in. | Yes. |
| C4 | The season dial: naming the stage for a season, with no mechanical effect. | It is how the game says where on the arc it is set, which every game on this setting now has to say. | Yes. |
| C5 | Should the Wednesday supper be Sam's church kitchen? | Sam's kitchen is in Morrow Flat and Main Street is set in Bellweather. The expansion proposal has the supper as a round that used to tour the towns. | No. Keep them separate, and let the supper be what is left of the round. |
| C6 | Next step: a paper game of The Meeting About Saturday with three starter circles, and a recruitment contest. | It is the first test of whether the mock-up plays. | Yes, once the expansion items it leans on have landed in the bible. |

## Decided

| Date | Call | Ruling |
|---|---|---|
| 28 Nov 2026 | ADR-0001, ADR-0002, ADR-0003 | Accepted by John. |
