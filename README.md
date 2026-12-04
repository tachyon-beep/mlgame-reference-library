# MLGame Reference Library

The **Machine Learning - Game Reference Library** (short title MLGame Reference Library) is one repository for the project's game engines, the settings played on them and the games made by combining the two. It is private (see [LICENSING.md](LICENSING.md)).

The project designs original asymmetric games that people can download, print and enjoy, and that researchers can train agents to play. Each reference edition is meant to answer every rules question its declared mechanics, card pool and setup can reach, so that an independent team can implement a referee, reproduce a match and explain a disputed decision. Over time, the project aims to show game designers how individual mechanics affect play and what problems to watch for. The [charter](CHARTER.md) sets out what an edition promises, what the project publishes and how it will recognise success. [AGENTS.md](AGENTS.md) gives the working rules for agents.

## What is here

| Folder | What it is |
|---|---|
| [engines/card/](engines/card/README.md) | Card engine: the neutral base-Netrunner v26.03 reference in English and TLA+, and the shared engine terms |
| [engines/skirmish/](engines/README.md) | Skirmish engine: the underhive policy arena, its rules, books and ML experiments |
| [settings/bellweather-basin/](settings/bellweather-basin/README.md) | Bellweather Basin, the setting of *The One Who Stayed* (its bible is on the rc2 branch; primer and proposals here) |
| [settings/hromada-1/](settings/hromada-1/setting-bible.md) | Громада-1: The Inquiry |
| `settings/sentence-first/` | Sentence First (Alice); no separate setting text yet (the game uses Carroll's 1865 text directly) |
| [games/tows-card/](games/tows-card/README.md) | *The One Who Stayed* on the card engine: editions, playtest, cards, web table and print kits |
| [games/hromada-1-card/](games/hromada-1-card/engine-mapping.md) | Громада-1 on the card engine, paused (preliminary mapping) |
| [games/sentence-first-card/](games/sentence-first-card/README.md) | *Sentence First* (Alice 0001) on the card engine: playtest manuals, cards, two-seat web table, studies. Imported from the sentence-first repository with its history |
| [games/tows-skirmish/](games/tows-skirmish/main-street-mockup.md) | *Main Street*: Bellweather Basin on the skirmish engine, a design mock-up |
| [releases/](releases/README.md) | The authoritative edition of each released engine and game: Docket 0001, TOWS product 0001, Alice 0001 |
| [docs/](docs/README.md) | ADRs, the design wiki and lessons learned, reviews, templates |
| [archive/](archive/README.md) | Superseded editions and proofs |
| `impaired/` | Walled-off, licence-encumbered material: read `impaired/README.md` and [LICENSING.md](LICENSING.md) first |

[games/README.md](games/README.md#current-rules) lists the rules in force for each game.

## The grid

The library is a product grid: **engines x settings = games**.

- An **engine** is a set of rules and the code that runs them, with no setting text. Example: the skirmish engine.
- A **setting** is a world: its bible, places, people and tone, with no rules. Example: Bellweather Basin.
- A **game** is one setting played on one engine. Example: TOWS on the card engine.

The library uses the word **setting**, not "theme". A theme suggests light colour coding over a fixed game. A setting reshapes how a game reads and plays, so it gets its own folder and its own licence.

Engines and settings change upstream only. A game takes what its engine and setting give it. When a game needs an engine change, that change is made in the engine and every game on that engine gets it.

## Layout

```
README.md  LICENSING.md  CHARTER.md  AGENTS.md
docs/
  adr/          architecture decision records
  wiki/         design wiki: the setting-onto-engine method, lessons learned
  reviews/      outside reviews and concept reviews
  templates/    document templates (illustrated rulebook)
engines/<engine>/      rules and engine code only
settings/<setting>/    setting bibles only
games/<game>/          one setting on one engine
impaired/<name>/       licence-encumbered material, walled off (read impaired/README.md first)
releases/              the authoritative edition of each released engine and game
archive/               superseded material kept for the record
tools/                 library tooling: manifest schema, wall check, test runner
.github/workflows/     CI
```

Every folder directly under `engines/`, `settings/`, `games/` and `impaired/` holds a `library.yaml` manifest that says what it is, which engine and setting it uses, its licence and whether it is ML-clean. The schema is in [tools/library_schema.md](tools/library_schema.md).

## Adding an engine, a setting or a game

Add one folder with a `library.yaml`. Nothing else in the library changes.

1. Pick a lowercase slug, for example `card`, `bellweather-basin` or `tows-card`.
2. Create `engines/<slug>/`, `settings/<slug>/` or `games/<slug>/`.
3. Write its `library.yaml`. A game names the engine slug and the setting slug it combines, and both folders must already exist.
4. If the folder has tests, add an executable `test.sh` to it. It runs from that folder.
5. Run `tools/test-all`.

A game whose setting carries share-alike or other encumbering terms goes under `impaired/`, not `games/`. Read [LICENSING.md](LICENSING.md) before adding a setting from anyone else's work.

## Tests

Each engine, game and impaired folder tests from its own folder, so their top-level modules never clash. From the repository root:

```
tools/test-all
```

This runs the wall check first, then every `engines/*/test.sh`, `games/*/test.sh` and `impaired/*/test.sh` from its own folder, and reports pass or fail for each. It exits non-zero if anything fails.

The wall check on its own:

```
python3 tools/wall_check.py
```

It validates every manifest and fails if encumbered names appear outside `impaired/`. CI runs it on every push and pull request (`.github/workflows/wall-check.yml`; until CI is enabled these are parked in `tools/ci/workflows/`, see its README). Each engine and game adds its own path-filtered workflow as it is imported.
