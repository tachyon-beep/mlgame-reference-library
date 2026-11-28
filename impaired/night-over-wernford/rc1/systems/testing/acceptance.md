# Acceptance suite — end-to-end scenarios

**Status:** v0.1 · owner: Lead · engine/vector unit tests live in `testing/vectors/`; this file defines the **acceptance** scenarios a build must pass before it is considered playable.
Each scenario is implemented as an automated test (engine integration and/or Playwright) and maps to the vector files.

## Test gates (must all be green)

1. `python3 systems/data/tools/validate.py` → all PASS (data + counts + source trace + effect-primitive payloads; 68 checks at `700ec6b`; 60 at `4f79012`). *Status: implemented — runs in CI alongside the TypeScript `npm run validate:data` (64/64, `packages/data/src/validate-cli.ts`, a separate check set on canonical `systems/data`) and `node scripts/sync-data.mjs --check` (no drift).*
2. Engine vectors: CORE 58, CREAT 52, AFT 57 → all pass; determinism replay hash equality. *Status: partial — 156 engine vectors are bound and pass (core 54/58, creatures-holdings 47/52, aftermath 55/57); 11 remain unbound (listed in `VECTOR-COVERAGE.md`). Each bound vector must make ≥1 assertion (runtime and own; `vector-harness.test.ts`). Replay-hash determinism is checked by the invariant fuzz (`invariants.test.ts`, run-twice/replay) and `hidden-info.test.ts`.*
3. Client/UX vectors: 103 → all pass in Playwright (desktop + tablet viewport). *Status: partially implemented — 34/103 CLIENT-UX vectors are bound (see `VECTOR-COVERAGE.md`; a vector counts only when its ID is in the title of a test in a CI-run Playwright project). CI runs the `desktop`, `tablet` and `phone` projects (at `700ec6b`: desktop 29 passed + 1 seed-conditional skip, tablet 30/30, phone 3/3).*
4. Redaction fuzz: no client payload contains `private:other` or `server` fields (generated from visibility schema). *Status: implemented differently — `packages/engine/test/hidden-info.test.ts` plays 7 seeded bot games and checks every event/state/legal projection for both seats and an observer (plus perturbed-secret non-interference); it is play-driven, not generated from a visibility schema.*
5. Replay: every E2E game replays to an identical state hash. *Status: partial — the server replays a recorded bot game and compares `replayHash` (`apps/server/test/platform.test.ts`), and every table is replay-verified on load; the Playwright suite makes no hash assertion.*
6. Accessibility smoke: keyboard-only path through a full turn; axe AA scan on main screens. *Status: partial — e2e has keyboard tests (lobby reachability/labels; a keyboard Day action with live error announcement), not a full keyboard-only turn; **no axe scan** (axe is not a dependency). Aspirational.*
7. Performance: 10-cycle replay <50 ms engine; command <5 ms; UI action <100 ms. *Status: aspirational — no performance test or benchmark exists.*

## Scenarios

### E2E-01 — Create, invite, join, start, seeded setup
- **Given** two players with a fresh table,
- **When** host creates the table, second player joins by invite, host starts,
- **Then** the host runs `StartGame`: deal five minors at I,II,III,I,II; queue 13; 12 aside set; seed *Custodian Under Water* at first II; opening arrivals resolve (creation order); Gatehouse placed; World places ≤3 opening specialists (public placements, private profiles); resources 5/2/0; hands 5; first Dawn with no drift/refill/recovery; 8 Supplies/6 cards before Day.
- **Vectors:** CORE setup 7; client setup scenarios. **Data:** `situations.json` deal/queue semantics; `cards.json`.
- **Reject:** same seed does not reproduce the same deal? (must reproduce; seed is recorded).

### E2E-02 — Dawn pipeline (cycle 2+)
- **Given** a cycle just closed, **When** Dawn runs, **Then** in order: drift each live Situation +1 (cap final); choose all refills after drift (World picks 1 of next 2 per refill); resolve arrivals of every Situation that advanced/entered, in creation order (repeat arrivals fire each advance); recovery if due; then resets (used/Drive/Steer/Stun, fatigue old, effort raise, income +3 Supplies/+1 card/+4 actions, Day starts with correct seat).
- **Vectors:** CORE Dawn 5. **Data:** escalation lines/panels.

### E2E-03 — Day exchange, costs, passes
- **Given** Day phase with actions, **When** players alternate actions and passes, **Then** each action pays its printed/rule cost, illegal actions are rejected with no state change, two consecutive passes end Day, unused actions lost, turn order alternates World-first odd cycles/Troupe-first even.
- **Vectors:** CORE Day 12; CREAT day actions.

### E2E-04 — Dusk: discard, Intel, commit or decline
- **Given** a hand above 7 and live Situations, **When** the Troupe discards to 7, may spend Intel (any live face-down item), then commits `{situation, party 1–3, carried ≤2}` or declines, **Then** committing starts Night with 6 beats; declining skips Night but still runs Aftermath; World receives 3 responses either way.
- **Vectors:** CORE Dusk 4; INTEL windows; client Dusk.

### E2E-05 — Full Challenge (clean route)
- **Given** a committed Night at a stage, **When** the Troupe declares route/leader, resolves step 1b Intel, the World intervenes (paying response/cost), the Troupe Replies, effects apply, allocation freezes, base Cast/Counter-Magic resolve, and step 7 reads requirements, **Then** every clause met ⇒ stage clears; otherwise concede/fail path applies; Ordering follows the compulsory-event appendix; no second intervention/Reply.
- **Vectors:** all Challenge steps in `core-loop`; CREAT interventions; client Challenge wizard.

### E2E-06 — Compulsory chain: reveal/Drive/break/suppression
- **Given** a step-1b reveal or a committed contribution fires a Drive, **When** Strain reaches 3, **Then** the break resolves immediately (reveal, Situation retreat, ongoing modifier/restriction/suppression cancelled including applied-at-step-4, one-shot Supply remains), then the action continues; a suppressed frozen contribution can count again at the final check.
- **Vectors:** NIGHT compulsory chain, EDGE-CORE cases.

### E2E-07 — Anchor attempt whose target breaks from its own Drive
- **Given** a clean anchor attempt declares a target, its Drive fires on payment, breaks it and retreats the Situation, **Then** the paid attempt continues with the same anchor/leader, the final check does not break/retreat it again; a break caused by the clean anchor itself omits retreat.
- **Vectors:** CORE/NIGHT anchor vectors; CRE anchors.

### E2E-08 — Full Aftermath
- **Given** a Night outcome (Secured/Salvaged/overrun/withdraw/decline), **When** Aftermath runs, **Then** steps 1–8 in order: containment/discharge; capture; departures+awards+rewards; Holds provisionally recorded then paid; income cap (whole awards, ≤4); capacity/sacrifice; award together+end check; close cycle. Verify a Secured target at its Hold position pays no Hold, paid Hold reduces later conclusion, unpaid Hold may be offered later while live.
- **Vectors:** AFT 57; Example 2.

### E2E-09 — Hidden-information safety
- **Given** a two-seat game, **When** either client queries snapshots/events/log/errors, **Then** deck order, hands, face-down World identities, opening/Recruit profiles, unrevealed Plan identities, recovery destinations, and RNG/seed never appear in the other seat's payloads; observer sees public only; reveal events atomically make an item public.
- **Vectors:** client privacy scenarios; redaction fuzz gate.

### E2E-10 — Reconnect and replay
- **Given** a client disconnects mid-Night, **When** it reconnects with its token, **Then** it receives a snapshot at current `seq` + legal commands, can resync, and the server rejects stale commands; the full game event log replays to the identical state hash.
- **Vectors:** client reconnect/replay; determinism gate.

### E2E-11 — Complete game to end
- **Given** a full game, **When** Aftermath reaches step 7 and either score ≥10 or cycle 10 completes, **Then** the game ends (`GameEnded` with winner/draw), no further commands accepted, result surfaced; match concession also ends immediately.
- **Vectors:** SCORE end-check vectors; client end-game.

### E2E-12 — Local hot-seat privacy
- **Given** hot-seat dev mode with two seats on one browser, **When** the pass-device switch occurs, **Then** the inactive seat's hand/prepared identities are hidden and the UI requires an explicit reveal gesture; no private state is rendered in the DOM for the other seat.
- **Vectors:** client hot-seat scenarios.

### E2E-13 — Accessibility and responsive smoke
- **Given** desktop/tablet/phone viewports, **When** a full turn is played with keyboard only and a screen reader, **Then** every control is reachable/labelled, focus order follows the phase, state is encoded by text/icon as well as colour, contrast meets AA, and the table remains readable (stacked layout on narrow screens).
- **Vectors:** client UX a11y scenarios.

### E2E-14 — Illegal and no-op commands
- **Given** any phase, **When** a client submits an illegal command (wrong seat/phase/step, missing cost, illegal target) **Then** the engine rejects with a stable code and no state change; a legal action whose effect changes nothing resolves and emits events per the no-op policy; a no-effect intervention is illegal.
- **Vectors:** CORE rejection/no-op vectors; client error scenarios.

## Release checklist

- [ ] all gates green; [ ] E2E-01..E2E-14 automated; [x] data validators all PASS (python 68/68, TypeScript 64/64 at `700ec6b`); [ ] no open `SPEC-GAP` above Minor; [ ] version pinned `RC1.0.0`; [ ] event log/snapshot migration documented; [ ] accessibility audit; [ ] one human-vs-human playtest recorded.
