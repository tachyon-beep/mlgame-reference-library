# ADR-0003: How a setting is grown to fit more games

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/adr/ADR-0003-growing-a-setting.md`). Paths in the text point at the library layout.

**Status:** Accepted (John, 28 November 2026)
**Date:** 28 November 2026
**Deciders:** John
**Depends on:** ADR-0001, ADR-0002

## Context

A setting written for one game holds what that game needed. The Basin was written for a two-sided card game about evenings at a station, so it is rich in programs and thin in streets, standing groups, routes, calendars and anything that comes in sets. Step 2 of ADR-0002 keeps running into that: the concept can only bend as far as the setting has content.

The engine cannot give, so the setting has to grow. Growth is the riskiest change in the whole system, because a setting is shared. One careless addition can explain away a mystery, hand the antagonist a new power, or tilt the tone, and every game built on the setting inherits it.

## Decision

A setting grows by proposed additions, made against a written list of its lore invariants, checked by someone who did not write them, and landed by the setting's one owner.

### What the bible is for

A setting bible does not aim to hold just enough for the games that exist. It aims to describe the setting in as much detail as is reasonably practicable, so that when a game needs something filled in or adjusted there is a rich body of material to draw on. Growth is the bible's normal state, not an exception made for one game.

Two things keep that from becoming a burden:

- **Detail is not invariant.** The lore invariants stay a short list, and they are what a game may never contradict without the setting's owner. Everything else in the bible is true of the world but ordinary: it can be filled in, corrected or adjusted by the steps below at a cost that matches how many games lean on it. A long bible must not mean a long list of things nobody may touch.
- **Detail obeys the setting's tone.** More detail does not mean more going on. The Basin is four thinning towns, so its detail is mostly of what has shrunk, closed or stopped being asked for.

The bible is one document with one copy. Shorter or narrower documents may be drawn from it where they help, such as a primer or a companion for one game. Each names the bible as its parent and is corrected to match it. None of them is a place where a fact is decided.

This does not stop a game carrying setting text. A game takes a part of the setting by definition, and its own book should print the part it uses, in its own words where that serves the game. That duplication is expected. The rule, from ADR-0001, is that duplication is permitted but authority is never in doubt: where a game's book and the bible differ on a fact of the world, the bible is right and the game is corrected.

### What an addition is

- **A new fact about the world**, true for every game, including games that never mention it.
- **Grown from something already printed.** Good additions extend a line the bible already has. They do not arrive from outside.
- **Content, not rules.** People, groups, places, objects, routines, history, things that recur, things that can be counted, contested, collected, routed or matched. No game terms.
- **Modular.** Each addition says which parts of the lore it leans on, so a game can take it without dragging in parts it does not use.
- **Sideless.** It does not assume who the players are or that there are two teams.

Prefer additions that generate situations over additions that only list things. A standing disagreement, a custom, a scarce thing or a deadline keeps producing new evenings without more lore. A catalogue of places and objects is still needed, mostly by games with little story, but it runs out.

A detail that first appeared in a game can be a fact of the setting, and the game is then simply using the setting the way any other game could. The test is how it is written, not where it came from. A canon event may have named consequences: "here are three things that happened as a result" is a fact about the world, on the understanding that other things happened too and went unrecorded. What does not belong in the setting is a count or limit stated as if the world could hold no more because one engine has room for no more. So the bible says three things happened. It does not say only three could. The same event can be picked up from any direction. The card game uses the first calls to Mara as its opening jobs. Another game could spend its whole length on the six getting out to a closed station to find out why one of them is being called from it. Both are the same canon event, and neither owns it.

### Questions from a game

There are two cases, and they are handled differently.

- **Ask first.** A conflict in the bible, or a gap whose filling would touch printed text, another game, a lore invariant or a question the bible leaves open on purpose. The game's lane does not settle it. It asks the setting's owner and waits for the ruling.
- **Fill, then report.** A plain gap that touches none of those. The game's lane may fill it without asking, as set out under "The lore is as universal as the rules" below, and registers the fill with the owner straight away. The fact is canon from the moment it is registered, unless the owner rejects it.

If a lane is not sure which case it has, it is the first. Either way the owner's ruling, or the registered fill, goes to every lane building on that setting, not only the one that asked. What a lane learns about growing or using a setting, beyond the fact itself, goes to the design wiki.

### What an addition may never do

- Change or contradict a lore invariant.
- Close a question the bible leaves open on purpose.
- Give the setting's central force a new ability, a new motive or a way to be defeated.
- Raise the tone ceiling, or concentrate harm on one person or one kind of person.
- Exist only to make one game work. If it would be false in another game, it belongs in that game's chapter, as presentation or interpretation.
- Turn something that happened in one game's play into a fact. Outcomes of play are possible histories, not canon.

**The lore is as universal as the rules.** A reasonable change that breaks nothing else is permitted, and a game's lane may make it without asking: if no game cares where the township's papers are kept, the lane that needs them somewhere may place them. Having placed them, that is where they are, for every game. The fact travels back up to the bible and binds all games from then on, exactly as a rule in the engine would. So the freedom to fill a gap comes with the duty to report it to the setting's owner, who adjudicates anything that touches printed text or another game. *(John, 28 November 2026.)*

**When the owner says no.** The setting's owner may reject a change. It does not reject unreasonably, but it will not let one game alter what carries weight for another. A rejection is not an invitation to argue the change through or to route round it. The game's lane then has to make its game work without it, and that usually means stepping back and adjusting the game at a larger scale (a different slice, a different reading of an effect, a different stage), as ADR-0002 does when a concept will not fit an engine. *(John, 28 November 2026.)*

A game's silence is not an invariant. If a game built on the setting never names a person, a place or a date, that is a gap the setting may fill, not a fact the setting must protect. Games are not fixed consumers of the setting. The setting may change under them, on the same condition the engine works to: the change has to be one every game built on it can take. "Can take" means the game is still true as printed, or can be made true with a small patch its owner agrees to. Naming the librarian passes: a card that says "the librarian" is still true, and a game that wanted the name could add it in a line. The cost rises with how much a game leans on the thing being filled. If a game had the librarian as its central character, naming her or giving her a history would be a change to that game, and its owner would have to be asked first. Only something the bible leaves open on purpose, and says so, is protected from being filled.

Filling gaps ahead of need is worth doing for its own sake. Each gap filled makes a later, larger change cheaper, because the change has something already in the world to stand on. A game that needs the library to matter costs less to reconcile if the library already has staff, rooms and hours than if all of that has to be invented and agreed at the same moment. This is the case for growing a setting before a particular game asks.

An addition does not need a second game to want it. The test is whether it belongs to the world apart from the difficulty that prompted it.

One more check applies to a setting whose parts each carry a theme, as the Basin's towns do. Additions must not pile onto a part's theme until that part reads as an argument about one issue. A town is a place where many things are true, and its printed question is one of them. The reviewer counts, per town or per faction, how many additions bear on its theme, and flags any part where most of them do. The test is how a player meets it: a game may hold a coherent position overall, but a player who sees a particular town come up should never think "that one again" for any reason except that it is hard to play.

### The steps

1. **Write the lore invariants down.** A numbered list of the facts the setting stops working without, taken from the bible and from the owner's rulings. This list is the brief for everyone who follows.
2. **Say what is missing and for whom.** Name the kinds of game the setting cannot yet feed, and what each would need from a world: sides and places for a tactical game, flows and calendars for a strategy game, motifs and sets for a puzzle game, people and meetings for a story game.
3. **Brainstorm by lens.** One drafter per kind of game, each given the invariants and the full bible, each asked for additions that kind of game could use. Drafters propose volume. They also list what they rejected and why.
4. **Sort.** Merge duplicates, drop what breaks an invariant, and prefer additions that more than one lens asked for. Mark each survivor with what it grows from, what it leans on, which kinds of game it feeds, and its risk.
5. **Check it against every existing game.** For each game already on the setting: does any addition contradict its rules chapter, its printed cards or text, or its endings?
6. **Independent review.** A reviewer who took no part in the drafting reads the proposal against the bible for tone and against the existing games for fit, and tries to break it. The reviewer is given the text, not the author's view of it.
7. **The owner decides.** John accepts, declines or redirects each addition. Accepted additions are intent: the setting's lane writes the final wording.
8. **One lane lands it.** Accepted additions go to the lane that owns the bible. Nobody else edits the bible, and a generated bible is changed through its source.
9. **Existing games are not reopened.** An accepted addition does not oblige any existing game to use it.

### When a setting is ready to be shared

A setting written for one game is ready to feed others when it passes these tests. They are also the tests an addition should move it toward.

1. **It stands without its central premise in view.** Take the setting's main strangeness out of the immediate scene. Is there still a working world underneath, and would a game set there still plainly belong to this setting?
2. **It generates situations.** Its people and pressures keep producing new trouble with no further lore.
3. **It does not need its original protagonists.** Something worth playing happens without them.
4. **It reads without any game's rules.** Nothing in it needs a rulebook to make sense.
5. **Its invariants can be listed.** A reviewer who did not write it can say what a game must never contradict.
6. **It works at more than one scale.** One person's week, a street, a town, the whole valley.

A setting that fails one of these is not rejected. It is grown, by the steps above, toward passing.

### How big a change is

| Size | Example | Who decides |
|---|---|---|
| Color | A named street, a shop, a local saying | The setting's lane, reported |
| Content | A standing group, a yearly event, a route, a set of objects | John, after review |
| Structure | A new institution, a new layer of history, anything that touches how the central force works | John, after review, judged across every game in the setting |
| Invariant | Anything on the invariant list | Not an addition. See ADR-0001 |

## Options considered

**A. Let each game add what it needs in its own chapter.** No coordination needed. The same world then has facts that are true in one game and absent or false in another, and the setting stops being shared. Rejected for anything beyond presentation.

**B. Grow the setting freely and fix clashes when found.** Fast, and clashes in tone are found late or never, since nothing fails when tone drifts. Rejected.

**C. Proposal against written invariants, independent review, one owner lands (chosen).** Slower per addition. It is the only option where a second and third game make the setting richer for the first.

## Consequences

- Every setting needs its invariant list before it can grow. Writing that list is useful by itself: it is where disagreements about what the setting is turn up.
- The bible gets larger than any one game needs. ADR-0001 rule 6 is what keeps that from being a burden: no game has to use it all.
- Review costs time on every round of additions. That is the price of a shared world.
- Declined additions are kept with the reason, so they are not proposed again.

## Related

- ADR-0001, ADR-0002.
- The readiness tests were added on 28 November 2026 from an outside review John passed on. Six of its eight criteria were kept, merged, and two dropped as restating the others.
- First use: the Basin setting-expansion proposal, [`settings/bellweather-basin/proposals/basin-expansion-proposal.md`](../../settings/bellweather-basin/proposals/basin-expansion-proposal.md).
