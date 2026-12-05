# games

One folder per game: `games/<game>/`. A game is one setting played on one engine. It holds what is specific to that combination: edition sources, card lists, playtests, print kits and table software.

Each game folder has a `library.yaml` with `kind: game`. Its `engine:` and `setting:` fields name existing folders under `engines/` and `settings/` (schema: [tools/library_schema.md](../tools/library_schema.md)). Only a game with `status: paused` may leave either field `null`.

A game tests from its own folder, through an executable `test.sh` there if it has tests.

To add a game, add its folder and manifest. Nothing else changes. A game needs no change to its engine or setting. If it does, make that change upstream, in the engine or setting.

Present:

- `tows-card/`: *The One Who Stayed* (setting `bellweather-basin`) on the card engine. Rules, book sources, print kits, web table and studies; product serial 0002 (open), version 0002.20261205T0830Z, on Docket 0002.20261205T0830Z and lore 0002.20261205T0126Z. Imported from ml_card_game with its history. Tests: `./test.sh` (web table and census).
- `hromada-1-card/`: Громада-1 (setting `hromada-1`) on the card engine. Paused: a preliminary engine mapping only.
- [sentence-first-card/](sentence-first-card/README.md): *Sentence First* (Alice, setting `sentence-first`) on the Docket card engine. Playtest manuals and cards, the two-seat web table, Docket consumer checks and studies. Imported from the sentence-first repository with its full history; the folder holds that repository as one unit, so its internal paths are unchanged (its `.agents/skills` packs moved to `tools/agent-skills/`). The older Claude drafts on `alice-sentence-first` are superseded. Tests: `./test.sh`.
- [tows-skirmish/](tows-skirmish/main-street-mockup.md): *Main Street*, the Bellweather Basin setting on the skirmish engine. A design mock-up (third pass): a naming, meaning and presentation layer that changes no engine rule. Imported from necro's fpult3 branch with its history. No tests.

## Current rules

Each game has one current copy, here on `main`. Earlier versions are in git history; the game's register names the commit of every cut serial.

| Game | Rules in force | Editable source |
|---|---|---|
| The One Who Stayed | [Comprehensive Rulebook and print kits](tows-card/print-and-play/README.md), `tows-card-0002-20261205T0830Z-*`, product serial 0002 (open) on Docket 0002.20261205T0830Z and lore 0002.20261205T0126Z. Product serial 0001 is the 0001.20261128T1434Z typeset edition; both are recorded in the [register](tows-card/SERIALS.md) | [Rules and card tables](tows-card/playtest/rulebook.md), [book assembly](tows-card/edition/master-manual/README.md), [changes since 0001](tows-card/CHANGES.md) |
| Sentence First (serial 0002, version 0002.20261205T0830Z, Docket 0002.20261205T0830Z) | [Manual](sentence-first-card/print-and-play/sentence-first-card-0002-20261205T0830Z-manual.pdf) and [cards](sentence-first-card/print-and-play/sentence-first-card-0002-20261205T0830Z-cards.pdf) | [Manuscript](sentence-first-card/alice/manual/manual.md) and [web stock](sentence-first-card/webgame/data/stock-0001.20261202T1153Z.json) |
| Docket card engine 0002 | [docket-0002-20261205T0830Z.pdf](../engines/card/rules/docket-0002-20261205T0830Z.pdf) | [card-engine-rules.md](../engines/card/rules/card-engine-rules.md) |
| Neutral Netrunner reference · v26.03 | [Procedure index](../engines/card/spec/rules/README.md) | The chapters in that index, with evidence tracked under `engines/card/spec/coverage` and `engines/card/spec/formal` |

The games on the card engine share its [engine terms](../engines/card/ENGINE-TERMS.md). A walled sibling game on the same engine is kept under `impaired/` (see [LICENSING.md](../LICENSING.md)).
