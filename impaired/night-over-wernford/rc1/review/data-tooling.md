# Review — data, tooling, tests & docs-vs-code (task-4)

**Reviewer:** data-tooling-reviewer · **Date:** 2026-11-03 · **Baseline commit:** `ff1af17` ("Engine: host-following attachments; audit closure evidence") · **Mode:** read-only; only this file written.

Scope: `packages/data` (loader/validator/types/schemas/data), `systems/data/*` + `tools/*`, `scripts/sync-data.mjs`, `scripts/vector-coverage.mjs`, `packages/testkit`, root configs (package.json, tsconfig*, vitest, playwright, `.gitignore`), CI workflow, vector registry/harness quality, `card-coverage.test.ts`, and docs-vs-code claims in README / architecture / BUILD-LOG / FEATURE-COMPLETENESS / acceptance / spec-gaps. Known residuals already documented in `AUDIT-FIX-LOG.md` (SQLite wording, unbound vectors) are **not** re-reported as new; where they interact with a finding that is noted.

## 1. Baseline commands run

| Command | Result |
|---|---|
| `npm run validate:data` | **20/20 PASS** (`RESULT: PASS`) |
| `npm run typecheck` (`tsc -p tsconfig.json --noEmit`) | exit 0, clean |
| `npm test` | **275/275 passed**, 10 files, 5.42 s (incl. `vector-harness.test.ts` 154 tests) |
| `npm run vectors:coverage` | 204/270 (76%); regenerated `systems/testing/VECTOR-COVERAGE.md` **byte-identical** (`git diff` empty), no restore needed |
| `python3 systems/data/tools/validate.py` | **PASS**, 60 checks (jsonschema 4.23 installed locally; not declared in repo) |
| `sha256sum`/`git diff --no-index` systems/data vs packages/data copies (2 JSON + 3 schemas) | **identical** — no sync drift today |
| Registry/e2e/JSON audit scripts (Node, in-memory) | see evidence below |
| AJV mutation harness (in-memory copies of `cards.json`/`situations.json`) | baseline schema-valid `true`; crafted mutations also schema-valid `true` (finding P1-3) |
| `git status --short` after all work | only pre-existing untracked files (`CLAUDE.md`, `review/`, `.review-scratch/`); **no tracked file modified** |

I did not run `npm run sync:data` (it would rewrite tracked generated files); drift was checked read-only by hash/diff and is zero.

## 2. Findings

Severity: **P0** data corruption / false coverage gate · **P1** high · **P2** medium · **P3** minor/nit. Category: BUG / DEVIATION / IMPROVEMENT. Confidence is reviewer confidence in the evidence.

### P0

#### P0-1 — Client vector “coverage” is substring matching in comments, unenforced in CI; 52/103 is not evidence that vectors execute
- **Location:** `scripts/vector-coverage.mjs:9-16,26,35`; `e2e/client.spec.ts:3-14`; `e2e/phone.spec.ts:3-5`; `.github/workflows/ci.yml:22`; `systems/testing/VECTOR-COVERAGE.md:3`
- **Category:** BUG (false coverage gate) · **Confidence:** high
- **Evidence:**
  - The script builds `implemented` from `registry.ts` text (`id: '...'`, line 10) and then, for client vectors, from **any occurrence of `CLIENT-UX-VEC-n` anywhere in `e2e/client.spec.ts` or `e2e/phone.spec.ts`** (lines 12–15). It never checks that the ID belongs to a test, that the test runs, or that it asserts anything.
  - Script analysis: `client.spec.ts` has **21 tests / 51 unique client IDs — all 51 appear only on `//` comment lines; 0 appear in test titles or annotations**. `phone.spec.ts` has 2 tests / 3 IDs, all on comment lines 3–5. (E.g. `// CLIENT-UX-VEC-80 — Offline/reconnecting is read-only` precedes a reconnect test with no read-only assertion; `// CLIENT-UX-VEC-78 — Sequence gap triggers resync` has no sequence-gap stimulus.)
  - 52/103 covered = 51 comment IDs from `client.spec.ts` + `CLIENT-UX-VEC-100` (comment-only, `phone.spec.ts`). CI runs only `--project=desktop` (`ci.yml:22`), so the phone vector and the tablet-only claim (`CLIENT-UX-VEC-101 — Tablet landscape Challenge wizard`) are counted covered although their Playwright projects never execute in CI (`playwright.config.ts:15-19`).
  - The script always exits 0 and writes a tracked file (`:35`); CI never runs it, never checks `--check` drift, and no minimum coverage is enforced. Deleting real tests without deleting their comment cannot reduce the reported figure; adding a comment can raise it.
- **Impact:** the 76% coverage figure (used in FEATURE-COMPLETENESS §1/§8, BUILD-LOG) is a documentation artifact, not a test gate. Regressions in client behaviour are invisible; unbound/weak vectors are indistinguishable from implemented ones.
- **Fix:** put IDs in test titles (`test('CLIENT-UX-VEC-80 — …')`) or Playwright `test.info().annotations`; derive coverage from `playwright test --reporter=json` (per project) and `vitest run --reporter=json`, not file text; add `--check` (regenerate in memory, diff committed md) and fail CI on drift/floor; report desktop/tablet/phone separately; reject IDs that only appear in comments.

### P1

#### P1-1 — `validate:data` validates the generated copies, not the source of truth; CI never runs `sync:data` nor checks drift
- **Location:** `packages/data/src/validate.ts:8-23`; `packages/data/src/index.ts:6-7,28-35`; `scripts/sync-data.mjs:4-15`; `.github/workflows/ci.yml:16-22`
- **Category:** BUG/DEVIATION · **Confidence:** high
- **Evidence:** The canonical datasets are `systems/data/{cards,situations}.json` + `systems/data/schema/*` (CLAUDE.md; `systems/data/validation.md`). `sync-data.mjs` **copies** them into `packages/data/` (both are tracked). `validateData()` resolves `root = packages/data` and reads `packages/data/data/*.json` and `packages/data/schema/*.json` (`validate.ts:8-9,17-23`); `CardDatabase.load()` defaults to `packages/data/data` (`index.ts:6-7,28-29`). CI runs `validate:data` but never `sync:data`, and no drift check exists.
- **Impact:** a PR that edits `systems/data/*.json` (the documented workflow) and forgets `npm run sync:data` passes CI green while (a) the canonical JSON is never schema-validated and (b) the app/runtime keeps serving stale copies. Today drift is zero (verified by sha256), so this is a latent pipeline defect, not current corruption.
- **Fix:** add `node scripts/sync-data.mjs --check` (byte-compare, exit 1 on drift) and run it in CI before `validate:data`; optionally make `validateData()` accept a data root and validate `systems/data` directly (the python validator already validates the source, but it is not in CI); make `CardDatabase.load()` default to `systems/data` or fail if copies are stale.

#### P1-2 — Architecture claim “startup refuses to start with schema-invalid card data or count mismatch” is false
- **Location:** `systems/architecture.md:36,146`; `apps/server/src/index.ts:128,313`; `systems/architecture.md:36` (“validate counts and schema at build/startup”)
- **Category:** DEVIATION (docs-vs-code) · **Confidence:** high
- **Evidence:** `apps/server/src/index.ts:128` is `const db: CardDatabase = CardDatabase.load();` — a raw `JSON.parse` + `as CardDefinition[]` cast (`index.ts:28-35`). No Ajv validation, no manifest/count check, no `validateData()` call anywhere in `apps/server` or `packages/engine` (`grep -rn "validateData" apps packages` → hits only `packages/data/src/validate.ts` and its test). A schema-invalid but parseable data file boots the server; failures surface later as `undefined` behaviour or game-creation errors.
- **Impact:** spec-level fail-fast guarantee absent; a bad `sync:data`/hand edit becomes a runtime corruption instead of a startup error. (Also `architecture.md:122` claims CI runs a “data build”, which does not exist; minor.)
- **Fix:** call `validateData()` in server startup (and/or in `createGame`) and exit non-zero on failure; add a server test that starts against a corrupt data root and expects refusal. Update docs to match if the guarantee moves.

#### P1-3 — Data validator/schema gaps: cross-references and cross-field invariants are unchecked by the npm gate; AJV accepts semantically broken data
- **Location:** `packages/data/src/validate.ts:20-50`; `systems/data/schema/card.schema.json:21-30,112-121`; `systems/data/schema/situation.schema.json:172-199,211-245`; `systems/data/tools/validate.py:27-30`
- **Category:** BUG/IMPROVEMENT (validator gap) · **Confidence:** high
- **Evidence (mutation harness, in-memory only):** baseline `cards.json`/`situations.json` validate `true`. Each mutated copy also validates `true`:
  - card: `deck:'world'` while `countsToward:'troupeDeckCopy'`; `copies:3` (deck sums/meta now wrong); `family:'worldPlan'` with `kind:'plan'`/wrong deck; `primitives` += `{type:'totally-unknown-primitive', foo:1}`; `keywords:['Arcane']` on a non-plan.
  - situation: `finalPosition:'V'` with 4 panels and **no panel flagged `final`**; dangling `escalation[].holdingId:'does-not-exist'`; `reward:{outcome:'secured',winner:'world',holdingId:'does-not-exist'}`; `hardRoutes` contradicting the printed `hard` flags.
  - Root causes: `meta.counts` is `{type:'object'}` (`card.schema.json:30`, `situation.schema.json:28`); `behaviour.primitives[].type` is only `string` (`card.schema.json:112-121`); escalation entries constrain only `position`/`type` (`situation.schema.json:172-175`) and reward `outcome`/`winner` are independent enums (`:189-199`); `positions` is `minItems:3/maxItems:5` with no tier/`finalPosition`/`tight`/`hold` coupling (`:235-245`); cards have no family↔kind↔deck↔countsToward↔copies coupling.
  - `validateData()` checks 20 things, but **5 of them read the manifest rather than the data** (“165 countable”, “48 reference”, “deck copies 40/40”, “Troupe deck 29 names”, “World deck 31 names” compare `cards.meta.counts.*` to expected constants, `validate.ts:26,32-35`). No cross-file id identity (situations↔cards), no reward/escalation reference resolution, no escalation budgets, no panel/route invariants, no source-line checks. The python validator (`systems/data/tools/validate.py`, 60 checks) does these but is not in CI and has no declared dependency (`jsonschema` absent from any requirements file).
- **Impact:** hand-edited or extractor-buggy data can pass the CI data gate and only fail in engine play. The current data is clean (verified independently — see §4), so this is a gate weakness, not present corruption.
- **Fix:** port the python cross-checks into `validateData()` (recompute manifest from data; id identity; reward/escalation refs; panel count/tight/final/hold/closed-route/hardRoutes invariants; keyword grants; specialist-anchor/holding-profile/attachment-host contracts); add primitive-type enum (from `effect-dsl.md` vocabulary) and `uniqueItems`/`prefixItems` where possible; add a `requirements-test.txt` and run the python validator (or a TS port) in CI; drop or demote the meta-only checks in favour of computed ones.

### P2

#### P2-1 — `packages/data/src/types.ts` drifts from the JSON/schema; “typed CardDatabase” is effectively untyped
- **Location:** `packages/data/src/types.ts:16,22,29-38,51-63,69-88`; data evidence: `systems/data/cards.json` (30 `controller:'shared'`), `systems/data/situations.json` (`securedReward`/`worldConcludedReward` are `{holdingId,holdingName}` objects)
- **Category:** BUG/DEVIATION · **Confidence:** high
- **Evidence:** `securedReward: string | null` and `worldConcludedReward: string | null` (`types.ts:82-83`) but the data (and `situation.schema.json:$defs.reward`) uses objects; engine hides this with `function rewardId(reward: unknown)` (`packages/engine/src/phases.ts:1156`) that tolerates both. `controller?: 'troupe' | 'world' | null` (`types.ts:16`) excludes `'shared'`, which 30 situation index rows use. `EscalationEntry.type` (`types.ts:53`) lists `'specialist'|'power'|'holding'` values absent from the schema enum and omits nothing the schema has, while the schema allows a `name` field the type doesn’t model. Nearly every field is optional plus `[k: string]: unknown` (`:37,62,87`), so unknown/missing fields typecheck; engine and tests compensate with `as any`/`unknown[]` casts (e.g. `packages/engine/test/card-coverage.test.ts:23,37,46`; `packages/engine/src/effects.ts:35`).
- **Impact:** type drift cannot be caught by `npm run typecheck`; a schema/data change silently alters engine assumptions; “typed lookups” value is largely documentation. No runtime bug found today because the tolerant `rewardId` handles the real shape.
- **Fix:** generate `types.ts` from the JSON Schemas (`json-schema-to-typescript`) or hand-fix the three known fields; make `behaviour.primitives` a discriminated union; emit from `constructs`/exhaustive checks; remove the index signatures and fix the resulting casts.

#### P2-2 — `packages/testkit` is documented but does not exist
- **Location:** `systems/architecture.md:40`; `systems/testing/vectors/client-ux.md:11`; filesystem: `packages/testkit/src/` empty, 0 files under `packages/testkit`, no `package.json`
- **Category:** DEVIATION · **Confidence:** high
- **Evidence:** `find packages/testkit -type f` → nothing; `git ls-files packages/testkit` → nothing (empty dirs are not tracked); no `package.json`, so the root `workspaces: ["packages/*"]` glob does not install it and `npm ls --workspaces` has no testkit. Architecture lists it as a component with responsibilities (fixtures, scripted games, determinism, replay, fuzz); `client-ux.md:11` says fixtures are replayed into the “server/engine testkit (`packages/testkit`)” and still says “until the engine exists” though the engine exists.
- **Impact:** docs describe a non-existent dev package; the fuzz/replay/fixture tooling implied by it is absent (see P2-5 acceptance gates). New contributors will look for it.
- **Fix:** either create a minimal `@rc1/testkit` (fixtures, replay, command fuzz harness) or delete the component row/sentences. Given acceptance.md already claims a redaction fuzz gate, creating it has direct payoff.

#### P2-3 — Vector harness cannot detect weak/regressing vectors; registry has one nonconforming ID and heavy direct-state mutation
- **Location:** `packages/engine/test/vector-harness.test.ts:5-13`; `packages/engine/test/vectors/registry.ts:1277,108-133,737,784`; `systems/testing/VECTOR-COVERAGE.md`
- **Category:** IMPROVEMENT/BUG (test quality) · **Confidence:** high
- **Evidence:** the only per-vector assertion is `expect(() => vector.run()).not.toThrow()` (`vector-harness.test.ts:11`); a `run()` that asserts nothing passes. Registry analysis (153 `{id,title}` entries): 447 `expect`/`expectRejected` calls total (avg 2.92), **37/153 vectors have ≤1 assertion**, 0 have none, 7 contain conditional (`if (…) expect(…)`) assertions. 81 direct state mutations bypass the reducer (e.g. `s.players.troupe.hand.push(...)` `:108,133,737`; `s.players.world.recordedPoints.push` `:737`; `s.covenant.holdings.push` `:784`), weakening “executable specification” claims. `id:'HOLD-V09b'` (`:1277`) does not match any spec heading and no coverage/format check flags it (it is the 153rd entry vs 152 spec-mapped; VECTOR-COVERAGE ignores it silently). No test asserts a registry size or per-ID coverage floor, so deleting vectors keeps CI green.
- **Impact:** weak vectors look green; spec binding is not mechanically enforced; ID hygiene regressions are invisible.
- **Fix:** require ≥N assertions (or explicit `// @no-assert` with a reason) per vector; lint IDs against `systems/testing/vectors/*` headings in `vector-harness.test.ts`; fold `HOLD-V09b` into the `HOLD-V09` heading or add a spec heading; add a `VECTORS.length`/per-suite floor; flag direct mutations in a documented allowlist.

#### P2-4 — Weak assertions in the data-coverage gates
- **Location:** `packages/data/test/data.test.ts:19`; `packages/engine/test/card-coverage.test.ts:8-16,20-28,35-48`
- **Category:** IMPROVEMENT (test quality) · **Confidence:** high
- **Evidence:** `data.test.ts:19` asserts `result.checks.length >= 18` — deleting two validator checks (including, say, the deck or rewards checks) stays green. `card-coverage.test.ts:45` uses `expect(typeof card.anchor).toBe('object')`, which passes for `null` (all 16 specialist anchors are arrays today, so latent). `:46` needs `(card as any)` despite `grogProfile` being declared. `:35-39` “executable or pure data” only checks `primitives.length > 0` (any junk object passes); `:20-28` validates primitive `type` against a hardcoded `SUPPORTED` set (`:8-16`) not against the engine’s actual dispatch, so adding an unimplemented type to the set would still pass. `:30-33` “only Situations use custom resolvers” only inspects `behaviour.custom`.
- **Impact:** the “hard data-coverage gate” can be weakened silently; primitive-name typos other than `type` (e.g. `capabilites`) are not caught (schema allows extra properties inside primitives).
- **Fix:** pin exact validator check names/length; assert `Array.isArray(anchor) && anchor.length>0`; compare `SUPPORTED` against an exported engine dispatch table (single source of truth) and validate primitive parameter shapes (zod/AJV sub-schemas); remove `as any`.

#### P2-5 — Docs carry stale/contradicted status figures, and `acceptance.md` gates are not implemented/enforced
- **Location (all DEVIATION, confidence high unless noted):**
  - `systems/BUILD-LOG.md:160` “`npm test` — 234/234” → actual **275/275**; `:161` desktop/tablet 18/18 → actual **21 tests per project** (`e2e/client.spec.ts` has 21 `test(` blocks; phone has 2); `:162` and `:74` “202/270 (75%)” → actual **204/270 (76%)** (`FEATURE-COMPLETENESS.md:14` and regenerated `VECTOR-COVERAGE.md` agree with 204). The same file at `:147` already says “275 tests, desktop/tablet 21/21, phone 2/2”.
  - `systems/FEATURE-COMPLETENESS.md:10` “234 passing … 154 executable vectors” → 275 passing; registry has 153 vector entries (+1 uniqueness test = 154 vitest tests, so the label is off by one); `:12` “Playwright desktop 18/18, tablet 18/18” → 21/21; `:57` coverage table (34/58, 27/52, 29/57, 36/103) contradicts `:14` (51/58, 47/52, 54/57, 52/103); `:44` “tablet Challenge flow covered” vs `:46` “tablet-specific Challenge layout tests … not yet automated”; §4 (`:51`) still lists “Gaps: turn timers, token expiry/seat reclaim” though §2 (`:25`) and §6 (`:64`) say implemented.
  - `README.md:53` “two World holding reference cards can never enter play (GAP-14)” — contradicted by `systems/data/validation.md:41` (reachability 13/13, RC1.0 added the two muster points) and `RC1.0-CHANGELOG.md:31` (“28/28 holdings, 8/8 factions with a muster arrival”).
  - `systems/testing/acceptance.md:8-14` gates: (1) python 60/60 validator not in CI; (2) CORE/CREAT/AFT 58/52/57 “all pass” → 51/47/54 bound; (3) client 103 “all pass in Playwright (desktop + tablet)” → 52/103 and CI desktop only; (4) “redaction fuzz … generated from visibility schema” → **no fuzz test exists** (`grep -rni fuzz packages apps` → none); (6) “axe AA scan” → **no axe dependency/config/test anywhere**; (7) performance gates → no perf test. The doc says “Each scenario is implemented as an automated test”; not true for ~half the client suite.
  - `systems/testing/VECTOR-COVERAGE.md:3` says “Covered means … registry.ts” while client coverage is by e2e substring (`scripts/vector-coverage.mjs:12-15`; CLAUDE.md documents the real semantics separately).
  - `systems/architecture.md:122` CI description includes “data build”, which does not exist (no `npm run build` for data; CI runs `build:web`); `architecture.md:146` covered in P1-2.
  - Minor: `README.md:52` “52/52 data checks pass” refers to the *analysis* count audit (`systems-analysis.md:31`), while the implementation gate is 20 checks (and python 60) — ambiguous to a reader of the implementation section; label which gate.
- **Impact:** docs are the project’s audit/acceptance evidence; repeatedly stale figures undermine it and will recur. (Known residuals — SQLite wording, unbound vectors — are already logged; the above are *in addition* and include internally contradictory live numbers.)
- **Fix:** automate figures (IMP-09); make acceptance.md gates match what CI runs, or wire the missing gates; delete stale duplicated “Release gate” bullets in BUILD-LOG rather than re-adding them.

#### P2-6 — CI gates missing: no lint/format, no coverage thresholds, no tablet/phone e2e, e2e/scripts outside typecheck
- **Location:** `.github/workflows/ci.yml:16-22`; `tsconfig.json:3-7`; `package.json:10-22`; `vitest.config.ts:3-8`; `playwright.config.ts:15-19,9`
- **Category:** IMPROVEMENT · **Confidence:** high
- **Evidence:** no `lint`/`format` script and no ESLint/Prettier/Biome config in the repo; vitest has no `coverage` config and `@vitest/coverage-v8` is not a dependency; CI runs `test:e2e -- --project=desktop` only, so the `tablet`/`phone` projects (including `phone.spec.ts`) never run in CI; `tsconfig.json` includes only `packages/**/*.ts`, `apps/**/*.ts`, `vitest.config.ts` — `e2e/*.spec.ts`, `playwright.config.ts`, and `scripts/*.mjs` are not typechecked (I checked e2e/playwright with a manual tsc invocation: they currently pass, so no latent errors, but the gate is absent); vitest include excludes root scripts by design. `playwright.config.ts` hardcodes `retries: 1` and `workers: 1` (slow, masks flakes).
- **Impact:** formatting/type/lint regressions in e2e are unguarded; tablet/phone regressions ship green; no coverage floor at all despite FEATURE “coverage targets met”.
- **Fix:** see IMP-05/06/07/08 in §3.

### P3

| ID | Location | Category | Issue / evidence | Fix |
|---|---|---|---|---|
| P3-1 | `scripts/sync-data.mjs:3` | BUG (minor) | `new URL('..', import.meta.url).pathname` leaves percent-encoding (`%20`) and is wrong for Windows drive paths; a repo path containing a space breaks `join(root, dst)`. Use `fileURLToPath`. | `const root = fileURLToPath(new URL('..', import.meta.url))` |
| P3-2 | `scripts/sync-data.mjs` | IMPROVEMENT | No `--check` mode, no post-copy verification (copy then trust), no JSON parse/validity check, no checksum report; script has no tests. | Add `--check` (compare + non-zero exit), print sha256; use in CI (P1-1). |
| P3-3 | `scripts/vector-coverage.mjs:3-8,19-22,35` | IMPROVEMENT | Hardcoded suite list/regexes/cwd: a new `systems/testing/vectors/*.md` file is silently omitted from the denominator (inflating %); IDs not matching `^### …` are silently ignored; relative `readFileSync` only works from repo root; always writes a tracked file. | Auto-discover `systems/testing/vectors/*.md` + derive/validate ID formats; `--write` explicit; run from script location; print to stdout by default. |
| P3-4 | repo root | BUG (hygiene) | `tsconfig.tsbuildinfo` is **tracked** (`git ls-files` → yes) despite being a build artifact; `apps/web/dist` (vite `outDir: 'dist'`, `apps/web/vite.config.ts:6`) is not ignored, nor is `*.tsbuildinfo`; `.gitignore` lists `node_modules/` twice (lines 7 and 16). | `git rm --cached tsconfig.tsbuildinfo`; add `*.tsbuildinfo`, `dist/`, `coverage/`; dedupe. |
| P3-5 | `systems/data/tools/extract.py:1351` | BUG (minor) | Dead expression `(DATA_DIR / "cards.schema.json")  # noqa` has no effect (schemas live in `systems/data/schema/`); harmless but misleading. | Delete the line. |
| P3-6 | `systems/data/tools/validate.py:27-30`; `systems/data/validation.md:16,22` | IMPROVEMENT | Python validator requires `jsonschema` but no `requirements.txt`/`pyproject.toml` exists; documented 60-check gate is not reproducible from repo state and not run in CI. Two validators (TS 20, python 60) with one gate confuses. | Add pinned `requirements-test.txt`; run in CI (or port); document which gate is normative. |
| P3-7 | `systems/data/schema/game-state.schema.json` (synced by `sync-data.mjs:9`; no code references) | IMPROVEMENT | The engine-state schema is copied into `packages/data/schema` but never validated or loaded (`grep -rn "game-state"` → only descriptions/sync script). Adds a drift surface for a dead artifact. | Either validate engine state snapshots against it in server tests, or stop syncing it until used. |
| P3-8 | `package.json:10-22`; root tooling | IMPROVEMENT | `build` = `typecheck` only (misleading; CI builds web separately); no `dev` script for server+web together; `dev:server` has no watch mode; no `engines`/`packageManager` pin (CI Node 24, README:4 local instructions generic); `npm run build:web` leaves untracked `apps/web/dist` noise. | Add `engines.node >=24`, `packageManager`, `dev` (concurrently), `dev:server` watch; rename `build` → `typecheck:all` or make it a real build. |
| P3-9 | `playwright.config.ts:9,20-26`; `e2e/client.spec.ts` (no IDs in titles) | IMPROVEMENT | `retries:1` masks flake; `workers:1`+`fullyParallel:false` serializes 21 tests; `reuseExistingServer:false` forces `build:web` on every local run; reporter is `list` only (no JSON to automate coverage); no IDs in test titles (root cause of P0-1’s comment matching). | Set `retries: process.env.CI ? 1 : 0`, `workers: process.env.CI ? 2 : undefined`, `reuseExistingServer: !process.env.CI`, add JSON reporter, put vector IDs in titles. |
| P3-10 | `README.md:52`; `systems/BUILD-LOG.md:22`; `systems/FEATURE-COMPLETENESS.md:13` | DEVIATION (minor) | Three different validator figures are cited as if equivalent: 52/52 (analysis count audit), 20-check (npm gate), 60/60 (python). Not false individually, but the README’s “data checks pass” inside the implementation-titled page invites a wrong conclusion about the CI gate. | Name the gate explicitly (e.g. “analysis count audit 52/52; CI data gate 20/20; python validator 60/60”). |
| P3-11 | `systems/testing/acceptance.md` E2E fixtures | IMPROVEMENT | Fixtures (`FIX-DAY1` etc.) and the “testkit” execution model are aspirational; actual e2e tests reproduce state via UI replay instead of fixture injection; the doc doesn’t say which fixtures are implemented. | Mark fixture status, or implement via testkit (P2-2). |

## 3. Improvement roadmap

Ordered by payoff. Effort: S ≤ half day, M 1–2 days, L >2 days. All paths repo-relative.

| ID | Enhancement | Impact | Effort | Files touched |
|---|---|---|---|---|
| IMP-01 | **Trustworthy vector coverage:** IDs in test titles/annotations; generate md from Playwright `--reporter=json` + Vitest JSON; `--check` mode in CI; per-suite floors; project-aware client counts | High | M | `scripts/vector-coverage.mjs`, `e2e/*.spec.ts`, `packages/engine/test/vector-harness.test.ts`, `.github/workflows/ci.yml`, `systems/testing/VECTOR-COVERAGE.md` |
| IMP-02 | **Source-of-truth data gate:** `sync:data --check` in CI; validate `systems/data` directly; fail on drift | High | S | `scripts/sync-data.mjs`, `packages/data/src/validate.ts`, `ci.yml` |
| IMP-03 | **Validator v2:** port python cross-checks into `validateData()` (recompute manifest, refs, panel/route invariants, keyword grants, profile/host contracts); schema enums for primitive types; unique/cross-field constraints via `if/then` or validator code | High | M | `packages/data/src/validate.ts`, `systems/data/schema/*.json`, engine dispatch export |
| IMP-04 | **Server fail-fast:** validate data at startup (`validateData()` or manifest check) and exit non-zero; test with corrupt data root | High | S | `apps/server/src/index.ts`, `apps/server/test/server.test.ts` |
| IMP-05 | **Run tablet + phone e2e in CI** (matrix or sharded job); drop `retries` outside CI | High | S | `ci.yml`, `playwright.config.ts` |
| IMP-06 | **Coverage thresholds** (`@vitest/coverage-v8`, `--coverage --coverage.thresholds.*` for engine/data/server) | High | S | `package.json`, `vitest.config.ts`, `ci.yml` |
| IMP-07 | **Lint + format gate** (ESLint or oxlint + Prettier/Biome), `npm run lint`/`format:check` in CI | Med | M | new configs, `package.json`, `ci.yml` |
| IMP-08 | **Typecheck everything:** add `tsconfig.e2e.json` (e2e + `playwright.config.ts`) and `checkJs` for scripts; run in CI | Med | S | `tsconfig.e2e.json`, `ci.yml`, `package.json` |
| IMP-09 | **Docs-figure automation:** script extracts actual test/vector/e2e counts from machine reporters and verifies quoted figures in README/BUILD-LOG/FEATURE (or generate a single STATUS.md and link it) | Med | M | `scripts/check-docs.mjs`, `ci.yml`, `systems/BUILD-LOG.md`, `systems/FEATURE-COMPLETENESS.md`, `README.md` |
| IMP-10 | **Create `packages/testkit`** (fixtures, scripted games, replay, command fuzzer) or delete the docs claims; wire a redaction fuzz test (acceptance gate 4) | Med | L | `packages/testkit/*`, `systems/architecture.md`, `systems/testing/vectors/client-ux.md`, `systems/testing/acceptance.md`, `e2e/` |
| IMP-11 | **Registry hygiene:** assertion floor per vector, ID-format lint against spec headings, direct-mutation allowlist, fold `HOLD-V09b` into `HOLD-V09` | Med | S | `packages/engine/test/vectors/registry.ts`, `vector-harness.test.ts` |
| IMP-12 | **Generate TS types from JSON Schema** (`json-schema-to-typescript`) and remove `[k:string]: unknown`/`as any`; fix `securedReward`, `controller:'shared'`, escalation type drift | Med | M | `packages/data/src/types.ts`, codegen script, engine casts |
| IMP-13 | **Script robustness:** `fileURLToPath` roots, auto-discover vector suites, `--check`/`--write` modes, no silent `catch{}`, checksum output | Low | S | `scripts/sync-data.mjs`, `scripts/vector-coverage.mjs` |
| IMP-14 | **Repo/dev hygiene:** untrack `tsconfig.tsbuildinfo`, ignore `dist/`/`coverage/`/`*.tsbuildinfo`, dedupe `.gitignore`, add `engines`/`packageManager`, `npm run dev` + server watch, `apps/web/dist` cleanup | Low | S | `.gitignore`, `package.json`, `git rm --cached` |
| IMP-15 | **Python tooling reproducibility:** pinned `requirements-test.txt`, run `validate.py` in CI (or retire it after IMP-03), delete dead `extract.py:1351` line | Low | S | new requirements file, `ci.yml`, `systems/data/tools/*` |
| IMP-16 | **Acceptance-gate honesty:** mark acceptance.md gates as aspirational vs implemented, or wire axe-core smoke, redaction fuzz, and perf budget tests | Med | M | `systems/testing/acceptance.md`, `e2e/`, `package.json` |

## 4. Verified sound

Confirmed by commands/scripts during this review:

- **Sync/consistency:** `systems/data/{cards,situations}.json` and the three schemas are byte-identical to their `packages/data` copies (sha256 match); no drift to fix today. `VECTOR-COVERAGE.md` regenerates byte-identically.
- **Baseline green:** `validate:data` 20/20, `typecheck` clean, `npm test` 275/275, python validator 60/60 (local env).
- **Data integrity is genuinely good** (independent audit of all 145 cards / 30 situations found 0 violations once correct semantics were used):
  - counts: 145 definitions; decks 29 names/40 copies (troupe) and 31 names/40 copies (world); 165 countable; 30 situations (19 minor/11 major); 120 panel rows; 720 printed routes; 16 specialists; 28 holdings (13 World/15 Troupe); 4 attached permanents; 4 token-only powers; 13 rewards (8 secured/5 world); 59 escalation entries, 10 muster rows, 8 distinct muster holdings (8 factions covered); 9 power-token profiles.
  - every situation card id ↔ situations.json id; every reward/escalation/muster/specialist/power reference resolves, and printed names match card `rulesName`; reward side/outcome/winner consistent with convenience fields.
  - panel invariants hold for all 30 situations: position labels/indexes, `final` on last panel only, `tight` from III (minor)/II (major), `holdPosition` = panel before final (and `holdIncome` matches), `finalPosition` computed, no closed route before tight, exactly the non-hard route closed at/after tight, hard route const `hardRoutes`, keyword grants match `situations[].keywords` (Arcane only).
  - card contracts: family↔kind↔deck↔countsToward↔copies consistent for all families; every specialist anchor non-null; holdings have `grogProfile.name`/`side`/`hireCost`; attached permanents have `host`; every card has typed primitives and a valid keyword; card `meta.counts`/`byFamily`/`decks` equal computed values.
- **Coverage denominators are correct:** spec headings yield exactly 58/52/57/103 (270 total); the 152 engine-spec IDs present in the registry map 1:1 to spec headings with no duplicates and no phantom IDs (the only extra is the nonconforming `HOLD-V09b`, finding P2-3). No registry ID is claimed that doesn’t exist in a spec file.
- **AJV accepts all current data** (both docs schema-valid); the gaps in P1-3 are about what is *not* encoded, not false failures.
- **Test hygiene baseline:** no `test.skip`/`it.skip`/`todo`/`.only` in any suite; no empty test bodies; 275 tests all execute (~5 s) — the suite is fast and parallel-safe.
- **CI skeleton is sound** for what it runs: order `npm ci → validate:data → typecheck → test → build:web → e2e desktop` matches CLAUDE.md and passed locally; Playwright browser env `PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers` is set consistently in script and CI.
- **Known-but-documented issues excluded:** SQLite persistence wording is already corrected in `architecture.md:106` and logged in `AUDIT-FIX-LOG.md:104`; unbound vectors are documented in FEATURE/BUILD-LOG; both are not counted as new findings above. Remaining stale notes: `systems/PLAN.md:38,118` and `systems/build-plan.md:35` still say “SQLite for v1” but those are milestone plans superseded by `systems/decisions.md` DEC-STACK-05; low priority (fold into IMP-09/P3-10 if desired).
