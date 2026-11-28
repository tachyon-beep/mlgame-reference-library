# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

Two things in one repo:

1. **The RC1.0 rulebook** for *Night Over Wernford*, a two-seat (Troupe vs World) Ars Magica tabletop game: `manual.md` (canonical rules), `manual2.md` (teaching companion), plus the systems analysis behind them (`systems-analysis.md`, `chapter-map.md`, `.team/` evidence trail).
2. **A playable web implementation** of those rules: a TypeScript npm-workspaces monorepo (`packages/*`, `apps/*`) with an implementation spec in `systems/`.

## Commands

```bash
npm install
npm run validate:data        # pure validateData() over canonical systems/data (schema, counts, cross-references)
node scripts/sync-data.mjs --check   # packages/data copies must be byte-identical to systems/data
npm run sync:data            # regenerate packages/data/{data,schema} from systems/data (source of truth)
npm run schema:primitives    # regenerate card.schema.json $defs.effect from packages/data/src/primitives.ts (then sync:data; `-- --check` verifies)
npm run typecheck            # tsc: packages + server, web .tsx, e2e + playwright config, scripts (4 projects)
npm test                     # vitest: engine, data, server, web unit tests, executable vectors
npx vitest run packages/engine/test/night.test.ts      # single test file
npx vitest run -t "V-CORE-013"                          # single vector / test by name
npm run build:web            # Vite build → apps/web/dist (untracked; server serves it at /)
npm run dev:server           # server on :3000; env PORT, HOST, DATA_DIR, RATE_LIMIT=off, FSYNC=off (dev only), TRUST_PROXY=1, ALLOW_TEST_SEED=1 (tests only); refuses to start on invalid data
npm start                    # production entrypoint (see DEPLOY.md / Dockerfile)
npm run dev:web              # Vite dev server on :5173, proxies /api and /health to :3000
npm run test:e2e -- --project=desktop   # Playwright (desktop, tablet, phone); builds web + starts server on :3100 with a temp DATA_DIR
npm run vectors:coverage     # regenerate systems/testing/VECTOR-COVERAGE.md; add `-- --check` to enforce scripts/vector-floors.json
python3 systems/data/tools/validate.py   # independent python validator (pip install -r systems/data/tools/requirements.txt)
python3 .team/verify_register.py         # re-check analysis evidence quotes at cited manual lines
```

CI (`.github/workflows/ci.yml`, Node 24 + Python 3.12): npm audit --omit=dev → sync-data --check → schema:primitives --check → validate:data → validate.py → typecheck → test (incl. the two-validator data mutation corpus, which needs python3 + jsonschema) → vectors:coverage --check → build:web → one Playwright run of desktop, tablet, phone (`CI=1 E2E_PREBUILT=1`, failOnFlakyTests); separate `docker` job builds the image and probes `/health`. `E2E_PORT` overrides the e2e port (default 3100). Playwright browsers live in `.playwright-browsers`.

TypeScript is run directly via `tsx`; packages export `./src/index.ts` (no build step for libraries). Imports use explicit `.ts` extensions.

## Architecture

Layered, with rules living **only** in the engine:

- **`packages/data`** (`@rc1/data`) — loads card/Situation JSON; `CardDatabase.load()` gives typed lookups; `validateData()` (pure, in `validate.ts`; CLI in `validate-cli.ts`) runs the schema + invariant checks. No rules logic. Effect-primitive payloads are closed per `type` in `primitives.ts` (the schema's `$defs.effect` is generated from it). **Edit data in `systems/data/`**, then `npm run sync:data`.
- **`packages/engine`** (`@rc1/engine`) — pure, deterministic reducer. Public API in `src/index.ts`: `createGame`, `reduce(ctx, state, command, actor?)`, `legalCommands`, `project` (per-seat redaction), `replayHash`, `replay` (accepts `{command, actor}` steps). No I/O, no timers; randomness only from `rng.ts` (sfc32, seeded from `state.meta.seed`; DEC-STACK-10). Key modules:
  - `validate.ts` — command shape check run first in `reduce` (malformed commands are rejected, never thrown).
  - `reduce.ts` dispatches to `phases.ts` (setup/Dawn/Day/Dusk/Aftermath) and `challenge.ts` (Night, Challenge steps, interventions/Replies).
  - `windows.ts` — parses printed card windows into legality checks for every Night Plan, power and specialist.
  - `legal.ts` — `legalCommands` builds descriptors by dry-running candidate payloads through `reduce` (`enabled` ⇔ some payload accepted; `reason`, `input.example/options`; per-parameter `input.payloads/rejected/dims/payloadsComplete` drive the client's per-value gating). The client treats it as authoritative, so keep it truthful.
  - `effects.ts`/`panelEffects.ts`/`compulsory.ts` — card effect primitives; `cards.ts` — per-copy hand removal, prepared-Plan lookup by `instanceId` (never expose an opponent's card id as an oracle) and `movePieceTo` (moves a piece with its attachments); `price.ts` — every Supply price (largest Cheap / largest Costly once, DEC-ENGINE-28).
  - `project.ts` — redaction. Every event carries `visibility`; hidden identities, Dusk discards, recovery destinations etc. are redacted until revealed.
- **`apps/server`** (`@rc1/server`, `src/index.ts`) — REST lobby under `/api/tables` (create/join/spectate/reclaim/start/state/replay) + WebSocket game channel; one compact JSON file per table (temp+fsync+rename, `.bak` kept). Table schemaVersion 2 stores setup + an ordered command log `{seq, actor, command, source}`; on load in-progress games are replayed and their `replayHash` compared (finished games on first access; verdict cached per build stamp + command-log hash) — a mismatch makes the table read-only `legacy`, so **engine changes that alter outcomes turn existing games legacy** (deploy them between games; DEC-STACK-11); outbound events always via `project()`; commandId dedupe (seat+id+body) before `expectedSeq`; commands capped at 4 KB and logged normalised; per-socket rate limit + backpressure; timers never make hidden/strategic choices (DEC-GAME-07); rate limits (DEC-GAME-08). Real protocol is `systems/protocol.md` v0.2 (§10 lists deliberate deviations).
- **`apps/web`** (`@rc1/web`) — Vite + React. `Game.tsx` shell; `src/game/` holds `model.ts` (pure selectors), `gate.ts` (controls enabled only by `legal` descriptors), `describe.ts` (event log text), `hooks.ts`/`net.ts` (socket, one command in flight per seat, reconnect), `panels/*` per phase; `board.ts` derives the Situation route grid (must mirror the engine's route-openness rules), `Hand.tsx` the hand tiles + zoom. Dev-only tools (raw state, JSON command box) need `?dev=1`. Hot-seat uses a full-viewport cover; nothing private may render under it.

### Specification-driven tests

`systems/` is the normative implementation spec (start at `systems/README.md`; decisions in `systems/decisions.md` — check DEC-ENGINE-*/DEC-GAME-* before changing an interpretation). Acceptance vectors live in `systems/testing/vectors/*.md`.

- Shared test helpers live in `packages/testkit` (`@rc1/testkit`: harness, seeded bot, `walk`, `checkInvariants`; `@rc1/testkit/vitest` for `expectRejected`). `packages/engine/test/invariants.test.ts` fuzzes legal walks and checks invariants after every command plus run-twice/replay determinism — keep it green and add an invariant when you fix a state bug.
- Engine vectors are `{ id, title, run }` entries in `packages/engine/test/vectors/registry.ts` using `@rc1/testkit` helpers; `vector-harness.test.ts` enforces unique, spec-listed IDs. Assert rejections with `expectRejected(result, code, message)` — always pin the reason.
- Client vectors count only when the exact `CLIENT-UX-VEC-NN` ID is in the **title** of a Playwright test in a CI-run project, and the test must genuinely assert the vector.
- Worked Examples 1–4 are played through `reduce` in `packages/engine/test/worked-examples*.ts`; `hidden-info.test.ts` plays seeded bot games and checks no viewer ever sees what it shouldn't; `legal-commands.test.ts` checks legalCommands agrees with reduce. Keep all three green.
- After changing vectors: `npm run vectors:coverage` and commit the regenerated file (raise floors in `scripts/vector-floors.json` when coverage rises).

Status and audit trail: `systems/BUILD-LOG.md`, `systems/FEATURE-COMPLETENESS.md`, `systems/AUDIT-FIX-LOG.md`.

## Editing the rulebook

- Fix canonical rules in `manual.md` first (chapters 1–10 core heist procedure, 11–13 district). Glossary, Quick Reference and Manual 2 summaries are indexes and must not carry rules absent from a chapter.
- `manual2.md` shares rules blocks byte-identically with `manual.md`; mirror shared-chapter edits into it (see `systems-analysis.md` §8.3). Canonical lexicon: `systems-analysis.md` §9.2.
- Don't delete the `.team/` evidence trail; `old/` holds the pre-RC1.0 baseline.
- Rule-text changes may require corresponding updates to `systems/data/*.json` (then `sync:data`) and the engine.

## Conventions

- Branch off `main` for multi-commit work. Commit subjects are prefixed by area and imperative: `Engine: …`, `Client: …`, `Server: …`, `Tooling: …`, `Docs: …`.
