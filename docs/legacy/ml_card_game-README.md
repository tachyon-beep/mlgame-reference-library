# Reference card game for machine-learning research

The project designs original asymmetric card games that people can download, print and enjoy, and researchers can train agents to play. The first reference edition targets the full Null Signal Games Netrunner Comprehensive Rules v26.03 in neutral English and TLA+. The [execution plan](../../engines/card/spec/formal/EXECUTION-PLAN.md) defines the evidence needed to claim that the two specifications represent those rules. An older Netrunner project backup has surfaced since the Nyx server loss. The [recovery assessment](../../engines/card/spec/coverage/RECOVERY-ASSESSMENT.md) identifies the verified subset and a fresh draw-model comparison. The clause review records the evidence currently available here. Original editions can develop alongside it. Over time, the project aims to show game designers how individual mechanics affect play and what problems to watch for. The [first edition scope](../../engines/card/EDITION-1-SCOPE.md) identifies the candidate mechanics for playtesting. The [charter](../../CHARTER.md), [clause coverage map](../../engines/card/spec/coverage/README.md) and [destination and victory rulings](../../engines/card/DESTINATIONS-AND-VICTORY.md) explain the project commitments and the source rulings under review. The [architecture proposal](../../engines/card/ARCHITECTURE.md) describes future implementation work.

Use the [neutral rulebook index](../../engines/card/spec/rules/README.md) to find a procedure during play. Start with the [setup chapter](../../engines/card/spec/rules/SETUP.md) to play the opening sequence. Its [formal checks](../../engines/card/spec/formal/setup/README.md) follow the same positions from deck admission through first-turn handoff. Continue with the [opening draw phase](../../engines/card/spec/rules/OPENING-DRAW.md) for the first paid window and mandatory draw. The [defender’s action phase](../../engines/card/spec/rules/DEFENDER-ACTIONS.md) follows the same board through the final paid window to Discard. [Ending the defender’s turn](../../engines/card/spec/rules/DEFENDER-DISCARD.md) and [Playing the attacker’s turn](../../engines/card/spec/rules/ATTACKER-TURN.md) complete the first turn cycle. The clean card-manipulation chapters cover [movement and drawing](../../engines/card/spec/rules/CARD-MOVEMENT-AND-DRAW.md), [installation](../../engines/card/spec/rules/INSTALLATION.md), and [play, search and swaps](../../engines/card/spec/rules/PLAY-SEARCH-AND-SWAP.md). For play at a destination, see [breaches and individual accesses](../../engines/card/spec/rules/BREACH-AND-ACCESS.md). See [ending the game](../../engines/card/spec/rules/VICTORY.md) for victory timing and [hosting](../../engines/card/spec/rules/HOSTING.md) for what can hold another object.

## Current rules and historical editions

| Game | Rules in force | Editable source |
|---|---|---|
| The One Who Stayed · r10 | [Master manual and print kits](../../games/tows-card/print-and-play/README.md) | [Rules and card tables](../../games/tows-card/playtest/rulebook.md) and [edition assembly](../../games/tows-card/edition/master-manual/README.md) |
| Night Over Wernford · r6 | [Illustrated rules and print kits](constructed-games/print-and-play/README.md) | [R6 manuscript](constructed-games/variants/night-over-wernford-playtest-2026-11-24.md) |
| Neutral Netrunner reference · v26.03 | [Procedure index](../../engines/card/spec/rules/README.md) | The chapters in that index, with evidence tracked under `spec/coverage` and `spec/formal` |

[Historical releases, design proofs and disposal notes](../../archive/README-ml_card_game.md) are filed by game. Use the publication links above for play.

## Constructed games and future formal work

The [constructed-games directory](../../games/tows-card/README.md) contains the playable Wernford and Bellweather editions, print kits, and playtest evidence. [Base Netrunner formal work](../../engines/card/spec/formal/README.md) continues under the neutral specification. The [constructed-games formal workstream](../../engines/card/constructed-formal/README.md) is reserved for future models of those games.

The charter also records *Night Over Wernford* (K3) as a candidate sibling game with its own mechanics. [Corpus and candidate themes](../../CHARTER.md#candidate-themes)

[*The One Who Stayed* development plan](../../games/tows-card/README.md) tracks the Bellweather ruleset from its first two-programme playtest through a standalone print edition.

This independent research project has no affiliation with Wizards of the Coast, Fantasy Flight Games or Null Signal Games. Source citations identify the rules under study. The project’s licences apply to contributions for which the contributors hold the relevant rights.

| Release component | Intended terms |
|---|---|
| Neutral rules, specification prose, coverage analysis, mechanics wiki, design and ML analysis, architecture prose and annotated games | CC BY 4.0 |
| Reference card data, neutral fixtures, replays, conformance cases and clause tables | CC0 1.0 |
| Rules code, referee, TLA+ specifications, check scripts, ML code and renderers | MIT |
| Theme packs and printable outputs | Each pack's own terms. *The One Who Stayed* is the original Bellweather reference game for ML training and evaluation (CC BY 4.0 from r3). *Night Over Wernford* is Ars Magica–derived and uses CC BY-SA 4.0. |

The project has no commercial activity and welcomes faithful mirrors. A modified copy must say it has been changed. Each release publishes an edition ID and file hashes so any copy can be checked. [Licensing details](../../LICENSING.md)
