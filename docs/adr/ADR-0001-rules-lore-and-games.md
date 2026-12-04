# ADR-0001: How rules, lore and the games made from them are managed

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/adr/ADR-0001-rules-lore-and-games.md`). Paths in the text point at the library layout.

**Status:** Accepted (John, 28 November 2026)
**Date:** 28 November 2026
**Deciders:** John
**Applies to:** every engine in the ML Reference Library, every setting, and every game made from the two.

## Context

The product line is a grid. One axis is engines: dry reference rule books with no setting in them (the Netrunner-derived card engine, the Skirmish book, and later anything from match-3 to grand strategy). The other axis is settings: books that describe a world and contain no rules (Bellweather Basin, the walled setting in impaired/, Alice). Each crossing of an engine and a setting is a game someone can download and play.

Until now each game had one owner and one pair of books, so "the rules" and "the lore" could be argued about together. Once one setting feeds several engines, and one engine carries several settings, three questions come up constantly and need one standing answer:

1. When a setting and an engine disagree, which gives way?
2. Who may change what, and who has to be asked?
3. How does a setting grow to feed a new kind of game without breaking the games already built on it?

## Decision

Keep three layers, each with its own book, its own kind of fixed thing, and one owner. A layer is never changed from inside another layer's work. Changes to a parent are proposed upstream and judged there (see "What travels back up").

The purpose is to keep the conditions that produce discoveries, not to freeze the books. A hard fit must not be made easy by quietly moving a boundary.

| Layer | What it holds | What is fixed in it | Where it is written |
|---|---|---|---|
| **Engine** | Rules, how a game ends, and the shape of the data a game may author | Its fixed rules. It also declares what a game may configure | The engine's reference book and its stable IDs, with executable checks or formal specs where they exist |
| **Setting** | History, people, places, tone | Its lore invariants: the short list of facts the world stops working without | The setting bible, which carries no rules, terms or scores |
| **Game** | One engine met with one setting, plus the game's own authored data | Its term table, its data and the slice of the setting it uses | A game chapter, kept beside the engine, linking to the bible |

**The word is "setting".** Not "theme" or "skin", which suggest a coat of paint over a game. The work has shown a setting is not that: it changes what a game is about. Older notes that say "theme" mean setting.

### Why the boundaries are this rigid

There are two reasons, and the second is the less obvious one.

The first is the integrity of the reference. An engine that is quietly altered to make one product better is no longer the thing the other products, the checks and the specs refer to.

The second is that the rigidity is how the project finds things out. A designer making one good game can always escape a hard trade-off by relaxing one side of it: lose a little depth for the story, alter the setting for the play, replace a rule that will not say what it should. Those are sound decisions for a single game. They also mean the hard corner is abandoned before anyone has looked into it. These rules close the usual exits, so someone has to look.

What looks like a trade-off is often a habit of reading. "A skirmish engine means a violent game" and "a party-selection engine means a cast of companions" both looked fixed and were not. So when a fit feels impossible, the feeling is treated as information and sorted before it is resolved. It can be any of four things:

- a real incompatibility between two requirements;
- a rule being read more narrowly than it is written;
- a missing idea that would join the two;
- a design nobody has tried.

From the inside the first feels the same as the other three. Only the first ends in "no game here".

This also changes what counts as effort well spent. The project is not only producing games. It is producing knowledge that carries over to other games, so a long struggle with one awkward fit can pay for itself in a reusable idea, a wiki entry or a new check, and a crossing that fails can still be worth the work. The rules do not promise there is something past the difficulty. They make sure somebody goes and sees.

### Rules of the meeting point

1. **The engine does not change at the meeting point.** A setting is fitted to an engine by bending the game's concept, never the rules. Every rule the engine prints is carried, including its native subject, reinterpreted as something else wherever possible. Work on a game may expose a weakness in its engine and propose a change upstream. The engine is not frozen. What it may not do is learn a lesson for one game only. A change has to be a universal lesson: justified at engine level, apart from the setting that exposed it, and then carried to every other game that uses those rules, each of which is rechecked against it. The worked case is the finale. The Basin card game showed that its story promised a climax its engine did not reliably deliver. The lesson was not patched into that one game. It was made general, as a finale the engine can book for any game, with each game supplying its own data for it. The same holds for a setting's lore invariants.
2. **Language is free, meaning is fixed.** Any engine term can be renamed for a game. What it does cannot change. Every renamed term is keyed to the engine's ID in the game's term table.
3. **Presentation is free, and information is part of the rules.** What a state is called, how it is shown and where a piece sits can change, provided nothing about what the state does changes. That includes what each player knows and when: presentation may not reveal hidden information, hide public information, blur who owns or may use a piece, or change costs, odds, eligibility, scoring or how the game ends. Reach for presentation before touching the concept.
4. **A setting has no rules and no sides.** A bible must not assume cards, a board, turns or two opposed teams. It describes situations and outcomes in the world.
5. **Lore invariants cannot be changed or contradicted by any game.** Each bible lists its own. They are the setting's equivalent of the engine's rules. The list is formal and is part of the bible: either a closing chapter, or a section closing each chapter, naming everything that will always hold for that setting. The list is what separates the two kinds of fact. Anything in the bible that is not on it has room for maneuver: a game may find that someone is out of town for a few days. An invariant has no exceptions.
6. **A game need not use every lore invariant.** A game may leave whole parts of the setting out. It may not contradict what it leaves out, and what it does use must hang together as one cohesive, coherent game.
6a. **A game may fix what the setting leaves open, for itself.** Where the bible leaves a number or a detail open (a population, a distance, how many of something there are), a game may pick a value so that it can be played. It says that it has done so. It does not claim its value is the whole truth of the world: a game with forty townspeople is showing forty, not stating that there are only forty. It may leave the question open and it may narrow it for its own table, but it may never contradict what the bible does say. *(John, 28 November 2026.)*
6b. **A game may reach for a later stage of the setting to explain an effect it already has.** If an engine effect is easier to explain with something the setting only does later on (for the Basin, the station changing what is there), the game may set that moment at the later stage and say so. This supplies a reason in the fiction for an existing effect. It never changes the effect, and it is not a way to vary a rule. *(John, 28 November 2026.)*
7. **A setting can grow.** When a new kind of game needs content the setting lacks, additions are proposed to the setting. An addition is a new fact about the world that is true for every game, never a fact that exists only to make one game work.
8. **Games that share a setting do not share mechanics.** Work on one game never proposes changes to another game or its books.
9. **The game must be a different experience from the engine's source game.** A rename that plays the same in the head is a failure, even if every rule is carried. The test: when a player explains why they made a move, does the explanation belong to this setting, or is it the source game's reasoning with the nouns swapped? Carrying every rule and delivering a different experience are two separate tests, and passing one says nothing about the other.
10. **If nothing fits, the game is not made.** When a game cannot be built without changing an engine rule or a lore invariant, the answer is a different slice of the setting, a proposed addition to it, a change proposed upstream, or no game at that crossing. A crossing that fails is written up with the reason. A documented failure is a result.
11. **Rules and game data are different things.** An engine holds fixed rules that every game on it keeps, and it declares what a game may author within them: which rosters, cards, items or scenarios a game may write, and in what shape. The freedom is whatever the engine declares, never whatever the game assumes. Where an engine has not yet said, the game treats its existing data as fixed and asks. Story wrappers that change no state (an epilogue, a coda, a flavor prompt) belong freely to the game chapter. Anything that changes the starting state or the sequence of play, such as a prelude or a tutorial setup, is only allowed where the engine provides for it.
12. **What happens in play is not canon.** The setting bible says what is true of the world and what can coherently happen in it. The outcome of a match or a campaign is one possible history. It has no authority over any other game unless it is separately accepted as a setting addition.
13. **Every game names its parents, its slice and its gap-fills.** A game's write-up lists the part of the setting it uses and every fact it supplied where the bible was silent. Each gap-fill, and every name among them, is registered with the setting's owner so that two games do not fill the same gap differently. A game records the serial of the engine reference and the serial of the setting bible it was built and checked against. Both kinds of parent are therefore issued under serials. Games pin to a named parent version and move to a newer one deliberately. A change to a parent does not silently change a released game. It triggers a compatibility check of each game on that parent, and each is rebuilt, rechecked and released against the new version.

### Admitting an engine

The rigidity above only works if the engine was fixed before the game met it. An engine written by the lane that is about to fit a game to it gives way exactly where it is pushed, and the later proof of zero changes passes because the engine was written to pass it. So an engine enters the library only when all of these hold:

- **It is written apart from the setting that prompted it:** by a different author, or before its author has read that setting.
- **It names its sources:** the game or tradition its rules derive from, and the licence position.
- **Any rule that mirrors a lore invariant of the prompting setting is flagged.** A rule that happens to say what one setting needs is the first place to look for a setting hidden in an engine.
- **It is shown against a second setting** before the first game's fit on it is counted as a test of anything.
- **It says what a game may set (rule 11) and is issued under a serial (rule 13).**

Until then it is a draft engine, and a game built on it is a sketch.

### What travels back up

A game is also where weaknesses in its parents become visible. Discoveries travel upstream. Changes do not: a game's lane proposes, and the parent's owner decides and makes the change.

| Discovery | Where it goes |
|---|---|
| **Engine discovery:** a weakness or gap in the shared rules | Proposed to the engine's owner, judged across every game on that engine |
| **Setting discovery:** a missing or unclear fact about the world | A conflict, or anything touching printed text, another game, an invariant or an open question, is asked of the setting's owner lane and not settled inside the game's lane. A plain gap may be filled and is then registered with the owner (ADR-0003, "Questions from a game"). Rulings and registered fills are passed to every lane building on that setting |
| **Design discovery:** a lesson that holds beyond this game | Written into the design wiki |

A game's lane starts from the assumption that its engine will not change, and works as though that were certain. The room a game has is in the reading, and that room is wide. A number the engine tracks does the same thing in every game, but what it stands for is the game's to decide: a count that ends a piece's part in one game as injury can be, in another, how well someone is holding up in front of the neighbors. Proposing a change upstream is nonetheless always open, in the way a kernel contributor sends a patch expecting to have to argue for it. The test is whether the proposal is better for every other game that uses those rules. If each of them can be shown that it is, the change goes into the core rules under a new serial. If not, it does not, and the game adapts.

What an engine lets a game set, as against what is a rule, is stated in the engine's reference book where it needs stating. It is part of the rules and carries their authority. It is not a separate document.

The design wiki takes lessons from both sides: what was learned about fitting rules, and what was learned about growing and using a setting. It is a record of what has been learned, with the kind of evidence behind each entry. Its principles are to be weighed where they apply and stay open to counterexamples. A wiki entry does not override an engine or a setting unless it is adopted into that parent through the parent's own change process.

### Which gives way

**Duplication is permitted, but authority is never in doubt.** A game's book repeats the rules it plays by and the part of the setting it uses, because a player should not need three books open. Repeating them gives the game no say over them. The parent engine is the authority on mechanics. The parent setting bible is the authority on the setting. A game's book is the authority only on its own choices: its names, its presentation, its selection and its game data. Even there it speaks only for the pairing of parents it names, as set out below. If a reader ever has to ask which book is right, the answer is already fixed and is the parent.

Further documents may be made where they help: a game companion that brings the wide setting down to what one game uses, a primer, a quick reference. Each one says on its first page what it is derived from and that the parent wins. A derived document never becomes a place where a rule or a fact is decided.

- On **what happens at the table**, the engine wins.
- On **what is true in the world**, the setting bible wins.
- The **game chapter** is the only place that bends. It may rename, re-present, select and interpret. It may not alter either parent.
- Where a game's book states a rule or a fact of the world differently from its parent, the parent is right and the game's book is corrected at its next revision.
- Where an engine's reference book, its executable checks and its formal spec disagree, that is a defect that blocks release. Nobody resolves it by picking the reading that suits the work in hand. It goes to the engine's owner. The owner settles it in a fixed order. The formal spec is the authority. The engine's reference book comes next and is corrected to the spec. Executable checks come after both and are corrected to them. Where an engine has no formal spec yet, its reference book stands first until one exists.
- **A game's book has no authority of its own.** It carries two serials: the serial of the engine reference it was built on and the serial of the setting bible it draws from. Each ties back to the exact book that fed it. The game's book is the authority for that pairing and for nothing else, and it holds that authority only through its two parents. Read against any other serial of either parent, it decides nothing.

### Who decides what

| Change | Who decides | How |
|---|---|---|
| An engine rule, number or end condition | John | Never done inside a game's work. A game may propose it. It is engine work, judged across every game on that engine |
| Game data the engine permits (cards, rosters, scenarios) | The game's lane | Authored within the shape the engine declares, and checked against it |
| A lore invariant | John | Rare. Treated like an engine change: judged across every game in that setting |
| An addition to a setting | John accepts; the setting's owner lane lands it | Proposed with the invariants it comes near, then checked by an independent reviewer for tone and for fit with every existing game, before John sees it |
| Term names, flavor, wording, presentation | The lane doing the work | Decided and reported, not asked |
| Which slice of a setting a game uses | The game's lane | Stated in the game chapter |
| Administrative fixes | The lane doing the work | Pre-approved. These are typos, broken links, and layout or build fixes that change no meaning, tone or number. Anything that changes wording a reader would notice is not administrative |

John's explanations of what he means are intent, not text to print. The lane captures the intent and writes fresh wording.

### One owner each

Each book has one owning lane, and other lanes send changes to it. They do not edit it. A setting bible has exactly one copy. A game's own book still prints the part of the setting it uses, since a game is a subset of the lore by definition; that is expected and is not a second copy of the bible. A generated book is never edited by hand; its source is edited and it is rebuilt.

### Checks before anything ships

- **Engine side:** the game's starter set matches the engine's source data number for number; no rule was dropped; no rule's effect changed under a new name. Where the engine has executable checks, the number-for-number match is run by them and not by eye.
- **Setting side:** the game chapter is read against the bible's lore invariants, and against the bible's tone rules in both directions if the engine is symmetric.
- **Independent review:** a reviewer who did not write the work. It is said before the work starts whether a reviewer observes or takes part. An observer reports at the end and does not touch the work. A participant's findings are logged as inputs as they arrive, with the later decisions each one caused. Either way the reviewer writes a separate report and never edits the builder's log. Reviewers get the text, not the author's conclusions. One reviewer may do several of the reviews below, but each gives its own result, and passing one does not imply passing another.

| Review | Question |
|---|---|
| Mechanical | Is it faithful to the engine, including what players know and when? A balance check includes a search for the best line of play, not only a run of named play styles |
| Canon | Is it consistent with the setting and its lore invariants? |
| Experience | Is it a different experience from the source game, and a good one? |
| Integration | Are the parent versions named, and which other games are affected? |
| Editorial | Wording, terms, presentation, references |

- **Where a setting comes from.** Each setting records the source of its material and the licence it carries. A setting that is our own invention, or our own reading of a public-domain work (Alice), is ours. A setting drawn from someone else's work is used only as far as its licence allows, and is judged by whether that licence suits ML research, not only by whether it allows publication (the library's [`LICENSING.md`](../../LICENSING.md) holds the current position). A world we have no licence for is a private mapping exercise only. Whether and how a setting is published is a separate decision from whether it is sound.

## Options considered

**A. One book pair per game (how it was).** Simple while there is one game per setting. Once a second game shares a setting, every lore fix has to be made twice and the copies drift. Rejected.

**B. Three layers: engine, setting, game chapter (chosen).** One copy of each fact. Costs a split of the existing lore books and the discipline of a term table for every game.

**C. A shared setting that each game may fork.** Lets each game keep the facts that suit it. The setting stops being one world within two games, and "what is canon" becomes a question per game. Rejected.

**D. Let the engine bend for a strong setting.** Produces better single games sooner. It ends the reference library: an engine with per-setting rule changes is no longer one engine, and its checks and specs stop covering the games built on it. Rejected.

## Consequences

- A setting written once can feed any engine, and a rules fix reaches every setting at once.
- Fitting a setting takes more thought, because the only things that can move are the concept, the words and the presentation.
- Some crossings of the grid will have no game. That is an acceptable result, and it is recorded.
- Each engine has to state what a game may configure. The Skirmish book and the card engine have not yet done so in one place.
- Games need a small record of their parent versions. No format is fixed here; it follows each repository's conventions.
- Settings need their lore invariants written down as a list. The Basin's first list is in the setting-expansion proposal that accompanies this record.
- Existing lore books that mix world and game (the TOWS Lore Guide) are split into a bible and a game chapter.

## Open

The record is accepted with these questions still open. They are tracked, with a recommendation each, in [`../open-calls.md`](../open-calls.md).

1. ~~Where ADRs, the list of engines and settings, and the one copy of each setting bible live.~~ Settled 28 November 2026: this library. ADRs are in `docs/adr/`, each setting bible in `settings/<setting>/`, and no engine owns project-wide policy.
2. ~~Whether a setting's lore invariants are printed in its bible.~~ **Settled by John, 28 November 2026:** yes, as a formal list. See rule 5.
3. ~~When an engine's reference book, executable checks and formal spec disagree, which one is taken as right.~~ **Settled by John, 28 November 2026:** the formal spec, then the reference book. A game's book is authoritative only for the pairing of serials it names. See "Which gives way".

4. ~~Who writes down what each engine lets a game configure.~~ **Settled by John, 28 November 2026:** it is part of the engine's reference book, where necessary. See "What travels back up".
5. ~~What the kinds of book are called.~~ **Settled 28 November 2026** by the setting's owner, to whom John passed it: "engine reference", "setting bible" and "game", whose book is its Rulebook. Derived books are called "companion" or "primer" and are never authoritative.

**Settled in review (28 November 2026):** an addition to a setting does not need a second game to want it. The test is whether it belongs to the world apart from the difficulty that prompted it.

## Revision notes

28 November 2026, on acceptance: added 6a (a game may fix what the setting leaves open, without claiming it is the whole) and 6b (a later stage of the setting may explain an existing effect, never vary a rule), both John's rulings on the open calls.

28 November 2026, after an outside review John passed on: rule 1 reworded so the engine is protected at the meeting point and not frozen; added the upstream path for discoveries and the design wiki's standing; rules 11 to 13 (rules versus game data, play is not canon, games name their parents); information added to the presentation rule; a test for "a different experience"; failed crossings recorded; reviews separated; setting provenance and licence stated. From a second outside review the same day: version pinning made explicit; story wrappers separated from preludes that change starting state; the engine-side match automated where checks exist; "administrative fixes" defined. Both reviews recommended a central home for ADRs and bibles and keeping lore invariants inside the bible, which matches the recommendations under Open. From John the same day: the engine is not frozen but its lessons must be universal, with the finale as the worked case; and the section on why the boundaries are rigid.

28 November 2026, accepted by John from the post-mortem of the journey-game runs: the engine admission rule; setting questions routed to the setting's owner with rulings passed to sibling lanes; write-ups listing parent serials, slice and registered gap-fills; reviewers declared as observer or participant, with a best-line search in balance checks; the design wiki open to setting-side lessons. Also recorded that day from John: B2 (invariants listed formally in the bible), B3 (the order of authority and the two serials), B4 (what a game may set is in the engine reference; upstream proposals always open).

## Related

- ADR-0002: how a setting is turned into a game on a fixed engine (the method, also kept as the `setting-onto-engine` skill).
- ADR-0003: how a setting is grown to fit more games.
- The worked example: [`games/tows-skirmish/main-street-mockup.md`](../../games/tows-skirmish/main-street-mockup.md).
