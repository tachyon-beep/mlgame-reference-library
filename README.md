# MLGame Reference Library

The **Machine Learning - Game Reference Library** (short title MLGame Reference Library) is one repository for the project's game engines, the settings played on them and the games made by combining the two. It is private (see [LICENSING.md](LICENSING.md)).

The project designs original asymmetric games that people can download, print and enjoy, and that researchers can train agents to play. Each reference edition is meant to answer every rules question its declared mechanics, card pool and setup can reach, so that an independent team can implement a referee, reproduce a match and explain a disputed decision. Over time, the project aims to show game designers how individual mechanics affect play and what problems to watch for. The [charter](CHARTER.md) sets out what an edition promises, what the project publishes and how it will recognise success. [AGENTS.md](AGENTS.md) gives the working rules for agents.

## Where everything is

Each product has one copy in the library, on `main`: its current files, in its own folder. Earlier versions are in git history, not in the tree. There is no archive folder, no `old-versions/` and no release folder. Official releases, if there are any, are a separate line of work outside this repository.

| Product | Current copy | Built files | Register |
|---|---|---|---|
| **Docket** card engine | [engines/card/rules/card-engine-rules.md](engines/card/rules/card-engine-rules.md) | [docket-0002-20261205T0415Z.pdf](engines/card/rules/docket-0002-20261205T0415Z.pdf) | [SERIALS.md](engines/card/rules/SERIALS.md) |
| **Bellweather Basin** setting | [settings/bellweather-basin/setting-bible.md](settings/bellweather-basin/setting-bible.md) | [bellweather-basin-0002-20261205T0126Z-world-guide.pdf](settings/bellweather-basin/bellweather-basin-0002-20261205T0126Z-world-guide.pdf) | [SERIALS.md](settings/bellweather-basin/SERIALS.md) |
| ***The One Who Stayed*** card game | [games/tows-card/](games/tows-card/README.md) (rules in `playtest/`, book in `edition/`) | [print-and-play/](games/tows-card/print-and-play/README.md): `tows-card-0002-20261205T0415Z-*` | [SERIALS.md](games/tows-card/SERIALS.md) |
| ***Sentence First*** (Alice) card game | [games/sentence-first-card/](games/sentence-first-card/README.md) | [manual](games/sentence-first-card/print-and-play/sentence-first-card-0002-20261205T0415Z-manual.pdf) and [cards](games/sentence-first-card/print-and-play/sentence-first-card-0002-20261205T0415Z-cards.pdf), serial 0002 (open), version 0002.20261205T0415Z on Docket 0002.20261205T0415Z | [library.yaml](games/sentence-first-card/library.yaml) |

### Naming

Every built file is named **name-serial-time**, with the UTC time standing in for a version (John, 4 December 2026), and a part name where a set has several files: `docket-0002-20261205T0415Z.pdf`, `tows-card-0002-20261205T0415Z-rulebook.pdf`. Editable sources keep plain, stable names (`card-engine-rules.md`, `setting-bible.md`) and carry their serial and time in their header line, so history follows one file. A serial is cut only by John; between cuts, the time alone moves.

To see an earlier version, use git: `git log --follow -- <path>` lists it and `git show <commit>:<path>` prints it. The registers name the commit of every cut serial.

## What is here

| Folder | What it is |
|---|---|
| [engines/card/](engines/card/README.md) | Card engine: the Docket rules, the neutral base-Netrunner v26.03 reference in English and TLA+, and the shared engine terms |
| [engines/skirmish/](engines/README.md) | Skirmish engine: the underhive policy arena, its rules, books and ML experiments |
| [settings/bellweather-basin/](settings/bellweather-basin/README.md) | Bellweather Basin, the setting of *The One Who Stayed* |
| [settings/hromada-1/](settings/hromada-1/setting-bible.md) | Громада-1: The Inquiry |
| `settings/sentence-first/` | Sentence First (Alice); no separate setting text yet (the game uses Carroll's 1865 text directly) |
| [games/tows-card/](games/tows-card/README.md) | *The One Who Stayed* on the card engine: rules, book sources, print kits, web table, studies |
| [games/hromada-1-card/](games/hromada-1-card/engine-mapping.md) | Громада-1 on the card engine, paused (preliminary mapping) |
| [games/sentence-first-card/](games/sentence-first-card/README.md) | *Sentence First* (Alice, serial 0002) on the card engine: playtest manuals, cards, two-seat web table, studies |
| [games/tows-skirmish/](games/tows-skirmish/main-street-mockup.md) | *Main Street*: Bellweather Basin on the skirmish engine, a design mock-up |
| [docs/](docs/README.md) | ADRs, the design wiki and lessons learned, outside reviews, templates |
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
  reviews/      outside reviews, named after the edition they review
  templates/    document templates (illustrated rulebook)
engines/<engine>/      rules and engine code only
settings/<setting>/    setting bibles only
games/<game>/          one setting on one engine
impaired/<name>/       licence-encumbered material, walled off (read impaired/README.md first)
tools/                 library tooling: manifest schema, wall check, test runner
tools/ci/workflows/    CI, parked until it can move to .github/workflows/
```

Work happens on short-lived branches with pull requests onto `main`. There are no long-lived lane branches.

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

It validates every manifest and fails if encumbered names appear outside `impaired/`. CI is set to run it on every push and pull request (`tools/ci/workflows/wall-check.yml`, parked until moved to `.github/workflows/`). Each engine and game adds its own path-filtered workflow as it is imported.
