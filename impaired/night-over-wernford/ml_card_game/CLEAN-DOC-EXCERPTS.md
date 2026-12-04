# Excerpts moved out of clean documents (S2)

Do not copy anything in this file out of impaired/.

When the ml_card_game import was laid out on the library grid (segment S2), the passages below were rewritten in documents outside impaired/ because they named the walled game. Each original line is kept here verbatim, with its path and line number as of library commit `d4eb78c`. The full pre-rewrite files remain in history (`git show d4eb78c:<path>`).

The ENGINE-TERMS column for this game is in [constructed-games/ENGINE-NAMES-wernford.md](constructed-games/ENGINE-NAMES-wernford.md). The four ml_card_game holding copies under docs/legacy/ (README, LICENSING, constructed-games README, .gitignore) were removed whole after merging; their text is in history at the same commit.

## AGENTS.md

Line 8:

````text
- **Keep share-alike material out of the neutral release.** *Night Over Wernford* is Ars Magica–derived and uses CC BY-SA 4.0. Its card names, text, fiction and art must not appear in `engines/card/spec/`, fixtures, conformance cases, baselines, replays, tutorials or ML examples. Refer to mechanics by neutral IDs.
````

Line 11:

````text
- **Describe evidence accurately.** Public documents must not claim specifications, proofs or tests that do not exist. Wernford has no TLA+ model yet.
````

## CHARTER.md

Line 26:

````text
The six candidates are **Ars Magica**, **Eclipse Phase**, **Mausritter**, **Alice in Wonderland**, **Cthulhu Mythos**, and **generic public-access television horror**. Eclipse Phase is the intended first pack. The Ars Magica presentation proposal is distinct from the lost, unfinished Ars Magica candidate rules. The reported *Night Over Wernford* (K3) draft describes a distinct game with its own mechanics. Treat it as a candidate sibling game in the corpus. Velma holds two historical PDFs, the 88-page K3 Guided Edition Draft 1 and the 67-page AMRunner Six-Pack Narrative Bible. The separate unfinished_game.md draft identifies itself as RC1.0. Both PDFs are older sources for a future rebuild. Their contents and the RC1.0 label confer no authority on the rebuilt rules. For the Cthulhu Mythos candidate, select and document individual source stories and create original art. Later authors’ additions and RPG-specific material require their own provenance.
````

## archive/README-ml_card_game.md

Line 3:

````text
The [current rules index](../README.md#current-rules-and-historical-editions) identifies the ruling source for each game. This archive holds superseded print editions and proofs. The private pre-reorganisation checkpoint is `54be5f0`.
````

Line 10:

````text
| [Wernford print editions](night-over-wernford/print-editions/) | The November 24 cut and R5 kits and manuals | **Retain the November 24 cut.** The R6 builder still uses the archived print masters and illustrated plates. R5 is kept for comparisons. |
````

## docs/reviews/hromada-1-fit.md

Line 3:

````text
subtitle: "Concept fit against Wernford r6 and The One Who Stayed r10"
````

Line 28:

````text
**At Summons**, leave the Investigator at his desk if the crew needs three other capabilities. He can commission the interview and sign its return even when the Driver leads the attempt. This preserves one of Wernford’s best decisions. In its recorded Custodian comparison, posting a power changed who led and made it economical to fail once on purpose, with the same final score. Write the mandate in his name. Leave space on the return for whoever actually took the testimony. His signature can make him answerable for a hearing he never attended.
````

Line 86:

````text
**Design sources.** [Wernford r6 quick reference](../../variants/wernford-quick-reference-2026-11-24.md) · [Wernford paired Custodian replay](../../variants/wernford-custodian-spike-result-2026-11-24.md) · [Bellweather rules](../../games/tows-card/playtest/rulebook.md) · [P06 route matrix](../../games/tows-card/playtest/programmes.md#p06--water-in-the-edit-suite) · [Crew and intervention profiles](../../games/tows-card/playtest/directory.md) · [Recorded r10 opening](../../games/tows-card/narrative-review-2026-11-25/14a-r10-ordinary-opening.md) · [Project theme-fit criteria](../../../THEME-RULES-ALIGNMENT.md).
````

## engines/card/constructed-formal/README.md

Line 3:

````text
Reserved for future formal work on Night Over Wernford and The One Who Stayed. Both are currently supported by rules manuscripts and tabletop playtest records. Neither has a TLA+ model in this workstream.
````

## games/hromada-1-card/engine-mapping.md

Line 10:

````text
This is the mechanics half of the [world bible](../../settings/hromada-1/world-bible.pdf). The setting half is [hromada-1-setting-bible.md](../../settings/hromada-1/setting-bible.md). It maps the setting onto the card engine as Night Over Wernford implemented it in November 2026. It is preliminary: it was written while Wernford was the engine's only playable implementation. The [concept-fit review](../../docs/reviews/hromada-1-fit.md) tests it against Wernford r6 and The One Who Stayed r10.
````

Line 14:

````text
The skin changes no rules. Every term below is a rename of the shared engine, shown alongside the Night Over Wernford term for reference. The crew side is the Inquiry and the World side is the Station.
````

Line 16:

````text
| Wernford term | Громада-1 term | What it means here |
````

Line 22:

````text
| Aftermath | Samokritika | Points entered into the minutes together |
````

Line 23:

````text
| Situation | Incident | A pilot or an absorbed case |
````

Line 24:

````text
| Situation track / dial | The official version | The account setting with each retelling |
````

Line 31:

````text
| Hold income | The official version stands | The Station earns while nobody challenges it |
````

## games/tows-card/README.md

Line 11:

````text
Opened 25 November 2026. **Status — iteration three reference set built and desk-checked. Independent two-player teaching and play observations are pending.** The destination is a standalone, printable, two-player Bellweather game at the level of the 24 November Wernford playtest edition.
````

Line 33:

````text
**Design record.** The World places the same two-Supply Plan in both runs. Its Day preparation adds a Hands 2 demand at either program. I chose a baseline Plan with a legal stage window at both because a Wiring-only intervention could never affect a stage at the studio. Internal mechanical references, in the dated manuscript, are *Preparations at the Ford* for the cart, *The Answer Already Sent* for the crew Reply, *Below the Drowned Scriptorium* and *A Season of Open Tables* for the featured panels. The weather desk, bus and clinic use the overnight state of *The Disputation at the Observatory*, *Bring the Winter Caravan Through* and *The Spring That Heals*. The six capabilities preserve Lockwork/Wiring, Stealth/Privacy, Influence/Voice, Force/Hands, Lore/Memory and Magic/Signal. The fixed late-Day deal is a guided exercise.
````

Line 41:

````text
The mechanical baseline is the [dated Wernford manuscript](../../variants/night-over-wernford-playtest-2026-11-24.md), including its card reference and worked examples. The [quick reference](../../variants/wernford-quick-reference-2026-11-24.md) and [print edition inventory](../../print-and-play/README.md) establish the teaching and production benchmark. The creative reference is the supplied *Consolidated Concept Bible*, especially pages 3–4 and 10–13. The repository also holds the [v2.1 bible](externalities/the-one-who-stayed-concept-bible-v2.1.pdf). Lore, sample nights and illustrations are candidate material. New rules cuts of Wernford can be reviewed explicitly against this dated baseline.
````

Line 45:

````text
Wernford-equivalent mechanics are pre-approved. The designer can write original Bellweather terms, examples, card concepts and rulings that preserve legal choices, timing, information, costs and consequences. Keep a working crosswalk beside the theme during development, identifying each baseline section or card profile and the behavior its Bellweather counterpart must preserve. Use one starting card pool with equivalent profiles, quantities and rewards as the control.
````

Line 99:

````text
Write Bellweather prose from scratch. Keep Wernford names and comparison material in internal design references. Use neutral IDs for any shared cases. Record source and license before putting an asset in a theme or print file. The project's original Stayed theme text and art use CC BY 4.0, and the release notes disclose AI assistance. Design analysis, neutral data and tooling follow their respective component terms. [Project licensing](../../LICENSING.md)
````

Line 101:

````text
The milestone is rules, component, teaching and print parity with an identifiable playtest edition. Track balance findings and unknowns in the edition notes. A scripted walkthrough establishes that a line resolves. Evidence about how often either seat wins or what new players understand comes from recorded play. Wernford has no TLA+ model. Formal verification is a separate future decision.
````

## games/tows-card/edition/coverage.md

Line 3:

````text
Scope is the complete ordinary Bellweather rules procedure, including the 13 rules chapters and the timing and edge cases in the [24 November reference](../../../variants/night-over-wernford-playtest-2026-11-24.md). The comparison follows procedures and preserves Bellweather's printed values, role names and local card effects. The evidence consists of a document trace and a desk check of the recorded final Night. It includes arranged rulings and scoring positions where the ordinary deal did not reach an edge.
````

## games/tows-card/edition/illustrated-design-review.md

Line 3:

````text
The design benchmark was the [A4 comprehensive illustrated edition of Night Over Wernford](../../../../archive/night-over-wernford/print-editions/2026-11-24/Night-Over-Wernford-Comprehensive-Rules-2026-11-24-A4.pdf). The intended readers are two players learning a first Night and two players trying to settle a particular timing or route question mid-game.
````

Line 5:

````text
| Reading task | What works in Wernford | What changed for Bellweather |
````

Line 15:

````text
Edit the [manual builder](build_kit.py), [print typography](illustrated-rules.tex) or [program table renderer](illustrated-rules.lua). The program text and routes come from the existing card reference generator. The four Bellweather illustrations and their original JPEG hashes are listed in the [asset register](assets.md). The benchmark artwork belongs to Wernford’s separate theme pack.
````

## games/tows-card/print-and-play/README.md

Line 48:

````text
The [coverage record](../edition/coverage.md) maps the rules to the dated Wernford benchmark. The [asset register](../edition/assets.md) identifies the four Bellweather illustrations. The recorded ordinary match ends in a 10–10 draw. Independent two-player teaching and physical print testing are pending.
````

## Addendum (S2 verifier fixes D1 and capability names)

Line numbers as of library commit `9901713`.

### docs/reviews/hromada-1-fit.md

Line 28:

````text
**At Summons**, leave the Investigator at his desk if the crew needs three other capabilities. He can commission the interview and sign its return even when the Driver leads the attempt. This preserves one of the baseline game’s best decisions. In its recorded Custodian comparison, posting a power changed who led and made it economical to fail once on purpose, with the same final score. Write the mandate in his name. Leave space on the return for whoever actually took the testimony. His signature can make him answerable for a hearing he never attended.
````

### games/tows-card/README.md

Line 33:

````text
**Design record.** The World places the same two-Supply Plan in both runs. Its Day preparation adds a Hands 2 demand at either program. I chose a baseline Plan with a legal stage window at both because a Wiring-only intervention could never affect a stage at the studio. Its internal mechanical references to the dated baseline are kept in impaired/. The six capabilities preserve Lockwork/Wiring, Stealth/Privacy, Influence/Voice, Force/Hands, Lore/Memory and Magic/Signal. The fixed late-Day deal is a guided exercise.
````

## S4: docs imported from necro fpult3

When necro's fpult3 docs were imported (segment S4), the lines below named the walled setting and were rewritten to "the walled setting in impaired/" (or, in a table, an equivalent cell). Each original line is kept here verbatim, with its path and line number as of library commit `090ad91` (the S4 merge). The full files remain in history (`git show 090ad91:<path>`).

### docs/adr/ADR-0001-rules-lore-and-games.md

Line 10:

````text
The product line is a grid. One axis is engines: dry reference rule books with no setting in them (the Netrunner-derived card engine, the Skirmish book, and later anything from match-3 to grand strategy). The other axis is settings: books that describe a world and contain no rules (Bellweather Basin, Night Over Wernford, Alice). Each crossing of an engine and a setting is a game someone can download and play.
````

### docs/wiki/setting-library-concept.md

Line 11:

````text
Two independent axes. One is the dry mechanical reference games, such as *ML Reference Library · Reference Game Series · Skirmish*. The other is settings only: Night Over Wernford, TOWS, Alice and so on. Each intersection is a specific game someone can download and play. A setting bible carries no rules, an engine book carries no setting, and each intersection has one chapter that joins them. The first setting bible written this way is [Bellweather Basin](basin-bible.md), with its notes in [basin-bible-notes.md](basin-bible-notes.md).
````

Line 36:

````text
- **ml_card_game** already has a projection table: `constructed-games/ENGINE-TERMS.md` maps each engine reference to its Wernford and TOWS names, with the rule that language is free and meaning is fixed. Each game column there is a world projected onto the card engine.
````

### settings/bellweather-basin/proposals/basin-bible-notes.md

Line 9:

````text
John's model: two independent axes. One is the dry mechanical reference games (for example *ML Reference Library · Reference Game Series · Skirmish*). The other is settings only (Night Over Wernford, TOWS, Alice and so on). Each intersection is a specific game someone can download and play.
````

Line 14:

````text
| **Wernford** | *Night Over Wernford* (exists) | |

## Addendum (S3, rc2 branch only)

Rewritten on the `rc2` branch after the merge of `seg-S2-verified` (rewrite W12). Line number as of library commit `dfa98e9` on `rc2`.

### games/tows-card/rc2/CHANGES.md

Line 114:

````text
John's decision (28 Nov): the product line is a grid. One axis is engine-only reference rules with no setting; the other is setting-only bibles (The One Who Stayed, Night Over Wernford, Alice). Each crossing is a game someone can download. So the Lore Guide becomes a setting bible that names no game, plus a chapter that belongs to the card game. The Lore Guide stays canon until the split lands. This entry is the map; no text has moved yet.
````
