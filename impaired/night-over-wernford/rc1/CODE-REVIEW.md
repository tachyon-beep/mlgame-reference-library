# Night Over Wernford RC1.0 — Implementation Review

**Date:** 2026-11-03 · **Baseline:** commit `ff1af17` ("Engine: host-following attachments; audit closure evidence") · **Mode:** read-only review (no source changes, no commits)

**Reviewers:** Lead + 4 specialist reviewers (engine, server/protocol, web client/E2E, data/tooling/tests/docs). All reviewed the same working tree and reconciled findings; high-severity items were re-verified by the Lead.

**Area reports (full evidence, repros, per-area roadmaps):**
[engine](review/engine.md) · [server](review/server.md) · [client](review/client.md) · [data/tooling](review/data-tooling.md) · [lead cross-cutting](review/lead.md)
**Executable repros:** [`review/repros/`](review/repros/)

---

## 1. Verdict

**The game is genuinely implemented and the core engineering is good — but this is not release-ready, and the project's own "audit closure / green gate" evidence is misleading.**

What is strong:

- **Deterministic pure engine.** The Lead and engine reviewer independently verified state immutability under a deep-frozen walk, identical replay hashes for identical command sequences, monotonically unique event `seq`s, no I/O/clock/randomness inside the reducer, and seeded RNG that is single-use per call.
- **Complete game loop.** Setup → Dawn → Day → Dusk → Night challenge/anchor → Aftermath → next cycle is implemented end-to-end, including the compulsory Drive/break chain, recovery, scoring/caps, end conditions, and a 165-card data set with clean integrity.
- **Data is in excellent shape.** All counts, cross-references, panel/route/tight/hold/`hardRoutes`/keyword invariants were independently audited and pass; canonical `systems/data` and generated `packages/data` copies are byte-identical today.
- **Baseline is green and fast:** `npm run typecheck` exit 0, `npm run validate:data` 20/20, `npm test` **275/275** in ~5 s, desktop Playwright **21/21** in ~3.3 min, production client builds.
- **Core redaction works:** seed, deck order, hands, set-aside, hidden identities and server-only events are stripped by `project()`; spectator replay is public-only; no seed/hidden leak was found at the server boundary for the covered paths.

What blocks a release/hosting:

1. **Five P0-level issues:** two one-shot *remote process-kill* paths in the server (one unauthenticated), two hot-seat **private-information leaks** in the client, and one process issue (the client "coverage" gate is substring matching, so the reported 76% is not execution evidence).
2. **At least 16 P1 issues**, concentrated in: hidden-information leaks (Dusk discards, recovery destinations, activated hidden creatures), rules fidelity in the most-used windows (printed source windows unchecked, Reply stage/location checks missing, hidden power deployment unimplemented), session/security (reclaim does not evict the old socket; timer soft-lock), and missing player-facing flows (Dawn recovery, Dusk/Challenge Intel, in-flight command loss).
3. **Quality gates that overstate correctness:** the monorepo `typecheck` **never checks a single `.tsx` file** (and the client tsconfig reports 6 live errors); client "vector coverage" is comment-substring matching; `validate:data` validates generated copies rather than the canonical source and CI never checks drift; the vector harness only asserts `not.toThrow`, with 37/153 vectors having ≤1 assertion.
4. **Documentation integrity drift:** several audit/status claims are contradicted by the code (audit closure vs remaining crashes; "client forms added" for dead code; "startup refuses invalid data"; stale test/coverage figures; unimplemented acceptance gates; a documented-but-nonexistent `packages/testkit`).

**Bottom line:** the engine and data layer are a solid foundation. Fix the P0/P1 security, privacy and rules items, replace the text-based quality gates with executed ones, and fix the documentation narrative — then this becomes a credible playable RC.

---

## 2. Method and artifacts

| Step | Result |
|---|---|
| Baseline re-run | validate:data 20/20 · typecheck exit 0 (but see L-06) · `npm test` 275/275 · desktop Playwright 21/21 |
| Engine review | all 3,916 LOC of `packages/engine/src` + tests + rules specs; 60+ live-engine probes |
| Server review | full `apps/server/src/index.ts` + tests; child servers on ephemeral/34xx ports, temp data dirs, raw TCP/WS/fetch probes |
| Client review | full `apps/web` + `e2e`; live browser probes for hot-seat/replay/log/resync; desktop E2E run |
| Data/tooling review | validator/schema mutation harness, script audits, hygiene of vector harness/CI/docs claims |
| Lead | cross-cutting review, 5 independent repro scripts (`review/repros/`), verification of all P0 claims and the highest-impact P1/P2 claims |

All findings carry exact `path:line` and evidence in the area reports. Severity for this consolidated report: **P0** = availability kill / privacy breach / data loss; **P1** = wrong game outcome, release-blocking functionality, or a false release gate; **P2** = medium; **P3** = minor/nit. (The data report's "P0-1" is a *process* P0 — a false coverage gate, not a runtime crash — and is consolidated below as DAT-P0-1.)

Out of scope / not verified: deployment/TLS/scale testing, real-tablet & phone manual passes (desktop only was run in review), human playtest, and the rulebook prose beyond the data/spec cross-checks.

---

## 3. Findings index

### 3.1 P0 — fix before any hosting or shared-device use

| ID | Area | Finding | Location | Source |
|---|---|---|---|---|
| SRV-P0-1 | Server | **Unauthenticated one-request process kill.** Request URL is parsed with attacker-controlled `Host` *outside* the `try`; `Host: [` throws and exits the process. The WS upgrade handler has no try/catch at all. | `apps/server/src/index.ts:420`, `:432` | server report, L-01 |
| SRV-P0-2 | Server | **Any seat (or spectator) can kill the process with one WS frame.** No `ws.on('error')`/`wss.on('error')`/`server.on('error')` anywhere; an oversized frame (`maxPayload` 1009) or a 2-byte RSV frame (1002) throws an unhandled `'error'` and exits. | `apps/server/src/index.ts:430-500` | server report |
| CLI-P0-1 | Client | **Hot-seat: one painted frame of the next seat's private board before the Pass-the-device gate.** `covered` is set in a post-render `useEffect`, not in the click handler; rAF sampler captured `{view:World, board:true, cover:false}` for exactly one frame. | `apps/web/src/Game.tsx:117`, `:154-159` | client report |
| CLI-P0-2 | Client | **Hot-seat: Replay stays clickable while covered and renders per-seat private replay *above* the gate** (header + fixed modal are outside the cover branch). Reproduced live. | `apps/web/src/Game.tsx:162`, `:168-185` | client report |
| DAT-P0-1 | Tooling | **Client "vector coverage" is substring matching in `//` comments.** All 51 `client.spec.ts` client IDs (and phone IDs) appear only in comments — 0 in test titles; CI runs desktop only, so tablet/phone-only IDs count as covered; the script always exits 0. The 204/270 (76%) figure is not evidence that vectors execute. | `scripts/vector-coverage.mjs:9-16`, `e2e/client.spec.ts` | data report, client P2-9 |

### 3.2 P1 — release-blocking correctness/security/privacy

| ID | Area | Finding | Location | Source |
|---|---|---|---|---|
| SRV-P1-1 | Server | **Reclaim does not revoke the old WebSocket session.** Only the token is rotated; an already-open socket keeps full command authority (probe advanced the game after reclaim; old HTTP token correctly 403s). Reclaim code is never rotated either. | `index.ts:342-355` | server report |
| SRV-P1-2 | Server | **Timer soft-lock in Aftermath.** `worldRewards` default always sends `situationId:null`, which the engine rejects whenever a free holding zone exists (common: 3/5 zones in a fresh table; 5/30 Situations carry world-concluded rewards). Timer failures are silent and reschedule forever. | `index.ts:159-160`, `:220-236`; `phases.ts:994-1003` | server report |
| ENG-01 | Engine | **Printed source windows are never validated.** `windowProblem()` is called only for prepared/hand Plans; a Securing-only specialist intervention is accepted at Approach (pays response + Supply, applies its clause). Round 8 claimed "Plan/source window text is checked" — sources are not. | `challenge.ts:404-482`, window helper `:29-44` | engine report |
| ENG-02 | Engine | **Plan stage-window matcher misses "an Approach stage Challenge" phrasing.** Regex requires "at …"; an Approach-only Reply Plan is accepted at Securing. | `challenge.ts:36-37` | engine report |
| ENG-03 | Engine | **Secret recovery Plan destinations leak to the opponent.** `project()` hides only `planId`, keeps `situationId`; AFT-250 requires both PRIV until simultaneous reveal. | `project.ts:46-53` | engine report, L-02 class |
| ENG-05 | Engine | **Night-action Reply (Reconnoitre/Regroup) ignores where the prepared Plan sits** — may reply from a Plan prepared at a different Situation (attempt path checks this; night path doesn't). | `challenge.ts:1181-1211` | engine report |
| L-02 | Engine | **Dusk secret discards leak through projected state.** Discards are correctly hidden in events, but `state.pending.dusk.discarded` is never redacted; opponent/observer see the exact discard identities before the simultaneous reveal (repro included). | `project.ts:42-89`, `phases.ts:852-877`, `manual.md:449` | lead, engine-confirmed |
| L-03 | Engine | **A hidden World creature activated as an intervention is never revealed.** No face flip / reveal event for power/specialist/world-grog intervention; state and events disagree (public `InterventionInvoked.definitionId` vs hidden projected slot; `pending.attempt.intervention.definitionId` unredacted). Violates `manual.md:517,798`. | `challenge.ts:384-610`, `project.ts:21` | lead, engine-confirmed |
| L-04 | Engine | **Hidden power deployment is not implemented.** `DeployCard` has no face/hidden input and hard-codes `face:'up'`; the World can never place a power face down, though the rulebook requires it. | `phases.ts:263`, `types.ts:260`, `manual.md:54,790` | lead |
| L-05 | Client | **Merchant/Visitor intervention composers are dead code.** `replace`/`exchange` flags are computed then omitted from the returned object; the JSX that consumes them never renders, so those interventions cannot be declared from the UI (engine supports them). Contradicts audit-fix log. | `Game.tsx:348-350`, `:627-628` | lead |
| L-06 | Tooling | **Client TSX is never typechecked.** Root `tsconfig.json` includes `**/*.ts` only → 0 `.tsx` files in `tsc --listFiles`; `build:web` (Vite/esbuild) doesn't typecheck. `tsc -p apps/web/tsconfig.json` reports **6 errors**, including the L-05 dead branches. | `tsconfig.json:3-7`, `apps/web/tsconfig.json`, CI | lead |
| CLI-P1-1 | Client | **In-flight commands are silently lost on socket drop.** A fresh `commandId` is minted per send and no pending/retry state exists, so server idempotency is never used; the command can vanish during a blip with only a reconnect banner. | `Game.tsx:103-107`, `:64-74` | client report |
| CLI-P1-2 | Client | **Dawn recovery is a UI stub.** Only empty `assignments` are ever sent; reserved permanents and Plan destinations cannot be placed/chosen from the UI despite engine + `legalCommands` support. | `Game.tsx:395-403`; `reduce.ts:175-176` | client report |
| DAT-P1-1 | Tooling | **`validate:data` validates the generated copies, not the canonical source**, and CI has no `sync:data`/drift check. Editing `systems/data` without syncing leaves the gate green on stale data. (Drift is currently zero.) | `packages/data/src/validate.ts:8-23`; CI | data report |
| DAT-P1-2 | Tooling | **False fail-fast claim.** `architecture.md:36,146` says startup refuses schema-invalid/count-mismatched data; the server only does `CardDatabase.load()` (raw parse + cast), and `validateData()` is never called outside its own test. | `apps/server/src/index.ts:128`; `architecture.md:36,146` | data report |
| DAT-P1-3 | Tooling | **Validator/schema gaps.** AJV accepts dangling escalation/reward references, reward outcome/winner contradictions, `finalPosition`/panel/final contradictions, `hardRoutes` contradictions, family/deck/copies mismatches, and unknown primitive types. 5 of the 20 npm checks read `meta.counts` rather than data; the stronger 60-check python validator is not in CI and has no declared dependency. | `validate.ts:20-50`, `systems/data/schema/*` | data report |

### 3.3 P2 highlights (full detail in area reports)

**Engine (8):** `RecoveryPlanDestinations` rejects the `instanceId`s that `legalCommands` advertises (per-copy identity regression) · Reconnoitre cannot reveal prepared Plans, Day or Night (CORE-040/NIGHT-004) · Night Reconnoitre `reveal` without `itemId` silently burns a beat+effort revealing nothing · recovery placement ignores same-name power uniqueness · Night step-1b Intel accepted at a non-active Situation · `movedThroughRecovery` unmodelled so "prepared here" upgrades apply after recovery · `legalCommands` is a static wrong-seat wish list with no affordability/targets/aftermath descriptors · `actorDefault` still authorizes omitted actors. Plus `reduce` throws on malformed commands (L-07), and `replay()` cannot replay actor-specific commands (L-13).

**Server (7):** No rollback on REST persistence failures (a 500 can leave a started game / consumed seat in memory) · all server state is module-global so two `startServer` instances share tables/data dirs/timers and the restart-persistence test is a false positive · unbounded `commandId` (950 KB ID → 969 KB persisted record; ~190 MB/table ceiling) · no rate limiting/lockout, unbounded tables/spectators (≈940 table files accumulate in `apps/server/data`) · timer defaults make strategic/hidden choices, violating protocol §6 · timers are never rescheduled on restart and the persisted deadline is stale/past · no command/request observability vs `architecture.md:145`. Protocol deviations in SRV-P3-1 (welcome shape, duplicate-outcome, stale frame shape, missing `/resync`,`/concede`,`/hotseat`, optional seq/commandId, either seat may start, etc.).

**Client (9):** Event log empty after reload/reconnect (welcome log not seeded; probe 16→0 rows) · Intel spend missing in Dusk:intel and Challenge step-1b windows · action panels broadly not seat/priority gated (setup/dawn/challenge/aftermath) · reconnect banner says read-only but controls aren't disabled · `STALE_STATE` snapshot discarded, no retry-once (L-08) · stale shared composer `target` can send a situation id as `holdingId` (duplicate "Lose reward" buttons) · reclaim codes never surfaced, so lost localStorage = unrecoverable seat · a11y (no live regions, no dialog focus trap/Esc) · E2E claims vacuous for many `CLIENT-UX-VEC` IDs (details in client report).

**Data/tooling/docs (6):** `packages/data/src/types.ts` drifts from the JSON/schema (`securedReward` shape, `controller:'shared'`, escalation type, pervasive index signatures → effectively untyped) · `packages/testkit` is documented but does not exist · vector harness cannot detect weak vectors (only `not.toThrow`; 37/153 ≤1 assertion; 81 direct state mutations; stray non-conforming ID `HOLD-V09b`) · weak data/coverage gates (`>= 18` checks, `typeof anchor === 'object'`, hardcoded primitive set) · stale/contradicted status figures and unimplemented acceptance gates (python validator not in CI, no redaction fuzz, no axe, no perf gate) · CI lacks lint/format, coverage thresholds, tablet+phone E2E; e2e/playwright/scripts are outside typecheck; `apps/web/dist` and `tsconfig.tsbuildinfo` are tracked artifacts.

### 3.4 P3 digest

~45 minor items, including: wrong `activeSeat` at step 2b; "must change requirement" unenforced; Reply contributions not route-matched; `ReclaimPlan` loses revealed status; `PlayDayPlan` event order; event-payload/schema drift with no conformance test; dead code/dup logic (~150 LOC); RNG algorithm/streams differ from the frozen decision log; `Ping` returns a duplicate-`seq` event to direct API callers; client replay viewed/covered issues; no auto-hide idle timer, no error boundary, `crypto.randomUUID` breaks on plain-HTTP LAN play; 1 s whole-tree re-render + full-state stringify; dev console/raw-state shipped in production; log rendered newest-first; stale error banners; backoff never resets; join-by-invite-code-alone fails; `DATA_DIR`/`HOST` env support missing; EADDRINUSE exits the process; no fsync before ack; CORS/no-store/cache hygiene; plaintext tokens at rest and in query strings; no WS heartbeat/backpressure; no table lifecycle/retention. Full lists: [engine §P3](review/engine.md), [server §P3](review/server.md), [client §P3](review/client.md), [data §P3](review/data-tooling.md).

---

## 4. Deviations & documentation integrity

These are places where the code does not match a frozen rule/specification, or where project documentation asserts something the code does not do. This matters as much as the bugs: the repo's audit trail currently claims closure that the implementation does not have.

### 4.1 Code vs rulebook / frozen spec

| Claim (source) | Reality | Evidence |
|---|---|---|
| World may deploy powers **face up or hidden** (`manual.md:54,790`) | always face up; command has no face field | L-04 |
| Face-down power "revealed as it is chosen"; hidden creature "reveal before it activates" (`manual.md:517,798`) | activation leaves the piece face down; no reveal event | L-03 |
| Dusk discards chosen face down, "revealed together" (`manual.md:449`) | hidden until both submit in events, but projected state exposes submitted picks | L-02 |
| Recovery Plan destinations PRIV until simultaneous reveal (`aftermath-scoring.md:278-279`, AFT-250) | `situationId` projected to opponent pre-reveal | ENG-03 |
| Reconnoitre reveals "a creature or a prepared Plan" (`manual.md:815-817`, CORE-040) | cannot reveal prepared Plans | ENG-06 |
| Printed source windows must be checked (`creatures-powers.md:136`, CRE-059) | only Plan windows checked; regex also misses "an Approach stage" phrasing | ENG-01/02 |
| Night step-1b Intel names the active Situation (NIGHT-012) | any live Situation accepted | ENG-09 |
| Same-name power uniqueness in reserve/recovery (`manual.md:1025`, CRE-092, AFT-240) | recovery can create a duplicate-named power in play | ENG-08 |
| `movedThroughRecovery` gates "prepared here" upgrades (AFT-260) | flag not modelled | ENG-10 |
| Timer defaults limited to `PASS`/`DECLINE_NIGHT`/aftermath default, "never a hidden choice" (`protocol.md:125`, §6) | timer auto-withdraws, auto-discards, auto-refills, auto-allocates/fails, auto-places rewards | SRV-P2-5 |
| Reclaim restores a seat; leaked/old device loses authority (implied by feature) | old socket keeps authority | SRV-P1-1 |
| Frozen client protocol: `welcome {specVersion, serverTime, pendingDecision, deadlineAt}`, `rejected{STALE_STATE, actualSeq}`, duplicate returns original outcome, version negotiation, `/resync`, `/hotseat` (`protocol.md` §1, §7, §9.3) | actual frames diverge; endpoints absent; no version check | SRV-P3-1, L-10 |
| Redaction fuzz test per event type required (`protocol.md` §5.6) | no fuzz test; event redaction is a fixed key deny-list (`sourceId` leaks) | L-11 |
| `architecture.md:36,146` fail-fast data validation at startup | no validation anywhere in server/engine | DAT-P1-2 |
| `architecture.md:40` `packages/testkit` component | directory is empty/untracked; no package.json | DAT-P2-2 |
| `architecture.md:145` command/observability logging | no command logging at all | SRV-P2-7 |
| `decisions.md:12` / `core-loop.md:410` RNG xoshiro128**/PCG32 with domain-separated streams | sfc32, one setup stream + one shared deck stream | L-12 |
| Audit-fix log rounds: "S1 WS crash fixed", "Round 8 Plan/source window checked", "Round 6 client forms added (replace/exchange)", "audit closure for critical/high" | two further crash paths; source windows not checked; composer dead code; P0/P1 items remain | §3.1/3.2 |
| `CLAUDE.md`: typecheck "tsc over whole monorepo (also what `npm run build` does)" | no `.tsx` and no e2e/scripts checked; `build` only runs typecheck | L-06, DAT-P2-6 |
| `acceptance.md` gates: 58/52/57 engine vectors all pass; 103 client vectors pass desktop+tablet; redaction fuzz; axe AA; performance budgets | 51/47/54 bound; 52/103 by comment-matching; no fuzz/axe/perf tests; CI desktop only | DAT-P2-5 |

### 4.2 Stale/contradicted documentation figures

- `BUILD-LOG.md:160-162` release gate: "234/234 tests", "18/18" Playwright, "202/270 (75%)" — actual **275** tests, **21/21** desktop, **204/270 (76%)**. The same file already says 275/21 at `:147`.
- `FEATURE-COMPLETENESS.md:10,12` say 234 tests / 18/18; `:14` says 204/270 while its §5 table at `:57` says a different split (34/58 etc.); `:44` vs `:46` contradict on tablet Challenge coverage; §4 `:51` still lists timers/reclaim as gaps although implemented.
- `README.md:53` "two World holding reference cards can never enter play (GAP-14)" — contradicted by `systems/data/validation.md:41` and `RC1.0-CHANGELOG.md:31`.
- `README.md:52` "52/52 data checks" (analysis count audit) sits next to implementation commands whose gate is 20/20 (python 60/60), inviting the wrong conclusion.
- `systems/PLAN.md:38,118`, `build-plan.md:35` still say "SQLite for v1" (superseded by `decisions.md` DEC-STACK-05); several decisions marked "proposed" are implemented.
- `apps/web/dist/*` and `tsconfig.tsbuildinfo` are tracked build artifacts; `.gitignore` duplicates `node_modules/` and misses `dist/`, `coverage/`, `*.tsbuildinfo`.

**Implication:** the project's "audit closure" round and the green gate should be re-opened. A short `AUDIT-FIX-LOG` addendum listing these open items (and a code-vs-protocol deviation table, as the server report suggests) would prevent the same overstatement recurring.

---

## 5. Verified sound (negative results worth keeping)

- **Reducer purity & error atomicity:** every mutating handler clones first; a deep-frozen 6-command walk produced no input mutation; failures after partial clone work return the original state.
- **Determinism:** same seed → same initial `replayHash`; recorded command sequence replays to the identical final hash; no `Date`/`Math.random`/`crypto`/I/O in engine src; RNG is seeded only from `state.meta.seed`.
- **Event sequencing:** strictly monotonic, unique `seq`s (56-event walk); `emit`/`commitEvents` consistent; `Ping` never consumes seq at transport level.
- **Loops bounded:** compulsory chain 8-guard, aftermath 12-guard, refill termination, O(2^n) cap search with n ≤ ~5.
- **Projection basics:** seed, both decks/hands, aside, hidden reserve pieces, face-down identities and server-only events are stripped; prepared-Plan identity redacted unless known; `GameStarted` seed scrubbing test exists.
- **Rules math spot-checks (engine reviewer):** Dawn pipeline, World-first opening, end conditions (score ≥10 / cycle 10 / higher-score win / draw), Dusk simultaneous reveal in *events*, overrun vs Withdraw, Secured award +1/seal, World-conclusion −1 with Hold paid, cap 4 maximal whole awards, Secured teardown/destroy holdings, recovery reserve placement batch/atomic, Stun leader guard, grog pair anchors, Ethereal cleanup.
- **Data:** all counts/refs/panel/tight/hold/`hardRoutes`/keyword invariants clean; 152 spec-mapped vector IDs map 1:1 to spec headings; coverage denominators 58/52/57/103 are correct; canonical/generated copies byte-identical; `VECTOR-COVERAGE.md` regenerates identically.
- **Server:** save-before-broadcast for WS commands (failed save → `INTERNAL_INVARIANT`, no state change); dedupe-before-seq; no seed/server-visibility leaks in state/replay/welcome; spectator public-only projection; path traversal 404s; per-event seq; atomic temp+rename persistence (real two-process restart preserved seq 17); body/WS size caps; setup authority; malformed WS *message* handling safe.
- **Client:** per-seat projections are sound online and once gated (opponent hand `[]`, hidden identities redacted, hot-seat DOM unmounted); all command field names match engine types (no mismatches found); expectedSeq+commandId envelope sent; Dusk discard cannot deadlock (engine pre-marks ≤7-hand seats); countdown does not drift; reconnect/resync works; no React StrictMode double-socket issue; stable list keys.

---

## 6. Improvements & enhancements

The fixes above are necessary but the more valuable output of this review is the structural work that prevents this class of defect. Ordered by leverage and dependency.

### 6.1 Tier 0 — blockers (0.5–2 days each)

1. **Make the server unable to be killed by input** (IMP-1): wrap URL parsing in try/catch with a fixed base; try/catch the upgrade handler; add `ws.on('error')` per socket, `wss.on('error')`, `server.on('error')`, and last-resort process handlers; regression tests for malformed `Host`, oversize/RSV/truncated frames. *(SRV-P0-1/2)*
2. **Hot-seat privacy by construction** (I-01): one `revealedSeat` state; render only that seat's projection; set cover synchronously in the click handler; make the gate a fixed full-viewport layer above the header; never render Replay (or any per-seat modal) while gated; add an rAF frame-sampler E2E. *(CLI-P0-1/2, P3-6/7)*
3. **Projection hardening + invariant test** (I6/L-11): redact `pending.dusk.discarded[other]`, `pending.recovery.plans[].situationId`, `pending.attempt` internals; replace the id deny-list with generic `*Id` scanning; add an automated test that plays every vector and asserts no other-seat hand/deck/unknown identity/plan/recovery/seed data appears in **state or events** for either seat and observer. *(L-02, ENG-03, L-03, L-11)*
4. **Revoke sessions on reclaim / rotate secrets** (IMP-2): close all sockets for the seat on token rotation; revalidate the per-socket token before every command; rotate the reclaim code; plan token expiry. *(SRV-P1-1)*
5. **Timer service correctness** (IMP-3): select defaults through engine legality (or don't time strategic decisions); on `!ok` log + stop/backoff instead of silent reschedule; reschedule on load; don't persist `deadlineAt`; broadcast after scheduling. *(SRV-P1-2, P2-5/6)*
6. **Restore honest gates** (IMP-01/02/08): add `typecheck:web` (+ e2e project) and fix the 6 TSX errors; add `sync-data --check` + CI drift gate; change coverage to derive from test titles/annotations and JSON reporters with `--check` and floors; run tablet+phone E2E in CI. *(L-06, DAT-P0-1/P1-1, P2-6)*

### 6.2 Tier 1 — correctness & protocol (1–2 weeks)

| Enhancement | Why / payoff | Effort |
|---|---|---|
| **Structured rules metadata + one legality predicate per command** (engine I1/I2) — put `window {kind, stages, requiresCapability}`, costs, once-per-Night, host/zone constraints into card/Situation JSON; one `can()` predicate per command shared by `reduce` and `legalCommands`, with a drift test ("enabled ⇒ reduce accepts a canonical instance"). | Kills the ENG-01/02/11 class (printed-window regexes and the wrong-seat wish list), lets the client stop re-implementing rules, and makes rejection `rule` IDs reliable. | M |
| **Instance-id model end-to-end** (I5): `{instanceId, definitionId}` through deck/hand/discard/equipment/prepared/recovery/events; remove `cardId`-as-identity fallbacks. | Closes ENG-04 and the residual duplicate-copy class; makes event/recovery payloads exact. | M–L |
| **Event registry + schema conformance tests** (I9/ENG-18): machine-readable `{eventType, requiredFields, visibility}` from the domain specs; assert every emitted event matches; assert reveal atomicity and redaction. | Stops payload drift (`InterventionInvoked`, `PowerContained`, `PlanDestinationsRevealed`, …) and makes `protocol.md` the source of truth. | S–M |
| **Remaining rule gaps:** reveal-on-activation + hidden deploy face option; Reconnoitre reveal of prepared Plans; require/settle `itemId` for Night reveal; recovery uniqueness + `movedThroughRecovery`; Night Intel active-Situation check; enforce "must change requirement"; route-match Reply contributions. | Each is a `P1`-class rules deviation in normal play. | S–M each |
| **Client missing windows & legal-driven controls** (I-04): one `useLegal()` helper → enabled/disabled/reason/options for every composer; add Dawn recovery composer, Dusk/step-1b Intel, hot-seat reminders. | Recovers implemented rules that are currently unreachable, and removes "buttons that only produce errors". | M–L |
| **Reconnect correctness** (I-06): pending-command queue with same `commandId` retry; apply `STALE_STATE` snapshot + retry-once; seed event log from `welcome.state.log.events`; reset backoff; controls disabled while offline; "last updated" chip. | Fixes silent lost actions/blank log/stuck composers — the most damaging everyday UX bugs. | M |
| **Persistence + server structure** (IMP-4/5/7): `TableStore` abstraction (append-only event log or SQLite WAL + fsync + schema version), instance-scoped `ServerState`, boundary schemas (zod) for REST/WS, validate `commandId`/require `expectedSeq`, reject invalid JSON with 400. | Durability, test isolation, no restart half-states, bounded resource abuse. | M–L |
| **Validator v2 + types generation** (IMP-03/12): port python cross-checks into `validateData()`; validate canonical `systems/data`; generate `types.ts` from JSON Schema; remove index signatures/`as any`; add primitive-type enum and cross-field constraints. | Makes the data gate meaningful for hand edits and extractor bugs; makes the "typed database" real. | M |
| **Server auth/DoS hardening** (IMP-6/10/13): rate limits per IP/seat, invite/reclaim lockout, cap spectator tokens/tables, WS heartbeat + `bufferedAmount` guard, `no-store` on token endpoints, drop wildcard CORS, security headers, hashed tokens, WS ticket instead of query token. | Removes the brute-force/DoS/credential-exposure surface before any public deployment. | M |

### 6.3 Tier 2 — architecture & testing investments (2–6 weeks)

- **Split the engine monolith** (I2/I3/I4/I8): `phases.ts` (1,386 L) and `challenge.ts` (1,260 L) split by domain (`dawn/day/dusk/aftermath`, `attempt/intervention/reply/allocation/nightActions`); a command registry replaces the switch; aftermath becomes a declarative step machine (kill magic ints); unify the three effect interpreters into one typed primitive executor with generated per-card tests. *Payoff: these two files alone produced most P1/P2 engine findings on one reading; modularization makes them auditable and testable.*
- **Determinism/invariant tooling** (I7 + testkit): a legal-walk generator driven by `legalCommands` that plays random games twice and asserts equal hashes; per-step invariants (seq monotonic, card conservation, token ids unique, supplies/actions/capacity bounds); malformed-command fuzz asserting `reduce` never throws; deep-frozen purity fuzz. Create the documented `packages/testkit` to host fixtures/fuzz/replay. *This is the missing foundation for confident refactoring.*
- **Client architecture** (I-02/I-03/I-09): shared `packages/protocol` types (commands/events/frames) used by server and client; decompose `Game.tsx` (744 L, ~50 `useState`) into hooks + per-phase components with a typed store; component tests for composer payloads (jsdom/RTL) instead of 3-minute browser loops.
- **E2E de-vacuuming** (I-07): for every claimed `CLIENT-UX-VEC` ID either assert the real behaviour or stop claiming it; add Dusk/1b Intel, Dawn recovery, hot-seat gate frame sampler, replay-while-covered, stale/duplicate-command, offline read-only, phone Day loop. Put IDs in test titles so coverage is machine-derived.
- **A11y pass** (I-08): aria-live phase/turn/timer regions, dialog focus trap/Esc/focus return, gate focus, skip link, semantic zone lists, tab semantics, 200% zoom. The current claim of AA-targeted accessibility is not supported by tests.
- **Observability & ops** (IMP-8/11/14): structured command/persistence/timer/auth logs with `{gameId,seat,seq,commandId,outcome,duration}`; richer `/health` + `/metrics`; table lifecycle/TTL/archival; `DATA_DIR`/`HOST`/`PORT` validation; graceful SIGTERM; then deployment packaging (container, TLS proxy, backups) and a multi-instance plan (deferred today).
- **Docs automation** (IMP-09): extract actual test/vector/E2E counts from reporters and verify quoted figures in README/BUILD-LOG/FEATURE, or generate a single STATUS.md; add the code-vs-protocol deviation table; keep the audit trail honest.

### 6.4 Product & UX enhancements (the "most important" long-term items)

1. **Replay as a board, not a text dump:** render a read-only board from `finalState` with a scrubber/timeline, phase jumps, shareable links (public replay after game end is an open decision). Enables learning, post-game debriefs, and bug reports.
2. **Guided, legality-driven play:** the Challenge wizard should enumerate legal interventions with prices and named targets, show frozen requirements per step, and disable invalid actions with reasons (from the single legality predicate). This is both UX and rules-correctness for new players.
3. **Turning the rules into data:** card/Situation metadata (windows, costs, targets, visibility) generated from the spec + validated, plus generated types and card-behaviour tests. This is the single biggest lever for long-term maintainability and would have prevented several P1 findings.
4. **Hot-seat and shared-device polish:** full-screen gate, auto-hide idle timer, "pass the device" confirmation, seat-view switcher that cannot leak; reclaim-code UX + confirm-on-leave; multi-device resume. Hot-seat is a core play mode and security property.
5. **Timer product decisions:** strategic defaults are not acceptable (auto-withdraw/auto-fail can lose games); either pause timers on genuine decisions, or let each player pre-configure a default policy, or use per-seat "thinking time" pools. Document the decision in `decisions.md`.
6. **Spectator experience:** public-only live board, follow highlight, public replay; explicit consent/approval instead of an open `/spectate` token grab; spectator join tests.
7. **AI/dev autoplay:** the legal-walk generator doubles as a bot/QA harness; a deterministic autoplayer can soak-test a full 10-cycle game, generate replay fixtures, and validate the engine after refactors.
8. **Accessibility & mobile:** live-region turn/phase/timer announcements, keyboard-complete Night flow, tablet Challenge layout, phone full action loop, reduced-motion/large-text settings — currently claimed but not automated.
9. **Human playtest sign-off:** the only acceptance criterion never met in the docs; the automated full-path E2E covers mechanics, not fun/clarity/balance.
10. **Rulebook ↔ data pipeline:** scripted check that `manual.md`/`manual2.md` shared blocks remain identical, that card data matches the chapter tables, and that glossary/quick-reference contain no rules absent from chapters (currently a python tool outside CI, requiring an undeclared `jsonschema`).

### 6.5 Ranked "do these ten things first"

1. Kill the two server crash paths + add error handlers (hours).
2. Fix hot-seat privacy (one-frame flash + replay-while-covered) and add the rAF/gated-replay E2E (a day).
3. Add projection redaction for Dusk discards, recovery destinations and intervention state + the hidden-info invariant test (a day).
4. Revoke sockets on reclaim and rotate reclaim codes (hours).
5. Fix timer defaults/legality/reschedule (a day).
6. Add `typecheck:web`, fix the 6 TSX errors, and derive coverage from executed tests (a day).
7. Add `sync:data --check` + validate the canonical source in CI; add the missing cross-reference checks (1–2 days).
8. Implement structured window metadata + shared legality predicate, then close ENG-01/02/11 (3–4 days).
9. Fix the missing reveal/deploy/recovery/night-Reply rule gaps (1–2 days).
10. Add the pending-command retry, `STALE_STATE` resync, log seeding, and the missing Dawn/Intel client windows (2–3 days).

---

## 7. Appendix

### 7.1 Reproduce the top findings

```bash
# Baseline (all green)
npm run validate:data && npm run typecheck && npm test && npm run test:e2e -- --project=desktop

# P0 server crash #1/#2 — malformed request URL / Host (process exits)
npx tsx review/repros/server-crash.ts
npx tsx review/repros/server-crash2.ts

# Hidden-information leaks (engine-level)
npx tsx review/repros/dusk-leak.ts              # Dusk secret discards exposed in projection
npx tsx review/repros/intervention-reveal.ts    # hidden power activation not revealed; definitionId leaks

# Engine robustness & determinism
npx tsx review/repros/engine-fuzz.ts            # reduce throws TypeError on malformed DayAction
npx tsx review/repros/engine-invariants.ts      # same-seed hash equality, purity, replay equality

# The client TSX typecheck gap
npx tsc -p apps/web/tsconfig.json --noEmit      # 6 errors (root `npm run typecheck` checks 0 .tsx files)
npx tsc -p tsconfig.json --listFiles | grep -c '\.tsx'   # → 0

# Coverage is comment-matching, not execution
grep -c "CLIENT-UX-VEC-" e2e/client.spec.ts     # 59 occurrences
grep -E "test\(['\"].*CLIENT-UX-VEC" e2e/client.spec.ts | wc -l   # → 0 IDs in test titles
```

Server probes for the remaining P0/P1 paths (raw WS error frames, reclaim-then-old-socket, timer default) and the data mutation harness are documented in [review/server.md](review/server.md) and [review/data-tooling.md](review/data-tooling.md).

### 7.2 Artifacts

| File | Contents |
|---|---|
| [CODE-REVIEW.md](CODE-REVIEW.md) | this consolidated review |
| [review/lead.md](review/lead.md) | Lead cross-cutting findings with repro evidence |
| [review/engine.md](review/engine.md) | 4 P1 + 8 P2 + 8 P3 engine findings, 10-item refactor roadmap, verified-sound list |
| [review/server.md](review/server.md) | 2 P0 + 2 P1 + 7 P2 + 10 P3 server/protocol findings, 15-item roadmap, probe matrix |
| [review/client.md](review/client.md) | 2 P0 + 2 P1 + 9 P2 + 20 P3 client findings, E2E vacuity table, 15-item roadmap |
| [review/data-tooling.md](review/data-tooling.md) | coverage-gate and data-pipeline findings, validator mutation harness, doc-claim audit, 16-item roadmap |
| `review/repros/*.ts` | executable Lead repro scripts |

No source files were modified and no commits were made; the working tree contains only the pre-existing untracked `CLAUDE.md` plus this review directory.
