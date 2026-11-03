# Protocol — commands, events, queries and redaction

**Status:** v0.2 (2026-11-03) — reconciled with the shipped server (`apps/server/src/index.ts`) and engine (`packages/engine/src/types.ts`). Where the original v0.1 design and the implementation differ, this document now describes the implementation and lists the difference under **Deliberate deviations** (§10). Owner: Lead · types refer to `domain-model.md`; engine API in `architecture.md`.
Transport: **REST (JSON over HTTP) for lobby/table control + one WebSocket per viewer for the live game channel.** All routes live under `/api`.

---

## 1. Envelope and sequencing

Every game has a strictly increasing `seq` (= `state.log.seq`, the engine event sequence). Clients send the `seq` they last applied as `expectedSeq`.

**Client → server (WebSocket)**

```json
{ "type": "command", "commandId": "uuid (optional, ≤128 chars)", "expectedSeq": 42,
  "command": { "type": "DayAction", "action": { "kind": "GainSupplies" } } }
```

The seat is fixed by the token the socket was opened with (`/api/tables/:id/socket?token=`); the envelope carries no `gameId` or token. `command` is an engine `Command` (§9.1).

**Server → client (WebSocket)**

```json
{ "type": "welcome", "gameId": "...", "seat": "troupe" | "world" | "observer", "seq": 42, "deadlineAt": "2026-11-03T12:00:00.000Z" | null,
  "state": { /* project(state, viewer) or null before start */ }, "legal": [ /* CommandDescriptor[]; [] for observers */ ] }
{ "type": "events", "seq": 44, "events": [ /* per-viewer projected GameEvent[] */ ], "deadlineAt": null,
  "state": { /* ClientState */ }, "legal": [ /* ... */ ], "commandId": "only on a duplicate-commandId replay" }
{ "type": "error", "commandId": "...", "code": "ILLEGAL_COMMAND", "message": "...", "rule": "optional spec id" }
{ "type": "error", "commandId": "...", "code": "STALE_STATE", "message": "State advanced; resync required.",
  "expectedSeq": 45, "state": { /* fresh snapshot */ }, "legal": [ /* ... */ ] }
{ "type": "pong" }
```

Rules as implemented:
- Commands are applied in arrival order per table; the engine reducer is pure and an illegal command never mutates state.
- **Idempotency is checked before `expectedSeq`.** `commandId` is keyed by seat + id with a hash of the command body: a retry of the same body returns an `events` message with `events: []` and the current snapshot (no double effect); reuse with a different body → `BAD_REQUEST`. The last 400 command ids per table are remembered.
- `expectedSeq` is optional; when present and different from the current `seq` → `STALE_STATE` carrying the fresh snapshot and legal list.
- An accepted command is persisted (compact JSON → temp file, fsync, previous file kept as `<id>.json.bak`, atomic rename, directory fsync) **before** anything is broadcast; if persistence fails the sender gets `INTERNAL_INVARIANT` and nothing is broadcast. Every accepted command — player or timer default — is appended to the table's command log (`commands`, DEC-STACK-11).
- **Legacy tables.** A table whose command log does not replay to its stored state on this engine (or an unverifiable old file, DEC-STACK-11) is view-only: `welcome`, `/state`, `/replay` and `GET /api/tables/:id` carry `legacy: true` (+ `legacyReason` except on the public route), `legal` is `[]`, and every command except `Ping` is answered with `error` code `LEGACY_TABLE`.
- Every outbound event goes through the engine's per-viewer `project()` sanitiser (live `events` and `/replay` alike): private events reach only their seat, server-only events (e.g. `GameStarted`, payload `{ gameId, specVersion }`) reach nobody; the seed itself lives in `state.meta.seed`, which `project()` strips for every viewer; observers get public events only.
- `Ping` is answered at the transport layer with `{type:"pong"}` on every socket (seat or observer); it is never persisted and never consumes a `seq`.
- **Command size.** A `command` whose compact JSON exceeds **4 KB** is refused with `BAD_REQUEST` before anything else (the largest legal command seen in bot play is ~450 B). The engine tolerates unknown keys (DEC-ENGINE-19), but the command log stores a **normalised** copy: keys outside the engine's declared command shapes are dropped (free-form `choices` are kept verbatim) — only when a dry run of the stripped command from the same state yields the identical `replayHash`, so normalisation never changes a replay; otherwise the command is stored as sent.
- **Flow control.** Each socket has an inbound message budget (token bucket, 40 burst, 20/s; disabled with `RATE_LIMIT=off`): a message over budget is dropped and answered `RATE_LIMITED`; a socket that keeps sending until its deficit reaches the burst size is closed **1008**. Outbound, a socket whose unsent queue would exceed 4 MiB (a client that stopped reading) gets nothing more and is closed **1013** `slow consumer` (terminated 10 s later if it still does not read); the client reconnects and resyncs from `welcome`.
- Each `events` broadcast carries the full projected `state` and the seat's `legal` list, so a client never has to patch state from events.

---

## 2. Commands (client → engine)

> **Naming freeze (integration):** in-game command names are **PascalCase** and are defined authoritatively in **§9** below. The shape guidance in §2.1–§2.2 remains valid; where a name differs, §9 wins. The UI spec maps controls to the names in §9.

Commands are grouped by phase and validated by the engine (`reduce`). Names are stable; payloads are typed.

### 2.1 Lobby / game control (REST, implemented)

All bodies and responses are JSON. HTTP errors are `{ "error": "<human message>" }` with status 400 (bad body / bad seat / mistyped field — fields are never coerced, e.g. `allowSpectators: "false"` is a 400), 403 (bad token, invite or reclaim code; spectators disabled), 404 (unknown table/route), 409 (seat taken, `start` before the World seat is filled, game not started, already started, spectator limit), 413 (body > 1 MB, on every POST route including `/spectate`), 429 (rate limited, DEC-GAME-08), 500 (persistence failure; the change is rolled back).

| Endpoint | Body / query | Response |
|---|---|---|
| `GET /health` | — | `{ ok, tables, specVersion, schemaVersion }` |
| `GET /api/data` | — | `{ cards, situations }` (static card database for name/text rendering): serialised once at boot, `Cache-Control: public, max-age=300`, strong `ETag` (`If-None-Match` → 304), gzip when `Accept-Encoding` allows |
| `POST /api/tables` | `{ name?: string, allowSpectators?: boolean, timerSeconds?: integer 0–300 }` (other types → 400) | 201 `{ gameId, inviteCode, seat:'troupe', token, reclaimCode }` — the creator is always the Troupe |
| `POST /api/tables/:id/join` | `{ inviteCode, name?: string }` | `{ gameId, seat:'world', token, reclaimCode }` |
| `POST /api/tables/:id/start` | `{ token, seed? }` (either seat; both seats filled) | `{ gameId, snapshot, legal, deadlineAt }`; runs `createGame` with a fresh server seed and broadcasts its events. `seed` (string ≤128) is a **test-only** hook honoured only when the server runs with `ALLOW_TEST_SEED=1`; otherwise sending it is a 400. 409 on a legacy table |
| `GET /api/tables/:id` | — | public table info `{ gameId, createdAt, seats:{troupe,world} (names), started, phase, allowSpectators, legacy? }` — never the invite code |
| `GET /api/tables/:id/state?token=` | seat or spectator token | `{ gameId, seq, deadlineAt, legacy?, legacyReason?, state, legal }` (reconnect/resync snapshot) |
| `GET /api/tables/:id/replay?token=` | seat or spectator token | `{ gameId, seq, viewer, legacy?, legacyReason?, events, finalState }` — the viewer-projected log (from `state.log`) |
| `POST /api/tables/:id/reclaim` | `{ seat, reclaimCode }` | `{ gameId, seat, token, reclaimCode }` — rotates the seat token and issues a fresh single-use reclaim code (the old code stops working); sockets on the old token get `SEAT_RECLAIMED` and are closed (4001) |
| `POST /api/tables/:id/spectate` | `{}` (table must allow spectators and be started) | `{ gameId, viewer:'observer', token, state }` |
| `WS /api/tables/:id/socket?token=` | seat or spectator token | live channel (§1); an unknown token/table destroys the upgrade |

Concession is the in-game `ConcedeMatch` command, not a REST route. Static routes: `/` serves the built client (`apps/web/dist`), `/dev` the single-file dev table. HTML responses carry `Content-Security-Policy` (`script-src 'self'` plus sha256 hashes of any inline script in the served file; `style-src 'self' 'unsafe-inline'`; `connect-src 'self'`; `frame-ancestors 'none'`; `object-src`/`base-uri 'none'`), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY` and `Cache-Control: no-cache`; content-hashed `/assets/*` files are `Cache-Control: public, max-age=31536000, immutable`.

### 2.2 In-game commands (WebSocket)

The v0.1 SCREAMING_CASE sketch (`DAY_ACTION`, `CHALLENGE_STEP`, `DUSK_DISCARD`, …) was never implemented; the engine's PascalCase `Command` union in §9.1 is the wire format. Notable shape decisions: there is no generic `ChallengeStep` — each Challenge step has its own command (`FinishStep1bIntel`, `DeclareIntervention`/`DeclineIntervention`, `ResolveForcedChoice`, `InvokeReply`/`DeclineReply`, `AllocateSources`, `ConcedeOrFail`); a Work-an-anchor attempt uses the same step commands after `NightAction{kind:'WorkAnchor'}`.

Engine response: ordered events, then the projected per-viewer state. Illegal commands never partially mutate state.

---

## 3. Events (engine → log → clients)

All events: `{ type, payload, visibility: 'public' | { seat: Seat } | 'server', seq }`; `seq` is assigned by the engine as the event is emitted. Engine events are past tense and immutable.

> **Implementation note (v0.2).** The table below is the v0.1 design vocabulary. The engine emits its own, larger set (about 150 types — e.g. `AttemptDeclared`, `InterventionInvoked`, `SourcesAllocated`, `RequirementsRead`, `StageCleared`, `EndeavourEnded`, `PointRecorded`, `PointsAwarded`, `CycleClosed`); the authoritative list is whatever `packages/engine/src` emits, and the client's `describe.ts` renders the common ones. Setup emits `GameStarted` (**server-only**; payload `{ gameId, specVersion }` — the seed is not in the event but in `state.meta.seed`, stripped by `project()`), `SituationsDealt`, `QueueCreated`, `AsideSet`, `SeedPowerPlaced`, `ArrivalCreated`, `GatehousePlaced`. Clients must ignore unknown event types.

| Family | Events |
|---|---|
| lifecycle | `GameCreated`, `SeatsFilled`, `GameStarted`, `PhaseChanged`, `CycleEnded`, `DayEnded`, `DuskEntered`, `NightStarted`, `NightEnded`, `AftermathStarted`, `AftermathStepCompleted`, `GameEnded` |
| setup | `SituationsDealt` (public positions), `QueueCreated`, `AsideSet`, `SeedPowerPlaced`, `OpeningArrivalsResolved`, `SpecialistsPlaced`, `HandsDrawn`, `SetupCompleted` |
| Day | `DayActionTaken`, `SuppliesGained`, `CardsDrawn`, `PlanPrepared`, `PlanReclaimed`, `DayPlanPlayed`, `ToolDeployed`, `HoldingHired`, `SituationSteered`, `SituationSealed`, `SituationIntroduced`, `PowerRelocated`, `PowerContained`, `PowerDemobilised`, `SpecialistRecruited`, `GrogDispersed`, `FatigueRecovered`, `Passed`, `IntelRevealed` |
| Dusk | `CardsDiscarded`, `IntelSpent`, `CommitmentDeclared`, `NightDeclined`, `ResponsesGranted` |
| Night | `BeatSpent`, `AttemptStarted`, `RouteDeclared`, `AnchorDeclared`, `InterventionInvoked`, `InterventionCancelled`, `InterventionApplied`, `ReplyInvoked`, `AllocationFrozen`, `CastRecorded`, `CounterMagicApplied`, `RequirementRead`, `StageCleared`, `StageFailed`, `ClauseConceded`, `SalvageStarted`, `AttemptOverrun`, `EndeavourSecured`, `EndeavourSalvaged`, `EndeavourWithdrawn`, `DriveFired`, `PowerBroke`, `PowerRevealed`, `AnchorSucceeded`, `CreatureRemoved`, `StunApplied`, `EffortSpent`, `FatigueGained` |
| Aftermath | `ContainmentDischarged`, `CaptureRecorded`, `DeparturesResolved`, `RewardHoldingGained`, `HoldRecorded`, `HoldPaid`, `SituationIncomeCapped`, `SituationsSacrificed`, `PointsAwarded`, `FatigueAged`, `CycleClosed` |
| recovery | `ReservedPermanentsPlaced`, `PlanDestinationsChosen`, `PlanDestinationsRevealed`, `PlanReplaced` |
| end | `GameEnded`, `MatchConceded` |

Private events carry `visibility:{seat}`: e.g. `CardDrawn`, `PlanIdentityRevealed` (owner), `OpeningProfileChosen` (World), `RecoveryDestinationChosen`. Public events never include hidden fields. Where an event payload includes a face-down object, payload carries only its public ref/id.

---

## 4. Queries (server → engine)

| Query | Returns |
|---|---|
| *(implemented: `project`, `legalCommands`/`legalFor`, `replayHash`; the rest are design-only and not exported)* | |
| `project(state, viewer)` | `ClientState` with per-viewer redaction (see domain-model §9) |
| `legalCommands(state, seat)` | `CommandDescriptor[]` (type, expected phase/step, required inputs, enabled/disabled reason) |
| `visibility(state, fieldPath)` | visibility tag (debug/validation) |
| `scorePreview(state)` | current score, recorded-but-unawarded totals, Situation-income composition |
| `situationView(state, situationId)` | current panel routes/clauses, open/closed, seals, due state, available actions |
| `challengePreview(state, attemptId)` | current step, legal inputs, frozen elements |
| `replayHash(events)` | deterministic state hash for tests |

Queries must be pure and must not mutate state; queries never accept another seat's token to access private data.

---

## 5. Redaction rules

1. Snapshot/log/query output is projected per viewer; no field tagged `SRV` or `PRIV:<other>` is serialised.
2. Private events are filtered by seat at fan-out; an observer receives only public.
3. Error payloads must not include hidden identifiers/values; they report codes + rule IDs only.
4. Event payload shapes are fixed per event type (no per-viewer shape variation that leaks cardinality beyond the rules' public information).
5. Reveal events (`ItemRevealed`, `PlanIdentityRevealed`) atomically convert the field to public for all viewers; later snapshots/events carry it.
6. Tests must include a redaction fuzz check: for every event type, assert that no serialised payload contains forbidden partitions (hand contents, deck order, hidden identities).

---

## 6. Timing, reconnects, spectators

- **Reconnect (implemented):** the client reopens the WebSocket with its token and receives a fresh `welcome` (snapshot + legal + `deadlineAt`); `GET /api/tables/:id/state?token=` returns the same snapshot over REST. There is no `ACK_STATE`; the client applies the snapshot and continues. The production client reconnects automatically with backoff.
- **Timers:** optional per-table `timerSeconds` (0 = off, max 300) chosen at create. On expiry the server submits the default legal command for the current decision — never a hidden choice. The exact default table is `DEC-GAME-07` in `decisions.md`; a Night Reconnoitre/Regroup Reply window defaults to `DeclineReply`. If the phase default is missing or the engine would refuse it (checked by a dry-run `reduce`), the server falls back to the first legal decline (`DeclineReply`, `DeclineIntervention`, `FinishStep1bIntel`); only a window with no legal non-inventive answer gets no deadline (`deadlineAt: null`). `deadlineAt` (ISO-8601 UTC string, e.g. `"2026-11-03T12:00:00.000Z"`, or null) is sent on `welcome`, every `events` message and `/state`; timers are re-armed after a server restart.
- **Spectators:** opt-in per table (`allowSpectators` at create); `viewer='observer'`; public projection only; any message on an observer socket other than `Ping` (→ `pong`) is answered with `ILLEGAL_COMMAND`. Limits per DEC-GAME-08.
- **Versioning:** `specVersion` (`RC1.0.0`) is stored in game state and reported by `/health` with the table-file `schemaVersion` (2); the server does **not** reject clients by version (the client is served by the same server). Table files record `schemaVersion`, the engine stamp `{ specVersion, dataHash, buildHash?, gitSha? }`, the `createGame` options (`setup`) and the command log; tables that fail the replay check are view-only (§1, DEC-STACK-11). Games in progress are checked at load (before timers are re-armed); finished games are checked on first access.
- **Heartbeat:** the server pings every WebSocket every 25 s and terminates a socket that has not answered the previous ping (browsers answer automatically); a terminated observer no longer counts toward the spectator cap. Clients still reconnect on close.
- **Compression:** `permessage-deflate` is negotiated when the client offers it (all browsers do); frames under 1 KB are sent uncompressed. A full-state `welcome` is ~7.7 KB raw vs ~1.9 KB compressed on the wire; a mid-game `events` frame ~36 KB vs ~5 KB.

---

## 7. Error codes

**Engine rejections** (`CommandError.code`, returned as a WebSocket `error` with the engine's `message` and optional `rule`): `ILLEGAL_COMMAND` (rule refusal, e.g. window closed, cannot afford, would not change a requirement), `ILLEGAL_TARGET` (named target/source/choice invalid), `WRONG_PHASE`, `NOT_YOUR_TURN`, `UNKNOWN_COMMAND`. Messages are written to be player-readable and never name hidden identities (a guessed hidden Plan id gets the same error as a bogus id — DEC-ENGINE-08).

**Server/transport codes** (WebSocket `error`): `BAD_REQUEST` (invalid JSON, malformed envelope, bad/reused `commandId`), `STALE_STATE` (`expectedSeq` mismatch; carries a fresh snapshot), `SEAT_RECLAIMED` (token rotated by `/reclaim`; socket closed 4001), `SPECTATOR_LIMIT` (observer socket refused; closed 1013), `LEGACY_TABLE` (view-only legacy table, §1), `RATE_LIMITED` (per-socket message budget exhausted; the message was dropped — §1), `INTERNAL_INVARIANT` (accepted but not persisted, or a handler fault — nothing broadcast). `BAD_REQUEST` also covers a command over 4 KB. Close codes: 4001 seat reclaimed, 1013 spectator limit or slow consumer, 1008 message flood.

REST routes do not use these codes; they return an HTTP status with `{ error }` (§2.1).

Design codes from v0.1 that are **not** used: `INSUFFICIENT_RESOURCE` (affordability is `ILLEGAL_COMMAND`), `STEP_MISMATCH` (`WRONG_PHASE`), `DUPLICATE_COMMAND` (a duplicate is answered with the snapshot, not an error), `VERSION_MISMATCH`, `TABLE_FULL` (HTTP 409), `INVALID_INVITE` (HTTP 403), `GAME_ENDED` (`WRONG_PHASE`).

---

## 8. Protocol open questions

| ID | Question | Default |
|---|---|---|
| `DEC-PROTO-01` | WebSocket-only versus REST polling fallback | WebSocket primary; snapshot REST fallback (`GET …/state`) — **as implemented** |
| `DEC-PROTO-02` | Are Dusk discards public by card identity? | Yes, but only once **both** seats have submitted (hidden from the opponent until then) — as implemented |
| `DEC-PROTO-03` | Timer defaults | off by default; per-table 0–300 s; defaults per `DEC-GAME-07` — as implemented |
| `DEC-PROTO-04` | Observer access default | off; the creator opts in at table creation (no second-player consent step) — as implemented |
| `DEC-PROTO-05` | Command ordering under reconnect | client sends `expectedSeq` + `commandId`; server authoritative — as implemented |


---

## 9. Frozen in-game command and event interface (integration result)

This section resolves the naming/shape differences between `rules/core-loop.md`, `rules/creatures-powers.md`, `rules/holdings-intel-tags.md`, `rules/aftermath-scoring.md`, the client spec and the first draft above. **These names are normative.**

### 9.1 Commands

Matches `Command` in `packages/engine/src/types.ts` (v0.2). The actor is the socket's seat; the engine re-checks it for every command.

| Command | Owner / phase-window | Payload |
|---|---|---|
| `StartGame` | — | not accepted by `reduce` (`WRONG_PHASE`): the game is created by `createGame()` when `POST /api/tables/:id/start` is called (deal 5 minors I,II,III,I,II; queue 13; aside 12; seed power; opening arrivals; Gatehouse), leaving setup awaiting specialist placement |
| `PlaceOpeningSpecialist` | World, setup | `{ situationId, profileId, face:'up'|'down' }` — ≤3; placement public, identity `private:world` if down |
| `FinishOpeningPlacement` | World only, setup | `{}` — then resources, hands, first Dawn resolve automatically |
| `ChooseDawnRefill` | World, dawn:refill | `{ queueCardId }` (one of the two offered queue cards) |
| `PlaceReservedPermanents` | World, dawn:recovery | `{ assignments: [{permanentId, situationId|null}] }` — all at once, capacity applies |
| `RecoveryPlanDestinations` | both, dawn:recovery | `{ assignments: [{planId (instance id), situationId|null}] }` — secret until both submit |
| `DayAction` | active seat, day | `{ action }`, action kinds: `GainSupplies`, `DrawCard`, `PreparePlan{cardId,situationId}`, `ReclaimPlan{planId}`, `PlayDayPlan{cardId,choices?}`, `DeployCard{cardId,situationId?,targetId?,faceDown?}`, `HireGrog{holdingId,choices?}`, `Reconnoitre{creatureId,situationId,mode:'intel'|'reveal',itemId?}`, `Distil{creatureId}`, `Rest{creatureId}`, `Disperse{targetId,creatureId}`, `SteerSituation{situationId}`, `IntroduceSituation{queueCardId}`, `RelocatePiece{pieceId,destinationSituationId}`, `ContainPower{powerId}`, `DemobilisePower{powerId}`, `RecruitSpecialist{situationId,profileId,faceDown}`, `SealRoute{situationId,stage,route}`, `SpendIntel{situationId,itemId}` |
| `Pass` | active seat, day | `{}` — two consecutive passes end the Day |
| `SpendIntel` | Troupe; Dusk Intel window, Challenge step 1b | `{ situationId, itemId }` — one Intel counter; per-reveal compulsory chain |
| `SubmitDiscards` | each seat over the hand limit, dusk:discard | `{ cardIds: string[] }` — down to 7; repeated ids discard one copy each; hidden from the opponent until both submit |
| `CommitEndeavour` | Troupe, dusk:commit | `{ situationId, party: creatureId[1..3], carried: id[0..2] }` |
| `DeclineEndeavour` | Troupe, dusk:commit | `{}` |
| `NightAction` | Troupe, night | `{ action }`, action kinds: `Challenge{route,leaderId}` (stage is the endeavour's current stage), `Reconnoitre{personId,mode,itemId?}`, `Regroup{personId}`, `WorkAnchor{targetId,leaderId,grogPair?:{a,b}}`, `Withdraw{personId?}` — spends one beat |
| `FinishStep1bIntel` | Troupe, step 1b | `{}` |
| `DeclareIntervention` / `DeclineIntervention` | World, step 2 | `{ sourceKind:'power'|'preparedPlan'|'handPlan'|'specialist'|'worldGrog'|'complicate', sourceId, payment?:'safe'|'overdrive', choices? }` / `{}` |
| `ResolveForcedChoice` | Troupe, step 2b | `{ option }` |
| `InvokeReply` / `DeclineReply` | Troupe, step 3 or the Reconnoitre/Regroup Reply window | `{ planId, capability?, targetId? }` / `{}` |
| `AllocateSources` | Troupe, step 5 | `{ leaderCapability?, assistantId?, assistantCapability?, externalId?, externalCapability?, boost?:'push'|'vis', boostTargetId?, clauseAnswerCapability? }` — omit `leaderCapability` for a leader who contributes nothing; every named contribution must match a current clause (DEC-ENGINE-26); an omitted assistant/external capability defaults to the source's first matching one |
| `ConcedeOrFail` | Troupe, step 7 | `{ choice:'concede'|'fail' }` |
| `AftermathChoice` | decision owner, aftermath | `{ choice }`, kinds: `discharge{powerId}`, `endStep1`, `troupeReward{discardHoldingId?}`, `worldRewards{placements:[{definitionId,situationId|null}]}`, `cap{pointIds[]}`, `sacrifice{situationIds[]}` |
| `ConcedeMatch` | either seat, after start | `{}` — opponent wins immediately |
| `Ping` | any | `{}` — answered by the server with `{type:'pong'}`; never reaches the reducer over WS |

REST additions actually shipped: `POST /api/tables/:id/spectate`, `POST /api/tables/:id/reclaim`, `GET /api/tables/:id/state` (resync snapshot; there is no `?seq` delta form) and `GET /api/tables/:id/replay`. There is **no** `/hotseat` route: hot-seat play creates a table and joins it from the same device, holding both seat tokens client-side.

### 9.2 Canonical event names

*(v0.2: design vocabulary; the engine's emitted names differ in places — see the implementation note in §3.)* Authoritative event payloads live in the domain specs: `rules/core-loop.md` §12 (CORE/NIGHT), `rules/creatures-powers.md` §12 (CRE), `rules/holdings-intel-tags.md` (HOLD/INTEL), `rules/aftermath-scoring.md` AFT-005 (AFT/SCORE). Protocol-level canonical additions:

- **Reveals:** `IntelSpent`, `ItemRevealed` (canonical; replaces the earlier `IntelRevealed` sketch), `DriveFired`, `RevealDrivesResolved`.
- **Creature/power:** `PowerDeployed`, `PowerCopyReplaced`, `PowerSummoned`, `PowerRelocated`, `PowerContained`, `PowerDemobilised`, `PowerBroke`, `PowerRevealed`, `StrainChanged`, `UsedMarkerSet`, `SpecialistRecruited`, `SpecialistRelocated`, `AnchorDeclared`, `AnchorSucceeded`, `CreatureRemoved`, `StunApplied`, `EtherealPieceConsumed`, `EtherealPieceRemoved`, `GrogCreated`, `GrogProfileApplied`, `HoldingHired`.
- **Attempt:** `AttemptStarted`, `RouteDeclared`, `InterventionInvoked`, `ForcedChoiceResolved`, `InterventionCancelled`, `InterventionApplied`, `ReplyInvoked`, `AllocationFrozen`, `CastRecorded`, `CounterMagicApplied`, `RequirementRead`, `StageCleared`, `StageFailed`, `ClausesConceded`, `SalvageStarted`, `AttemptOverrun`, `EndeavourSecured`, `EndeavourSalvaged`, `EndeavourWithdrawn`.
- **Aftermath/cycle:** `ContainmentDischarged`, `CaptureRecorded`, `DeparturesResolved`, `RewardHoldingGained`, `PointRecorded`, `HoldRecorded`, `HoldPaid`, `SituationIncomeCapped`, `SituationsSacrificed`, `PointsAwarded`, `FatigueAged`, `CycleClosed`, `ReservedPermanentsPlaced`, `PlanDestinationsRevealed`, `RecoveryCompleted`, `PhaseChanged`, `CycleEnded`, `GameEnded`, `MatchConceded`, `CommandRejected`.

### 9.3 Resolution of client-integration gaps

| Gap | Resolution |
|---|---|
| Setup has no World placement command | `PlaceOpeningSpecialist` + `FinishOpeningPlacement` (above); identity `PRIVATE:world`, placement public |
| Day-turn Intel missing | `SpendIntel` is window-based (Day-turn start / Dusk / step 1b) |
| Aftermath step 1/3/4 choices | `AftermathChoice` discriminated union (discharge, reward discard, reward placement, panel choice); cap/sacrifice included |
| Night Reply for Reconnoitre/Regroup | `InvokeReply` |
| Spectator/hot-seat auth | REST `spectate` (spectator token); hot-seat has no route — the client creates and joins the table itself and holds both seat tokens (§9.1); observers receive public projection only |
| Command naming split | §9 names freeze; CORE/CREAT/AFT command tables are mapped 1:1 |
| Simultaneous secret projection | server projects `pending.recovery` as `{youChoose:boolean, waitingForSeat?}`; destinations revealed only after both |
| CommandDescriptor shape | implemented by `legalCommands` (DEC-ENGINE-16): `{ commandType, enabled, reason?/disabledReason?, input?: { example?, options? } }` |
| Welcome/resync schema | implemented as `{ type:'welcome', gameId, seat, seq, deadlineAt, state, legal[] }`; resync is a fresh `welcome` (reconnect) or `GET …/state`; no `pendingDecision`/`serverTime` (pending decisions are in `state.pending` / `state.aftermath.decision`) |
| Deadlines | optional `deadlineAt` on welcome/events when timers enabled |
| Hidden-entry metadata | setup/Recruit/Deploy events carry `{face, identityRef?}`; identityRef omitted when down |
| Typed event payloads | JSON Schemas generated from the event tables in the domain specs |
| Challenge-step timers | enabled only for decline windows (`FinishStep1bIntel`, `DeclineIntervention`, `DeclineReply`); forced choice (2b), allocation (5) and concede-or-fail (7) have no default and no deadline — see `DEC-GAME-07` |

### 9.4 Redaction additions

- Face-down World creature identity: **`private:world`** (not server-only) — the owner must be able to inspect its own hidden identity; other seat/observers receive a redacted reference.
- Face-down Plan identity: `private:owner` until revealed; marker/amount public.
- Opening placement/Recruit chosen profile: `private:world` until revealed; placement/type/time public.
- Deck order, RNG state, unseen set-aside Situations: `server`.
- Errors and event shapes must never disclose values from a private partition; cardinality follows only public information.

---

## 10. Deliberate deviations from v0.1 (implementation is normative)

| v0.1 design | Shipped behaviour | Why |
|---|---|---|
| Envelope carries `gameId` + `seatToken` per command | Token bound once at socket upgrade; envelope is `{type, commandId?, expectedSeq?, command}` | one auth point; tokens never repeated in frames |
| SCREAMING_CASE commands; generic `CHALLENGE_STEP`/`WORK_ANCHOR_STEP` with a step pointer | PascalCase engine commands, one per Challenge step (§9.1) | each step's payload is typed; the engine's pending step is the pointer |
| Separate `rejected` message for `STALE_STATE` | `error` with `code:'STALE_STATE'` plus `expectedSeq`, `state`, `legal` | one error channel; the snapshot lets the client resync without a round trip |
| Duplicate `commandId` returns the original outcome | Returns the *current* snapshot with `events: []`; reuse with a different body is `BAD_REQUEST` | the original events were already broadcast; no double effect |
| Client retries once automatically after `STALE_STATE` (CLIENT-API-53, CLIENT-UX-VEC-79) | Retry is offered once and sent only when the player confirms. It is offered only if the refreshed `legal` still accepts the command, and it resends the same `commandId` with a fresh `expectedSeq` (DEC-GAME-10) | an automatic resend could act on a board the player has not reviewed; dedupe-before-`expectedSeq` makes the confirmed retry idempotent |
| `ACK_STATE` | not implemented | every `events`/`welcome` carries the full projected state |
| Version rejection (`VERSION_MISMATCH`) | not implemented; `specVersion` stored and reported | client and server ship together |
| REST lobby under `/tables`, REST `concede`, `/hotseat`, `/resync?seq` | under `/api/tables`; concede is `ConcedeMatch`; hot-seat is client-side; resync is `/state` | smaller surface |
| Error codes `INSUFFICIENT_RESOURCE`, `STEP_MISMATCH`, `DUPLICATE_COMMAND`, `TABLE_FULL`, `INVALID_INVITE`, `GAME_ENDED` | folded into the codes in §7 / HTTP statuses | engine has five rejection codes; messages carry the reason |
| Queries `visibility`, `scorePreview`, `situationView`, `challengePreview` | not implemented | the projected state carries the needed data |
| Spectators enabled "after both players agree" | creator opts in at table creation | no consent flow in v1 |
| Timers per command, 90 s default | per-table 0–300 s, off by default, defaults per DEC-GAME-07 | never auto-make a strategic or hidden choice |
| — (not in v0.1) | per-IP rate limits on create/join/spectate/reclaim; observer caps (DEC-GAME-08); `GET /api/data` card database; `GET /health` | abuse protection; client rendering |
| — (not in v0.1) | persisted command log + table schema version, load-time replay check, view-only legacy tables with `LEGACY_TABLE` (DEC-STACK-11); WS heartbeat; permessage-deflate; security headers; test-only `seed` on `/start` | rebuildable, verifiable games; deployability |
| — (not in v0.1) | 4 KB command cap, normalised command log, per-socket message budget (`RATE_LIMITED`/1008), outbound backpressure (1013), HTTP `headersTimeout` 10 s / `requestTimeout` 30 s, typed lobby bodies (R5) | a seated player cannot inflate the table file or the server's memory; abuse protection beyond the lobby |
