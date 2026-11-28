# Client/UX acceptance vectors — Given/When/Then

**Status:** v0.1 kickoff · **owner:** WS5 / CONSOLE · **companions:** [`../../client/ux-spec.md`](../../client/ux-spec.md) (`UI-…`, `CLIENT-…`, `UX-…`), [`../../client/api-usage.md`](../../client/api-usage.md) (`CLIENT-API-…`), [`../../protocol.md`](../../protocol.md), [`../../domain-model.md`](../../domain-model.md).

Purpose: turn the client UX spec and the client API contract into **executable acceptance scenarios**. Each vector names the fixture, the actor action (UI or raw protocol), and assertions at three layers:

- **DOM/UX** — what the viewer sees and can do (`data-testid` selectors per `CLIENT-API-96`).
- **Wire** — the command/frames emitted and their sequencing (`CLIENT-API-*`).
- **Privacy** — what must never appear (DOM, payloads, error text) (`CLIENT-API-40`, `CLIENT-API-99`).

**Execution model:** Playwright E2E against the real server + engine (primary) and Playwright Component/Unit tests against injected frames (secondary). Raw-protocol cases use a test-only WebSocket client to bypass the UI. Fixtures are **scripted event logs** replayed into the server/engine testkit (`architecture.md` §2, `packages/testkit`); until the engine exists, the same vectors can run against a mock server that replays the fixture frames. *As built: `packages/testkit` does not exist and no fixture-replay or mock server is used; client vectors run as Playwright specs (`e2e/*.spec.ts`) driving the real server + engine through the UI (REST `/state`, `/replay` and `/api/data` reads for assertions; Playwright `routeWebSocket` to simulate drops).*

**IDs:** `CLIENT-UX-VEC-nn`. Status of each vector: automatic where noted; `MANUAL` where a human should judge copy/layout.

**Fixture legend** (deterministic scripted states; card/Situation ids from `systems/data/`):

| Fixture | State |
|---|---|
| `FIX-LOBBY` | table created, host only |
| `FIX-LOBBY2` | both seats filled, `status=setup`, not started |
| `FIX-SETUP` | `setup:specialists` — five minors dealt at I/II/III/I/II in deal order, queue 13, set-aside 12, seed *Custodian Under Water* face-up at the first II, opening arrivals resolved, Gatehouse at covenant, no hands yet |
| `FIX-SETUP-DONE` | after `SETUP_COMPLETE`, both 5 Supplies, hands 5, phase `dawn` (first) |
| `FIX-DAY1` | cycle 1, `day`, World active, both 8 Supplies / 6 cards / 4 Day actions, six crew 2 effort |
| `FIX-DAY1-T2` | after World's first two actions |
| `FIX-DUSK1` | cycle 1 dusk:discard; Troupe hand 9 (must discard 2), World hand 7; Intel 1 at *Below the Drowned Scriptorium*; World Plan P1 prepared face down there; no commits yet |
| `FIX-DUSK-NOCOMMIT` | cycle 1 dusk:commit; no live Situation? no — live Situations exist but Troupe party has 0 available effort → only decline legal |
| `FIX-NIGHT-LEVY` | cycle 1 night: best target *Levy at Saint Oran's Bridge* at I; party Caterina/Tomas/Bran each 2 effort; carried *Field Concordance* + Guard grog; 3 World responses; 6 beats; 0 stages cleared; World Plan W1 prepared at Levy, Approach B sealed |
| `FIX-CHAL-STEP3` | `FIX-NIGHT-LEVY` mid-Approach: attempt step 3 (Reply); World invoked prepared *The Invitation Is Revoked*, response 2/3 left, Supplies 5; pending Prevent |
| `FIX-AFTER1` | cycle 1 aftermath step 1; Levy Secured; *A Season of Open Tables* live at III Hold:none; World 3 supplies, 1 unused response; recovery due |
| `FIX-AFTER-CAP` | cycle 5 aftermath step 5 (from manual Example 2): 5 live Situations, income 5, cap 4 |
| `FIX-END` | ended game: Troupe 10, World 7, winner Troupe, reason `scoreTen` |
| `FIX-HIDDEN` | mid-cycle table: face-down World specialist at two zones, one revealed power, one known prepared Plan, one unknown prepared Plan, both hands non-empty; Intel 2 at one Situation |
| `FIX-HOTSEAT` | cycle 1 Day, hot-seat enabled, both seats on one client |

---

## Coverage matrix

| Area | Vectors |
|---|---|
| First run / lobby / invite / auth | `CLIENT-UX-VEC-01`–`07` |
| Setup wizard | `08`–`15` |
| Day exchange | `16`–`26` |
| Dusk commit / decline | `27`–`32` |
| Night beats | `33`–`45` |
| Full Challenge | `46`–`57` |
| Aftermath & scoring & end | `58`–`67` |
| Hidden information attempts | `68`–`75` |
| Reconnect / replay / stale | `76`–`82` |
| Illegal command rejection | `83`–`89` |
| Local hot-seat privacy | `90`–`95` |
| Accessibility / responsive / timers (support) | `96`–`103` |

---

## 1. First run, lobby, invite and auth

### CLIENT-UX-VEC-01 — First-run home and create table
**Given** no session and `FIX-LOBBY` service available.
**When** the user opens `/` and clicks **Create a table**, enters name "Marin", picks seat "Either", leaves timers off, clicks Create.
**Then**
- DOM: `screen-lobby` shows the table id and invite link `…/join/<code>`; `screen-lobby` shows seat rows (host filled, other "waiting").
- Wire: exactly one `POST /tables {hostName:'Marin', config:{…}}`; no game commands sent.
- Session: gameId/invite/seat stored; seat token present in memory, **not** in URL, history or `localStorage` (`CLIENT-API-20`).
- Privacy: no opponent data exists; no `seed` field anywhere.
**Covers:** `UI-00`,`UI-01`,`CLIENT-API-18`,`CLIENT-API-20`,`UX-LOBBY-01`.

### CLIENT-UX-VEC-02 — Join via invite link
**Given** `FIX-LOBBY` with invite code `CROWN-7F3K`.
**When** a second browser opens `/join/CROWN-7F3K`, enters "Iris", submits.
**Then**
- Wire: one `POST /tables/:id/join {inviteCode:'CROWN-7F3K', displayName:'Iris'}`; response supplies `seatToken`,`seat`,`snapshot`.
- DOM: waiting room shows both seats with names and **Start game** enabled for the host only.
- Host's screen updates to "opponent joined" without a refresh (event or state sync).
**Covers:** `UI-02`,`UI-03`,`CLIENT-API-02`,`UX-LOBBY-02`.

### CLIENT-UX-VEC-03 — Seat display is server-authoritative
**Given** `FIX-LOBBY2` where the host was assigned **World** despite preferring Troupe.
**When** the host opens the waiting room and then the table.
**Then**
- DOM: the header pill reads "World"; the action area renders the World menu set, not the Troupe set; hand panel is the World's private hand.
- No client-side assumption that "host = Troupe" (reflection in `CLIENT-API-19`, `UX-LOBBY-07`).
**Covers:** `UX-LOBBY-07`,`CLIENT-API-10`.

### CLIENT-UX-VEC-04 — Third player / table full
**Given** `FIX-LOBBY2` (both seats filled).
**When** a third browser opens the invite link and submits a name.
**Then**
- Wire: one `POST /tables/:id/join`; HTTP 4xx with `TABLE_FULL`.
- DOM: `screen-join` shows "This table is full."; no seat names or private data leaked to the third browser.
- No game socket opened.
**Covers:** `UX-LOBBY-05`,`CLIENT-API-68`.

### CLIENT-UX-VEC-05 — Invalid/expired invite
**Given** a stale invite code.
**When** the user opens `/join/BAD-CODE`.
**Then** `POST /tables/:id/join` → 403 `INVALID_INVITE`; the page shows a recovery action ("Ask the host for a new link"); no table/game data is rendered.
**Covers:** `UX-LOBBY-05`,`CLIENT-API-68`.

### CLIENT-UX-VEC-06 — Version mismatch blocks the board
**Given** a game stored with `specVersion=RC1.0.0` and the client built for `RC1.1.0` (or data bundle mismatch).
**When** the client connects.
**Then**
- Wire: `welcome` arrives with mismatched `specVersion` (or HTTP 409 `VERSION_MISMATCH`).
- DOM: blocking `screen-version` with "Reload required"; no table rendered; no commands sent (`CLIENT-API-22`).
- The data bundle is re-fetched once before the blocking screen (`DECISION CLI-28`).
**Covers:** `CLIENT-API-67`,`CLIENT-API-22`.

### CLIENT-UX-VEC-07 — Deep link without seat token
**Given** a valid game id, no stored seat token.
**When** the user opens `/table/:gameId` directly.
**Then** the client shows the join/seat-selection gate (name entry + invite field), **not** a blank board or stack trace; after a valid join it proceeds to the current phase.
**Covers:** `CLIENT-03`,`CLIENT-API-25`.

---

## 2. Setup wizard

### CLIENT-UX-VEC-08 — District deal display order and positions
**Given** `FIX-SETUP` (deal order: *Levy* I, *Scriptorium* II, *Open Tables* III, *Charter* I, *Observatory* II).
**When** the setup wizard reaches `SETUP-2`.
**Then**
- DOM: five zone cards appear in **deal order** with labels `#1 … #5` (`UX-SETUP-04`); positions I, II, III, I, II respectively; queue panel shows 13 cards in order with `next 1`/`next 2` marks; "12 set aside" counter shown.
- Privacy: set-aside **contents** never rendered; only the count.
- Wire: no commands from the Troupe; World has no placement commands yet.
**Covers:** `UI-04`,`UX-SETUP-04`,`UX-SETUP-05`,`manual.md:163-166`.

### CLIENT-UX-VEC-09 — Seed power placement
**Given** `FIX-SETUP`.
**When** `SETUP-3` renders.
**Then** the **first Situation dealt to II** (deal order #2) shows *Custodian Under Water* face up in its power slot at Strain 0 with `unused` badge; the other II Situation has an empty slot; comment explains "slot occupied — ordinary capacity/summoning applies".
**Covers:** `UX-SETUP-03`,`manual.md:168`.

### CLIENT-UX-VEC-10 — Opening arrivals resolved in deal order
**Given** `FIX-SETUP` with arrivals: #2 River Spirit at Scriptorium (from II), #3 Open Tables ≈ Common Hall (I) + Crowd (III), #4 Charter ≈ Bailiff's Muster Hall, #5 Observatory ≈ Workmen's Lodge.
**When** `SETUP-4a` renders.
**Then** the arrival list shows entries in **deal order** with source position ("from I", "from II", "from III") and destination support/holding slots; capacity-blocked arrivals read "no free place — no arrival" (`manual.md:1012`, `manual.md:1028`); free creatures are public (face up, named by escalation entry).
**Covers:** `UX-DAWN-01` (setup variant),`manual.md:170`,`manual.md:1012-1029`.

### CLIENT-UX-VEC-11 — World opening specialist placement: 3 placements, face up/down
**Given** `FIX-SETUP`, viewer = World.
**When** the World clicks **Place specialist** three times: #1 Sadistic Fey at Levy face up; #2 Ward Custodian at Charter face down; #3 Practical Deputy at Observatory face up; then **Finish placements**.
**Then**
- Wire: `SETUP_SPECIALIST_PLACE` ×3 (`{situationId, profileId, faceDown}`), then `SETUP_COMPLETE`; ids sent only to server.
- DOM (World): tokens appear at the three zones; the face-down one shows its real name plus "hidden from Troupe" pill; placements counter `3/3`, button then disabled.
- DOM (Troupe, separate client): sees **three new tokens**: types (specialist), zones, face states, and named profiles for the two face-up tokens only; the face-down token shows "Face down World specialist, marker …, support place …" and **no** profile name/id anywhere in DOM or payload.
- Privacy: `SPECIALIST_PLACED` public payload for face-down entry contains no `profileId` (`CLIENT-API-40`).
**Covers:** `UX-SETUP-02`,`UX-SETUP-03`,`CLIENT-API-87` (setup rows), `SPEC-GAP-UI-01`.

### CLIENT-UX-VEC-12 — Opening placement capacity and legality
**Given** `FIX-SETUP`, one starting zone has 4 support places filled by opening arrivals (constructed fixture).
**When** the World opens the placement composer.
**Then** that zone is disabled with "zone full (4/4 support places)"; at most three placements are possible; after 3, Place is disabled with "all openings used — unused placements are lost"; the World can finish at any time.
**Covers:** `UX-SETUP-03`,`manual.md:173`.

### CLIENT-UX-VEC-13 — Starting resources and hands (no mulligan)
**Given** `FIX-SETUP` after `SETUP_COMPLETE` (`FIX-SETUP-DONE`).
**When** `SETUP-5`/`SETUP-6` render.
**Then**
- Both players: Supplies 5, score 0, recorded 0, Intel 0, no Hold markers, no seals; Troupe Vis 2; six creatures 0 effort no Fatigue.
- Own hand shows 5 cards; opponent hand shows count "5" only; the UI states "No mulligan — this is your opening hand" and offers no redraw (`UX-SETUP-08`).
**Covers:** `UX-SETUP-05`,`UX-SETUP-08`,`manual.md:175-181`.

### CLIENT-UX-VEC-14 — First Dawn has no drift/refill/recovery; World acts first
**Given** `FIX-SETUP-DONE` → first Dawn resolves.
**When** the table renders Day cycle 1.
**Then**
- DOM: Dawn report says "no drift, no refill, no recovery"; Supplies 8 each; hands 6 each (counts); 4 Day actions each; six creatures effort raised to 2; first Day prompt "World to act (odd cycle)"; World action menu enabled, Troupe menu read-only with reasons.
- Wire: no `ChooseDawnRefill`/recovery commands were emitted for cycle 1.
**Covers:** `UX-DAWN-04`,`UX-DAY-01`,`manual.md:183`,`manual.md:392`.

### CLIENT-UX-VEC-15 — Reconnect during setup
**Given** a client in `FIX-SETUP` at `SETUP-4c` (World has placed 1 of up to 3).
**When** the socket drops and reconnects.
**Then** the client re-renders the setup wizard at the current step from the snapshot (no local step memory); the World's already-placed token and count `1/3` persist; remaining placements are still offered; the Troupe client shows the same step and sees only public placement data.
**Covers:** `UX-SETUP-06`,`CLIENT-API-50`,`CLIENT-API-54`.

---

## 3. Day exchange

### CLIENT-UX-VEC-16 — Turn indicator and menu gating (odd/even)
**Given** `FIX-DAY1` (cycle 1, World active).
**When** the World acts once and the turn passes to the Troupe; then cycle 2 begins (even).
**Then**
- Cycle 1: only the World menu enabled; Troupe sees disabled controls with "Not your turn — World to act".
- After World action + events: the Troupe menu enables and a prompt `role=status` announces "Your turn".
- Cycle 2: the Troupe acts first; HUD reads "Troupe to act (even cycle)".
**Covers:** `UX-TURN-01`,`UX-TURN-02`,`UX-DAY-01`,`manual.md:392`.

### CLIENT-UX-VEC-17 — Gain Supplies: cost, cap, event-driven update
**Given** `FIX-DAY1`, World Supplies 11 and 4 Day actions.
**When** the World clicks **Gain Supplies** → confirm.
**Then**
- Wire: exactly one `DAY_ACTION{kind:'GAIN_SUPPLIES'}` with `expectedSeq` = last applied seq.
- DOM before response: confirm button shows pending; Supplies still 11 (no optimistic mutation).
- Events: `DayActionTaken`,`SuppliesGained{amount:1,capped:…}` → Supplies 12, actions 3/4 in HUD and log.
- A second Gain Supplies (would exceed cap) remains legal ("cap 12, excess lost") and shows the warning (`manual.md:406`,`manual.md:138`).
**Covers:** `CLIENT-API-44`,`UX-DAY-02`,`UX-DAY-11`.

### CLIENT-UX-VEC-18 — Prepare a Plan: private identity, public amount/placement
**Given** `FIX-DAY1`, Troupe has *The Answer Already Sent* in hand (cost 2, Reply window) and 8 Supplies; both clients observing.
**When** the Troupe prepares it at *Levy* with Plan marker P2.
**Then**
- Wire: `DAY_ACTION{kind:'PREPARE_PLAN', cardId, situationId}`; events `PlanPrepared` (Situation, marker, paid amount public; card identity private until known).
- DOM Troupe: P2 face-down at Levy, "Prepared (not a Cast)", hand −1, Supplies −2, prepared count 1/3.
- DOM World: P2 face-down at Levy with owner tag, marker, amount paid 2, identity hidden; no card name in DOM.
**Covers:** `UX-DAY-05`,`UX-DAY-06`,`manual.md:408`,`manual.md:825`,`CLIENT-UX-VEC-69`.

### CLIENT-UX-VEC-19 — Day-only Plan cannot be prepared
**Given** `FIX-DAY1`, Troupe has *Read the Whole Dispatch* (Day-only) in hand.
**When** the Prepare composer opens.
**Then** the Day-only card is not offered; the filter explanation says "Day-only Plan — play from hand"; the Play Day-only composer offers it instead. Server would reject `PREPARE_PLAN` for it (`CORE-035` preconditions).
**Covers:** `UX-DAY-05`,`manual.md:410`,`manual.md:1503-1509`.

### CLIENT-UX-VEC-20 — Two passes end Day
**Given** `FIX-DAY1-T2` (World just acted; 0 passes in a row).
**When** the Troupe passes, then the World passes.
**Then**
- First pass: log "World passed"; counter 1/2; Day continues.
- Second pass: events `Passed`,`DayEnded`,`DuskStarted`; UI switches to Dusk step 1 (discard); HUD phase DUSK; unused actions shown as lost.
- Confirm sheet warns before the pass that ends Day (`UX-DAY-03`).
**Covers:** `UX-DAY-03`,`manual.md:398-399`,`CLIENT-API-87` (Pass row).

### CLIENT-UX-VEC-21 — Forced pass with no Day actions
**Given** a Day state where the active seat has 0 Day actions.
**When** the turn renders.
**Then** every action control is disabled ("No Day actions remaining"); Pass is the only enabled control; the Intel window still opens for the Troupe before that forced pass; the pass is accepted and the turn passes (`manual.md:398`, `CORE-031`).
**Covers:** `UX-DAY-03`,`UX-DAY-02`.

### CLIENT-UX-VEC-22 — Troupe Day-turn Intel reveal
**Given** `FIX-DAY1` after World's pass, Troupe to act; Intel 1 at *Scriptorium*; a face-down specialist there.
**When** the Troupe opens "Spend Intel", picks the Scriptorium token, confirms.
**Then**
- Wire: one `INTEL_REVEAL{situationId, targetId}` (assumed Day-window support, `SPEC-GAP-UI-02`); events `IntelSpent`,`ItemRevealed`.
- DOM: Intel 0 at Scriptorium; token flips face up with its name; log entry; both viewers update.
- After the reveal, the action menu is still available (reveal is not an action).
**Covers:** `UX-DAY-02`,`UX-HIDDEN-07`,`manual.md:400`,`manual.md:804-810`.

### CLIENT-UX-VEC-23 — Compulsory Drive fires inside a Day action
**Given** `FIX-DAY1`, *Custodian Under Water* at the Scriptorium with its Force Drive unused; Troupe plays a Day action that causes a committed Force event elsewhere — constructed so the Drive fires during action resolution.
**When** the action resolves.
**Then**
- Wire: events include `DayActionTaken` then `DriveFired`, `StrainChanged`, and any `PowerBroke`/`SituationSteered` — all within the same command response, no extra command from the client.
- DOM: a read-only "Compulsory event — resolving" interstitial appears; Strain pips update; if broken, the Situation moves back one position and any ongoing obstruction is cancelled; no intervention/Reply panels appear.
**Covers:** `UX-DAY-08`,`UX-NIGHT-06`,`manual.md:396`,`manual.md:741`.

### CLIENT-UX-VEC-24 — Illegal action is disabled with a player-facing reason
**Given** `FIX-DAY1`, Troupe has 0 Vis.
**When** the Distil composer opens.
**Then** Distil is disabled with reason naming the missing resource and the rule ("Vis is full" / "needs two Supplies" / "creature needs positive Magic"); no command is emitted; if forced via raw socket, server returns `ILLEGAL_COMMAND`/`INSUFFICIENT_RESOURCE` with no state change.
**Covers:** `UX-DAY-13`,`CLIENT-API-59`,`CLIENT-API-62`.

### CLIENT-UX-VEC-25 — Deploy a tool and an attached permanent
**Given** `FIX-DAY1`, Troupe hand includes *Quiet Passage Kit* (tool, cost 2) and the World has a legal host creature in play.
**When** the Troupe deploys the tool; then the World deploys *Trick Cane* (Attach, cost 2) onto a face-up creature.
**Then** tool appears in shared equipment with no host; attachment appears beside the host with a host-link line; supplies reduced; host stays public; Attach host picker disables illegal hosts with reasons; "Choose host before payment" warning shown (`manual.md:411`,`manual.md:1090`).
**Covers:** `UX-DAY-10`,`manual.md:1090`.

### CLIENT-UX-VEC-26 — World Seal legality and award note
**Given** `FIX-DAY1`, World active; a Situation at I with both routes open and no seal on Approach; another Situation already tight.
**When** the World opens Seal for the first Situation and picks Approach B.
**Then**
- DOM: route picker shows A (hard ◆) legal, B legal only because the stage's other route is open; the tight Situation shows only the already-closed route as legal for sealing; confirm explains "Secured award +1 per seal; route closed permanently".
- Wire: `DAY_ACTION{kind:'SEAL', situationId, stage:'approach', routeId:'B'}`; events `SealPlaced`.
- DOM after: shield+hatch `SEALED` marker on Approach B; A is the only open Approach route at every position; zone shows updated Secured award preview (+1).
**Covers:** `UX-ZONE-02`,`UX-DAY-10`,`manual.md:244-254`.

---

## 4. Dusk: commit and decline

### CLIENT-UX-VEC-27 — Discard to 7 is simultaneous and private until reveal
**Given** `FIX-DUSK1`, Troupe hand 9, World hand 7; both viewers open.
**When** the Troupe selects 2 cards and confirms; the World needs no discard.
**Then**
- Wire: one `DUSK_DISCARD{cardIds:[2 ids]}` from the Troupe; World emits none (already ≤7).
- DOM during: each seat sees only its own selection; the opponent's discarded identities are **not** rendered until the reveal event (`CardsDiscarded`).
- After events: both discard piles show the two card names publicly; hands are 7/7; log records "Troupe discarded 2".
**Covers:** `UX-DUSK-01`,`UX-DUSK-03`,`manual.md:449`,`SPEC-GAP-UI-19`.

### CLIENT-UX-VEC-28 — Cannot discard below the limit
**Given** `FIX-DUSK1` (hand 9).
**When** the Troupe tries to select 3 cards (→ 6).
**Then** the confirm is disabled ("Discard exactly 2 to reach the hand limit of 7"); the server would reject a bad list with `ILLEGAL_COMMAND`; no cards leave hand.
**Covers:** `UX-DUSK-02`,`manual.md:145`.

### CLIENT-UX-VEC-29 — Commit composer: target, party, carried validity
**Given** `FIX-NIGHT-LEVY` pre-commit state (`FIX-DUSK1` after Intel), all six crew available.
**When** the Troupe commits: target *Levy at Saint Oran's Bridge*; party Caterina, Tomas, Bran; carried *Field Concordance* and the Guard grog.
**Then**
- DOM: party checkboxes enforce 1–3 and disable creatures without effort/available effort with reasons; carried slots enforce max 2 and list deployed tools + waiting covenant grogs only; two carried items counted together; commit confirm states "fixed for the whole endeavour".
- Wire: `COMMIT_NIGHT{situationId, party:[3], carried:[toolId, grogId]}`; events `CommitmentDeclared`,`ResponsesGranted{count:3}`,`NightStarted`.
- DOM after: active Situation banner on the Levy, party highlighted, home crew dimmed, carried items marked, Night HUD beat 6/6, stage Approach.
**Covers:** `UX-DUSK-05`,`UX-DUSK-07`,`manual.md:451-457`.

### CLIENT-UX-VEC-30 — Must decline when no legal party
**Given** `FIX-DUSK-NOCOMMIT` (no party-eligible creature or no live Situations).
**When** the commit panel renders.
**Then** Commit is disabled with the specific reason ("no committed-eligible creature has available effort" / "no live Situation"); Decline is the only enabled primary; the UI explains decline skips Night but not Aftermath (`manual.md:456`).
**Covers:** `UX-DUSK-05`,`UX-DUSK-06`.

### CLIENT-UX-VEC-31 — Decline: skip Night, still run Aftermath, still grant responses
**Given** `FIX-DUSK1` commit step, Troupe chooses **Decline**.
**When** the user confirms.
**Then**
- Wire: one `DECLINE_NIGHT{}`; events `NightDeclined`,`ResponsesGranted{count:3}`,`NightSkipped`,`PhaseChanged{aftermath}`.
- DOM: no Night screen; Aftermath stepper opens at step 1; the World sees 3 unused responses available for containment/discharge; the log notes "declined — Aftermath still resolves".
**Covers:** `UX-DUSK-06`,`manual.md:457-459`,`manual.md:835`.

### CLIENT-UX-VEC-32 — Dusk Intel reveal before declaring
**Given** `FIX-DUSK1`, Intel 1 at the Scriptorium with a prepared Plan P1 face down.
**When** the Troupe clicks "Spend Intel", chooses P1, reveals it (*The Apparatus Is Seized*).
**Then** events `IntelSpent`,`ItemRevealed`; the Plan stays face down at the Situation but now displays its **rules name + "Known"** eye badge to both seats; Intel 0; the reveal is logged; the commit panel remains available afterwards.
**Covers:** `UX-DUSK-04`,`UX-HIDDEN-03`,`manual.md:450`,`manual.md:821`.

---

## 5. Night beats

### CLIENT-UX-VEC-33 — Night starts from a committed party; Challenge opens the wizard
**Given** `FIX-NIGHT-LEVY` (Levy at I; Approach A Influence 2 ∧ Lore 1, B sealed; party Caterina/Tomas/Bran; carried *Field Concordance* + Guard; 3 responses; 6 beats; 0 stages cleared).
**When** the Troupe clicks **Challenge**.
**Then**
- DOM: Night HUD shows `beat 6/6`, `Approach` current, active Situation banner on the Levy; wizard opens at step 1; step rail shows 1,1b,2,2b,3,4,5,6,7 with step 1 active; "Cancel attempt? — no; declaring spends the beat" copy (`manual.md:565`).
- Wire: one `NIGHT_ACTION{action:{kind:'CHALLENGE'}}` → events `BeatSpent`,`AttemptStarted`; beat counter 5/6 after the declare step.
**Covers:** `UX-NIGHT-01`,`UX-NIGHT-02`,`UX-CHAL-01`,`manual.md:565-568`.

### CLIENT-UX-VEC-34 — Beat 1: declare, intervene, cancel
**Given** `CLIENT-UX-VEC-33` at wizard step 1; World Plan W1 *The Invitation Is Revoked* prepared face down at the Levy; Troupe hand has *The Answer Already Sent*.
**When** the Troupe declares Approach A with Caterina as leader; finishes Intel; the World invokes the prepared Plan; the Troupe invokes *The Answer Already Sent* in Reply.
**Then**
- Step 1 wire: `CHALLENGE_STEP{step:1,input:{routeId:'A',leaderId:'caterina'}}` → `RouteDeclared`,`BeatSpent`; wizard shows route clauses and reserved effort "Caterina 2 → 1 reserved".
- Step 2 wire: `CHALLENGE_STEP{step:2,input:{sourceKind:'preparedPlan',sourceId:'w1',payment:{response:1}}}` → `InterventionInvoked` (Plan identity revealed publicly), response 3→2, no Supplies paid; pending "Prevent unless cancelled".
- Step 3 wire: `CHALLENGE_STEP{step:3,input:{planInstanceId:'the-answer-already-sent'}}` → `ReplyInvoked`,`InterventionCancelled`; Troupe Supplies −2; both Plans leave hand/prepared status; log lines for each step.
- DOM: cancellation shown at step 4 as "no surviving effect"; no external slot consumed by the cancellation (`manual.md:625`).
**Covers:** `UX-CHAL-02`,`UX-CHAL-07`,`UX-CHAL-09`,`manual.md:572-583`,`manual2.md:275-285`.

### CLIENT-UX-VEC-35 — Beat 1: allocate, freeze, clear Approach
**Given** `CLIENT-UX-VEC-34` at step 5; Caterina leader (Influence 2), carried *Field Concordance* (Lore 2), no assistant needed.
**When** the Troupe allocates: leader contributes Influence 2; external source = Field Concordance (Lore 2); no boost.
**Then**
- Wire: `CHALLENGE_STEP{step:5,input:{leaderContribution:{capability:'Influence',level:2}, externalSource:{kind:'tool',id:'field-concordance'}}}` → `AllocationFrozen`,`EffortSpent`,`ToolUsed`; step 6 auto (no Cast: no Magic), step 7 `RequirementRead`,`StageCleared{stage:'approach'}`.
- DOM: allocation table shows both clauses met, surplus none; package becomes read-only; Field Concordance marked `used` for the Night; Caterina effort 1; stage rail moves to Undertaking; beat 5/6; log "Approach cleared".
- No command offered at steps 4/6 (engine auto-advanced) — the client must not send a step command for auto steps.
**Covers:** `UX-CHAL-10`,`UX-CHAL-11`,`manual.md:589-599`,`manual.md:606-614`,`manual2.md:285`.

### CLIENT-UX-VEC-36 — Beat 2: specialist intervention, push, Undertaking clear
**Given** `FIX-NIGHT-LEVY` after Approach cleared; Ward Custodian unused at the Levy; Undertaking A Lore 2 ∧ Influence 1.
**When** Tomas leads, the World activates the Ward Custodian (raise Lore 2→3), the Troupe passes Reply, and allocates Tomas Lore 2 + push (Fatigue) + Bran assistant Influence 1.
**Then**
- Wire: `InterventionInvoked` (specialist; 1 response + 1 Supply), `FatigueGained` (push), `EffortSpent` ×2, `StageCleared{undertaking}`.
- DOM: Ward Custodian shows `used`; Lore displays as modified 2→3 at step 4; Tomas shows `Fatigued (new)` and effort; Undertaking ✓; response count down; Supplies down.
**Covers:** `UX-CHAL-07`,`UX-CHAL-10`,`UX-NIGHT-06`,`manual.md:520`,`manual2.md:287-291`.

### CLIENT-UX-VEC-37 — Beat 3: Securing, Secure, endeavour ends early
**Given** `FIX-NIGHT-LEVY` after Undertaking; Securing A Influence 2 ∧ Force 1; Bailiff's Man grog unused at the Levy; Guard carried.
**When** the World raises Influence to 3 with the grog (last response); Caterina leads and pushes to Influence 3; Guard is external Force 1; no assistant.
**Then**
- Wire: `InterventionInvoked` (world grog; 1 response + 1 Supply), `FatigueGained` (push), `AllocationFrozen`, `StageCleared{securing}`, `EndeavourSecured`, `NightEnded`.
- DOM: wizard closes to an **endeavour summary**: outcome Secured, stages cleared 3/3, beats used 3/6, no concessions, Party fatigue shown, Guard used, no points yet ("recorded at Aftermath"); the table switches to Aftermath step 1; unused beats shown as not convertible (`manual.md:497`, `manual.md:610`).
**Covers:** `UX-NIGHT-07`,`UX-NIGHT-08`,`manual.md:493-511`,`manual2.md:293-297`.

### CLIENT-UX-VEC-38 — Regroup and its Reply
**Given** Night in progress, committed Tomas at 0 effort, fatigued; another committed creature at 1 effort.
**When** the Troupe picks **Regroup** → Tomas; Reply window opens; invokes *Take My Place at the Winch* naming the second creature.
**Then**
- Wire: `NIGHT_ACTION{action:{kind:'REGROUP',personId:'tomas'}}` → `BeatSpent`,`ReplyWindowOpened`; then `NIGHT_REPLY{planInstanceId:'take-my-place…'}` (assumed command, `SPEC-GAP-UI-14`) → `ReplyInvoked`,`EffortRestored` ×2 (Tomas up to 1 while fatigued; second up to its limit).
- DOM: both effort totals update; Fatigue stays; Reply plan discarded at action close; no World intervention panel was offered (`manual.md:483-489`).
**Covers:** `UX-NIGHT-03`,`manual.md:477`,`manual.md:1497-1499`,`SPEC-GAP-UI-14`.

### CLIENT-UX-VEC-39 — Night Reconnoitre with reply ordering
**Given** Night; committed Martin has effort; active Situation has a face-down prepared Plan; Troupe holds *Names Written Before Nightfall*.
**When** the Troupe declares Reconnoitre (mode Intel) with Martin; invokes the Reply naming the Plan; the action resolves.
**Then**
- Wire order: `BeatSpent`,`ReplyWindowOpened` → `NIGHT_REPLY` (`ReplyInvoked`) → `EffortSpent` → `ReconnoitrePerformed` → drives/breaks → `IntelGained`, then `ItemRevealed` for the named Plan (per `manual.md:489`, `manual.md:2343`). The Reply window opens **before** effort is paid.
- DOM: reply panel appears before the effort/result; Intel +1 (cap 2); the named Plan shows `known`; if a Drive already revealed it, the log says "already face up — no further reveal, no refund".
**Covers:** `UX-NIGHT-03`,`UX-HIDDEN-07`,`manual.md:489`,`manual.md:1493-1495`.

### CLIENT-UX-VEC-40 — Work an anchor on a specialist removes it
**Given** Night; a face-up World specialist with an anchor at the active Situation; leader with effort available.
**When** the Troupe chooses **Work an anchor**, declares the anchor target/leader, the World declines, the Troupe allocates a clean match.
**Then**
- Wire: `NIGHT_ACTION{action:{kind:'WORK_ANCHOR',anchorTargetId,leaderId}}` → `BeatSpent`,`AttemptStarted`; step 5 allocation; step 7 `AnchorSucceeded`,`CreatureRemoved`; no `StageCleared`; no concession control offered.
- DOM: the specialist token leaves the zone; attachments on it go to discards and the log says so; stage rail unchanged; beat spent (`manual.md:478`,`manual.md:1100-1105`).
**Covers:** `UX-CHAL-15`,`manual.md:478`,`manual.md:1098-1105`.

### CLIENT-UX-VEC-41 — Work an anchor on a power: clean anchor breaks without retreat
**Given** a face-up unbroken World power with an anchor at the active Situation (Strain 1).
**When** the Troupe declares its anchor and achieves a clean match.
**Then**
- Wire: `AnchorDeclared` … `AnchorSucceeded`,`PowerBroke`; position of the Situation is **unchanged** (clean-anchor break omits the ordinary retreat, `manual.md:758`).
- DOM: power shows `Broken (Strain 3)`; Situation track does not move; log explains "clean anchor — no retreat"; if instead the break happened via a Drive during the attempt, the ordinary retreat happens and the UI shows the position change (`manual.md:760`).
**Covers:** `UX-CHAL-15`,`manual.md:756-760`.

### CLIENT-UX-VEC-42 — Withdraw ends the endeavour
**Given** Night in progress with one concession already recorded earlier in the endeavour.
**When** the Troupe clicks **Withdraw**, picks a committed person, confirms.
**Then**
- Wire: one `WITHDRAW{personId}` → `BeatSpent`,`FatigueGained`,`EndeavourWithdrawn`,`NightEnded`.
- DOM: confirm listed "no overrun point; concession points stand; chosen person takes new Fatigue"; summary shows Withdrawn, target not scored, concession still recorded; no responses windows; Aftermath opens. Withdraw is available on the last beat (`manual.md:481`).
**Covers:** `UX-NIGHT-08`,`manual.md:479-481`,`manual.md:501-505`.

### CLIENT-UX-VEC-43 — Overrun after the last beat
**Given** Night with 1 beat remaining, no stage cleared, carried Guard grog.
**When** the Troupe takes a Reconnoitre on the last beat (no ending).
**Then**
- Wire: `BeatSpent`, `ReconnoitrePerformed`, then `FatigueGained` per committed person, `CarriedGrogDestroyed`, `PointsRecorded{reason:'overrun',count:1}`, `EndeavourEnded{outcome:'overrun'}`.
- DOM: overrun summary lists every committed person now fatigued, the Guard removed from the carry area, "+1 World point recorded (not awarded yet)", Situation stays; the Aftermath stepper opens; log entries all present. The World point is uncapped (`manual.md:501-505`, `manual.md:208`).
**Covers:** `UX-NIGHT-07`,`UX-NIGHT-08`,`manual.md:501-507`,`manual.md:2581`.

### CLIENT-UX-VEC-44 — Prevent on the last beat still overruns
**Given** Night last beat; *The Invitation Is Revoked* survives step 4 as Prevent (cancellation not played).
**When** the attempt ends Prevented.
**Then**
- Wire: `AttemptPrevented`, then overrun events (`FatigueGained` all committed, `PointsRecorded` overrun, `EndeavourEnded{outcome:'overrun'}`); leader effort released but the beat and Plan costs stay spent.
- DOM: early-end panel states "attempt prevented — no allocation, no base Cast, no concession"; then the overrun summary (not a quiet return to the Night), matching `manual.md:507`,`manual.md:586`.
**Covers:** `UX-CHAL-14`,`UX-NIGHT-07`,`manual.md:507`,`manual.md:586`.

### CLIENT-UX-VEC-45 — Night action menu completeness and window ownership
**Given** `FIX-NIGHT-LEVY` at a fresh beat.
**When** the player views the Night action menu and the wizard windows.
**Then**
- DOM: exactly five actions (`Challenge`, `Reconnoitre`, `Regroup`, `Work an anchor`, `Withdraw`); there is **no pass**; each disabled control shows its reason (no effort, no face-up anchor, etc.); Withdraw remains enabled on any beat.
- During a Challenge: the World sees the intervention panel only when `activeSeat=world` and a response is available; the Troupe sees the Reply panel only when `activeSeat=troupe`; each panel shows "declined → Reply still opens" behaviour (`manual.md:483-487`,`manual.md:530`).
**Covers:** `UX-NIGHT-01`,`UX-NIGHT-02`,`UX-NIGHT-04`,`manual.md:471-489`.

---

## 6. Full Challenge (wizard steps and effect timing)

### CLIENT-UX-VEC-46 — Step 1 route availability (tight, sealed, hard)
**Given** a Situation at III with tight threshold III, Approach A ◆ and Approach B closed by tightness; Approach B also sealed in another fixture.
**When** the Troupe opens step 1.
**Then**
- DOM: A route card shows ◆ + `Open`; B shows strikethrough + lock + "Closed (tight)"; in the sealed fixture, the UI must show the seal overriding tightness: the sealed stage's other route is "Only open route", sealed route shows shield+hatch.
- Selection of a closed route is impossible; the requirement readout updates to the selected route's clauses.
**Covers:** `UX-CHAL-05`,`UX-ZONE-02`,`manual.md:234-250`.

### CLIENT-UX-VEC-47 — Step 1 anchor declaration and fixed grog pair
**Given** a face-up World grog with an anchor at the active Situation; leader available.
**When** the Troupe chooses Work an anchor, selects the grog, picks two different capabilities at 1, then the World complicates one.
**Then** the pair pickers require two **different** capabilities; the pair locks at declaration ("fixed for this attempt"); the intervention modifies the clause levels but the pair cannot be re-chosen; a single capability is rejected in UI and by server (`manual.md:478`,`manual.md:567`,`manual.md:1103`).
**Covers:** `UX-CHAL-06`,`manual.md:1103`.

### CLIENT-UX-VEC-48 — Step 1b Intel: spend, reveal, finish
**Given** step 1b, Intel 2 at the active Situation, two face-down items there.
**When** the Troupe spends 1 Intel on a creature, then 1 Intel on a prepared Plan, then clicks Finish.
**Then**
- Wire: two `CHALLENGE_STEP{step:'1b',input:{situationId,targetId}}`, then `{step:'1b',input:{done:true}}`; events `IntelSpent`,`ItemRevealed` per spend with drives/breaks between; `FinishStep1bIntel` equivalent closes.
- DOM: Intel 2→0; each revealed item flips/known; if a Drive fires between reveals, a read-only interstitial appears before the next spend; "Finish" is always available (`manual.md:570`,`manual.md:804-810`).
**Covers:** `UX-CHAL-04`,`UX-HIDDEN-07`,`SPEC-GAP-UI-02`.

### CLIENT-UX-VEC-49 — Step 2 intervention list: eligibility, prices, reveals
**Given** step 2, World 2 responses, 6 Supplies; local power at Strain 1/unused (face down, own viewer = World); prepared Plan W1 here; hand Plan cost 2; specialist unused; grog unused; Complicate possible; overdrive legal only at Strain 0–1.
**When** the World opens the intervention panel.
**Then**
- DOM: sources grouped; price lines show safe "2 Supplies" vs Overdrive "1 Supply + 1 Strain" (legal at Strain 1, illegal at Strain 2); prepared Plan "0 Supplies"; hand Plan "2 + hand-play 1 = 3" and "once per Night" note; specialist printed price; grog "1 response + 1 Supply"; Complicate "2 Supplies — raises an existing clause, cannot add".
- Hidden handling: choosing the face-down power shows "Face down — activating will reveal it"; on invoke the reveal event fires **before** payment display updates (`manual.md:517`); a Plan's identity is revealed on invocation.
- Illegal entries are disabled with reasons ("power already used this Night", "must change a requirement", "wrong window for an anchor", "cannot target Cheapest…").
**Covers:** `UX-CHAL-07`,`UX-CHAL-08`,`manual.md:515-524`.

### CLIENT-UX-VEC-50 — Step 2b forced public choice: Shelter on Their Terms
**Given** World invokes *Shelter on Their Terms* (Influence 1 or 2 clause; another live Situation below final position).
**When** the Troupe reaches step 2b.
**Then**
- DOM: a public choice prompt appears with the two options: **Accept** (−1 Influence, advance the named Situation one position) / **Refuse** (+1 Influence), naming the other Situation; the choice is fixed and public; no cancel.
- Wire: the World's invoke specifies the named Situation; the Troupe sends `CHALLENGE_STEP{step:'2b',input:{option:'accept'}}` → `ForcedChoiceResolved`; at step 4 the UI applies the modifier and (on Accept) visibly moves the named Situation with its arrivals and re-reads requirements; cancelling at step 3 prevents all effects (`manual.md:577`,`manual.md:1635-1641`).
**Covers:** `UX-CHAL-10`,`manual.md:577`,`manual.md:1635-1641`.

### CLIENT-UX-VEC-51 — Step 3 Reply eligibility: cancellation, contribution, clause-answer
**Given** three fixtures: (a) an intervention pending; (b) no intervention; (c) a clause-answer Reply available.
**When** the Troupe opens step 3.
**Then**
- (a) cancellation Plan appears eligible; contribution Plans with matching capabilities appear eligible; non-matching contribution disabled with reason.
- (b) cancellation Plans disabled ("no intervention to cancel"); Reply Pass available.
- (c) clause-answer Plan shows "reserves the external slot — no tool or other source" and requires no matching capability per printed window; choosing it later disables external-source slots at step 5.
- Pricing: prepared Plan = 0 Supplies; hand Plan = printed price, **no** Troupe hand-play surcharge; both still use the one Reply (`manual.md:530-535`,`manual.md:620-626`).
**Covers:** `UX-CHAL-09`,`manual.md:530-535`,`manual.md:1495-1499`.

### CLIENT-UX-VEC-52 — Step 5 allocation constraints
**Given** step 5 with leader fixed, two other committed creatures, one carried tool, one carried Reply contribution Plan, 1 Vis.
**When** the Troupe builds the allocation.
**Then**
- DOM: at most one assistant, one external source, one boost; assistant must contribute a positive matching capability (otherwise disabled); external choices: tool **or** grog **or** Reply Plan, not several; Reply Plan reservation disables tool/grog options; Push only on a contributing unfatigued person; Vis only on a Magic contribution; totals show clause-by-clause met/unmet without moving surplus between clauses.
- If a clause-answer Reply was invoked, the capability choice control appears and is frozen with the package; "you cannot change this later" copy (`manual.md:589-599`,`manual.md:616-634`).
**Covers:** `UX-CHAL-10`,`manual.md:616-634`.

### CLIENT-UX-VEC-53 — Step 5 pay and freeze; then locked package
**Given** `CLIENT-UX-VEC-52` valid allocation.
**When** the Troupe confirms **Pay & freeze**.
**Then**
- Wire: `CHALLENGE_STEP{step:5,input:{…}}` → `AllocationFrozen`,`EffortSpent`,`VisSpent?`,`ToolUsed?`,`FatigueGained?` and any commitment `DriveFired`/`PowerBroke`.
- DOM: all allocation controls become read-only; effort/markers update from events only (no optimistic change); the wizard shows the frozen sources; no "back" to step 1–5 controls remain; the log lists each cost.
**Covers:** `UX-CHAL-11`,`CLIENT-API-44`,`manual.md:596-599`.

### CLIENT-UX-VEC-54 — Step 6 base Cast and Counter-Magic
**Given** an allocation that commits Magic on a carried tool; the World invoked *A Working Unmade* (Counter-Magic spell) which survived.
**When** step 6 resolves.
**Then**
- Wire: `CastRecorded{base:true}`, then `CounterMagicApplied` (all Magic contributions suppressed); no extra Cast for a spell Plan already Cast in Reply.
- DOM: the frozen Magic contribution displays "suppressed" with icon+text; the base Cast badge appears once even if suppressed; the final check (step 7) still reads other contributions normally (`manual.md:601-604`).
**Covers:** `UX-CHAL-12`,`manual.md:601-604`.

### CLIENT-UX-VEC-55 — Step 7 re-reads requirements after a mid-attempt panel change
**Given** a Challenge where a committed Lore contribution fires a power's Drive, breaking it and moving the Situation back one position (new panel).
**When** step 7 renders.
**Then**
- Wire: `DriveFired`,`PowerBroke`,`SituationSteered`/break-retreat events, then `RequirementRead` against the **current** panel; frozen sources unchanged.
- DOM: the route readout re-renders with the new panel's clauses and a "panel changed" note; already-committed contributions show their frozen values; no reallocation controls; if the new requirements are met, Clear; otherwise Concede/Fail.
**Covers:** `UX-CLAUSE-01`,`UX-CHAL-11`,`manual.md:2348-2368`,`manual.md:751-754`.

### CLIENT-UX-VEC-56 — Concede or fail at step 7
**Given** two fixtures: (a) Approach with 2 unmet clauses, beats remaining; (b) Securing with 1 unmet clause on the last beat.
**When** the Troupe chooses Concede in (a), then continues; and in (b) chooses Concede on the last beat.
**Then**
- (a) DOM: dialog lists each unmet clause and "+1 World point per clause"; confirm → `ClauseConceded` ×2, World recorded points +2, stage clears, Salvaging banner; no extra beat spent; subsequent Securing clear yields **Salvage** (no Troupe points, no seals bonus, no Secured reward) (`manual.md:650-658`).
- (b) DOM: warning "last beat — clearing Securing on the last beat ends as a Salvage"; confirm → Salvage; no overrun. If instead the stage were non-final, the UI must show the immediate-overrun warning before confirm.
**Covers:** `UX-CHAL-12`,`manual.md:644-658`.

### CLIENT-UX-VEC-57 — Attempt close: invoked Plans discarded, Ethereal removed, no second windows
**Given** a Challenge where a carried Ethereal piece (Lucky Stranger) was **allocated** (committed) and the attempt is Negated at step 5; plus invoked Plans on both sides.
**When** the attempt closes.
**Then**
- Wire: `AttemptNegated`; then `CardDiscarded` for invoked Plans; `EtherealPieceRemoved` for the consumed Stranger; `AttemptClosed`.
- DOM: early-end panel explains committed costs stay paid, no base Cast, no concession; the Stranger leaves the carry area with a "consumed" note; the Lucky Stranger card point (if first counted allocation) is already recorded and shown in the ledger; no additional intervention/Reply windows open.
**Covers:** `UX-CHAL-14`,`UX-CLIENT-API` cleanup rules, `manual.md:598`,`manual.md:2369-2379`.

---

## 7. Aftermath, scoring and end

### CLIENT-UX-VEC-58 — Aftermath stepper structure and ownership
**Given** `FIX-AFTER1` (Levy Secured; Open Tables live at III with Hold:none; World 1 unused response).
**When** the Aftermath opens.
**Then**
- DOM: 8-step rail with labels; step 1 active for the World ("discharge unused responses"), other steps auto apart from the defined choices; the Troupe sees a read-only waiting state for step 1 ("The World may discharge unused responses").
- The stepper always appears, even after a decline (`manual.md:835`).
**Covers:** `UX-AFTER-01`,`manual.md:831-876`.

### CLIENT-UX-VEC-59 — Step 1 containment discharge
**Given** step 1, World 1 unused response, 3 Supplies, a power at Strain 2.
**When** the World chooses discharge for that power, then finishes step 1.
**Then**
- Wire: `AFTERMATH_CHOICE{step:1,choice:{kind:'discharge',powerId}}` → `ContainmentDischarged` (response 1→0, Supplies 3→2, Strain 2→1); then `{step:1,choice:{kind:'endStep1'}}` → step 2.
- DOM: Strain pip updates; "remaining responses lost" note; discharge is unavailable with 0 responses/0 Supplies; step 2 read-only.
**Covers:** `UX-AFTER-01`,`SPEC-GAP-UI-04`,`manual.md:837`.

### CLIENT-UX-VEC-60 — Step 2 capture list
**Given** Aftermath where the target was Secured and another live Situation is at its final position (due).
**When** step 2 renders.
**Then**
- DOM: capture list shows the Secured target and every World-concluded final-position Situation; the exact awards/rewards are shown as "captured" before any removal; the overrun/withdrawn target (if any) is listed as World-concluded; no controls.
**Covers:** `manual.md:839-843`,`manual.md:841`.

### CLIENT-UX-VEC-61 — Step 3 departures, rewards set aside
**Given** the Secured target has a sealed route, a World holding and attached permanents in its zone, and prints a Troupe reward; another World-concluded Situation prints a World reward holding.
**When** step 3 renders and the World places the reward holding.
**Then**
- DOM: departures feed lists "Troupe +2 (+1 seal) recorded"; "World holding destroyed"; "attachments discarded"; "Custodian → reserve"; "Troupe gains *The Mercenary Hall*"; the World-concluded Situation departs with its award and its set-aside reward is then placed by the World in a surviving zone with an empty holding slot (or reserve).
- Wire: `DeparturesResolved`,`RewardHoldingGained`.
- DOM after: resolved pile has reasons Secured/World-concluded; prepared Plans at departed zones show `unbound`.
**Covers:** `manual.md:844-851`,`manual.md:884-886`.

### CLIENT-UX-VEC-62 — Step 4 Hold provisional and Hold: none
**Given** a live Situation at/past its Hold position with unused marker; *A Season of Open Tables* live at III with **Hold: none**; a step-4 Funding panel effect on another Situation.
**When** step 4 renders.
**Then**
- DOM: the Hold-eligible Situation shows "Hold income +1 provisional (paid at step 5 if within cap)"; the Hold:none Situation shows "Hold: none — never pays, never marks paid" while its Funding effect resolves and is logged; markers are not yet flipped to paid.
**Covers:** `manual.md:852-855`,`manual.md:878`.

### CLIENT-UX-VEC-63 — Step 5 cap: whole awards, closest to 4
**Given** `FIX-AFTER-CAP`: Situation income 3 (conclusion A) + 2 (conclusion B) + 1 + 1 (holds) = 7? use manual Example 2: income 5 (2+1+1+1) cap 4.
**When** the World selects awards to pay.
**Then**
- DOM: all Situation-income awards listed with sources; a cap meter 0/4; only **whole** awards selectable; the UI enforces ≤4 and "as close as whole awards allow"; the World can select 2+1+1 = 4; the unpicked Hold shows "unpaid — marker stays unused" (not flipped).
- Wire: `AFTERMATH_CHOICE{step:5,choice:{kind:'cap',pointIds}}` → `SituationIncomeCapped`,`HoldPaid` for paid holds only.
**Covers:** `UX-AFTER-02`,`UX-AFTER-03`,`manual.md:857-860`,`manual2.md:1250-1254`.

### CLIENT-UX-VEC-64 — Cap when whole awards cannot reach 4
**Given** Situation income: a 3-point conclusion and a 2-point conclusion, cap 4.
**When** the cap selector renders.
**Then** the UI explains "with whole awards of 3 and 2, you collect **3**, not 4; neither award can be split"; selecting the 2 alone or both (5) is invalid; only {3} satisfies "as close as whole awards allow"; server would reject other sets with `ILLEGAL_COMMAND` (`manual.md:859`).
**Covers:** `UX-AFTER-02`,`manual.md:859`.

### CLIENT-UX-VEC-65 — Step 6 sacrifice to five
**Given** 6 live Situations after step 3.
**When** step 6 renders.
**Then** the UI states "must sacrifice exactly 1"; selects are limited to live Situations including a surviving nonfinal overrun target; no points are shown for the sacrifice; confirm → `SituationsSacrificed`, departures, recovery due; a permanent reward gained this Aftermath whose Situation is sacrificed moves to reserve.
**Covers:** `UX-AFTER-04`,`manual.md:862-866`.

### CLIENT-UX-VEC-66 — Step 7 award and end check
**Given** a game where Troupe recorded 2 (secured) and World recorded 4 (cap), starting scores T=8 W=7; or `FIX-END` where T reaches 10.
**When** step 7 resolves.
**Then**
- Wire: `PointsAwarded`; if either score ≥10 → `GameEnded{result}`; else no `GameEnded`.
- DOM: simultaneous award count-up for both seats; recorded chips cleared; result screen: winner/higher score/draw, final scores, reason ("score ≥10" or "cycle 10"); no further command controls; replay link. If not ended: "Game continues to cycle n+1".
**Covers:** `UX-AFTER-05`,`UX-SCORE-01`–`03`,`manual.md:868-871`,`manual.md:210`.

### CLIENT-UX-VEC-67 — Step 8 close: fatigue aging, records, next Dawn; decline path
**Given** two fixtures: (a) Aftermath ends with new Fatigue and no old Fatigue; (b) the Troupe declined Night earlier.
**When** step 8 resolves.
**Then**
- (a) `FatigueAged`,`CycleEnded` → next Dawn: new Fatigue stays, old is removed; endeavour records and Salvaging cleared; Phase HUD cycle n+1.
- (b) The Aftermath ran normally; the World's 3 responses were available at step 1; no overrun/withdraw point existed; the next Dawn proceeds (`manual.md:457-459`,`manual.md:873-876`).
**Covers:** `UX-DAWN-01`,`manual.md:873-876`.

---

## 8. Hidden-information attempts

### CLIENT-UX-VEC-68 — Face-down identity never reaches the wrong viewer
**Given** `FIX-HIDDEN` with a face-down World specialist; both clients open the zone.
**When** the Troupe hovers, focuses, opens the card zoom, and the page serialises.
**Then**
- DOM Troupe: "Face down World specialist — marker 4, support place 2"; the zoom has no name, no `profileId`, no art initial, no title attribute; hidden token has no identity-bearing `data-testid`.
- Privacy: the serialised `welcome` snapshot/events for the Troupe contain no `profileId`/definition id for the hidden token (payload audit, `CLIENT-API-41`); World viewer sees its own identity with a "hidden from Troupe" pill.
**Covers:** `UX-HIDDEN-01`,`UX-HIDDEN-02`,`CLIENT-API-40`.

### CLIENT-UX-VEC-69 — Prepared Plan: marker/amount public, identity private
**Given** `FIX-HIDDEN` with unknown Plan P1 (owner Troupe) and known Plan W2 (owner World, revealed earlier).
**When** both clients inspect the Situation.
**Then** both viewers see P1 face down with marker, owner, paid amount (public), "identity hidden"; W2 displays `known` + name; the Troupe's own P1 shows its name privately. No opponent Plan name appears in the other viewer's DOM/payload.
**Covers:** `UX-HIDDEN-03`,`manual.md:825`,`manual.md:821`.

### CLIENT-UX-VEC-70 — Hand privacy in payload and DOM
**Given** both players hold cards.
**When** each client renders and logs in.
**Then** each viewer sees only its own hand identities; the opponent's hand is a count; the serialised snapshot/event frames for a viewer contain no opponent `cardId`s; the `<title>`, notifications, URL and `localStorage` never contain hand card names (`CLIENT-API-40`,`CLIENT-API-99`).
**Covers:** `UX-HIDDEN-04`,`CLIENT-API-41`.

### CLIENT-UX-VEC-71 — Hidden-entry announcements do not leak identity
**Given** the World deploys a power face down from hand at an empty slot (2 Supplies paid).
**When** the events arrive at the Troupe client.
**Then** the public log says "World deployed a face-down power at <Situation>, paid 2 Supplies, slot occupied"; it does **not** say which card; the World client shows its own identity. A public payment narrowing possibilities is shown as knowledge, not as a name (`manual.md:790-792`).
**Covers:** `UX-DAY-12`,`UX-HIDDEN-04`,`manual.md:790-796`.

### CLIENT-UX-VEC-72 — Illegal hidden-information access via raw protocol
**Given** a Troupe session and a known hidden token public id.
**When** the test client sends `DAY_ACTION{kind:'DISPerse', targetId:<hidden-specialist-id>}` (legal target type) and separately attempts a command naming a hidden profile/Plan id it should not know.
**Then** the legal command is accepted (targeting by public id is allowed); the illegal one is rejected with `ILLEGAL_TARGET`/`ILLEGAL_COMMAND` whose message contains no hidden name/identity; no state change; the rejection is logged server-side.
**Covers:** `CLIENT-API-92`,`CLIENT-API-43`,`CLIENT-API-40`.

### CLIENT-UX-VEC-73 — Intel spend restrictions
**Given** a Situation with Intel 0; another with Intel 2 but no face-down items; another with Intel 1 and two face-down items.
**When** the Troupe opens reveal pickers in the allowed windows.
**Then** picker only offers the third Situation; the others are disabled with reasons ("no Intel here", "nothing face down to reveal"); selecting a hidden id not offered is rejected by server; spending Intel outside the three windows is rejected (`WRONG_PHASE`/`ILLEGAL_COMMAND`).
**Covers:** `UX-HIDDEN-07`,`manual.md:804-811`.

### CLIENT-UX-VEC-74 — Spectator sees only public information
**Given** spectators enabled; a spectator joins mid-Night with hands and hidden tokens on the board.
**When** the spectator opens the table.
**Then** hand sizes show as counts; no hand card names in DOM/payload; face-down tokens stay face-down; the spectator log contains only public events; the action area shows "Spectating — you cannot act" and no command frames are possible.
**Covers:** `UX-SPECT-02`,`CLIENT-API-78`–`81`.

### CLIENT-UX-VEC-75 — Recovery Plan destinations remain secret until simultaneous reveal
**Given** a recovery-due Dawn; both players have unbound Plans.
**When** the Troupe submits its destinations and the World has not yet submitted.
**Then** neither player's chosen destinations are rendered to the other before the reveal event; each sees its own choices as "submitted (secret)"; on `PlanDestinationsRevealed` both destinations appear together with the moved/known Plan markers (`manual.md:888-893`).
**Covers:** `UX-DAWN-03`,`SPEC-GAP-UI-08`.

---

## 9. Reconnect, replay and stale state

### CLIENT-UX-VEC-76 — Reconnect mid-Challenge restores the exact step
**Given** a live client at Challenge step 3 (Reply) when the socket drops.
**When** the client reconnects.
**Then** `welcome` snapshot has `attempt.step='reply'`; the wizard re-renders at step 3 with the same frozen route/leader/pending intervention, the correct `legal` inputs, and a banner "Resumed at step 3"; no earlier-step controls are offered; the log shows history (or a gap marker) but no re-execution of steps.
**Covers:** `UI-06` (connection badge), `CLIENT-06`, `CLIENT-API-49`–`54`.

### CLIENT-UX-VEC-77 — In-flight command reconciliation without duplicate effects
**Given** the Troupe confirmed an action; the socket drops after the client sent the command but before the response.
**When** the client reconnects.
**Then** if the command's events are in the new snapshot/log the client clears pending and does not resend; if absent it resends the **same `commandId`** with the fresh `expectedSeq`; the engine must not apply it twice (idempotency); the UI shows one action, one cost, one event set.
**Covers:** `CLIENT-API-51`,`CLIENT-API-29`,`CLIENT-API-33`.

### CLIENT-UX-VEC-78 — Sequence gap triggers resync
**Given** a client whose `lastSeq=100` receives a frame starting at `seq=105`.
**When** the frame is processed.
**Then** the client does not apply the frame; it performs the resync procedure; after resync the board matches the server snapshot; the log is marked "history gap — replayed from snapshot" until reloaded from replay (`CLIENT-API-36`,`CLIENT-API-39`).
**Covers:** `CLIENT-API-54`.

### CLIENT-UX-VEC-79 — Stale state: one retry then review
**Given** a client submits a command with an outdated `expectedSeq`.
**When** the server responds `rejected{STALE_STATE}` followed by the current snapshot.
**Then** the client resyncs, and if the intent is still valid retries once with the same `commandId`; if it fails again (or the state changed meaning) it shows "the game moved on — review the board" and drops the draft (`CLIENT-API-53`,`CLIENT-API-65`).
**Covers:** `CLIENT-API-53`, `CLIENT-API-65`, `CLIENT-API-54`.

### CLIENT-UX-VEC-80 — Offline/reconnecting is read-only
**Given** the client goes offline mid-Day.
**When** the player tries to submit an action.
**Then** controls are disabled with "Reconnecting…"; the board is marked stale; no command is queued or auto-sent; drafts may be preserved; on reconnect the board syncs and the player must confirm again (`CLIENT-API-12`,`CLIENT-API-17`).
**Covers:** `UX-ERR-02`, `CLIENT-API-12`, `CLIENT-API-17`, `CLIENT-API-49`.

### CLIENT-UX-VEC-81 — Replay does not leak private data
**Given** a completed game with private events in it.
**When** a participant opens `/table/:id/replay` and scrubs through the Night.
**Then** the replay renders only the data that viewer could see at each seq point; the opponent's hand names/prepared-Plan identities appear only after their reveal points; no future information appears before its seq; the replay has no command controls (`CLIENT-API-55`–`58`).
**Covers:** `UX-REPLAY-02`,`CLIENT-API-81`.

### CLIENT-UX-VEC-82 — Replay reproduces the final board (parity)
**Given** the server event log for a completed game and the live client's final snapshot at `seq=N`.
**When** the replay viewer loads and jumps to the end.
**Then** the replayed visible state equals the final snapshot for that viewer (same public board, markers, scores; same private data for the participant); the dev-only `stateHash()` comparison passes (`CLIENT-API-58`).
**Covers:** `UX-REPLAY-01`,`CLIENT-API-57`.

---

## 10. Illegal command rejection

### CLIENT-UX-VEC-83 — Wrong seat / wrong turn
**Given** the Troupe it is not the Troupe's turn (World active).
**When** the test client sends `DAY_ACTION{kind:'GAIN_SUPPLIES'}` with the Troupe token.
**Then** the server returns `error{code:'NOT_YOUR_TURN'}` (or `WRONG_PHASE`); no state change; no event; the UI never offers the control; the error message contains no hidden data.
**Covers:** `CLIENT-API-60`,`CLIENT-API-61`.

### CLIENT-UX-VEC-84 — Insufficient resource
**Given** the Troupe has 1 Supply; a 2-Supply Plan is prepared.
**When** the test client submits `PREPARE_PLAN` for that card.
**Then** `INSUFFICIENT_RESOURCE`; no cost paid, no card moved; the composer shows the required vs available amounts from the last projection.
**Covers:** `CLIENT-API-62`.

### CLIENT-UX-VEC-85 — Wrong phase
**Given** Day phase.
**When** the client sends `COMMIT_NIGHT`.
**Then** `WRONG_PHASE`; no state change; UI would show the Dusk control only in Dusk.
**Covers:** `CLIENT-API-60`.

### CLIENT-UX-VEC-86 — Challenge step mismatch
**Given** an attempt at step 3 (Reply).
**When** the client sends `CHALLENGE_STEP{step:5,...}`.
**Then** `STEP_MISMATCH`; the wizard resyncs to step 3 from the snapshot; the late/early allocation does not apply; log shows the rejection only in dev mode.
**Covers:** `CLIENT-API-64`,`CLIENT-API-54`.

### CLIENT-UX-VEC-87 — Duplicate command is idempotent
**Given** a command was accepted and applied.
**When** the same `commandId` is sent again.
**Then** the server returns `DUPLICATE_COMMAND` (or the original outcome) and does not apply side effects twice; the client treats it as success and reconciles (`CLIENT-API-33`,`CLIENT-API-66`).
**Covers:** `CLIENT-API-33`.

### CLIENT-UX-VEC-88 — Malformed / unknown command
**Given** a connected client.
**When** the test client sends a malformed payload (missing required input, unknown `kind`, wrong types, extra unknown command type).
**Then** the server rejects with `ILLEGAL_COMMAND`/structured error; no state change; the client UI cannot produce these payloads (composer validation) but the server stays safe.
**Covers:** `CLIENT-API-59`.

### CLIENT-UX-VEC-89 — Hidden-target injection attempt
**Given** a Troupe client that has observed a face-down token's public id.
**When** the test client targets the hidden token with an action that requires a face-up target (e.g. Work an anchor, table action) and separately names a guessed profile id in a placement/payload.
**Then** both are rejected (`ILLEGAL_TARGET`/`ILLEGAL_COMMAND`) with non-leaking messages; the rejection does not confirm or deny the guessed identity; no state change.
**Covers:** `CLIENT-API-92`,`CLIENT-API-43`.

---

## 11. Local hot-seat privacy

### CLIENT-UX-VEC-90 — Hot-seat table with two seats on one device
**Given** hot-seat enabled at create (`FIX-HOTSEAT`).
**When** the device starts the game and reach cycle 1 Day.
**Then** a `HotSeatGate` asks to hand the device to the first active seat; only one viewer's private surfaces are mounted; the public board shows; both seats' tokens exist server-side; the header shows the currently revealed seat.
**Covers:** `UX-HOTSEAT-01`,`CLIENT-API-82`.

### CLIENT-UX-VEC-91 — Gate before any private view
**Given** hot-seat at the World's Dusk commit? — use the World's intervention step in a Challenge (World hand needed).
**When** the engine waits for the World.
**Then** the gate appears before rendering the World's hand/identities; the Troupe's screen (and its hand) is unmounted; the gate is opaque full-screen with no underlying card faces; a tap reveals the World view.
**Covers:** `UX-HOTSEAT-02`,`UX-HOTSEAT-05`.

### CLIENT-UX-VEC-92 — No previous-seat residue in DOM or storage
**Given** the Troupe has just acted; the device passes to the World.
**When** the World view is revealed.
**Then** the Troupe's hand card names are absent from the DOM, accessibility tree, component props and sessionStorage; only public Troupe data remains; server snapshots used are the World's projection.
**Covers:** `UX-HOTSEAT-03`,`CLIENT-API-83`,`CLIENT-API-85`.

### CLIENT-UX-VEC-93 — Auto-hide and manual hide
**Given** the World has been revealed for the configured idle time (default 60 s).
**When** the timer elapses (or **Hide & pass** is pressed).
**Then** the app returns to the gate, unmounting private data; no command is sent; re-revealing requires a tap.
**Covers:** `UX-HOTSEAT-03`.

### CLIENT-UX-VEC-94 — Commands use the acting seat token
**Given** hot-seat device at the World's action.
**When** the World submits a Day action.
**Then** the command frame carries the **World** seat token (not the host's/last seat); a Troupe-token command from the same device would be rejected as wrong turn; the UI prevents sending with the inactive viewer.
**Covers:** `CLIENT-API-83`,`CLIENT-API-84`.

### CLIENT-UX-VEC-95 — Private log rows gated
**Given** hot-seat device with private events for both seats in the log.
**When** one seat is revealed.
**Then** only that seat's private event rows are rendered; when gated, private rows for both seats are absent; public rows remain visible.
**Covers:** `UX-HOTSEAT-06`.

---

## 12. Accessibility, responsive layout and timers (support vectors)

### CLIENT-UX-VEC-96 — Keyboard-complete Day flow
**Given** `FIX-DAY1`, keyboard only.
**When** the player navigates to the action panel, opens Gain Supplies, confirms, then passes.
**Then** every control is reachable with Tab/arrows; Enter activates; focus is managed (wizard step heading on step change, focus return on dialog close); no keyboard trap; the flow completes without a pointer.
**Covers:** `UX-A11Y-01`–`03`,`UX-A11Y-11`.

### CLIENT-UX-VEC-97 — Screen-reader state labels and live announcements
**Given** a screen reader (or accessibility-tree snapshot).
**When** the phase changes and a zone is focused.
**Then** the zone's accessible name includes position, tight/due, power/Strain/used, support occupancy, Intel, seal, Hold state; phase/turn changes are announced via `role=status`; errors via `role=alert`; card/grog/tool states are expressed as words, not glyphs alone.
**Covers:** `UX-A11Y-04`–`06`,`UX-A11Y-14`.

### CLIENT-UX-VEC-98 — Colour is never the only channel
**Given** a state with closed/sealed routes, a due Situation, a paid Hold, a used marker, a broken power.
**When** screenshots are rendered in grayscale/colour-blind simulation.
**Then** each state still distinguishes by icon/shape/label/pattern (per `ux-spec.md` §21); no state relies on red/green contrast alone; AA contrast holds.
**Covers:** `UX-COLOR-01`–`04`,`CLIENT-UX-06`.

### CLIENT-UX-VEC-99 — Reduced motion
**Given** `prefers-reduced-motion: reduce`.
**When** Drift/Reveal/Award animations would play.
**Then** no large motion occurs; state changes are still announced and visible; no infinite pulse is used as the "your turn" signal.
**Covers:** `UX-A11Y-08`.

### CLIENT-UX-VEC-100 — Phone portrait full action loop
**Given** a 390×844 viewport (`focus-compact`).
**When** the player opens the action sheet, chooses an action, picks targets from the board (district via swipe/tap), confirms, then checks the log.
**Then** the full loop works without horizontal page scroll; the decision panel auto-expands on the player's turn; tap targets ≥44 px; all counts reachable via the zone inspector; the phase HUD is sticky.
**Covers:** `UX-RESP-03`–`09`,`CLIENT-UX-10`.

### CLIENT-UX-VEC-101 — Tablet landscape Challenge wizard
**Given** a 1024×768 tablet landscape viewport.
**When** the Troupe runs through Challenge steps 1→7.
**Then** the wizard renders as a panel with a readable stepper; the board remains consultable; confirm buttons are pinned and visible; no controls are clipped; touch scrolling inside the step panel does not scroll the page.
**Covers:** `UX-RESP-02`,`UX-RESP-07`.

### CLIENT-UX-VEC-102 — Timer expiry applies the server default
**Given** timers enabled, a 5 s deadline, the World's Day turn.
**When** the deadline passes without input.
**Then** the server applies the default `PASS`; the client receives events/log "automatic (timeout)"; no command is sent by the client; the UI shows what happened and that no resources were spent; control passes (`CLIENT-API-74`–`77`, `protocol.md` §6).
**Covers:** `UX-TIMER-01`–`05`.

### CLIENT-UX-VEC-103 — Text zoom / large-card mode
**Given** 200% browser zoom and the "large card text" preference.
**When** the player opens the zone inspector and the hand.
**Then** text reflows without clipping; no horizontal page scroll on phone; the board remains operable; contrast holds.
**Covers:** `UX-A11Y-13`.

---

## Traceability and coverage summary

### Vector → spec → manual (spot table)

| Vector range | Area | Primary spec IDs | Manual anchors |
|---|---|---|---|
| 01–07 | Lobby/invite/auth | `UI-00`–`UI-03`, `UX-LOBBY-01`–`08`, `CLIENT-API-18`–`25` | Components 102–157; Setup 161 |
| 08–15 | Setup | `UI-04`, `UX-SETUP-01`–`08`, `CLIENT-API-26`–`28` | Setup 157–189; 164–173; 175–183 |
| 16–26 | Day | `UI-20`, `UX-DAY-01`–`13`, `CLIENT-API-87` | Day 394–446; Intel 400; hands 145 |
| 27–32 | Dusk | `UX-DUSK-01`–`08` | Dusk 447–459; Intel 450 |
| 33–45 | Night beats | `UX-NIGHT-01`–`08`, `UX-CHAL-13` | Night 461–541 |
| 46–57 | Challenge wizard | `UX-CHAL-01`–`16`, `UX-CLAUSE-01` | Challenge 543–704; Timing 2335–2379 |
| 58–67 | Aftermath/scoring/end | `UX-AFTER-01`–`05`, `UX-SCORE-01`–`06` | Aftermath 831–895; Scoring 192–213 |
| 68–75 | Hidden info | `UX-HIDDEN-01`–`10`, `CLIENT-API-40`–`43` | Intel/hidden 786–829 |
| 76–82 | Reconnect/replay | `CLIENT-API-49`–`58`, `UX-REPLAY-01`–`04` | — (protocol/architecture) |
| 83–89 | Illegal commands | `CLIENT-API-59`–`73` | manual 2367 (no-op legality), protocol §7 |
| 90–95 | Hot-seat | `UX-HOTSEAT-01`–`07`, `CLIENT-API-82`–`86` | — (client feature; PLAN D2) |
| 96–103 | A11y/responsive/timers | `UX-A11Y-01`–`14`, `UX-RESP-01`–`09`, `UX-TIMER-01`–`05` | — (PLAN/NFR architecture §10) |

### Counts

| Deliverable | Count |
|---|---|
| Acceptance vectors | **103** (07 lobby/auth, 08 setup, 11 Day, 06 Dusk, 13 Night, 12 Challenge, 10 Aftermath, 08 hidden-info, 07 reconnect/replay, 07 illegal-command, 06 hot-seat, 08 support) |
| Wire-level assertions | every vector includes at least one command/event assertion |
| Privacy assertions | 14 vectors (68–75, 89, 92, plus hand/identity checks inside 11, 18, 34, 49, 57, 81, 94) |
| Manual anchors exercised | Setup, Components, ch.1–13, Timing appendix, Quick Reference (no manual edits) |
| FK references | `ux-spec.md` §2–§22; `api-usage.md` §2–§18; `protocol.md` §1–§7; `domain-model.md` §9 |

### Known gaps exercised (blocked until resolved)

| Gap | Vectors affected | Blocking behaviour |
|---|---|---|
| `SPEC-GAP-UI-01` setup placement command | 11, 12, 15 | setup cannot be played online |
| `SPEC-GAP-UI-02` Day Intel reveal command | 22, 48 | Day Intel window blocked |
| `SPEC-GAP-UI-04` Aftermath step 1/3 choices | 59, 61 | Aftermath interactive steps blocked |
| `SPEC-GAP-UI-08` simultaneous secrets | 27, 75 | reveal timing assertions need protocol clarity |
| `SPEC-GAP-UI-14` Night Reply command | 38, 39 | Reconnoitre/Regroup Replies blocked |
| `SPEC-GAP-UI-16` command naming | all | wire names must be frozen before E2E |
| `SPEC-GAP-UI-20` timer defaults per step | 102 | timeout defaults need definition |
