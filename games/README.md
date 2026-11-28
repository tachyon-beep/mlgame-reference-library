# games

One folder per game: `games/<game>/`. A game is one setting played on one engine. It holds what is specific to that combination: edition sources, card lists, playtests, print kits and table software.

Each game folder has a `library.yaml` with `kind: game`. Its `engine:` and `setting:` fields name existing folders under `engines/` and `settings/` (schema: [tools/library_schema.md](../tools/library_schema.md)). Only a game with `status: paused` may leave either field `null`.

A game tests from its own folder, through an executable `test.sh` there if it has tests.

To add a game, add its folder and manifest. Nothing else changes. A game needs no change to its engine or setting. If it does, make that change upstream, in the engine or setting.

Planned: `tows-card/`, `tows-skirmish/` and `sentence-first-card/` (paused).
