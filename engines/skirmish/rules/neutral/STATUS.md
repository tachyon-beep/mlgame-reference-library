# Rules corpus checkpoint · 21 November 2026

## Migration and independent review complete

The [reviewed Markdown rulebook](rulebook/README.md) now rebuilds from the corpus. The [integration report](review-data/rulebook-chapter-review.md) records the source review and regeneration comparison.

The [chapter ledgers](review-data/chapters/README.md) account for all 490 physical PDF pages in 8,102 source dispositions. All eleven parts have signed off, and every executable mechanic has a chapter mapping. The corpus has 149 terms, 63 relationships and 2,388 executable mechanics. The validator reports 2,044 unqualified mechanical passes and 344 qualifications for source ambiguities. Every record passed its neutral-wording check. All 11,478 executable fixtures passed, including the checks covering 217 tactical-card entries.

Three fresh reviewers drew 54 source locations independently after chapter signoff. They checked 19 full pages and 35 individual paragraphs. One paragraph draw fell on a page containing only a profile table, so the reviewer inspected all 40 profiles there. The reviewers recorded their seeds, source locations, rule IDs, test inputs and results in the [spot-check reports](review-data/spot-checks/README.md).

The samples reopened Parts III and IX. Page 225 now covers free issue from inventory at recruitment and returning old personal equipment when buying replacements. Page 446 now enforces a maximum for historical chosen crews. Page 461 now directs the caller to restore full health on treatment results 2–5. Both chapters received renewed independent signoff. The reviewers repeated their original checks and the combined report verifier passed.

As a supplementary wording check, a comparison of 91,816 distinct normalized eight-token sequences from the three neutral collections against all 490 extracted source pages found zero exact matches. The provenance and source lookup files retain bibliographic labels for verification.

## Earlier registry checkpoint at f114396

All 2,208 English mechanics have a callable procedure and both requested audit results. The full executable check passed 10,712 cases and checked all 217 tactical-card rows. The worked battle ended after two rounds with side A winning 10–0. The inventory covers all 490 pages, with 86 active ranges, five historical ranges and three reference ranges.

Of the mechanical reviews, 1,884 pass and 324 record qualifications. All 2,208 terminology reviews pass. The [integration review](review-data/integration-source-review.json) records the source comparisons, corrections, retests and collection hashes. It supplements the [whole-book review](review-data/whole-book-review.json), which samples all eight active parts. The [ledger](coverage.csv) preserves the historical and optional scope decisions.

The executable coverage command with the pending filter returned an empty list at verification. The platform workstream owns the gym and terrain implementation as recorded in the [sprint report](../../sprint.rst).

## Earlier halt checkpoint

At the user's requested halt, all three rules agents had stopped at verified checkpoints. The historical figures below record that handoff.

| Measure | Verified at halt |
| --- | ---: |
| Source pages inventoried | 490 |
| Active ranges with initial extraction complete | 86 |
| Historical / reference ranges | 5 / 3 |
| Neutral terms / relationships | 149 / 63 |
| English mechanic records with both reviews | 2,208 |
| Mechanical passes / qualified for source ambiguity | 1,892 / 316 |
| Executable procedures / English records awaiting a procedure | 1,818 / 390 |
| Passing executable cases / tactical card rows checked | 8,013 / 217 |

The final verification ran the corpus validator, the executable case suite and the battle replay. Side A won the replay 10–0 after two rounds. The [whole-book review](review-data/whole-book-review.json) preserves the sampled source comparisons, terminology checks, integration failures and retests. The [source ledger](coverage.csv) records the edition, scope and disposition by range, with bibliographic details in the [corpus guide](README.rst).

The last integrated procedures cover standalone event formats, multiplayer priority and group activation, dice, measurement, holdings and market purchases. Campaign scenario selectors now return IDs accepted by the encounter lookup. The review preserves unresolved source cases such as an extended companion rally radius and market ammunition with no matching host profile row.

## Where work stopped

- **Combat.** The agent identified 25 unregistered candidates covering targeting, attack sequences, contact and area effects. Implementation had not begun.
- **Terrain.** Source and registry inspection started for pages 17–42. Doors, containers, control panels, connectors and environmental hazards still require procedures, including scenario overrides on pages 328 and 336.
- **Rosters.** The agent identified 81 unregistered procedures with primary pages 96–136. Founding, conversion, ritual and patrol extensions remain open.

Those work areas are subsets of the 390 outstanding mechanics. From the repository root, run `python3 -m rules.neutral.executable coverage` for the full per-ID ledger. The [executable guide](executable/README.rst) gives the verification commands and runnable examples.

## Resumed work and ownership

Both workstreams resumed after this checkpoint. The platform agent confirmed the ownership split in the [sprint report](../../sprint.rst). To avoid duplicate implementation, the platform workstream has the terrain, measurement, door, connector, panel and container tranche. It also maintains the live demo, experiments, bundles, top-level documentation and sprint report.

The rules chat is implementing combat, roster, skill and equipment mechanics in separate modules and fixture files under `rules/neutral/executable/`. The combat, roster and skill agents each own their respective modules. The rules lead owns equipment and integrates these modules into the runner. Integrate registry changes additively and scope staging to each workstream's files. Run the executable coverage command before claiming additional rule IDs.


### Verified since resuming

The combat procedures now accept measured sight, cover, distance and die results, then resolve hits, protection, wounds and injuries. Roster procedures cover founding and campaign exceptions on pages 96–136, with separate rules for crew selection and campaign settlement. Every canonical skill ID has a callable procedure. Equipment work includes the device tables, consumables, protective gear, support markers, market goods and their restrictions on use.

The [four-family CLI audit](review-data/resumed-family-checks.json) records 29 linked probes with original PDF page checks. All passed after correcting two skill interactions. One distinguishes an existing condition from suppression caused by an interrupting shot. The other uses an unmodified contact die for an equipment restriction even if modifiers cause the attack to miss.

At the four-family integration checkpoint the shared runner contained 2,151 of 2,208 English mechanics. The remaining 57 involved terrain, terrain interaction, hazards, battlefield layout or deployment. The current per-ID implementation ledger is available from the executable coverage command.

An independent equipment review passed 223 cases across 78 procedures in eight modules. The audit records five corrected outcomes, including ammunition use after a declared shot misses at long range and the expiry of a scenario-granted deployment skill. Across the shared runner, 9,555 cases passed at this checkpoint. The language review found no matches for the reviewed source-name patterns in the new module and fixture pairs or for eight consecutive source tokens in the canonical prose on its cited pages. These checks cover specific forms of textual overlap.

### Combat and campaign integration review

The rules pass on 21 November added seven linked CLI checks to the [four-family audit](review-data/resumed-family-checks.json). They trace per-item supply during contact, depletion of a carried item independent of its deployed token, finishing-action geometry, and a campaign-specific skill granted to an eligible line member. All seven passed, as did a fresh run of the original 29 checks.

Roster founding now uses the selected list’s recruit and equipment prices against one budget. Named contract exceptions, temporary commander absence and conversion equipment restrictions have additional fixtures. Roster skill groups and purchased slots resolve against the same catalogue. The succession texts on pages 150, 176 and 210 call for comparing advancement counts without specifying which direction wins. The executable now asks for that ruling when it affects the result.

The shared runner passed 9,653 cases across 2,152 procedures at this checkpoint. All 2,208 written entries have mechanical and terminology audit records. The mechanical audit retains 320 qualifications. The full per-ID ledger can be queried with the executable coverage command.
