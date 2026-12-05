# Card engine

Working name until the engine gets its real name. This folder holds the rules of the card engine only, with no setting text:

- [`spec/`](spec/): the neutral reference for the full Null Signal Games *Netrunner Comprehensive Rules* v26.03, in plain English ([`spec/rules/`](spec/rules/README.md)) and TLA+ ([`spec/formal/`](spec/formal/README.md)), with the clause coverage map ([`spec/coverage/`](spec/coverage/README.md)).
- [`rules/`](rules/README.md): the neutral rules of the shared card engine the constructed games use ([`card-engine-rules.md`](rules/card-engine-rules.md), the Docket rules, serial 0002 (open), version 0002.20261205T1900Z; typeset as [`docket-0002-20261205T1900Z.pdf`](rules/docket-0002-20261205T1900Z.pdf)), and [`FLOW-BACK.md`](rules/FLOW-BACK.md), the changes older games owe. They are the parent authority for the engine's mechanics. Imported with its history from ml_card_game branch `claude/project-thread-it9evi` (PR 38, `constructed-games/engine-rules/`) in segment S7.
- [`ENGINE-TERMS.md`](ENGINE-TERMS.md): the shared engine references (`QUEUE`, `CHALLENGE`, `HOLD` and so on) that the constructed games on this engine use, with the rule each one means.
- [`EDITION-1-SCOPE.md`](EDITION-1-SCOPE.md), [`DESTINATIONS-AND-VICTORY.md`](DESTINATIONS-AND-VICTORY.md), [`ARCHITECTURE.md`](ARCHITECTURE.md) and [`variants/deferred-ml-scope.md`](variants/deferred-ml-scope.md): the first-edition scope, the v26.03 destination and victory rulings, the repository architecture proposal and the deferred ML scope.
- [`constructed-formal/`](constructed-formal/README.md): the draft Docket research contract and its first bounded models.

Games on this engine live under `games/` (for example [`games/tows-card/`](../../games/tows-card/README.md)). The shared engine the games use (Docket) now has neutral rules text of its own, draft 1, in [`rules/`](rules/README.md); its README says how those rules relate to each game's book. `ENGINE-TERMS.md` keeps the engine references.

## Paths and commands

Imported from the ml_card_game repository with full history (segment S2). **Paths written in `spec/` documents (`spec/formal/...`, `python spec/formal/check_proof_map.py`) are relative to this folder, `engines/card/`. Run commands from here.** Those records are left as written.

```
cd engines/card
./test.sh                                   # what tools/test-all runs
python3 -I spec/formal/check_proof_map.py   # clause proof map (1420 clauses)
```

## About the reference

The project designs original asymmetric card games that people can download, print and enjoy, and researchers can train agents to play. The first reference edition targets the full Null Signal Games Netrunner Comprehensive Rules v26.03 in neutral English and TLA+. The [execution plan](spec/formal/EXECUTION-PLAN.md) defines the evidence needed to claim that the two specifications represent those rules. An older Netrunner project backup has surfaced since the Nyx server loss. The [recovery assessment](spec/coverage/RECOVERY-ASSESSMENT.md) identifies the verified subset and a fresh draw-model comparison. The clause review records the evidence currently available here. Original editions can develop alongside it. Over time, the project aims to show game designers how individual mechanics affect play and what problems to watch for. The [first edition scope](EDITION-1-SCOPE.md) identifies the candidate mechanics for playtesting. The [charter](../../CHARTER.md), [clause coverage map](spec/coverage/README.md) and [destination and victory rulings](DESTINATIONS-AND-VICTORY.md) explain the project commitments and the source rulings under review. The [architecture proposal](ARCHITECTURE.md) describes future implementation work.

Use the [neutral rulebook index](spec/rules/README.md) to find a procedure during play. Start with the [setup chapter](spec/rules/SETUP.md) to play the opening sequence. Its [formal checks](spec/formal/setup/README.md) follow the same positions from deck admission through first-turn handoff. Continue with the [opening draw phase](spec/rules/OPENING-DRAW.md) for the first paid window and mandatory draw. The [defender’s action phase](spec/rules/DEFENDER-ACTIONS.md) follows the same board through the final paid window to Discard. [Ending the defender’s turn](spec/rules/DEFENDER-DISCARD.md) and [Playing the attacker’s turn](spec/rules/ATTACKER-TURN.md) complete the first turn cycle. The clean card-manipulation chapters cover [movement and drawing](spec/rules/CARD-MOVEMENT-AND-DRAW.md), [installation](spec/rules/INSTALLATION.md), and [play, search and swaps](spec/rules/PLAY-SEARCH-AND-SWAP.md). For play at a destination, see [breaches and individual accesses](spec/rules/BREACH-AND-ACCESS.md). See [ending the game](spec/rules/VICTORY.md) for victory timing and [hosting](spec/rules/HOSTING.md) for what can hold another object.

Licence: rules and specification prose CC BY 4.0, reference data CC0 1.0, code and TLA+ MIT (see [LICENSING.md](../../LICENSING.md)). `library.yaml` records this folder's terms.
