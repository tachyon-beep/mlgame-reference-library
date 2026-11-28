# CORE-LOOP TEST VECTORS (Given / When / Then)

**Deliverable:** S5/S6 test vectors · **Owner:** WS1 (CORE analyst) · **Status:** draft for Lead integration (merge into `systems/testing/vectors/`).
**Rules under test:** [`../rules/core-loop.md`](../rules/core-loop.md) (CORE-*/NIGHT-*) and [`../rules/situations.md`](../rules/situations.md) (SIT-*), against RC1.0 `manual.md`. Every vector references the RC1.0 line(s) it protects. Commands/events are exactly those defined in the spec; PRIV events are asserted only against the owning seat's projection (per `protocol.md` redaction).
**Legend:** `GIVEN` = state fragment (only fields that matter); `WHEN` = command(s) in order; `THEN` = emitted events in order, then state assertions. "No-op legal" means the command is accepted and costs are paid while state is unchanged except for the emitted event. `ASSUME` marks data/setup from `DATA-*` fixtures.

**Vectors: 58.**

---

## A. Setup and first Dawn

### V-CORE-001 — Setup deal is deterministic and matches the printed district
**GIVEN** a fresh match, `ASSUME` seed `"t1"` and stubbed RNG streams yielding minor order `[M1..M19]` and remaining order `[R1..R25]`.
**WHEN** `CreateMatch{troupePlayerId:"p1", worldPlayerId:"p2", seed:"t1"}`
**THEN**
1. `MatchCreated{status:"setup", cycleNumber:1}` (PUB; seed SERVER).
2. `DistrictDealt{startingFive:[{dataId:M1,position:1},{dataId:M2,position:2},{dataId:M3,position:3},{dataId:M4,position:1},{dataId:M5,position:2}], queue:[R1..R13], setAsideCount:12}` (PUB).
3. State: 5 live Situations; `queue.length = 13`; `setAside.length = 12`; every starting zone empty (no power/Intel/Steered marker); `creationOrder = 1..5`.
**RC1.0** 164–166. **Spec** CORE-001.

### V-CORE-002 — Seed power and opening arrivals
**GIVEN** V-CORE-001 district where `M2` (dealt to II) is *Below the Drowned Scriptorium* and M3/M5 are at III/II.
**WHEN** setup continuation runs (before any specialist placement).
**THEN**
1. `SeedPowerPlaced{situationId:M2, powerProfile:"custodianUnderWater", strain:0, used:false, face:"up"}` PUB.
2. `ArrivalResolved` in this order: M1@I, M2@I..II (its line only has II), M3@I..III (muster point at I, grog at III), M4@I, M5@I..II — i.e. for each Situation in **deal order**, positions in **track order**.
3. Zones respect capacity; M2's power slot is occupied by the seed and no arrival creates a second power there.
**RC1.0** 168–170, 1012. **Spec** CORE-001, SIT-060.

### V-CORE-003 — Opening specialist placement (hidden identity)
**GIVEN** setup at `phaseStep = "setup:specialists"`; zones have capacity.
**WHEN** `PlaceOpeningSpecialist{situationId:M1, profileId:"wardCustodian", faceDown:false}`, then `PlaceOpeningSpecialist{situationId:M4, profileId:"sadisticFey", faceDown:true}` ×2 more, then `FinishOpeningPlacement{}`.
**THEN** 3 `SpecialistPlaced{situationId, tokenId, faceDown}` PUB (hidden profile only to World); tokens `assignedSituationId`, `used:false`; a 4th placement is rejected (`CommandRejected`, no state change); after finish, resources/hands are initialised.
**RC1.0** 170–173. **Spec** CORE-002.

### V-CORE-004 — Starting resources and hands
**GIVEN** setup just finished.
**WHEN** `FinishOpeningPlacement{}` (continuation)
**THEN** `ResourcesInitialized{supplies:{troupe:5,world:5}, vis:2, scores:0, intel:"all0", holdMarkers:"unused", sealCount:0}`; `HandDrawn{troupe,count:5}` and `HandDrawn{world,count:5}` PUB; `CardDrawn` PRIV per seat; no mulligan command exists (`Mulligan` rejected).
**RC1.0** 175–182. **Spec** CORE-001.

### V-CORE-005 — First Dawn skips drift/refill/arrivals/recovery
**GIVEN** setup finished; cycle 1.
**WHEN** engine enters first Dawn automatically.
**THEN** `DawnStarted{cycle:1, first:true}`; **no** `SituationDrifted`, `RefillChosen`, `ArrivalResolved`, `PlanDestinationsRevealed`; instead `MarkersReset`, `FatigueAged`, `EffortRaised` (all six creatures 0→2), `SuppliesGained{seat,amount:3}` ×2, `CardDrawn` ×2 (PRIV), `DayActionsGranted{seat,actions:4}` ×2, `DayStarted{activeSeat:"world"}`.
State: supplies 8/8; hands 6 each; `effort=2` for the six creature cards; `cycleNumber=1`; `phase="day"`.
**RC1.0** 183, 386–392. **Spec** CORE-020, CORE-026–029.

### V-CORE-006 — Two starting Situations at II are next in line
**GIVEN** V-CORE-001 deal (positions I, II, III, I, II).
**WHEN** state inspected.
**THEN** the two Situations at II have `position=2`; their opening arrivals include every line entry at I and II (track order); `creationOrder` follows deal order, not position.
**RC1.0** 185. **Spec** CORE-001(5) + SIT-042(a).

### V-CORE-007 — Setup is not replayable once begun
**GIVEN** `phase="day"`, cycle 1.
**WHEN** `CreateMatch{...}` or `PlaceOpeningSpecialist{...}`
**THEN** both `CommandRejected`; no events; state unchanged.
**Spec** CORE-001, failure modes §12.

---

## B. Dawn

### V-CORE-008 — Second Dawn: drift, refill choice, arrivals, recovery order
**GIVEN** cycle 1 ended; cycle 2 begins; 4 live Situations; queue head = `[Q1,Q2,...]`; `recoveryDue=false`.
**WHEN** engine enters Dawn; World issues `ChooseDawnRefill{queueCardId:Q2}` for the single refill.
**THEN** order: `DawnStarted{cycle:2}`, `SituationDrifted` ×4 (in creation order), `RefillChosen{queueCardId:Q2}`, `SituationEntered{position:1, creationOrder:6}`, `ArrivalsResolved` (existing advanced + new entered, creation order), `MarkersReset`, `FatigueAged`, `EffortRaised`, income (`SuppliesGained`,`CardDrawn`,`DayActionsGranted`), `DayStarted`.
Assertions: `queue[0]=Q1` (unchanged unchosen head); new Situation did **not** drift; 5 live Situations.
**RC1.0** 380–392. **Spec** CORE-021–029.

### V-CORE-009 — Refill stops at five or when the queue is empty
**GIVEN** 3 live, queue = `[Q1]`.
**WHEN** Dawn refill runs.
**THEN** exactly one `RefillChosen`; 4 live; no further refill command offered (queue empty); Dawn proceeds to arrivals.
**RC1.0** 383. **Spec** CORE-022.

### V-CORE-010 — Moving back brings no arrival; re-advancing repeats it
**GIVEN** *The Stair Beneath the Ash Monastery* at position II with two Bound Unquiet Dead grogs; support places = 2/4; Day phase, World acts.
**WHEN** `SteerSituation{situationId:stair}` (−1, II→I), then next Dawn's drift I→II.
**THEN** `SituationSteered{from:2,to:1,pricePaid:1}` with **no** `ArrivalResolved`; at next Dawn `SituationDrifted{from:1,to:2}` then one `ArrivalResolved{kind:"grog", position:2, profileName:"restlessDead"}` (support place 3/4).
**RC1.0** 322–324, 1012–1013, 1042. **Spec** CORE-044, SIT-040, SIT-042, SIT-062.

### V-CORE-011 — A Situation that stays at final position gets no arrival
**GIVEN** live Situation at `position = finalPosition`; `advancedThisDawn=false`.
**WHEN** Dawn runs.
**THEN** no `SituationDrifted` for it; no `ArrivalResolved` for it.
**RC1.0** 382, 1013. **Spec** CORE-021, CORE-024.

### V-CORE-012 — Recovery destinations must be live and capacity-checked
**GIVEN** `recoveryDue=true`; reserve has power P; 4 support places full at Situation S; another live Situation T has an empty power slot; two unbound Plans (one per player).
**WHEN** AFT-owned recovery commands: `PLACE_RESERVED_PERMANENTS{assignments:[{permanentId:P, situationId:S},{permanentId:P2, situationId:T}]}` (World), then `RECOVERY_PLAN_DESTINATIONS{assignments:[...]}` by both seats.
**THEN** P→S rejected for capacity (stays reserve; `RecoveryAssignmentRejected`? engine may choose to reject the whole command per atomic rule — **DEC-CORE** commands atomic, so `CommandRejected` and player retries); P2→T accepted; after both plan submissions `PlanDestinationsRevealed{assignments}` PUB; plans become `placed` (prepared for invocation, not "prepared there"); `recoveryDue=false`.
**RC1.0** 888–894. **Spec** CORE-025, SIT-022.

---

## C. Day

### V-CORE-013 — Turn order and a simple exchange
**GIVEN** cycle 1 Day; `activeSeat="world"`; 4 actions each.
**WHEN** World `GainSupplies{}` → 8→10 (wait: first Dawn gave 8; +2 = 10); then Troupe `GainSupplies{}` 8→10.
**THEN** `TurnPassed?` no — order: `DayActionTaken` implied by `SuppliesGained{seat:"world",amount:2}`, `SuppliesGained{seat:"troupe",amount:2}`; `activeSeat` flips each time; `consecutivePasses=0`; `dayActions.world=3`, `dayActions.troupe=3`.
**RC1.0** 373, 391, 396. **Spec** CORE-030, CORE-033.

### V-CORE-014 — Two consecutive passes end Day
**GIVEN** Day, World turn, both seats have actions left.
**WHEN** World `PassTurn{}`, Troupe `PassTurn{}`.
**THEN** `TurnPassed{seat:"world"}`, `TurnPassed{seat:"troupe"}`, `DayEnded`, `DuskStarted`; unused Day actions lost.
**RC1.0** 398–399. **Spec** CORE-030, CORE-051.

### V-CORE-015 — Voluntary pass is not final; streak resets on an action
**GIVEN** Day, World turn; 2 actions each.
**WHEN** World `PassTurn{}`, Troupe `GainSupplies{}`, World `PassTurn{}` (voluntary) → then Troupe acts.
**THEN** no `DayEnded` because the passes were not consecutive; `consecutivePasses` 1→0→1; World may still act later in the Day.
**RC1.0** 397–399. **Spec** CORE-030.

### V-CORE-016 — Forced pass still counts as a Day turn
**GIVEN** Day; `dayActions.world=0`; Troupe has actions; `activeSeat="world"`.
**WHEN** engine opens World turn.
**THEN** only `PassTurn{}` legal (others `CommandRejected`); `TurnPassed{forced:true}`; no World action taken; Troupe turn next.
**RC1.0** 398–400. **Spec** DEC-CORE-12.

### V-CORE-017 — Troupe Day Intel window opens before the action
**GIVEN** Day, Troupe turn start; Intel=1 at Situation S; a face-down Plan placed there by the World.
**WHEN** `SpendIntel{situationId:S, itemId:planInstance}` then `GainSupplies{}`.
**THEN** `IntelSpent{situationId:S, remaining:0}`, `ItemRevealed{itemKind:"plan", identity:"theInvitationIsRevoked"}` PUB before `SuppliesGained`; Intel reveal itself is not a Day action (`dayActions.troupe` unchanged by the reveal, −1 by `GainSupplies`).
**RC1.0** 400, 804–807. **Spec** CORE-031, NIGHT-013.

### V-CORE-018 — No-op actions are legal and costed
**GIVEN** World supplies 12; Troupe has an unfatigued creature at effort 2.
**WHEN** World `GainSupplies{}`; Troupe `Rest{creatureId:ysabel}`; World `DrawCard{}` with an empty deck.
**THEN** all three accepted; `SuppliesGained{amount:2, capped:true, delta:0}`; `FatigueRemoved=false?`, `EffortRestored{delta:0}`; `CardDrawn{count:0, emptyDeck:true}`; costs (Day action, 1 Supply for Rest, etc.) paid.
**RC1.0** 138, 145, 2367. **Spec** CORE-032, DEC-CORE-11, failure modes §12.

### V-CORE-019 — Reconnoitre legality (special no-op rule)
**GIVEN** Situation S has Intel=2 and no face-down items.
**WHEN** Troupe `Reconnoitre{creatureId:martin, situationId:S, mode:"intel"}`.
**THEN** `CommandRejected{reason:"noAvailableMode"}`; no effort spent, no Day action spent. With Intel=1 the same command is legal.
**RC1.0** 422, 2367. **Spec** CORE-040, failure modes.

### V-CORE-020 — Prepare / Invoke / Reclaim Plan lifecycle (Day side)
**GIVEN** Troupe hand contains *The Answer Already Sent* (printed cost 2); supplies=8; a live Situation S; no prepared Plans.
**WHEN** `PreparePlan{cardId:answerAlreadySent, situationId:S}`; later same Day `ReclaimPlan{planInstanceId:P}`.
**THEN** `PlanPrepared{seat:"troupe", situationId:S, paid:2, marker:1}` (identity PRIV unless known), supplies 6; `PlanReclaimed`, card back in hand, `prepaid=false`, no refund; a third preparation with 3 already prepared is `CommandRejected`.
**RC1.0** 408–409, 147. **Spec** CORE-035–036.

### V-CORE-021 — Deploy a power onto its own token copy (RC1.0 Unique ruling)
**GIVEN** World holds *The Watching Bell* card in hand; a token copy of *The Watching Bell* is in a live zone (Strain 1, broken=false, used=true, Drive fired=true, face down); zone power slot occupied by that token.
**WHEN** World `DeployCard{cardId:watchingBell, target:{situationId:S, slot:"power"}}`.
**THEN** `PowerCopyReplaced{situationId:S, fromTokenId, toCardId}` accepted; card replaces copy in the same slot keeping Strain 1, broken state, used and Drive markers, attachments and face; cost paid once.
**RC1.0** 1025. **Spec** CORE-038, SIT-071.

### V-CORE-022 — Seal legality and award delta
**GIVEN** *The Bailiff Calls the Households* at II (both routes open); no seals.
**WHEN** World `SealRoute{situationId:S, stage:"approach", route:"B"}` (legal: other route A open); then `SealRoute{stage:"approach", route:"A"}`.
**THEN** first accepted (`SealPlaced`, Secured award 0→1); second `CommandRejected` (stage already sealed); later `SealRoute{stage:"securing", route:"A"}` accepted (different stage, other route B open at II).
**RC1.0** 247–252. **Spec** CORE-050, SIT-031–033.

### V-CORE-023 — Steer once per Day; repeatable on later Days; no arrival
**GIVEN** Day, World; Situation B at III; `steerUsedToday=false`.
**WHEN** `SteerSituation{situationId:B}` (III→II); then `SteerSituation{situationId:C}` same Day; next Day `SteerSituation{situationId:B}` again.
**THEN** first accepted (`SituationSteered`, marker used, no arrival); second `CommandRejected` (already Steered today); next Dawn `steerUsedToday=false`; third accepted (no lifetime marker in RC1.0).
**RC1.0** 322, 431, 2525. **Spec** CORE-044, DEC-SIT-07 (no per-Situation marker).

### V-CORE-024 — Introduce during Day: entry arrival resolves immediately
**GIVEN** Day, World; queue head `[Q1,Q2]`; Situations=4; Q1's escalation has an entry at I.
**WHEN** `IntroduceSituation{queueCardId:Q2}`.
**THEN** `SituationIntroduced`, `SituationEntered{position:1, creationOrder:new}`, then `ArrivalResolved` for Q2's position-I entry (immediate, outside Dawn); nothing sacrificed; next Dawn it drifts (subject to the new "no drift on entry Dawn" rule? → it entered during Day, so it **does** drift at next Dawn; CORE-045).
**RC1.0** 432, 1016. **Spec** CORE-045, SIT-042(c).

---

## D. Dusk

### V-CORE-025 — Discard to seven, simultaneously revealed
**GIVEN** Dusk; Troupe hand 9, World hand 8.
**WHEN** `SubmitDiscards{troupe:[c1,c2]}` (PRIV), then `SubmitDiscards{world:[d1]}` (PRIV).
**THEN** only after both submissions: `CardsDiscarded{troupe,count:2}`, `CardsDiscarded{world,count:1}` PUB (identities now public), discards updated; hands 7/7.
**RC1.0** 449. **Spec** CORE-060, DEC-CORE-08.

### V-CORE-026 — Commit: target/party/carried validation
**GIVEN** Dusk; 5 live; Troupe six creatures, each effort 2.
**WHEN** `CommitEndeavour{targetSituationId:S, party:[caterina,tomas,bran], carried:[fieldConcordance, guardGrog]}`.
**THEN** `EndeavourDeclared{target, party, carried}` PUB; `ResponsesGranted{seat:"world", count:3}`; `night.beatsRemaining=6`; `NightStarted`; non-party creatures marked home. Variants rejected: party size 4; a creature with 0 available effort; 3 carried items; target not live.
**RC1.0** 451–459. **Spec** CORE-062.

### V-CORE-027 — Decline: Night skipped, responses still granted
**GIVEN** Dusk; no eligible creature has available effort (or player chooses to decline).
**WHEN** `DeclineEndeavour{}`.
**THEN** `EndeavourDeclined`, `NightSkipped`, `ResponsesGranted{count:3}` PUB, phase → `aftermath`; at Aftermath step 1 the World MAY discharge responses for containment (`AFT-*`).
**RC1.0** 456–459, 835. **Spec** CORE-062, DEC-CORE-15.

### V-CORE-028 — Decline is mandatory when no eligible party
**GIVEN** Dusk; every Troupe creature has `availableEffort=0`.
**WHEN** `CommitEndeavour{...}`
**THEN** `CommandRejected{reason:"noEligibleParty"}`; only `DeclineEndeavour` accepted (RC1.0 456).
**Spec** CORE-062.

---

## E. Night beats

### V-CORE-029 — Challenge beat: beat is spent at declaration
**GIVEN** Night; active Situation at II; Approach route B open; party of 3; `beatsRemaining=6`.
**WHEN** Troupe `Challenge{routeId:"B", leaderId:tomas}`.
**THEN** `BeatSpent{remaining:5}` then `AttemptDeclared{stage:"approach", routeId:"B", leader:...}`; `attempt.step="intel"`; attack window state: `activeSeat="troupe"`, waiting `FinishStep1bIntel` or `SpendIntel`.
**RC1.0** 471, 565–568. **Spec** NIGHT-001, NIGHT-011.

### V-CORE-030 — Night Reconnoitre (Reply then pay effort then event then Intel)
**GIVEN** Night; Martin committed with effort; no eligible Reply needed.
**WHEN** Troupe `Reconnoitre{personId:martin, mode:"intel"}`; `DeclineReply{}`.
**THEN** events in order: `BeatSpent`, `ReplyWindowOpened`, `ReplyDeclined`, `EffortSpent{person:martin, delta:−1}`, ``ReconnoitrePerformed``, `IntelGained{situationId:active, +1}`. Drives triggered by the Reconnoitre event resolve after `ReconnoitrePerformed` and **before** `IntelGained` (e.g. The Reed-Crowned Guest: `DriveFired` + `StrainChanged`).
**RC1.0** 476, 489, 2343. **Spec** NIGHT-004, NIGHT-027, NIGHT-070.

### V-CORE-031 — Regroup: restores up to 2, or up to 1 while fatigued
**GIVEN** Night; Tomas committed, effort 0, new Fatigue.
**WHEN** `Regroup{personId:tomas}`; `DeclineReply{}`.
**THEN** `EffortRestored{delta:+1}` (0→1, the fatigued cap); a second Regroup restores +1 (1→2 cap).
**RC1.0** 477, 715. **Spec** NIGHT-005.

### V-CORE-032 — Withdraw is uninterruptible and ends the endeavour
**GIVEN** Night, beat 3; party committed.
**WHEN** `Withdraw{personId:ysabel}`.
**THEN** `BeatSpent`, `FatigueGained{person:ysabel,side:"new"}`, `EndeavourEnded{outcome:"withdrawn"}`; **no** `InterventionWindowOpened`/`ReplyWindowOpened`; no overrun point; concessions recorded remain; phase → aftermath.
**RC1.0** 479–481, 500. **Spec** NIGHT-007, NIGHT-032.

### V-CORE-033 — Work an anchor opens a full Challenge-procedure attempt
**GIVEN** Night; face-up World grog (Hob) at active Situation with anchor "two different capabilities at 1"; leader Tomas committed with effort.
**WHEN** `WorkAnchor{anchorTargetId:hob, leaderId:tomas, grogPair:["lore","influence"]}`.
**THEN** `BeatSpent`, `AttemptDeclared{kind:"anchor", anchorRequirements:"two capabilities at 1"}`; same windows as Challenge; a clean match at step 7 removes the grog (`TokenCeased`) and never moves the Situation / clears no stage; a non-clean match is `AttemptFailed` (no concession option offered).
**RC1.0** 478, 547, 756–760, 1098–1103. **Spec** NIGHT-006, NIGHT-025.

---

## F. Challenge steps (all steps)

### V-CORE-034 — Step 1 Declare: route must be open; leader effort reserved
**GIVEN** Night; active Situation at tight position III; its non-hard Approach route is closed; Approach A is the hard route; leader available.
**WHEN** `Challenge{routeId:"B", leaderId:ysabel}` (B closed) then `Challenge{routeId:"A", leaderId:ysabel}`.
**THEN** first `CommandRejected{reason:"routeClosed"}` (no beat spent); second accepted: `BeatSpent`, `AttemptDeclared`, leader's `availableEffort` excludes the reserved 1.
**RC1.0** 234–238, 566–568. **Spec** NIGHT-011, SIT-011.

### V-CORE-035 — Step 1b Intel reveal fires a Drive before the World window
**GIVEN** active Situation has face-down *The Commissioner No One Has Met* (Drive: first Troupe reveal here each cycle) at Strain 0; Intel=1.
**WHEN** Troupe `SpendIntel{situationId:active, itemId:powerInstance}`.
**THEN** `IntelSpent`, `ItemRevealed{power}`, `DriveFired`, `StrainChanged{0→1}`; if the Strain change had broken it, `PowerBroke` + `SituationMovedByBreak` would resolve **before** the World may intervene; then Troupe `FinishStep1bIntel` closes.
**RC1.0** 570, 2344–2345, 739–741. **Spec** NIGHT-012, NIGHT-070.

### V-CORE-036 — Step 2 intervention: pay response + price; effect pending
**GIVEN** active Situation has an unbroken local power (*Custodian Under Water*, Strain 0, unused); World supplies 3, responses 3; Approach declared.
**WHEN** World `DeclareIntervention{sourceKind:"power", sourceId:custodian, mode:"overdrive"}`.
**THEN** `ResponseSpent{remaining:2}`, `SuppliesSpent{3→2}`, `StrainChanged{0→1}`, `UsedMarkerSet`, `InterventionInvoked{effect:"addStealth1", pending:true}`; attempt enters step 3 unless a forced choice is printed.
**RC1.0** 515–524, 572–575. **Spec** NIGHT-014.

### V-CORE-037 — Step 2 legality: no-effect modifier rejected; hand-Plan once-per-Night
**GIVEN** World supplies 2; declared route has no Force clause; World has 2 Night-playable hand Plans.
**WHEN** World `DeclareIntervention{sourceKind:"handPlan", sourceId:planA}` whose effect adds a capability already at 3; then declares `handPlan` planB successfully; then a second `handPlan` planC.
**THEN** planA `CommandRejected` (could not change a requirement); planB accepted (cost: printed price + Costly 1; `handPlanPlayedThisNight=true`); planC `CommandRejected` (only once per Night).
**RC1.0** 519, 524, 528. **Spec** NIGHT-014, DEC-CORE (once-per-Night).

### V-CORE-038 — Step 2b forced public choice before Reply
**GIVEN** World invokes *The River Keeps Its Price* (after invocation Drives/breaks, the Troupe publicly chooses: lose 1 Supply, or raise the named requirement by 1) on a legal route; Troupe supplies 1.
**WHEN** World `DeclareIntervention{...}`; then Troupe `ResolveForcedChoice{option:"raiseClause"}`; then `DeclineReply{}`.
**THEN** `InterventionInvoked`, then `ForcedChoiceResolved{option:"raiseClause"}` PUB, **then** `ReplyWindowOpened`; the modifier applies at step 4 (raise +1, capped 3); if the Troupe instead chose lose-supply the loss applies at step 4 (loss is not a cost).
**RC1.0** 556, 577. **Spec** NIGHT-015.

### V-CORE-039 — Step 3 Reply: cancellation stops effect, costs stand
**GIVEN** pending Prepare-Plan intervention (Prevent); Troupe has *The Answer Already Sent* in hand (cost 2, supplies 5).
**WHEN** Troupe `InvokeReply{planInstanceId:answer, mode:"cancel"}`.
**THEN** `SuppliesSpent{5→3}`, `PlanInvoked`, `ItemRevealed{plan}` PUB, `CastRecorded?` no (non-spell), `InterventionCancelled`, `ReplyInvoked`; World's paid response and Plan stay spent; external slot free; step 4 applies nothing.
**RC1.0** 530–537, 579–582. **Spec** NIGHT-016.

### V-CORE-040 — Step 4 Prevent ends attempt; leader effort released; last beat overruns
**GIVEN** pending Prevent survives Reply; this is beat 6 of 6 (`beatsRemaining=1` when declared → 0).
**WHEN** step 4 resolves.
**THEN** `AttemptPrevented`, reserved leader effort released (`EffortReleased`), beat and invoked Plans stay spent; no allocation/base Cast/concession; then because budget is 0 and no Secure/Salvage/Withdraw: `FatigueGained`×party, `CarriedGrogDestroyed`, `PointRecorded{reason:"overrun",count:1}`, `EndeavourEnded{outcome:"overrun"}`.
**RC1.0** 584–587, 507, 501–505. **Spec** NIGHT-017, NIGHT-024, NIGHT-031.

### V-CORE-041 — Step 5 allocation, frozen sources, boost rules, Negate
**GIVEN** attempt at step 5; route Force 3 AND Lore 1; party Bran (Force 2), Tomas (Lore 2), carried Shoring Frame and Tackle (Force 2); one surviving Negate intervention.
**WHEN** Troupe `AllocateSources{leaderContribution:{leader:bran,capability:"force"}, assistantId:tomas, assistantContribution:{capability:"lore"}, externalSource:shoringFrame, boost:null}`.
**THEN** `SourcesAllocated{frozen:[...]}`, effort paid, tool used, commitment Drive chain resolves; then `AttemptNegated` (committed costs stay paid; no base Cast/concession); allocation beyond leader is optional but here was made (Troupe knew Negate survived).
**RC1.0** 589–599. **Spec** NIGHT-018.

### V-CORE-042 — Step 6 base Cast and Counter-Magic
**GIVEN** step 5 done; allocation contributes Magic (Aelia 2); no spell Plan in Reply; pending Counter-Magic intervention (surviving).
**WHEN** step 6 resolves.
**THEN** `CastRecorded{base:true}` once, then Drive/break chain; then `ContributionsSuppressed{reason:"counterMagic"}` so Magic effective value = 0 at step 7; allocation's non-Magic contributions unaffected.
**RC1.0** 601–604. **Spec** NIGHT-019.

### V-CORE-043 — Step 7 clear with changed panel; clause-answer freezing
**GIVEN** route declared Lore 2 AND Magic 1 at III; Aelia leads Magic 2; Reply was *The Last Contingency* reserving external slot and choosing Lore at step 5; her base Cast fires a Drive that breaks a local power and moves the Situation to II whose route A is Lockwork 1 AND Influence 1.
**WHEN** step 7 recomputes.
**THEN** current requirements read from the II panel; frozen sources are Aelia Magic 2 (meets neither clause); the frozen clause-answer choice "Lore" satisfies nothing (capability absent); attempt has 2 unmet clauses → Troupe chooses `ConcedeOrFail` (2 World points recorded) or fail; no retarget/refund.
**RC1.0** 606–613; Example 4 position. **Spec** NIGHT-020, SIT-012.

### V-CORE-044 — Concede vs fail on a nonfinal stage (last beat overrun)
**GIVEN** beat 6 (last), Approach has 1 unmet clause, `beatsRemaining` becomes 0.
**WHEN** Troupe `ConcedeOrFail{choice:"concede"}`.
**THEN** `ClausesConceded{count:1}`, `PointRecorded{reason:"concession",count:1}`, `StageCleared`, `night.salvaging=true`, **then** immediate overrun (`EndeavourEnded{outcome:"overrun"}`, overrun Fatigue/grog/point); concession points remain. Choosing `fail` instead: `AttemptFailed` then overrun with no concession point.
**RC1.0** 650–656, 507. **Spec** NIGHT-022–024.

---

## G. RC1.0 edge rulings in the core area

### V-CORE-045 — Clearing Securing on the last beat is still a Secure
**GIVEN** beat 6; Securing last clause met at step 7.
**THEN** `StageCleared{stage:"securing"}`, `EndeavourEnded{outcome:"secured"}`; **no overrun**; unused beats = 0 do not convert.
**RC1.0** 497, 507. **Spec** NIGHT-021, NIGHT-031.

### V-CORE-046 — A delayed intervention cannot target a non-Challenge action
**GIVEN** Night; Troupe takes `Reconnoitre` action.
**WHEN** World attempts `DeclareIntervention{...}`.
**THEN** `CommandRejected{reason:"noWindowForAction"}` (no intervention window on Reconnoitre/Regroup; Reply window only).
**RC1.0** 483–489. **Spec** NIGHT-027, NIGHT-028.

### V-CORE-047 — Stun does not block an unassigned assistant
**GIVEN** step 2/4: World Stuns Caterina (not leader, available effort, matching capability); party Bran/Caterina/Tomas; assistant not yet allocated.
**WHEN** step 4 applies Stun; step 5 Troupe `AllocateSources{assistantId:tomas, ...}`.
**THEN** `StunApplied{target:caterina}`; allocation with Tomas as assistant accepted (`nobody substitutes` prevents swapping in a non-party person, not taking an unassigned role); Caterina cannot contribute/lead.
**RC1.0** 698. **Spec** NIGHT-017 + CRE-* (Stun).

### V-CORE-048 — A break lifts a suppression already applied at step 4
**GIVEN** step 4: *The Choir of Unsettled Dead* suppresses Bran's Force; at step 5 Bran commits Force, Tomas commits Lore; Tomas's commitment fires the Choir's Drive at Strain 2 → break.
**WHEN** step 5 resolves the commitment chain.
**THEN** `PowerBroke` + `SituationMovedByBreak` immediately; the break (`PowerBroke`, CRE-071) cancels the obstruction/suppression even though it applied at step 4; Bran's frozen Force counts at step 7. Contrast: an instantaneous Supply loss already resolved at step 4 stays.
**RC1.0** 752–754, 1318. **Spec** NIGHT-070(4), NIGHT-018.

### V-CORE-049 — Anchor target breaks from its own Drive mid-attempt
**GIVEN** *The Ledger Nobody Can Read* at Strain 2, Drive unused, at a Situation at III; Troupe works its anchor Lore 2 AND Lockwork 1 with Tomas (leader) + Martin (assistant); World declines.
**WHEN** step 5 pays the sources → Lore Drive fires → Strain 3 → break.
**THEN** `PowerBroke` + `SituationMovedByBreak` (III→II) immediately; attempt continues with same anchor/leader; step 7 finishes against the declared anchor; clean match adds no second break/retreat; failed match does not undo the Drive break.
**RC1.0** 760, 1316. **Spec** NIGHT-025, NIGHT-070.

### V-CORE-050 — Forced public choice stands after a later cancellation
**GIVEN** intervention *Shelter on Their Terms* (forced accept/refuse at 2b); Troupe chooses "accept" at 2b; then Troupe `InvokeReply` cancels the intervention.
**THEN** `ForcedChoiceResolved{option:"accept"}` remains in the log; `InterventionCancelled`; at step 4 no accepted effects apply (they apply only if the intervention survives); costs remain paid.
**RC1.0** 577, 530–537. **Spec** NIGHT-015, DEC-CORE-05.

### V-CORE-051 — Decline still gives the World its three responses
**GIVEN** Dusk; Troupe `DeclineEndeavour{}`.
**THEN** `ResponsesGranted{count:3}` before `NightSkipped`; after Aftermath step 1 begins, World may discharge them (`DischargeResponse`/AFT-010) for containment even though no Night occurred.
**RC1.0** 459, 835–837. **Spec** CORE-062, DEC-CORE-15.

### V-CORE-052 — Last-beat Negate overruns
**GIVEN** beat 6; surviving Negate at step 5.
**THEN** `AttemptNegated` (committed costs stay paid; no Cast/concession) → budget 0 with no ending → overrun events as in V-CORE-040.
**RC1.0** 507, 598. **Spec** NIGHT-018, NIGHT-024.

### V-CORE-053 — Last-beat Reconnoitre/Regroup overruns
**GIVEN** beat 6; Troupe takes `Reconnoitre` (or `Regroup`) as the last action.
**THEN** action resolves normally; then `EndeavourEnded{outcome:"overrun"}` with Fatigue/grog/point (no Secure/Salvage/Withdraw).
**RC1.0** 507. **Spec** NIGHT-024, NIGHT-031.

### V-CORE-054 — Illegal commands never pay costs
**GIVEN** World supplies 1; `SteerSituation` on a Situation at I; `Disperse` with 2 Supplies; `PreparePlan` with an unknown card.
**WHEN** each command attempted.
**THEN** each `CommandRejected`; supplies unchanged; `steerUsedToday` unchanged; no events.
**Spec** failure modes §12.

### V-CORE-055 — Seal before the threshold decides which route survives tightening
**GIVEN** *The Bailiff Calls the Households* at II (pre-tight); Approach hard route A, other B open.
**WHEN** World `SealRoute{stage:"approach", route:"A"}` (the ◆ route).
**THEN** sealed route A closed at every position; Approach B is the only open route at every position and the tight threshold never closes it; later drift to III keeps B open despite B being printed struck; Secured award +1.
**RC1.0** 250, 256–258. **Spec** SIT-032.

---

## H. Worked examples

### V-CORE-056 — RC1.0 Example 1 (The drowned records): full clean line
**GIVEN** cycle 2, Dusk; *Below the Drowned Scriptorium* at III (Hold III, tight III); routes A = Approach Lockwork 3 AND Stealth 1 / Undertaking Lore 3 / Securing Force 3 AND Lore 1; Custodian Under Water at Strain 0 face up; P1 (*The Apparatus Is Seized*, Negate on Lockwork routes) placed at the Scriptorium; Troupe 1 Intel there; Troupe supplies 5; hand includes *The Answer Already Sent*, *Measure Twice, Descend Once*, *Take My Place at the Winch*; World supplies 3, responses 3→; party Ysabel/Tomas/Bran each effort 2; carried Quiet Passage Kit, Shoring Frame and Tackle. `ASSUME` fixtures per RC1.0 1135–1145.
**WHEN**
1. Dusk: `SpendIntel{situationId:scriptorium, itemId:P1}`; `CommitEndeavour{target:scriptorium, party:[ysabel,tomas,bran], carried:[quietPassage,shoring]}`.
2. Beat 1: `Challenge{routeId:"A", leaderId:ysabel}`; World `DeclareIntervention{sourceKind:"preparedPlan", sourceId:P1}`; Troupe `InvokeReply{planInstanceId:answerAlreadySent, mode:"cancel"}`; `DeclineForcedChoice` not applicable; `AllocateSources{leaderContribution:{ysabel,lockwork}, externalSource:quietPassage, boost:{kind:"push", target:"ysabel"}}`.
3. Beat 2: `Challenge{routeId:"A", leaderId:tomas}`; World `DeclareIntervention{power:custodian, mode:"overdrive"}`; `DeclineReply`; `AllocateSources{leaderContribution:{tomas,lore}}` (no push).
4. Beat 3: `Challenge{routeId:"A", leaderId:tomas}`; `DeclineIntervention`; `DeclineReply`; `AllocateSources{leaderContribution:{tomas,lore}, boost:{kind:"push", target:"tomas"}}`.
5. Beat 4: `Regroup{personId:tomas}`; `DeclineReply`.
6. Beat 5: `Challenge{routeId:"A", leaderId:bran}`; `DeclineIntervention`; `DeclineReply`; `AllocateSources{leaderContribution:{bran,force}, assistantId:tomas, assistantContribution:{lore}, externalSource:shoring}`.
**THEN**
- Dusk: `ItemRevealed{P1}`, `EndeavourDeclared`, `ResponsesGranted{3}`, `NightStarted`.
- Beat 1: `BeatSpent{5}`, `AttemptDeclared`, then `InterventionInvoked`, `ReplyInvoked`+`InterventionCancelled`, `SourcesAllocated`, `StageCleared{approach}`, `AttemptClosed{clear}`.
- Beat 2: `BeatSpent{4}`, `InterventionInvoked{overdrive}` (response 3→2, supply 3→2, strain 0→1), `AttemptFailed` (Lore 2/3, Stealth 0/1 unmet; no concession), `AttemptClosed{fail}`.
- Beat 3: `BeatSpent{3}`, `StageCleared{undertaking}`.
- Beat 4: `BeatSpent{2}`, `EffortRestored{tomas 0→1}`.
- Beat 5: `BeatSpent{1}`, `StageCleared{securing}`, plus `DriveFired`/`StrainChanged{1→2}` from the Custodian on first committed Force, `EndeavourEnded{outcome:"secured"}` immediately (one beat unused).
- Aftermath (`AFT-*`): `PointRecorded{reason:"securedAward", amount:2}`, target departs Secured, Troupe gains *Friends at the Archive*, Custodian → reserve Strain 1, `RecoveryDue`; step 7 `PointsAwarded` → Troupe 2, World 0.
- Final: scores 2/0; fatigue Ysabel+Tomas new; effort Ysabel 1, Tomas 0→1 at Dawn; no overrun/concession.
**RC1.0** 1131–1221. **Spec** CORE-*, NIGHT-*, AFT-*.

### V-CORE-057 — RC1.0 Example 2 (A crowded reckoning): simultaneous Aftermath scoring
**GIVEN** Aftermath of cycle 5; five live Situations: Charter II Secured target; River IV final Hold unpaid, Ward Custodian assigned; Observatory IV final Hold paid; Stair III Hold unused; Conjunction III Hold unused; scores before awards Troupe 4 / World 3; World has 0 unused responses. `ASSUME` AFT fixtures.
**WHEN** engine runs Aftermath steps 1–8 (`AFT-*`).
**THEN**
- Step 2 capture: Charter Secured; River and Observatory World-concluded.
- Step 3: Charter recorded 2 (Secured award, no seals); temporary holding destroyed; River recorded 2 Situation income (World award 2 − 0 since Hold unpaid); Observatory recorded 1 (2 − 1 paid Hold); both depart; Ward Custodian → reserve; two river grogs cease.
- Step 4: Stair +1 provisional Hold income; Conjunction +1 provisional.
- Offered Situation income = 5 > cap 4: step 5 pays River 2 + Observatory 1 + Stair Hold 1 = **4**; Conjunction's Hold unpaid, marker unused.
- Step 7: `PointsAwarded{troupe:4+2=6, world:3+4=7}`; end check: neither ≥10, cycle 5 → game continues.
- Step 8: old Fatigue removed, new kept; cycle 6 begins; refill at next Dawn.
**RC1.0** 1229–1266. **Spec** AFT-* (cap), SIT-050 (due), CORE-010 (handoff).

### V-CORE-058 — Manual 2 first cycle: opening through Secure
**GIVEN** M2 walkthrough fixtures: deal as RC1.0 Manual 2 220–232 (Levy I, Scriptorium II, Open Tables III, Charter I, Observatory II; queue order); World opening specialists Ward Custodian@Levy, Practical Deputy@Charter, Sadistic Fey@Observatory; hands as M2 238–239; first Dawn as M2 242.
**WHEN** the M2 Day actions (`PreparePlan`, `SealRoute{approach,B}`, `DeployCard`, `GainSupplies`, `HireGrog`), Dusk `CommitEndeavour{target:levy, party:[caterina,tomas,bran], carried:[fieldConcordance, guardGrog]}`, Night beats 1–3 as M2 275–297, then Aftermath.
**THEN** key events/assertions: Prepare not a Cast (`PlanPrepared`, no `CastRecorded`); Seal legal at I (other route open); beat 1 `InterventionInvoked{prepared plan}` + `ReplyInvoked{answerAlreadySent,cancel}` → Approach clears; beat 2 Ward Custodian intervention raises Lore to 3 (`InterventionInvoked{specialist}`), Tomas pushes, Bran assists → Undertaking clears; beat 3 Bailiff's Man raises Influence 2→3, Caterina pushes, Guard external Force 1 → Securing clears → `EndeavourEnded{outcome:"secured"}` on beat 3 (3 beats unused); Aftermath: 2 recorded points (Levy 1 + seal 1), Troupe gains Mercenary Hall, Bound grog ceases, Ward Custodian → reserve used; Dawn 2: drift positions III/IV/II/III/I, Observatory III arrival (New Mills grog), Hunt refilled at I with Sadistic Fey, recovery Ward → Hunt, resets/income; Troupe 5→8 supplies, draws to 5; Troupe acts first (cycle 2).
**RC1.0/manual2** Manual 2 214–367. **Spec** CORE-*, NIGHT-*, SIT-*.

---

## I. Cross-reference map

| Vector group | Spec rules protected |
|---|---|
| V-CORE-001–007 | CORE-001–003; SIT-001–002, SIT-060 |
| V-CORE-008–012 | CORE-020–028; SIT-040–043, SIT-060–064 |
| V-CORE-013–024 | CORE-030–051; SIT-031–033 |
| V-CORE-025–028 | CORE-060–062 |
| V-CORE-029–033 | NIGHT-001–007 |
| V-CORE-034–044 | NIGHT-011–026 |
| V-CORE-045–055 | NIGHT-024, NIGHT-027–032; DEC-* edge rulings |
| V-CORE-056–058 | integration (Examples 1–2, M2 walkthrough) |

**Automation notes.** Each vector is a deterministic engine test: seed + event-log replay must reproduce the `THEN` events and final projection byte-for-byte (D8). PRIV payloads are asserted only in the owning seat's projection; the opponent's projection must contain the redacted event. Events owned by other workstreams (`DriveFired`, `PowerBroke`, `PointRecorded`, `PointsAwarded`, `GameEnded`, `SituationDeparted`) are asserted at the core-loop boundary and delegated to their specs for payload detail.
