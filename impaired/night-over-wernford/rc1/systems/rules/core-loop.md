# CORE-LOOP — implementation specification (RC1.0)

**Deliverable:** S5 · **Owner:** WS1 (CORE analyst) · **Status:** draft for Lead integration.
**Normative source:** RC1.0 `manual.md` (all line refs are to that file at time of writing) and the RC1.0 changelog. No manual edits. Companion files: [`situations.md`](situations.md) (SIT-*), and the Lead-owned `domain-model.md`, `protocol.md`, `effect-dsl.md`; other workstreams own `CRE-*` (creatures/powers), `AFT-*` (Aftermath/scoring), `DATA-*` (card data), `CLIENT-*`.
**Contents:** 38 CORE rules + 32 NIGHT rules · 42 commands · 85 core-owned events + 25 borrowed interface events · 17 DEC-CORE decisions · 6 SPEC-GAP-CORE · 58 vectors in `../testing/vectors/core-loop.md`.
**Language:** RFC 2119 (MUST / MUST NOT / MAY). IDs: `CORE-*` (setup, cycle, Day, Dusk, session), `NIGHT-*` (Night, endeavour, Challenge/attempt, windows, endings, compulsory events), `SIT-*` in `situations.md`. Every decision the manual leaves implicit is logged as `DECISION DEC-CORE-nn` with a default; contradictions/under-specification are `SPEC-GAP-CORE-nn`. Commands are PascalCase; events are past-tense; state fields are camelCase.

---

## 0. Conventions

### 0.1 State visibility

| Tag | Meaning |
|---|---|
| `PUB` | Sent to both players (and the public log). |
| `PRIV:<seat>` | Sent only to that seat; server stores the full value. |
| `SERVER` | Never sent to clients; used for determinism/anti-cheat. |

Every event in this spec carries a `visibility` (`PUB`/`PRIV:<seat>`/`SERVER`) and a typed payload. Where a payload key is private (e.g. a drawn card's `cardId`), the event is delivered in a redacted form to the other viewer; see `protocol.md`. Private keys are marked `[priv]` below.

### 0.2 Commands and windows

- The engine is a deterministic reducer: `(state, command) → (state', events[])`. A command is **accepted** only from the seat that owns the current window, in the current phase; otherwise it is **rejected** with `CommandRejected {commandType, reason}` and **no state change** (see §14).
- A **window** is the interval in which one seat may issue one of a closed set of commands. Windows are strict: only the named seat may act, only the listed commands are legal, and every window is closed by an explicit command or by the engine's automatic resolution.
- No command is legal after `match.status = ended`.
- Events are ordered deterministically in the emitted array; the engine MUST NOT rely on wall-clock time.

### 0.3 Two distinct clocks

`CORE` treats three scopes separately and never conflates them (RC1.0 507, 511):
1. **Attempt** — one Challenge or Work-anchor transaction. Ends: `clear`, `fail`, `prevented`, `negated`.
2. **Endeavour** — the Night job. Ends: `secured`, `salvaged`, `withdrawn`, `overrun`.
3. **Situation departure** — resolved in Aftermath (`AFT-*`). Ends: `secured`, `salvaged`, `worldConcluded`, `sacrificed`.

---

## 1. Core-loop state slice

Full entity model is `domain-model.md`; this is the slice the core-loop reducer reads/writes.

### 1.1 Match and cycle

| Field | Type | Default | Visibility | Notes |
|---|---|---|---|---|
| `matchId` | string | — | PUB | |
| `seed` | string | command | SERVER | seeded RNG for all shuffles/draws (DEC-CORE-01) |
| `status` | `setup / playing / ended` | `setup` | PUB | |
| `winner` | seatId / `"draw"` / null | null | PUB | set by end check (`AFT-*`) or concession |
| `endReason` | enum / null | null | PUB | `scoreTen`, `cycleTen`, `concession` |
| `cycleNumber` | int (1-based) | 1 | PUB | |
| `phase` | `setup / dawn / day / dusk / night / aftermath / ended` | `setup` | PUB | |
| `phaseStep` | string | — | PUB | sub-step marker, e.g. `dawn:refill`, `night:attempt` |
| `activeSeat` | `troupe / world` | — | PUB | whose decision closes the current window |
| `pendingInputs` | `PendingInput[]` | [] | PRIV:seat | client hint: `{seat, window, legalCommands}`; derived, not state truth |

### 1.2 Seats and resources

| Field | Type | Default | Visibility | Notes |
|---|---|---|---|---|
| `troupe.supplies` / `world.supplies` | int 0–12 | Setup: 5 each | PUB | cap 12; gain above cap is lost (RC1.0 138) |
| `troupe.vis` | int 0–3 | Setup: 2 | PUB | |
| `troupe.deck`, `world.deck` | cardId[] | shuffled at Setup | SERVER (order); count PUB | draw from empty = nothing (RC1.0 145) |
| `troupe.hand`, `world.hand` | cardId[] | 5 each | PRIV:<seat>; size PUB | limit 7 checked at Dusk |
| `troupe.discard`, `world.discard` | cardId[] | [] | PUB | |
| `troupe.preparedPlans` | PreparedPlan[] | [] | mixed (see domain model) | ≤3 counting placed + unbound |
| `troupe.deployedTools`, `troupe.equipment` | ToolInstance[] | [] | PUB | |
| `troupe.creatures` | six `CreatureInstance` | Setup | mostly PUB | effort 0–2, `fatigue: null/new/old`, `stun: bool`, `effort`, `home`/`committed` membership derived from `night.party` |
| `world.creatures` | token instances | Setup/escalation | type/zone/markers PUB; identity PRIV where face down | see CRE-* |
| `dayActions.troupe`, `dayActions.world` | int 0–4 | 4 at Dawn | PUB | |
| `responses.world` | int 0–3 | 3 at Dusk | PUB | |
| `world.handPlanPlayedThisNight` | bool | false | SERVER/PUB | once-per-Night hand-Plan limit (RC1.0 519) |
| `world.steerUsedToday` | bool | false | PUB (RC1.0 825) | reset at Dawn |
| `world.dailySteerMarker` | enum `available / used` | `available` | PUB | canonical marker name (RC1.0 125, 117) |

### 1.3 District (owned by SIT-*, referenced here)

`district.situations[]`, `district.queue[]`, `district.setAside[]`, `district.resolved[]`, `district.creationCounter`. See `situations.md` §1.

### 1.4 Day / Dusk

| Field | Type | Default | Visibility |
|---|---|---|---|
| `day.consecutivePasses` | int | 0 | PUB |
| `dusk.discardSubmitted` | `{troupe:bool, world:bool}` | false | SERVER |
| `dusk.committed` | `{targetSituationId, party[], carried[]}` / null | null | PUB |
| `dusk.declined` | bool | false | PUB |

### 1.5 Night / attempt (details in NIGHT-*)

| Field | Type | Default | Visibility |
|---|---|---|---|
| `night.activeSituationId` | situationId / null | null | PUB |
| `night.party` | creatureId[] (1–3) | — | PUB |
| `night.carried` | `{tools[], grogs[]}` ≤2 items | — | PUB |
| `night.beatsRemaining` | int 1–6 | 6 | PUB |
| `night.stageIndex` | 0 Approach, 1 Undertaking, 2 Securing | 0 | PUB |
| `night.salvaging` | bool | false | PUB |
| `night.outcome` | `secured / salvaged / withdrawn / overrun` / null | null | PUB |
| `attempt` | `AttemptState` / null | null | mixed (below) |
| `attempt.step` | `declared / intel / intervention / forcedChoice / reply / pending / allocation / cast / check / closed` | — | PUB |
| `attempt.kind` | `stageChallenge / anchor` | — | PUB |
| `attempt.stage` / `attempt.routeId` / `attempt.anchorId` | enum/string | — | PUB |
| `attempt.leaderId` / `reservedEffort` | creatureId / int | — | PUB |
| `attempt.grogAnchorPair` | `[capability, capability]` / null | null | PUB |
| `attempt.intervention` | `InterventionState` / null | null | PUB (identity if the Plan is revealed) |
| `attempt.forcedChoice` | `{optionChosen}` / null | null | PUB |
| `attempt.reply` | `{planInstanceId, mode}` / null | null | PUB after invocation |
| `attempt.allocation` | `{leader, assistant?, external?, boost?, clauseAnswer?}` / null | null | PUB |
| `attempt.frozenSources` | computed | — | server + replay |
| `attempt.casts` | int | 0 | PUB |
| `attempt.suppressed` | sourceRef[] | [] | PUB (per rule) |
| `attempt.prevented` / `attempt.negated` | bool | false | PUB |

---

## 2. SETUP

**Rule CORE-001 — match creation and district deal.** `CreateMatch{troupePlayerId, worldPlayerId, seed}` is accepted only when no match exists. Resolution (deterministic, using RNG derived from `seed`):
1. Set `status = setup`, `cycleNumber = 1`, `phase = setup`.
2. Shuffle the 19 **minor** Situations (DATA-*); deal the first 5 face up at starting positions **I, II, III, I, II** in the order dealt (RC1.0 164). Each: `position = startPosition`, `panel = startPosition`, `zone` empty (empty power slot, no Intel, no Steered/season markers), `creationOrder = dealIndex` (1-based), `arrivalsResolvedUpTo = 0`.
3. Shuffle **every remaining Situation** (remaining minors + all majors); take 13 face up as `queue` (order PUB); the remaining 12 → `setAside` unseen (RC1.0 165–166).
4. Place seed *Custodian Under Water* face up in the power slot of the **first Situation dealt to II**, `strain=0`, `used=false`, `face=up`; slot now occupied (RC1.0 168). Emit `SeedPowerPlaced`.
5. **Opening arrivals** (RC1.0 170 + 1012): for each starting Situation in **deal order**, for each position from I up to its start in **track order**, resolve every printed arrival entry for that position (SIT-040). Emit `ArrivalResolved` per entry.
6. Troupe places *Greybank's Gatehouse* at its covenant (holding token, permanent) (RC1.0 170).
7. Set `phaseStep = setup:specialists`, `activeSeat = world`. Emit `DistrictDealt` (payload: starting five with positions, queue card ids PUB, set-aside count PUB, seed placement).
8. `MatchCreated` is emitted first; on `FinishOpeningPlacement` continue:
9. Resources: both `supplies=5`; Troupe `vis=2`; scores/recordedPoints/Intel 0; Hold markers unused; no route sealed; reserve/tools/prepared/discards empty (RC1.0 175–179). Emit `ResourcesInitialized`.
10. Shuffle each player's 40-card deck (separate seeded streams; DEC-CORE-01 — *as built, one shared `${seed}:decks` stream, see DEC-STACK-10*); each draws 5 (no mulligan). Emit `HandDrawn{seat, count=5}` PUB and `CardDrawn` PRIV per card (RC1.0 181).
11. Emit `GameStarted`, then enter the **first Dawn** (CORE-010).

**Rule CORE-002 — opening specialist placement.** Between `DistrictDealt` and `FinishOpeningPlacement`, the World MAY issue `PlaceOpeningSpecialist{situationId, profileId, faceDown}` up to **three** times (RC1.0 170–173).
- Preconditions: phase `setup`; seat World; `situationId` ∈ starting five; target zone has a free **support place** (SIT-020); fewer than 3 placements made; `profileId` ∈ the 16 names.
- Resolution: create a World specialist token, `assignedSituationId`, `used=false`, `face=faceDown`, fresh marker; profile identity `PRIV:<world>` when `faceDown`, PUB otherwise.
- Events: `SpecialistPlaced{situationId, tokenId, faceDown}` PUB; identity only to World when hidden.
- `FinishOpeningPlacement{}` closes the window; unused placements are lost. Illegal: more than 3, no free place, unknown profile, non-starting Situation → `CommandRejected`.

**Rule CORE-003 — seat roles and win condition.** One Troupe seat, one World seat (RC1.0 161). End check is applied only in Aftermath step 7 (`AFT-*`): end if either score ≥10 or cycle 10 closed (RC1.0 210). `ConcedeMatch{}` is legal from either seat at any command boundary and ends the match immediately for the opponent (RC1.0 212; DEC-CORE-14).

---

## 3. CYCLE CONTROLLER

**Rule CORE-010 — phase machine.** The engine drives `phase` in the fixed order `dawn → day → dusk → night → aftermath → (dawn | ended)`; setup precedes cycle 1. Phase entry is automatic after the previous phase completes; there is no `AdvancePhase` player command. On `Aftermath` close (`AFT-*` step 8), if the game did not end, `cycleNumber += 1`, `phase = dawn`.

| State | Entry trigger | Exit | Owner spec |
|---|---|---|---|
| `setup` | `CreateMatch` | `FinishOpeningPlacement` | CORE |
| `dawn` | cycle start / aftermath close | resets/income applied → Day | CORE (SIT-* for drift/refill/arrivals/recovery) |
| `day` | Dawn income applied | two consecutive passes | CORE |
| `dusk` | Day ended | commit/decline resolved | CORE |
| `night` | commit accepted | endure outcome / decline | NIGHT |
| `aftermath` | Night ends | step 8 close | AFT |
| `ended` | end check / concession | — | AFT/CORE |

**Invariants.** One endeavour per cycle (RC1.0 459). No refill during Aftermath (RC1.0 876). Aftermath resolves even after a decline (RC1.0 835). The World acts first on odd cycles, Troupe first on even cycles (RC1.0 373, 392); cycle 1 is odd.

---

## 4. DAWN

**Rule CORE-020 — first Dawn override.** On entering Dawn with `cycleNumber = 1`, skip drift, refill, arrivals and recovery (RC1.0 183); run CORE-026 resets, CORE-027 fatigue/effort, CORE-028 income; enter Day with World active. Emit `DawnStarted{cycle:1, first:true}`.

**Rule CORE-021 — drift.** On Dawn with `cycleNumber > 1`: for every live Situation, move +1 position clamped to `finalPosition`; no scoring, no Cast, no arrival on this move (RC1.0 382, 1013). Emit `SituationDrifted{situationId, from, to}` per Situation (none if at final). Do **not** resolve arrivals yet (CORE-024).

**Rule CORE-022 — refill.** While liveSituations < 5 and queue not empty: `phaseStep = dawn:refill`, `activeSeat = world`; World MUST issue `ChooseDawnRefill{queueCardId}` where the card is one of the next two queue cards (or the only one) (RC1.0 383). Resolution: remove card from queue, put into play at position I (`newlyEnteredThisDawn = true`, `arrivalsResolvedUpTo = 0`, empty zone), `creationOrder = ++district.creationCounter`; emit `RefillChosen{queueCardId, situationId, creationOrder}` and `SituationEntered`. The World may pass over the same card indefinitely; the unchosen card remains at the queue head. Refill stops when 5 live or queue empty; then `phaseStep = dawn:arrivals`.

**Rule CORE-023 — creation order.** Creation order is the order Situations arrived (RC1.0 383, 2433). Starting five keep deal order (1–5). Refills append. `Introduce` appends. Departure never reuses a number (DEC-CORE-09). Creation order settles simultaneous Drives and arrival order (RC1.0 741, 1015).

**Rule CORE-024 — Dawn arrivals.** Resolve, in **creation order** (SIT-040): every printed arrival entry for every Situation that **advanced this Dawn** (drifted) or **entered this Dawn** (refilled); emit `ArrivalResolved` per created piece; a Situation that did not move (e.g. already at final position) gets none (RC1.0 384, 1013). For a refilled Situation, only its position-I entries resolve (it did not drift).
- Nested order: for each Situation in creation order, resolve its new position's entries in printed left-to-right order (SIT-041; DEC-CORE-03).
- Repeated summons: "if more than one arrival in the same step names the same Unique power, the first in creation order summons it and later arrivals naming it do nothing" (RC1.0 1015).

**Rule CORE-025 — recovery (interactive, only if `recoveryDue`).** Ownership: the procedure is **AFT-230–270**; CORE-025 only sequences it. Dawn runs recovery after refill/arrivals and before resets (RC1.0 385, 888; AFT-230). Commands (AFT-owned): `PLACE_RESERVED_PERMANENTS` (World, public; zero or more `{permanentId, situationId}`, all at once, zone capacity applies, may leave pieces in reserve) then `RECOVERY_PLAN_DESTINATIONS` (both seats, secret; each unbound Plan → live Situation or unbound; empty if none). Events: `ReservedPermanentsPlaced`, `PlanDestinationsRevealed` (PUB destinations only), `RecoveryCompleted`; a moved Plan is `mode:'placed'` and counts as prepared at its new Situation for invocation but not as "prepared there" for card bonuses (RC1.0 893). `recoveryDue = false`. See AFT-230–270 for full legality, teardown order and invariants. Commands legal only in `dawn:recovery`.

**Rule CORE-026 — Dawn resets (every Dawn).** Reset all Night-use markers (tools, powers, specialists, grogs), Drive markers (`driveFiredThisCycle=false` per power), World daily Steer marker → available; Strain, broken state and seals persist; clear all Stun (RC1.0 389). Emit `MarkersReset`, `StunCleared`.

**Rule CORE-027 — Fatigue and effort (every Dawn).** Every `fatigue = new` → `old`; raise `effort` of each in-play creature with printed effort to 2 (or 1 if `fatigue != null`) only if lower; never reduce (RC1.0 390, 708, 715). Emit `FatigueAged`, `EffortRaised` per creature.

**Rule CORE-028 — income (every Dawn).** Both gain 3 Supplies (cap 12; excess lost), draw 1 card (empty deck → nothing), receive 4 Day actions; reset `consecutivePasses = 0` (RC1.0 391, 145, 138). Emit `SuppliesGained`, `CardDrawn` (PRIV payload), `DayActionsGranted`. Then `phase = day`, `activeSeat` = World if odd cycle else Troupe, `phaseStep = day:turn`; emit `DayStarted`.

---

## 5. DAY

**Rule CORE-030 — turn loop and pass rules.** The Day is a strict alternation of single actions; no reaction windows exist during Day (RC1.0 396, 398–400).
1. Begin turn for `activeSeat`. If `activeSeat = troupe`, open the optional **Day Intel window** (CORE-031) before the action choice.
2. The seat MUST issue exactly one `PassTurn{}` or one legal action command (CORE-032…).
3. After the action (and its compulsory-event chain, NIGHT-070) check: if `PassTurn` was the second consecutive pass → `DayEnded`; else switch `activeSeat`.
4. If the acting seat has 0 Day actions, the engine only accepts `PassTurn` (forced pass); a forced pass still counts as a Day turn and still opens the Troupe Intel window.
5. Unused Day actions are lost when Day ends.

**Rule CORE-031 — Intel window (Day).** At the start of each Troupe Day turn, before the action choice, the Troupe MAY issue `SpendIntel{situationId, itemId?}` zero or more times, then MUST take its Day action or pass (that command implicitly closes the window). Intel: 1 counter at a live Situation reveals one face-down item there of the Troupe's choice (creature or prepared Plan); if nothing is face down, illegal (RC1.0 400, 810–811). Events per NIGHT-013.

**Rule CORE-032 — action legality framework.** A Day action command is accepted iff all preconditions hold. Costs are paid atomically with resolution. **No-op rule (RC1.0 2367):** an action is legal if its printed conditions are met; an action whose effect would change nothing still resolves and its costs are still paid, except where a rule states an effect is impossible (e.g. `Hire` with no room, `Reconnoitre` with no available mode → illegal). Each action below lists its specific legality.

### 5.1 Actions available to both players

| Rule | Command | Cost | Preconditions | Resolution | Events |
|---|---|---|---|---|---|
| CORE-033 | `GainSupplies{}` | 1 Day action | own turn | `supplies = min(12, supplies+2)`; excess lost | `SuppliesGained{seat, amount, capped}` |
| CORE-034 | `DrawCard{}` | 1 Day action | own turn | draw 1 (empty deck: no-op) | `CardDrawn{seat}` PUB count; card PRIV |
| CORE-035 | `PreparePlan{cardId, situationId}` | 1 Day action + printed cost | card in hand; its window is an intervention or a Reply; not a Day-only Plan; not a "cannot be prepared" card; ≤3 prepared Plans (placed + unbound) | pay cost; place card face down at live Situation with a numbered marker; `prepaid = true`, `prepaidAmount = paid` | `PlanPrepared{seat, cardId?, situationId, marker, paid}` — identity PUB only if known (RC1.0 825), else PRIV/SERVER |
| CORE-036 | `ReclaimPlan{planInstanceId}` | 1 Day action | own turn; Plan is prepared (placed **or** unbound) by that seat | return to hand; `prepaid = false` (no refund); a revealed Plan remains face up beside hand and counts as in hand | `PlanReclaimed{seat, planId}` PUB |
| CORE-037 | `PlayDayPlan{cardId, targets[]}` | 1 Day action + printed cost | card in hand; window "Day action from hand only"; targets/payment/space checked **before** payment; choices made before payment unless the card places them during resolution | resolve printed Day effect completely; card sits beside action; discard publicly | `DayPlanPlayed{seat, cardId, targets}` → card-effect events → `CardDiscarded` |
| CORE-038 | `DeployCard{cardId, target}` | 1 Day action + printed cost | card in hand; is Tool, deployable Power, or Permanent with Attach; legal target: tool → shared equipment; power → a live Situation's **empty** power slot (enters at Strain 0 unused) **or its own token copy in that slot** (Unique rule; SIT-071/SIT-072 — the card keeps the copy's Strain, broken/used/Drive markers, attachments and face); attach → legal face-up host (§ch.12) | pay once; put into play in target | `ToolDeployed` / `PowerDeployed` / `PermanentAttached` (+ `PowerCopyReplaced` when replacing a token copy) |
| CORE-039 | `HireGrog{holdingId}` | 1 Day action + holding's hire price | holding controlled by the seat is **active** (in play, not reserve); room: World → free support place in that holding's zone; Troupe → covenant waiting grogs <3 | create one grog token of the named profile; World grog → holding zone Bound; Troupe grog → covenant | `GrogCreated{seat, holdingId, tokenId, destination}` |

> `Prepare` is not a Cast and creates no Reply (RC1.0 408, 416). `Deploy` of a power onto its own token copy keeps Strain/broken/used/Drive markers/attachments/face (RC1.0 411, 1025).

### 5.2 Troupe-only actions

| Rule | Command | Cost | Preconditions | Resolution | Events |
|---|---|---|---|---|---|
| CORE-040 | `Reconnoitre{creatureId, situationId, mode, revealItemId?}` (Day mode) | 1 Day action + 1 available effort from that creature (printed effort) | own turn; named **live** Situation; `mode = intel` requires `intel[situation] < 2`; `mode = reveal` requires a face-down item there (creature or placed Plan) | spend 1 effort; if intel: +1 Intel (cap 2); if reveal: reveal chosen item | `EffortSpent`, `IntelGained` or `ItemRevealed` |
| CORE-041 | `Distil{creatureId}` | 1 Day action + 1 effort + 2 Supplies | creature has printed effort and positive Magic; own turn | gain 1 Vis up to 3 (excess lost) | `EffortSpent`, `SuppliesSpent`, `VisGained` |
| CORE-042 | `Rest{creatureId}` | 1 Day action + 1 Supply | creature has printed effort; may be fatigued or not (no-op legal) | remove any Fatigue; restore 1 effort up to 2 | `FatigueRemoved?`, `EffortRestored`, `SuppliesSpent` |
| CORE-043 | `Disperse{targetId}` | 1 Day action + 3 Supplies + 1 effort from any own creature with printed effort | target is a World specialist, World grog, or attached permanent, anywhere in play (incl. reserve); own turn | remove: token stops existing; card → owner's discard pile; face-down creature revealed as it goes | `PieceDispersed{targetId}` (+`TokenCeased`/`CardDiscarded`, `ItemRevealed?`) |

### 5.3 World-only actions

| Rule | Command | Cost | Preconditions | Resolution | Events |
|---|---|---|---|---|---|
| CORE-044 | `SteerSituation{situationId}` | 1 Day action + base 1 Supply with Cheap/Costly applied from state before movement | own turn; `steerUsedToday = false`; target live and position > I; moves back ≤1 | pay; move −1 position; creates **no arrival**; `steerUsedToday = true`, marker used; if break/movement later same Day no extra spend | `SteerUsed`, `SituationSteered{situationId, from, to}` |
| CORE-045 | `IntroduceSituation{queueCardId}` | 1 Day action + 1 Supply | own turn; queue non-empty; card one of next two | new Situation at I, new empty zone, `creationOrder = ++counter`; **resolve its position-I arrivals immediately** (SIT-040/1016); it drifts at the next Dawn; not sacrificed now | `SituationIntroduced`, `SituationEntered`, `ArrivalResolved*` |
| CORE-046 | `RelocatePiece{pieceId, destinationSituationId}` | 1 Day action + printed Relocate price | piece is power/specialist with a printed Relocate price, assigned to a live zone or reserve; destination is a different live zone with room for its type; not a Bound grog; not a visiting Troupe creature | move; keep controller, Strain/broken/used/Drive markers/attachments/face; earlier events not replayed | `PieceRelocated` |
| CORE-047 | `ContainPower{powerId}` | 1 Day action + 1 Supply | power in play with Strain (zone or reserve) | Strain −2 (min 0); below 3 → unbroken; markers not reset; does not reveal | `PowerContained{powerId, strainBefore, strainAfter, source:'dayAction'}` (CRE-owned) |
| CORE-048 | `DemobilisePower{powerId}` | 1 Day action + 1 Supply | power in play with Strain **at 0** (zone or reserve; face up or down) | remove: card → discard; token stops existing; face-down revealed as discarded; no refund | `PowerDemobilised`, (`CardDiscarded`/`TokenCeased`) |
| CORE-049 | `RecruitSpecialist{situationId, profileId, faceDown}` | 1 Day action + 2 Supplies | own turn; target live Situation whose zone holds a **World holding** and has a free support place; profile ∈ 16 | create unused specialist token at that Situation; face up/down under Hidden; never reserve | `SpecialistRecruited{situationId, tokenId, faceDown}` |
| CORE-050 | `SealRoute{situationId, stage, routeId}` | 1 Day action | own turn; target live; stage has no seal yet; route ∈ {A,B}; **the stage's other route is open at the current position** (SIT-031); ≤1 seal/stage | place seal marker; sealed route closed at every position; other route is the only open route and the tight threshold never closes it; Secured award +1/seal | `SealPlaced{situationId, stage, routeId, securedAwardDelta:1}` |

**Rule CORE-051 — Day end.** When a `PassTurn` is the second consecutive pass, `phase = dusk`, `phaseStep = dusk:discard`; unused Day actions are lost; emit `DayEnded`, then `DuskStarted`. No other command ends Day. (If one seat is forced to pass and the opponent acts, the pass streak resets.)

---

## 6. DUSK

**Rule CORE-060 — discard to 7.** Each seat with `hand.length > 7` MUST issue `SubmitDiscards{cardIds[]}` selecting exactly `hand.length − 7` cards (PRIV; selections hidden until both submitted). When both are in (or a seat needs none), emit `CardsDiscarded{seat, count}` PUB for each and move cards to public discards; card identities become public at reveal (RC1.0 449). Decks are not refilled.

**Rule CORE-061 — Dusk Intel window.** After discards, the Troupe MAY spend Intel to reveal any face-down items at any live Situations (RC1.0 450, 804–807). Window stays open until the Troupe issues `CommitEndeavour` or `DeclineEndeavour` (which closes it). Command: `SpendIntel{situationId, itemId?}` as NIGHT-013.

**Rule CORE-062 — commit or decline.** The Troupe MUST issue exactly one of:
- `CommitEndeavour{targetSituationId, party[], carried[]}`:
  - target is a **live** Situation;
  - party is 1–3 Troupe creatures, each with printed effort and `availableEffort > 0` (effort > 0 and not reserved; RC1.0 453, 2410, 2486);
  - carried is at most 2 items: each a deployed tool (unused status irrelevant at commit) or a covenant grog ("a grog from the covenant may be carried in place of a tool; the limit is two carried items", RC1.0 454); tools/grogs must be in equipment/covenant.
  - target, party and carried become **fixed for the whole endeavour**;
  - non-party Troupe creatures become `home`.
  - Illegal if no live Situation or no committed-eligible creature exists: then only `DeclineEndeavour` is legal (RC1.0 456).
- `DeclineEndeavour{}`.
After either, grant the World **3 responses** even on decline (RC1.0 457, 459) — emit `ResponsesGranted{count:3}`. On decline: skip Night, emit `NightSkipped`, enter Aftermath; the responses remain and MAY be discharged at Aftermath step 1 (RC1.0 459; AFT-*). On commit: `night.beatsRemaining = 6`, `night.stageIndex = 0`, `night.outcome = null`, emit `NightStarted`, then NIGHT-001.

---

## 7. NIGHT (endeavour)

**Rule NIGHT-001 — beat loop.** The Troupe takes one Night action per beat. There is no pass (RC1.0 471). Each action consumes exactly one beat plus listed costs. Resolution: issue one action command → resolve it fully (with the compulsory-event chain, NIGHT-070) → check endeavour end (NIGHT-004) → if not ended, `beatsRemaining −= 1` at the action's start (spent at declaration) and loop. `beatsRemaining` is decremented when the action is declared (ch.4s "Spend the beat" for Challenges; same for all actions), so the "last beat" is the action declared with `beatsRemaining = 1`.

**Rule NIGHT-002 — Night action catalogue.** Only the Troupe acts during Night; windows for the World are inside attempt/Reconnoitre/Regroup resolution.

| Rule | Command | Preconditions | Resolution | Events |
|---|---|---|---|---|
| NIGHT-003 | `Challenge{routeId, leaderId}` | no attempt in progress; `routeId` is an **open route of the current stage** at the current panel (SIT-011); `leaderId` is committed with 1 available effort | open attempt `kind=stageChallenge`, `stage = stageIndex`; run step 1 (NIGHT-011) with this payload | `BeatSpent`, `AttemptDeclared` |
| NIGHT-004 | `Reconnoitre{personId, mode, revealItemId?}` (Night mode) | person is committed **or home** with available effort; target = active Situation; `mode=intel` requires Intel<2; `reveal` requires face-down item there | Reply window opens after declaration (NIGHT-026); then pay 1 effort; record Reconnoitre event; resolve its Drives/breaks; then gain 1 Intel or reveal | `BeatSpent`, `ReplyWindowOpened`/`ReplyDeclined`, `EffortSpent`, `ReconnoitrePerformed`, `IntelGained`/`ItemRevealed` |
| NIGHT-005 | `Regroup{personId}` | `personId` committed | optional Reply window (NIGHT-026); restore 1 effort up to 2, or up to 1 while fatigued; never reduce | `BeatSpent`, `ReplyWindowOpened`/`ReplyDeclined`, `EffortRestored` |
| NIGHT-006 | `WorkAnchor{anchorTargetId, leaderId, grogPair?}` | target face-up creature at active Situation with anchor; power unbroken; leader committed with available effort; `grogPair` required iff target is a World grog (two different capabilities at 1) | open attempt `kind=anchor` using the Challenge steps with the anchor's printed requirements treated as the declared route (RC1.0 547); success only on clean match; never concedes | `BeatSpent`, `AttemptDeclared` |
| NIGHT-007 | `Withdraw{personId}` | `personId` committed; legal whenever choosing an action, including last beat; cannot be interrupted (no windows) | one committed person takes new Fatigue; endeavour ends `withdrawn`; no points, no overrun; concessions remain | `BeatSpent`, `FatigueGained`, `EndeavourEnded{outcome:withdrawn}` |

**Rule NIGHT-010 — stage order.** Challenges clear Approach → Undertaking → Securing in order (RC1.0 495). An attempt at the wrong stage is illegal.

---

## 8. CHALLENGE / ATTEMPT PROCEDURE

The attempt is an interactive sub-state-machine inside the Night action. Step numbering follows RC1.0 549–614. `NIGHT-011`…`NIGHT-019` are the steps; each ends by opening the next window or auto-resolving.

**NIGHT-011 — Step 1 Declare (single command).** Step 1 is not a separate command: the Night action command itself carries the declaration — `Challenge{routeId, leaderId}` (NIGHT-003) or `WorkAnchor{anchorTargetId, leaderId, grogPair?}` (NIGHT-006). The engine validates the full step-1 payload before spending the beat, so a rejected declaration pays nothing.
1. Preconditions: Night; no open attempt; leader is committed with 1 available effort; route is open at current panel (or anchor target legal per NIGHT-006).
2. Spend the beat (`beatsRemaining −= 1`; emit `BeatSpent`), reserve leader's 1 effort (`availableEffort` excludes it; RC1.0 568).
3. Record `attempt.declaredRoute` = `{stage, routeId}` or `{anchorId, printedRequirements}`; for grog anchors record the fixed capability pair.
4. Emit `AttemptDeclared{kind, stage, routeId|anchorId, leaderId}` PUB; open step 1b window (Troupe; explicit `FinishStep1bIntel` because the next actor is the World) unless no Intel reveal is possible (engine still opens; Troupe may finish immediately).

**NIGHT-012 — Step 1b Intel.** Troupe MAY issue `SpendIntel{situationId=active, itemId?}` zero or more times (each: spend 1 Intel counter at the active Situation; reveal one face-down item there — creature or Plan placed there; item choice fixed at spend; after **each** reveal resolve the compulsory-event chain NIGHT-070 before further Intel). Then `FinishStep1bIntel{}` closes; enter step 2. Events: `IntelSpent`, `ItemRevealed`, `RevealDrivesResolved` etc per NIGHT-070. (RC1.0 570; reveals per NIGHT-013.)

**NIGHT-013 — reveal event model (used by all reveal channels).** Revealing an item: set `face=up` for World creatures permanently; for a placed Plan keep it face down but set `identityKnownByAll=true`; emit `ItemRevealed{itemId, itemKind, identity}` PUB. Intel counters are consumed only by Intel spends; Reconnoitre/card reveals cost their own action/card window (RC1.0 815–817). Drives triggered by a Troupe reveal resolve immediately (NIGHT-070; RC1.0 2344).

**NIGHT-014 — Step 2 World intervention.** Window `activeSeat = world`. World issues `DeclineIntervention{}` **or** `DeclareIntervention{sourceKind, sourceId, choices, payment}`.
- `sourceKind ∈ {power, preparedPlan, handPlan, specialist, worldGrog, complicate}`; exactly one intervention per attempt (RC1.0 515).
- Preconditions (all checked before payment): source is legal for the declared attempt (power: local unbroken unused; prepared Plan: placed at active Situation; hand Plan: in hand and window matches; specialist: assigned local unused with printed window; World grog: local unused; Complicate: changes an existing requirement, cannot add a capability, max 3); payment affordable (`supplies`, `responses ≥1`); the intervention's effect MUST be able to change the attempt (cannot buy a no-effect modifier merely to trigger a Drive, RC1.0 528); any printed target/choice is legal **when invoked**; if it prints a forced public choice, at least one option must be legal (DEC-CORE-04 / SPEC-GAP-CORE-01).
- Costs: always 1 response; plus price from RC1.0 524 / `DATA-*`: power safe 2 Supplies or Overdrive 1 Supply +1 Strain (Overdrive legal only at Strain 0–1); specialist printed Supply; World grog 1 Supply; Complicate 2 Supplies; prepared Plan 0; hand Plan printed price with Costly 1 (once per Night; set `handPlanPlayedThisNight`).
- Resolution: pay atomically (`SuppliesSpent`, `ResponseSpent`, `StrainChanged?`); mark source used (power/specialist/grog); if Ethereal mark consumed (remove at attempt close); record Plan invocation and Cast if spell (emit `PlanInvoked`/`CastRecorded`, reveal identity PUB); resolve applicable Drives/breaks immediately (NIGHT-070); effect held pending; emit `InterventionInvoked{sourceKind, sourceId, price}` PUB (identity revealed for invoked Plans; a face-down power is revealed as chosen before payment).
- If the intervention prints a forced public choice → enter step 2b; else step 3.

**NIGHT-015 — Step 2b Forced public choice.** Command `ResolveForcedChoice{option}` by the Troupe; option must be one printed legal option for the surviving intervention (e.g. *The River Keeps Its Price*: lose 1 Supply or raise the clause; *Shelter on Their Terms*: accept/refuse). Record choice PUB; emit `ForcedChoiceResolved{interventionId, option}`. The choice stands even if the intervention is later cancelled; its effects apply only if the intervention survives to step 4 (RC1.0 577; DEC-CORE-05). Then step 3.
- If the intervention printed no forced choice, skip this step (engine transitions automatically).

**NIGHT-016 — Step 3 Troupe Reply.** Window `activeSeat = troupe`. Options: `DeclineReply{}` or `InvokeReply{planInstanceId, choices}`.
- Preconditions: one Plan only; eligible window for this attempt/action (contribution Plans: at least one offered capability matches the declared route incl. any pending modifier; clause-answer Plan: follows its printed window; cancellation: requires an intervention to cancel) (RC1.0 530–535); affordability checked; a contribution Plan reserves the external slot for the whole attempt even if cancelled (RC1.0 622–626).
- Resolution: pay+reveal together (`PlanInvoked`, `TroupeRevealRecorded` if it reveals, `CastRecorded` if spell); resolve Drives/breaks immediately; then resolve the Reply: cancellation cancels the pending intervention's effect (paid costs/records stand); contribution → external slot reserved; clause-answer → slot reserved, capability chosen at step 5. Emit `ReplyInvoked{planId, mode}` PUB and `InterventionCancelled` if cancellation.
- Then step 4 automatically.

**NIGHT-017 — Step 4 Pending effects.** Apply surviving intervention effects: requirement modifiers (pending clause changes), Stun targets already named, suppression targets already named (RC1.0 584–587). A cancelled or break-cancelled intervention applies nothing. If **Prevented**: release the leader's reserved effort, end the attempt early with outcome `prevented`; beat and invoked Plans stay spent; no allocation, no base Cast, no concession; emit `AttemptPrevented` → close (NIGHT-019). Counter-Magic waits until step 6. Otherwise read current requirements (Timing appendix) and enter step 5.

**NIGHT-018 — Step 5 Allocation and payment.** Command `AllocateSources{leaderContribution?, assistantId?, assistantContribution?, externalSource?, boost?, clauseAnswerCapability?}` by the Troupe.
- Preconditions: leader fixed; at most one assistant (party, not leader, pays 1 effort, must contribute positive capability matching a current requirement); at most one external source (carried unused tool / carried grog / the contribution Plan invoked in Reply; a clause-answer Reply reserves the slot and contributes nothing); at most one boost (`push`: a contributing unfatigued person takes new Fatigue, +1; `vis`: spend 1 Vis, +1 to a person's Magic contribution; neither creates a capability); if a Reply requires a clause choice, provide `clauseAnswerCapability` chosen from **current** requirements (freeze with allocation; cannot change later) (RC1.0 589–595, 616–634).
- Resolution: pay the whole package (effort for leader/assistant, Vis, tool use), freeze sources/contributions (including grog's applicable profile level), mark allocated Ethereal pieces consumed for cleanup (not "use" if merely carried/named), resolve commitment Drives and breaks (NIGHT-070), then: if a surviving **Negate** → end attempt with outcome `negated`; committed costs stay paid; no base Cast, no concession; emit `AttemptNegated` → close (NIGHT-019). Else step 6. Emit `SourcesAllocated{frozen}`; events for effort/vis/tool-use.
- The World's invoked Plan was revealed at step 2, so the Troupe may allocate nothing beyond the compulsory leader effort against a surviving Negate (RC1.0 599).

**NIGHT-019 — Step 6 Base Cast and Counter-Magic.** If any committed person or tool contributes Magic → record exactly one base Cast (`CastRecorded{base:true}`), even if suppressed, and resolve Drives/breaks. A spell Plan already Cast in Reply is not Cast again. A surviving Counter-Magic then suppresses every Magic contribution in the frozen package (emit `ContributionsSuppressed{reason:"counterMagic"}`; effective contribution values become 0). Then step 7. (RC1.0 601–604; SPEC-GAP-CORE-02 for external-Plan Magic.)

**NIGHT-020 — Step 7 Satisfaction and outcome.** Recompute current requirements from the current panel for the declared route (or anchor's current requirements), against frozen effective sources and any clause-answer effect.
- For a stage Challenge: if every clause met → `clear` (NIGHT-021); else the Troupe MUST choose `ConcedeOrFail{choice: "concede" | "fail"}` (NIGHT-022/023).
- For an anchor: success only on a clean match; otherwise `fail`. If the target power already broke during the attempt, finish the check against the declared anchor but do not break/move it again (NIGHT-025).
- Then close the attempt (NIGHT-026): resolve outcome → discard invoked Plans → remove consumed Ethereal pieces (order per RC1.0 2373–2379) → continue Night.

**NIGHT-021 — clear.** Stage advances (`night.stageIndex += 1`; emit `StageCleared{stage}`). If Securing was just cleared: endeavour outcome = `secured` if `night.salvaging == false`, else `salvaged` — end endeavour immediately even on last beat (RC1.0 497–499). Emit `EndeavourEnded{outcome}` then hand off to Aftermath.

**NIGHT-022 — concede.** Command `ConcedeOrFail{choice:"concede"}` at step 7: for each unmet clause record 1 point for the World immediately (`PointRecorded{reason:concession, count}`; permanent, uncapped); stage clears; `night.salvaging = true`; no extra beat (RC1.0 650–654). If the cleared stage was Securing and beat budget still >0 → Salvage; if it was a nonfinal stage and `beatsRemaining = 0` → **immediate overrun** (NIGHT-024) because stages remain, with concession points intact. Emit `ClausesConceded`, `StageCleared`.

**NIGHT-023 — fail.** Command `ConcedeOrFail{choice:"fail"}`: stage not cleared; beat spent; committed costs stay paid; may retry later if beats remain (RC1.0 656). Emit `AttemptFailed`. If `beatsRemaining = 0` after this, overrun (NIGHT-024).

**NIGHT-024 — overrun.** Triggered when the last beat has been spent and the endeavour has no `secured`/`salvaged`/`withdrawn` outcome — this includes a Prevent/Negate ending the last attempt, a failed Challenge/anchor, or a Reconnoitre/Regroup on the last beat (RC1.0 501–507). Resolution: every committed person takes new Fatigue; every carried grog is destroyed (leaves play; tokens cease; Fragile reminder); record 1 World point (uncapped); Troupe scores no points; target Situation stays on the table; emit `FatigueGained`×, `CarriedGrogDestroyed`, `PointRecorded{reason:overrun, count:1}`, `EndeavourEnded{outcome:"overrun"}`. Then Aftermath.

**NIGHT-025 — anchor-specific rulings.** A Drive may break the target power during the attempt: resolve the ordinary break immediately (Strain 3, reveal, retreat one position, obstruction ends), continue the paid attempt with the same declared anchor and leader; at step 7 use frozen sources against the anchor's current modified requirements; a clean match adds nothing to an already-broken power; a failed match does not undo the Drive break; neither result retreats again; only a break **caused by the clean anchor itself** omits the retreat (RC1.0 756–760, 613). A clean anchor on a specialist/grog removes it (token ceases / card discarded, attachments discarded) and never clears a stage; anchor attempts never concede (RC1.0 658, 1098–1103). Emit `PowerBroke`(CRE-*), `AnchorSucceeded{clean}`.

**NIGHT-026 — attempt close (always).** In order: (1) resolve the attempt's outcome including any endeavour-ending/overrun consequences; paid costs, Casts and frozen contributions remain; (2) discard invoked Plans to owners' discards (`CardDiscarded`); (3) remove consumed Ethereal pieces still in play (`EtherealPieceRemoved`; attachments follow hosts); a carried grog already destroyed by overrun is not removed twice (RC1.0 2369–2379). Emit `AttemptClosed{outcome}`. If the endeavour continues: check `beatsRemaining == 0` → overrun (NIGHT-024); else await next Night action.

**NIGHT-027 — Reconnoitre/Regroup order (non-Challenge Night actions).** Order: declare target/mode/person → open Reply window (Troupe `InvokeReply` or `DeclineReply`) → pay effort (Reconnoitre) → record the action event → resolve its Drives/breaks → resolve (gain Intel/reveal, or restore effort) (RC1.0 489, 2343). No World intervention is legal on these actions. A Reveal caused by Reconnoitre comes after the Reconnoitre event; if the chosen item is already face up because of a Drive, no further reveal occurs, no retarget, no refund (RC1.0 489). Emit `ReconnoitrePerformed`/`RegroupPerformed`.

**NIGHT-028 — intervention/Reply window matrix.** No window opens on Withdraw; Reconnoitre/Regroup get Reply only; Challenge/anchor get intervention then Reply (RC1.0 483–487). Only the World holds intervention windows; only the Troupe holds Reply windows. Each window is opened by an event (`InterventionWindowOpened`, `ReplyWindowOpened`) and closed by its command; a closed window cannot be reopened in the same attempt/action.

**NIGHT-029 — no second windows.** No intervention after the Reply; no Reply to a Reply; no later response window; no action after the attempt ends other than the next beat action (RC1.0 535).

---

## 9. ENDING TAXONOMY (normative mapping)

**NIGHT-030 — three-level mapping** (RC1.0 511):

| Attempt outcome | Cause | Endeavour consequence | Emitted |
|---|---|---|---|
| `clear` | all clauses met at step 7 | stage advances; Securing → Secured/Salvaged | `StageCleared`, `EndeavourEnded?` |
| `fail` | unmet clauses + fail chosen; anchor not clean | none by itself; last beat → overrun | `AttemptFailed` |
| `prevented` | Prevent survives step 4 | none by itself; last beat → overrun | `AttemptPrevented` |
| `negated` | Negate survives step 5 | none by itself; last beat → overrun | `AttemptNegated` |

| Endeavour outcome | Cause | Aftermath handoff |
|---|---|---|
| `secured` | clear Securing, no concession | target captured Secured (`AFT-*`) |
| `salvaged` | clear Securing, ≥1 concession | target captured Salvaged |
| `withdrawn` | Withdraw action | target: no points; due target still concludes in Aftermath |
| `overrun` | budget out with no ending | overrun point recorded; target stays, unless due → World-concluded |

**NIGHT-031 — last-beat rule.** Any attempt ending (clear is excluded — Securing clear ends the endeavour; a nonfinal clear on the last beat overruns normally because stages remain) without Secured/Salvaged/Withdraw triggers overrun; RC1.0 507 explicitly covers Prevent/Negate/failed Challenge-or-anchor/Reconnoitre/Regroup on the last beat, and RC1.0 654 covers a last-beat concession of a nonfinal stage. Clearing Securing on the last beat still ends `secured`/`salvaged` (RC1.0 497).

**NIGHT-032 — Withdraw.** Ends the endeavour immediately; one committed person takes new Fatigue; no points and no overrun point; concessions already recorded remain (RC1.0 479–481, 500). Cannot be interrupted (no windows).

---

## 10. COMPULSORY EVENTS WITHIN ACTIONS (canonical algorithm)

**NIGHT-070 — chain resolution.** Any command resolution that records an **event** MUST, before continuing to the next instruction, run `resolveCompulsoryChain(event)` (RC1.0 2341):
1. Collect all applicable compulsory Drives whose trigger reads that event and whose power is at the event's Situation, unbroken, and whose `driveFiredThisCycle` is false.
2. Order them by Situation `creationOrder` (unique per power's Situation; tie-break by power instance id — DEC-CORE-06).
3. For each in order: set `driveFiredThisCycle = true`; reveal a face-down power first; `strain += 1`; emit `DriveFired{powerId, event}`; if Strain reaches 3 → run **break resolution**.
4. **Break resolution:** `strain = 3`, power stays in slot, reveal if face down; move its Situation −1 position clamped at I (no arrival on this backward move); stop obstruction: cancel still-pending intervention effects and remove ongoing modifiers/restrictions/suppression from any unresolved attempt (suppressed contribution may count again at the final check using its frozen value); emit `PowerBroke` (CRE-071 payload carries the retreat positions; SIT emits `SituationMovedByBreak`/`PanelChanged` if the position changed); then re-run step 1 for **break-triggered** events (chained).
5. Continue until no new compulsory event; then the original command continues at its next instruction.
- Events inside the chain NEVER open intervention/Reply windows (RC1.0 2341).
- Event-specific orders (RC1.0 2342–2348): **Reconnoitre** — pay effort, record Reconnoitre event, resolve chain, then gain Intel/reveal; **Troupe reveal** — show identity, resolve chain before another Intel spend/reveal/step; a Reveal caused by Reconnoitre comes after the Reconnoitre event; **Plan invocation** — check choices/affordability, pay and reveal together as one instruction, record invocation + Cast + Troupe reveal, resolve chain before the next printed choice/effect/step; **Allocation** — pay/freeze whole package, resolve chain, then check Negate; base Cast at step 6 resolves its own chain before Counter-Magic.
- A Drive can break the power whose anchor is being attempted; ordinary break/retreat happens, the paid attempt continues (NIGHT-025).

**NIGHT-071 — simultaneous events.** Where a command emits several events, they resolve in the order the instruction text lists them; the chain for event #1 completes before event #2 is recorded (DEC-CORE-02). No event reordering by player choice.

---

## 11. INVARIANTS

1. `0 ≤ supplies ≤ 12`, `0 ≤ vis ≤ 3`, `0 ≤ intel[situation] ≤ 2`, `0 ≤ effort ≤ 2`, `0 ≤ strain ≤ 3`, `responses ≥ 0`, `dayActions ≥ 0`; all resources are integers and never negative (RC1.0 138).
2. At most one attempt open at a time; at most one intervention and one Reply per attempt; at most one Challenge/anchor action per beat.
3. The declared route/anchor, target, party and carried items never change during an endeavour/attempt after declaration; sources freeze after step 5 (RC1.0 547, 610).
4. Points are `recorded` immediately and `awarded` only at Aftermath step 7; recorded points are never erased by later play (RC1.0 197, 651).
5. Every beat is spent exactly once; `beatsRemaining` never increases during an endeavour.
6. Either the endeavour ends exactly once (`secured|salvaged|withdrawn|overrun`) or the engine remains in Night with ≥1 beat remaining; overrun fires at the first moment budget is 0 with no ending.
7. No Day action may be interrupted; no intervention/Reply window exists during Day or Aftermath (RC1.0 396, 835).
8. The World's 3 responses are granted once per Night at Dusk and are never refunded or re-granted; the hand-Plan once-per-Night limit and daily Steer limit reset only at Dawn (steer) or Night start (hand Plan).
9. Compulsory-event chains complete before the next instruction; they never open windows and never grant extra actions (RC1.0 2341).
10. Private information (hands, deck order, hidden identities) is never included in the opponent's event stream (RC1.0 827).

---

## 12. FAILURE MODES

| Situation | Behaviour |
|---|---|
| Command from the wrong seat / wrong phase | **Rejected** (`CommandRejected`), no state change. |
| Unknown/invalid target (not live, wrong type, not controlled, etc.) | **Rejected**; costs not paid. |
| Unaffordable action (Supplies/effort/Vis/response/Day action/day-action cost) | **Rejected**; no partial payment. |
| `Hire` with no room; `Recruit` without the required World holding; `Disperse` on a non-removable type; `Seal` with other route closed or stage already sealed; `Relocate` into a full zone; `Prepare` when 3 prepared Plans already | **Rejected** (explicit prohibited). |
| `Reconnoitre` with no available mode (Intel at 2 and no face-down item) | **Rejected** (RC1.0 2367). |
| Action with printed conditions met but no state change (e.g. `GainSupplies` at 12, `Rest` on an unfatigued creature at full effort, `DrawCard` from an empty deck) | **Legal no-op**; costs paid; events emitted with `changed:false` or normal payload (RC1.0 2367, 138, 145). |
| Attempt step command out of order / wrong actor | **Rejected** by window validation. |
| Intervention with no legal effect, or a forced-choice intervention with no legal option | **Rejected** at step 2 (RC1.0 528; DEC-CORE-04). |
| Reply Plan whose window does not match | **Rejected**. |
| Allocation violating caps (2 people, 1 assistant, 1 external, 1 boost, capability counts, no double lead+assist) | **Rejected**. |

---

## 13. DECISIONS (implementation defaults for manual silences)

- **DEC-CORE-01 — RNG and shuffles.** All shuffles and draws use a seeded PRNG (PCG/xoshiro) from `match.seed` with domain-separated streams (`setup.minorPool`, `setup.remainingPool`, `troupe.deck`, `world.deck`, later randoms). Shuffle = Fisher–Yates. The seed is recorded in `MatchCreated` (SERVER). Justification: engine determinism/replay. *Superseded in part by DEC-STACK-10 (`decisions.md`): the engine uses sfc32 with two derived streams — the raw seed for both setup pools (minor deal, then remaining pool, one stream) and `${seed}:decks` for both decks (Troupe shuffled first, then World, one stream); no `MatchCreated` event — the seed is in `state.meta.seed` and `GameStarted` is server-only. Fisher–Yates and seed recording are as specified.*
- **DEC-CORE-02 — Event/instruction order.** Where one instruction emits multiple events, resolve them in the printed order of the instruction; run the compulsory chain for each event before recording the next. Manual has "no general stack of effects" (RC1.0 1080) so no reordering.
- **DEC-CORE-03 — Within-position arrival order.** Multiple arrival entries printed at one position resolve left-to-right; across Situations, creation order (RC1.0 1015).
- **DEC-CORE-04 — Forced-choice legality.** A forced public choice is validated at step 2b after the intervention's Drives/breaks; if no printed option is legal, the choice is recorded as `skipped` and the intervention has no forced-choice effect (costs remain paid). (SPEC-GAP-CORE-01.)
- **DEC-CORE-05 — Forced choice persists.** A step-2b choice is public and fixed even if the intervention is later cancelled; its effects apply only if the intervention survives to step 4.
- **DEC-CORE-06 — Simultaneous Drives tie-break.** Only creation order is required (RC1.0 741/2341); tie-break identical creationOrder by power instance id for determinism.
- **DEC-CORE-07 — Intel windows are opt-in.** The engine opens windows but a player may pass at once; the Troupe Day-turn window is implicitly closed by its action/pass command; step 1b has an explicit `FinishStep1bIntel`; Dusk window is closed by commit/decline.
- **DEC-CORE-08 — Dusk discard privacy.** Selections are private until both are submitted, then revealed together; identities become public at that moment (RC1.0 449).
- **DEC-CORE-09 — Creation order monotonic.** `creationCounter` never resets or reuses values; departed Situations leave gaps.
- **DEC-CORE-10 — Reveals.** An `ItemRevealed` from Intel/Reconnoitre sets World creature `face=up` permanently; a revealed placed Plan stays face down with `identityKnownByAll=true` (RC1.0 821).
- **DEC-CORE-11 — Empty deck draws.** Drawing from an empty deck produces `CardDrawn{count:0, emptyDeck:true}` no-op (RC1.0 145).
- **DEC-CORE-12 — Forced passes.** If `dayActions[seat] == 0`, only `PassTurn` is legal; the engine emits `TurnPassed{forced:true}`; two consecutive passes (forced or not) end Day (RC1.0 398–399).
- **DEC-CORE-13 — No timeout rules.** Disconnect/timeouts are protocol/client concerns; the engine has no implicit pass (Lead: `protocol.md`).
- **DEC-CORE-14 — Concession boundary.** `ConcedeMatch` accepted only between resolutions (at a window/decision boundary) to preserve determinism; ends immediately, opponent wins (RC1.0 212).
- **DEC-CORE-15 — Aftermath handoff.** On `EndeavourEnded` (or `NightSkipped`) the engine enters `aftermath`; `AFT-*` owns steps 1–8 and emits `PointsAwarded`, `GameEnded`; core-loop resumes at `CycleStarted` (Dawn) or stops.
- **DEC-CORE-16 — Duplicate Day actions in one command.** One command = one Day action; batch submission is not allowed.
- **DEC-CORE-17 — Payment order.** Apply largest Cheap and largest Costly once, floor 0, then pay once (RC1.0 1082); payments are atomic with the command.

---

## 14. SPEC-GAPS (flag to Lead; do not invent rules elsewhere)

- **SPEC-GAP-CORE-01 — Forced public choice with zero legal options.** RC1.0 step 2b requires the Troupe to resolve a forced choice but does not say what happens if a Drive/break at step 2 changes the board so no printed option is legal. Default in DEC-CORE-04. Recommend adding one sentence to ch.5 step 2b.
- **SPEC-GAP-CORE-02 — Base Cast source list.** Step 6 records one base Cast if a "committed person or tool" contributes Magic; it does not classify Magic contributed by the external source when that source is a **contribution Plan**. Base pool has no non-spell Plan that contributes Magic (spell Plans Cast at invocation), so this is latent. Default: no base Cast from a Plan contribution; spell Plan Cast recorded at invocation (RC1.0 601–603). Check against `rules/card-catalogue.md`.
- **SPEC-GAP-CORE-03 — Dawn refill while the queue empties mid-refill.** Text covers "until five live or the queue is empty" (RC1.0 383); spec treats a short queue as a normal stop with the remaining shortfall unfilled. No action needed; recorded for completeness.
- **SPEC-GAP-CORE-04 — "Ending hierarchy" has no machine-readable enumeration of attempt outcomes.** RC1.0 511 is prose; this spec canonicalises `clear|fail|prevented|negated` and `secured|salvaged|withdrawn|overrun`. No rule change, but `protocol.md` should adopt these tokens.
- **SPEC-GAP-CORE-05 — World Plan revealed "at step 2".** The reveal is stated at step 5 in the step list ("The World's invoked Plan is revealed at step 2", RC1.0 599) and in ch.9 for invoked Plans. Engine emits `ItemRevealed` when the Plan is invoked at step 2; whether the reveal is part of "pay and reveal together" (appendix) is consistent, but the step list should mention it. No behavioural ambiguity.
- **SPEC-GAP-CORE-06 — `Introduce` drift timing.** RC1.0 432 says the introduced Situation "drifts at the next Dawn"; combined with SIT-040 its position-I arrivals resolve immediately on entry (ch.11 order rule). Two rules interact; spec resolves explicitly in CORE-045/SIT-040. No defect, but worth one clarifying sentence in ch.3.

---

## 16. COMMAND INDEX (42 commands)

| Window / phase | Commands |
|---|---|
| Session (any time) | `ConcedeMatch` |
| Setup | `CreateMatch`, `PlaceOpeningSpecialist`, `FinishOpeningPlacement` |
| Dawn | `ChooseDawnRefill`; recovery commands (AFT-owned): `PLACE_RESERVED_PERMANENTS`, `RECOVERY_PLAN_DESTINATIONS` |
| Day (both seats) | `PassTurn`, `GainSupplies`, `DrawCard`, `PreparePlan`, `ReclaimPlan`, `PlayDayPlan`, `DeployCard`, `HireGrog` |
| Day (Troupe) | `Reconnoitre` (Day mode), `Distil`, `Rest`, `Disperse` |
| Day (World) | `SteerSituation`, `IntroduceSituation`, `RelocatePiece`, `ContainPower`, `DemobilisePower`, `RecruitSpecialist`, `SealRoute` |
| Day/Dusk/step 1b Intel | `SpendIntel` |
| Dusk | `SubmitDiscards`, `CommitEndeavour`, `DeclineEndeavour` |
| Night — actions | `Challenge`, `Reconnoitre` (Night mode), `Regroup`, `WorkAnchor`, `Withdraw` |
| Attempt — step 1b | `FinishStep1bIntel` |
| Attempt — step 2 | `DeclareIntervention`, `DeclineIntervention` |
| Attempt — step 2b | `ResolveForcedChoice` |
| Attempt — step 3 | `InvokeReply`, `DeclineReply` |
| Attempt — step 5 | `AllocateSources` |
| Attempt — step 7 | `ConcedeOrFail` |

**Command envelope (protocol.md):** `{commandId, matchId, seat, expectedStateVersion?, type, payload}`. The engine rejects stale-version or out-of-window commands atomically.

## 17. EVENT INDEX

Core-owned events (emitted by this spec; payload/visibility as in the rules above): `MatchCreated`, `DistrictDealt`, `SeedPowerPlaced`, `SpecialistPlaced`, `ResourcesInitialized`, `HandDrawn`, `CardDrawn`, `GameStarted`, `DawnStarted`, `SituationDrifted`, `RefillChosen`, `SituationEntered`, `ReservedPermanentsPlaced`, `PlanDestinationsRevealed`, `MarkersReset`, `StunCleared`, `FatigueAged`, `EffortRaised`, `SuppliesGained`, `SuppliesSpent`, `ResponseSpent`, `DayActionsGranted`, `DayStarted`, `TurnPassed`, `DayEnded`, `DuskStarted`, `CardsDiscarded`, `IntelSpent`, `IntelGained`, `ItemRevealed`, `PlanPrepared`, `PlanReclaimed`, `DayPlanPlayed`, `ToolDeployed`, `PowerDeployed`, `PermanentAttached`, `PowerCopyReplaced`, `GrogCreated`, `EffortSpent`, `EffortRestored`, `EffortReleased`, `VisGained`, `FatigueRemoved`, `FatigueGained`, `PieceDispersed`, `SituationSteered`, `SteerUsed`, `SituationIntroduced`, `PieceRelocated`, `StrainChanged`, `PowerDemobilised`, `SpecialistRecruited`, `SealPlaced`, `ResponsesGranted`, `EndeavourDeclared`, `EndeavourDeclined`, `NightSkipped`, `NightStarted`, `BeatSpent`, `AttemptDeclared`, `InterventionWindowOpened`, `InterventionInvoked`, `InterventionDeclined`, `InterventionCancelled`, `ForcedChoiceResolved`, `ReplyWindowOpened`, `ReplyInvoked`, `ReplyDeclined`, `SourcesAllocated`, `AttemptPrevented`, `AttemptNegated`, `AttemptFailed`, `StageCleared`, `ClausesConceded`, `PointRecorded`, `EndeavourEnded`, `AttemptClosed`, `CastRecorded`, `ContributionsSuppressed`, `CarriedGrogDestroyed`, `EtherealPieceRemoved`, `MatchConceded`, `GameEnded`, `CommandRejected`.


**Canonical owner names (merge rule).** CRE-* owns power/creature events: `PowerDeployed`, `PowerCopyReplaced`, `PowerRelocated`, `PowerSummoned`, `PowerRevealed`, `PowerContained`, `PowerDemobilised`, `PowerBroke`, `StrainChanged`, `DriveFired`, `UsedMarkerSet`, `EtherealPieceConsumed`, `InterventionInvoked`, `InterventionCancelled`, `InterventionApplied`, `AnchorDeclared`, `AnchorSucceeded`, `CreatureRemoved`, `StunApplied`, `SpecialistRecruited`. AFT-* owns `PointRecorded`, `HoldRecorded`, `HoldPaid`, `ContainmentDischarged`, `CaptureRecorded`, `DeparturesResolved`, `SituationsSacrificed`, `SituationIncomeCapped`, `PointsAwarded`, `GameEnded`, `MatchConceded`, `ReservedPermanentsPlaced`, `PlanDestinationsRevealed`, `RecoveryCompleted`. HOLD-* owns `GrogCreated`, `HoldingGained`, `HoldingDestroyed`. Where a name below is owned by another spec, the sibling spec's payload is normative; core-loop only fixes where/when it is emitted.
Borrowed interface events (owned by other specs, emitted/consumed at the boundary): `UsedMarkerSet`, `StrainChanged`, `StunApplied`, `ArrivalResolved`, `ArrivalSuppressed`, `PowerSummoned`, `SituationMovedByBreak`, `SituationMovedByEffect`, `PanelChanged`, `RouteStateChanged`, `SituationBecameDue`, `SituationNoLongerDue`, `SituationDeparted`, `PlanUnbound`, `PermanentMovedToReserve`, `TokenCeased`, `CardDiscarded`, `RecoveryDue`, `DriveFired`, `PowerBroke`, `HoldRecorded`, `HoldPaid`, `PointsAwarded` (AFT/CRE/SIT/HOLD).

## 18. CORE-LOOP TRACEABILITY

| Spec rule(s) | RC1.0 source |
|---|---|
| CORE-001, CORE-002 | Setup 157–183; Components 102–120 |
| CORE-003 | ch.1 210–212 |
| CORE-010 | ch.3 370–376 |
| CORE-020–028 | ch.3 Dawn 378–392; ch.11 arrivals 1012–1015; ch.10 recovery 888–894 |
| CORE-030–032 | ch.3 Day 394–400 |
| CORE-033–050 | ch.3 Day 402–445; ch.2 Seals 244–254; ch.11 Hire 935–958 |
| CORE-051 | ch.3 398–399 |
| CORE-060–062 | ch.3 Dusk 447–459; ch.9 Intel 802–817 |
| NIGHT-001–010 | ch.4 463–509 |
| NIGHT-011–029 | ch.5 543–664; appendix 2339–2367; ch.7 737–760 |
| NIGHT-030–032 | ch.4 493–511 |
| NIGHT-070–071 | appendix 2339–2348; ch.7 737–745 |
| Stun/disable vocabulary | ch.5 686–702 |
| Intervention prices | ch.4 513–524 |

**Cross-file interface index.** SIT-*: district state, track/panel/route model, seals, zones, arrivals, movement, Due, data contract. CRE-*: creatures, powers (Strain/Drives/intervention/anchor/break), specialists, grogs, Stun, Ethereal; this spec calls their events `DriveFired`, `PowerBroke` and their effect predicates for intervention legality. AFT-*: Aftermath steps 1–8, scoring/cap/Hold, departures/recovery triggers, end check. DATA-*: card/Situation datasets, profile tables, price fields. REF catalogue: per-card windows/effects (`canApply` predicates).
