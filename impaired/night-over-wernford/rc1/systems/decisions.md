# Build decisions log — RC1.0 web framework

Any decision not fixed by the RC1.0 rulebook is recorded here; defaults are chosen so build can proceed and are reviewed before freezing. IDs are stable and referenced from specs/tests.

| ID | Decision | Default | Rationale / impact | Status |
|---|---|---|---|---|
| DEC-STACK-01 | Monorepo layout | **npm workspaces** (pnpm unavailable in build env): `packages/engine`, `packages/data`, `apps/server`, `apps/web` | one toolchain, shared types | implemented M1 |
| DEC-STACK-02 | Language/runtime | TypeScript 5.x, Node 22 LTS | types + web reuse | proposed |
| DEC-STACK-03 | Client stack | React 18 + Vite + store projected from `ClientState`; CSS modules | fast iteration | proposed |
| DEC-STACK-04 | Server transport | WS for game channel; REST for lobby/table/replay | simple, testable | proposed |
| DEC-STACK-05 | Persistence | M1: JSON event/snapshot file per table (`apps/server/data/`); SQLite event log + snapshots in M4 | zero-ops | implemented M1 (JSON), SQLite planned M4 |
| DEC-STACK-06 | RNG | xoshiro128** seeded at game creation; seed recorded | determinism/replay | proposed |
| DEC-STACK-07 | Auth v1 | invite code + per-seat token; no accounts | playable immediately | proposed |
| DEC-STACK-08 | Schema validation | JSON Schema for data; Zod at runtime boundaries (server/client) | dual safety | proposed |
| DEC-STACK-09 | Spec versioning | `RC1.0.0` rules; `specVersion` stored in state; semver for engine/data/spec | replay safety | implemented M1 |
| DEC-GAME-01 | Play mode v1 | two-player online by invite + local hot-seat dev mode | matches game | proposed |
| DEC-GAME-02 | Timers | disabled v1; optional server timer emitting default action | casual play | proposed |
| DEC-GAME-03 | Spectators | off; host opt-in after both seats joined | hidden info | proposed |
| DEC-GAME-04 | Async/multi-day | out of v1; event log keeps it addable | scope | proposed |
| DEC-GAME-05 | Client legality | UI disables illegal actions from `legalCommands`, server always re-validates | safety+UX | proposed |
| DEC-GAME-06 | Hidden-information transport | per-seat projection; observer public-only; fixed error shapes | anti-leak | proposed |
| DEC-GAME-07 | Timer defaults (server) | On expiry the server auto-submits only non-inventive defaults: setup `FinishOpeningPlacement`; Day `Pass`; Dusk `DeclineEndeavour`; Dusk over-limit discards chosen uniformly at random (deterministic sha256 of table seed + seat + seq), never "first N"; Night `Withdraw` (engine picks the fatigued person); Challenge decline windows only (`FinishStep1bIntel`, `DeclineIntervention`, `DeclineReply`); Aftermath `endStep1` and Troupe reward with no discard; Dawn refill chosen uniformly at random between the two offered queue cards (same seeded scheme); Dawn recovery with empty assignments (leave reserved permanents in reserve, no Plan destinations) — only while the engine accepts it. Forced-choice resolution (2b), source allocation (5), concede-or-fail (7), World reward placement, cap selection and sacrifice are **never** auto-chosen: no default means no deadline, and the game waits for the player. Before arming, the server dry-runs the default through `reduce`; if the engine would refuse it, no deadline is set. If a default is nonetheless refused at expiry, the timer is disarmed and an `events` message with `deadlineAt: null` is broadcast. Timers are re-armed on server restart; `deadlineAt` is sent on welcome, events and state | protocol §6 "never a hidden choice" and §9.3 (Challenge timers only auto-submit a legal default for the current actor) | implemented (server) |
| DEC-GAME-08 | Lobby abuse limits (server) | In-memory token bucket per **socket remote address** + action (create/join/spectate/reclaim): 30 burst, 1/s refill, 429 when empty; idle buckets swept at most once a minute. Behind a reverse proxy every client shares the proxy's address and therefore one bucket — deploy with `RATE_LIMIT=off` there or add trusted `X-Forwarded-For` handling first. Spectators: at most 20 concurrently connected observer sockets per table (spectate → 409, extra socket closed 1013); at most 50 issued spectator tokens retained, oldest unconnected token evicted | cheap DoS protection without accounts | implemented (server) |
| DEC-ENGINE-01 | Engine API | pure `reduce(state, command, ctx)`, `legalCommands`, `project` | determinism | proposed |
| DEC-ENGINE-02 | State representation | plain JSON-serialisable data; no classes in state | snapshots/replay | proposed |
| DEC-ENGINE-03 | Effect representation | data-driven `EffectProgram` (effect-dsl.md) + explicit custom resolvers | maintainability | proposed |
| DEC-ENGINE-04 | Ordering | all orderings explicit; creation order for simultaneous events; seat order only where printed | determinism | proposed |
| DEC-DATA-01 | Card IDs | kebab-case rules name; family prefix in arrays | stable refs | proposed |
| DEC-DATA-02 | Source of truth | `systems/data/*.json` generated from Part Three; hand-edited only with validation | data-driven | proposed |
| DEC-DATA-03 | Copy counts | stored in deck definitions, derived for validation | audit | proposed |
| DEC-DATA-04 | Situations | fully parsed routes/clauses/escalations/rewards; not prose | engine-ready | proposed |
| DEC-UX-01 | Card rendering | data-rendered cards (name/type/cost/keywords/effect text), no art v1 | scope | proposed |
| DEC-UX-02 | Table layout | five Situation columns + fixed HUD/queue/reserve rail; responsive stacks on tablet | clarity | proposed |
| DEC-UX-03 | Log | public event timeline + own private events; replay scrub | learnability | proposed |
| DEC-TEST-01 | Test gate | engine vectors + schema/data validation + redaction fuzz + Playwright slice | quality | proposed |
| DEC-TEST-02 | Determinism gate | replay hash equality on all vectors | replay | proposed |

## Open decisions requiring product input before freeze

1. **Hosting model** — single server or self-hostable? (affects auth, storage, deployment).
2. **Visual scope** — text/data-rendered only, or card art desired in v1?
3. **Play pacing** — synchronous only, or asynchronous turns in v1?
4. **Table top fidelity** — strict board layout vs guided step-by-step wizard (spec currently assumes both: board with guidance).
5. **Timer defaults** — none, or 90s per decision for online play?
6. **Spectator/replay visibility** — public replays allowed after game end?
7. **Accessibility target** — WCAG AA assumed; any stronger requirement?
