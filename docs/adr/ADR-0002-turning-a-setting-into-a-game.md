# ADR-0002: How a setting is turned into a game on a fixed engine

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/adr/ADR-0002-turning-a-setting-into-a-game.md`). Paths in the text point at the library layout.

**Status:** Accepted (John, 28 November 2026)
**Date:** 28 November 2026
**Deciders:** John
**Depends on:** ADR-0001

## Context

ADR-0001 says the engine never changes and the setting's invariants never change, so a game is made in the space between them. That leaves an odd job: take a world, fit it onto rules written for something else, change none of those rules, and still deliver a different experience from the game the engine came from. A reskin ("a gang fight in a TV station") fails even when every term is renamed.

The first attempt at this (the Basin on the Skirmish engine, "Main Street") went wrong in the same few ways before it went right: it changed the win condition, it dropped rules that did not suit, it put the story beside the game, and it assumed the obvious two sides. The method below is what was left once those were corrected. It is recorded here so the next crossing of the grid starts from it.

## Decision

Every game at a crossing of the grid is made in two halves, in this order. The first half bends the concept to fit the engine. The second half rewires terms and pieces. Rewiring before the concept fits produces a reskin.

### First half: make the concept fit

1. **Fix the invariants first.** Read the engine's actual rules, IDs and checks, and the setting's lore invariants, and write down what cannot change. Do not work from memory of the source game or from a summary.
2. **Bend the concept, not the engine.** Extend and trim the game's concept until it has what the engine needs: sides, pieces, something to contest, a reason to keep playing. Keep two lists: what the concept gained and what it gave up. If the setting itself lacks the content, that is a setting addition and goes through ADR-0003.
3. **Add the engine's native subject only as a last resort.** If the engine is about fighting, the setting gains literal fighting only when no other reading works, and the write-up says so.
4. **Work backwards from the ending.** Take the engine's end condition as given and ask what it has to mean for the game before it to be worth playing. Never argue with the end condition.
5. **Name the difficulty before resolving it, and log why a fit fails.** When a crossing is set aside, the log gives the reason at the level it belongs to: the concept, the engine or the setting. "It does not fit" is not a reason, and the reason easiest to give is checked against the others before it is accepted. When the fit feels impossible, say which it is: a real incompatibility, a rule read more narrowly than it is written, a missing idea, or a design nobody has tried (ADR-0001, "Why the boundaries are this rigid"). Do not relax either side to make the feeling go away.
6. **Find the one idea that carries the rest.** Reinterpret the engine's central verb once, well, and let the other rules follow from it.

### Second half: rewire

7. **Rewire every rule and drop none.** Give each rule family a reading, in a table: engine rule, what it does, what it means here. Rules that land suspiciously well show the carrying idea is right.
8. **Reach for presentation before anything else.** When a reading strains, first ask whether showing the state differently fixes it.
9. **Decide who the sides are late, and question the obvious answer.** The setting's antagonist need not be a team. It can be where the pieces end up, or what benefits whoever loses.
10. **Make the setting the consequence of play.** If the story happens beside the game and not because of it, rework the sides or the presentation until play causes the story.
10a. **Ask what each mechanic implies about the world, and for whom.** A rule read into the setting says something about the people in it: who pays, who is counted, who is left out. Write that down for each rule family, and run the same question on results from bots and playtests as well as on the rules. A reading that implies something the bible forbids is a canon finding, not a tuning note.
11. **Choose the slice.** State which parts of the setting the game uses and which it leaves out. What is left out is never contradicted, and what is used must be cohesive and coherent without the rest.

### Proving it

12. **Test for a different experience.** Narrate one full round with real dice and real numbers in the new terms. If it reads as the source game with the nouns swapped, go back to steps 4 to 6.
13. **Prove it with zero changes.** Rename an existing roster, deck or item list without touching a number, and play it on paper. New data the engine permits a game to author comes after this proof, not instead of it.
14. **List the strains honestly.** Say where a reading only works by squinting, and what is covered at family level and not rule by rule.
15. **Leave sibling games alone.** Check the write-up proposes nothing for any other game.

### What is delivered

One game chapter, kept beside the engine and unmerged until John approves it: the engine serial and setting serial it was built on; the first log entry, which is the lane's reading of what was asked and goes to John; the brief and invariants; what the concept gained and trimmed; working back from the ending; the carrying idea and the mapping tables; presentation choices; the sides, with alternatives considered; the slice of the setting used; the gap-fills, registered with the setting's owner; a zero-change starter set; one worked round; strains, gaps and open calls. The chapter links to the setting bible and does not restate it.

## Options considered

**A. Rename first, justify after.** Fast, and every term ends up with a label. It is the route that produces a reskin, because the end condition and the central verb keep their source meaning. Rejected.

**B. Start from the setting's story and pick the rules that suit it.** Produces a faithful adaptation and breaks ADR-0001, since rules get dropped or softened. Rejected.

**C. Concept first, then rewire, then prove on paper (chosen).** Slower at the start. It finds a bad fit before anything is built, and its proof step needs no new content.

## Consequences

- The hard thinking is in steps 4 to 6 and 9. Time spent there is not wasted time.
- A fit that fails, or that exposes a weakness in the engine or a gap in the setting, is written up and sent upstream as ADR-0001 describes. The game's lane does not fix a parent itself.
- A game can be judged before any art, cards or code exist, from the worked round and the zero-change set.
- Some fits will be honest partial fits. Step 14 exists so those are stated, not hidden.
- The method is also kept as a working skill, `setting-onto-engine`. This record is the policy and the skill is the checklist. If they differ, this record is right and the skill is corrected.

## Related

- ADR-0001 (the layers and which gives way), ADR-0003 (growing a setting).
- Worked example: [`games/tows-skirmish/main-street-mockup.md`](../../games/tows-skirmish/main-street-mockup.md).
