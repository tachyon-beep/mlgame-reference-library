# Aftermath, departures & scoring — normative implementation spec (RC1.0)

**Status:** v0.1 · **owner:** PROC (WS3) · **implements:** RC1.0 `manual.md` ch.1 (§Scoring), ch.10 (§Aftermath, §Departures and recovery), ch.2 (§Due, §Zones and the reserve), ch.4 (§Stages and how the endeavour ends, §Dusk decline), ch.5 (§Concede or fail), ch.6 (§Fatigue), ch.11 (§Rewards, §Leaving play), and the timing appendix (§Ethereal at attempt close, §Attachments when pieces leave). All line refs are to the frozen RC1.0 `manual.md` (Manual 2 Part One/back matter are identical).
**Companion docs:** types from `systems/domain-model.md`; command/event names from `systems/protocol.md`; Night/Challenge from `systems/rules/core-loop.md` (CORE); Situation state from `systems/rules/situations.md` (CORE); creatures/holdings cleanup from `systems/rules/creatures-powers.md` (CREAT) and `systems/rules/holdings-intel-tags.md` (CREAT).
**Normative language:** MUST / MUST NOT / MAY per RFC 2119. **Nothing here changes the rules.** Where RC1.0 is silent, a line marked `DECISION` gives the engine default. Contradictions/ambiguities are `SPEC-GAP` rows.
**Test vectors:** `systems/testing/vectors/aftermath.md` (`AFT-VEC-*`, `SCORE-VEC-*`).

---

## 0. Scope and vocabulary

The Aftermath is the cycle-closing **8-step pipeline** (`manual.md:831–878`). It MUST run every cycle, including after a Dusk decline (`manual.md:835`; decline grants the World its three responses and they are spendable at step 1, `manual.md:459`). Neither player has an intervention or Reply window during Aftermath (`manual.md:835`). Captures use the state at the moment of resolution (`manual.md:835`).

Canonical terms used here (RC1.0 lexicon; `manual.md:2398–2543`):
- **Recorded point** — a point recorded but not yet awarded (`manual.md:197, 2499`); all are awarded together at step 7. Visibility: public (`manual.md:825`).
- **Situation income** — conclusions + Holds only; capped at 4 per Aftermath (`manual.md:208, 2519`).
- **Discharge** — the Aftermath form of containment: one unused response + 1 Supply → −1 Strain (`manual.md:765, 837, 2429`).
- **Placed at a Situation / unbound** — the two prepared-Plan states; **Bound** is the lifetime keyword only (`manual.md:2414, 2493`; `domain-model.md` §5.4).
- **Depart** — a Situation leaves to the resolved pile with exactly one reason: Secured, Salvaged, World-concluded, Sacrificed (`manual.md:884`).
- **Recovery due** — a one-shot flag set by *any* departure and consumed at the next Dawn after refill (`manual.md:888`).
- **End check** — after the step-7 award: game ends if either score ≥10 or this is the tenth cycle's Aftermath (`manual.md:210, 2549`).

State shapes referenced (see `domain-model.md`): `GameState.pending.aftermath`, `AftermathState`, `Ledger`, `RecordedPoint`, `SituationState`, `ZoneState`, `PlayerState.recordedPoints`, `PlayerState.score`, `resolvedPile`, `recovery`.

---

## 1. Phase contract and controller

### AFT-001 — Entry contract (MUST)
The Aftermath phase is entered exactly once per cycle when the Night phase resolves, or directly from Dusk when the Troupe declined (`manual.md:374, 459`). On entry the engine MUST:
1. Emit `AftermathStarted {cycle, afterDecline, target: SituationInstanceId|null, nightOutcome: 'secured'|'salvaged'|'withdrawn'|'overrun'|'declined'|null}`. Phase transition to `aftermath` is applied and `PhaseChanged` is emitted by the phase controller (CORE-010); AFT owns the phase object shape only.
2. Initialise `pending.aftermath = {step:1, captured:[], departures:[], pendingRewards:[], holdProvisional:[], sacrificed:[], offeredIncome:[], selectedIncome:[], rewardZoneChoices:[], securedRewardDiscard:null}`.
3. Run the controller **until the next decision boundary** (AFT-003) or completion.
`target`/`nightOutcome` come from the Night phase (`manual.md:493–505, 511`); `nightOutcome='declined'` when Dusk declined.
RC1.0 refs: `manual.md:831–835`, `manual.md:373–376`.

### AFT-002 — Step pointer and ordering (MUST NOT reorder)
`AftermathState.step ∈ {1..8}` is a strict pointer. Steps MUST resolve in numerical order; a step MUST complete before the next begins. Each step completion emits `AftermathStepCompleted {step}`. The sequence is:
1 Containment → 2 Capture → 3 Departures & awards (+ rewards) → 4 Hold (+ step-4 panel effects) → 5 Situation-income cap → 6 Capacity/sacrifice → 7 Award & end check → 8 Close the cycle.
RC1.0 refs: `manual.md:837–876`; cycle summary `manual.md:376`; Quick Reference restatement `manual.md:2583`.

### AFT-003 — Decision boundaries and run-until-decision (MUST)
Only four steps can contain player decisions:
| Step | Decision owner | Decision | Command |
|---|---|---|---|
| 1 | World | discharge an unused response (repeatable) or end step 1 | `AFTERMATH_CHOICE {step:1, kind:'discharge'\|'endStep1'}` |
| 3 | Troupe (reward discard), then World (reward placement) | (a) discard a holding to receive a Secured reward at a full covenant; (b) World reward-holding placements (order + zone). Mechanics owned by HOLD-035/080/081/084. | `AFTERMATH_CHOICE {step:3, choice:{rewardZoneChoices:[...], discardHoldingId?}}` (HOLD command surface; see AFT-120) |
| 4 | either (only if a printed step-4 panel effect requires a choice) | panel-effect choice | `AFTERMATH_CHOICE {step:4, kind:'panelChoice', effectId, choice}` |
| 5 | World | select whole Situation-income awards to pay | `AFTERMATH_CHOICE {step:5, kind:'cap', pointIds:string[]}` |
| 6 | World | select exactly the excess Situations to sacrifice | `AFTERMATH_CHOICE {step:6, kind:'sacrifice', situationIds:string[]}` |
All other steps resolve automatically. The controller MUST auto-advance through steps that need no decision, in a single `reduce` call, and stop at the first step/decision that needs one (setting `pending.aftermath.step` and `priority = {seat, reason}`). After each accepted `AFTERMATH_CHOICE`, re-run from the current step. When step 8 completes, the phase becomes Dawn of the next cycle or ended (AFT-170, SCORE-060).
`DECISION DEC-AFT-01`: where a single step needs two decisions (step 3: Troupe reward discard, then World reward placements), resolve in that order; each uses one command. Priority reasons: `aftermathDischarge`, `aftermathSecuredReward`, `aftermathRewardPlacement`, `aftermathPanelChoice`, `aftermathCap`, `aftermathSacrifice` (added to `PriorityReason`; see SPEC-GAP-06).
`DECISION DEC-AFT-02`: timer default (protocol §6) is always the **non-inventive** legal default: `endStep1`, no covenant discard (reward lost), reward placements = set-aside order into the first eligible live zone else reserve, panelChoice = card-printed default (if none, auto), cap = deterministic maximiser (AFT-140), sacrifice = first `excess` in creation order. A default MUST NOT choose on hidden information; all these choices are public.

### AFT-004 — Commands (MUST match protocol)
`AFTERMATH_CHOICE {step, choice}` is the only in-phase command (`systems/protocol.md` §2.2). Preconditions: phase is `aftermath`, `step` equals `state.pending.aftermath.step`, actor is the decision owner (AFT-003), choice validates against AFT-010/110/120/130/140/150. Illegal command → no state mutation; error `ILLEGAL_COMMAND` / `STEP_MISMATCH` with `rule` = the rule ID. Responses (step 1), cap selection and sacrifice are public.
`DECISION DEC-AFT-03`: repeated step-1 discharges are separate commands (one response each) so each emits its own reversible audit event; `endStep1` is always available while step=1.

### AFT-005 — Event contract for the pipeline
These events are emitted by this spec (past tense, immutable, payloads public unless stated):
| Event | Emitted at | Payload (normative shape) |
|---|---|---|
| `AftermathStarted` | entry | `{cycle, afterDecline:boolean, target:SituationInstanceId|null, nightOutcome}` |
| `AftermathStepCompleted` | each step end | `{step, cycle}` |
| `ContainmentDischarged` | step 1 | `{powerId, strainBefore, strainAfter, responsesSpent:1, suppliesSpent:1}` |
| `CaptureRecorded` | step 2 | `{targetOutcome:'secured'\|'salvaged'\|'overrun'\|null, worldConcluded:SituationInstanceId[]}` |
| `PointRecorded` | any recording moment | `{pointId, seat, source, amount, context:{cycle, step?, situationId?, cardId?}}` — canonical ledger event owned by CORE/AFT (core-loop cross-file index): CORE emits it for Night-recorded points (concessions/overruns/card points) via its `PointRecorded{reason}` form; AFT emits it for Aftermath-recorded points. Every `RecordedPoint` MUST produce exactly one. Protocol §3 family list must be extended (SPEC-GAP-16). |
| `DeparturesResolved` | step 3/6 | `{departures:[{situationId, definitionId, reason, creationOrder}], recoveryDue:true, plansUnbound:SituationInstanceId[], zoneTeardown:[...]}` |
| `RewardHoldingGained` | step 3 rewards | HOLD-owned (HOLD-084): `{definitionId, controller, destination:'zone'\|'reserve'\|'covenant'}`; `HoldingGained`/`HoldingDiscarded` (HOLD) for the token creation/discard side-effects. AFT owns the *when* (step 3), HOLD owns the *payload/resolution*. |
| `HoldRecorded` | step 4 | `{pointId, situationId, provisional:true}` (recorded income; not yet paid) |
| `HoldPaid` | step 5 | `{pointId, situationId, marker:'paid'}` |
| `SituationIncomeCapped` | step 5 | `{offered:pointId[], selected:pointId[], offeredTotal, paidTotal, cap:4}` |
| `SituationsSacrificed` | step 6 | `{situationIds:SituationInstanceId[], departures:[...], recoveryDue:true}` |
| `PointsAwarded` | step 7 | `{cycle, troupe:{securedAward, seals, situationIncome, concessions, overrun, card, delta, score}, world:{...same}, clearedPointIds:pointId[]}` |
| `OldFatigueRemoved` | step 8 | `{removedOld:CreatureId[], keptNew:CreatureId[]}` — AFT-owned; distinct from the Dawn `FatigueAged` event (CORE-027), which ages new→old |
| `CycleClosed` | step 8 | `{cycle, nextCycle}`; the phase controller then emits `PhaseChanged`/`DawnStarted` for the new Dawn (CORE-010/CORE-020) |
| `GameEnded` | step 7 | `{result:{winner:'troupe'\|'world'\|'draw', troupeScore, worldScore, reason:'score'\|'cycles'\|'concession'}, cycle}` |
Night/phase events consumed here are owned by the Night/core-loop spec: `EndeavourEnded{outcome}` (secured/salvaged/withdrawn/overrun), `EndeavourDeclined`, `NightSkipped`, `PointRecorded{reason:concession|overrun}`, `ClausesConceded`, `PhaseChanged` (CORE-010; NIGHT-024/026). This spec consumes their outcome, not their payloads.
`DECISION DEC-AFT-04`: `PointRecorded` is the single canonical ledger event (public; recorded points are public, `manual.md:825`). CORE already specifies it (core-loop cross-file index: AFT-owned; NIGHT-024 emits `PointRecorded{reason:overrun}`), so this is **not** a new event — `protocol.md` §3 family lists must be reconciled to it (SPEC-GAP-16: protocol currently names `ClauseConceded`, `AttemptOverrun`, `SituationIncomeCapped` etc. but omits the generic `PointRecorded`/`OldFatigueRemoved`/`RecoveryCompleted` rows).

**Event delegation (sibling ownership):** where a step produces a sibling-owned fact, emit the sibling's event and let its payload be normative: step 1 – CRE `StrainChanged`; step 3 – HOLD `RewardHoldingGained`/`HoldingGained`/`HoldingDiscarded`/`HoldingDestroyed`, SIT `PermanentMovedToReserve`/`TokenCeased`/`CardDiscarded`/`PlanUnbound` (SIT-052); step 4 – CORE `SuppliesGained` for Funding, CRE `FundingMarkerUsed`; step 6 – SIT-052 teardown events; step 7 – CORE/AFT `GameEnded` (shared per CORE index); step 8 – CORE `DawnStarted` after close. This spec emits only the AFT-owned state/event spine listed in AFT-005.

### AFT-006 — Pipeline invariants (MUST hold before/after every step)
1. `state.phase.kind === 'aftermath'` while `pending.aftermath != null`; exactly one step pointer.
2. Ledger conservation: every `RecordedPoint` is either `awarded` (step 7) or removed (unpaid situation income at step 5; no other deletion). Concession/overrun/card points MUST NOT be removed.
3. Situation income selected at step 5 MUST be a subset of the points recorded at steps 3–4, each whole, with total ≤4 and maximal (AFT-140).
4. A paid Hold (`SituationState.holdMarker='paid'`) is never refunded and never re-recorded (`manual.md:854, 2468`).
5. Each Situation departs at most once per cycle and only in steps 3 or 6; a departed Situation is never captured/concluded/sacrificed again.
6. Every departure sets `recoveryDue = true`; recoveryDue clears only in Dawn recovery (AFT-230..260).
7. No refill and no Situation movement happens during Aftermath (`manual.md:876`; movement is Dawn-only, `manual.md:310–334`).
8. No intervention/Reply windows, no Casts, no Drives during Aftermath (`manual.md:835`).
9. `pending.aftermath` is empty (or archived in the event log) once step 8 completes or the game ends.
10. Hidden values (deck order, hands, face-down identities, unknown Plan identities) MUST NOT appear in any Aftermath event/command/error payload (`systems/protocol.md` §5).

---

## 2. Step algorithms

### AFT-010 — Step 1: Containment / discharge
**Actor:** World (MAY). **Preconditions per discharge:** `players.world.resources.responses ≥ 1`, `supplies ≥ 1`, target `powerId` is a power with `strain > 0` that is in play (in a zone or reserve).
**Resolution (per `AFTERMATH_CHOICE {step:1, kind:'discharge', powerId}`):**
1. Spend 1 response and 1 Supply (resources must never go below 0; `manual.md:138`).
2. Reduce that power's `strain` by 1 (minimum 0). If it drops below 3, `broken=false`; markers are NOT reset (`manual.md:766`).
3. Emit `ContainmentDischarged`.
4. Remain at step 1 (repeatable).
**End of step (`kind:'endStep1'` or no legal discharge target/affordance left):** set `players.world.resources.responses = 0` ("any remaining responses are lost", `manual.md:837`); emit `AftermathStepCompleted {step:1}`.
`DECISION DEC-AFT-05`: the rules say "one power's Strain" without a location limit, while Day Contain explicitly includes reserve (`manual.md:434, 764`). Default: reserve powers ARE eligible in step 1 (no rule excludes them; consistent with Day contain). A power with `strain=0` is not a legal target because the discharge would change nothing.
RC1.0 refs: `manual.md:765, 837, 2429`; Day contrast `manual.md:434`.
Vectors: `AFT-VEC-001..004`.

### AFT-110 — Step 2: Capture outcomes (no points yet)
**Actor:** engine. Produce a frozen `captured` list from the state at entry to step 2 (`manual.md:842`):
1. **Target capture**: if `pending.aftermath.target != null`, set `targetOutcome` from Night: `secured` if the endeavour was Secured; `salvaged` if Salvaged; `overrun` if it overran. A withdrawn target yields no target outcome (it is handled by rule 2 if due).
2. **World-concluded set**: every live Situation whose `position === definition.finalPosition`, EXCEPT the target when `targetOutcome ∈ {secured, salvaged}`. This includes a due target that overran or was withdrawn (`manual.md:841, 848`) and — when the Troupe declined — every final-position Situation (`manual.md:841`).
3. Freeze `captured` before any removal: `CaptureRecorded {targetOutcome, worldConcluded[]}`. The world-concluded array MUST be sorted by `creationOrder` ascending (DECISION DEC-AFT-06; manual silent, creation order is the canonical Situation ordering).
4. Do **not** record points in this step; they are recorded in step 3 so the cap sees them together (`manual.md:842, 847`).
Invariants: a Secured/Salvaged target is NOT also World-concluded; an overrun/withdrawn target that is due IS World-concluded (AFT-CROSS: `manual.md:848`); a non-final overrun target is captured as overrun only and stays on the table (AFT-120).
RC1.0 refs: `manual.md:839–842, 848, 332`.
Vectors: `AFT-VEC-005, 006, AFT-VEC-010` (decline).

### AFT-120 — Step 3: Departures, awards, and reward holdings
**Actor:** engine + Troupe/World decisions for rewards. **Order is normative.**

**3a. Secured target** (`targetOutcome='secured'`):
1. Record Troupe points: one `RecordedPoint{source:'securedAward', amount=definition.securedAward}` and one `RecordedPoint{source:'seals', amount=situation.seals.length}` (domain model separates the two sources; the sum is the "printed award plus 1 per seal", `manual.md:845, 208`). Emit `PointRecorded` for each.
2. Discard attached permanents on the Situation and on every creature assigned there *before* survivors move to reserve (attachment cleanup algorithm, reference-apparatus `SETUP-TIM-500`; `manual.md:845, 2385`). Attachments on the visiting Troupe party are not included.
3. Depart the target with reason `secured`. **Secure-specific destruction:** every World holding in its zone is destroyed, overriding the ordinary "permanent holdings → reserve" rule (`manual.md:845, 950, 885`).
4. Troupe gains any printed Secured reward (step 3e).

**3b. Salvaged target** (`targetOutcome='salvaged'`):
- No points and no Situation income; conceded points were already recorded when conceded (`manual.md:846, 651`). Depart with reason `salvaged`. Salvage does not destroy holdings/attachments (ordinary departure rules; `manual.md:662`). No outcome reward.

**3c. Each World-concluded Situation** (in `worldConcluded` order):
1. Record World `RecordedPoint{source:'worldConclusion', amount=max(0, definition.worldAward − (situation.holdMarker==='paid' ? 1 : 0))}`; emit `PointRecorded`. This is Situation income (capped, AFT-140; `manual.md:847, 202`).
2. Set aside `definition.worldConcludedReward` (if any) in `pendingRewards`, to be placed after all step-3 departures (AFT-120 3f; `manual.md:847, 1037`).
3. Apply any printed World-conclusion effect (none exist in the base Situation data as a separate field — RC1.0 removed it; rewards are the only outcome payload: SPEC-GAP-07).
4. Depart with reason `worldConcluded`.

**3d. Overrun target** (target overran and is NOT World-concluded): stays on the table; no points here; its overrun point was already recorded at the overrun moment in Night (`manual.md:848, 504`).

**3e. Troupe reward holdings** (Secured target only), after its own departure and before the World reward step per DEC-AFT-01. Resolution mechanics are owned by **HOLD-035/080** (this spec fixes only the step-3 timing):
- Legal iff the reward definition exists and the covenant has room (`covenant.holdings.length < 4`).
- If full: Troupe MAY discard one covenant holding to make room; if it does not, reward is lost (`manual.md:956, 1036`). This is part of the step-3 `AFTERMATH_CHOICE {step:3, choice:{discardHoldingId?:HoldingId}}` (HOLD-035/080 command surface); default = no discard (lost).
- Emit HOLD events: `HoldingGained {holdingId, definitionId, via:'securedReward'}` (+ `HoldingDiscarded` if a discard was chosen; HOLD-084) and `RewardHoldingGained {definitionId, controller, destination:'covenant'}`.

**3f. Apply departures** (AFT-210): process captured departures in capture order (target first, then world-concluded by creationOrder — DEC-AFT-06). Emit one `DeparturesResolved` containing all departures, the zone teardown records, the unbound plans and `recoveryDue:true`.

**3g. World reward holdings** — after *all* step-3 departures (`manual.md:850, 1037`). Mechanics are owned by **HOLD-081/084**:
- One `AFTERMATH_CHOICE {step:3, choice:{rewardZoneChoices:[...]}}` (HOLD-035/080/081/084 command surface). The World chooses the order of rewards and, for each, a **surviving live zone with an empty holding slot**; if none remains (or it chooses null), the holding goes to the **reserve**. A zone holds at most one World holding; rewards cannot replace an existing holding (`manual.md:850, 1037`).
- Each placement emits HOLD events `HoldingGained` + `RewardHoldingGained {definitionId, controller, destination:'zone'|'reserve'}`; the holding is **permanent** (`manual.md:1037`).
- If no rewards were set aside, auto-complete.

**End step 3:** emit `AftermathStepCompleted {step:3}`.
`DECISION DEC-AFT-06`: deterministic ordering — target departure first; World-concluded departures in ascending `creationOrder`; within a departure, teardown order as AFT-210. Manual order is silent but this ordering affects only event order and reward-zone eligibility checks, never the score.
`DECISION DEC-AFT-07`: a zero-point World conclusion is still "recorded" only if the award formula yields a point? No: the formula can be 0; a 0-point award MUST still produce the departure, its reward and its printed effect, but the engine MUST NOT emit a `PointRecorded` with amount 0 into Situation income (it would be an award nobody can "pay"). It still counts as "offered income" of 0 for display. (Manual: "unpaid conclusions still give holding rewards and depart", `manual.md:859`; zero-point example `manual.md:878`.)
`DECISION DEC-AFT-08`: multiple World-concluded rewards may target any surviving zone, including the zone of another Situation that may later be sacrificed at step 6; the reward holder is tracked on the holding, and AFT-150 may move it to reserve.
RC1.0 refs: `manual.md:844–850, 885, 927, 947–952, 1035–1038, 208`.
Vectors: `AFT-VEC-007..009, 011`, `SCORE-VEC-001, 002, 007`.

### AFT-130 — Step 4: Hold provisional record + printed step-4 panel effects
**Actor:** engine (+ player only if a panel effect offers a choice).
**Hold sub-step (per Situation; iterate in creationOrder):**
For each **remaining live** Situation:
1. Eligible iff `definition.holdPosition !== 'none'` AND `situation.position >= holdPosition` AND `situation.holdMarker === 'unused'` AND the Situation is live after step 3 departures (`manual.md:203, 853, 2468`).
2. Record a **provisional** `RecordedPoint{source:'hold', amount:1}` into `pending.aftermath.holdProvisional`; emit `HoldRecorded {provisional:true}`. Do **not** mutate `holdMarker` yet (`manual.md:853`).
3. A `Hold: none` Situation records nothing and never marks a Hold paid (`manual.md:853, 878`).
**Printed step-4 panel effects sub-step:** after provisional records, resolve every printed effect whose trigger is "Aftermath step 4" (`manual.md:855`). Base-data case: *The Bailiff Calls the Households* Funding — once per Situation, if the Situation is live at II or III and `fundingMarker==='unused'`, World gains 2 Supplies (cap 12) and marks `fundingMarker='used'`; it resolves **even if capped** (`manual.md:1987`). Effects are data-driven (`EffectRef` with `trigger:'aftermathStep4'`); if an effect requires a player choice, prompt `AFTERMATH_CHOICE {step:4, kind:'panelChoice'}` (DEC-AFT-09).
**End step 4:** emit `AftermathStepCompleted {step:4}`.
`DECISION DEC-AFT-09`: the Funding effect is automatic (no choice). A future printed step-4 effect that needs a choice MUST use the generic panelChoice command; the engine MUST validate choice legality from the card data before paying.
`DECISION DEC-AFT-10`: if no Situation is eligible, step 4 auto-completes with no `HoldRecorded` events.
RC1.0 refs: `manual.md:852–855, 203, 878, 1987, 2468`.
Vectors: `AFT-VEC-012..015`, `SCORE-VEC-003`.

### AFT-140 — Step 5: Situation-income cap (whole awards)
**Actor:** World when a choice is required. `offered = conclusions recorded at step 3 + Holds recorded provisionally at step 4` (Situation income only; `manual.md:208, 857`).
**Algorithm:**
1. Compute `offeredTotal = Σ amounts`.
2. If `offeredTotal ≤ 4`: **all** offered awards are paid. Mark every provisional Hold paid (`holdMarker='paid'`, emit `HoldPaid`); conclusions are paid as recorded. Emit `SituationIncomeCapped {offered, selected:offered, paidTotal:offeredTotal}` (informational).
3. If `offeredTotal > 4`: require `AFTERMATH_CHOICE {step:5, kind:'cap', pointIds}`. Validate: `pointIds ⊆ offered`; each whole; `Σ ≤ 4`; and **maximal** — no other subset of offered has a sum greater than the selection while still ≤4 ("as close to 4 as whole awards allow, never more", `manual.md:858`). Reject invalid selections with `ILLEGAL_COMMAND` (rule `AFT-140`).
4. Apply selection: selected provisional Holds → `holdMarker='paid'` + `HoldPaid`; selected conclusions remain recorded; **unselected** conclusion points are removed from the ledger (lost, not awarded); unselected Hold points are removed from the ledger and their markers MUST remain `'unused'` (`manual.md:860`).
5. Unpaid conclusions still resolve their printed holding reward and depart — already done at step 3 (`manual.md:859`).
6. Emit `SituationIncomeCapped {offered, selected, paidTotal, cap:4}`; `AftermathStepCompleted {step:5}`.
**Worked semantics:** offers 3 and 2 → the maximal ≤4 is 3 (not 4, because 3+2=5); neither award can be split (`manual.md:859`). Offers 2+2+2 → 4 (two awards). Offers 4 alone is impossible (single printed award ≤3; Holds are 1 each).
`DECISION DEC-AFT-11`: when several subsets tie on the maximal sum, any one is legal (World chooses). Timer default: choose the lexicographically first maximal subset by (source bucket: conclusions before holds, then `creationOrder`/`pointId` order) — deterministic, non-inventive.
`DECISION DEC-AFT-12`: cap applies only to Situation income; concessions, overruns and card points are always awarded in full (`manual.md:208, 869`).
RC1.0 refs: `manual.md:857–860, 208, 2416`.
Vectors: `AFT-VEC-016..019`, `SCORE-VEC-004, 005`.

### AFT-150 — Step 6: Capacity / sacrifice
**Actor:** World when `live > 5`.
1. Count live Situations **after** step-3 departures (and the step-3b/6 departures already applied); step 6 MUST count after those departures.
2. If `live ≤ 5`: nothing happens; `AftermathStepCompleted {step:6}`.
3. If `live > 5`: require `AFTERMATH_CHOICE {step:6, kind:'sacrifice', situationIds}` with `|situationIds| === live − 5`, all distinct live Situations ("chooses exactly the excess… all at once", `manual.md:863`). Any surviving **non-final overrun target** MAY be chosen (`manual.md:866`).
4. Resolve sacrifices simultaneously: each sacrificed Situation departs with reason `sacrificed` following ordinary departure rules (AFT-210); no points; recovery due (already due if any step-3 departure, but MUST be true after sacrifice too; "several departures still give only one recovery", `manual.md:888`). Emit `SituationsSacrificed`.
5. Non-undo rules: sacrifice MUST NOT undo captured outcomes, recorded points, Fatigue, carried-grog destruction, or a Hold already paid (`manual.md:866`). A **permanent World holding gained as a reward this Aftermath goes to the reserve** if its Situation is sacrificed (`manual.md:866`).
6. A sacrificed Situation gives no outcome reward and gives up its future awards (`manual.md:882, 1038`).
7. Emit `AftermathStepCompleted {step:6}`.
`DECISION DEC-AFT-13`: sacrifice selection is one command for the whole excess ("all at once"); default timer = first `live − 5` live Situations in creationOrder.
RC1.0 refs: `manual.md:862–866, 882, 888, 1038`.
Vectors: `AFT-VEC-020..022`, `SCORE-VEC-006`.

### AFT-160 — Step 7: Award all recorded points + end check
**Actor:** engine.
1. `awardedPoints = state.players[*].recordedPoints.filter(p => p.awarded === false)` — i.e. all recorded points still in the ledger after step 5 (secured award, seals, **paid** situation income, concessions, overruns, card points). "Award all recorded points together: Troupe awards, Situation income, concessions, overrun and any card points" (`manual.md:869`).
2. For each seat: `score += Σ amounts`; mark points awarded; clear the ledger ("Clear the recorded points", `manual.md:870`).
3. Emit `PointsAwarded {cycle, troupe:{...per-source totals...}, world:{...}, clearedPointIds}`.
4. **End check** (SCORE-060): if `troupe.score ≥ 10 OR world.score ≥ 10` → game ends (winner = higher; equal = draw). Else if `cycle === 10` → game ends (higher score; equal = draw). The check happens **after** awarding together, so both awards count before the winner is determined (`manual.md:210, 1266`; `manual2.md:1516`).
5. If the game ends: emit `GameEnded`, set `meta.status='ended'`, `phase={kind:'ended', result}`. **Stop immediately** — step 8 MUST NOT run (`manual.md:871`).
6. Emit `AftermathStepCompleted {step:7}` (unless ended).
RC1.0 refs: `manual.md:868–871, 197, 210, 1266, 2499, 2549`.
Vectors: `AFT-VEC-023..026`, `SCORE-VEC-008..011`.

### AFT-170 — Step 8: Close the cycle
**Actor:** engine. Runs only if the game did not end at step 7.
1. **Fatigue:** remove every `old` Fatigue marker; keep `new` (`manual.md:874, 712`). Emit `OldFatigueRemoved` (AFT-owned; the Dawn new→old ageing is CORE-027's `FatigueAged`).
2. **Clear the endeavour's records** (target/party/carried/beats/cleared stages/attempt) and the **Salvaging** status (`manual.md:875`).
3. Advance `cycle += 1`; emit `CycleClosed {cycle, nextCycle}`.
4. Set `phase = {kind:'dawn', stage:'reset'}` for the next Dawn; the phase controller (CORE-010) emits `PhaseChanged` and CORE-020 runs the ordinary Dawn pipeline (drift/refill/arrivals/recovery; `manual.md:378–393`). No Situations are refilled here (`manual.md:876`).
5. `pending.aftermath = null`; `AftermathStepCompleted {step:8}`.
RC1.0 refs: `manual.md:873–876, 712`.
Vectors: `AFT-VEC-027, 028`.

### AFT-180 — Decline path
When Dusk declined (`manual.md:374, 459`):
- Night is skipped: no beats, no Fatigue, no overrun point; the World still received three responses at Dusk and MAY discharge them at step 1.
- Aftermath runs in full. Step 2's world-concluded set includes **every** final-position Situation, because there is no Secured/Salvaged target (`manual.md:841`).
- No target capture, no Secured reward; all other steps unchanged.
- If the table exceeds five live after departures, step 6 still applies.
RC1.0 refs: `manual.md:459, 835, 841`.
Vector: `AFT-VEC-010`.

---

## 3. Departure / recovery state machine

### AFT-200 — State and reasons
`resolvedPile` entries: `{situationId, definitionId, reason:'secured'|'salvaged'|'worldConcluded'|'sacrificed', cycle, creationOrder}`. A Situation departs at most once; after departure its `SituationState` is removed from `situations`, its zone ceases to exist, and its Intel is removed (`manual.md:884`). Seals and any per-Situation markers go with it (`manual.md:885`).
`recoveryDue: boolean` on `pending.recovery`; set true by any departure (`manual.md:888`).

### AFT-210 — Departure teardown algorithm (MUST apply in this order)
Given a departing Situation `S` with reason `r`, and `secured = (r==='secured')`:
1. Move `S` to `resolvedPile` with `r`; remove `S` from live Situations; remove `S.zone` and its Intel/seals.
2. **Attachments on the Situation and assigned creatures:** if `secured`, discard attachments on the Situation and on every creature assigned there *before* survivors move; if not secured, discard attachments on the departing Situation only (reference-apparatus `SETUP-TIM-500`; `manual.md:885, 2385–2386`).
3. **World powers** assigned there (zone power slot): move to `reserve`; keep `strain`, `broken`, `used`, `driveFired`, attached permanents (unless secured already discarded them); if `face==='down'`, reveal as it moves (`manual.md:885`).
4. **World specialists** assigned there: move to `reserve` keeping `used`, attachments.
5. **World grogs** in the zone: stop existing (tokens stop existing; their attachments are discarded because their host left play) (`manual.md:885, 2386`).
6. **Holdings:** if `secured` → **every** World holding in the zone is destroyed (token stops existing); otherwise temporary holdings stop existing and permanent World holdings move to `reserve` (`manual.md:885, 950`). Free each holding's marker; a destroyed holding's improvements are lost.
7. **Attachments on a host that moved to reserve** follow the host and are inactive in reserve (`manual.md:273, 2386`).
8. **Prepared Plans placed at S:** become `unbound` (mode stays prepared, not resolving), keep `prepaid`, `marker`, `knownIdentity`; `placedAt = null` (`manual.md:886`). Do not reveal identity.
9. `recoveryDue = true`.
10. Record the teardown in the `DeparturesResolved` payload.
`DECISION DEC-AFT-14`: teardown order within a departure is 2→3→4→5→6→7→8 (attachments first, then survivors, then Plans); the manual lists pieces but not an order; this order guarantees no attachment is double-discarded and matches the appendix "apply the host's actual outcome once" (`manual.md:2390`).
Cross-refs: creature/holding removal and Unique/capacity checks belong to CREAT specs (`rules/creatures-powers.md`, `rules/holdings-intel-tags.md`); this spec owns the departure trigger and ordering.

### AFT-220 — Secure-specific overrides
After a Secure: (a) every World holding in the zone is destroyed, overriding AFT-210 step 6's reserve rule (`manual.md:845, 950, 885`); (b) attachments on the Situation and assigned creatures are discarded before survivors move; visiting-party attachments are outside this cleanup (`manual.md:2385`); (c) the Troupe gains the printed Secured reward (AFT-120 3e); (d) "does not remove every defender": powers/specialists still go to reserve (`manual.md:81`).

### AFT-230 — Recovery due and trigger
- `recoveryDue` is a single flag; several departures in one Aftermath (including step-3 and step-6) still give exactly **one** recovery (`manual.md:888`).
- Recovery is performed at the **next Dawn after refill**, as Dawn sub-step 3 ("Recovery, if it is due", `manual.md:385, 888`); it never runs during Aftermath or before refill. The first Dawn skips recovery (`manual.md:183, 2549`).
- If the game ended at step 7, there is no next Dawn and recovery never resolves.
Phase mapping: `Phase = {kind:'dawn', stage:'recovery'}`; commands `RECOVERY_PLACEMENT` and `RECOVERY_PLAN_DESTINATIONS` (`systems/protocol.md` §2.2).

### AFT-240 — Recovery R1: World places reserved permanents
**Command:** `PLACE_RESERVED_PERMANENTS {assignments:[{permanentId, situationId|null}]}` (canonical name per CORE-025; `systems/protocol.md` currently calls this `RECOVERY_PLACEMENT {permanentIds}` — see SPEC-GAP-02). The World publicly chooses, **all at once, at no cost**, destinations for any of its reserved permanents (powers, specialists, permanent World holdings) or leaves them in reserve (`manual.md:889`). Legal only in `dawn:recovery` (CORE-025).
Validation:
1. Each selected permanent MUST currently be in `reserve`.
2. Destination MUST be a live zone with capacity: power slot empty for a power; support place free (≤4 shared specialists/grogs) for a specialist; holding slot empty for a permanent World holding.
3. Unique: placing a power whose rules name already exists in play (incl. reserve) is illegal; a card and a token copy are the same power (`manual.md:1066, 2538`).
4. Material already in a live zone does not move through recovery (`manual.md:889`).
5. Moving keeps history/face/markers/Strain/broken; it does not replay events (`manual.md:889`).
6. Placed holdings become active (their grog profile applies, `manual.md:966`); reserve material is inactive.
Events: `ReservedPermanentsPlaced {placements:[{permanentId, situationId}], leftInReserve:[]}`.
`DECISION DEC-AFT-15`: the canonical payload is CORE-025's `PLACE_RESERVED_PERMANENTS {assignments:[{permanentId, situationId}]}`. Protocol's `RECOVERY_PLACEMENT {permanentIds: id[]}` is missing the destination map — **SPEC-GAP-02**; adopt the CORE name/payload and treat `RECOVERY_PLACEMENT` as a deprecated alias until protocol.md is reconciled.
`DECISION DEC-AFT-16`: when several reserved permanents compete for one slot, the World's command encodes the order; illegal partial placement is rejected with no mutation.

### AFT-250 — Recovery R2: unbound Plan destinations (secret)
**Command:** `RECOVERY_PLAN_DESTINATIONS {assignments:[{planId, situationId|null}]}` per player (name shared with CORE-025). Each player secretly chooses a **live** destination Situation for each of their unbound Plans, or leaves them unbound; if no Situation is live, every Plan stays unbound (`manual.md:890`). Legal only in `dawn:recovery`; followed by CORE-025's reveal.
Validation: plan is `unbound`; destination is live; both players' submissions are collected before reveal. Destination visibility: `PRIV:<seat>` until reveal (`systems/protocol.md` §5; `manual.md:891`).
`DECISION DEC-AFT-17`: if one player has no unbound Plans, their command may be auto-empty; the engine waits only for players with choices.
`DECISION DEC-AFT-18`: the three-prepared-Plan limit counts placed + unbound plans and is unchanged by recovery (a Plan moving unbound→placed keeps counting); resolving Plans are exempt (`manual.md:147`).

### AFT-260 — Recovery R3: simultaneous reveal and apply
When both destinations are submitted (or auto-empty), reveal together without revealing unknown identities (`manual.md:891`): emit `PlanDestinationsRevealed {assignments:[{seat, planId, situationId|null}]}` (CORE-025 canonical; `PlanDestinationsChosen` is the pre-reveal private event); apply placements (`mode:'placed'`, `placedAt=situationId`, keep known identity face-down rules). Protocol's `PlanReplaced` is an optional per-Plan alias; if emitted, it MUST NOT leak identity.
Moved-Plan rule: a Plan moved through recovery **counts as prepared at its new Situation for invocation**, but it **has not been prepared there for cards that reward preparation there** (e.g. *Preparations at the Ford*) (`manual.md:893`). Represent as `PlanState.movedThroughRecovery=true`; clear when the Plan is reclaimed or re-prepared at a Situation.
After R3: `recoveryDue=false`; emit `RecoveryCompleted` (CORE-025 canonical) and continue Dawn (`manual.md:888–893`).

### AFT-270 — Recovery invariants and edges
1. Exactly one recovery per `recoveryDue` flag; clears only after R3.
2. Reserve is public and always face up; material in reserve has no abilities, fires no Drives, keeps Strain/broken/used (`manual.md:273`).
3. Destination legality is "live Situation" only; a departed Situation is never a destination.
4. No live Situation → every Plan stays unbound; reserved material may only remain in reserve (nothing may be placed).
5. Moved Plans keep owner/controller/prepaid status and marker; recovery costs nothing.
6. Placement cannot exceed zone capacity; overflow stays in reserve.
7. Recovery never moves material that is already in a live zone (`manual.md:889`).
RC1.0 refs: `manual.md:880–893, 273, 147, 966, 1066, 2386`.
Vectors: `AFT-VEC-029..033`.

---

## 4. Scoring ledger

### SCORE-000 — Model
The ledger is the single source of truth for points; `GameState.players[seat].recordedPoints: RecordedPoint[]` (public). Awards are applied only at step 7. `scores` are public and can never be spent (`manual.md:197`). The canonical `RecordedPoint` shape is in `domain-model.md` §3:
```ts
type RecordedPoint = { id: string; source: 'securedAward'|'seals'|'worldConclusion'|'hold'|'concession'|'overrun'|'card';
  amount: number; awarded: boolean; note?: string; context?: {cycle, step?, situationId?, cardId?}; };
```

### SCORE-010 — Point-source taxonomy (MUST)
| # | Source | Seat | Recorded when | Amount | Category / cap | Awarded | RC1.0 ref |
|---|---|---|---|---|---|---|
| 1 | `securedAward` | Troupe | Step 3, target Secured | printed Secured award 0–3 | Troupe award — **uncapped** | step 7 | `manual.md:201, 845, 208` |
| 2 | `seals` | Troupe | Step 3, target Secured | +1 per seal on that Situation (≤3) | part of the Secured award — **uncapped** | step 7 | `manual.md:201, 208, 2516` |
| 3 | `worldConclusion` | World | Step 3, each World-concluded Situation | printed World award − 1 if its Hold was paid, min 0 | **Situation income — capped 4** | step 7 | `manual.md:202, 847, 208` |
| 4 | `hold` | World | Step 4 provisional; paid or discarded at step 5 | 1 | **Situation income — capped 4** | step 7 if paid | `manual.md:203, 853–860` |
| 5 | `concession` | World | Immediately when a clause is conceded (Night) | 1 per unmet clause | **uncapped, permanent** | step 7 | `manual.md:204, 651` |
| 6 | `overrun` | World | Immediately when the endeavour overruns (Night) | 1 (plus last-beat concession overrun still records its own overrun point) | **uncapped** | step 7 | `manual.md:205, 501–505, 654` |
| 7 | `card` | World | When the card's recording condition occurs (Lucky Stranger: first time any Lucky Stranger is counted in an allocation, once per game) | 1 | **uncapped** | step 7 | `manual.md:206, 1820` |
No other point sources exist in the base data. A card that would record points MUST use `source:'card'` and an effect primitive `recordPoint {amount, oncePerGame?}` (callback into this spec; `rules/card-catalogue.md` owns the mapping).

### SCORE-020 — Recording rules (MUST)
1. Record the moment the rule says: concessions and overruns during Night; Lucky Stranger at allocation; Secured/World-conclusion at step 3; Holds at step 4 (provisional). Recorded points are public and appear in `scorePreview`/client (`manual.md:197, 825`).
2. Each award is one `RecordedPoint`. Seals produce one point entry with `amount = sealCount` (or one per seal — implementation MAY choose; totals MUST match). `DECISION DEC-AFT-19`: one aggregate point entry per award/seal-batch keeps step-5 whole-award validation simple; `note` records the seal count.
3. World-conclusion formula: `max(0, worldAward − (holdMarker==='paid' ? 1 : 0))` (`manual.md:202, 847`). A paid Hold is never refunded (`manual.md:854`).
4. Holds are identical 1-point entries; provisional records are marked `awarded:false` and are **not** part of the score until step 7.
5. An unpaid conclusion's points are lost at step 5; its printed holding reward is still gained and it still departs (`manual.md:859`).
6. Recorded points are never negative; caps clamp at 0.

### SCORE-030 — Caps and categories
| Category | Members | Cap |
|---|---|---|
| Troupe awards | `securedAward` + `seals` | none |
| **Situation income** | `worldConclusion` + paid `hold` | **≤4 per Aftermath**, whole awards, maximal selection (AFT-140) |
| Concessions | `concession` | none |
| Overruns | `overrun` | none |
| Card points | `card` | none |
Caps apply to points only; they never suppress effects, rewards or departures (`manual.md:208, 859`).

### SCORE-040 — Hold interaction table (MUST)
| Situation state / history | Current Aftermath | Result |
|---|---|---|
| Hold position, marker unused, live after step 3 | step 4 records provisional 1; step 5 may pay | If paid: `holdMarker='paid'`, later conclusion −1. If unpaid: marker stays unused, 0 awarded |
| Hold: none | never records | no income; step-4 panel effects still resolve |
| Hold already paid (earlier Aftermath) | conclusion this Aftermath | World award −1 (min 0) |
| Hold already paid, then Secured later | Secured award | **full** Secured award (no reduction), Hold never refunded (`manual.md:854`) |
| Secured or Salvaged this Aftermath while at Hold position | target departs at step 3 | **no Hold** (step 4 covers remaining live Situations only; `manual.md:853`) |
| Zero-point conclusion | always | departs, grants reward, no point entry (or 0) |

### SCORE-050 — Award algorithm (step 7)
Pseudo-code:
```
recorded = all points in both players' ledgers with awarded == false
for p in recorded: players[p.seat].score += p.amount; p.awarded = true
emit PointsAwarded { per-source totals, clearedPointIds: recorded.ids }
clear both ledgers
endResult = checkEnd(state)     // SCORE-060
if endResult != null: emit GameEnded; state ends; return   // step 8 skipped
```
`DECISION DEC-AFT-20`: `PointsAwarded` MUST be a single event emitted once; the ledger is cleared atomically so replay can reconstruct it.
`DECISION DEC-AFT-21`: ledger point order is recording order; step-5 maximal-subset validation uses `id` order only for deterministic tie display, never to change the rules.

### SCORE-060 — End-of-game check (MUST)
After the step-7 award (`manual.md:210, 2549`):
1. If `troupe.score ≥ 10` or `world.score ≥ 10` → game ends. Winner = higher score; equal = draw.
2. Else if `cycle === 10` → game ends. Winner = higher score; equal = draw.
3. Result `GameEnded {result:{winner:'troupe'|'world'|'draw', troupeScore, worldScore, reason:'score'|'cycles'}}`. Set `meta.status='ended'`; `phase={kind:'ended', result}`.
4. "Reaching 10 triggers the end check, not an automatic victory": both players' awards count before comparison; if Troupe reaches 10 and the World 11, the World wins 11–10 (`manual.md:1266`; `manual2.md:1516`).
5. "Stop immediately": no step 8, no Fatigue ageing, no cycle advance (`manual.md:871`).
`DECISION DEC-AFT-22`: the tenth-cycle check is evaluated at step 7 in cycle 10 (`cycle===10`), after the award, exactly like the QR line (`manual.md:2549`); it does not require completing step 8.

### SCORE-070 — Match concession
Either player MAY concede the whole match at any time (`manual.md:212`). Command: `CONCEDE_MATCH` (`systems/protocol.md` §2.2). Resolution: opponent wins immediately; emit `MatchConceded {seat}`, then `GameEnded {result:{winner: opponent, reason:'concession', troupeScore, worldScore}}`; status ended; no further game commands accepted. A clause concession during a Challenge is different and does not end the match (`manual.md:212`).
`DECISION DEC-AFT-23`: concession is legal from `status:'playing'` (any phase); during `setup` before both seats are filled it is rejected (`WRONG_PHASE`); after ended it is a no-op error `GAME_ENDED`. Scores recorded in the result are the current scores (recorded-but-unawarded points are NOT counted for the result; they are lost as at any game end).

### SCORE-080 — Query contract (`scorePreview`)
`scorePreview(state)` (protocol §4) MUST return, per seat: `score`, `recordedUnawardedTotal`, and the composition of recorded points by source; plus the current Situation-income offered/selected totals when `phase.kind==='aftermath'` at steps 3–5. Public only.

### SCORE-090 — Visibility & audit invariants
- All Aftermath events and the whole ledger are public except hidden Plan identities/deck/hand fields (`manual.md:825`; protocol §5).
- Replay: every ledger change is caused by exactly one event (`PointRecorded`, `HoldRecorded`, `HoldPaid`, `SituationIncomeCapped`, `PointsAwarded`); replay MUST reproduce `score` and `recordedPoints` deterministically.
- `score` never decreases; ledger totals never negative; `awarded` flag monotone.

---

## 5. Determinism decisions and SPEC-GAPs

### DECISION log
| ID | Decision | Default |
|---|---|---|
| `DEC-AFT-01` | Two decisions in one step (step 3) | Troupe reward discard first, then World reward placements |
| `DEC-AFT-02` | Timer defaults | non-inventive legal defaults listed in AFT-003; never hidden choices |
| `DEC-AFT-03` | Step-1 command granularity | one discharge per command + explicit endStep1 |
| `DEC-AFT-04` | Ledger event | `PointRecorded` protocol addition (one per recorded point) |
| `DEC-AFT-05` | Reserve powers in step 1 | allowed (no exclusion; consistent with Day Contain including reserve) |
| `DEC-AFT-06` | Capture/departure ordering | target first; World-concluded by creationOrder |
| `DEC-AFT-07` | 0-point conclusions | depart + reward + effect; no (or zero-amount) point entry |
| `DEC-AFT-08` | Reward-then-sacrifice | tracked holding; AFT-150 moves rewarded holding to reserve |
| `DEC-AFT-09` | Step-4 panel effects | data-driven; automatic where printed, prompt otherwise |
| `DEC-AFT-10` | No eligible Hold | step 4 auto-completes |
| `DEC-AFT-11` | Cap tie-break | any maximal subset legal; timer default deterministic |
| `DEC-AFT-12` | Uncapped categories | concessions/overruns/card points never capped |
| `DEC-AFT-13` | Sacrifice command | one all-at-once command; exactly the excess |
| `DEC-AFT-14` | Teardown order | attachments → powers → specialists → grogs → holdings → reserve attachments → Plans |
| `DEC-AFT-15` | Recovery placement payload | needs destination map (SPEC-GAP-02) |
| `DEC-AFT-16` | Competing placements | command order; illegal partial rejected |
| `DEC-AFT-17` | Empty recovery submissions | auto-empty for players without choices |
| `DEC-AFT-18` | Plan limit during recovery | placed+unbound count unchanged |
| `DEC-AFT-19` | Seals recorded as one aggregate point | `amount=sealCount` |
| `DEC-AFT-20` | Single `PointsAwarded` event | atomic clear |
| `DEC-AFT-21` | Ledger order | recording order |
| `DEC-AFT-22` | Tenth-cycle check | at step 7, cycle 10 |
| `DEC-AFT-23` | Concession legality | any playing phase; setup/ended rejected |
| `DEC-AFT-24` | Aftermath always runs | decline only skips Night (`manual.md:459`) |
| `DEC-AFT-25` | Troupe Secured-reward timing | gained during the Secured target's step-3 departure, before World reward placement (manual silent; all rewards are step-3 anyway) |

**Interface note (event ownership):** `systems/rules/core-loop.md`'s cross-file index assigns this spec the events `PointRecorded, HoldRecorded, HoldPaid, ContainmentDischarged, CaptureRecorded, DeparturesResolved, SituationsSacrificed, SituationIncomeCapped, PointsAwarded, GameEnded, MatchConceded, ReservedPermanentsPlaced, PlanDestinationsRevealed, RecoveryCompleted`. This spec additionally emits `AftermathStarted`, `AftermathStepCompleted`, `OldFatigueRemoved`, `CycleClosed` and the private `PlanDestinationsChosen` (reward/holding events are HOLD-owned per AFT-005/084; teardown events are SIT/CRE-owned); add these rows to the CORE interface index at integration (SPEC-GAP-16).

### SPEC-GAP log
| ID | Location | Problem | Recommended fix |
|---|---|---|---|
| `SPEC-GAP-01` | `manual.md:199–206` vs `manual.md:504, 651, 1820` | Ch.1's "When" column says **Aftermath** for overrun points and the Lucky Stranger point, while their own rules say the point is **recorded** at the moment (overrun: "1 point is recorded", Lucky Stranger: "the World records 1 point" when counted). The table's column conflates record-time and award-time. | Treat the column as *award* timing; record at the source rule's moment (SCORE-010). Note in the card catalogue/traceability. |
| `SPEC-GAP-02` | `systems/protocol.md:65` vs `systems/rules/core-loop.md` CORE-025 | Protocol names `RECOVERY_PLACEMENT {permanentIds: id[]}` with no destination mapping; CORE/AFT canonical is `PLACE_RESERVED_PERMANENTS {assignments:[{permanentId, situationId}]}`, and recovery is explicitly "choose where to send" (`manual.md:889`). | Adopt CORE-025 name/payload in protocol.md; keep `RECOVERY_PLACEMENT` as a deprecated wire alias only if needed. |
| `SPEC-GAP-03` | `manual.md:810, 1679`; `manual2.md:86` | Stale Plan vocabulary: "a prepared Plan **bound** there" and "**make it unbound**" survive despite the lexicon stating a Plan is **placed at a Situation** and Bound is lifetime-only (`manual.md:2414, 2493`; M2 `manual2.md:68, 86`). Intel reveal and Transfer Preparations wording must read as placed/unbound. | Normative resolution: these mean "placed at a Situation" / "become unbound". Add to the stale-term lint (reference-apparatus `SETUP-GLOSS-…`). |
| `SPEC-GAP-04` | `manual.md:848` | **Resolved in the manual (2026-11-03 audit round 1).** The RC1.0 text previously read "…the overrun/withdraw point is recorded separately and is uncapped", fusing a Withdraw point that does not exist (`manual.md:479`, :500; ch.1 table has no withdraw row). It now reads: "A due overrun or withdrawn target is still World-concluded and pays its conclusion award subject to the cap. An overrun target's overrun point is recorded separately and is uncapped; **Withdraw records no overrun or withdrawal point**." (`manual2.md` mirrors it.) | Overrun records its +1 (uncapped); Withdraw records no point; a due withdrawn target still concludes (capped). Engine implements that (AFT-VEC-023). |
| `SPEC-GAP-05` | `manual.md:878` vs `manual.md:859` | The "Why the Hold matters" note says "A Hold left unpaid under the cap does not reduce the later award" and the cap rule says unpaid conclusion points are lost; both are consistent, but the note does not state which marker state applies when a Hold is unpaid **and** the Situation is Secured in the same Aftermath (it departed before Hold). | Engine rule SCORE-040 row 5: no Hold when departed at step 3. Note in traceability. |
| `SPEC-GAP-06` | `systems/domain-model.md:25` | `PriorityReason` enum is not enumerated, but Aftermath needs distinct priorities (discharge/reward/cap/sacrifice). `AftermathState` also lacks reward-placement and secured-reward fields used here. | Extend `PriorityReason` and `AftermathState` (fields in AFT-001) in a later domain-model revision. |
| `SPEC-GAP-07` | `manual.md:847` | Step 3 says "record its World award… then it departs" — no World-conclusion **effect** field exists on any base Situation card (rewards are the only outcome payload). The RC1.0 rewrite already removed the old "printed World-conclusion effect" phrase; implementation should not look for such a field. | Confirm none exists in data; only rewards/effects at current panel. |
| `SPEC-GAP-08` | `systems/domain-model.md:216` | Cross-spec leftover: departure paragraph says "Situation's seals/Steered marker vanish"; RC1.0 removed Steered markers (only the daily `steeredToday` flag exists; `manual.md:125, 2525`). | Delete "Steered marker" from `domain-model.md` §8. |
| `SPEC-GAP-09` | `manual.md:853` vs `manual.md:860` | Step 4 says record provisionally; step 5 says mark used **once paid**; both are consistent in RC1.0 (this was fixed) but the engine must not mutate `holdMarker` in step 4. | Implement as AFT-130/AFT-140: marker write only at step 5; covered by vectors. |
| `SPEC-GAP-16` | `systems/protocol.md` §2–§3 vs `systems/rules/core-loop.md` / this spec | Interface naming drift: (a) setup — protocol `START_GAME {}` vs CORE-001 `CreateMatch{…}` + CORE-002 `PlaceOpeningSpecialist`/`FinishOpeningPlacement`; (b) concession — protocol `CONCEDE_MATCH` vs CORE-003 `ConcedeMatch{}`; (c) recovery — see SPEC-GAP-02; (d) event families — protocol omits canonical `PointRecorded`, `OldFatigueRemoved`, `RecoveryCompleted`; (e) `PhaseChanged` ownership shared (CORE-010 phase controller). | Lead integration: adopt CORE/AFT canonical names in protocol.md and add the missing event rows; keep UPPER_SNAKE wire aliases where a client contract already uses them. |

---

## 6. Cross-references and traceability

| Concern | Owning spec | Interface |
|---|---|---|
| Night outcome, attempt/endeavour ending, overrun/concession recording | `rules/core-loop.md` (CORE) | emits `EndeavourSecured/Salvaged/Withdrawn`, `AttemptOverrun`, `ClauseConceded`; this spec consumes them at Aftermath entry |
| Dusk decline, responses granted | `rules/core-loop.md` (CORE) | `NightDeclined`, `ResponsesGranted`; Aftermath still runs |
| Situation positions, final position, Hold position, due, rewards data | `rules/situations.md` (CORE) + `data/situations.json` | `definition.{finalPosition, holdPosition, securedAward, worldAward, worldConcludedReward, holdEffects, panelEffects[]}` |
| Zone capacity, powers/specialists/grogs/holdings teardown & Unique | `rules/creatures-powers.md`, `rules/holdings-intel-tags.md` (CREAT) | helper predicates `canPlace`, `uniqueOk`, `holdingSlotFree` |
| Plan states/reclaim/prepare/recovery prep-flag | `rules/core-loop.md` + `rules/holdings-intel-tags.md` | `PlanState.mode`, `movedThroughRecovery` |
| Protocol commands/events/redaction | `systems/protocol.md` | `AFTERMATH_CHOICE`, `RECOVERY_PLACEMENT`, `RECOVERY_PLAN_DESTINATIONS`, event payloads in AFT-005 |
| Setup and reference apparatus | `systems/rules/reference-apparatus.md` (this workstream) | `SETUP-*`, `SETUP-GLOSS-*`, `SETUP-QR-*`, `SETUP-TIM-*`, `SCORE-END-*` |
| End-of-game and match concession | this file + `reference-apparatus.md` | `SCORE-060/070`, `SCORE-END-*` |
