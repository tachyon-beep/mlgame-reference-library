# Build plan — from spec to playable web framework

**Status:** v0.1 · owner: Lead · depends on `systems/` spec package, `data/` and vector suite.
**Target:** a two-player, server-authoritative web implementation of RC1.0 with the full base-game card set, hidden information, replayable games and an accessible table UI.

---

## 1. Delivery strategy

Build in **vertical slices** around the cycle, with the engine as the source of truth. Every milestone ends with an automated gate (types, data validation, vectors, redaction, UI smoke). The rulebook is frozen at RC1.0.0 for this build; rule changes require a spec-version bump and vector update.

```
M0 spec package freeze ──▶ M1 engine skeleton + data ──▶ M2 loop vertical slice (no cards)
                                                          │
                    M5 client table/flow ◀── M4 hidden info + multiplayer ◀── M3 card effect engine
                                                          │
                                                          ▼
                                              M6 hardening → playtest release
```

Parallel tracks after M2: **engine/cards** and **client** can proceed concurrently against the protocol/UX spec; M4 integrates them.

---

## 2. Milestones

### M0 — Spec package freeze (this phase)
- Deliver `systems/` v0.1: architecture, domain model, protocol, effect DSL, rules specs, card/Situation data + schemas, client UX, vectors, traceability, build plan.
- Gate: spec review; data validates; every chapter traced; no open SPEC-GAP above Minor.

### M1 — Engine skeleton, data, setup (≈1–2 weeks)
- pnpm monorepo, TS config, Vitest, ESLint/Prettier, CI.
- `packages/data`: JSON loaders + schema validation + manifest counts; generated card/situation lookups.
- `packages/engine`: `GameState` types, event/apply framework, seeded RNG, command registry, `reduce`/`legalCommands`/`project` stubs; setup pipeline (deal five minors at I,II,III,I,II; 13 queue; 12 aside; seed power; opening arrivals; opening specialists; resources; draw five; first Dawn).
- Minimal server: create/join/start, WS channel, SQLite event log. *(Superseded by DEC-STACK-05: JSON file persistence; SQLite not implemented.)*
- Gate: setup vectors pass; replay hash deterministic; data validation in CI.

### M2 — Loop vertical slice, no card effects (≈2 weeks)
- Cycle controller: Dawn stages, Day alternation/passes, Dusk discard/Intel/commit-or-decline, Night beats/stages, Challenge steps 1–7 with a **fixed test effect set**, Aftermath steps 1–8, end check.
- Situation tracks/panels/routes/seals/Hold/tight; movement (drift/Steer/break/printed); due/capture/departures/recovery.
- Hot-seat client (developer UI) to play a full cycle end-to-end.
- Gate: loop vectors + Example 1/2 logic; full-cycle Playwright smoke.

### M3 — Card-effect engine (≈3–4 weeks)
- Effect DSL runtime: windows, triggers, costs, targets, choices, operations, durations, custom resolvers.
- Implement all card families from `data/cards.json` + catalogue: 9 tools, 20 Troupe Plans, 9 power profiles + token-only, 19 World Plans, 4 attachments, 16 specialists, 28 holdings, 30 Situation panels/escalations/rewards.
- Compulsory-event chain: Drive → break → retreat/cancel applied effects; anchor self-break; Ethereal cleanup; attachments cleanup.
- Gate: card catalogue coverage 100%; one vector minimum per card family + all `customResolver` tests; no unknown operation IDs.

### M4 — Hidden information, multiplayer, redaction (≈2 weeks)
- Server per-seat projection, private events, invite seats, reconnect/replay, spectators (opt-in), error-shape hygiene.
- Redaction fuzz tests: no private field in any client payload; hidden-choice payloads fixed shape.
- Gate: two-browser Playwright session for a full game; reconnect mid-Night; hidden-info attempt rejected.

### M5 — Production client/UX (≈3–4 weeks)
- Full screens from `client/ux-spec.md`: lobby, setup, table, phase HUD, action menus, Challenge wizard (incl. step 2b), intervention/Reply, allocation, Aftermath stepper, scoring/log, accessibility, responsive tablet/mobile, keyboard navigation, colour-independent encoding.
- Data-rendered card faces (no art v1); tooltips/rules lookups from glossary index; replay viewer.
- Gate: UX acceptance vectors; WCAG AA audit; Playwright suite on desktop/tablet; no dead-end states.

### M6 — Hardening and playtest release (≈1–2 weeks)
- Invariant assertions + fuzz illegal commands; performance budget; logging/observability; backups; version pinning; docs.
- Playtest sessions; collect issues into a **rules/spec change process** (new findings→spec→engine→vectors).
- Gate: definition of done below; release tag `v0.1.0` with `specVersion RC1.0.0`.

---

## 3. Workstreams and dependencies

| Track | Milestones | Depends on |
|---|---|---|
| Engine core | M1, M2 | domain model, rules specs |
| Data/cards | M1, M3 | data schemas, card catalogue |
| Server/infra | M1, M4 | protocol, architecture |
| Client/UX | M2 (dev UI), M5 | UX spec, protocol, domain projection |
| Testing/QA | continuous | vectors, acceptance, redaction tests |
| Spec maintenance | continuous | any SPEC-GAP/decision change |

---

## 4. Vertical slice — definition of done

A first slice is "playable" when two seats can:
1. create/join/start a game and receive a seeded deal (five Situations at I/II/III/I/II, 13-card queue, seed power, opening arrivals/specialists, 5 Supplies/2 Vis/hand five);
2. play Dawn (drift/refill/arrivals/recovery/reset/income) and alternate Day actions with costs and passes;
3. discard to hand limit, use an Intel reveal, commit a party/carried or decline;
4. resolve a Night with at least one Challenge: declare route/leader, intervention + Reply windows, allocate/freeze, Cast/Counter-Magic, clear or fail/concede, and see compulsory Drives/breaks resolve in the right order;
5. run the full Aftermath (containment, capture, departures/rewards, Holds, cap, sacrifice, award, end check, close);
6. see hidden information correctly per seat and survive a reconnect;
7. have every change appear in an event log that replays to an identical state hash.

The slice includes a representative card set (all 9 tools, the three named create/enhance Plans, the contribution/modifier Plan families, the four power types' intervention patterns, one specialist, one holding/enhance pair) before going to full-card M3.

---

## 5. Test gates (CI)

1. **Typecheck + lint** on all packages.
2. **Data build**: schemas validate; counts (165 cards, 30 Situations, 16 specialists, 28 holdings, 4 attachments, 40/40 decks, 19/11 tiers, 13 rewards, 59 escalation entries, 8 faction musters); stable IDs unchanged.
3. **Engine vectors**: all Given/When/Then vectors from `systems/testing/` pass; determinism hash equality.
4. **Redaction fuzz**: every client payload validated against visibility schema; no forbidden field.
5. **Playwright**: lobby → full game (two seats) → Aftermath/end; reconnect scenario; mobile viewport.
6. **Accessibility**: axe scan on main screens; keyboard path tests.
7. **Performance**: 10-cycle game replay <50 ms engine time; command <5 ms; UI action <100 ms.

---

## 6. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Rules ambiguity discovered during build | engine churn | SPEC-GAP process: stop, log, decide with Lead, bump spec version, update vectors first |
| Effect DSL too narrow for card text | card count slips | catalogue early; custom resolver budget; implement primitives driven by real cards |
| Hidden-information leaks | game integrity | server projection only, fuzz tests, fixed payload shapes |
| Night/Challenge ordering bugs | wrong outcomes | single ordered step machine + compulsory-event scheduler; replay tests |
| UI complexity (board + wizard) | schedule | board view with guided command palette; progressive enhancement; hot-seat dev UI first |
| Multiplayer edge cases | session loss | event-sourced state; reconnect/replay; server-authoritative seq |
| Card data extraction errors | wrong game | machine-validated data + counts + catalogue coverage tests |

---

## 7. Definition of done for v0.1

- Full base game playable online by two humans with all 165 cards/profiles from RC1.0.
- All rules implemented from the spec; no card with a missing effect; custom resolvers tested.
- All acceptance/vector tests and redaction checks green; replay deterministic across the suite.
- Client complete per UX spec, accessible (WCAG AA), responsive, with reconnect/replay.
- Server authoritative, persisted event logs, versioned games; deployment documented.
- Rules/spec provenance: the spec and data correspond to `RC1.0.0`; any deviation is logged as a decision.
- Playtest sign-off: at least one full game played by humans through the web client without manual intervention.

---

## 8. Estimated effort (indicative)

| Milestone | Person-weeks (one experienced full-stack dev) |
|---|---|
| M0 spec (this) | 1–2 |
| M1 skeleton/data/setup | 1–2 |
| M2 loop slice | 2 |
| M3 card engine | 3–4 |
| M4 hidden info/multiplayer | 2 |
| M5 production client | 3–4 |
| M6 hardening/playtest | 1–2 |
| **Total** | **13–19 person-weeks** |
