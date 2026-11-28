# library.yaml schema

Every folder directly under `engines/`, `settings/`, `games/` and `impaired/` must hold a `library.yaml`. `docs/` and `archive/` may hold one too, and it is checked when present. `tools/wall_check.py` validates all of them.

## Example

```yaml
kind: game
name: tows-card
title: The One Who Stayed (card game)
engine: card
setting: bellweather-basin
licence: CC-BY-4.0
ml_clean: true
status: active
```

## Keys

| Key | Required | Allowed values |
|---|---|---|
| `kind` | always | `engine`, `setting`, `game`, `impaired`, `docs`, `archive`. It must match the parent folder: `engines/` holds `engine`, `settings/` holds `setting`, `games/` holds `game`, `impaired/` holds `impaired` |
| `name` | always | The slug. It must equal the folder name. Lowercase letters, digits and hyphens, starting with a letter or digit |
| `title` | always | Display title, any non-empty text |
| `engine` | games | The slug of an existing folder under `engines/`, or `null` |
| `setting` | games | The slug of an existing folder under `settings/`, or `null` |
| `licence` | always | An SPDX identifier (such as `MIT`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC0-1.0`) or short text. Non-empty. For mixed folders, give the main licence and point to the folder's own licence file |
| `ml_clean` | always | `true` or `false`. This is the setting-encumbrance wall only: `true` means the folder is outside the wall and holds nothing under share-alike or other terms that would spread to work it touches (today: nothing derived from the material in `impaired/`). It must be `false` under `impaired/`. Third-party copyright on reference sources is not an `ml_clean` question; record it under `restricted` |
| `restricted` | optional | Free text listing copyrighted reference source material the folder holds, which keeps the repository private and must never ship in a release, e.g. `"Necromunda source rulebook PDF; repo must stay private"`. Leave it out (or `null`) when there is none. When present it must be non-empty text |
| `status` | always | `active`, `paused` or `frozen` |

### `ml_clean` and `restricted` are independent

A folder can be `ml_clean: true` and still carry a `restricted:` note: `engines/skirmish/` is outside the wall but holds a copyrighted source rulebook. `ml_clean` decides what may sit next to what inside the library; `restricted` decides what may never leave it. A release builder must refuse any file from a folder with a `restricted:` note unless that file has been cleared on its own.

### Rules for games

- `engine` and `setting` must both be present and name existing folders.
- A game may leave `engine` or `setting` as `null`, or leave the key out, **only** when `status: paused`. That covers drafts whose engine or setting is not settled yet.
- A game with `ml_clean: true` may not use an engine or setting with `ml_clean: false`.

### Rules for impaired folders

- `ml_clean` must be `false`.
- `engine` and `setting` are optional. When given and not `null`, they must name existing folders, as for a game.

## Format

The wall check reads a restricted subset of YAML so that it needs no third-party packages:

- One `key: value` pair per line, at the top level. No nesting, lists or multi-line values.
- `#` starts a comment, at the start of a line or after whitespace.
- Values may be bare or wrapped in single or double quotes. Quote a value that contains ` #`.
- `null`, `~` and an empty value mean null. `true` and `false` are booleans.
- Unknown keys are allowed and ignored, so a folder can record more about itself.

## Adding a folder

Adding an engine, a setting or a game means adding one folder with its manifest. Nothing else changes. Run `python3 tools/wall_check.py` to check the manifest.
