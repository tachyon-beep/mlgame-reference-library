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
| `ml_clean` | always | `true` or `false`. `true` means nothing in the folder is licence-encumbered. It must be `false` under `impaired/` |
| `status` | always | `active`, `paused` or `frozen` |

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
