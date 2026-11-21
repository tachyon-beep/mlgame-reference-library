# Rules corpus checkpoint · 21 November 2026

Work paused at the user's request. All three rules agents stopped at verified checkpoints. The completed corpus and its independent review are in this directory.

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
