# games

One folder per game: `games/<game>/`. A game is one setting played on one engine. It holds what is specific to that combination: edition sources, card lists, playtests, print kits and table software.

Each game folder has a `library.yaml` with `kind: game`. Its `engine:` and `setting:` fields name existing folders under `engines/` and `settings/` (schema: [tools/library_schema.md](../tools/library_schema.md)). Only a game with `status: paused` may leave either field `null`.

A game tests from its own folder, through an executable `test.sh` there if it has tests.

To add a game, add its folder and manifest. Nothing else changes. A game needs no change to its engine or setting. If it does, make that change upstream, in the engine or setting.

Present:

- `tows-card/`: *The One Who Stayed* (setting `bellweather-basin`) on the card engine. Edition sources, playtest, cards, web table and print kits. Imported from ml_card_game with its history; the folder moved as one unit, so its internal paths are unchanged. Tests: `./test.sh` (web table and census).
- `hromada-1-card/`: Громада-1 (setting `hromada-1`) on the card engine. Paused: a preliminary engine mapping only.
- `sentence-first-card/`: Sentence First (Alice, setting `sentence-first`) on the card engine. Paused: on `main` only its manifest; the drafts are on the `card/alice-sentence-first` branch.
- [tows-skirmish/](tows-skirmish/main-street-mockup.md): *Main Street*, the Bellweather Basin setting on the skirmish engine. A design mock-up (third pass): a naming, meaning and presentation layer that changes no engine rule. Imported from necro's fpult3 branch with its history. No tests.

## Current rules

Start with a print kit to play; use its source manuscript to settle a ruling. Build instructions are in each release directory.

| Game | Rules in force | Editable source |
|---|---|---|
| The One Who Stayed | [Master manual and print kits](tows-card/print-and-play/README.md) | [Rules and card tables](tows-card/playtest/rulebook.md) and [edition assembly](tows-card/edition/master-manual/README.md); [development index](tows-card/README.md) and [ordinary agent match](tows-card/edition/ordinary-agent-deal.md) |
| Neutral Netrunner reference · v26.03 | [Procedure index](../engines/card/spec/rules/README.md) | The chapters in that index, with evidence tracked under `engines/card/spec/coverage` and `engines/card/spec/formal` |

The games on the card engine share its [engine terms](../engines/card/ENGINE-TERMS.md). [Historical releases, design proofs and disposal notes](../archive/README-ml_card_game.md) are filed by game. Use the publication links above for play. A walled sibling game on the same engine is kept under `impaired/` (see [LICENSING.md](../LICENSING.md)).
