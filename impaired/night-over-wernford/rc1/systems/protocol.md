# Protocol — commands, events, queries and redaction

**Status:** v0.1 · owner: Lead · types refer to `domain-model.md`; engine API in `architecture.md`.
Transport default: **REST for lobby/table control + WebSocket for the live game channel.**

---

## 1. Envelope and sequencing

Every game has a strictly increasing `seq` (event sequence). Clients send the last `seq` they have applied.

**Client → server**

```json
{ "type": "command", "gameId": "...", "seatToken": "...", "commandId": "uuid",
  "expectedSeq": 42, "command": { "type": "DAY_ACTION", "action": { "kind": "GAIN_SUPPLIES" } } }
```

**Server → client**

```json
{ "type": "welcome", "gameId": "...", "seat": "troupe", "specVersion": "RC1.0.0", "seq": 42,
  "snapshot": { "state": { /* ClientState for this viewer */ }, "legal": [ /* CommandDescriptor[] */ ] } }
{ "type": "events", "seq": 44, "events": [ { "type": "PhaseChanged", "payload": {}, "visibility": "public" } ], "state": { /* ClientState */ } }
{ "type": "error", "commandId": "...", "code": "ILLEGAL_COMMAND", "message": "...", "detail": { "rule": "CORE-042" }, "seq": 42 }
{ "type": "rejected", "commandId": "...", "code": "STALE_STATE", "actualSeq": 45 }
```

Rules: server applies commands in order; `commandId` is idempotent (duplicate returns the original outcome); `expectedSeq` mismatch → `STALE_STATE` with the current snapshot; every accepted command produces ≥1 event and a new `seq`; events are broadcast only after persistence; private events are delivered **only** to their seat; observers get public events only.

---

## 2. Commands (client → engine)

> **Naming freeze (integration):** in-game command names are **PascalCase** and are defined authoritatively in **§9** below. The shape guidance in §2.1–§2.2 remains valid; where a name differs, §9 wins. The UI spec maps controls to the names in §9.

Commands are grouped by phase and validated by the engine (`reduce`). Names are stable; payloads are typed.

### 2.1 Lobby / game control (REST)

| Endpoint | Body | Response |
|---|---|---|
| `POST /tables` | `{ hostName, config? }` | `{ gameId, inviteCode, seat: 'troupe'|'world' }` |
| `POST /tables/:id/join` | `{ inviteCode, displayName }` | `{ seatToken, seat, snapshot }` |
| `POST /tables/:id/start` | `{ seatToken }` (host, both seats filled) | `{ ok }` |
| `POST /tables/:id/concede` | `{ seatToken }` | game ends, opponent wins |
| `GET /tables/:id` | — | public table info |
| `WS /tables/:id/socket?seatToken=` | — | live channel (welcome/snapshot/events/errors) |
| `GET /tables/:id/replay` | — | event log (participants; observers if enabled) |

### 2.2 In-game commands (WebSocket)

| Phase | Command type | Payload | Notes |
|---|---|---|---|
| setup | `START_GAME` | `{}` | host only; runs setup pipeline; emits `GameStarted` + deal events (deal ORDER public, hidden setup fields private/server) |
| Day | `DAY_ACTION` | `{ action: DayAction }` | exactly one action, includes cost payment; alternation engine-checked |
| Day | `PASS` | `{}` | two consecutive passes end Day |
| Dusk | `DUSK_DISCARD` | `{ cardIds }` | down to hand limit 7; public event `CardsDiscarded` (which cards discarded is public) |
| Dusk | `INTEL_REVEAL` | `{ situationId, targetId }` | spend Intel in the Dusk window; emits `IntelSpent` + `ItemRevealed` |
| Dusk | `COMMIT_NIGHT` | `{ situationId, party: CreatureId[1..3], carried: CarriedId[0..2] }` | declares target/party/carried |
| Dusk | `DECLINE_NIGHT` | `{}` | skips Night; Aftermath still runs |
| Night | `NIGHT_ACTION` | `{ action: NightAction }` | one per beat |
| Night | `CHALLENGE_STEP` | `{ step: 1|'1b'|2|'2b'|3|4|5|6|7, input }` | step pointer must match attempt state; inputs: route/leader, Intel targets, intervention source/costs, forced choice, Reply plan/targets, allocation+payment, clause answer |
| Night | `WORK_ANCHOR_STEP` | same shape, kind=anchor | anchor uses the Challenge pipeline with printed requirements as route |
| Night | `WITHDRAW` | `{ personId }` | ends endeavour; takes Fatigue |
| Aftermath | `AFTERMATH_CHOICE` | `{ step, choice }` | cap selection (whole awards), sacrifice selection, and any printed optional choices; all other steps auto-resolve |
| Recovery | `RECOVERY_PLACEMENT` | `{ permanentIds: id[] }` | World places reserved permanents at next Dawn |
| Recovery | `RECOVERY_PLAN_DESTINATIONS` | `{ assignments: { planId, situationId|null }[] }` | simultaneous reveal |
| Any | `CONCEDE_MATCH` | `{}` | opponent wins immediately |
| Any | `PING` / `ACK_STATE` | `{ seq }` | connection hygiene |

Engine response: ordered events, then the projected per-viewer state. Illegal commands never partially mutate state.

---

## 3. Events (engine → log → clients)

All events: `{ type, payload, visibility: 'public' | { seat: Seat } | 'server' }` and a `seq` assigned at persistence. Engine events are past tense and immutable.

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

- **Reconnect:** client fetches `GET /tables/:id` + opens WS with token; server replies `welcome` with snapshot + legal commands; client may then `ACK_STATE`.
- **Timers:** optional per-command timer managed by server; on expiry server submits the default legal command (`PASS`, `DECLINE_NIGHT`, or `AFTERMATH_CHOICE` default) — never a hidden choice. The exact default table is `DEC-GAME-07` in `decisions.md`; a window with no non-inventive default (or whose default the engine would refuse, checked by a dry-run `reduce`) gets no deadline (`deadlineAt: null`).
- **Spectators:** opt-in; `viewer='observer'`; only public projection; no command channel.
- **Versioning:** server rejects clients with mismatched `specVersion`; event schema version stored per game.

---

## 7. Error codes

`ILLEGAL_COMMAND`, `WRONG_PHASE`, `NOT_YOUR_TURN`, `INSUFFICIENT_RESOURCE`, `ILLEGAL_TARGET`, `STEP_MISMATCH`, `STALE_STATE`, `DUPLICATE_COMMAND`, `VERSION_MISMATCH`, `TABLE_FULL`, `INVALID_INVITE`, `GAME_ENDED`, `INTERNAL_INVARIANT`.

Every error carries `{ code, message, rule?: <spec id> }`. HTTP equivalents: 400 illegal, 409 state/version, 403 auth, 404 unknown.

---

## 8. Protocol open questions

| ID | Question | Default |
|---|---|---|
| `DEC-PROTO-01` | WebSocket-only versus REST polling fallback | WebSocket primary; snapshot REST fallback |
| `DEC-PROTO-02` | Are Dusk discards public by card identity? | Yes — discarded plans/cards are public in RC1.0 rules windows |
| `DEC-PROTO-03` | Timer defaults | none in v1; optional 90s per Day/Night command |
| `DEC-PROTO-04` | Observer access default | off; host enables after both players agree |
| `DEC-PROTO-05` | Command ordering under reconnect | client sends `expectedSeq`; server authoritative |


---

## 9. Frozen in-game command and event interface (integration result)

This section resolves the naming/shape differences between `rules/core-loop.md`, `rules/creatures-powers.md`, `rules/holdings-intel-tags.md`, `rules/aftermath-scoring.md`, the client spec and the first draft above. **These names are normative.**

### 9.1 Commands

| Command | Owner / phase-window | Payload |
|---|---|---|
| `StartGame` | host, setup | `{}` — runs deal (5 minors I,II,III,I,II; queue 13; aside 12), seed placement, opening arrivals, Gatehouse; leaves setup awaiting specialist placement |
| `PlaceOpeningSpecialist` | World, setup | `{ situationId, profileDefinitionId, face:'up'|'down' }` — ≤3, unused lost at finish; placement PUBLIC, identity PRIVATE:world if down |
| `FinishOpeningPlacement` | World/host, setup | `{}` — then resources, hands, first Dawn resolve automatically |
| `DayAction` | active seat, day | `{ action: DayAction }` where DayAction = `GainSupplies|DrawCard|PreparePlan{cardId,situationId}|ReclaimPlan{planId}|PlayDayPlan{cardId,choices}|Deploy{cardId,kind,target?}|Hire{holdingId}|ReconnoitreDay{situationId,mode,targetId?,effortFrom}|Distil{effortFrom}|Rest{creatureId}|Disperse{targetId}|Steer{situationId}|Seal{situationId,stage,route}|Introduce{}|Recruit{situationId,profileDefinitionId,face}|Relocate{permanentId,destinationSituationId}|Contain{powerId}|Demobilise{powerId}` |
| `Pass` | active seat, day | `{}` |
| `SpendIntel` | Troupe; Day-turn start, Dusk, Challenge step 1b | `{ situationId, targetId }` — one Intel counter; legality depends on current window; per-reveal compulsory chain |
| `DuskDiscard` | Troupe, dusk:discard | `{ cardIds: string[] }` — down to 7 |
| `CommitEndeavour` | Troupe, dusk:commit | `{ situationId, party: creatureId[1..3], carried: carriedRef[0..2] }` |
| `DeclineEndeavour` | Troupe, dusk:commit | `{}` |
| `NightAction` | Troupe, night | `{ action: NightAction }`, NightAction = `Challenge{stage,route,leaderId}|ReconnoitreNight{personId,mode,targetId?,situationId}|Regroup{personId}|WorkAnchor{targetId,anchorPair?,leaderId}|Withdraw{personId}` — spends one beat |
| `ChallengeStep` | depends on step | `{ attemptId, step: 1|'1b'|2|'2b'|3|4|5|6|7, input }`; input shapes per CORE §NIGHT-0xx (declare route/leader; Intel reveals; intervention source/payment; forced choice; Reply plan/targets; allocation+payment; final check/concede/fail) |
| `WorkAnchorStep` | depends on step | same shape; anchor requirements are read as the declared route |
| `InvokeReply` | Troupe, Reconnoitre/Regroup window | `{ planId, targets?, choices? }` — the one Reply for non-Challenge Night actions |
| `AftermathChoice` | decision owner per step, aftermath | `{ step: 1..8, choice: AftermathChoice }`, choice kinds: `dischargeResponse{powerId}|endDischarge{}|securedRewardDiscard{holdingId}|placeRewardHolding{definitionId,situationId|null}|panelChoice{effectId,option}|selectPaidAwards{pointIds[]}|sacrifice{situationIds[]}` |
| `PlaceReservedPermanents` | World, dawn:recovery | `{ assignments: [{permanentId, situationId|null}] }` — all at once, capacity applies |
| `RecoveryPlanDestinations` | both, dawn:recovery | `{ assignments: [{planId, situationId|null}] }` — secret until simultaneous reveal |
| `ConcedeMatch` | either, any time | `{}` — opponent wins immediately |
| `Ping` | any | `{}` |

REST additions: `POST /tables/:id/spectate` (observer token; opt-in), `GET /tables/:id/resync?seq` (snapshot + events since), `POST /tables/:id/hotseat` (dev-only second seat token). Setup: `POST /tables/:id/start` then WS commands above; the REST start endpoint is equivalent to `StartGame` + host `FinishOpeningPlacement` only when no interactive placements are requested.

### 9.2 Canonical event names

Authoritative event payloads live in the domain specs: `rules/core-loop.md` §12 (CORE/NIGHT), `rules/creatures-powers.md` §12 (CRE), `rules/holdings-intel-tags.md` (HOLD/INTEL), `rules/aftermath-scoring.md` AFT-005 (AFT/SCORE). Protocol-level canonical additions:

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
| Spectator/hot-seat auth | REST `spectate`/`hotseat`; observers receive public projection only |
| Command naming split | §9 names freeze; CORE/CREAT/AFT command tables are mapped 1:1 |
| Simultaneous secret projection | server projects `pending.recovery` as `{youChoose:boolean, waitingForSeat?}`; destinations revealed only after both |
| CommandDescriptor shape | `{ commandType, phase, window, actor, inputSchemaRef, enabled, disabledReason?, ruleId? }` |
| Welcome/resync schema | `{ type:'welcome'|'resync', gameId, seat, seq, state, legal[], pendingDecision?, serverTime }` |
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
