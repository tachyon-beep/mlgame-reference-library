# Build log

Engine build follows `systems/build-plan.md`. One entry per milestone, newest first.

## M1 — scaffold, data, engine setup, dev server — **DONE** (v0.1.0)

**Repository layout (npm workspaces; `pnpm` unavailable in the build environment):**

```
package.json                 root scripts: test, typecheck, validate:data, dev:server
packages/data/               @rc1/data — loads systems data, schemas, 20-check validator
packages/engine/             @rc1/engine — types, deterministic RNG, setup pipeline, reducer,
                             projection/redaction, replay hash
apps/server/                 @rc1/server — REST lobby + WebSocket game channel + JSON persistence
apps/web/public/index.html   M1 dev table (create/join/start, opening specialist placement, Pass)
systems/                     the frozen implementation specification (this package)
```

**Implemented**

- [x] Extracted RC1.0 datasets loaded at runtime (`cards.json`, `situations.json`) with JSON-Schema validation.
- [x] Data validator: 20 checks (counts, decks, families, rewards, escalation, unique ids) — PASS.
- [x] Deterministic seeded RNG (sfc32) and Fisher-Yates shuffle; seed recorded in state.
- [x] Setup pipeline: five minors at I/II/III/I/II; 13 queue; 12 aside; seed power at first II; opening arrivals (muster/grog/specialist/power capacity); Gatehouse; six Troupe crew.
- [x] Setup commands: `PlaceOpeningSpecialist` (≤3, face up/down, identity redacted), `FinishOpeningPlacement` (resources, hands, first Dawn: 8 Supplies, 6 cards, effort 2, 4 actions, World first).
- [x] Event log, per-viewer per-seat projections/redaction, state hash + deterministic replay.
- [x] Server: create/join/start REST, WebSocket welcome/commands/events, seat authorisation, JSON persistence, dev table page.
- [x] Tests: 19 passing (data 3, engine setup/determinism 13, server/WS integration 3).
- [x] TypeScript typecheck clean.

**Dev commands**

```bash
npm install
npm run validate:data
npm run typecheck
npm test
npm run dev:server          # http://localhost:3000 — M1 dev table
```

**Known limits (next milestones):**

- Setup vectors are implemented as property/integration tests, not yet one-to-one with all 58 CORE vectors → M2 harness.
- Day/Dusk/Night/Challenge/Aftermath engines are not implemented yet (state and protocol shapes exist) → M2.
- Persistence is a JSON event/snapshot file per table; SQLite/event-sourcing hardening is M4.
- No React client; the M1 dev table is plain HTML/JS → M2 dev UI, M5 production client.
- Server has no timers/spectators/reconnect replay endpoint yet → M4.

## Next: M2 — core-loop vertical slice

Cycle controller (Dawn stages, Day actions/pass, Dusk discard/Intel/commit, Night beats, Challenge 1→7, Aftermath 1→8), vector harness bound to `systems/testing/vectors/core-loop.md`, and the hot-seat dev UI.
