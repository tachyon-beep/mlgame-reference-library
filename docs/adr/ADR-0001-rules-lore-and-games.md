# ADR-0001: How rules, lore and the games made from them are managed

**Status:** Proposed
**Date:** 28 November 2026
**Deciders:** John
**Applies to:** every engine in the ML Reference Library, every setting, and every game made from the two.

## Context

The product line is a grid. One axis is engines: dry reference rule books with no setting in them (the Netrunner-derived card engine, the Skirmish book, and later anything from match-3 to grand strategy). The other axis is settings: books that describe a world and contain no rules (Bellweather Basin, Night Over Wernford, Alice). Each crossing of an engine and a setting is a game someone can download and play.

Until now each game had one owner and one pair of books, so "the rules" and "the lore" could be argued about together. Once one setting feeds several engines, and one engine carries several settings, three questions come up constantly and need one standing answer:

1. When a setting and an engine disagree, which gives way?
2. Who may change what, and who has to be asked?
3. How does a setting grow to feed a new kind of game without breaking the games already built on it?

## Decision

Keep three layers, each with its own book, its own kind of fixed thing, and one owner. Nothing in one layer is changed to suit another.

| Layer | What it holds | What is fixed in it | Where it is written |
|---|---|---|---|
| **Engine** | Rules, numbers, tables, how a game ends | Everything. An engine is not changed for a setting | The engine's reference book and its stable IDs, with executable checks or formal specs where they exist |
| **Setting** | History, people, places, tone | Its lore invariants: the short list of facts the world stops working without | The setting bible, which carries no rules, terms or scores |
| **Game** | One engine met with one setting | Its term table and the slice of the setting it uses | A game chapter, kept beside the engine, linking to the bible |

### Rules of the meeting point

1. **The engine never changes.** A setting is fitted to an engine by bending the setting's concept, never the rules. Every rule the engine prints is carried, including its native subject, reinterpreted as something else wherever possible.
2. **Language is free, meaning is fixed.** Any engine term can be renamed for a game. What it does cannot change. Every renamed term is keyed to the engine's ID in the game's term table.
3. **Presentation is free.** What a state is called, how it is shown and where a piece sits can change, provided nothing about what the state does changes. Reach for presentation before touching the concept.
4. **A setting has no rules and no sides.** A bible must not assume cards, a board, turns or two opposed teams. It describes situations and outcomes in the world.
5. **Lore invariants cannot be changed or contradicted by any game.** Each bible lists its own. They are the setting's equivalent of the engine's rules.
6. **A game need not use every lore invariant.** A game may leave whole parts of the setting out. It may not contradict what it leaves out, and what it does use must hang together as one cohesive, coherent game.
7. **A setting can grow.** When a new kind of game needs content the setting lacks, additions are proposed to the setting. An addition is a new fact about the world that is true for every game, never a fact that exists only to make one game work.
8. **Games that share a setting do not share mechanics.** Work on one game never proposes changes to another game or its books.
9. **The game must be a different experience from the engine's source game.** A rename that plays the same in the head is a failure, even if every rule is carried.
10. **If nothing fits, the game is not made.** When a game cannot be built without changing an engine rule or a lore invariant, the answer is a different slice of the setting, a proposed addition to it, or no game at that crossing.

### Which gives way

- On **what happens at the table**, the engine wins.
- On **what is true in the world**, the setting bible wins.
- The **game chapter** is the only place that bends. It may rename, re-present, select and interpret. It may not alter either parent.
- Where two books state the same fact differently, the setting bible is right and the other is corrected at its next revision.

### Who decides what

| Change | Who decides | How |
|---|---|---|
| An engine rule, number or end condition | John | Not done for a setting. Engine changes are engine work, judged across every game on that engine |
| A lore invariant | John | Rare. Treated like an engine change: judged across every game in that setting |
| An addition to a setting | John accepts; the setting's owner lane lands it | Proposed with the invariants it comes near, then checked by an independent reviewer for tone and for fit with every existing game, before John sees it |
| Term names, flavor, wording, presentation | The lane doing the work | Decided and reported, not asked |
| Which slice of a setting a game uses | The game's lane | Stated in the game chapter |
| Administrative fixes | The lane doing the work | Pre-approved |

John's explanations of what he means are intent, not text to print. The lane captures the intent and writes fresh wording.

### One owner each

Each book has one owning lane, and other lanes send changes to it. They do not edit it. A setting bible has exactly one copy. A generated book is never edited by hand; its source is edited and it is rebuilt.

### Checks before anything ships

- **Engine side:** the game's starter set matches the engine's source data number for number; no rule was dropped; no rule's effect changed under a new name.
- **Setting side:** the game chapter is read against the bible's lore invariants, and against the bible's tone rules in both directions if the engine is symmetric.
- **Independent review:** a reviewer who did not write the work checks tone and fit. Reviewers get the text, not the author's conclusions.
- **Third-party settings** are private mapping exercises only and are never published.

## Options considered

**A. One book pair per game (how it was).** Simple while there is one game per setting. Once a second game shares a setting, every lore fix has to be made twice and the copies drift. Rejected.

**B. Three layers: engine, setting, game chapter (chosen).** One copy of each fact. Costs a split of the existing lore books and the discipline of a term table for every game.

**C. A shared setting that each game may fork.** Lets each game keep the facts that suit it. The setting stops being one world within two games, and "what is canon" becomes a question per game. Rejected.

**D. Let the engine bend for a strong setting.** Produces better single games sooner. It ends the reference library: an engine with per-setting rule changes is no longer one engine, and its checks and specs stop covering the games built on it. Rejected.

## Consequences

- A setting written once can feed any engine, and a rules fix reaches every setting at once.
- Fitting a setting takes more thought, because the only things that can move are the concept, the words and the presentation.
- Some crossings of the grid will have no game. That is an acceptable result.
- Settings need their lore invariants written down as a list. The Basin's first list is in the setting-expansion proposal that accompanies this record.
- Existing lore books that mix world and game (the TOWS Lore Guide) are split into a bible and a game chapter.

## Open

1. Where ADRs and the one copy of each setting bible live, given the engines and games are in different repositories. This record sits beside the Skirmish engine for now.
2. Whether a setting's lore invariants are printed in its bible or kept in a writers' note beside it.
3. Whether a proposed addition needs a second game to want it before it is accepted.

## Related

- ADR-0002: how a setting is turned into a game on a fixed engine (the method, also kept as the `setting-onto-engine` skill).
- ADR-0003: how a setting is grown to fit more games.
- The worked example: `../tows-skirmish-mockup.md`.
