# Night Over Wernford RC1.0 — second implementation review

**Date:** 2026-11-04 · **Baseline:** `main @ 11d0d61` (clean tree; prior review was at `ff1af17`, **23 commits / 120 files** earlier)
**Mode:** read-only review — no source, spec, test, script or CI changes were made; no commits. Working-tree additions are this report plus `review2/` artifacts.
**Team:** Lead + 4 independent specialist reviewers (engine, server/protocol, web client/E2E, data/tooling/tests/docs). All four reviewed the same working tree; the Lead re-verified every P1 and the highest-impact P2 claims live.

**Area reports (full evidence, repros, per-area roadmaps):**
[engine](review2/engine.md) · [server](review2/server.md) · [client](review2/client.md) · [data/tooling](review2/data-tooling.md)
**Executable repros:** [`review2/repros/`](review2/repros/) — 25 scripts/probes + 4 screenshots, all exit 0.
**Prior review:** [CODE-REVIEW.md](CODE-REVIEW.md) + [review/](review/) (baseline `ff1af17`; untracked — see §6.2).

---

## 1. Verdict

**The fix sprint landed. Every P0 from the first review is genuinely fixed, most P1s are fixed, and this re-review found no new P0 and no new P1 except one data-pipeline gap.** The engine, boundary redaction, persistence/versioning, deployment and the hot-seat privacy model are now credible engineering. The remaining defects are narrow (23 P2s, mostly one root cause each) and mostly *rules-edges / resource-hardening / UX-completeness*, not "the game does not work".

What is strong (all live-verified, §5):

- **Engine**: pure, deterministic, replayable; prior leak repros clean; 501-command four-seed sweep found 0 `legalCommands`-truthfulness, phase, event-routing or conservation violations; printed windows legally tested per card; 272 targeted engine tests green; 40/40 seeded bot games reach the end with 0 invariant failures.
- **Server**: input can no longer kill the process (malformed `Host`, oversized/RSV/UTF-8 frames, garbage TLS — all survived); reclaim revokes the old socket and rotates the single-use code; timers re-arm on restart and never make strategic choices; atomic compact persistence with fsync/`.bak`/recovery and a working command-log replay + `legacy` verdict; protocol v0.2 now describes the shipped behaviour and every tested §1/§2.1/§6/§7/§9.3/§10 claim holds; a real Docker build + container run was verified.
- **Client**: hot-seat privacy is now sound by construction — a 47-frame rAF sampler around seat switches saw **0** private frames and **0** board/hand/log/replay DOM under the opaque fixed cover; one-in-flight command handling applies exactly once across a dropped-socket reconnect; event log seeds correctly after reload; 30/30 desktop E2E green.
- **Data/tooling**: the drift gate, executed-title vector-coverage gate (floors/phantom/stale all enforce), canonical 56-check validator + mutation suite, python validator in CI, server fail-fast and 4-project typecheck are all real. Data content reconciles exactly (165 cards / 145 definitions / 30 Situations / 120 panels / 720 routes).

Where it stands:

- **Playable today** for a small trusted friend group on one server behind TLS (its documented target).
- **Not yet public/stranger-hosting ready**: no WS backpressure or command rate limits (15.5 MB buffered / +69 MB RSS with one slow reader), unbounded padded-command persistence (9 KB → 2 MB table), deploy-time full replay before `/health` (108.6 ms/game; ~9 min at 5,000 tables), no token expiry/hashed secrets, no observability, no table lifecycle.
- **Not yet a finished player product**: the core loop is implemented but the UI still has no guided Challenge wizard, no rules help, gating that is truthful per command-type but not per chosen parameter (live: a duplicate `Seal route` or `Distil` on a non-Magic creature is enabled then rejected), a11y/log gaps, and the replay viewer is a static log list.
- **Docs still overstate a few things**: the release-gate figures are anchored to `4f79012` (actual HEAD: 821 tests not 601; E2E 30/30/3 not 28+1), `61 PASS` is wrong (60/60, in 9 places), `architecture.md` still says `packages/testkit` is "planned, not present", and acceptance gates 2/4/5 assert more than HEAD does. The audit trail is honest about most of this — it just needs a final honest restamp.
- **The biggest single new risk** is a data-pipeline hole: both validators check effect-primitive *vocabulary*, not *payloads*, so a corrupted `adjustSupplies.amount` passes every gate and the engine's `Number()` coercion writes **NaN** into Supplies — the exact class of "silent inert/corrupt card" bug the project has fought before.

**Bottom line:** this is a credible, well-tested RC of a complex game engine. Fix the one-data-gate P1 and the 6 engine P2s (≈2–3 days), then invest in the three foundations that eliminate whole bug classes (typed effect registry, typed protocol/event registry, contract invariants), then build the player-facing surface (wizard/rules help/async play). Do a human playtest before committing to AI/accounts/multi-instance.

---

## 2. Baseline evidence at HEAD (all re-run by the Lead and/or reviewers)

| Gate | Result |
|---|---|
| `npm test` | **821 passed / 25 files**, 14.7 s (was 601/19 in the docs) |
| `npm run typecheck` | exit 0 — 4 projects incl. `apps/web` `.tsx` (16 files), `e2e`, scripts |
| `npm run validate:data` | **56/56** checks on canonical `systems/data` |
| `python3 systems/data/tools/validate.py` | **60/60** (`RESULT: PASS`; docs say 61 — wrong) |
| `node scripts/sync-data.mjs --check` | PASS (byte-identical copies) |
| `node scripts/vector-coverage.mjs --check` | **PASS** 190/270 (core 54/58, creatures 47/52, aftermath 55/57, client 34/103) |
| Playwright | `--list` = 63 tests (desktop 30 / tablet 30 / phone 3); Lead ran desktop → **30 passed** (1.7 min) |
| Server unit/integration | 51/51 in 8.0 s |
| Engine targeted suite | 272 passed / 9 files, 12.35 s |
| `npm run build:web` | OK (282 kB JS / 85 kB gzip) |
| Docker | `docker build` OK (252 MB, non-root image); container `/health`, `/`, `/api/data` verified — **but non-root startup failed from this tree** (NEW-10, §3.2) |
| Lead soak | 40/40 seeded legal-walk games ended; 0 invariant problems; avg 120 commands/game; ~401 ms/game |
| Lead perf | end-game state 56.8 KB with **83%** event log; `structuredClone` 0.72 ms; `legalCommands` 0.56 ms; full replay 42 ms |
| Prior P0 repros re-run at HEAD | server crash probes survived; Dusk discards now `["hidden",…]`; hidden intervention reveals before payment; malformed-command fuzz 0 throws |

---

## 3. Findings

### 3.1 Prior review: 107 tracked findings — 76 fixed, 24 partial, 7 still open

| Area | Prior rows | Fixed | Partial | Open |
|---|---:|---:|---:|---:|
| Engine (ENG-01…20 + L-02/03/04/07/11/12/13) | 27 | **24** | 3 (ENG-18 event-payload drift, ENG-19 dead code, L-11 deny-list redaction) | 0 |
| Server (SRV-P0/P1/P2/P3, L-09/10/13, DAT-P1-2) | 25 | **18** | 5 (module globals, WS/read rate limits, backpressure, authorize allowlist, plaintext tokens) | 2 (observability, table lifecycle) |
| Client/E2E (CLI, L-05/06/08/10, DAT-P0-1, P2-1…9, P3-1…20) | 32 | **19** | 8 (retry semantics, a11y, gating residual, vector titles, docs figures, …) | 5 (join-by-invite alone, 1 Hz render latent, timeout tagging, JSON-console silence, static replay) |
| Data/tooling/tests/docs (DAT, P2/P3, L-06) | 23 | **15** | 8 | 0 |

**All five prior P0s are confirmed fixed with live evidence:** two remote process-kill paths (now 400/destroy, server alive), the hot-seat one-frame board flash and the replay-above-cover leak (0 leak frames / 0 nodes under cover), and the fake coverage gate (now AST/title-bound with floors and CI, 190/270 genuinely executed).

Notable prior P1s fixed: reclaim/session revocation; timer soft-lock; printed-window validation for all sources; recovery-destination and Dusk-discard redaction; hidden power deploy face-down option; reveal-before-activation; malformed-command rejection; `replay()` actor support; TSX typechecking; canonical-source validation + drift gate.

### 3.2 New findings (no new P0; one new P1)

**P1 (1) — data:**

| ID | Finding | Location | Evidence |
|---|---|---|---|
| DAT-N1 | **Both data gates ignore effect-primitive payloads.** Schema `$defs.effect` is `additionalProperties: true`; TS validates only `p.type` vocabulary, python only "has a type". 284 primitives use 167 unvalidated keys. A payload typo (`adjustSupplies.amount:"lots"`) passes both gates and the engine's `Number()` writes `NaN` Supplies. | `systems/data/schema/card.schema.json:102-109`; `packages/data/src/validate.ts:134-145`; `systems/data/tools/validate.py:378-379`; `packages/engine/src/effects.ts:164` | `review2/repros/data-validator-mutation.ts`; `data-card-coverage.ts`: mutated tool passes every gate |

**P2 (23):**

*Engine (6)* — all live-reproduced in `review2/repros/engine-new-findings.ts`:

| ID | Finding | Location | Rule |
|---|---|---|---|
| E2-01 | `AllocateSources` accepts leader/assistant/tool contributions that match **no** current clause (and fires a `committedX` Drive from the non-matching contribution). | `challenge.ts:976-1052` | manual.md:622-627,640 |
| E2-02 | Unique-power **summoning** moves the power but leaves its attached permanents in the old Situation. | `phases.ts:903-923` | manual.md:1026 |
| E2-03 | Deploying a power onto its **own token copy** orphans attachments (stale `hostId`; Paid in Advance/Trick Cane stop applying). | `phases.ts:286-291` | manual.md:1025 |
| E2-04 | World **hand-Plan** Supply price ignores global Cheap/Costly panels (Tower III: charges 3, rules 2). | `challenge.ts:552` | manual.md:1082,519 |
| E2-05 | `phase.beatsLeft` goes stale after Night Reconnoitre/Regroup (public state 6 vs `night.beatsRemaining` 5). | `challenge.ts:300-373` | state consistency |
| E2-06 | `replayHash(live)` ≠ `replayHash(JSON round-trip)` because handlers leave `undefined`-valued keys (489/501 swept states). Server only survives by hashing round-trips on both sides; `replay().hash` is the live hash. | `project.ts:100-108`; `index.ts:36`; server compensates `index.ts:177,240` | DEC-STACK-11 contract |

*Server (5)* — live-reproduced in `review2/repros/server-*.ts`:

| ID | Finding | Evidence |
|---|---|---|
| NEW-1 | **Timer stall**: after a Reconnoitre/Regroup that spent the last beat, the server's default is `Withdraw` (refused "No beats remain"), dry-run fails, no deadline is armed — although `DeclineReply` is a legal DEC-GAME-07 decline default. Opted-in timer games wait forever. | `server-timer-gap.ts`: `{beatsRemaining:0, deadlineAtArmedForThisTable:null, legalEnabled:["DeclineReply",…]}` — Lead re-ran: CONFIRMED |
| NEW-2 | **Unbounded command persistence**: accepted commands stored verbatim (engine tolerates unknown keys); 12 padded commands grew a table 9,085 → 2,018,483 B with O(n²) full-record fsync rewrites. | `server-dos.ts`: `paddedCommandsAccepted:12, fileSizeAfterBytes:2018483` |
| NEW-3 | **Deploy-time full replay**: eager synchronous load; `verified.key` includes `gitSha`, so every documented `GIT_SHA` deploy replays every v2 table before `/health`. 517 ms cached vs 6,514 ms for 60 games (108.6 ms/replay; 5,000 tables ≈ 543 s vs a 20 s healthcheck start period). | `server-boot-scale.ts` |
| NEW-4 | **No WS backpressure**: `send()` checks only `readyState`; a seat that never reads accumulated 15.46 MB / +69 MB RSS in 2.5 s. | `server-dos.ts`: `slowConsumer` |
| NEW-10 | **Docker non-root startup is fragile**: documented build+run failed EACCES on `card.schema.json` because `COPY` preserved host `0600` modes (git is `100644`); `USER node` cannot read them. One-line `RUN chmod -R a+rX /app` fix rebuilt and verified. Conditional on checkout modes, but observed with the documented commands. Also ships `apps/server/test`. | `Dockerfile`; `stat` shows schema 600 vs git 100644 |

*Client (5)* — live probes in `review2/repros/client-probe.ts`:

| ID | Finding |
|---|---|
| N1 | **Gating truthful per command-type, not per chosen parameter**: duplicate `Seal route` and `Distil` on a non-Magic creature are enabled then rejected with raw `ILLEGAL_*` codes; same class for route/steer/relocate/recruit/commit/allocate pickers. Engine descriptors expose `input.options` only for grouped keys (`legal.ts:196-197,215-216,233-236`). |
| N2 | **Hot-seat "persistent Hide & pass" unreachable while a dialog is open** — replay/card-zoom modal covers the header; the E2E works around it with `dispatchEvent('click')` (`client.spec.ts:873`). |
| N3 | **A11y below VEC-97/UX-A11Y-02**: zone accessible name is only the printed name (no position/tight/Strain/occupancy); no skip link; disabled reasons are tooltip-only (touch-hostile); attempt-step changes not announced. |
| N4 | **Exception-path command loss**: `STALE_STATE` / seq-advanced welcome drops the action with a notice and no retry (VEC-77/79). The "would double-apply" rationale is refuted by server dedupe-before-seq (`index.ts:906-919`); a user-confirmed same-`commandId` retry is idempotent. |
| N5 | **Four title-bound vectors overclaim**: VEC-76, VEC-96, VEC-97, VEC-100 (and VEC-70's title/URL claim) assert narrower behaviour than their titles. |

*Tooling (6):*

| ID | Finding |
|---|---|
| N2 | 8/38 crafted data mutations pass **both** validators (e.g. `district.factionId` swapped — engine reads it for Hire/Recruit; `meta.counts.byFamily` deletion; dangling token `arrivalSources`; prose `host` nonsense). |
| N3 | TS and python validators are **not supersets** (16 both / 9 TS-only / 5 python-only); python crashes with a traceback on shaped-data gaps; no parity contract. |
| N4 | "Hard card-coverage gate" is vocabulary-only: emptying a tool's `toolProfile.contribution` passes all gates while the engine loses the effect; 30/145 definitions are never named in the test corpus; `SUPPORTED` is hand-written, not the engine's registry. |
| N5 | Vector harness still only `not.toThrow()` per vector: 6 vectors with 0 own assertions, 36 with 1, 10 conditional, 41 mutate state directly; no assertion floor. |
| N6 | CI lacks lint/format/coverage/audit; `retries:1` without `failOnFlaky`; 4 client builds + 3 server starts per run; no artifacts. |
| N7 | Normative `architecture.md` contradicts HEAD: `packages/testkit` "planned, not present"; CI desktop-only and drift/coverage gates "pending"; `validate:data` target wrong. |

*Lead cross-cutting (1):*

| ID | Finding |
|---|---|
| L2-01 | **Verification-cache identity has two failure modes.** `verified.key = specVersion\|dataHash\|gitSha`. In a container built without `--build-arg GIT_SHA` (the Dockerfile default; no `.git` in the image) `engineStamp()` has no build identity, so an engine-code change that doesn't bump `SPEC_VERSION`/`dataHash` **silently skips replay verification** and stale cached tables continue — defeating the DEC-STACK-11 legacy guarantee. Conversely, when `GIT_SHA` *is* set, every deploy replays every table (server NEW-3). Seed the stamp with a cheap build-time hash of `packages/engine/src` (always available) and include `verified.logHash` (also closes server NEW-9); drop `gitSha` from the key. |

### 3.3 P3 digest (~27)

Engine: ended state retains `pending.aftermath` step-7 + `night` (AFT-006.9); *Names Written* accepts an unnamed Plan although the card says "name one"; price modifiers sum instead of "largest Cheap / largest Costly once" (latent with today's data); missing aftermath-discharge step guard; opening-arrival power capacity silently swallowed; event-payload drift (`PlanDestinationsRevealed {}`, per-seat `PointsAwarded`, `GameEnded` shape); dead code (`rngCursor`, unused helpers/imports).
Server: `/api/data` 331 KB re-stringified per request, no ETag/gzip/rate limit (6.3 ms CPU/req); table files mode 0644 and tokens in `?token=`, no expiry; `allowSpectators:"false"` → true, `timerSeconds:"2.9"` → 2 (no body schema); observer `Ping` returns `ILLEGAL_COMMAND` vs §1, `/spectate` ignores a 2 MB body (200 not 413); `verified` cache hashes only state + log length (NEW-9); no connection/read-route/WS rate limits.
Client: hot-seat announcer reads the hidden screen's phase while gated; no opponent presence / "last updated"; log lacks timestamps/phase tags/visibility badges/filters/timeout marker; both seat projections retained in memory (CLI-11, devtools/XSS on shared device); no session-shape validation; observer can open replay (UX-SPECT-03); 1 Hz whole-tree re-render (latent — 0 long tasks at 4× CPU); advanced JSON parse errors swallowed (dev-only).
Tooling/docs: `architecture.md` says testkit "planned, not present" + CI desktop-only/"pending gates" (normative spec); `61 PASS` wrong (60/60, 9 places); release figures anchored to `4f79012` (601/19 tests, 28+1 E2E) vs HEAD 821/25 and 30/30/3; acceptance gates 2/4/5 overstate; committed docs link untracked `CODE-REVIEW.md`; `systems/README.md` duplicate rows; 18 cards `factionId:null` vs `types.ts`; `npm audit` 7 dev-chain advisories (2 critical, no fix; **prod = 0**); sync script has no stale-file detection; coverage floors are minima only; `npm run build` is a typecheck alias; no `engines`/`packageManager`.

---

## 4. Deviations

### 4.1 Code vs rulebook (all cite manual.md lines)

| Rule | Deviation |
|---|---|
| manual.md:622-627,640 | Non-matching agent contributions accepted; leader cannot express "contributes nothing"; Drive fires from non-matching contributions (E2-01) |
| manual.md:1026 | Summoning does not move attached permanents (E2-02) |
| manual.md:1025 | Copy replacement orphans attachments (E2-03) |
| manual.md:1082,519 | Hand-Plan price misses global Cheap/Costly; modifiers sum instead of largest-once (E2-04, E2-09) |
| manual.md:1495 / 2367 | *Names Written Before Nightfall* accepts invocation without naming a Plan (auto-picks at resolve) |
| AFT-006.9 / SCORE "stop immediately" | Ended state keeps step-7 aftermath + night state (E2-07) |
| protocol §3 event table | Event-payload drift, no event-schema conformance test (ENG-18) |
| DEC-STACK-11 | Verification-cache identity can be stale or deploy-expensive (L2-01 + server NEW-3/9) |

### 4.2 Code vs data/spec/docs
Effect payloads unvalidated (DAT-N1); 8 neither-gate mutations (N2); validator divergence (N3); card-coverage vocabulary-only (N4); `architecture.md` contradiction (N7); wrong `61 PASS` figure and stale HEAD figures (N8/N9); acceptance gates 2/4/5 overstate (N10); `types.ts` drift (`factionId:null`, index signatures) (N11).

### 4.3 Client vs UX spec / vectors
UX-HOTSEAT-03 hide-under-modal (N2); UX-HOTSEAT-05 announcer while gated; UX-A11Y-02/04 + §21 inline disabled reasons/skip link/zone names (N3); UX-LOG-01/02/04 log richness; UX-TIMER-04 no timeout marker; UX-ERR-01/03 raw error codes; CLIENT-08/13 no staleness/presence; CLIENT-03 no deep link; UX-SPECT-03 observer replay; CLI-11 private slices retained; VEC-76/96/97/100 titles overclaim (N5).

### 4.4 Protocol
v0.2 is now accurate and normative: all tested §1/§2.1/§6/§7/§9.3/§10 claims hold. Two spec nits: observer `Ping` vs §1 (code returns `ILLEGAL_COMMAND`); `/spectate` should return 413 for >1 MB bodies per §2.1 but returns 200. Frame-size figures in §6 are approximations (measured mid-game 27.9 KB avg / 50.8 KB max vs "~36 KB").

---

## 5. Verified sound (negative results worth keeping)

- **Engine correctness/determinism**: every card's printed window has legal+illegal cases through `reduce`; all 13 World-power Drive texts map to a canonical compulsory event; `legalCommands` agrees with `reduce` on 501 accepted commands (0 violations); same-seed deals/decks identical; replay of recorded `{command,actor}` reproduces identical state/hash; `reduce` never mutates input; malformed-command fuzz (random + mutated + 54 handcrafted) never throws; 40/40 bot games end with invariants holding.
- **Hidden information**: Dusk discards hidden until both submit (`["hidden","hidden","hidden"]`); recovery destinations `[]` pre-reveal; hidden power activation reveals *before* payment; hidden deploy face-down with projected `"hidden"`; hidden-info invariant suite 7 seeds / up to 700 commands checks every event/state/legal for both seats + observer, hidden-piece↔identity linking, non-interference and a surface-coverage guard; boundary test: all 264 server frames over an 88-command game deep-equal `project(state,viewer)` / `outboundEvents`, no seed/server events, opponent hands `[]`, observer `legal:[]`.
- **Server**: crash immunity across 10 malformed-input families; reclaim revocation (old socket 4001, old token/code 403, new work); REST save-failure rollback; atomic persistence + `.bak` recovery + orphan `.tmp` sweep + corrupt-file logging; version-2 command log replays to the stored `replayHash` across real process restarts, tamper → `legacy` view-only, schema-99 → legacy, v1 lobby upgraded / v1 in-progress works unlogged / v1 finished legacy; commandId dedupe (seat+id+body, before seq, survives restart); timer re-arm with future deadline, dry-run before arming, seeded-random discards/refill, no strategic defaults; rate limits + TRUST_PROXY rightmost-hop semantics; security headers/CSP hash/no-store/no-CORS; path traversal safe; graceful SIGTERM; EADDRINUSE rejection.
- **Client**: hot-seat cover opaque fixed z-1000, 0 private frames in a 47-frame sampler, no board/hand/log/replay nodes under cover, replay closes with hide, 60 s auto-hide; double-click applies exactly once; dropped-socket resend same `commandId` applies exactly once; `STALE_STATE` applies attached snapshot with friendly copy; log seeds 23/23 after reload in chronological order; board route grid mirrors engine seal/open rules cell-for-cell; `describe.ts` covers all 151 emitted event types with no camelCase/undefined leaks; dev tools gated by `?dev=1`; Dialog focus trap/Esc/focus-return; phone focus-mode tabs and 44 px targets verified; no console errors.
- **Data**: drift gate byte-compares both ways and fails on edits/missing files; coverage gate is title-bound and fails on phantom/floor/stale; denominators correct (58/52/57/103 = 270); 165 countable cards / 40+40 deck copies / 30 Situations / 120 panels / 720 routes / 13 rewards / 59 escalation entries / 8 musters reconcile; python source-line/catalogue/manual-pair checks pass; `verify_register.py` 68 rows 0 failures.
- **Deployment**: multi-stage build, non-root image, pinned `tsx`, HEALTHCHECK, `HOST=0.0.0.0`, `DATA_DIR=/data` volume; root container served `/health`, `/`, `/api/data`; graceful stop.
- **Repo**: no tracked build artifacts, `.gitignore` complete for data/e2e/output; prod dependency audit clean; no `test.skip/todo/only` in vitest; only the two documented seed-conditional e2e branches skip; all 32 `expectRejected` calls pin a message.

---

## 6. Potential improvements & enhancements

*This is the most important section. It is ordered by leverage × effort across all four reports, deduplicated and sequenced. Effort: S ≤ 0.5 d, M ≤ 2 d, L ≤ 1 week, XL > 1 week.*

### 6.1 Tier 0 — correctness fixes to schedule now (≈3–4 days total)

These are the concrete defects from §3.2; each is small and has a repro:

1. **Data gate P1** — validate effect-primitive payloads (start with a closed payload schema per `type` for the 284 primitives; make unknown payload keys fail) + add one mutation case per primitive type. *(DAT-N1, N2)*
2. **Engine six** — non-matching-contribution rejection + "leader contributes nothing" (E2-01); one attachment-aware piece-move used by summon/replace/recover/relocate (E2-02/03); one `price(base,{cheap[],costly[]})` helper at every payment site (E2-04/09); set `phase.beatsLeft` on every beat change (E2-05); canonical `replayHash` (E2-06). Each is a day or less and each comes with an invariant recommendation.
3. **Server quick wins** — `DeclineReply` fallback for the last-beat reply window (NEW-1); strip unknown command keys + 4 KB command cap (NEW-2); drop/neutralise `gitSha` in the verification key but add an engine-source hash + `logHash` (NEW-3/9 + L2-01); `bufferedAmount` guard + WS command token bucket (NEW-4/11); `chmod -R a+rX` + remove `apps/server/test` in the Docker runtime stage, and add a CI docker smoke (NEW-10).
4. **Client four** — per-parameter gating from extended descriptor `input` (N1); Hide control above modals (N2); inline disabled reasons + zone accessible names + skip link + step announcements (N3); user-confirmed "Retry last action" with same `commandId` (N4); strengthen/retarget the 4 overclaiming vectors (N5).

### 6.2 Tier 1 — foundations that eliminate whole bug classes (1–2 sprints)

| # | Enhancement | Value | Effort | Why / sketch |
|---|---|---|---|---|
| F1 | **Typed effect-primitive registry + codegen** | Very high | L | One `@rc1/rules`/`packages/data/src/primitives.ts` discriminated union: `type`, payload interface, JSON-schema, engine handler id, family applicability. Generate the `$defs.effect` schema, card types, a table-driven contract test per primitive, and the card-catalogue effect column. `validateData`/python consume the generated schema; card-coverage compares registry ↔ engine handlers. **Kills DAT-N1/N2(part)/N4 and the historical "inert card" class; also gives the engine a typed interpreter to replace prose hard-coding.** |
| F2 | **`@rc1/protocol`: shared typed wire/event/legal types + event registry** | Very high | M | Move `Command`/`GameEvent`/frame/`legal` descriptor types out of the engine into a shared package imported by engine/server/web (`AnyState = any` and ~192 client `any` disappear). Machine-readable event schema `{type, requiredFields, visibility}` generates `protocol.md` tables and a conformance test asserted over vectors/walks; `describe.ts` becomes exhaustive (`satisfies`). **Closes ENG-18, L-11 permanently, prevents server/client drift, enables client component tests.** |
| F3 | **Contract invariants + shared mutation corpus + testkit v2** | High | S–M | Add to `checkInvariants`: `phase.beatsLeft === night.beatsRemaining`; every `attached[].hostId` resolves to a live piece; `ended ⇒ !aftermath && !night`; `replayHash(s) === replayHash(roundTrip(s))`; "accepted ⇒ listed enabled by `legalCommands`". Run in the existing 14-seed walk. Turn `review2/repros/data-validator-mutation.ts` into a JSON mutation corpus executed against **both** validators in CI (fails on any mutation that passes both). **6 of the 7 new engine findings would have been caught by the added invariants** — cheapest regression barrier in the repo. Extend testkit with acceptance fixtures/golden replays + seed→board selection (kills the two seed-conditional E2E branches). |
| F4 | **One piece-move, one price, one legality predicate (incremental)** | High | S then L | F1 + E2 fixes converge on three primitives: `movePiece(state,piece,from,to,events)` owning attachment hostIds; `price(base,mods)` owning every modifier; `can(state,seat,command)` shared by `reduce`/`legalCommands`/client. Land F4a (piece-move, price) immediately after Tier 0; F4b (single legality predicate + typed effect executor replacing ~900 LOC of `rulesName` hard-coding) as a deliberate sprint once F1/F2 are in. |
| F5 | **Canonical state hash + verification contract** | Med–high | S | Versioned canonical hash (drop `undefined`, sorted keys, prefix `specVersion`), exposed as `stateHash()`; `replay()` returns the persisted hash; include engine-source hash + `logHash` in the server's `verified` cache; add round-trip test. **Fixes E2-06 + server NEW-3/NEW-9 + L2-01 in one design.** |
| F6 | **Take the event log out of `GameState` / cheap cloning** | Med–high | M | Measured: log is 83–85% of state JSON; clone 0.7–1.05 ms with log vs ~0.10 ms without; `project()` clones the whole state per viewer per command. Keep `log` append-only with event deltas (or snapshot every ~50 events); `project` shares the immutable event slice. **Unlocks replay scrubber, AI/search, 10-cycle headroom, smaller WS frames.** |
| F7 | **Split `phases.ts`/`challenge.ts` by domain** | Med | L | 1,476 + 1,418 LOC hold most of the remaining rule edges; split dawn/day/dusk/aftermath and attempt/intervention/reply/allocation/night-actions, with a command registry. Do after F4b so tests/invariants are the safety net. |

### 6.3 Tier 2 — player experience (the product gap; parallelisable with Tier 1)

| # | Enhancement | Value | Effort | Why |
|---|---|---|---|---|
| X1 | **Guided Challenge/Aftermath wizard + legal-action coach** | Very high | M | The Night is the game's climax but renders as one muted line. Show the 7 steps, who acts, frozen route/leader/intervention, met/unmet checklist from `legal`, inline reasons; highlight legal board targets and dim illegal ones. Closes client N1/N3's highest-value items and teaches the core loop. |
| X2 | **In-app rules help / glossary + onboarding/tutorial** | High | M–L | Contextual `?` per panel/step, keyword popovers (Tight/Seal/Strain/Hold/Overdrive) from the canonical lexicon, a 5-minute scripted first cycle (needs a `fixedSetup` option on `createGame`, which also gives scenario/seed selection), and a seeded-bot practice game (testkit bot + reducer already exist). Biggest long-term retention lever. |
| X3 | **Replay as a board with a scrubber** | High | M–L | Today's replay is a static log list. Rebuild projected states per command from the persisted log (F5/F6 make this cheap), scrobble phases/beats, shareable post-game replay tokens. Learning, debriefs, bug reports. |
| X4 | **Async/correspondence play + notifications** | High | M client / L server | Two-player tabletop rarely happens at one screen. Seat-link auth (Tier 3 A2) + turn change notifications (Notification API + title badge, later web-push/email) + "my games" + resume links; timers become nudge schedules. The engine/persistence already support pause-free play; this is the largest product unlock after the wizard. |
| X5 | **Hot-seat + mobile + a11y polish** | Med–high | S–M | Hide above modals, "Now playing: X" banner, optional PIN/always-gate, handoff copy; mobile sticky confirm bar / bottom-sheet composers / board-target picking; skip link, zone-name sentences, 200% zoom on the table (not just lobby). |
| X6 | **Spectator depth + presence** | Med | S–M | Public-only banner, follow phase/Night step, optional delayed view (anti-cheat), host replay toggle, "opponent connected / last updated". |

### 6.4 Tier 3 — platform/ops (needed only if hosting moves beyond friends)

| # | Enhancement | Value | Effort | Why |
|---|---|---|---|---|
| A1 | **`TableStore`**: append-only command log + periodic snapshots, lazy load, archive/TTL, max tables | High | M (3–5 d) | Fixes NEW-2 (per-command cost from whole-record rewrite → small append+fsync), NEW-3 (index `meta` only; replay only in-progress tables), growth (dev dir already 972 files/22 MB; ~63–89 KB/table). Foundation for everything long-lived. |
| A2 | **Seat auth v2**: hashed secrets at rest, hashed tokens/codes, WS one-time tickets, token + reclaim TTL, `Bearer` header instead of `?token=`, file modes 0600/0700 today | High | M (1–2 d) | Removes the credential-at-rest/URL exposure and is an async-play prerequisite. |
| A3 | **Observability**: structured JSON logs (`command.accepted/rejected`, `timer.*`, `auth.fail`, `ws.*`, `persist.fail`), `/metrics`, richer `/health` (`uptime,gitSha,tables:{live,ended,legacy},replaysLastBoot,activeTimers,lastPersistenceError`) | High | S–M | Cheapest ops win; diagnoses NEW-1/3/4; currently there is no command/timer/auth log at all. |
| A4 | **WS efficiency + DoS limits**: delta `events` frames (state/legal only on resync/phase change or request), `bufferedAmount` cap/close 1013, per-socket/table command buckets, `/api/data` precomputed Buffer + ETag + gzip, `maxConnections`/timeouts, server-side command allowlist | Med | M (2–3 d) | 27.9 KB/frame today; 15.5 MB buffered with one slow reader; unmetered WS/read routes. |
| A5 | **Deploy hardening**: Docker `chmod`/test-dir fix, CI docker `run`+health smoke, HSTS/Permissions-Policy/COOP examples, `--read-only --cap-drop ALL --no-new-privileges`, healthcheck start-period ≥60 s, backup-restore drill | Med–high | S–M | NEW-10 shows the documented image can fail as shipped; makes the "hostable" claim real. |
| A6 | **Multi-instance readiness** (deferred) | Low until needed | XL | One owning process per table behind a consistent-hash proxy, or shared store + leader-elected timers. Do after A1–A3 and only if scale demands. |

### 6.5 Tier 4 — quality gates, docs and process

| # | Enhancement | Value | Effort | Why |
|---|---|---|---|---|
| Q1 | **CI quality gates** — Biome (lint+format, zero config), `@vitest/coverage-v8` per-area thresholds, `npm audit --omit=dev --audit-level=high`, single Playwright invocation for all 3 projects with `failOnFlaky` + trace artifacts, `timeout-minutes`, `concurrency` | High | S–M | Today no lint/format/coverage/audit; retries can hide flake; 4 client builds + 3 server starts per run. |
| Q2 | **Docs-figure automation + docs-vs-code checks** — `scripts/status.mjs` runs the gates with JSON reporters and writes `systems/STATUS.md`/auto blocks incl. commit hash; CI fails on stale quoted figures; fix `61→60`, restamp release gate, update `architecture.md`, commit or unlink the untracked review docs | High | S–M | Kills N7/N8/N9/N10 and the "audit claims vs code" class; makes the audit trail trustworthy. |
| Q3 | **Vector-gate v2** — two-way binding (a spec heading with no registry entry fails unless explicitly allowlisted with a reason), assertion floor/`@no-assert` per vector, direct-mutation allowlist, client vector IDs must be in asserting tests | Med–high | S–M | Coverage can currently erode silently above the floor, and a hollow vector passes. |
| Q4 | **Test-suite mutation testing** — Stryker on `packages/engine/src` to find untested branches; use failures to add vectors | Med | L | Finds the untested rules edges without a human re-reading 5k LOC. |
| Q5 | **Release/versioning hygiene** — `1.0.0` package versions (now 0.1.0), `engines.node >= 24`, `packageManager`, `build:typecheck:all` naming, git tag + image tag/label, changelog generation | Med | S | The acceptance checklist's "version pinned RC1.0.0" is currently unmet. |
| Q6 | **Human playtest sign-off** | Very high (for product decisions) | — | The one acceptance criterion never met. Gate the wizard/async/AI investment order on it. |
| Q7 | **Commit the audit artifacts** | Med | S | `CODE-REVIEW.md`/`review/`/`review2/` are untracked while committed docs link to them; a fresh clone has broken links and no evidence trail. |

### 6.6 Do these first (ordered)

1. Data-gate payload validation P1 (F1 start) + per-primitive mutation test. *(≈1 d)*
2. Engine E2-01…06 + invariants F3. *(≈1–1.5 d)*
3. Server quick wins NEW-1/2/4/10 + verification-cache design (F5). *(≈1 d)*
4. Client N1–N4 + fix the 4 overclaiming vectors. *(≈1 d)*
5. `@rc1/protocol` + event registry (F2) — the enabler for typed client, component tests and doc generation. *(≈2–3 d)*
6. Typed effect registry/codegen (F1) — kills the data-gate class properly. *(≈1 wk)*
7. Guided wizard + legal coach (X1) and rules help/glossary (X2). *(≈1 wk)*
8. TableStore (A1) + observability (A3) + CI gates/docs automation (Q1/Q2). *(≈1 wk)*
9. Human playtest; then decide async play (X4) vs AI opponent vs tutorial depth.
10. Commit the audit trail (Q7) and restamp the release gate.

### 6.7 Don't

- **Don't change the RNG algorithm or stream layout** (sfc32 / two streams, DEC-STACK-10) without a table migration story — it invalidates every recorded game and seed.
- **Don't big-bang-refactor `phases.ts`/`challenge.ts`** while rule-edge bugs are still being fixed; land F3 invariants first, then refactor behind them.
- **Don't build accounts, matchmaking, multi-instance or a strong AI before a human playtest** — the bottleneck is clarity/fun, not scale.
- **Don't add more comment-tagged "coverage"**; every new client vector must be an executing, asserting test.

---

## 7. Reproduce

```bash
# Baseline (all green at 11d0d61)
npm run validate:data && node scripts/sync-data.mjs --check \
  && python3 systems/data/tools/validate.py && npm run typecheck && npm test \
  && npm run vectors:coverage -- --check && npm run build:web
PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers npx playwright test --project=desktop   # 30 passed

# Lead soak / perf (review2 re-verifies the first review's P0s too)
npx tsx review2/repros/lead-soak.ts 40 400        # 40/40 ended, 0 invariant problems
npx tsx review2/repros/lead-perf.ts               # 83% log; clone 0.72 ms; replay 42 ms

# Prior review's P0 repros, re-run at HEAD (all clean)
npx tsx review/repros/server-crash.ts && npx tsx review/repros/server-crash2.ts
npx tsx review/repros/dusk-leak.ts && npx tsx review/repros/intervention-reveal.ts
npx tsx review/repros/engine-fuzz.ts && npx tsx review/repros/engine-invariants.ts

# New P2s
npx tsx review2/repros/engine-new-findings.ts     # engine findings (repro labels F1–F7)
npx tsx review2/repros/server-timer-gap.ts        # NEW-1 (CONFIRMED)
npx tsx review2/repros/server-dos.ts              # NEW-2/4/5/11
npx tsx review2/repros/server-boot-scale.ts match # NEW-3
npx tsx review2/repros/data-validator-mutation.ts # DAT-N1..N3 matrix
npx tsx review2/repros/client-probe.ts            # N1–N5 live probes (needs :3401 server)
```

## 8. Artifacts

| File | Contents |
|---|---|
| [CODE-REVIEW-2.md](CODE-REVIEW-2.md) | this consolidated review |
| [review2/engine.md](review2/engine.md) | 27-row prior status, 6 P2 + 6 P3 engine findings, 12-item roadmap, verified-sound + measurements |
| [review2/server.md](review2/server.md) | 25-row prior status, 5 P2 + 6 P3 server findings, protocol conformance, Docker verification, E1–E11 roadmap |
| [review2/client.md](review2/client.md) | 32-row prior status, 5 P2 + 7 P3 client findings, 16-item UX roadmap, live browser probes + screenshots |
| [review2/data-tooling.md](review2/data-tooling.md) | 23-row prior status, 1 P1 + 6 P2 + 8 P3 data/tooling/docs findings, 13-item roadmap, validator mutation matrix |
| `review2/repros/` | 25 executable repros/probes + 4 screenshots (all exit 0; temp data dirs/ports, no workspace mutation) |
| [review/](review/) + [CODE-REVIEW.md](CODE-REVIEW.md) | first review (baseline `ff1af17`), retained for the fix-status comparison |

No source, system, test, script or CI file was modified; no commits were made.
