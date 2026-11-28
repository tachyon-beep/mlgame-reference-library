# Night Over Wernford

Read [../README.md](../README.md) before opening anything here. Nothing in this folder is ML-clean.

Night Over Wernford is a two-player card game (Troupe against World) set in Mythic Europe, the *Ars Magica* setting. It has two bodies of work in the library, kept side by side and not merged, plus its published releases:

| Folder | What it is | From |
|---|---|---|
| [`rc1/`](rc1/) | The **RC1.0** edition: the rulebooks `manual.md` and `manual2.md`, chapter map, systems analysis and finding register (`.team/`), the implementation spec, data and test vectors (`systems/`), and the TypeScript app (npm workspaces: `packages/data`, `packages/engine`, `packages/testkit`, `apps/server`, `apps/web`), with Playwright e2e, Dockerfile and deploy notes, and the code reviews | The `night-over-wernford` repository, `main` at `c8a857e`, imported with all 132 commits (S5). Paths inside are unchanged; it works as its own package root |
| [`ml_card_game/`](ml_card_game/) | The later **r6** card-game material adapted from RC1.0: the 2026-11-24 playtest manuscript and its notes, the r5/r6 print editions and their builders, the design comparison, the walled ENGINE-TERMS column, and the clean-doc excerpts removed from the rest of the library | The `ml_card_game` repository, with history, in its original relative layout (S2). Run its builders from `ml_card_game/constructed-games/` |
| [`releases/`](releases/) | Published release bundles that carried Wernford material: the **2026-11-26** release's r6 Letter kit, credits and its original README, LICENSING and SHA256SUMS. Its clean files are in `archive/releases/2026-11-26/` and linked back by symlink | The `ml-card-game-release` repository, commit `3c9170d`, imported with history and split by licence (S6) |

The r6 material says "Adapted from Night Over Wernford RC1.0 (3 November 2026)". The two share no files: RC1.0 is the baseline, and r6 revises it (Plans, Situations, Aftermath changes). The RC1.0 app is a Wernford-specific engine, not the library's shared card engine.

## Licence

- **Text and data: CC BY-SA 4.0.** That covers the rulebooks, manuscripts, analysis notes, card and situation data (`rc1/systems/data/`, `rc1/packages/data/data/`), test vectors and worked examples, art and print editions. It derives from *Ars Magica* material licensed by Trident, Inc. d/b/a Atlas Games under the Ars Magica Open License, which requires share-alike. The RC1.0 README states: "The game text in the manuals is released under CC BY-SA 4.0 … The analysis documents are project working notes for the same rules text."
- **Code: no licence has been stated.** The RC1.0 repository has no LICENSE file and its README names no code licence. So all rights are reserved by default until the owner chooses one. The library does not assume one. The code is also full of Wernford names and data, so it is not ML-clean even where it is generic.

## Tests

`./test.sh` runs the RC1.0 checks from `rc1/`: `npm ci`, `sync-data --check`, `validate:data` (64 checks), the python validator when jsonschema is installed (68 checks), `typecheck`, vitest (1,028 tests at import) and `vectors:coverage --check`. `tools/test-all` and the root workflow `.github/workflows/impaired.yml` run it. Node 24 is declared (`engines`); Node 22 works with an EBADENGINE warning.

The RC1.0 repository's own CI (Playwright e2e on three device projects, plus a Docker build and health probe) is kept, not run, in [`rc1/ci-disabled/`](rc1/ci-disabled/), which says why and how to run it by hand. `ml_card_game/` has no test suite; its PDF builders need xelatex and PyMuPDF.

## Not imported

The three Dependabot branches of `night-over-wernford` (`dependabot/npm_and_yarn/multi-64a6e15b19`, `-95a06756b7`, `-97ad024fea`, all 3 November: vitest, vite and tinypool bumps) stay in the source repository only.
