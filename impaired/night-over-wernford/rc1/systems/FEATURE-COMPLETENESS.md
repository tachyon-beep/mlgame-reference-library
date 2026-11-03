# Feature-completeness audit — RC1.0 web framework

**Status:** living audit, updated each build round (last: audit round 3, 2026-11-03). Definition of done: `systems/build-plan.md` §7.
**Verdict: NOT YET FEATURE-COMPLETE.** The base game is playable end-to-end online and in hot-seat, but client UX is incomplete and some optional/edge features remain.

## 1. Evidence snapshot

Figures re-measured at `700ec6b` (branch `r5-data`, round 5 data/tooling, 2026-11-04). Re-run the commands rather than trusting this table.

| Area | Evidence |
|---|---|
| Engine/unit/integration | `npm test` — **952 passing** across 28 files: engine 545 (vector harness 160 tests binding 156 engine vectors with per-vector assertion floors, 135 printed-window cases, 20 worked-example tests, hidden-information invariant suite, legal-command property tests, malformed-command fuzz), data 138 (incl. a 52-case mutation corpus run against both data validators), server 53, web 207, testkit 9 |
| Data | 165 countable cards, 30 Situations, 16 specialists, 28 holdings, 4 attached permanents; `npm run validate:data` **64/64** checks on canonical `systems/data` (counts derived from the card entries and cross-checked against `meta.counts`); `python3 systems/data/tools/validate.py` **68/68**; effect-primitive payloads closed per type (`packages/data/src/primitives.ts`, schema generated, `schema:primitives --check`); `sync-data --check` ok (all in CI) |
| Client E2E | Playwright desktop / tablet / phone projects (`e2e/client.spec.ts`, `e2e/phone.spec.ts`) — desktop **29 passed + 1 seed-conditional skip**, tablet **30/30**, phone **3/3**; CI runs all three projects in one invocation with `failOnFlakyTests` |
| Typecheck/build | `npm run typecheck` clean (packages, server, `apps/web` `.tsx` via its own tsconfig, `e2e`, Playwright config, `scripts`); `npm run build:web` runs in CI before e2e (not re-run for this document) |
| Spec vectors | `npm run vectors:coverage` → see `systems/testing/VECTOR-COVERAGE.md` (at time of writing **190/270, 70%** — core 54/58, creatures-holdings 47/52, aftermath 55/57, client 34/103; a client vector counts only when its ID is in the title of a test in a CI-run Playwright project — comment tags no longer count, which is why the figure fell from the earlier 204/270; CI enforces per-suite floors with `--check`) |
| Server | REST lobby/state/replay/spectate/reclaim, WebSocket commands/events, per-viewer projected events, JSON persistence with real reload, optional timers (DEC-GAME-07), rate limits (DEC-GAME-08); protocol documented as shipped in `protocol.md` v0.2 |

## 2. Rules coverage (manual → engine)

**Implemented**
- Setup: deal/queue/aside, seed power, opening arrivals with capacity, Gatehouse, ≤3 opening specialists, first Dawn.
- Cycle: Dawn drift/refill/arrivals/recovery/reset/income; Day alternation/costs/pass; Dusk discard/Intel/commit/decline.
- Night: 6 beats; Challenge, Work an Anchor, Reconnoitre, Regroup, Withdraw; stage order; challenge steps 1b→7 incl. step 2b, intervention/Reply windows, allocation/freeze, base Cast, Counter-Magic, outcome/concede/fail, overrun.
- Effects: add/raise requirement, forced choices, Stun, suppression, assistant/role restriction, remote Contain, Supply loss/gain, Prevent/Negate, cancel, clause-answer, Ethereal consumption/cleanup.
- Drives: canonical trigger vocabulary, once-per-cycle, Strain/break/retreat, obstruction cancellation.
- Aftermath: steps 1–8 including interactive discharge, capture, departures/rewards, Holds, whole-award cap choice, sacrifice, award/end, close; recovery R1/R2.
- Scoring: all point sources, Hold interaction, caps, end checks, concession, Lucky Stranger.
- Unique powers/copies/summoning; attachments (deploy/host choice/passives/cleanup); panel effects (Provisioning, News, Funding, Reorganisation, Arcane, Borrowed wonders); holding profiles/Enhancement; hand-Plan once-per-night + Costly; price sources implemented for printed cards.
- Per-seat visibility/redaction; deterministic seeded replay.

**Known gaps (documented, not release-blocking by themselves)**
- Deck and discard piles still track definition ids, not per-copy instances (hand removal, prepared Plans and attachments are per-copy).
- Seat-token **expiry** is not implemented (reclaim codes and token rotation are).
- Printed Night windows are checked from card text for every windowed card (`windows.ts`, DEC-ENGINE-05); card behaviour outside the tested window/requirement paths can still be conservative (refuse rather than model). The round-1 claim that Mourner/Notary were fixed was false and was corrected in round 2 — see `AUDIT-FIX-LOG.md`.
- Advanced Situations module intentionally excluded.

## 3. Client UX coverage

**Implemented**: lobby create/join/spectate, session resume, hot-seat create + seat view switching, setup specialist placement, board with zones/players/resources, Day baseline actions + hand card play/prepare/deploy, Hire/Recruit/Steer/Introduce/Seal/Reconnoitre/Rest/Distil, Dusk discard/commit/decline, Night actions, Challenge step panels (1b/2/2b/3/5/7), Aftermath discharge + decisions, end screen, event log, replay modal, reconnect banner, turn indicator, live errors, phone layout smoke.

**Gaps**
- Client follow-ups from audit round 2 (Day Reconnoitre reveal of World Plans, face-down power Deploy, `legalCommands`-driven gating, review nits) are tracked in `AUDIT-FIX-LOG.md` → "Audit round 2"; the client was being reworked concurrently with this document, so check that log and the `apps/web` history for current status.
- No dedicated setup wizard screens (steps are represented by the waiting screen + board actions).
- Visual polish/UX-spec fidelity; fully keyboard-complete Night flow not automated.
- No human playtest sign-off.

## 4. Server coverage

Implemented: lobby/invite seats, start, WS command channel with actor enforcement, per-viewer projected live events and replay, crash-proof socket handling, atomic persistence with restart reload and timer re-arm, state/replay/spectate/reclaim endpoints, opt-in spectators with caps, optional turn timers (DEC-GAME-07), per-IP lobby rate limits (DEC-GAME-08), seat+body-keyed `commandId` idempotency and `expectedSeq` stale rejection. Gaps: seat-token expiry, multi-instance/room scaling (in-memory tables and rate buckets), admin/log tooling, trusted-proxy `X-Forwarded-For` handling.

## 5. Test coverage gaps

Authoritative per-suite figures and the list of unbound vector IDs are generated into `systems/testing/VECTOR-COVERAGE.md` by `npm run vectors:coverage`; this document no longer copies the table (copies went stale). At time of writing the unbound engine vectors are V-CORE-043/045/048/058, CRE-V05/09/10, HOLD-V12, INTEL-V10, SCORE-VEC-010 and SETUP-VEC-011; most unbound vectors are client UX detail assertions.

Test-quality rules now enforced (audit round 2): every engine rejection assertion goes through `expectRejected(result, code, message?)`, which requires the error code (and in practice a message substring identifying the rule that fired); vector fixtures fail loudly instead of `return`ing when the seed does not deal the needed board.

## 6. Release plan status

Completed: timers + countdown; seat reclaim codes; reconnect (day and mid-Challenge); stale-sequence rejection and command-id idempotency; hot-seat privacy cover; prepared-Plan redaction fix; reduced-motion support; phone full setup loop; tablet Challenge flow; data/glossary gates; recovery/teardown/anchor/Stun/payment fixes and vectors.

Residual verification/polish (non-blocking for feature completeness):
- Unbound vectors: see `systems/testing/VECTOR-COVERAGE.md` (4 core, 5 creature/holding, 2 aftermath at time of writing; the rest are client detail vectors).
- No human playtest sign-off yet; automated two-seat E2E covers the setup→Day→Dusk→Night→Challenge→Aftermath→next-cycle path, the server timer test auto-plays through a cycle, and worked Examples 1–4 are played through `reduce` (DEC-ENGINE-18).
- Visual polish/UX-spec fidelity items remain in `BUILD-LOG.md`.
- Optional deployment hardening not in scope: seat-token expiry, multi-instance scaling.

## 7. Feature-complete declaration

All planned RC1.0 player-facing features are implemented: 165-card data set, complete engine loop and Challenge/Aftermath procedure, per-seat hidden information, authoritative persisted server, production web client with online/hot-seat/spectator play, replay, reconnect, timers and accessibility basics. **This claim was contradicted by the 2026-11-03 code audit** (inert cards, window/requirement divergences, client gaps), and an independent round-2 review then found several round-1 “fixed” claims false; see `AUDIT-FIX-LOG.md` (“Audit round 2”) for the corrected status. Residual work is tracked there, not as missing features in this document.

## 8. Release checklist status

- [x] Base game playable online by two humans (client + server)
- [x] All 165 cards/profiles loaded, validated and mapped to behaviour primitives
- [~] Every card mapped to behaviour primitives (card-coverage gate) and every windowed Night card exercised legal + illegal (`windows.test.ts`); remaining unbound vectors listed in VECTOR-COVERAGE
- [~] Client core UX: core flows/console now present, but the audit's missing composers/logs/completeness items are still being closed (`AUDIT-FIX-LOG.md`).
- [x] Server authoritative, persisted, replayable
- [x] Deterministic replay + redaction tests
- [~] Vector coverage: overall 70% (190/270), engine suites 90–96%, client 33% (34/103, title-bound tests in CI-run projects only; figures: `systems/testing/VECTOR-COVERAGE.md`)
- [ ] Human playtest sign-off (external acceptance; automated full-path E2E used as evidence)
