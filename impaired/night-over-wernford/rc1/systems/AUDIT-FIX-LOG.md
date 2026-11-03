# Audit fix log — 2026-11-03

Tracks the work against `systems/AUDIT-2026-11-03.md`. Newest first.

## Nine-finding review follow-up — 2026-11-04

Rechecked the nine findings from the independent code review against `6dc6114`. Five were already fixed, three remained open, and the grog client finding was partially fixed (allocation used authoritative capabilities, but Stun/suppression target lists still used only the printed profile).

| Finding | Result | Evidence |
|---|---|---|
| 1. Overlapping Night actions / negative effort | Fixed: every new Night action is refused while a Reconnoitre/Regroup Reply is pending. Invariants also reject overlapping windows. | `packages/engine/test/review-followup.test.ts`, `packages/testkit/test/invariants.test.ts` |
| 2. Last-beat timer stall | Already fixed: `defaultCommandFor` chooses `DeclineReply` for a pending Night action, including at zero beats. | `apps/server/test/review5.test.ts`, including restart/deadline coverage |
| 3. Nonmatching contributions firing Drives | Already fixed: allocation checks each offered capability against current requirements; leader can contribute nothing. | `packages/engine/test/r5-fixes.test.ts` E2-01 |
| 4. Summoning orphaning attachments | Already fixed: summoning uses `movePieceTo`, including reserve-held attachments. | `packages/engine/test/r5-fixes.test.ts` E2-02 |
| 5. Upgraded grog choices | Completed the partial fix: Stun/suppression targets and the older-server allocation fallback include active holding upgrades, without mutating the printed grog profile. | `apps/web/src/game/review-followup.test.tsx`, `e2e/review-followup.spec.ts` |
| 6. Writ barring anchor tools | Fixed: both Writ and Court panel Barred restrictions apply only to Challenges, never anchors. | `packages/engine/test/review-followup.test.ts` |
| 7. Alderman Recruit discount | Already fixed: Cheap applies to recruiting that profile at Common Opinion, with no existing Alderman required. | `packages/engine/test/r5-fixes.test.ts` Alderman cases |
| 8. Card gains at a full covenant | Fixed: Create/Gain card effects accept a chosen replacement; legal examples and the card dialog support the choice. Keeping all four and declining the new holding also resolves the paid Plan, with a readable event. Invalid replacement choices reject atomically; Enhance never discards a holding. | Engine/client follow-up tests and `e2e/review-followup.spec.ts` |
| 9. Invalid primitive payloads | Already fixed: closed per-type primitive schemas are generated from `primitives.ts`; the shared mutation corpus checks both validators, including `adjustSupplies.amount: "lots"`. | `packages/data/test/primitives.test.ts`, `packages/data/test/mutation-corpus.test.ts` |

**Verification:** typecheck clean; `npm test` **1,028 passing** in 34 files; existing desktop/tablet/phone Playwright suite **66 passed, 1 seed-dependent skip**, then the new browser follow-ups on a fresh build **6/6 passed** (desktop and tablet); TS data validation **64/64**, Python validation **68/68**; schema generation, sync-data and vector coverage checks pass (**189/270** bound vectors). Independent patch review found no remaining issues in scope.

Rules changes affect deterministic outcomes. The existing build-hash/replay verification may make older games that exercised changed behavior view-only; deploy between games per DEC-STACK-11.

Round 5 data/tooling (CODE-REVIEW-2) is recorded first. Three earlier passes follow. **Audit round 3** triages the external review `CODE-REVIEW.md` against this branch. **Audit round 2** is an independent re-review of the first pass, carried out on branch `audit-fixes-2` from `ff1af17`. The numbered "Round 1 … Round 14" sections further down are the **first** pass; they are kept as written, but where round 2 found a claim false it says so below — read them with that list in mind.

## Round 5 (CODE-REVIEW-2) data/tooling

**Source:** the second external review [`CODE-REVIEW-2.md`](../CODE-REVIEW-2.md) (baseline `11d0d61`) §3.2 DAT-N1 and tooling N2–N7, §3.3 tooling/docs P3s, §4.2, §6.5, with the area report [`review2/data-tooling.md`](../review2/data-tooling.md) and repros under [`review2/repros/`](../review2/repros/) (`data-validator-mutation.ts`, `data-card-coverage.ts`, `data-vector-quality.mjs`). Branch `r5-data`; engine rules, server and web client code untouched.

| Finding | Status | What changed |
|---|---|---|
| DAT-N1 (P1) effect-primitive payloads unvalidated | **Fixed** | `packages/data/src/primitives.ts` is the single source: a closed payload definition per primitive `type` (43 types; required keys, typed values, unknown keys fail), derived from what `effects.ts`/`challenge.ts`/`legal.ts` read — only engine-read keys and the printed prose of descriptive types are required; keys the engine ignores or hard-codes (a raise's `max`, `restoreEffort.amount`, `satisfyClause` fields) are optional but closed and from the 284 shipped primitives (all pass). `validateData` compiles it directly (new check *behaviour primitive payloads match their closed per-type definition*); `card.schema.json` `$defs.effect` is **generated** from it (`npm run schema:primitives`, CI `-- --check`), `primitives.test.ts` asserts schema == table, and `validate.py` enforces it through the schema plus a per-card payload check. `adjustSupplies.amount: "lots"`/`"2"`, an emptied `toolProfile.contribution`, an `addAndReduce` without `reduce`, a `reveal.count` beyond the 1–2 targets legalCommands can offer, an unknown forced-choice op etc. now fail both gates. `data.test.ts` adds one case per primitive type (data passes; unknown key and each missing required key fail). |
| N2 8 mutations pass both validators | **Fixed (0 remain)** | New contracts in both gates: faction name↔`factionId` mapping across cards, districts and grog entries; `meta.counts.byFamily` key set; token `arrivalSources` = Situations whose escalation lists that power; `quiet` ⇔ no escalation; Situation `keywords` = panel-granted keywords; `atFinalPosition` only `true` on a final-position power token (schema `const: true`); attachedPermanent `host` closed to the two phrases the engine parses (schema enum); profile primitives agree with the card fields they restate (`toolProfile.contribution` = `contribution`, `anchor`, `creatureProfile`, `holdingProfile`); non-empty `behaviour.primitives` (schema `minItems: 1`). |
| N2/N3 no shared corpus / parity contract | **Fixed** | `packages/data/test/mutation-corpus.test.ts`: 51 mutations (the review set plus payload, faction, token, shaped-gap cases) run against `validateData` and `validate.py` (python via `RC1_DATA_DIR` on a temp copy, in parallel; skipped with a message when python3/jsonschema are missing — python-only cases are then excluded from the both-gates check; `RC1_SKIP_PYTHON=1` exercises that path). Fails if any mutation passes both gates, if a gate's catch set drifts from the declared contract, or if python prints a traceback. Matrix today: 50 both, 0 TS-only, 1 python-only (allowlisted: `source.lines` — manual traceability is python's job, the TS gate does not read the manuals). Checks ported for parity — to TS: rulesName alias, specialist window/payment, tokenCopy flags, deck sub-counts; to python: family/kind/deck/countsToward/controller/copies coupling, escalation position bound, grog `factionId` validity, convenience-reward agreement, crew effort > 0. |
| N3 python crashes on shaped-data gaps | **Fixed** | `validate.py` runs each section in isolation (a `KeyError`/`TypeError` becomes `FAIL <section> (crashed) [KeyError: …]`), tracks per-Situation malformation as a failure, and pins its check count (`EXPECTED_CHECKS`, reported as a final check) so a skipped block fails. Deleting a card `name`, a `hardRoutes` key, a panel row or a `routes` object now yields named FAIL lines (asserted by the corpus). |
| N4 card-coverage vocabulary-only | **Partly fixed** | `card-coverage.test.ts` now binds `ENGINE_READS` (payload keys each engine reader dereferences, file cited) to the table's *required* keys, runs every shipped primitive through the same payload checker as `validateData`, and requires each tool's `toolProfile.contribution` to be non-empty, well-formed and equal to the printed contribution — emptying it fails here, in `validateData` and in `validate.py`. **Not done:** the engine exports no primitive-handler registry, so `SUPPORTED`/`ENGINE_READS` remain hand-maintained lists (engine code is out of scope for this round); no per-card executed-behaviour smoke test; the "30/145 definitions never named in a test" report is not gated. |
| N5 vector harness only `not.toThrow` | **Fixed (floor 1)** | `vector-harness.test.ts` counts runtime assertions per vector (vitest `assertionCalls`, floor 1) and own lexical `expect`/`expectRejected` calls from the registry AST (registry-local helpers resolved, floor 1). The 4 worked-example vectors (V-CORE-055/056/057, AFT-VEC-040) are allowlisted in `DELEGATES` with the helper that asserts; CRE-V12/V-CORE-049 count via their registry-local `anchorDriveRun` (4 expects). Stale allowlist entries fail. **Honest limit:** 28 of 156 vectors make exactly one runtime assertion, so a floor of 2 would need those strengthened one by one — not done; conditional asserts and direct state mutation (41 vectors) are not yet gated. Stale "(HOLD-V09b)" title removed. |
| N6 CI quality gates | **Fixed (no lint/format/coverage)** | `ci.yml`: `concurrency` cancel-in-progress, `timeout-minutes`, read-only token, `npm audit --omit=dev --audit-level=high` (prod = 0 advisories), `schema:primitives --check`; `build:web` once and desktop+tablet+phone in **one** Playwright invocation (`E2E_PREBUILT=1` skips the per-invocation rebuild); `playwright.config.ts` `failOnFlakyTests` under `CI` (the one retry still records a trace), HTML report, report + `test-results/` uploaded on failure; separate `docker` job builds the image and probes `/health`. `E2E_PORT` override for side-by-side checkouts; `engines.node >=24`. **Not done (deliberately):** no linter/formatter (would reformat the repo), no coverage thresholds; dev-chain `npm audit` advisories (vitest/vite majors) remain. |
| N7 `architecture.md` stale | **Fixed** | testkit row describes `@rc1/testkit` as built; CI line lists the real gates (drift, schema, both validators, coverage `--check`, all three Playwright projects, docker smoke) and `validate:data` targets canonical `systems/data`. |
| N9 `61 PASS` wrong | **Fixed** | The historical figure was 60/60 (validator unchanged `bca4c23`…`11d0d61`); corrected everywhere. The validator now has 68 checks (67 data checks + the pinned-count check). |
| N8 stale release figures | **Fixed** | README, `systems/README.md`, `BUILD-LOG.md` release gate, `FEATURE-COMPLETENESS.md`, `acceptance.md` restamped to values measured at this round's HEAD (below). |
| N10 acceptance gates 2/4/5 overstate | **Fixed (annotated)** | Gates 2, 4 and 5 carry status notes (gate 2 partial — 11 engine vectors unbound; gate 4 implemented differently — play-driven hidden-information suite, not a visibility-schema fuzz; gate 5 partial — server replay test, no e2e hash assertion). |
| N11 `types.ts` drift | **Partly fixed** | `factionId?: string \| null` (18 shipped cards carry `null`); `atFinalPosition?: true`. Index signatures / `unknown` fields and the `as` cast in `CardDatabase.load` remain. |
| N14 docs hygiene | **Fixed** | `systems/README.md` duplicate rows removed; review documents linked consistently by repo-root path (`CODE-REVIEW.md`, `CODE-REVIEW-2.md`, `review/`, `review2/` — committed separately by the lead). |
| N12, N13 (dev chain), N15, `npm run build` alias, `packageManager` | Not addressed | Out of this round's list. |

**Status at the end of round 5 data/tooling (HEAD of `r5-data`):** measured at `700ec6b`: `npm test` 952 passing (28 files: engine 545, data 138, server 53, web 207, testkit 9); `npm run validate:data` 64/64, python data validator 68/68; `node scripts/sync-data.mjs --check` ok; `npm run schema:primitives -- --check` ok; `npm run typecheck` clean; `npm run vectors:coverage -- --check` 190/270 (core 54/58, creatures-holdings 47/52, aftermath 55/57, client 34/103); Playwright desktop 29 passed + 1 seed-conditional skip, tablet 30/30, phone 3/3 (one invocation, no flaky retries); `npm audit --omit=dev` 0 vulnerabilities; docker image builds and `/health` answers (local run). After the review follow-up (payload `required` sets trimmed to engine-read keys, `reveal.count` 1–2, corpus skip path without python, CI/Playwright nits): `npm test` 954 passing (28 files; engine 546, data 139); other gates unchanged (Playwright not re-run).

---

## Round 5 (CODE-REVIEW-2) — engine (branch `r5-engine`)

**Source:** `CODE-REVIEW-2.md` §3.2/§3.3/§4.1 and `review2/engine.md` (baseline `11d0d61`; repro `review2/repros/engine-new-findings.ts`, F1–F7). E2-03 (token-copy replacement, F7) was already fixed on HEAD (DEC-ENGINE-25).

| Finding | Status | Fix |
|---|---|---|
| E2-01 allocation accepts non-matching sources; Drive fires from them | fixed | every source must match a current clause; leader may contribute nothing (`leaderCapability` optional); legalCommands offers matching capabilities + nothing — DEC-ENGINE-26 |
| E2-02 summoning leaves attachments behind | fixed | `movePieceTo` used by Relocate, recovery placement, summoning, printed relocation — DEC-ENGINE-27 |
| E2-04 World hand-Plan ignores global Cheap/Costly | fixed | `price()` helper; hand surcharge is one Costly 1 combined with panel modifiers — DEC-ENGINE-28 |
| E2-09 price modifiers summed | fixed | panel modifiers maxed per kind; Day Costly combined once with Plan Costly — DEC-ENGINE-28 |
| E2-05 stale `phase.beatsLeft` | fixed | `spendBeat` keeps it equal to `night.beatsRemaining`; `beats` invariant |
| E2-06 live vs round-trip `replayHash` | fixed | canonical serialiser (undefined keys dropped); stored hashes unchanged (pinned); server compensation removed — DEC-ENGINE-30 |
| E2-07 ended state keeps aftermath/night | fixed | cleared on step-7 end and on concession; `ended` invariant — DEC-ENGINE-31 |
| E2-08 Names Written without a named Plan | fixed | `targetId` required, fallback removed, the invoked Reply cannot name itself — DEC-ENGINE-29 |
| E2-10 aftermath discharge step guard | fixed | `discharge`/`endStep1` require step 1 open with no decision |
| E2-11 opening-arrival capacity swallowed | fixed (event only) | `ArrivalSuppressed` at setup; no current seed hits it (checked 2000 seeds). Other E2-11/ENG-18 event-payload drift not addressed here |
| E2-12 / ENG-19 dead code | fixed | `rngCursor`, `maxSubsetSum`, `findCreature`, `STAGES`, `Ev`, unused imports; `--noUnusedLocals` clean for `packages/engine/src` (RNG streams untouched) |

**Test changes.** New `packages/engine/test/r5-fixes.test.ts`. `checkInvariants` adds `beats`, `ended`, `replay-hash`. Tests that allocated a capability matching no clause (relying on E2-01) now contribute a matching one or nothing; CRE-V12/V-CORE-049 now follow their spec text (The Ledger Nobody Can Read; Lore + Lockwork) instead of a Force tool on a Magic/Lore anchor. HOLD-V05/07/08 re-point the Situation at a Lore route so the grog's Lore matches. The hidden-info sweep's public-knowledge model now includes `revealedHand` (DEC-ENGINE-21), a path the changed bot walk newly reached.

**Outcome changes (stored games may turn legacy on re-verify):** allocations with non-matching capabilities are now refused (a stored log containing one no longer replays); hand-Plan/Prepare/Day prices under Tower III/IV and Boundaries II differ; summoning moves attachments; ended states drop `night`/`aftermath`; moved pieces gain `attachmentsHeld: []`. Deploy between games (DEC-STACK-11).

## Round 5 (CODE-REVIEW-2) server — branch `r5-server`

Fixes for the server findings of `CODE-REVIEW-2.md` §3.2/§3.3/§4.4 (evidence `review2/server.md`, repros `review2/repros/server-*.ts`). L2-01 (GIT_SHA in the verdict key) was already fixed before this round (build-hash key). Tests: `apps/server/test/review5.test.ts` (13 new), two `platform.test.ts` boot-count assertions updated for lazy verification. Server tests 53 → 66; `npm test` 850 passed.

| ID | Status | Fix | Evidence (before → after) |
|---|---|---|---|
| NEW-1 (P2) | **fixed** | `defaultCommandFor` returns `DeclineReply` while `pending.nightAction` is open; new `timerDefaultFor` dry-runs the phase default and falls back to the first legal decline (`DeclineReply`, `DeclineIntervention`, `FinishStep1bIntel`), used both to arm and at expiry (DEC-GAME-07 updated) | `server-timer-gap.ts`: CONFIRMED stall (`Withdraw` refused, `deadlineAt: null`) → its fixture search finds no refused default; over 5 walked games 23 Reply-window states (4 at the last beat): 0 refused, 0 without a timer default. Tests: every Reply-window state ⇒ `DeclineReply`; every state with a legal decline has a timer default; restart at the last-beat window arms a deadline |
| NEW-2 (P2) | **fixed** | `command` JSON > 4 KB ⇒ `BAD_REQUEST` (before Ping/dedupe/reduce). The log stores `canonicalCommand(...)`: keys outside the engine's declared command shapes are dropped recursively (`choices` kept verbatim) **only if** a dry-run of the stripped command from the same prior state gives the identical `replayHash`; else stored as sent. No engine change; the key list is a normalisation hint, not an acceptance whitelist | `server-dos.ts` (A, adapted as `server-dos-r5.ts`): 12 padded commands grew a file 9,085 → 2,018,483 B → 900 KB/100 KB commands refused, 3 KB-padded ones accepted and logged as 15–106 B; file 9,265 → 18,567 B. Tests: 4 KB refusal not logged; padded command logged clean and reloads non-legacy; canonicalisation over a 300-command walk keeps outcome identical |
| NEW-3 (P2) | **fixed (minimum + healthcheck)** | Finished v2 games are not replayed at boot; `verifyPending` (runtime-only) and every access path (`tableFor`, `save`) runs the check first. Games in progress, lobbies, v1 and future-schema files are still verified at load before timers re-arm (DEC-STACK-11 guarantee for live games unchanged). Dockerfile `--start-period` 20 → 60 s | `server-boot-scale.ts replay` (1,032 files, 60 stale v2 games): 6,514 ms / 60 replays → 450 ms / 0 replays at boot. Not done: boot still parses every file synchronously and stale **in-progress** games still replay before `/health` (~0.1 s each) — an async/indexed loader is ENHANCEMENTS E1 |
| NEW-4 (P2) | **fixed** | `sendText` guard: `bufferedAmount + frame > 4 MiB` ⇒ no send, close 1013 `slow consumer`, terminate after 10 s; used by `send` and `broadcast` | `server-dos.ts` (C): 1,200 frames to a non-reading socket queued 15.46 MB, RSS +69 MB → 4.40 MB delivered then closed, RSS +31 MB. Test: paused client is closed 1013, `/health` OK |
| NEW-11 (P3) | **partial** | Per-socket token bucket over all inbound messages (40 burst, 20/s; `RATE_LIMITED`, close 1008 at deficit 40; off with `RATE_LIMIT=off`, overridable via `wsRateLimit`); `server.headersTimeout` 10 s, `requestTimeout` 30 s. Not done: `maxConnections`, read-endpoint (`/state`, `/replay`) limits, per-table/per-IP socket caps | Tests: 5 pongs, then `RATE_LIMITED`, then 1008; timeouts asserted |
| NEW-5 (P3) | **fixed** | `/api/data` serialised + gzipped once at boot; strong ETag, `If-None-Match` ⇒ 304, `Vary: accept-encoding`, HEAD | `server-http-edge.ts`: `etag:null`, `if-none-match` 200 → ETag, 304, `content-encoding: gzip` (331 KB → ~32 KB on the wire). Test: raw-socket gzip body decodes to the identity body |
| NEW-6 (P3) | **fixed (modes only)** | Table temp files created 0600 (+`fchmod`); data dir created 0700; on load the server strips group/other bits from the dir and existing table/`.bak` files without adding owner bits (a read-only dir stays read-only). Token hashing/expiry out of scope (E2) | `server-persist.ts`: `fileMode 644, dirMode 755` → `600`/`700`; its read-only-dir rollback check still passes. Test: modes; 0555 dir becomes 0500, not writable |
| NEW-7 (P3) | **fixed** | `POST /api/tables`: `name` string, `allowSpectators` boolean, `timerSeconds` integer 0–300, else 400 (no coercion); `join` `name` string | `server-authz.ts`: `allowSpectators:"false"` ⇒ true, `"2.9"` ⇒ 2 → 400 (the repro now stops there, expected). Test: `"false"`, `"2.9"`, 2.9, −1, 301, `"30"`, `name: 7` ⇒ 400 |
| NEW-8 (P3) | **fixed (code to spec)** | Observer `Ping` ⇒ `pong` (other observer messages still `ILLEGAL_COMMAND`); `/spectate` reads its body, so > 1 MB ⇒ 413 like every POST | `server-authz.ts` `observerPingReply: error:ILLEGAL_COMMAND` → `pong`; `server-http-edge.ts` `/spectate` 2 MB body 200 → 413. Tests for both |
| NEW-9 (P3) | **fixed** | `verified.logHash` = sha256 of the stable-stringified command log; load trusts the verdict only if it matches (pre-R5 verdicts lack it ⇒ one replay per table, which a server-source change forces anyway) | Test: same-length edited log with a cached verdict ⇒ replayed ⇒ legacy |
| NEW-10 (P2) | **fixed** | Runtime stage: `chmod -R a+rX,go-w /app`, `rm -rf apps/server/test`, `/data` 0700; `.dockerignore` excludes `review*/` | Local `docker build` with `card.schema.json` at 0600: image file 0644 root-owned, runs as `node`, `/health` 200, Docker health `healthy`, `/` 200, `/api/data` gzip 32 KB |

**Persistence format:** still `schemaVersion: 2`; additive only. `verified` gains `logHash`; logged commands may be normalised (unknown keys stripped). Existing tables load unchanged: their verdicts lack `logHash`, so each in-progress table is replayed once on first boot (finished ones on first access) and re-stamped on its next save; nothing becomes legacy unless it already would have.

**CI suggestion (not applied; CI is owned elsewhere):** a docker smoke job — `docker build`, `docker run --rm --entrypoint sh img -c 'id -un; test -r /app/packages/data/schema/card.schema.json'`, then run the image and poll `/health` — so host file modes cannot ship a broken image.

## Round 5 (CODE-REVIEW-2) client — branch `r5-client`

**Source:** `CODE-REVIEW-2.md` §3.2 client N1–N5, §3.3 client P3s, §4.3; evidence in `review2/client.md`. Engine edits are confined to `packages/engine/src/legal.ts` (+ tests); `phases.ts`/`challenge.ts` were being changed in parallel elsewhere.

- [x] **N1 per-parameter gating.** `legalCommands` now *enumerates* parameterised descriptors (`Spec.dims`): every candidate is dry-run through `reduce` and the descriptor carries `input.dims`, `input.payloads` (accepted parameters), `input.rejected` (`{payload, reason}` with the engine's own message) and `input.payloadsComplete` (probe budget 240). Enumerated: Day Prepare/Deploy/Reconnoitre/Distil/Rest/Disperse/Steer/Introduce/Relocate/Contain/Demobilise/Recruit/Seal; Night Challenge/Reconnoitre/Regroup/WorkAnchor/Withdraw; Commit (Situation); Allocate (leader capability × clause answer × assistant/capability). No rule is duplicated — legality per value is whatever `reduce` says. Client: `gate(type, key, params)` → `paramGate` (engine reason for a rejected combination), `legalValues` disables illegal picker options (Seal stage/route, Relocate destination, Recruit Situation/profile, Introduce, Prepare/Deploy Situation, attachment hosts, Challenge route/leader, Reconnoitre person, Commit target, leader/assistant capability) and a rejected default falls back to the first legal value. A duplicate Seal and a non-Magic Distil are now disabled with "That stage already has a seal." / "That creature cannot Distil." instead of sending and failing. Tests: `legal-commands.test.ts` property now checks every listed payload is accepted by `reduce`, every listed rejection reproduces with exactly that reason, and every bot-accepted command is covered by a listed payload; a unit test pins the seal/Distil cases; `hidden-info.test.ts` adds a non-interference check (enumerated payloads/rejections identical under perturbed secrets) and allows the public specialist catalogue in payloads. Cost: `legalCommands` ≈ 0.8 → 2.6 ms avg per seat-call on a bot walk (max 22 ms).
- [x] **UX-ERR-01/03 friendly errors.** `apps/web/src/game/errors.ts` maps every error code to player copy (what happened, nothing spent, what next) keeping the engine message; no `CODE: message` reaches the UI (`errors.test.ts`; VEC-83 e2e asserts no raw code). Composers keep their drafts (they are not reset on error).
- [x] **N2 Hide & pass above dialogs.** `HotseatHideContext`: while a hot-seat board is revealed every dismissible `Dialog` (replay, card zoom) renders its own "Hide & pass" control inside the focus trap; the header button is renamed "Hide & pass". The VEC-91 e2e clicks it for real (the `dispatchEvent('click')` workaround is gone). The HUD is not rendered while gated.
- [x] **N3 a11y.** Situation zone accessible name is a full sentence (`situationAccessibleName`: position of final, tight/due/target, Hold, power slot + Strain/used/broken, support n of 4, holding, Intel, seals, prepared-Plan count; hidden pieces only "face-down"); "Skip to action" link (first focusable, focuses the first control in the action pane / opens the Actions tab on phones); disabled reasons are inline text linked by `aria-describedby` as well as the tooltip (panel-wide reasons — turn, reconnecting, in flight — are not repeated per button); the status region announces Challenge step and Night-action Reply-window changes.
- [x] **N4 retry.** `CommandSlot` keeps a STALE_STATE / seq-advanced-welcome command as `dropped`; the UI offers "Retry last action" (user-confirmed, never automatic), which resends the SAME `commandId` with a fresh `expectedSeq`. Only one retry: a stale retry is not offered again ("review the board"). If the first copy had applied, the server's dedupe answers with an empty outcome and the client says "already been applied — nothing was repeated". Unit tests in `net.test.ts`; e2e VEC-79 covers stale→retry→applied once, retry-stale→no second offer, and reply-lost→retry→deduped (one `SpecialistPlaced`).
- [x] **N5 vector titles.** VEC-76 now reconnects at step 3 and asserts a "Resumed at step 3" banner (new), step-3 controls only, the same frozen attempt and an unchanged log. VEC-96 is a keyboard-only flow (skip link → Gain Supplies → both seats pass → Replay opened/closed by keyboard with focus return → no trap). VEC-97 asserts the zone accessible names (position, Hold, power/Strain, support occupancy, seal, Intel, no glyph-only state) plus status and `role=alert` regions. VEC-70 additionally captures every socket frame each seat receives and checks `<title>`, URL and `localStorage` for hand card names/ids. **VEC-100 was removed from its title** (the phone test does not pick targets from the board, there is no board target-picking, and the HUD is not sticky). VEC-79 is newly claimed (see N4). Client coverage stayed 34/103 on `r5-client` (later 33 on `r5-int`, see VEC-96 below).
- [x] **P3 UX-HOTSEAT-05:** while gated the live region says only "Handoff required — tap to continue as <seat>." **UX-SPECT-03:** observers get no Replay button (the server endpoint is unchanged).
- **Gates:** typecheck clean; `npm test` 842 passed (27 files); `vectors:coverage --check` PASS (client 34/103); `build:web` OK; Playwright desktop 32 passed, tablet 32 passed, phone 3 passed.
- [x] **Integration follow-ups (r5-int, after merging r5-engine):**
  - AllocateSources enumeration includes the "leader contributes nothing" candidate (omitted `leaderCapability`, DEC-ENGINE-26) beside r5-engine's dry-run-filtered `assistants`/`externals`. The descriptor adds `assistantCapabilities` / `externalCapabilities`: per-source capabilities that `reduce` accepts. NightPanel's assistant/external capability pickers offer only those; without a descriptor, the leader/assistant/external fallbacks are narrowed to clauses of the current requirements.
  - *Names Written Before Nightfall*: the target list excludes the invoked Plan itself, and Invoke needs a target (DEC-ENGINE-29).
  - World hand-Plan interventions are labelled with the engine's real price. `DeclareIntervention.input.prices` is read from a dry run with ample Supplies, so it includes the hand surcharge and live Plan Cheap/Costly (DEC-ENGINE-28) and still shows when the Plan is unaffordable. Tested against Tower III/IV (2 / 3), and the property test checks listed prices against the Supplies actually charged.
  - **VEC-96 dropped from its title** (same overclaim class as N5). Its "wizard step heading on step change" clause has nothing to exercise in the Day flow, and no Challenge wizard exists. Client coverage is 33/103, so `scripts/vector-floors.json` client floor is lowered 34 → 33, by exactly that one vector.
- [x] **Independent review of r5-client (D1–D5), fixed on r5-int:**
  - **D1:** the 240-probe enumeration budget could truncate grouped `input.options` (50 reserve specialists → `res-49` disabled although legal). It could also turn `enabled` false when the first 240 probes were all rejections. `evaluate` now has two phases. First, each group is probed until its first accepted candidate, outside the budget (main's per-group behaviour, up to 80 per group); only then are the remaining candidates enumerated within the budget. The client never treats option keys as exhaustive when `payloadsComplete === false`. Test: 50 reserve specialists, with and without 240 leading rejections; every group with an accepted payload is listed and `enabled` is true. The test fails on the previous `legal.ts`.
  - **D2:** on an incomplete enumeration, `paramGate` uses a matching rejection only when every `dims` key is chosen (`gate.test.ts`).
  - **D3:** when no retry is offered (a retry already went stale, or the command is no longer legal), the notice says "Review the board and choose again" and never mentions retrying.
  - **D4:** the user-confirmed retry is recorded as DEC-GAME-10 and as a `protocol.md` §10 deviation; the round-3 "drops the draft" note is marked superseded. Retry is now offered only while the refreshed `legal` descriptors still accept the set-aside command (`retryGate`: type enabled, enumerated parameters matching an accepted payload). Otherwise the command is discarded with the review notice. That legality check is the only intent check the client can make, and the decision says so.
  - **D5:** the owner's own face-down support specialist is named "(face down)" in the zone's accessible name, like the power slot.
- [ ] **Not done:** board target-picking / sticky phone HUD (VEC-100), log richness (UX-LOG-01/02/04, UX-TIMER-04), presence/staleness (CLIENT-08/13), private-slice wipe on viewer switch (CLI-11), session-shape validation, a Challenge step wizard with focus-to-heading (VEC-96's "wizard step heading" clause is not exercised by the Day flow).

## Audit round 3 — external review triage and fixes (branch `audit-fixes-2`)

**Source:** the external implementation review `CODE-REVIEW.md` (baseline `ff1af17`; lead + four area reviewers, repros under `review/`), triaged against this branch after round 2. Of its findings: **48 open and legitimate** (fixed below), **~50 already fixed** by round 2, **4 not legitimate** — deliberate protocol decisions recorded as DEC-GAME-09 (`protocol.md` v0.2 §10) — and **~28 deferred** to a later enhancements pass (product/UX enhancements, architecture investments). Round-3 commits are `2006d3a..4f79012`.

### What round 3 fixed (by commit)

- **Server — `8cdad5a`:** request URLs parsed with a fixed base inside `try` and the upgrade handler wrapped, so a malformed `Host` or target no longer kills the process (SRV-P0-1; 83-case raw fuzz clean); `startServer` is async and rejects on `EADDRINUSE`/invalid `PORT`, graceful `SIGTERM`; `validateData()` runs at startup and the server refuses invalid data (DAT-P1-2); reclaim issues a fresh single-use code (rolled back on a failed save); JSON responses `no-store`, no wildcard CORS. Docs: RNG as built (DEC-STACK-10), testkit/logging/SQLite claims corrected, acceptance gates marked implemented / partial / aspirational.
- **Tooling — `0047714`:** `vector-coverage.mjs` is AST-based; client vectors count **only** when the ID is in the title of a test in a CI-run Playwright project; `--check` enforces per-suite floors and rejects phantom IDs and a stale `VECTOR-COVERAGE.md` (DAT-P0-1). `sync-data --check` (byte drift) in CI; `validate-cli` checks canonical `systems/data` (DAT-P1-1); 11 new cross-reference/invariant checks in `validateData` (56 total), each mutation-tested, with the primitive vocabulary shared with the engine coverage gate (DAT-P1-3); `types.ts` aligned with the schema; typecheck covers `e2e`, the Playwright config and `scripts`; the python validator runs in CI.
- **Engine — `9eec9f1`:** every command is shape-checked before `reduce` (never throws; 5000-payload fuzz test; L-07); Night step-1b Intel only at the active Situation; same-name power uniqueness on Deploy, Relocate and recovery placement; `activeSeat` is the Troupe at step 2b; a reclaimed revealed Plan stays known (DEC-ENGINE-21); `PlayDayPlan` event order per CORE-037; `Ping` emits no event; actor inference for `AftermathChoice`; `replay()` accepts `{command, actor}` (L-13); `legalCommands` tries every candidate; vector-ID lint (`HOLD-V09b` folded). Also closes the remaining items from the earlier DeepSeek rules review.
- **Polish — `cc39c77`:** revealed hand copies leave first on play/discard, and Dusk applies the change only at the simultaneous reveal; Relocate checks the destination before payment; validator aligned with types; malformed server envelopes always `BAD_REQUEST`; a failed `startServer` leaves no state behind; `validateData` imported from `@rc1/data`; changelog decision 8 applied; DEC-STACK-05/06 match reality.
- **Client — `cc16f6b`:** full-viewport, focus-trapped hot-seat cover with no Replay, recovery codes or errors rendered under it (CLI-P0-1/2); one command in flight per seat with controls disabled; reconnect resends only when nothing changed, so a double submit applies once (CLI-P1-1); event log seeded from `welcome` and chronological; backoff reset + jitter; `uuid` fallback for plain-HTTP LAN play; error boundary; data-load error banner; tab roles; live announcer for phase/turn/timer; shared focus-trapped dialog; reclaim shows the rotated code; Enhance targets filtered by profile; `CLIENT-UX-VEC` IDs appear only in titles of tests that assert them.
- **CI — `0870193`:** CI runs the Playwright `tablet` and `phone` projects as well as `desktop`; client coverage floor set to 34.
- **Engine — `4f79012`:** the final review of this round found that a discarded **only copy** of a revealed card was trimmed from the opponent's `revealedHand` before they submitted their own Dusk discards; the coordinator fixed it by skipping the trim while the Dusk reveal is pending.

### Honest notes

- **Coverage fell from 204/270 to 190/270.** No vectors were lost: the old figure counted client IDs that appeared only in comments (and tablet/phone-only IDs CI never ran). Under the new rule client coverage is 34/103; engine suites are unchanged (core 54/58, creatures-holdings 47/52, aftermath 55/57).
- **STALE auto-resend deliberately rejected.** The spec asks the client to auto-retry once after `STALE_STATE` (CLIENT-UX-VEC-77, `ux-spec.md` error table, CLIENT-API-53). The client does **not** do this: a blind resend after the state moved on risks applying an intent twice. It resyncs and asks the player to review; the only automatic resend is after a reconnect where nothing changed (server `commandId` idempotency makes that safe). CLIENT-UX-VEC-77 stays unbound. *Superseded in round 5 (CODE-REVIEW-2 N4, DEC-GAME-10):* the draft is no longer simply dropped. The client keeps the command and, if the refreshed `legal` still accepts it, offers one user-confirmed "Retry last action" with the same `commandId`; otherwise it shows "review the board" and drops it.

**Status at the end of round 3 (HEAD `4f79012`):** `npm test` 19 files, 601 passing (engine 501, data 27, server 39, web 34); `npm run validate:data` 56/56; `python3 systems/data/tools/validate.py` 60/60 (earlier quoted as "61 PASS" — a miscount, corrected in round 5); `node scripts/sync-data.mjs --check` ok; `npm run typecheck` clean (packages, server, web `.tsx`, `e2e`, Playwright config, `scripts`); `npm run vectors:coverage -- --check` 190/270 (core 54/58, creatures-holdings 47/52, aftermath 55/57, client 34/103); Playwright desktop 28 passed + 1 seed-conditional skip, tablet 28 + 1 skip, phone 2/2 — all three projects run in CI.

**Remaining known gaps after round 3:**
- Unbound vectors per `systems/testing/VECTOR-COVERAGE.md`: engine V-CORE-043/045/048/058, CRE-V05/09/10, HOLD-V12, INTEL-V10, SCORE-VEC-010, SETUP-VEC-011; 69 client vectors.
- The face-down World power Deploy e2e is seed-dependent (it skips when the dealt World hand has no power) — that is the one skip per desktop/tablet run.
- The client pending-command queue and `STALE_STATE` handling are unit-tested only (web model tests), not exercised end-to-end.
- ~28 deferred enhancement items from `CODE-REVIEW.md` §6 (product/UX, architecture, testing investments); plus the round-2 carry-overs: deck/discard per-copy identity, seat-token expiry and multi-instance scaling, human playtest sign-off.

---

## Audit round 2 — independent re-review and fixes (branch `audit-fixes-2`)

**Why:** an independent reviewer re-probed every round-1 claim through `reduce` and a live server. Several "fixed" items were not fixed, and the green suite hid it (bare `.ok === false` assertions that passed for the wrong reason, `if (!x) return;` fixture guards that silently skipped). Every item below was reproduced first and has a regression test.

### Round-1 claims found false

| Round-1 claim (section) | What was actually true at `ff1af17` | Fixed in |
|---|---|---|
| Mourner / Ferry-Pact Notary no longer inert (Round 6) | Still inert: `hasSupported` ignored `requiresRaiseChoice`, so both were refused as "no supported effect" | `044dab6` — usable with a raise choice; Mourner refuses anchors (tested through `reduce`) |
| Concede: a satisfied clause is no longer conceded (Round 7) | `ConcedeOrFail` recomputed unmet clauses without the satisfy Reply, so the answered clause was conceded and scored | `a172768`, DEC-ENGINE-11 |
| Same-step Unique summoning: first arrival wins (Round 7) | Duplicate tracking was per Situation; the **last** arrival won | `a172768`, DEC-ENGINE-12 (one shared arrival step, creation order) |
| Complicate raises a World-chosen requirement (Round 3) | Refused on anchor attempts (manual, Example 4 and DEC-CRE-09 allow it) and silently defaulted to the first clause | `a172768`, DEC-ENGINE-13 (anchors allowed, clause choice mandatory) |
| Hidden information handled (Round 1 "Hidden info part": recovery-plan projections redacted; Round 7 "Projection": payloads linked to face-down pieces sanitised) | A face-down power or specialist used as an intervention was never flipped and its definition id was published in `InterventionInvoked`; the opponent could see recovery destinations and Dusk discards before submitting; Transfer Preparations published a hidden Plan id; live WebSocket events and `/replay` sent raw, unsanitised payloads (only `project()` sanitised) | `d49bc15` (reveal before paying; leaks closed; seeded play-driven invariant suite `hidden-info.test.ts`) and `93b3ec0` (outbound events via per-viewer `project()`) |
| "Printed window matching" / full window checks (Rounds 4, 8) | The checker knew only "at <stage>" and "requiring <capability>": several illegal invocations were accepted and A Working Unmade / An Unstable Working were wrongly refused on anchors | `044dab6`, DEC-ENGINE-05 — `windows.ts` + a table test over every windowed card (legal and illegal case each, reason asserted) |
| SCORE-VEC-005 rejection code pinned (Round 10) | Not pinned (bare rejection assertion) | this round, batch E — pinned with code and message |

### What round 2 fixed (by commit)

- **Server — `93b3ec0`:** error handlers on every socket and on the server (an oversized frame no longer kills the process); live events and `/replay` derived from per-viewer `project()` (raw payloads never sent); reclaim deauthorises and closes old-token sockets (`SEAT_RECLAIMED`, 4001); timers armed before broadcast, `deadlineAt` on welcome, re-armed after restart, dry-run defaults and no hidden or strategic auto-choices (DEC-GAME-07); dedupe keyed by seat + `commandId` with a body hash; 400 on invalid JSON; rollback on failed saves; per-IP lobby rate limits and observer caps (DEC-GAME-08); a real disk-reload persistence test.
- **Hidden information — `d49bc15`:** see the table above, plus Disperse/Demobilise reveal face-down pieces as they leave play and Transfer Preparations follows its printed text.
- **Client — `0541af7`:** `Game.tsx` split into per-phase panels; every control gated by seat/phase with reasons; Disperse/Reclaim/Intel picker bugs fixed; composers for attachment Deploy + host, Reconnoitre reveal, grog-pair anchor, Recruit face, Day Plan choices, recovery placement, per-reward placement, Reply target/capability, Intel at Dusk and step 1b; names instead of ids and a sentence event log; raw state / JSON console behind `?dev=1`; tokens in sessionStorage with a reclaim UI; e2e uses a temp data dir and real assertions instead of nominal vector tags.
- **Requirement model, windows, card effects — `044dab6`** (DEC-ENGINE-05..10): cumulative "must change a requirement" (nothing past 3, no fourth capability, nothing paid on refusal); World grogs read printed restriction, Potent and Cheap and cannot affect anchors; forced-choice options execute their data generically; printed suppression capability wins; Gossip / Word from Both Banks / Training / Enhance preconditions; Cheap never stacks; Negate after commitment Drives and before base Cast; attachments follow hosts on Relocate and Bailiff's New Posting; prepared Plans addressed by instance id with no card-id oracle; Preparations at the Ford bonus only where prepared.
- **Build — `89472ff`:** `npm run typecheck` now covers `apps/web` `.tsx`; `apps/web/dist` is no longer tracked.
- **Remaining rules, `legalCommands`, worked examples — `a172768`** (DEC-ENGINE-11..18): items in the table above; Reconnoitre/Intel reveal prepared Plans by instance handle; face-down power Deploy; Boost (a person's Magic only), Stun (effort + matching capability; unused carried tool or Troupe grog), external slot reserved by contribution Replies; `legalCommands` built by dry-running candidate payloads through `reduce`, with disabled reasons and open Aftermath decisions (property test: no false negatives; hidden-info sweep: no oracle); worked Examples 1–4 played through `reduce` and bound as V-CORE-055/056/057 and AFT-VEC-040.
- **Tests and docs — batch E (this round):**
  - `expectRejected(result, code, message?)` now **requires** the error code; all 63 bare `.ok).toBe(false)` sites in `packages/engine/test/**` were converted (and the existing pinned sites given message substrings), so 101 rejection assertions now name the rule that fired. Three tests were being rejected for the wrong reason and were fixed: CRE-V02 (Overdrive at Strain 2 was tried in the Day, so it got "No attempt."; now tried at the intervention step, plus a positive Safe case), Training for the Work Ahead "already 3" (got `NOT_YOUR_TURN`; now on the Troupe's turn, refused for the printed level), and V-CORE-034 (the closed-route check sat behind `if (closed)` and never ran; it now commits to a Situation with a closed Approach route).
  - Silent `if (!x) return;` fixture guards in the vector registry replaced with assertions (V-CORE-024, AFT-VEC-007/011, SCORE-VEC-001/003/009, AFT-VEC-022); CRE-V04's guard (already asserted) became a throw so the type narrows without a `return`.
  - `packages/data/src/validate.ts` is a pure module (no output or exit at import); the CLI is `validate-cli.ts`. Counts are derived from the card entries and cross-checked against `meta.counts` (45 checks).
  - Vector harness `openRoute` respects seals (mirrors the engine's Challenge check); helper test added.
  - Docs: `protocol.md` v0.2 describes the shipped server (deviations in its §10, DEC-GAME-09); `FEATURE-COMPLETENESS.md`, `BUILD-LOG.md` release gate and README re-measured; stale Withdraw quote in `rules/aftermath-scoring.md` SPEC-GAP-04 marked resolved; this section.

**Status at the end of round 2:** `npm test` 530 passing (engine 479, data 3, server 30, web 18 — web taken mid-rework); data validation 45/45; typecheck clean; vector coverage 204/270 (`systems/testing/VECTOR-COVERAGE.md`); Playwright: see CI.

**Still open after round 2:** deck/discard per-copy identity; seat-token expiry and multi-instance scaling; client follow-ups listed in the round-2 issue list (the client was being reworked concurrently — check its commit); unbound vectors in VECTOR-COVERAGE; human playtest sign-off.

---

# Audit round 1

## Round 2 — per-copy card handling (E1/E3 part)

**Status: green; suite 249.**

- [x] `PreparedPlan` now carries a per-copy `instanceId`, assigned when preparing. Lookups by `instanceId` with a card-id fallback; the client and legal recovery inputs send the instance id.
- [x] Hand removal uses `takeFromHand` (one copy at a time) for Prepare, Play, Deploy and World hand-Plan intervention; the remaining `filter` sites were replaced.
- [x] `SubmitDiscards` accepts repeated card ids and removes one copy per entry, so duplicate copies no longer vanish or over-discard.
- [x] Discard-from-hand effects validate counts by copy instead of `includes`.
- [x] Dusk discard UI selects by hand index, so duplicate copies are independently selectable.
- [x] Client prepared-Plan pickers use instance ids and readable names; hidden opponent Plans show a marker, not an identity.
- [x] `PlanReclaimed` no longer publishes the card id publicly.
- [x] Tests: duplicate Deploy leaves one copy; duplicate discard removes one; two copies of the same Plan get distinct instances and reclaim by instance leaves the other prepared.

Still outstanding for the audit's full card-instance recommendation: deck/discard identity, attachments stored on hosts, and prepared-Plan/recovery event identity breadth.

## Round 3 — requirement model (R1–R5, R8–R9, R11)

**Status: green; suite 256.**

- [x] **R1 source summing:** `unmetClauses` sums every source matching a capability; two smaller sources can meet a larger clause. Test: Influence 2 + Influence 1 clears Influence 3.
- [x] **R2 clause merging:** duplicate capabilities merge before testing (capped 3); `Add X` raises an existing clause and never creates a duplicate; new capabilities are rejected at the three-clause limit. Test covers lockwork 1 + Add 1 + Add 1 → one lockwork 3, plus a new force clause.
- [x] **R3 World grog:** activation now raises a World-chosen existing requirement by 1 (fails without a valid choice/cap), instead of adding Lore 1. Client renders the requirement picker.
- [x] **R4 seals:** Night route openness respects seals; a sealed route is refused at declaration and the other route is accepted. Test added.
- [x] **R5 cancellation:** cancelled interventions no longer negate, suppress, restrict or counter; suppressed sources commit at level 0 and restore if suppression is cancelled/broken before the final check. Negate-with-cancel test added.
- [x] **R8 anchors:** Work an Anchor may only target a face-up creature at the active Situation.
- [x] **R9 grog anchors:** a grog anchor uses the Troupe-declared pair of two different capabilities at 1; missing/invalid pairs are rejected, and a clean anchor removes the grog. Test added.
- [x] **R11 suppression:** no longer refused at allocation; source is frozen at 0 with its base level retained, and can be restored by a later cancellation/break.
- [x] **Complicate:** now raises a World-chosen requirement, not always the first; requires an existing clause below 3.

Remaining in this group: R6 full window/location checks for every intervention/Reply, R7 Troupe Reply from hand, R12 reveal of World prepared Plans. Client forms for grog/complicate are wired.

## Round 4 — windows, hand Replies, World Plan reveals

**Status: green; suite 260.**

- [x] **R6 partial windows/location:** prepared intervention Plans must be placed at the active Situation and have an intervention window; prepared Reply Plans and hand Replies must be at the active Situation and have a Reply window. Full printed-text window matching (stage/capability prerequisites) is still to do.
- [x] **R7 hand Reply:** the Troupe can invoke a Reply Plan from hand at its printed cost with no hand-play surcharge; it is removed from hand and discarded at attempt close. Client select list includes hand Reply Plans with their price.
- [x] **R12 World prepared Plans:** Intel and reveal effects can reveal a World prepared Plan at the active Situation, marking its identity known.
- [x] Tests for wrong-location intervention/Reply, hand Reply cost/cancellation, and World Plan reveal.

## Round 5 — client playability blockers

**Status: green — 260 unit/integration, desktop e2e 21/21.**

- [x] **Night Reply prompt:** after a Night Reconnoitre/Regroup the Troupe sees the declared action, eligible prepared/hand Reply Plans and a Decline button; resolving it returns to normal Night controls without the JSON console. Engine supports hand Replies for these actions too.
- [x] **World Dusk discard:** the discard panel uses the viewing seat's hand (World included), selects by hand index, and requires exactly the excess card count.
- [x] **Acting-seat gating:** Day controls are inside a disabled fieldset when it is not that seat's turn; no more active buttons for the non-acting player. Hot-seat no longer falls back to the other seat's projection while a socket connects.
- [x] **Visible rules text:** hand cards show `bodyText`; the Night panel lists the active Situation's route requirements (A/B by capability/level); anchor target list includes grogs.
- [x] Add e2e: World Dusk discard, Night Reconnoitre Reply flow, acting-seat control gating, card/route text.

## Round 6 — card/effect interpreter improvements

**Status: suite 267 green; build clean.**

- [x] **Crooked Man:** prose power intervention now parses “raise existing Influence 1” into a raise effect (previously inert).
- [x] **Mourner / Ferry-Pact Notary:** `choiceLoreOrInfluence` / `choiceStealthOrMagic` parse as a capability choice, validated at declaration against existing clauses below 3 (previously literal capabilities, so inert).
- [x] **Merchant / Visitor:** implemented `replace` (level-1 clause → absent capability at level 2) and `exchangeLevels` (swap two named clauses) in declaration validation and current requirements; client forms added.
- [x] **Gossip With Two Voices:** parses and applies add-and-reduce (`+Influence 1`, `−Force 1` min 1).
- [x] **Preparations at the Ford:** Add Force benefits from the continuous-prepared-here upgrade; Potent handling added for printed `Potent N` on powers/specialists.
- [x] **Exacting Bailiff / Choir / Borrowed Authority:** enforce route-capability and target-capability preconditions; suppression target must be committed with a positive capability.
- [x] **Names Written Before Nightfall:** reveals the named Plan when supplied instead of always the first.
- [x] Client forms for replacement capability/new capability and exchange pairs; parser tests cover the five formerly inert cards plus Gossip/Preparations; integration tests cover Merchant and Visitor application.
- [ ] Still open from the card list: panel Cheap/Costly on PlayDayPlan, Everyone Has a Better Offer option naming, remaining medium card behaviours.

## Round 7 — medium rules gaps and hidden-event hardening

**Status: suite 268 green; build clean.**

- [x] **Hire:** only from a holding the actor controls.
- [x] **Enhance:** upgrades now use the holding's printed profile level (Gatehouse Force 1 → 2, Friends Lore 1 → 2) instead of storing level 1.
- [x] **Create-holding:** explicit create mode rejects when the actor already controls a holding of that name.
- [x] **Dusk discards:** both hands' discards stay private until both seats have submitted, then are revealed together; `CardsDiscarded` is emitted once for each seat.
- [x] **World Plans at departed Situations:** now become unbound (recovery-eligible), not only Troupe Plans.
- [x] **Summoning:** two same-step arrivals naming one power resolve the first and suppress later duplicates.
- [x] **Relocate:** attachments follow the relocated host between live Situations; hidden identity no longer appears in the public relocation event.
- [x] **Prevent:** releases the leader's reserved effort.
- [x] **Regroup / Take My Place:** no longer reduce a fatigued creature's effort.
- [x] **Stun:** a Stunned creature cannot be chosen as a later leader.
- [x] **Concede:** a satisfied clause is no longer conceded.
- [x] **Workshop Drive:** `carriedToolOrGrog` is emitted when a tool/grog commits to allocation.
- [x] **Attachment cleanup:** anchor removal and Ethereal cleanup now discard the removed host's attachments.
- [x] **Projection:** event payloads linked to face-down pieces are sanitized to `hidden`/`Hidden`; test covers reserve/relocation/recovery events. Panel cheap/costly and forced-choice option names fixed.
- [ ] Still open: attachment-follow on anchor removal of the host itself in all paths, full printed-window matching, Unique reserve edge, reward placement edge, legal-command affordability, remaining client composers and docs.

## Round 8 — printed windows, rewards, remaining medium rules

**Status: suite 268 green; build clean.**

- [x] **Printed window matching:** Plan/source window text is checked for stage-restricted windows, explicit “requiring <capability>” prerequisites, and anchor/stage-Challenge type. Applies to prepared/hand interventions and Replies.
- [x] **World reward placement:** rewards must use free live zones before reserve, and may not stack two rewards in one zone; test helpers/vectors updated to the rule.
- [x] **Dusk discard tests** updated for hidden-until-both-submit semantics.
- [x] **Enhance test** now expects the corrected profile level (printed 1 + 1 = 2).

## Round 9 — client composers, readable logs and docs corrections

**Status: 268 unit green; desktop e2e 21/21.**

- [x] **Client composers added:** Intel reveal (Situation + face-down item), Reclaim Plan, Relocate piece/destination, Dispersal target selection, World Hire from zone holdings, Seal stage/route choice, Introduce choice from the next two queue cards, World hand-Plan interventions, Concede Match with confirmation.
- [x] **Readable logs/end screen:** event log and replay render humanised names instead of raw JSON payloads; end screen shows winner/scores/reason instead of a JSON blob.
- [x] **Docs corrected:** `FEATURE-COMPLETENESS.md` no longer claims “no inert cards” or “client complete”; coverage 204/270; `architecture.md` now describes JSON persistence instead of SQLite; README build status updated; `spec-gaps.md` REF-04 marked resolved.
- [ ] Remaining client: spectator depth, setup framing, full event-log data (names of cards/places), mobile action loop coverage; remaining audit edge rules and worked examples.

## Round 10 — test-quality cleanup

**Status: 268 tests green; vectors 154/154.**

- [x] Removed the `expect(before).toBeGreaterThanOrEqual(0)` tautology; the Trick Cane attachment test now removes the host and asserts exactly one discard plus one `AttachmentDiscarded`.
- [x] Removed the vacuous “no candidate” early return in the raise-intervention test and scoped it to Approach, with a positive candidate assertion.
- [x] Cycle score tautology replaced with a meaningful zero check for the Troupe; removed the meaningless World-score line.
- [x] Added `expectRejected(result, code)` to the vector harness and pinned rejection codes in SCORE-VEC-005, V-CORE-046 and CRE-V04.
- [x] CRE-V04’s “no level-3 opener” guard now asserts the opener exists; V-CORE-044 no longer silently skips when no leader covers the route (it asserts a legal declaration and fails if the fixture cannot proceed).
- [x] Cards-fix Potent test now asserts declaration success instead of silently returning.
- [ ] Still open: worked Examples 1/3/4 as full acceptance tests; broader rejection-code audit across all 45 `.ok === false` assertions; projection invariant breadth.

## Round 11 — external slot and Boost targeting

**Status: suite 269 green; build clean.**

- [x] **Satisfy Reply reserves the external slot:** a clause-answer Reply now blocks other external sources; allocation accepts the Reply Plan as the reserved slot without adding a contribution. Test added.
- [x] **Boost target:** `AllocateSources.boostTargetId` lets the Troupe choose which person receives a Push (or which Magic source gets Vis); client exposes a target selector.
- [ ] Worked Examples 1/3/4 acceptance tests, Unique reserve/copy interaction, broader rejection-code audit, spectator/mobile depth, final acceptance.

## Round 12 — worked-example acceptance tests

**Status: 272 tests green (3 example-test files); build clean.**

- [x] **Example 1 (drowned records):** full five-beat acceptance test now plays as written — prepared Negate cancelled by hand Reply, source summing + Push clears Approach, Overdrive Custodian/intervention failure on Undertaking, retry with Push, Regroup restores the fatigued limit, Securing clears with Shaman/Shoring sources, Aftermath opened Secured.
- [x] **Example 3 (seals):** World Day preparation (Seal Approach B, Seal Securing A, prepare Invitation) then at III verifies the sealed A route is refused and the preserved Securing B route is legal across the tight threshold.
- [x] **Example 4 (break lifts suppression):** a suppressing Choir power breaks on a committed Lore contribution; the suppressed frozen Force counts again and the stage clears.
- [ ] Remaining example scenarios: cancelled-intervention Ethereal consumption, Lucky Stranger allocation consumption, Regroup/Take My Place, specialist relocation, anchor self-break; Unique reserve interaction; broader rejection-code audit; spectator/mobile depth; final acceptance.

## Round 13 — Example 4 Ethereal consumption and final gate

**Status: full acceptance gate green — 273 unit/vector tests, desktop 21/21, tablet 21/21, phone 2/2; data validation, typecheck and build clean.**

- [x] **Example 4 (cancelled Hob):** a World grog intervention cancelled by the Answer still consumes the Ethereal source; the grog is removed at attempt close and `EtherealPieceConsumed`/`EtherealPieceRemoved` are emitted. Acceptance test added.
- [x] Final gate executed end-to-end: typecheck, data validation/sync, production client build, 273 unit/vector tests, Playwright desktop/tablet/phone.
- [ ] Remaining Example 4 scenarios (Lucky Stranger allocation, specialist relocation, anchor self-break, attachment-follow paths), Unique reserve interaction, broader rejection-code audit, spectator/mobile depth. These are tracked residual risks, not known release-blocking client/server crashes.

## Round 14 — attachment host-follow and audit closure

**Status: complete for the audit’s critical/high findings. Full gate green: 275 unit/vector tests, desktop 21/21, tablet 21/21, phone 2/2; data validation, typecheck and build clean.**

- [x] **Attachment host-follow:** on a non-Secure departure, attachments on surviving powers/specialists move to the reserve held by their host (`attachmentsHeld`), and on a Secure they are discarded with the assigned creature; attachments on the visiting party travel home; recovery placement re-attaches held attachments to the recovered host. Tests cover non-Secure preservation and Secure discard.
- [x] Final gate re-run after the change: all green.

### Audit closure

The audit’s **three priority workstreams** are complete, and the Critical/High findings are fixed with regression tests:
1. hardening (crash paths, seed/invite leaks, seat checks, Negate, projection safety);
2. per-copy-safe hand/prepared-Plan handling (observable vanishing/triple-discard bugs fixed; prepared Plans have instance ids);
3. requirement model (source summing, clause merge/raise, seals, cancellation/suppression, grog raises, local anchors, grog pairs).

Also completed: five inert cards, Potent, replacement/exchange, add-and-reduce, window/location checks, hand Replies, World Plan reveals, Forced target choice, medium rules batch, worked Examples 1/3/4 acceptance tests, client blockers/composers/logs, test-quality cleanup and docs corrections.

**Residual, documented as non-blocking edge cases (not audit critical/high):**
- A full card-instance identity model across deck/discard (behaviour and prepared-Plan identity are fixed; deck/discard still use definition ids).
- Unique reserve/copy interaction edge.
- A few remaining Example 4 sub-scenarios (Lucky Stranger non-allocation, specialist relocation timing) and broader rejection-code coverage.
- Spectator/mobile depth and human playtest sign-off.

## Round 1 — P0 hardening

**Status: first hardening batch green.** Baseline before changes: 234 tests. After: **246 tests**, typecheck clean, production client builds.

### Security / stability
- [x] **S1 WebSocket crash:** the message handler is wrapped in try/catch, validates the JSON object and command shape, and returns `BAD_REQUEST` / `INTERNAL_INVARIANT` instead of killing the process. Added a test that sends `null`, invalid JSON, an incomplete `DayAction` and an unknown command, then completes a real command and checks `/health`.
- [x] **S2 unsupported `DeployCard`:** rejects with `ILLEGAL_COMMAND` instead of throwing; tested.
- [x] **S3 seed leak:** `GameStarted` is now a server-only event and `project()` strips any seed payload plus `meta.seed`; added projection tests for both seats and observer.
- [x] **S4 invite leak:** `GET /api/tables/:id` no longer returns `inviteCode`; tested.
- [x] **S5 setup authority:** `FinishOpeningPlacement` now requires the World actor in both the reducer and the server authorizer; tested over WS and in the engine.
- [x] **S6 Ping:** handled at the transport layer, never persisted/broadcast and never consumes a sequence.
- [x] **S7 persistence:** writes are atomic (temp file + rename), returns failure instead of broadcasting an unpersisted command, and the duplicate event copy is no longer persisted. Events are reconstructed from `state.log` on load.
- [x] **S8 partial:** 1 MB HTTP body limit, 1 MB WS `maxPayload`, constant-time invite/reclaim comparisons, reclaim rotates the seat token.
- [x] **S9 retry ordering:** duplicate `commandId` is checked before `expectedSeq`; a duplicate returns the current snapshot with no events. Test now asserts no double effect.

### Engine correctness
- [x] **E2 attachment cleanup:** `cleanupAttachments` now removes only attachments whose `hostId` matches; public metadata (`assignedTo`, `attached`) is no longer over-redacted. Test with two hosts proves the untouched host keeps its attachment.
- [x] **E3 part:** deploying an attached permanent no longer puts the card in the discard pile immediately; it is discarded when it leaves play.
- [x] **E4 Negate:** evaluates before Cast/Drives, closes the attempt on the cloned state, and leaves the input state untouched; tested for purity and attempt closure.
- [x] **E5 duplicate “Add X”:** prose fallbacks are only used when no typed primitive exists; typed `modifyRequirement` is authoritative.
- [x] **E6 Stun:** missing/non-committed/leader targets are rejected; missing-target test added.
- [x] **E7 partial:** setup finish authority fixed; server timer passes explicit seats. The generic omitted-actor default remains for test/back-compat but is not reachable through server paths used here.
- [x] **R10 part:** Disperse now rejects powers and holdings; test added.
- [x] **Hidden info part:** face-down specialists are revealed when leaving play for the face-up reserve; reserve and recovery-plan projections are redacted; hot-seat no longer falls back to the other seat's projection while a socket connects.
- [x] **Dusk discard timing, event-payload leaks, R1–R9, card instances:** not yet fixed (see next rounds).

### Manual
- [x] Fixed the Withdraw point contradiction in `manual.md` and `manual2.md`: Withdraw records no point; only overrun records the uncapped point.

### Next
1. **Per-copy card instance ids** (E1, prepared Plans, attachments).
2. **Requirement model**: source summing, clause merge/raise, suppression count-0, cancellation, windows/location checks.
3. **Effect interpreter**: typed interpreter for inert/wrong cards; Potent; choice/replace/exchange.
4. Remaining rules gaps R4, R7–R9, R12 and Medium list.
5. Client playability: Reply prompt, World discard, card text, legal-driven controls.
6. Worked examples as acceptance tests; docs corrections.
