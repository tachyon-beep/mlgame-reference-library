# Setting library and non-combat skins

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/theme-library-concept.md`). Paths in the text point at the library layout. "This repository" and "the skirmish repository" mean the skirmish engine, now `engines/skirmish/`.

> **Terms (28 November 2026).** The project's word is now "setting", not "theme" or "skin" (ADR-0001). This note keeps its original wording, except that the library renamed its file (it was `theme-library-concept.md`) and the headings that name the library. Read "theme" and "skin" here as "setting".

**Update, 28 November 2026.** John has since set a stricter rule for skins on this engine: every rule maps 1:1, including combat, and is reinterpreted rather than dropped. Where this note says a world may leave a mechanic unused or change how a game is won, that no longer applies. The first mock-up under the stricter rule is [Main Street](../../games/tows-skirmish/main-street-mockup.md). He has also settled open question 4: the skirmish game and the card game share a setting, not mechanics, so neither feeds the other and nothing here proposes moving or editing [`ENGINE-TERMS.md`](../../engines/card/ENGINE-TERMS.md).

**Concept note · exploratory · 27 November 2026.** Nothing here changes the corpus, the gym or any published book. It records an idea so it isn't lost: one library of worlds that can be projected onto either engine, a reading of the skirmish primitives that has nothing to do with fighting, and a first skin for *The One Who Stayed* (TOWS) with the C64 game *Shogun* (1986) as its touchstone.

## The grid (John, 28 November 2026)

Two independent axes. One is the dry mechanical reference games, such as *ML Reference Library · Reference Game Series · Skirmish*. The other is settings only: the walled setting in impaired/, TOWS, Alice and so on. Each intersection is a specific game someone can download and play. A setting bible carries no rules, an engine book carries no setting, and each intersection has one chapter that joins them. The first setting bible written this way is [Bellweather Basin](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/settings/bellweather-basin/primer.md), with its notes in [basin-bible-notes.md](../../settings/bellweather-basin/proposals/basin-bible-notes.md).

## The method: putting a setting onto an engine it wasn't made for

Abstracted from the Main Street sprint (28 November 2026). The job is odd: take a setting, fit it onto another game's rules without changing them, and still deliver a different experience.

1. **Fix the invariants first.** Write down what cannot change: the rules, the numbers, how a game ends. Everything else is available.
2. **Bend the concept, not the engine.** Extend and trim the setting until it has what the engine needs: sides, pieces, something to contest. Record what it gained and what it gave up.
3. **Add the engine's native subject only as a last resort.** If the engine is about fighting, the setting gains fighting only when no other reading works.
4. **Work backwards from the ending.** Take the fixed end condition as given and ask what it has to mean for the game before it to be worth playing.
5. **Find the one idea that carries the rest.** Reinterpret the engine's central verb once, well, and let the other rules follow from it.
6. **Rewire every rule and drop none.** Give each rule family a reading. The rules that land suspiciously well tell you the central idea is right.
7. **Reach for presentation before anything else.** What a state does is fixed. What it is called, how it is drawn and where the piece is shown are free.
8. **Decide who the sides are late, and question the obvious answer.** The setting's antagonist need not be a team. It can be where the pieces end up.
9. **Make the setting the consequence of play.** If the story happens beside the game and not because of it, the setting is doing no work.
10. **Test for a different experience.** Narrate one round with real dice in the new terms. If it reads as the old game with the nouns swapped, go back to steps 4 and 5.
11. **Prove it with zero changes.** Rename an existing roster and item list without touching a number, and play it.
12. **List the strains honestly.** Say where a reading only works by squinting.
13. **Leave sibling games alone.** Two games can share a setting without sharing mechanics, and neither edits the other.

## What already exists

The idea extends two patterns the projects already use, rather than adding a new architecture.

- **This repository** gives every term, relationship and mechanic a stable ID (`t.suppressed`, `r.view_cover`, `m.supply_check`) and names equipment neutrally by number (*Reference Automatic Firearm 1*). [`engines/skirmish/rules/neutral/future/benchmark-design.rst`](../../engines/skirmish/rules/neutral/future/benchmark-design.rst) already separates terms, mechanics and benchmark profiles. A world skin would be one more layer that binds names and meanings to those IDs.
- **ml_card_game** already has a projection table: [`engines/card/ENGINE-TERMS.md`](../../engines/card/ENGINE-TERMS.md) maps each engine reference to its TOWS names (its column for the walled setting in impaired/ is kept there), with the rule that language is free and meaning is fixed. Each game column there is a world projected onto the card engine.

One correction to the brainstorm this note started from. Equipment here is **not** defined as deltas from a baseline. Each item carries a full profile (ranges, hit modifiers, strength, penetration, damage, supply target, properties). The catalogue keys do read like deltas, for example `long_reduced_supply_burst`, so a derived "baseline plus differences" view is possible. See open question 3.

## 1. The setting library

### Two layers

**World core.** One per world, written once, shared by every engine. It is a short index into the world's canon book, not a second canon. For TOWS the Lore Guide stays authoritative and the core links to it. A core answers:

| Question | What the core records |
|---|---|
| Sides | Who acts, who is acted on, who is neutral. Whether the sides are symmetric. |
| Places | The handful of locations any projection would use. |
| Harm ceiling | The worst thing that can happen to a person, and what never happens. |
| Winning | What each side is trying to make true, in the fiction. |
| Space | What distance means: physical, social, procedural. |
| Visibility | What being seen means, and who the watchers are. |
| Contact | What it means to be face to face, and why that is hard to leave. |
| Attrition | What wears down, and what "down" looks like within the harm ceiling. |
| Overreach | What happens when a side leans on the same move too often. |
| Persistence | What carries from one game to the next. |

**Engine projection.** One per world and engine, kept beside the engine. A table keyed by engine reference with four columns: the engine reference, the world's word for it, what it means in this world, and a verdict (*fits*, *strains* or *unused*). The verdict column is where the real design work shows. A world may leave a mechanic unused and may choose different victory conditions. If a world needs a rule to behave differently, that is a variant with its own ID, which matches how this repository already labels original variants.

The TOWS column of [`ENGINE-TERMS.md`](../../engines/card/ENGINE-TERMS.md) is, in effect, the first projection already written. Nothing needs to move now. If the library is adopted, those columns can be lifted into per-world projection files later.

### What to keep from the brainstorm, and what not to

- **Keep** the core/projection split and the axes. They are the right shape.
- **Project terms and profile families, not items.** The brainstorm translated individual weapons one by one. There are dozens of numbered items. The unit worth projecting is the term (`t.suppressed`), the mechanic and the property that items share (variable hits, area markers, supply targets). Item names then fall out of the family.
- **Victory is the omission that matters most.** Renaming wounds doesn't stop a game being about removing the other side if the win condition is still the last side standing. A non-combat skin has to win through objectives, routines and standing, which the engine already supports through encounters, objective containers and the patrol procedure.
- **Don't oversell the ML benefit.** For a learning agent a skin is only labels. Policies change only if rules or scoring change. Where a skin does matter is for people and language models, which ties straight into the research plan (see below).
- **Ars Magica is someone else's IP.** It can be a private mapping exercise to test the axes, never a published skin. *Sentence First* is the project's own and is fine.

### Why this helps the research

[`clean-skin-plan.md`](../../engines/skirmish/rules/neutral/reference-library/clean-skin-plan.md) already proposes a paired label-swap test: same rosters, visible labels swapped, compare a model's legality errors. A world skin is a stronger version of the same test. The mechanics stay identical and the labels become meaningful and different. Does a model judge legality as well when `t.suppressed` is called "put on the spot" as when it is called "suppressed"? The library makes that test cheap to repeat across worlds.

## 2. The skirmish primitives without combat

Strip the weapons away and the engine is about reach, sightlines, contact, being pinned, wearing down, overuse, contagion and routines. Each row below uses this repository's actual term.

| Engine term | What it does | Non-combat reading | Verdict |
|---|---|---|---|
| Range band `t.range_band` | Short and long reach with accuracy modifiers | The channel: in person, by phone, over the air. Closer is surer. | Fits |
| Elevation | Height changes sightlines and reach | Amplification. A notice in a shop window or a broadcast is "higher" than a word at a counter. | Fits |
| Cover grade, view cover `r.view_cover` | Assessed from one observer to one target; the reverse needs its own check | Witnesses and privacy. Being directional is the gift: you can be seen without seeing who is watching. | Fits well |
| Engagement `t.contact` | Base contact locks two units together | A conversation you can't walk out of. While you're in it, nobody else can reach you and you can't reach anyone else. | Fits |
| Suppressed `t.suppressed` | Limits actions; ends when the unit stands or an enemy makes contact | Put on the spot. It ends when you speak up for yourself or someone comes over and talks to you. | Fits well |
| Wound reserve, injury die | Reserve absorbs damage; at zero an injury die gives minor, severe or removal | Room to say no. When the excuses run out, the die decides between a small yes, a real commitment, or being spoken for. | Fits, with care |
| Incapacitated, recovery attempt | Down but on the board; end-of-round recovery with one helper | Said yes but can be talked back out of it, and a friend nearby helps. | Fits well |
| Lasting injury, injury absence | Campaign consequences; a unit misses games | Standing commitments that carry over, like the Saturday shift you can't get out of. | Fits |
| Supply check, supply cache | Profiles can run dry; a cache nearby helps | Overreach. The same favor asked too often stops working. A cache is someone who vouches for you. | Fits |
| Panic, panic neighbours `r.panic_neighbours` | Each nearby friendly observer tests when an ally falls | Social contagion. When someone near you gives in, you feel it. This beats a whole-side bottle test because it is local and individual, as the engine already is. | Fits well |
| Patrol, alarm state, guard alert | Defenders follow patrol rules until a detection flips the battle to ordinary activations | Routines. Neutral people walk their day until something makes them notice. This is the *Shogun* engine, and it is already in the corpus. | Fits well |
| Objective container | A board object that sides contest or carry | The errand, the tape, the promise to deliver. | Fits |
| Standing score `t.standing_score` | A side statistic that sets support and access | Reputation. Already non-violent. | Fits |
| Strength vs resistance, protection | Whether a hit wounds, then whether it is prevented | Pressure against a boundary. | Strains a little: needs a clear sense of what "protection" is per world |

Where the engine fights a social reading:

- **Removal is too clean.** Social harm is usually partial. A skin should lean on severe results and lasting effects, and make removal rare.
- **The engine is symmetric by default.** Most of these worlds are not. The asymmetric scenario forms (patrol and defender, moderated play) are the ones to build on.
- **Shooting is the default verb.** A social skin needs as many good verbs that aren't "reduce their reserve": intercept, escort, block a sightline, deliver, wait.
- **Charges read as aggression.** Moving into contact can stay, but its name and framing should be about catching someone, not attacking them.

## 3. A TOWS skin, with *Shogun* as the touchstone

**What we take from *Shogun*:** a small place full of people on their own routines, where you win by who ends up in whose orbit, not by who is left standing, and where you can't command the neutrals, only choose where you are when they pass. **What we don't take:** its setting, names, map or rules. It is a touchstone for feel, not a source.

**Sides.** The crew (two or three of the six friends) against the station (one desk's errands and its community agents). Asymmetric, which suits the patrol form.

**Board.** One Basin town's main street, small: the diner, the TV shop, the co-op, the bus stop, the laundromat, a back lot. Interiors give cover; the shop window and anything carrying the broadcast give elevation.

**Neutrals.** Townspeople walk set routes under the patrol procedure. Neither side controls them. Their routes make timing the central decision: be at the bus stop when she gets off, or be too late.

**The station's game.** It never hurts anyone. It creates expectations: put a listing in the window (elevation and an area marker that pins everyone in view), send an agent to ask (contact), make sure someone was seen agreeing (sightlines). A townsperson pushed past their room to say no flips to the station's side and keeps walking their route as its agent. That is the World climb in miniature: more of the town becoming like the woman at the TV shop. Panic neighbours carry the spread.

**The crew's game.** Reach people first, keep hard conversations private, stand between a neighbour and the window, help someone back out of a yes at round end, and do the station's errands themselves (objective containers). That last one follows the crew-win canon: the crew appease the station by doing its work, so it stops doing its own. Agents are neighbours, not enemies, so the crew should have no cheap way to remove them.

**Tone.** The harm ceiling is the choice never offered, not injury. Heavy beats stay rare. The pressure should feel mundane, like being caught in the co-op aisle by someone asking about Saturday, and spread across the whole town rather than one person.

**Same world, two engines.** The card game and this skin would share one world core and differ only in projection. That is the payoff of the library: a broadcast-scheduling duel and a walk-around game of social interception in the same Basin, from one lore source.

## Open questions

1. **Scope.** Is the skirmish engine meant to host published skins, or stay a private research corpus? Skins would be original variants and publishable; the corpus links to a source PDF and stays private.
2. **Home.** Where do world cores live: in each world's own repository, in this one, or in a small shared one?
3. **Equipment deltas.** Should a baseline-plus-differences view be derived from the full profiles for skins to name, or should profiles be refactored into deltas? Deriving keeps the reviewed tables untouched and is the safer start.
4. **TOWS win conditions.** What does each side need to make true in one town in one evening? Does a skirmish result feed the card game's World track, or stand alone?
5. **Routines.** Deterministic routes (good for replay and ML, closest to *Shogun*) or drawn each round (less solvable)?
6. **First experiment.** Run the label-swap test with the TOWS projection against the neutral labels.

**Suggested first step.** Write one projection only: TOWS onto the fifteen or so terms in section 2, then play one patrol encounter on paper. It is cheap and shows quickly whether the *strains* column stays short.
