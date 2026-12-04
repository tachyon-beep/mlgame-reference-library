# Basin primer: provenance and handoff notes

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/basin-bible-notes.md`). Paths in the text point at the library layout. "This repository" and "the skirmish repository" mean the skirmish engine, now `engines/skirmish/`.

**Superseded 28 November 2026.** The primer these notes sat beside is retired, and the one setting bible is on the library's `rc2` branch. Kept for the record of how the digest was sourced.

**28 November 2026.** Working notes that sit beside [`primer.md`](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/settings/bellweather-basin/primer.md). The bible itself is setting only. Everything about particular games is kept here.

## The grid

John's model: two independent axes. One is the dry mechanical reference games (for example *ML Reference Library · Reference Game Series · Skirmish*). The other is settings only (the walled setting in impaired/, TOWS, Alice and so on). Each intersection is a specific game someone can download and play.

| | The card engine | The skirmish engine |
|---|---|---|
| **Bellweather Basin** | *The One Who Stayed* (exists) | *Main Street* (mock-up) |
| **The walled setting in impaired/** | Its card game (exists, kept in impaired/) | |
| **Alice** | *Sentence First* (in design) | |

So a setting bible carries no rules, an engine book carries no setting, and each intersection has one chapter that joins them.

## Handoff

The card game's Lore Guide is currently bible and card-game chapter in one book. Splitting it changes the card game's document set, so that work belongs to the card game's release thread. This bible is ready to hand over when that thread asks. Until then the Lore Guide is the canon, and if the two disagree the Lore Guide is right.

## How the Lore Guide sorts

 About two thirds of it is world and one third is card game.

| Lore Guide | Shared world (in this bible) | Card game only (stays there) |
|---|---|---|
| Start here | Setting, history, what came back, why it is a problem, title, tone | The two player roles; what a point is |
| 1. The story so far | All of it | Nothing |
| 2. What Channel 47 is now | Origin, the Host and desks, how desks reach, the ordinary station, the listings in the shop window, the voice after midnight, a no to the Host, pressure, growth. The score ladders, restated as stages | Program cards, the Listings as a card zone, which towns have card sets |
| 3. What is at stake | The two arcs, the stages of arc one, why the friends go back, two futures, what the friends' success means, and that the station keeps what it gained | The score rules, Secure and Salvage |
| 4. The six friends | Who they are, where they live, why they came back, what Mara believes, the pairs | Card ratings, Fatigue, Overrun, Withdraw |
| 5. The Basin and its four towns | All of it | Nothing |
| 6. How a program plays out | The five evenings as things that can happen in this world, and the 1997 losses behind "Where the seams show" | Their framing as programs with three endings |
| 7. One future | All of it, as one possible future | The pointer to Rulebook codas |
| 8. Reference | Who's who, the tone ladders by stage and by who it lands on, left open, design notes, the three opening stories | Rules terms, program numbers, the ladder by program power, Years later, the prelude's mechanics, factions and fixtures |


## What each game adds

A game set in the Basin takes the bible as true and adds only how its own rules show them.

| In the bible | The card game | Main Street |
|---|---|---|
| The scale | The station's schedule, a program at a time | One street, one evening |
| Who plays | The friends, against the station as one seat | Circles of townspeople, the friends among them. The station is not a side |
| The stage of the arc | Counted, 1 to 10, and it moves during play | Named for a season, and it sets how things are told |
| "It needs a yes" | A program airs or the friends finish the job | Every Line is after a yes |
| The pattern of the TV shop woman | Each point is more of the town becoming like her | The Window, where people stop to check |
| The desks | Factions, fixtures and programs | Five ways of pressing that anyone can use, and headings on a season sheet |
| The friends' way | Doing a program so people are asked first | The same three habits, on the street |
| What staying costs | Lost sleep, an overrun, a week at home | Room, and what's expected of you afterward |

The card game's column is described fully in the Lore Guide and the Comprehensive Rulebook. Main Street's is in its own chapter, [`games/tows-skirmish/main-street-mockup.md`](../../../games/tows-skirmish/main-street-mockup.md).

## Open calls

1. **Where the bible lives.** It is in the skirmish repository because the work started here. Under the grid it belongs with the settings, not with either engine.
2. **Stage names.** Novelty, habit, first call and indispensable are the Lore Guide's own words, used in the bible as the names for the arc.

Settled by John on 28 November: settings and engines are separate axes, so the bible stays free of any game's rules, and the Lore Guide split goes to the card game's release thread.

## Source and status (28 November 2026)

Drafts 0.1 to 0.3 were taken from the Lore Guide on the card game's `main` (e387841). Draft 0.4 is reconciled with the `rc2` branch (43bb0b7): the origin and Host passages, the three ways the town can go, why the friends go back, the friends' success as the station sees it, the far end ("counts by the town, never by the person") and the two writer notes on the station's limits. The bible has no score numbers, program numbers or card terms. Two things in rc2 were left for the card-game chapter: the three productions the station saves to one side (reunion, Jo's farewell, payday), which is schedule machinery, and the worked evenings. The RC2 lane's own map of the Lore Guide is in `games/tows-card/rc2/CHANGES.md` (on the `rc2` branch) under RC2-10 and agrees with the sorting table above.

**Decision (John, 28 November 2026).** The full text on the library's `rc2` branch, `settings/bellweather-basin/setting-bible.md`, is the Basin bible. [`primer.md`](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/settings/bellweather-basin/primer.md) is its short primer from draft 0.5, and uses the bible's naming of a first arc and a second arc. Where the one shared copy finally lives is still open.
