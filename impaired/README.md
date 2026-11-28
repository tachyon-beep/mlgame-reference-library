# impaired

**You can look at this, but you really shouldn't unless you're sure.**

This folder holds material under licence terms that would encumber anything it touches. Today that means Night Over Wernford. Everything else in the library is kept clean of it.

## Why it is walled off

Night Over Wernford derives from Ars Magica and is under CC BY-SA 4.0, as the Ars Magica Open License requires. Share-alike terms spread: a work built from CC BY-SA text has to carry CC BY-SA too. If Wernford wording got into an engine, a neutral fixture or a setting, that work would carry share-alike terms, and research labs could no longer adopt the neutral release without legal review. Its code has no stated licence yet, so all rights are reserved until the owner picks one.

Reading this folder is not the risk. Copying its wording out is. If you are working on an engine, a setting or another game, you probably don't need anything in here. If you read it anyway, write what you learn in your own words, and keep it to mechanics.

## What must never leave this folder

- Names: people, places, factions, cards, situations and districts.
- Text: rules prose, card text, flavour text, manuscripts and style guides.
- Card and situation data, and test vectors or worked examples that use them.
- Art and print layouts.
- Imports, includes or relative paths that reach into this folder from outside it.

Mechanics can be studied across the wall. Wording cannot. `tools/wall_check.py` fails the build if any term in `tools/wall_terms.txt` appears in a file outside this folder.

## Rules for folders here

- One folder per encumbered body of work: `impaired/<name>/`.
- Each has a `library.yaml` with `kind: impaired` and `ml_clean: false`, and its own licence files.
- Each tests from its own folder through an executable `test.sh`, if it has tests.
- Releases from here ship on their own, with their own credits, and never in the same bundle as neutral data.

See [LICENSING.md](../LICENSING.md) for the full policy.
