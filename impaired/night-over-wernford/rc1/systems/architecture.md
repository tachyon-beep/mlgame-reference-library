# Architecture — playable web framework for RC1.0

**Status:** v0.1 kickoff · owner: Lead · implements the plan in `PLAN.md`.

## 1. System context

```
┌────────────┐   invite/seat, commands, subscriptions   ┌─────────────────────────┐
│  Browser    │ ───────────────────────────────────────▶ │  Game server (Node)     │
│  React app  │ ◀─────────────────────────────────────── │  authoritative host     │
└────────────┘   filtered snapshots + event stream       └───────────┬─────────────┘
                                                                     │ uses
                                                    ┌────────────────▼─────────────┐
                                                    │  Engine (pure TypeScript)    │
                                                    │  reducer: state + command →  │
                                                    │  events, new state           │
                                                    └────────────────┬─────────────┘
                                                                     │ reads
                                                    ┌────────────────▼─────────────┐
                                                    │  Data package (JSON)         │
                                                    │  cards, situations, schemas  │
                                                    └──────────────────────────────┘
                                                                     │ persisted
                                                    ┌────────────────▼─────────────┐
                                                    │  Table snapshots + events    │
                                                    │  (JSON files in v1)          │
                                                    └──────────────────────────────┘
```

The **engine** is the only place where rules live. The server is transport + authority + persistence; the client is presentation + command composer. Card effects are data, resolved by engine effect primitives.

## 2. Components and responsibilities

| Component | Responsibility | Must not |
|---|---|---|
| `packages/data` | Load/validate card + Situation JSON; provide typed lookups (id→definition); validate counts and schema at build/startup | contain rules logic or randomness |
| `packages/engine` | Deterministic rules engine: validate a command against state, resolve it into ordered events, produce next state; expose legal-command queries; implement phase/aftermath/scoring pipelines; seeded RNG abstraction | do I/O, hold timers, know about HTTP/WebSocket, or receive hidden info not owned by the acting seat |
| `apps/server` | Seat/lobby management; auth/invite enforcement; command intake and validation; event persistence; per-viewer state projection/redaction; subscription fan-out; reconnect/replay; timers | mutate game state outside the engine |
| `apps/web` | Render public + own-private state from snapshots/events; compose commands; phase/action UI; history/log; accessibility | compute authoritative outcomes, reveal hidden info by inference, or trust client validation |
| `packages/testkit` (dev, `@rc1/testkit`) | Shared test helpers: game harness (`fresh`/`started`/`apply`/`attempt`/`committed`/`openRoute`…), seeded bot, legal `walk`, `checkInvariants`; `@rc1/testkit/vitest` adds `expectRejected` (code + pinned message). Engine vectors live in `packages/engine/test/vectors/registry.ts` (run by `vector-harness.test.ts`, which enforces spec-listed unique IDs and per-vector assertion floors); worked examples in `packages/engine/test/worked-examples*.ts`; client vectors are Playwright specs in `e2e/`. | ship in the production image's runtime path (its sources are removed in the Docker runtime stage) |

### Module boundaries (engine)

```
engine/
  state/        GameState types + projection
  setup/        seed → initial GameState (deal, opening, hands)
  phases/       dawn, day, dusk, night, aftermath controllers
  commands/     one validator+resolver per Command
  effects/      effect primitives + card effect programs
  rules/        predicates (target legality, requirement matching, prices)
  events/       event types + apply(state,event)
  queries/      legalActions, visibility, scores, previews
  rng/          seeded PRNG interface
```

The engine's public API is intentionally tiny:

```ts
type EngineContext = { readonly data: CardDatabase; readonly rng: Rng };
function reduce(state: GameState, command: Command, ctx: EngineContext):
  { ok: true; events: Event[]; state: GameState } | { ok: false; error: CommandError };
function legalCommands(state: GameState, seat: Seat, ctx: EngineContext): CommandDescriptor[];
function project(state: GameState, viewer: Seat | 'observer'): ClientState;
```

`reduce` is pure and replayable: `replay(seed, commands[])` must reproduce the same event log and state hash.

## 3. Authority, determinism and hidden information

1. **Server authority.** Clients submit commands; the server calls `reduce` and broadcasts only the resulting public events plus per-seat private events. Any outcome shown to a client is first established server-side.
2. **Determinism.** All randomness comes from the engine's seeded PRNG (`packages/engine/src/rng.ts`, see DEC-STACK-10), derived from the game seed recorded in `state.meta.seed` (not in the event log; `GameStarted` carries only `gameId`/`specVersion`). The RNG is not part of `EngineContext` (which holds only `data`): each use derives a fresh generator from the seed string. No `Date.now()`, `Math.random()`, locale-dependent sorting, or object-iteration order in rules. All orderings are explicit (creation order, seat order, printed order, decision order).
3. **Event-sourced.** The authoritative record is the ordered event log. State = `project(replay(events))`. Snapshots are an optimisation; events remain truth. Every command carries an expected sequence/turn token to reject stale input.
4. **Hidden information.** Each field in the state schema carries visibility:
   - `public` — both players and observers,
   - `seat:<id>` — one seat only,
   - `server` — engine/server only (e.g. deck order, hidden identities, RNG state, other hand).
   The server projects a `ClientState` per viewer. Private events are delivered only to their seat. **No endpoint returns another seat's private data**, including error messages (an error may say "illegal target", never reveal what the target is).
5. **Client must not be trusted for rules.** UI disables illegal moves for usability, but the server re-validates every command. Hidden-information inference via timing or payload size is out of scope; responses use fixed shapes.

## 4. Data flow and game lifecycle

```
CREATE_TABLE (config) → invite code
JOIN seat (invite auth) → seat assigned
START → setup pipeline (seeded deal, opening arrivals/specialists, hands) → state=cycle1/discard phase... → Dawn
loop: DAWN → DAY (alternating commands) → DUSK (discard, Intel, commit/decline)
      → NIGHT (if committed: beats/actions/challenges) → AFTERMATH → DAWN(next cycle)
END when score≥10 after award or after 10th-cycle Aftermath → RESULT
```

Each transition is itself a command/event (`PhaseChanged`, `CycleEnded`, `GameEnded`) so replay and clients are uniform. Long phases are stateful but never implicit: `Day` stores `activeSeat`, `actionsLeft`, `passesInRow`; `Night` stores beats, stage, active Situation, current attempt; `Aftermath` stores step pointer and pending ledger.

## 5. Concurrency, timing and disconnect

- Turns are **strictly sequential**; the engine has one active command at a time. The server serialises commands per game (queue).
- Optional turn timer is a server concern: on expiry the server emits the default legal action (e.g. pass/decline) through the same command path. The engine has no timers.
- Reconnect: client requests `snapshot(viewer)` + `eventsSince(seq)`; server replays from latest snapshot/event log. All UI state is reconstructible from events.
- Spectators/observers (optional): projected state with `seat:*` all redacted; enabled by table setting only after both players consent.
- Disconnect does not pause the engine; the table waits for a command (or timeout default) — no hidden state changes.

## 6. Persistence

V1 persistence is a JSON file per table (`apps/server/data/<game-id>.json`), written atomically via a temp file and rename. A record contains the table id/invite/seats/tokens/reclaim codes, timer/spectator config, command ids and the authoritative `GameState` (which itself holds the event log and sequence). Events are not stored twice: the loader reconstructs `table.events` from `state.log.events`.

The `meta.specVersion` field pins the rules version (`RC1.0.0`) so migrations are explicit. A relational database (SQLite/Postgres) remains a planned hardening step, not a v1 claim.

## 7. Error model

| Class | Example | Client behaviour |
|---|---|---|
| `ILLEGAL_COMMAND` | wrong phase/seat, target not legal, insufficient resource | show message, refresh legal actions |
| `STALE_STATE` | sequence mismatch after reconnect/race | fetch snapshot, retry once |
| `UNKNOWN_DATA` | unknown card id in deck data | server logs, refuses game creation |
| `BUG` (invariant) | engine invariant violation | abort game, preserve log, report |

The engine returns structured errors with stable codes and non-leaking messages; a conformance test asserts that no error payload contains fields belonging to the other seat.

## 8. Deployment and environments

- **Dev:** `npm run dev:server` + `npm run dev:web` — server + Vite client; JSON persistence.
- **CI:** (`.github/workflows/ci.yml`, Node 24 + Python 3.12) job `build`: `npm ci` → `npm audit --omit=dev --audit-level=high` → `sync-data --check` (byte drift gate: `packages/data` copies vs canonical `systems/data`) → `schema:primitives --check` (effect-primitive schema generated from `packages/data/src/primitives.ts`) → `validate:data` (TS gate on canonical `systems/data`) → `validate.py` (python gate) → `typecheck` (4 projects) → `npm test` (vitest, incl. engine vectors and the two-validator data mutation corpus) → `vectors:coverage --check` (per-suite floors + committed `VECTOR-COVERAGE.md` up to date) → `build:web` → Playwright `desktop`, `tablet` and `phone` projects in one invocation (`failOnFlakyTests`; report + traces uploaded on failure). Job `docker`: builds the image and probes `/health`. There is no separate data-build step (the `packages/data` copies are produced by `npm run sync:data` and committed).
- **Prod v1:** single Node process + JSON data volume; TLS reverse proxy; static client build served from `apps/web/dist`. Horizontal scaling deferred (one process per game is sufficient for two players; add Redis pub/sub for multi-instance later).
- **Versioning:** spec + engine + data versioned together; `RC1.0.0` tags the frozen rules.

## 9. Open architecture decisions (to confirm during build)

| ID | Decision | Default |
|---|---|---|
| `DEC-ARCH-01` | Server language/stack | Node + TypeScript |
| `DEC-ARCH-02` | Transport | WebSocket for events, REST for lobby/snapshot; one command channel |
| `DEC-ARCH-03` | Client framework | React + Vite + Zustand/Redux-style store from project() |
| `DEC-ARCH-04` | RNG algorithm | xoshiro128** or PCG32, seed 128-bit, recorded — *superseded by DEC-STACK-10 (`decisions.md`): sfc32 seeded by FNV-1a string hash of the 128-bit hex seed; seed recorded in `state.meta.seed`* |
| `DEC-ARCH-05` | Snapshot cadence | every phase end + every 50 events |
| `DEC-ARCH-06` | Spectator mode | off by default, opt-in |
| `DEC-ARCH-07` | Async play | out of v1; event log makes it additive later |
| `DEC-ARCH-08` | Card effect representation | data-driven primitive programs (see `effect-dsl.md`) with explicit custom-code escape hatch tracked in `card-catalogue.md` |

## 10. Non-functional requirements

- **Determinism:** 100% replay equality for the vector suite and any logged game.
- **Visibility safety:** automated test enumerates every client payload field against the visibility schema; no `server` or other-seat field may appear.
- **Performance:** a full two-player game (≤10 cycles) should resolve its event log in <50 ms for replay and <5 ms per command in the engine on a laptop; UI interactions <100 ms.
- **Accessibility:** keyboard-complete flows, WCAG AA contrast, screen-reader labels for every state badge; never colour-only encoding.
- **Observability:** *as built, commands are not written to a server log.* Every accepted command's events are persisted (with `seq`) in the table's JSON file before broadcast, which is the audit trail (`GET /api/tables/:id/replay`). The server's console output is limited to startup/listen, persisted-table loading, persistence failures, rejected or unpersisted timer defaults, WebSocket upgrade/socket errors and unexpected handler exceptions. A `reduce` exception or persistence failure leaves the stored state and log unchanged (the sender gets `INTERNAL_INVARIANT`).
- **Data integrity:** startup refuses to start with schema-invalid card data or a count mismatch against the manifest.
