# Client API usage — `apps/web` protocol contract

**Status:** v0.1 kickoff · **owner:** WS5 / CONSOLE · **companions:** [`../protocol.md`](../protocol.md) (normative framing), [`../domain-model.md`](../domain-model.md) (state/visibility), [`../architecture.md`](../architecture.md) (transport/authority), [`ux-spec.md`](ux-spec.md) (screens), [`../testing/vectors/client-ux.md`](../testing/vectors/client-ux.md) (acceptance).

This file specifies **how the web client uses the protocol**: connection lifecycle, auth/seat handling, snapshot + event stream application, redaction expectations, optimistic-update rules, reconnect/replay, errors, timers, spectators, hot-seat, and the **complete UI control → planned command → expected events mapping**.

**ID scheme:** `CLIENT-API-nn` (API-facing client requirements), `DECISION: CLI-nn` (shared with `ux-spec.md`, continuing numbering), `SPEC-GAP-UI-nn` (referenced from `ux-spec.md` §23), `UI-…` (control/screen ids from `ux-spec.md`).

**Assumption** where `protocol.md`/`domain-model.md` are silent: the assumption is called out inline and listed in §18. **Command names in this file are the `protocol.md` message discriminators** (`DAY_ACTION`, `CHALLENGE_STEP`, …). The CORE rules spec (`rules/core-loop.md`) currently defines per-action PascalCase commands (`GainSupplies`, `DeclareAttempt`, …); the client-facing payload uses the protocol envelope, and §15.3 provides the reconciliation table for Lead integration (`SPEC-GAP-UI-16`).

---

## 1. Transport and endpoints

| ID | Channel | Use |
|---|---|---|
| `CLIENT-API-01` | **WebSocket** `WS /tables/:id/socket?seatToken=` (observer: `?observerToken=`) | live game channel: `welcome`, `events`, `error`, `rejected`, commands, `PING`/`ACK_STATE` (`protocol.md` §1, §2.1) |
| `CLIENT-API-02` | **REST** `POST /tables`, `POST /tables/:id/join`, `POST /tables/:id/start`, `POST /tables/:id/concede` | lobby/table control (`protocol.md` §2.1) |
| `CLIENT-API-03` | **REST** `GET /tables/:id` | public table info for waiting room, deep-link gate and resync fallback |
| `CLIENT-API-04` | **REST** `GET /tables/:id/replay` | event log for replay (participants; observers only if enabled) |
| `CLIENT-API-05` | **REST** `GET /data/:version` (assumed) | versioned card/Situation data bundle for data-driven rendering (WS4 `systems/data/*.json`), cached immutably; bundle `version` MUST equal the game's `specVersion` + data revision |

`CLIENT-API-06` The client MUST prefer the WebSocket channel after boot; REST is used only for lobby, initial join, resync fallback and replay (`DEC-PROTO-01`).

`CLIENT-API-07` All requests carry `Accept: application/json`; the client sends no credentials other than the seat token (no cookies in v1). CORS/CSRF policy is server-owned.

---

## 2. Connection lifecycle

```
            ┌──────────────┐  app boot / route enter
            │ disconnected │◀───────────────────────────────┐
            └──────┬───────┘                                │
                   │ open socket                            │ close / fatal
            ┌──────▼───────┐   auth ok + welcome           ┌┴─────────────┐
            │  connecting  │─────────────────────────────▶ │  syncing     │
            └──────┬───────┘                              └──────┬───────┘
                   │ transport error                             │ snapshot applied + ACK_STATE
            ┌──────▼───────┐                              ┌──────▼───────┐
            │ reconnecting │◀──── socket drop ─────────── │    live      │
            └──────┬───────┘                              └──────┬───────┘
                   │ retry budget exhausted                      │ game ended
            ┌──────▼───────┐                              ┌──────▼───────┐
            │  failed      │                              │    ended     │
            └──────────────┘                              └──────────────┘
```

| ID | State | Client behaviour |
|---|---|---|
| `CLIENT-API-08` | `disconnected` | no game data for the route; show route gate (lobby / join / "reconnecting…"). |
| `CLIENT-API-09` | `connecting` | open WS, show skeleton; queue nothing. |
| `CLIENT-API-10` | `syncing` | wait for `welcome`; apply `snapshot.state` + `snapshot.legal` atomically; send `ACK_STATE{seq}`; render. |
| `CLIENT-API-11` | `live` | accept `events`/`error`/`rejected`; process one command at a time; enable controls from `legal`. |
| `CLIENT-API-12` | `reconnecting` | exponential backoff with jitter: 0.5 s, 1 s, 2 s, 4 s, 8 s, 15 s, then every 30 s; banner with attempt count; commands disabled; reading allowed from last state. |
| `CLIENT-API-13` | `stale` | on `rejected{STALE_STATE}` do a snapshot resync (§9.2); one in-flight command is reconciled; disable commands until synced. |
| `CLIENT-API-14` | `failed` | after N=8 attempts or fatal auth/version errors, show blocking recovery screen: retry, reload, copy diagnostics (no hidden data). |
| `CLIENT-API-15` | `ended` | close command channel; show result; keep replay link. |

`CLIENT-API-16` The connection is **single-flight**: at most one unacknowledged command per seat connection; further UI clicks are ignored/disabled while pending. Heartbeat `PING` every 20 s; if no `pong`/frame for 2 intervals, treat as dropped (`CLIENT-API-12`).

`CLIENT-API-17` The client MUST NOT send commands on a non-`live` connection; drafts are held locally and the confirm button explains "reconnecting" (no auto-resend except the idempotent retry in §9.2).

---

## 3. Seat, invite and auth flow

### 3.1 Create

1. `UI-01` Create → `POST /tables` `{ hostName, config?: { timerSeconds?, allowSpectators?, hotSeat?, seedMode? } }`.
2. Response `{ gameId, inviteCode, seat, seatToken?, snapshot? }` (protocol: `{gameId, inviteCode, seat}`; `CLIENT-API-18` assumes **host seatToken is returned here** or in the first WS `welcome` — see SPEC-GAP-UI-17).
3. Client stores `{gameId, seat, seatToken}` in **memory** (+ `sessionStorage` for refresh reconnect; never URL/log).

### 3.2 Join

1. `/join/:inviteCode` → display name → `POST /tables/:id/join {inviteCode, displayName}`.
2. Response `{ seatToken, seat, snapshot }` (protocol §2.1); client stores in memory, navigates to `/table/:gameId`, opens WS with the token.
3. Seat assignment is server-chosen (the unfilled seat). The client must handle being placed in either seat and render accordingly.

### 3.3 Start

`POST /tables/:id/start {seatToken}` (host only; both seats filled) → `{ok}`. The server then emits `GameStarted` + setup events on the WS channel (`protocol.md` §2.2 lists `START_GAME`; `CLIENT-API-19` assumes REST start is the primary path and the WS `START_GAME` is the internal/pre-start command — see SPEC-GAP-UI-17).

### 3.4 Token handling rules

| ID | Rule |
|---|---|
| `CLIENT-API-20` | Seat token only in memory + `sessionStorage` (refresh-safe); never `localStorage` (persists across users/devices), never URL, never log/telemetry. |
| `CLIENT-API-21` | Any `403`/auth error clears token state and routes to `/join/:code` with a non-leaking message. |
| `CLIENT-API-22` | `VERSION_MISMATCH` (client spec/data bundle ≠ game version) shows a blocking reload screen; never attempt to interpret a newer/older event schema. |
| `CLIENT-API-23` | Full state wipe on logout/lobby return: store reset, disconnect, clear in-memory log, clear data caches with viewer-private content (none should exist). |
| `CLIENT-API-24` | Multiple tabs: one seat token may open multiple sockets read-only; the client must handle `DUPLICATE_COMMAND`/`STALE_STATE` gracefully; a "this table is open in another tab" banner is SHOULD. |

### 3.5 Rejoin / refresh

`CLIENT-API-25` Refresh on `/table/:gameId` → reconnect with the stored seat token → `welcome` → full resync; if the token is missing/expired show the join gate with a message. Rejoin never creates a new seat; it reuses the existing one.

---

## 4. Session bootstrap (`welcome`)

```ts
type WelcomeFrame = {
  type: 'welcome';
  gameId: string;
  seat: 'troupe' | 'world';
  specVersion: string;            // 'RC1.0.0'
  seq: number;
  snapshot: {
    state: ClientState;           // projected for this viewer (domain-model §9)
    legal: CommandDescriptor[];   // §15.2
  };
  timer?: { deadlineAt: string; remainingMs: number } | null;  // DECISION CLI-12
};
```

`CLIENT-API-26` Bootstrap order: connect → `welcome` → validate `specVersion`/data-bundle version → load data bundle if not cached → apply snapshot atomically → render route (setup/table/ended) → `ACK_STATE{seq}` → enable commands from `legal`.

`CLIENT-API-27` The client MUST render from `snapshot.state` only, never from a cached pre-reconnect state, and MUST discard any stale in-memory command draft that references entities no longer present (match against ids in the new snapshot).

`CLIENT-API-28` `ClientState` is the projection defined in `domain-model.md` §1–9. The client MUST treat unknown fields as opaque and ignored (forward-compatible), and unknown enum values as fatal only for security-relevant fields (visibility/step) — otherwise render a fallback label.

---

## 5. Commands

### 5.1 Envelope

```ts
type CommandFrame = {
  type: 'command';
  gameId: string;
  seatToken: string;
  commandId: string;      // uuid v4, idempotency key
  expectedSeq: number;    // last applied seq
  command: KnownCommand;  // protocol.md §2.2
};
```

`CLIENT-API-29` `commandId` MUST be generated per user intent and **reused for retries** (idempotency, `protocol.md` §1). `expectedSeq` MUST be the last successfully applied `seq` (not a locally incremented guess).

`CLIENT-API-30` The client MUST NOT batch multiple Day/Night actions into one command; one user intent = one command (`DEC-CORE-16` in the CORE spec).

`CLIENT-API-31` Commands are only constructed from the UI's explicit confirm action; the client never auto-sends (except server-driven defaults, which arrive as events, `CLIENT-API-52`).

### 5.2 Send → ack → event flow

```
UI confirm
  → disable confirm (pending), keep draft
  → send CommandFrame
  → (a) events frame(s) applied with new seq → clear pending, close composer
  → (b) error frame {code,message,rule} → show inline/toast, re-enable, no state change
  → (c) rejected frame {STALE_STATE, actualSeq} → resync then retry once (§9.2)
  → (d) no response before timeout (30 s) → treat as unknown outcome: request snapshot;
        if commandId appears in log, apply; else re-send once with same commandId
```

`CLIENT-API-32` **One in-flight command** per connection. The UI's pending state is visible on the confirmed control ("Submitting…") and blocks duplicate submissions of the same intent.

`CLIENT-API-33` On `DUPLICATE_COMMAND`, the client treats the command as successful: it does not show an error; it reconciles from the snapshot/events that accompany the connection and clears the pending state.

`CLIENT-API-34` `expectedSeq` mismatch is never "fixed" by incrementing blindly; resync from snapshot is required (`CLIENT-API-39`).

---

## 6. Event stream

### 6.1 Envelope

```ts
type EventsFrame = {
  type: 'events';
  seq: number;                 // new sequence after applying the batch
  events: Array<{
    seq: number;               // per-event seq (assigned at persistence)
    type: string;              // past tense, e.g. 'PhaseChanged', 'SupplyGained'
    payload: unknown;          // public shape for this viewer
    visibility: 'public' | { seat: 'troupe' | 'world' };
    spec?: string;             // optional rule id for log "why"
  }>;
  state?: ClientState;         // DECISION CLI-08: refreshed projection after the batch
  legal?: CommandDescriptor[]; // DECISION CLI-08: refreshed legality (assumed; SPEC-GAP-UI-10)
};
```

`CLIENT-API-35` Apply events **in order**; `lastSeq = frame.seq` after the whole batch is applied atomically. Partial application of a batch is forbidden (render once per frame).

`CLIENT-API-36` Gap detection: if `frame.events[0].seq > lastSeq + 1`, do not apply; request resync (`CLIENT-API-39`). Duplicate frames (`frame.seq <= lastSeq`) are ignored.

`CLIENT-API-37` Unknown event types: log a warning, keep them in the technical log, do not attempt state mutation **unless** a `state` projection accompanies the frame (then the projection is authoritative). This keeps old clients safe during additive event changes; a schema-breaking change bumps `specVersion` (blocking reload).

`CLIENT-API-38` Private event filtering is server-side (`protocol.md` §5): the client MUST NOT receive private events for the other seat. The client distinguishes `visibility` only for badge display ("private to you"), never for filtering decisions (it cannot decide visibility).

### 6.2 Store update sequence per frame

1. Validate `seq` (gap/duplicate).
2. Append `events` to `log` (with redacted payloads as delivered).
3. If `frame.state` present: replace `game` (atomic); else apply event reducers only for non-authoritative display caches (e.g. toasts, animations).
4. If `frame.legal` present: replace `legal`.
5. Re-render; announce relevant changes via live regions (`CLIENT-A11Y-04`).
6. Trigger local UX effects: toasts, sound/haptics (opt-in), focus moves on phase changes, `ACK_STATE` not needed for event frames.

`CLIENT-API-39` **Resync procedure:** `GET /tables/:id` (assumed to return `{seq, state, legal}` for the authenticated viewer; else a WS `RESYNC` request — DECISION CLI-14) → replace state/legal/log-since-snapshot (log is re-derived from the replay endpoint or kept locally with a marker "gap") → set `lastSeq` → re-enable controls. The client MUST NOT keep a corrupted event log after a gap; it marks the log "history gap — replayed from snapshot" until reloaded from replay.

---

## 7. Redaction expectations

`CLIENT-API-40` The client is **not** a redaction boundary; it trusts only the server projection and MUST NOT have logic that reveals hidden data. Redaction expectations enumerated for tests:

| Data | Expected in frames for Troupe | for World | for observer |
|---|---|---|---|
| Own hand identities | yes | yes | never |
| Opponent hand identities | never | never | never |
| Hand sizes | yes | yes | yes |
| Deck order/contents | never (only count) | never (only count) | never (only count) |
| Face-down World creature identity | never (public ref only) | yes (own) | never |
| Prepared Plan identity | only if own or known | own or known | only known |
| Prepared Plan marker/amount/placement | yes | yes | yes |
| Set-aside Situations | never | never | never |
| Recovery Plan destinations before reveal | never (own choice only as private ack) | same | never |
| Opening/Recruit hidden profile | never | own choice only | never |
| Error payloads | code/message/rule only; no hidden ids | same | same |
| Log payloads | redacted per viewer | redacted per viewer | public only |
| `pending.decision` | owner + public shape only | owner | public shape |

`CLIENT-API-41` The client MUST include a **payload audit** in dev/test builds: on every frame/snapshot, scan serialised JSON for forbidden fields (`hand`, `deckOrder`, `profileId` on face-down refs, `seed`, etc.); fail the Playwright test on detection (vectors `CLIENT-UX-VEC-*`).

`CLIENT-API-42` `seed` is never sent to clients (`domain-model.md` §1); the client MUST NOT display or log it. Replay tooling for test owners uses a server-side fixture, not the live client.

`CLIENT-API-43` Error messages received by a client MUST be shown verbatim only if the server guarantees non-leaking text (`protocol.md` §5.3); the client never constructs an error that names a hidden object.

---

## 8. Optimistic-update rules (none for authoritative state)

`CLIENT-API-44` **No optimistic mutation** of any authoritative state: resources, hands, board, scores, markers, phase. The only immediate local changes are presentational: focus, selection, pending spinners, open/close panels, draft inputs, hover previews.

`CLIENT-API-45` Selection/preview calculations MUST be derived from server-provided previews (`legal`, `challengePreview`, `scorePreview`) or from static data — never from client-side rule simulation for the authoritative outcome. The UI may display "you need X more" because it is presentational, but the confirm command is still server-validated.

`CLIENT-API-46` If a rejected command leaves a draft that is still valid, keep it; if the target/entity no longer exists, clear the affected selection with an explanation ("the target left play — choose again").

`CLIENT-API-47` Command animations (card moving, token placement) start only after the relevant event arrives; no pre-emptive movement.

`CLIENT-API-48` **Hot-seat exception:** the private-seat switch is a local presentation change, still gated on server sync for state; it never changes authoritative data.

---

## 9. Reconnect, resync and replay

### 9.1 Reconnect

`CLIENT-API-49` On socket drop: keep `lastSeq`, `game`, `legal`, log; set state `reconnecting`; disable commands; show banner. Reconnect with the same seat token.

`CLIENT-API-50` On `welcome` after reconnect: replace state/legal/log boundary atomically; if the snapshot `seq` equals `lastSeq` and the client's state hash matches (dev mode only), no visual change except "reconnected"; otherwise render the new snapshot and announce "state refreshed".

`CLIENT-API-51` In-flight command reconciliation: if the dropped connection had an unacked `commandId`, after resync check whether that command's events are present (by searching the log from the pre-drop seq or by server-provided `lastCommandOutcome` — assumed in `welcome`, SPEC-GAP-UI-17). If present → success; if absent → resend once with the same `commandId` and new `expectedSeq`. Idempotency makes this safe (`protocol.md` §1).

`CLIENT-API-52` Timer-driven defaults: on reconnect, the client may have missed a timeout default action. It applies the resulting events from the snapshot/log and shows "the engine acted while you were away: <default>" — never re-sends the missed choice.

### 9.2 Stale state / resync

`CLIENT-API-53` On `rejected{STALE_STATE, actualSeq}`: (1) resync; (2) if the rejected command's intent is still valid against the new state and was not already applied, retry **once** with a new `expectedSeq` and the same `commandId`; (3) otherwise show "the game moved on — review the board" and drop the draft.

`CLIENT-API-54` Gap in the event stream → resync; the client marks the affected wizard/step from the fresh snapshot (`attempt.step`), never from a locally incremented step number.

### 9.3 Replay

`CLIENT-API-55` Replay viewer requests `GET /tables/:id/replay` with the participant token (or observer token when enabled). Assumed response: `{ gameId, specVersion, seq, events: EventRecord[] }` (paginated if large; the client loads the full list for ≤10-cycle games — bounded size, `architecture.md` §10). The events are **already projected for the requesting viewer** by the server (`SPEC-GAP-UI-11`).

`CLIENT-API-56` Replay renders through the same components/store as live play with a replay adapter: `seq` scrubber, play/pause, step, jump-to-phase/beat, "jump to my turns", speed control (0.5×/1×/2×). No commands are constructed; `legal` is empty.

`CLIENT-API-57` Replay MUST NOT reveal private data that the viewer could not see at that seq point. For participant replays, private events are included only where `event.seq` has a seat-visibility match; the projection is server-side, and the client renders whatever it receives without inference.

`CLIENT-API-58` Replay determinism: the replay viewer exposes a dev-only "state hash" comparison between the live-play client snapshot and replayed state at the same seq (used by tests; hidden in production).

---

## 10. Error handling

| ID | Code (`protocol.md` §7) | Client reaction |
|---|---|---|
| `CLIENT-API-59` | `ILLEGAL_COMMAND` | toast + inline composer error; rule link if `rule` provided; refresh `legal`; keep draft if still valid |
| `CLIENT-API-60` | `WRONG_PHASE` | toast "Not in this phase"; resync; drop command |
| `CLIENT-API-61` | `NOT_YOUR_TURN` | toast "Not your move"; resync; drop command |
| `CLIENT-API-62` | `INSUFFICIENT_RESOURCE` | inline cost error showing required vs available from the last projection; refresh `legal` |
| `CLIENT-API-63` | `ILLEGAL_TARGET` | inline target error; clear invalid target; keep other choices |
| `CLIENT-API-64` | `STEP_MISMATCH` | wizard resync to `attempt.step` from snapshot; toast "The attempt advanced" |
| `CLIENT-API-65` | `STALE_STATE` | §9.2 resync + one retry |
| `CLIENT-API-66` | `DUPLICATE_COMMAND` | treat as success; clear pending |
| `CLIENT-API-67` | `VERSION_MISMATCH` | blocking reload screen (§3.4) |
| `CLIENT-API-68` | `TABLE_FULL` / `INVALID_INVITE` | lobby error screen/toast; no game state |
| `CLIENT-API-69` | `GAME_ENDED` | route to result; clear pending |
| `CLIENT-API-70` | `INTERNAL_INVARIANT` | blocking "game paused for diagnosis" screen with replay link; do not retry |
| `CLIENT-API-71` | transport error/timeout | §5.2(d)/§9; never double-submit without idempotent commandId |

`CLIENT-API-72` Error formatting: short human sentence + code in a details disclosure; no server stack traces in production; `rule` id becomes a "why?" link to the rules drawer.

`CLIENT-API-73` Telemetry: log `{gameId, commandType, code, seq, rule}` (no payload, no hidden data) for reliability monitoring; respect privacy settings.

---

## 11. Turn timers

`CLIENT-API-74` Timers are **optional and server-owned** (`DEC-PROTO-03`, `DECISION CLI-12`). When enabled, the client receives `deadlineAt` + `remainingMs` (§4) with each prompt/phase frame (assumed field; SPEC-GAP-UI-12). The client renders a countdown from `remainingMs` adjusted by performance.now, resyncing on each frame.

`CLIENT-API-75` The client NEVER auto-submits on expiry. When the server applies the default (`PASS`, `DECLINE_NIGHT`, `AFTERMATH_CHOICE` default), the resulting events/log label it "automatic (timeout)" and the UI shows what was applied (`protocol.md` §6).

`CLIENT-API-76` Countdown behaviour: normal >30 s; warning 30–11 s; critical ≤10 s; screen-reader announcements at 60/30/10 s only if the timer is enabled; pause visual updates when `document.hidden` (deadline still authoritative).

`CLIENT-API-77` Clock skew: the client uses server-provided `remainingMs` rather than comparing wall clocks; if `remainingMs` is missing/negative, show "time expired — waiting for engine".

---

## 12. Spectator filtering

`CLIENT-API-78` Spectator sessions use an observer token (endpoint assumed; SPEC-GAP-UI-06) and the `observer` projection: public state only, public events only, no commands (`protocol.md` §6).

`CLIENT-API-79` The spectator client MUST NOT open a seat command channel; UI hides all action panels; `legal` is empty; `CONCEDE_MATCH`/`PING` are the only frames even permitted (ping only).

`CLIENT-API-80` Spectator join is enabled only by the host after both seats consent in the lobby/settings (`DEC-GAME-03`, `DEC-PROTO-04`). If disabled, the observe endpoint returns 403 and the UI shows "Spectating is not enabled for this table."

`CLIENT-API-81` Observer replay: allowed only if the host enabled it; the replay frames are public-projected.

---

## 13. Local hot-seat mode

`CLIENT-API-82` Hot-seat runs on one device with **two seat identities**. The client receives/uses one viewer projection at a time: `activeViewer ∈ {troupe, world}`; only that viewer's private data is in memory and DOM (`ux-spec.md` §16).

`CLIENT-API-83` Switching viewer (after `HotSeatGate`):
1. Unmount private components; clear `session.private`, private log lines, and any in-memory copies of the previous viewer's hand/identity fields.
2. Load/receive the new viewer's projection (either from a second WS session for that seat, or a `SET_VIEWER` handshake — protocol lacks this, `SPEC-GAP-UI-07`; assumed approach: **two seat-token WS sessions** created in the lobby, only one actively rendered).
3. Render the gate, then the new private view.
4. Commands carry the acting seat's token; the server rejects wrong-seat commands (`NOT_YOUR_TURN`/`ILLEGAL_COMMAND`).

`CLIENT-API-84` The two connections must not both be active-rendered; at most one viewer's `game`/`legal`/private log slice is mounted at any moment. Public slices (board/log public events) may be cached once and shared.

`CLIENT-API-85` No private data in `localStorage` in hot-seat mode; `sessionStorage` may hold the two seat tokens for refresh recovery but never hands/identities. On leaving hot-seat, clear both.

`CLIENT-API-86` Hot-seat seat switch is local only; it does not emit game commands and does not advance turn state.

---

## 14. UI control → command → expected events

Every control that mutates authoritative state appears here. Controls that are purely local (open drawers, filters, theme) are not commands. Payload sketches are minimal; exact payload types come from `protocol.md`/engine types (`SPEC-GAP-UI-18`). Command names are the protocol discriminators; the CORE-spec PascalCase equivalent is in §15.3.

### 14.1 Lobby, seat and setup

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| `UI-01` Create table | `POST /tables` | `{hostName, config}` | none | (REST) table created | route to waiting room; store gameId/invite/seat/token |
| `UI-03` Join table | `POST /tables/:id/join` | `{inviteCode, displayName}` | invite valid, seat free | (REST) joined | store token/seat; route to table |
| `UI-02` Start game (host) | `POST /tables/:id/start` (WS `START_GAME`) | `{seatToken}` | host, both seats filled | `GameStarted`, `SeatsFilled`, setup events | switch to setup wizard (`UI-04`) |
| `UI-04` Place opening specialist | `SETUP_SPECIALIST_PLACE` (**assumed**, SPEC-GAP-UI-01) | `{situationId, profileId, faceDown, announcement}` | World in setup:specialists; ≤3 used; free support place; profile ∈16 | `SpecialistsPlaced` (public fields; identity private if face down) | token appears; composer stays open for next placement |
| `UI-04` Finish opening placements | `SETUP_COMPLETE` (**assumed**, SPEC-GAP-UI-01) | `{}` | World in setup:specialists | setup resources/hands events, `SetupCompleted`, `PhaseChanged{dawn}` | wizard advances to resources/hands/Dawn |
| `UI-04` Setup acknowledgements | none (auto) | — | — | `SituationsDealt`,`QueueCreated`,`AsideSet`,`SeedPowerPlaced`,`OpeningArrivalsResolved`,`HandsDrawn` | wizard steps render; no commands |
| `UI-02` Leave table | none (close socket) | — | — | — | route home; keep token for rejoin |
| `UI-42` Enable/disable spectators (host) | `PATCH /tables/:id/settings` (**assumed**, SPEC-GAP-UI-06) | `{allowSpectators, consentConfirmed}` | host; both seats consent | `TableSettingsChanged` (assumed) | spectator link shown/hidden |
| `UI-02` Invite copy/QR | local | — | — | — | clipboard/toast |

### 14.2 Day

All Day controls send `DAY_ACTION` with an `action.kind` discriminator (DECISION CLI-21). `PASS` is its own command.

| UI control (`ux-spec` §9.2) | Protocol command | Payload sketch | Server preconditions (summary) | Expected events | UI reaction |
|---|---|---|---|---|---|
| Gain Supplies | `DAY_ACTION` | `{kind:'GAIN_SUPPLIES'}` | own Day turn; action available | `DayActionTaken`, `SuppliesGained` | supply chip +2 (capped); action count −1 |
| Draw | `DAY_ACTION` | `{kind:'DRAW_CARD'}` | own Day turn | `DayActionTaken`, `CardsDrawn` (own card private; count public) | hand +1 or "deck empty — nothing drawn" |
| Prepare | `DAY_ACTION` | `{kind:'PREPARE_PLAN', cardId, situationId}` | own turn; card in hand; window intervention/Reply; not Day-only/cannot-prepare; ≤3 prepared; afford cost | `DayActionTaken`, `PlanPrepared` (placement/paid public; identity private), supply spend | face-down card + marker in zone; known count 3 max |
| Reclaim | `DAY_ACTION` | `{kind:'RECLAIM_PLAN', planId}` | own turn; own prepared plan (placed or unbound) | `DayActionTaken`, `PlanReclaimed` | card returns to hand; prepayment ends; known identity stays known |
| Play Day-only Plan | `DAY_ACTION` | `{kind:'PLAY_DAY_PLAN', cardId, targets, choices}` | own turn; Day-only window; targets/space legal; afford | `DayActionTaken`, `DayPlanPlayed`, card-effect events, card discard (CORE `CardDiscarded`) | resolving card shown beside action; then public discard |
| Deploy | `DAY_ACTION` | `{kind:'DEPLOY_CARD', cardId, target, announcement?}` | own turn; tool/deployable power/Attach; legal target; afford; Unique rules | `DayActionTaken`, `ToolDeployed`/`PowerDeployed`/`PermanentAttached` (assumed; CORE name `PermanentAttached`)/`PowerCopyReplaced` | token/card appears in equipment/slot/host; used markers |
| Hire | `DAY_ACTION` | `{kind:'HIRE_GROG', holdingId}` | own turn; controlled active holding; room | `DayActionTaken`, `HoldingHired`, `GrogCreated` | grog token at zone/covenant; supply spend |
| Reconnoitre (Day) | `DAY_ACTION` | `{kind:'RECONNOITRE', creatureId, situationId, mode:'intel'|'reveal', revealItemId?}` | own turn; creature with printed effort has available effort; mode available | `DayActionTaken`, `EffortSpent`, `IntelGained` or `ItemRevealed`, then any `DriveFired`/`PowerBroke` | zone Intel +1 or item flips face up; drives interstitial |
| Distil | `DAY_ACTION` | `{kind:'DISTIL', creatureId}` | creature with printed effort + positive Magic; 2 Supplies | `DayActionTaken`, `EffortSpent`, `SuppliesSpent`, `VisGained` | Vis +1 (cap 3) |
| Rest | `DAY_ACTION` | `{kind:'REST', creatureId}` | own turn; creature with printed effort; 1 Supply | `DayActionTaken`, `SuppliesSpent`, `FatigueRemoved?`, `EffortRestored` | fatigue marker cleared; effort +1 ≤2 |
| Disperse | `DAY_ACTION` | `{kind:'DISPERSE', targetId}` | own turn; 3 Supplies + 1 effort; target is World specialist/grog/attachment anywhere incl. reserve | `DayActionTaken`, `GrogDispersed`/`CreatureRemoved`/`AttachmentDiscarded` (+reveal if face down) | target leaves play; reveal if hidden |
| Steer | `DAY_ACTION` | `{kind:'STEER', situationId}` | World turn; not steered today; live position > I; afford base+modifiers | `DayActionTaken`, `SteerUsed`, `SituationSteered` | position marker −1; no arrival; Steer marker used |
| Introduce | `DAY_ACTION` | `{kind:'INTRODUCE', queueCardId}` | World turn; queue non-empty; card ∈ next two; 1 Supply | `DayActionTaken`, `SituationIntroduced`, `SituationEntered`, `ArrivalResolved*` | new zone appears (creation order); queue shrinks |
| Relocate | `DAY_ACTION` | `{kind:'RELOCATE', pieceId, destinationSituationId}` | World turn; power/specialist; destination legal room; afford printed price | `DayActionTaken`, `PowerRelocated`/`SpecialistRelocated` | token moves; state preserved |
| Contain | `DAY_ACTION` | `{kind:'CONTAIN', powerId}` | World turn; power with Strain (zone/reserve); 1 Supply | `DayActionTaken`, `StrainReduced`, `PowerUnbroken?` | Strain −2; used markers unchanged |
| Demobilise | `DAY_ACTION` | `{kind:'DEMOBILISE', powerId}` | World turn; power at Strain 0 (zone/reserve); 1 Supply | `DayActionTaken`, `PowerDemobilised`, discard/cease | power leaves play |
| Recruit | `DAY_ACTION` | `{kind:'RECRUIT', situationId, profileId, faceDown, announcement}` | World turn; zone with World holding + free support; 2 Supplies; profile ∈16 | `DayActionTaken`, `SpecialistRecruited` (public fields; identity private if hidden) | token at zone; hidden rendering |
| Seal | `DAY_ACTION` | `{kind:'SEAL', situationId, stage, routeId}` | World turn; no seal on that stage; other route open at current position | `DayActionTaken`, `SealPlaced` | seal marker; route closures + award note |
| Pass | `PASS` | `{}` | own Day turn | `Passed`; if second in a row `DayEnded`, `DuskStarted` | pass counter; Day ends |
| Intel reveal (Day start window) | `INTEL_REVEAL` (assumed available in Day window, SPEC-GAP-UI-02) | `{situationId, targetId}` | Troupe Day turn start, before action; Intel ≥1 there; face-down item exists | `IntelSpent`, `ItemRevealed`, drives/breaks | Intel −1; item revealed |
| Concede match | `CONCEDE_MATCH` | `{}` | any time, either seat | `MatchConceded`, `GameEnded` | result screen |

`CLIENT-API-87` Day composers MUST be built from `legal[]` descriptors for that action; the table above is the intent, the server remains authoritative. Where a target is missing from `legal`, the control is disabled with the descriptor's `reason` (SPEC-GAP-UI-03).

### 14.3 Dusk

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Discard excess | `DUSK_DISCARD` | `{cardIds}` (exactly hand−7) | phase dusk:discard; hand > 7; choices private until both | `CardsDiscarded` per seat (identities public at reveal) | hand count down; reveal log |
| Dusk Intel spend | `INTEL_REVEAL` | `{situationId, targetId}` | dusk:intel; before commit/decline; Intel ≥1; face-down item there | `IntelSpent`, `ItemRevealed` (+drives) | Intel −1; item revealed |
| Commit night | `COMMIT_NIGHT` | `{situationId, party:[1-3 ids], carried:[0-2 ids]}` | dusk:commit; live target; party eligible; carried eligible; fixed afterwards | `CommitmentDeclared`, `ResponsesGranted`, `NightStarted`, `PhaseChanged{night}` | party locked banner; Night HUD |
| Decline night | `DECLINE_NIGHT` | `{}` | dusk:commit; legal always (forced if no legal commit) | `NightDeclined` (CORE `NightSkipped`), `ResponsesGranted`, `PhaseChanged{aftermath}` | Night skipped summary → Aftermath |

### 14.4 Night (outside the Challenge wizard)

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Challenge | `NIGHT_ACTION` | `{action:{kind:'CHALLENGE'}}` / CORE `Challenge{}` | night; no attempt; current stage route open | `BeatSpent`, `AttemptStarted`, step 1 window | wizard opens at step 1 |
| Work an anchor | `NIGHT_ACTION` | `{action:{kind:'WORK_ANCHOR', anchorTargetId, leaderId, grogPair?}}` / CORE `WorkAnchor{}` | night; face-up creature with anchor at active Situation; power unbroken; leader eligible | `BeatSpent`, `AttemptStarted` (anchor), step 1b/window | wizard opens (anchor mode) |
| Reconnoitre (Night) | `NIGHT_ACTION` | `{action:{kind:'RECONNOITRE', personId, mode, revealItemId?}}` / CORE `Reconnoitre{}` | committed or home person with available effort; active Situation; mode available | `BeatSpent`, `ReplyWindowOpened` → reply command → `EffortSpent`, `ReconnoitrePerformed`, `IntelGained`/`ItemRevealed` (+drives) | reply prompt then result |
| Regroup | `NIGHT_ACTION` | `{action:{kind:'REGROUP', personId}}` / CORE `Regroup{}` | committed person | `BeatSpent`, `ReplyWindowOpened` → reply → `EffortRestored` | effort +1 |
| Reply to Reconnoitre/Regroup | `NIGHT_REPLY` (**assumed**, SPEC-GAP-UI-14) | `{planInstanceId? | decline:true, choices?}` | reply window for that action | `ReplyInvoked`/`ReplyDeclined`, effects | effect applied |
| Withdraw | `WITHDRAW` | `{personId}` / CORE `Withdraw{}` | committed person; no windows open | `BeatSpent`, `FatigueGained`, `EndeavourWithdrawn`, `NightEnded` | endeavour summary → Aftermath |
| Concede match | `CONCEDE_MATCH` | `{}` | any time | `MatchConceded`, `GameEnded` | result |

### 14.5 Challenge/anchor wizard (`CHALLENGE_STEP` / `WORK_ANCHOR_STEP`)

| Step/UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Step 1 Declare route (challenge) | `CHALLENGE_STEP` | `{step:1, input:{kind:'challenge', routeId, leaderId}}` / CORE `DeclareAttempt{}` | step 1; route open at current panel; leader committed with effort | `RouteDeclared`, `BeatSpent`, step 1b window | step rail advances; frozen route/leader shown |
| Step 1 Declare anchor pair (anchor) | `WORK_ANCHOR_STEP` | `{step:1, input:{anchorTargetId, leaderId, grogPair?}}` | face-up anchored target; unbroken power; grog pair if grog | `AnchorDeclared`, `BeatSpent` | step 1b |
| Step 1b Intel spend | `CHALLENGE_STEP` / `WORK_ANCHOR_STEP` | `{step:'1b', input:{situationId, targetId}}` / CORE `SpendIntel{}` | step 1b; Intel at active Situation; face-down item | `IntelSpent`, `ItemRevealed` (+drives/breaks between spends) | item revealed; can spend again or finish |
| Step 1b finish | `CHALLENGE_STEP` | `{step:'1b', input:{done:true}}` / CORE `FinishStep1bIntel{}` | step 1b | `IntelPhaseEnded` (assumed), step 2 window | step 2 opens |
| Step 2 decline intervention | `CHALLENGE_STEP` | `{step:2, input:{decline:true}}` / CORE `DeclineIntervention{}` | step 2, World actor | `InterventionDeclined` (assumed), step 3 window | Reply prompt |
| Step 2 declare intervention | `CHALLENGE_STEP` | `{step:2, input:{sourceKind, sourceId, choices, payment}}` / CORE `DeclareIntervention{}` | step 2; eligible local source; affordable; effect changes attempt; targets legal | `InterventionInvoked` (invoked Plan identity in the public payload), `CastRecorded` (spell), supplies/response/strain events, `DriveFired`/`PowerBroke`, `InterventionApplied?` pending | pending effect described; forced choice or Reply |
| Step 2b forced choice | `CHALLENGE_STEP` | `{step:'2b', input:{option}}` / CORE `ResolveForcedChoice{}` | step 2b; Troupe; option printed & legal | `ForcedChoiceResolved` | step 3 |
| Step 3 decline Reply | `CHALLENGE_STEP` | `{step:3, input:{decline:true}}` / CORE `DeclineReply{}` | step 3; Troupe | `ReplyDeclined` (assumed), step 4 | pending effects read-only |
| Step 3 invoke Reply | `CHALLENGE_STEP` | `{step:3, input:{planInstanceId, choices}}` / CORE `InvokeReply{}` | step 3; eligible Plan; afford; cancellation needs intervention | `ReplyInvoked` (invoked Plan identity in the public payload), `TroupeRevealRecorded?`, `CastRecorded?`, `InterventionCancelled?`, drives/breaks | step 4 |
| Step 4 (auto) | none | — | engine applies pending effects | `InterventionApplied`, `StunApplied`, `AttemptPrevented?` | read-only; Prevent ends → summary |
| Step 5 Allocate & pay | `CHALLENGE_STEP` | `{step:5, input:{leaderContribution?, assistantId?, assistantContribution?, externalSource?, boost?, clauseAnswerCapability?}}` / CORE `AllocateSources{}` | step 5; slots ≤1 each; matching capabilities; affordability; clause choice if required | `AllocationFrozen`, `EffortSpent`, `FatigueGained` (push), `ToolUsed`, `VisSpent`, `CastRecorded?`, commitment drives/breaks, `AttemptNegated?` | locked package; step 6 |
| Step 6 (auto) | none | — | engine base Cast/Counter-Magic | `CastRecorded`, `CounterMagicApplied` | step 7 |
| Step 7 clear (auto or confirm) | `CHALLENGE_STEP` | `{step:7, input:{outcome:'clear'}}` (only if engine requests) | step 7; all clauses met | `RequirementRead`, `StageCleared`, `EndeavourSecured`/`Salvaged` | stage/endeavour summary |
| Step 7 concede | `CHALLENGE_STEP` | `{step:7, input:{outcome:'concede'}}` / CORE `ConcedeOrFail{choice:'concede'}` | step 7; unmet clauses; stage challenge | `RequirementRead`, `ClauseConceded`, `ClausesConceded`, `SalvageStarted`, `StageCleared` (+overrun if last-beat nonfinal) | concession dialog; Salvaging banner |
| Step 7 fail | `CHALLENGE_STEP` | `{step:7, input:{outcome:'fail'}}` / CORE `ConcedeOrFail{choice:'fail'}` | step 7; unmet clauses | `RequirementRead`, `StageFailed`, `AttemptFailed` (+overrun if last beat) | attempt closed; Night continues or overrun summary |

### 14.6 Aftermath

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Step 1 discharge response | `AFTERMATH_CHOICE` | `{step:1, choice:{kind:'discharge', responseId?, powerId}}` / AFT `AFTERMATH_CHOICE {step:1, kind:'discharge'}` | aftermath step 1; World; unused response ≥1; power has Strain; 1 Supply affordable | `ContainmentDischarged` | strain −1; responses/supplies update |
| Step 1 finish | `AFTERMATH_CHOICE` | `{step:1, choice:{kind:'endStep1'}}` | aftermath step 1; World | `AftermathStepCompleted{step:1}` | step 2 read-only |
| Step 3 reward placement | `AFTERMATH_CHOICE` | `{step:3, choice:{kind:'rewardPlacement', order, placements:[{rewardId, situationId|null}]}}` | step 3; World; pending reward holdings; destinations legal or reserve | `RewardHoldingGained` | holdings appear at zones/reserve |
| Step 4 panel choice | `AFTERMATH_CHOICE` | `{step:4, choice:{kind:'panelChoice', effectId, choice}}` | step 4; owner of the printed choice; legal options | panel effect events | effect log |
| Step 5 cap selection | `AFTERMATH_CHOICE` | `{step:5, choice:{kind:'cap', pointIds}}` | step 5; World; whole Situation-income awards; sum ≤4 and maximal | `SituationIncomeCapped`, `HoldPaid?` | paid/unpaid badges; score preview |
| Step 6 sacrifice | `AFTERMATH_CHOICE` | `{step:6, choice:{kind:'sacrifice', situationIds}}` | step 6; World; exactly live−5 | `SituationsSacrificed`, departures | zones leave; resolved pile |
| Steps 2, 7, 8 | none (auto) | — | — | `CaptureRecorded`, `DeparturesResolved`, `HoldRecorded`, `PointsAwarded`, `GameEnded?`, `FatigueAged`, `CycleEnded` | read-only stepper; award count-up; result or next Dawn |

### 14.7 Recovery (next Dawn, only when due)

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Place reserved permanents | `RECOVERY_PLACEMENT` | `{assignments:[{permanentId, situationId|null}]}` | dawn:recovery; World; capacity legal; all-at-once | `ReservedPermanentsPlaced` | reserve shrinks; tokens appear |
| Submit Plan destinations | `RECOVERY_PLAN_DESTINATIONS` | `{assignments:[{planId, situationId|null}]}` | dawn:recovery; each seat with unbound Plans; destinations live | `PlanDestinationsChosen` (private) → `PlanDestinationsRevealed` (both) | secret picker → simultaneous reveal |

### 14.8 System

| UI control | Protocol command | Payload sketch | Server preconditions | Expected events | UI reaction |
|---|---|---|---|---|---|
| Concede match | `CONCEDE_MATCH` | `{}` | any time, either seat | `MatchConceded`, `GameEnded` | result |
| Heartbeat | `PING` | `{}` | connected | (pong frame) | connection health |
| Sync ack | `ACK_STATE` | `{seq}` | after welcome/sync | — | server can measure sync |
| Rematch (result) | `POST /tables` (new table) | `{hostName, config}` | game ended | new table | lobby |
| Replay open | `GET /tables/:id/replay` | — | participant/observer enabled | replay data | replay route |
| Settings change | local | — | — | — | persists in `prefs` |

`CLIENT-API-88` Unknown/unsupported controls MUST be absent rather than emitted as a command with guessed payloads. If a capability is missing from `legal`, the control renders disabled.

---

## 15. Client state, descriptors and naming reconciliation

### 15.1 Client store contract (TypeScript)

```ts
type Seat = 'troupe' | 'world';

interface SessionSlice {
  gameId: string;
  seat: Seat;
  seatToken: string;            // memory only
  displayName: string;
  specVersion: string;
  connection: 'disconnected'|'connecting'|'syncing'|'live'|'reconnecting'|'stale'|'failed'|'ended';
  lastSeq: number;
  deadline?: { at: string; remainingMs: number } | null;
}

interface GameSlice {
  state: ClientState;           // projection from domain-model §9
  legal: CommandDescriptor[];   // §15.2
  receivedAt: number;
}

interface LogSlice {
  entries: EventRecord[];       // bounded 500; replay loads full history
  gap: boolean;                 // true after a resync with discarded history
}

interface UiSlice {
  openDialog: null | { kind: string; context?: unknown };
  selection: { zoneId?: string; tokenId?: string; cardId?: string; stage?: string; routeId?: 'A'|'B' };
  draft: unknown;               // composer draft (never sent without confirm)
  pendingCommandId: string | null;
  spectator: boolean;
  hotseat: { activeViewer: Seat; gated: boolean; mode: 'always'|'privateOnly' };
}
```

`CLIENT-API-89` `ClientState` and event payload types SHOULD be generated from a shared schema (engine types or JSON Schema in `systems/data/schema/`); hand-written client types are a drift risk (`SPEC-GAP-UI-18`). The client MUST NOT define a second set of game-state types.

### 15.2 `CommandDescriptor` (proposed shape)

```ts
type CommandDescriptor = {
  type: string;                     // protocol command discriminator
  window: string;                   // e.g. 'day:turn', 'night:attempt:step2', 'dusk:commit'
  inputs: InputDescriptor[];        // fields the composer should render
  enabled: boolean;
  reasons: string[];                // why disabled (player-facing, non-leaking)
  preview?: { costs?: Record<string, number>; effects?: string[]; targets?: TargetRef[] };
};
type InputDescriptor = {
  name: string; kind: 'choice'|'target'|'multi-select'|'number'|'boolean';
  required: boolean;
  options?: Array<{ value: string; label: string; enabled: boolean; reason?: string }>;
};
```

`DECISION: CLI-22` — The client renders composers from descriptors, never from a client-maintained rule list. **SPEC-GAP-UI-03** asks the Lead to freeze this shape in `protocol.md`.

`CLIENT-API-90` Server `reasons` are authoritative for disabled states; client-side additional reasons (e.g. "you are not this seat") are presentation-only and must not contradict the server.

### 15.3 Command/event naming reconciliation (integration input)

The CORE rules spec (`rules/core-loop.md`) writes commands as PascalCase per-action commands; the protocol writes generic message types. The client-facing wire format is the protocol; the mapping below tells the Lead which engine command each message carries.

| Protocol message (client sends) | Engine/CORE command (current spec draft) | Protocol events (client renders) | CORE event names where different |
|---|---|---|---|
| `START_GAME` / REST start | `CreateMatch` + setup pipeline | `GameStarted`, `SituationsDealt`, `QueueCreated`, `AsideSet`, `SeedPowerPlaced`, `OpeningArrivalsResolved`, `SpecialistsPlaced`, `HandsDrawn`, `SetupCompleted` | `DistrictDealt`, `ArrivalResolved`, `SpecialistPlaced`, `HandDrawn`, `ResourcesInitialized` |
| `SETUP_SPECIALIST_PLACE` (assumed) | `PlaceOpeningSpecialist` | `SpecialistsPlaced` | `SpecialistPlaced` |
| `SETUP_COMPLETE` (assumed) | `FinishOpeningPlacement` | `SetupCompleted`, `PhaseChanged` | — |
| `DAY_ACTION{kind:'GAIN_SUPPLIES'}` | `GainSupplies` | `DayActionTaken`, `SuppliesGained` | `SuppliesGained` |
| `DAY_ACTION{kind:'PREPARE_PLAN'}` | `PreparePlan` | `DayActionTaken`, `PlanPrepared` | — |
| … (all Day kinds, §14.2) | `DrawCard`, `ReclaimPlan`, `PlayDayPlan`, `DeployCard`, `HireGrog`, `Reconnoitre`, `Distil`, `Rest`, `Disperse`, `SteerSituation`, `IntroduceSituation`, `RelocatePiece`, `ContainPower`, `DemobilisePower`, `RecruitSpecialist`, `SealRoute` | `DayActionTaken` + action-specific | `SuppliesGained`, `CardDrawn`, `PlanPrepared`, … |
| `PASS` | `PassTurn` | `Passed`, `DayEnded` | — |
| `INTEL_REVEAL` | `SpendIntel` | `IntelSpent`, `ItemRevealed` | — |
| `DUSK_DISCARD` | `SubmitDiscards` | `CardsDiscarded` | — |
| `COMMIT_NIGHT` | `CommitEndeavour` | `CommitmentDeclared`, `ResponsesGranted`, `NightStarted` | `NightStarted` |
| `DECLINE_NIGHT` | `DeclineEndeavour` | `NightDeclined`, `ResponsesGranted`, `NightSkipped` | — |
| `NIGHT_ACTION{kind:'CHALLENGE'}` | `Challenge` | `BeatSpent`, `AttemptStarted` | `AttemptDeclared` |
| `NIGHT_ACTION{kind:'WORK_ANCHOR'}` | `WorkAnchor` | `BeatSpent`, `AttemptStarted` | `AttemptDeclared` |
| `NIGHT_ACTION{kind:'RECONNOITRE'}` | `Reconnoitre` | `BeatSpent`, `ReplyWindowOpened` → reply → `EffortSpent`, `ReconnoitrePerformed`, `IntelGained`/`ItemRevealed` | `ReplyWindowOpened` |
| `NIGHT_REPLY` (assumed) | `InvokeReply`/`DeclineReply` | `ReplyInvoked`/`ReplyDeclined` | — |
| `NIGHT_ACTION{kind:'REGROUP'}` | `Regroup` | `BeatSpent`, `ReplyWindowOpened` → reply → `EffortRestored` | — |
| `WITHDRAW` | `Withdraw` | `BeatSpent`, `FatigueGained`, `EndeavourWithdrawn` | `EndeavourEnded{outcome:withdrawn}` |
| `CHALLENGE_STEP{step:1}` | `DeclareAttempt` | `RouteDeclared`, `AttemptStarted` | `AttemptDeclared` |
| `WORK_ANCHOR_STEP{step:1}` | `DeclareAttempt{kind:'anchor'}` | `AnchorDeclared` | `AttemptDeclared` |
| `…_STEP{step:'1b'}` | `SpendIntel` / `FinishStep1bIntel` | `IntelSpent`, `ItemRevealed` | — |
| `…_STEP{step:2}` | `DeclineIntervention` / `DeclareIntervention` | `InterventionInvoked`, `InterventionCancelled`, `CastRecorded` (invoked Plan revealed) | `InterventionDeclared`, `PlanInvoked` |
| `…_STEP{step:'2b'}` | `ResolveForcedChoice` | `ForcedChoiceResolved` | — |
| `…_STEP{step:3}` | `DeclineReply` / `InvokeReply` | `ReplyInvoked`, `ReplyDeclined`, `InterventionCancelled` | — |
| `…_STEP{step:5}` | `AllocateSources` | `AllocationFrozen`, effort/vis/tool events, `AttemptNegated?` | `SourcesAllocated` |
| `…_STEP{step:7}` | `ConcedeOrFail` (outcome) | `RequirementRead`, `StageCleared`/`StageFailed`, `ClauseConceded`, `AttemptPrevented`/`AttemptNegated` | `AttemptFailed` |
| `AFTERMATH_CHOICE` | AFT `AFTERMATH_CHOICE` (already aligned) | `AftermathStepCompleted`, `ContainmentDischarged`, `CaptureRecorded`, `DeparturesResolved`, `RewardHoldingGained`, `HoldRecorded`, `HoldPaid`, `SituationIncomeCapped`, `SituationsSacrificed`, `PointsAwarded`, `FatigueAged`, `CycleEnded` | `PointRecorded` |
| `RECOVERY_PLACEMENT` / `RECOVERY_PLAN_DESTINATIONS` | AFT recovery commands (aligned) | `ReservedPermanentsPlaced`, `PlanDestinationsChosen`, `PlanDestinationsRevealed` | — |
| `CONCEDE_MATCH` | `ConcedeMatch` | `MatchConceded`, `GameEnded` | — |

`SPEC-GAP-UI-16` — **Two command naming systems are in flight.** The client spec/code should be built against the protocol envelope; the Lead should either (a) keep generic `DAY_ACTION`/`CHALLENGE_STEP` on the wire and map internally to CORE commands, or (b) rename protocol commands to the CORE PascalCase set. This document maps both so the client is not blocked; one must be frozen before implementation.

`SPEC-GAP-UI-18` — Event payload schemas are not typed/frozen in `protocol.md` (families only). The client renders from typed payloads; needs generated types or `data/schema/event.schema.json` for every event in §3 of the protocol.

### 15.4 Payload and transport security rules

| ID | Rule |
|---|---|
| `CLIENT-API-91` | The client sends no hidden data in commands except the sealed choice of the acting seat (e.g. which profile it chose for a hidden placement — that field is sent only to the server, never echoed to the other seat). |
| `CLIENT-API-92` | The client MUST NOT include hidden identifiers in command payloads it shouldn't know (e.g. the Troupe cannot send a face-down creature's profile id as a target — it targets by opaque public id). |
| `CLIENT-API-93` | Response shapes are fixed per event type; the client must not branch on per-viewer shape differences (a redaction signal is a bug). |
| `CLIENT-API-94` | WebSocket frames are JSON; binary frames are unsupported in v1; max frame size server-owned; the client must not send arbitrary frames besides known message types. |
| `CLIENT-API-95` | The client sanitises rendered text from server-provided strings (names, display names) — React escaping only, no `dangerouslySetInnerHTML`. |

---

## 16. Test and automation hooks

`CLIENT-API-96` Stable test ids (`data-testid`): `screen-<name>`, `zone-<situationId>`, `card-<publicId>`, `hand-card-<index>`, `btn-<action>`, `wizard-step-<step>`, `wizard-confirm`, `log-entry-<seq>`, `toast-<code>`, `phase-hud`, `prompt`, `pending`, `connection-badge`. Hidden identities MUST NOT receive test ids containing their identity.

`CLIENT-API-97` A dev-only `window.__CLIENT_DEBUG__` exposes `{lastSeq, viewer, stateHash(), legalCount, lastError}` (no hidden data) for Playwright assertions; disabled in production builds.

`CLIENT-API-98` Determinism for tests: fixtures pin `specVersion`, data bundle, and a scripted event log; the client is tested by injecting frames through a mock transport (`window.__CLIENT_DEBUG__.inject(frame)` dev-only) plus end-to-end runs against the real server.

`CLIENT-API-99` Redaction tests (Playwright) assert: for each screen, the serialised DOM does not contain the opponent's hand card names, hidden profile names, or deck order; errors show no hidden ids; console logs contain no payload dumps in production mode.

`CLIENT-API-100` Reconnect tests use a fault-injectable socket (drop after command sent, drop mid-Challenge, drop during secret choice) and assert snapshot+events sync, no duplicate side effects (commandId idempotency), and correct wizard step restoration.

---

## 17. Canonical sequences

### 17.1 Create → join → start → welcome

```
host:   POST /tables {hostName, config}          → 200 {gameId, inviteCode, seat:'troupe', seatToken}
guest:  POST /tables/:id/join {inviteCode, name} → 200 {seatToken, seat:'world', snapshot}
host:   POST /tables/:id/start {seatToken}       → 200 {ok}
both:   WS /tables/:id/socket?seatToken=…
        ← {type:'welcome', seat, specVersion, seq, snapshot:{state, legal}, timer?}
        → {type:'command', commandId, expectedSeq, command:{type:'PING'}}  (heartbeat only)
        ← {type:'events', seq, events:[{type:'GameStarted'}…], state, legal}
```

### 17.2 Day action with compulsory events

```
→ command {type:'DAY_ACTION', commandId:'c1', expectedSeq:42, command:{type:'DAY_ACTION', action:{kind:'RECONNOITRE', …}}}
← events  {seq:45, events:[
    {type:'DayActionTaken'}, {type:'EffortSpent'}, {type:'DriveFired'}, {type:'StrainChanged'},
    {type:'PowerBroke'}, {type:'SituationSteered'},   // compulsory chain, still inside the action
    {type:'IntelGained'}], state, legal}
render: zone Intel +1, power Strain/broken, situation position, action count
```

### 17.3 Challenge windows (intervention then Reply)

```
Troupe → CHALLENGE_STEP{step:1, input:{routeId:'A', leaderId:'ysabel'}}     ← RouteDeclared, BeatSpent
Troupe → CHALLENGE_STEP{step:'1b', input:{done:true}}                      ← (window closed)
World  → CHALLENGE_STEP{step:2, input:{sourceKind:'preparedPlan', …}}      ← InterventionInvoked …
Troupe → CHALLENGE_STEP{step:3, input:{planInstanceId:'the-answer…'}}      ← ReplyInvoked, InterventionCancelled
(both)    auto step 4 → 5 windows
Troupe → CHALLENGE_STEP{step:5, input:{leaderContribution:{capability:'Lockwork', level:2}, externalSource:{kind:'tool', id}, boost:{kind:'push'}}}
          ← AllocationFrozen, EffortSpent, FatigueGained, ToolUsed …
(both)    auto 6 → 7
          ← RequirementRead, StageCleared, EndeavourSecured
```

`CLIENT-API-101` Window ownership alternates by the engine's `activeSeat`/step; the client only enables the panel for the matching viewer. A stale screen must not allow "sneaking" a step: the server returns `STEP_MISMATCH`/`NOT_YOUR_TURN`.

### 17.4 Reconnect mid-Challenge

```
drop after step 3 submitted
client: state=reconnecting, lastSeq=87, inFlight='c42'
WS reconnect
← welcome {seq:88, snapshot state includes attempt.step:'5', legal:[…step5 inputs…]}
client: find 'c42' effect in snapshot/log (or welcome.lastCommandOutcome)
        → applied: clear pending, render step 5
        → not applied: resend {commandId:'c42', expectedSeq:88}
```

### 17.5 Hot-seat switch

```
World presses "Hide & pass"
  → unmount world private panels, clear world private slice, log private rows
  → render HotSeatGate("Hand the device to the Troupe")
Troupe taps gate
  → render troupe viewer (snapshot already held or refetch troupe token session)
  → mount troupe hand/identities
  (no command sent; server state unchanged)
```

---

## 18. Assumptions, decisions and SPEC-GAPs

### 18.1 Assumed protocol shapes (to confirm before build)

| ID | Assumption | Risk if wrong |
|---|---|---|
| `ASSUME-API-01` | `POST /tables` returns the host seat token (or the first `welcome` does). | Host cannot connect; easy fix. |
| `ASSUME-API-02` | `welcome`/`events` include `state` **and** refreshed `legal` (DECISION CLI-08). | Composer enablement would need an extra query per frame. |
| `ASSUME-API-03` | `welcome` may include `lastCommandOutcome` for in-flight reconciliation (§9.1). | Client resends idempotently (safe but slower). |
| `ASSUME-API-04` | Resync path is `GET /tables/:id` returning `{seq,state,legal}` for the authenticated viewer, or a `RESYNC` WS message. | No gap recovery; needs protocol addition. |
| `ASSUME-API-05` | Setup placement commands `SETUP_SPECIALIST_PLACE` + `SETUP_COMPLETE`. | Setup cannot be played online (blocking). |
| `ASSUME-API-06` | `NIGHT_REPLY` command for Reply windows on Reconnoitre/Regroup. | Those Reply windows cannot be used. |
| `ASSUME-API-07` | Observer join endpoint + observer token; `PATCH /tables/:id/settings` for spectator opt-in. | Spectator mode cannot ship. |
| `ASSUME-API-08` | Hot-seat runs two seat sessions on one device with one rendered viewer (§13). | Needs protocol/auth design. |
| `ASSUME-API-09` | Data bundle endpoint `GET /data/:version`. | Data-driven rendering would bundle data at build (acceptable fallback). |
| `ASSUME-API-10` | Replay response `{gameId, specVersion, seq, events[]}` projected for the requesting viewer (§9.3). | Replay needs a separate projection service. |
| `ASSUME-API-11` | `AFTERMATH_CHOICE` covers steps 1/3/4/5/6 as in §14.6. | Aftermath interactive steps blocked. |
| `ASSUME-API-12` | Timestamps/deadlines ISO-8601 UTC; seq is integer; `commandId` UUID. | Minor parsing fixes. |

### 18.2 Decisions (this file)

| ID | Decision |
|---|---|
| `DECISION: CLI-21` | `DAY_ACTION`/`NIGHT_ACTION` payloads use `kind` discriminators (`GAIN_SUPPLIES`, `PREPARE_PLAN`, …); challenge steps use `step` values `1, '1b', 2, '2b', 3, 4, 5, 6, 7` with per-step `input` unions. |
| `DECISION: CLI-22` | Composers render from `CommandDescriptor` (§15.2); no client rule lists. |
| `DECISION: CLI-23` | `lastAppliedSeq` advances only on applied frames/snapshot seq; client never derives seq locally. |
| `DECISION: CLI-24` | Command ack timeout = 30 s; then snapshot reconcile (§5.2d), never blind resend without `commandId`. |
| `DECISION: CLI-25` | In-memory log bounded at 500 events; older history via replay; gap flag after resync. |
| `DECISION: CLI-26` | `ACK_STATE` sent after welcome/snapshot application and after any resync. |
| `DECISION: CLI-27` | Telemetry opt-out stored in `prefs`; payloads never logged. |
| `DECISION: CLI-28` | On version mismatch, reload the data bundle once; if still mismatched → blocking screen. |
| `DECISION: CLI-29` | Reconnect backoff 0.5→30 s with jitter; max 8 attempts then manual retry. |
| `DECISION: CLI-30` | Data bundle cached by version (immutable URL) in Cache Storage/IndexedDB; never contains private data. |
| `DECISION: CLI-31` | Dev-only debug bridge `window.__CLIENT_DEBUG__` excluded from production builds by env flag. |
| `DECISION: CLI-32` | Toasts: 8 s auto-dismiss for info/success; errors persist until dismissed or resolved; critical errors block the action area. |
| `DECISION: CLI-33` | `PING`/`ACK_STATE` sent as protocol commands (not side-channel WS frames) to keep one command envelope. |
| `DECISION: CLI-34` | Replay pagination by `seq` cursor if the log exceeds 5 000 events (10-game bound per `architecture.md` §10 makes this unlikely). |

### 18.3 SPEC-GAPs (new/forwarded to Lead)

| ID | Gap | Proposed resolution |
|---|---|---|
| `SPEC-GAP-UI-01` | Setup has no World placement command in the protocol (`ux-spec` §5). | Add `SETUP_SPECIALIST_PLACE` + `SETUP_COMPLETE` (or an explicit setup:specialists window with `PlaceOpeningSpecialist`/`FinishOpeningPlacement`). |
| `SPEC-GAP-UI-02` | Day-window Intel reveal command missing. | Allow `INTEL_REVEAL` during the Troupe Day turn window; close automatically on the action command. |
| `SPEC-GAP-UI-03` | `CommandDescriptor` shape undefined. | Freeze §15.2 shape in protocol. |
| `SPEC-GAP-UI-04` | Aftermath step 1/3/4 choices not covered by "cap selection, sacrifice, printed optional choices". | Add explicit `AFTERMATH_CHOICE` variants (AFT spec already assumes them). |
| `SPEC-GAP-UI-05` | Challenge step 7 outcome input + auto-step advancement semantics. | Define step-7 `outcome` input and engine `AttemptAdvanced`/auto-advance events. |
| `SPEC-GAP-UI-06` | Spectator join/auth + enable endpoint. | Add observer endpoint + consent/settings flow. |
| `SPEC-GAP-UI-07` | Hot-seat auth model. | Decide two-token single-device model. |
| `SPEC-GAP-UI-08` | Simultaneous private choices (Dusk discard, recovery destinations) pending/partial state projection. | Define pending-decision semantics + reveal event timing. |
| `SPEC-GAP-UI-09` | Hidden-entry public announcement metadata per card. | Add `announcement` metadata to card data/effect metadata. |
| `SPEC-GAP-UI-10` | `legal` in frames + public table info shape for waiting room. | Confirm CLI-08 and define `GET /tables/:id` fields. |
| `SPEC-GAP-UI-11` | Replay endpoint shape/projection. | Define `{seq, events[projected], specVersion}` + pagination + access. |
| `SPEC-GAP-UI-12` | Timer deadline fields absent from frames. | Add `deadlineAt`/`remainingMs` when timers enabled. |
| `SPEC-GAP-UI-13` | Draw from empty deck legality (no-op action or illegal?). | Ask WS1/engine; UI currently allows with "does nothing" warning, server decides. |
| `SPEC-GAP-UI-14` | Reply command for Reconnoitre/Regroup missing on the wire (`CHALLENGE_STEP` covers only attempts). | Add `NIGHT_REPLY` or `NIGHT_ACTION_REPLY`. |
| `SPEC-GAP-UI-15` | Reconnoitre/Regroup Reply may invoke Plans with their own windows; payload targets need a generic `choices` bag. | Freeze `choices` object keyed by input name. |
| `SPEC-GAP-UI-16` | Two command naming systems (protocol vs CORE spec). | Freeze one wire naming; §15.3 maps both. |
| `SPEC-GAP-UI-17` | `welcome`/create/start/resync fields under-specified (host token, `lastCommandOutcome`, resync response, `PATCH settings`). | Freeze the welcome/table-info/resync schemas. |
| `SPEC-GAP-UI-18` | No frozen event payload schemas / shared client types. | Generate client event types from engine/schema; add `event.schema.json`. |
| `SPEC-GAP-UI-19` | Dusk discard identity timing conflict: `DEC-PROTO-02` says discarded cards public; CORE spec says selections hidden until both submit, then identities public. | Agree on event timing (`CardsDiscarded` per seat at reveal vs on submission) and projection between. |
| `SPEC-GAP-UI-20` | Timer defaults per Challenge step (2/2b/3/5/7) undefined — a default at step 7 must never concede/allocate hidden choices. | Define safe defaults: decline intervention, decline Reply, fail (not concede) at step 7; highlight in UI. |

---

## 19. Coverage

| Area | Delivered |
|---|---|
| Transport endpoints | 5 channels (WS live, REST lobby/start/concede, table info, replay, data bundle) |
| Connection lifecycle | 9 states with retry policy, single-flight, heartbeat, stale/resync |
| Auth/seat | create, join, start, rejoin, token storage rules, version gating, multi-tab |
| Snapshot/events | envelope types, bootstrap order, atomic batch application, gap detection, unknown-event policy |
| Redaction | 13 data-class expectation rows, payload audit, error non-leak, observer and hot-seat rules |
| Optimistic UI | explicit none-for-authoritative-state rules; pending/draft/rollback behaviour |
| Reconnect/replay | snapshot+seq protocol, in-flight reconciliation, stale retry, timer defaults, replay projection rules |
| Errors | 13 protocol codes mapped to client behaviour + telemetry |
| Timers | server deadline ownership, no auto-submit, SR announcements, clock-skew handling |
| Hot-seat/spectator | two-seat single-device model, viewer wipe, observer filtering/consent |
| Control mapping | ~55 controls across lobby/setup/Day/Dusk/Night/Challenge/Aftermath/recovery/system, each with command payload + expected events |
| State/types | store contract, `CommandDescriptor`, naming reconciliation (protocol ↔ CORE/AFT), payload security rules |
| Test hooks | test ids, debug bridge, fixture/fault injection, redaction/reconnect vectors |
| Decisions/gaps | 14 API decisions, 12 assumptions, 20 SPEC-GAPs (13 forwarded from `ux-spec.md`, 7 new), all with proposed resolutions |

**Vectors:** [`../testing/vectors/client-ux.md`](../testing/vectors/client-ux.md) exercises every flow above end-to-end (Given/When/Then, Playwright-level assertions).

