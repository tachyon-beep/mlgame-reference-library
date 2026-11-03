# Aftermath / scoring / reference — conformance vectors (RC1.0)

**Status:** v0.1 · **owner:** PROC (WS3) · **spec under test:** `systems/rules/aftermath-scoring.md`, `systems/rules/reference-apparatus.md` (IDs in `[brackets]`).
**Format:** one `Given / When / Then` block per vector. "Then" lists the **ordered** events that MUST appear (other unrelated events may interleave only where noted), state assertions, and negative assertions for illegal/edge inputs. Events and payloads follow `systems/protocol.md`; state fields follow `systems/domain-model.md`.
**Fixtures:** `sit:<definition-slug>` denotes a `SituationInstanceId`; shorthand `pos`, `hold`, `final`, `awardS`, `awardW` mean `position`, `holdPosition`, `finalPosition`, `securedAward`, `worldAward`; "PW" = `pending.aftermath`. All RC1.0 line refs point at `manual.md`.
**Name note:** command/event names follow the canonical specs (`core-loop.md` CORE-* / this domain); where `protocol.md` uses older aliases (`START_GAME`, `CONCEDE_MATCH`, `RECOVERY_PLACEMENT`, `HandsDrawn`, `SetupCompleted`) the vector states the canonical name and the alias in parentheses. See `reference-apparatus.md` SPEC-GAP-10/16.

**Coverage map:** steps AFT-VEC-001…028; cap AFT-VEC-016…019 + SCORE-VEC-004/005; Hold AFT-VEC-012…015 + SCORE-VEC-002/003; departures/recovery AFT-VEC-007/008/029…033; sacrifice AFT-VEC-020…022; end check AFT-VEC-023…026/028 + SCORE-VEC-009/010; scoring categories SCORE-VEC-001…008; decline AFT-VEC-010; Example 2 AFT-VEC-040; setup/reference SETUP-VEC-001…012.

---

## A. Aftermath pipeline

### AFT-VEC-001 — Step 1: discharge an unused response
**Given:** Aftermath of cycle 3, step 1; World has `responses=2, supplies=3`; power `power:w1` in a zone with `strain=2`.
**When:** World sends `AFTERMATH_CHOICE {step:1, kind:'discharge', powerId:'power:w1'}`.
**Then:**
- Events: `ContainmentDischarged {powerId:'power:w1', strainBefore:2, strainAfter:1, responsesSpent:1, suppliesSpent:1}`; step remains 1.
- State: `power:w1.strain=1`, `broken=false`; World `responses=1, supplies=2`.
- Spec: [AFT-010]; RC1.0 `manual.md:765, 837, 2429`.

### AFT-VEC-002 — Step 1: no responses auto-completes; nothing leaks into step 2
**Given:** Aftermath step 1; World `responses=0`.
**When:** controller runs.
**Then:**
- Events: `AftermathStepCompleted {step:1}` with **no** `ContainmentDischarged`; then `AftermathStepCompleted {step:2}` etc.
- State: `responses` stays 0 (remaining responses are "lost", `manual.md:837`).
- Spec: [AFT-010, AFT-003].

### AFT-VEC-003 — Step 1: supply-limited and illegal discharge
**Given:** step 1; World `responses=2, supplies=1`; power `power:w1` strain 2.
**When:** first discharge `power:w1`, then a second discharge `power:w1`, then `endStep1`.
**Then:**
- First: accepted, `ContainmentDischarged`; `supplies=0, responses=1`.
- Second: rejected `INSUFFICIENT_RESOURCE` (rule `AFT-010`), no mutation (atomic rejection).
- `endStep1`: accepted; World `responses=0` (the unused response is lost); step 2 begins.
- Spec: [AFT-010, AFT-004]; RC1.0 `manual.md:765, 837, 138`.

### AFT-VEC-004 — Step 1: reserve power is a legal target (DECISION)
**Given:** step 1; World `responses=1, supplies=1`; power `power:seed` in **reserve**, `strain=1, broken=false`.
**When:** `AFTERMATH_CHOICE {step:1, kind:'discharge', powerId:'power:seed'}`.
**Then:**
- Accepted; `strain 1→0`; power remains in reserve; `ContainmentDischarged` emitted.
- Spec: [AFT-010, DEC-AFT-05]; basis: step 1 has no location limit, Day Contain explicitly includes reserve (`manual.md:434, 765`).

### AFT-VEC-005 — Step 2: capture a secured target and every due Situation; no points yet
**Given:** Aftermath; target `sit:scriptorium` (pos III) was **Secured**; live `sit:river` pos IV (final), `sit:observatory` pos IV (final), `sit:stair` pos III; creationOrder River < Observatory.
**When:** step 2 runs.
**Then:**
- Event: `CaptureRecorded {targetOutcome:'secured', worldConcluded:['sit:river','sit:observatory']}` (creationOrder order).
- State: `PW.captured` frozen; `recordedPoints` still empty for both seats.
- Negative: `sit:stair` (not final) not captured; target not in `worldConcluded`.
- Spec: [AFT-110, DEC-AFT-06]; RC1.0 `manual.md:839–842`.

### AFT-VEC-006 — Step 2: overrun/withdrawn target that is due is World-concluded
**Given:** target `sit:x` at pos IV (final) overran this Night (recorded overrun point already on ledger); target not Secured/Salvaged; `sit:y` pos IV final; `sit:z` pos II non-final.
**When:** step 2.
**Then:**
- `CaptureRecorded {targetOutcome:'overrun', worldConcluded:['sit:x','sit:y']}`; `sit:z` not captured.
- State: the already-recorded overrun point (source `overrun`) is untouched by capture.
- Spec: [AFT-110]; RC1.0 `manual.md:841, 848`; cross-ref SCORE-VEC-006.

### AFT-VEC-007 — Step 3: secured target — points, reward, teardown, recovery due
**Given:** step 2 captured `targetOutcome:'secured'` for `sit:levy` (`awardS=1`, one seal); Levy zone: `grog:bailiffs-man (Bound)`, `specialist:ward-custodian (used)`, `holding:merc-hall` is NOT here; encounter data: Levy Secured prints reward *The Mercenary Hall*, covenant has room; visiting party returns home; `sit:other` lives.
**When:** step 3 runs.
**Then (ordered):**
1. `PointRecorded {seat:'troupe', source:'securedAward', amount:1, context:{situationId:'sit:levy'}}`.
2. `PointRecorded {seat:'troupe', source:'seals', amount:1, context:{situationId:'sit:levy'}}`.
3. HOLD events: `HoldingGained {definitionId:'the-mercenary-hall', via:'securedReward'}` then `RewardHoldingGained {definitionId:'the-mercenary-hall', controller:'troupe', destination:'covenant'}` (covenant holdings 1→2).
4. `DeparturesResolved {departures:[{situationId:'sit:levy', reason:'secured'}], plansUnbound:[], recoveryDue:true, zoneTeardown:{grogsStopped:['bailiffs-man'], specialistsToReserve:['ward-custodian'], holdingsDestroyed:[], attachmentsDiscarded:[]}}`.
- State: Levy removed from live Situations; seals gone; Ward Custodian in reserve, `used=true`; Bailiff's Man token gone; `recoveryDue=true`; Troupe ledger 2 points recorded (unawarded), World ledger unchanged.
- Negative: no sealed bonus for Salvage (this is a Secure); no World conclusion points for the target.
- Spec: [AFT-120 3a/3e, AFT-210]; RC1.0 `manual.md:845, 950, 1036, 885, 888`.

### AFT-VEC-008 — Step 3: World-concluded reward placement (zone with free slot, else reserve)
**Given:** two World-concluded Situations: `sit:river` (reward *The Ferrymen*? — World-concluded rewards only) with printed World reward `holding:r2`; `sit:obs` with reward `holding:r3`; surviving live zones: zone `sit:stair` has empty holding slot, `sit:conj` has a holding; no other empty slots.
**When:** `AFTERMATH_CHOICE {step:3, choice:{rewardZoneChoices:[{definitionId:'r3', situationId:'sit:stair'}, {definitionId:'r2', situationId:null}]}}` (HOLD-035/080/081 command surface).
**Then:**
- HOLD events `HoldingGained` + `RewardHoldingGained {definitionId:'r3', destination:'zone', situationId:'sit:stair'}` and `{definitionId:'r2', destination:'reserve'}`; both are permanent.
- Negative: placing r2 at `sit:conj` (occupied holding slot) would be rejected `ILLEGAL_TARGET` (one holding per zone, no replacement).
- Spec: [AFT-120 3g]; RC1.0 `manual.md:850, 1037, 939`.

### AFT-VEC-009 — Step 3: zero-point conclusion departs, gives reward, sets recovery
**Given:** `sit:open-tables` pos IV (final), `awardW=0`, printed World-concluded reward `holding:common-hall`? (choose a real zero-point conclusion entry; e.g. *A Season of Open Tables* has World award 0 and no reward → use `sit:bailiff` awardW 0 with printed reward *The Bailiff's Muster Hall*). Live after step 3 others exist.
**When:** steps 2–3.
**Then:**
- `CaptureRecorded {worldConcluded:['sit:bailiff']}`.
- No `PointRecorded` with amount 0 in Situation income (or an explicit 0 entry; DEC-AFT-07); reward `RewardHoldingGained` (per printed outcome); departure reason `worldConcluded`; `recoveryDue=true`.
- Negative: the Situation still departs even though it scored nothing (`manual.md:878`).
- Spec: [AFT-120 3c, DEC-AFT-07]; RC1.0 `manual.md:847, 859, 878, 1038`.

### AFT-VEC-010 — Decline path: full Aftermath after a Dusk decline
**Given:** cycle 2; Dusk `DECLINE_NIGHT`; Night skipped; World `responses=3, supplies=2`; power `power:w1` strain 2; live: `sit:a` pos IV final (`awardW=2`), `sit:b` pos IV final (`awardW=1`), `sit:c` pos III (Hold at III, marker unused), `sit:d` pos I, `sit:e` pos II. No target.
**When:** Aftermath controller runs; World discharges twice on `power:w1`, then ends step 1; no other decisions needed (offered income 2+1+1=4 ≤4).
**Then:**
- `EndeavourDeclined` + `NightSkipped` (CORE) then `AftermathStarted {afterDecline:true, target:null, nightOutcome:'declined'}`.
- Step 1: two `ContainmentDischarged` (strain 2→0); supplies 2→0; responses 3→1→0 lost on endStep1.
- Step 2: `CaptureRecorded {targetOutcome:null, worldConcluded:['sit:a','sit:b']}` — every final-position Situation concludes after a decline.
- Step 3: World ledger `worldConclusion` 2 and 1; both depart; `recoveryDue:true`.
- Step 4: `HoldRecorded {situationId:'sit:c', provisional:true, amount 1}`.
- Step 5: offered 4 ≤4 → all paid; no `SituationIncomeCapped` choice required (informational event only); no `HoldPaid` needed unless a Hold was offered (here `sit:c` Hold is offered → paid, `HoldPaid`).
- Step 7: World score 0+4=4; Troupe 0.
- Step 8: `CycleClosed`; phase Dawn cycle 3.
- Negative: no overrun point, no Fatigue from the skipped Night (`manual.md:459`); refusal of `COMMIT_NIGHT` during decline state.
- Spec: [AFT-180, AFT-001, AFT-010..170]; RC1.0 `manual.md:459, 835, 841`.

### AFT-VEC-011 — Step 3: Secured reward at a full covenant (decision)
**Given:** target Secured with printed reward `holding:merc-hall`; covenant already has 4 holdings; Troupe chooses discard `holding:archive`.
**When:** `AFTERMATH_CHOICE {step:3, choice:{discardHoldingId:'holding:archive'}}`.
**Then:**
- `HoldingGained {definitionId:'the-mercenary-hall', via:'securedReward'}` + `HoldingDiscarded {holdingId:'holding:archive'}` + `RewardHoldingGained {definitionId:'the-mercenary-hall', destination:'covenant'}`; covenant holdings remain 4 (archive removed, Mercenary Hall added); the discarded holding's improvements are lost; surviving grogs keep state (`manual.md:974`).
- Variant: no discard → reward is lost; **no** `RewardHoldingGained`.
- Spec: [AFT-120 3e]; RC1.0 `manual.md:956, 974, 1036`.

### AFT-VEC-012 — Step 4: provisional Hold record (not yet paid)
**Given:** step 3 done; live `sit:stair` pos III = its Hold position, `holdMarker='unused'`; `sit:conj` below its Hold; `sit:none` Hold:none.
**When:** step 4 runs.
**Then:**
- `HoldRecorded {pointId, situationId:'sit:stair', provisional:true}`; `sit:stair.holdMarker` stays **`'unused'`**; `sit:conj` and `sit:none` get no event.
- State: PW.holdProvisional = [stair entry]; no score change.
- Spec: [AFT-130]; RC1.0 `manual.md:852–853, 2468`.

### AFT-VEC-013 — Step 4: Hold:none and step-4 panel effect (Funding)
**Given:** live `sit:bailiff` at III (Hold:none, `fundingMarker='unused'`); World supplies 11.
**When:** step 4 runs.
**Then:**
- No Hold record for `sit:bailiff`.
- Funding panel effect resolves: World gains 2 Supplies capped at 12 → 12; `fundingMarker='used'`; event payload included in step-4 panel-effect record (or `SuppliesGained {amount:1}` after cap; panel is "even if capped" `manual.md:1987`).
- Second Aftermath while still live at II/III: funding already used → no gain.
- Spec: [AFT-130, DEC-AFT-09]; RC1.0 `manual.md:855, 1987, 138`.

### AFT-VEC-014 — Step 4: ineligible Holds
**Given:** (a) `sit:a` pos below Hold; (b) `sit:b` pos at Hold but `holdMarker='paid'` (paid in an earlier Aftermath); (c) `sit:c` was the Secured target this Aftermath (departed at step 3) while at its Hold position; (d) `sit:d` Hold: none.
**When:** step 4 runs.
**Then:**
- No `HoldRecorded` for any of them. In particular the Secured target **never** gets a same-Aftermath Hold (step 4 covers remaining live Situations only).
- Spec: [AFT-130, SCORE-040]; RC1.0 `manual.md:853, 854`.

### AFT-VEC-015 — Step 4→5: provisional Hold becomes paid
**Given:** step 4 recorded provisional Hold for `sit:stair` (1 point); offered income total ≤4.
**When:** step 5 runs (auto).
**Then:**
- `HoldPaid {situationId:'sit:stair', marker:'paid'}`; `sit:stair.holdMarker='paid'`.
- Step 7 awards +1 World from this Hold; future conclusion of `sit:stair` records `awardW−1` (min 0).
- Spec: [AFT-130, AFT-140, SCORE-040]; RC1.0 `manual.md:853, 860, 202`.

### AFT-VEC-016 — Step 5: income ≤4 pays in full
**Given:** offered Situation income: conclusion 2 + Hold 1 = 3.
**When:** step 5.
**Then:**
- No choice command required; `SituationIncomeCapped {offered, selected:same, offeredTotal:3, paidTotal:3}`; Hold paid; both points await award at step 7.
- Spec: [AFT-140]; RC1.0 `manual.md:857–860`.

### AFT-VEC-017 — Step 5: whole awards 3 and 2 → the World collects 3, not 4
**Given:** offered = one conclusion `3` + one conclusion `2` (total 5 > 4); no Holds.
**When:** World sends `AFTERMATH_CHOICE {step:5, kind:'cap', pointIds:['c3']}`.
**Then:**
- Accepted: `SituationIncomeCapped {offered:['c3','c2'], selected:['c3'], paidTotal:3}`; `c2` is removed from the ledger (points lost); its Situation already departed and its reward is unaffected.
- Negative: selecting no points, or selecting `['c3','c2']` (total 5), or selecting `['c2']` when `['c3']` is maximal, is rejected `ILLEGAL_COMMAND` rule `AFT-140`.
- Spec: [AFT-140]; RC1.0 `manual.md:858–859, 1263`.

### AFT-VEC-018 — Step 5: conclusions + Holds, maximal subset
**Given:** offered = conclusion `3`, Hold A `1`, Hold B `1` (total 5). 
**When:** World selects `['c3','holdA']`.
**Then:**
- Accepted: `paidTotal=4`; `holdA` marked paid (`HoldPaid`); `holdB` stays unused (no `HoldPaid`, marker `unused`).
- Negative: selecting `['c3']` only is rejected (not maximal: 3+1=4 achievable); selecting `['holdA','holdB']` is rejected (2 < maximal 4).
- Spec: [AFT-140, DEC-AFT-11]; RC1.0 `manual.md:858–860`.

### AFT-VEC-019 — Step 5: tie among maximal subsets is the World's choice
**Given:** offered = five 1-point Holds (total 5).
**When:** World selects any four Hold ids.
**Then:**
- Accepted: `paidTotal=4`; selected four marked paid; the fifth stays `unused`; other maximal selections (any four of five) are also accepted.
- Timer default: deterministic first four by point id order (DEC-AFT-11).
- Spec: [AFT-140, DEC-AFT-11].

### AFT-VEC-020 — Step 6: no excess → no sacrifice
**Given:** after step 3/5 exactly five live Situations.
**When:** step 6 runs.
**Then:** no `SituationsSacrificed`; `AftermathStepCompleted {step:6}`; live count 5.
- Spec: [AFT-150]; RC1.0 `manual.md:863`.

### AFT-VEC-021 — Step 6: exactly the excess is sacrificed, including a non-final overrun target
**Given:** after step 3, 7 live Situations, including target `sit:overrun` at pos II (overran, non-final) and `sit:plain`. World selects `['sit:overrun','sit:plain']`.
**When:** `AFTERMATH_CHOICE {step:6, kind:'sacrifice', situationIds:['sit:overrun','sit:plain']}`.
**Then:**
- Accepted: `SituationsSacrificed {situationIds:[...], departures:[reason:'sacrificed',...], recoveryDue:true}`; live count 5.
- State: both removed to `resolvedPile` with `sacrificed`; no points added; their zones torn down by ordinary rules (AFT-210); the non-final overrun target may be sacrificed even though it would otherwise stay.
- Negative: selecting 3 ids, 1 id, or a departed Situation is rejected `ILLEGAL_COMMAND` (must be exactly excess, all live).
- Spec: [AFT-150]; RC1.0 `manual.md:862–866`.

### AFT-VEC-022 — Step 6: reward holding gained this Aftermath follows its sacrificed Situation to reserve
**Given:** this Aftermath a World-concluded reward `holding:r` was placed into zone of live `sit:z` (step 3g); after other departures 6 live → World sacrifices `sit:z`.
**When:** step 6 resolves.
**Then:**
- `holding:r` moves to `reserve` (permanent), **not** destroyed and not kept in the now-gone zone (HOLD-062; `PermanentMovedToReserve`/HOLD event); `SituationsSacrificed` payload reports it; recovery due.
- Spec: [AFT-150.5]; RC1.0 `manual.md:866`.

### AFT-VEC-023 — Step 7: award together, then end check (threshold + higher score)
**Given:** cycle 5 Aftermath; scores Troupe 8, World 7; step 7 awards Troupe +2 and World +4 already recorded.
**When:** step 7 runs.
**Then:**
- `PointsAwarded {troupe:{delta:2,score:10,...}, world:{delta:4,score:11,...}, clearedPointIds:[...]}`; both ledgers cleared; `awarded=true` momentarily then removed.
- End check after award: both ≥10 → game ends; `GameEnded {result:{winner:'world', troupeScore:10, worldScore:11, reason:'score'}}`.
- Negative: no `AftermathStepCompleted {step:8}`, no `OldFatigueRemoved`, no `CycleClosed` (stop immediately).
- Spec: [AFT-160, SCORE-050/060]; RC1.0 `manual.md:210, 869–871, 1266`; `manual2.md:1516`.

### AFT-VEC-024 — Step 7: both cross 10 in the same award — higher total wins
**Given:** scores Troupe 9, World 9; recorded Troupe +3, World +4.
**When:** step 7.
**Then:** scores 12 / 13 → `GameEnded {winner:'world', reason:'score'}`; both awards counted before winner determined.
- Spec: [SCORE-060]; RC1.0 `manual.md:1266`; `manual2.md:1516`.

### AFT-VEC-025 — Step 7: tenth-cycle end check even below 10
**Given:** cycle 10 Aftermath; scores Troupe 5, World 6; recorded awards +1 / +0.
**When:** step 7.
**Then:** scores 6 / 6 → game ends per tenth-cycle condition; `GameEnded {winner:'draw', troupeScore:6, worldScore:6, reason:'cycles'}`.
- Variant: Troupe 7 / World 6 → Troupe wins 7–6.
- Spec: [SCORE-060, DEC-AFT-22]; RC1.0 `manual.md:210, 2549`.

### AFT-VEC-026 — Step 7: equal scores draw
**Given:** both reach 10 simultaneously.
**When:** step 7.
**Then:** `GameEnded {winner:'draw', reason:'score'}`.
- Spec: [SCORE-060]; RC1.0 `manual.md:210`.

### AFT-VEC-027 — Step 8: close the cycle (fatigue ageing, cleanup, no refill)
**Given:** game did not end; creature `c:tomas` has new Fatigue; creature `c:ysabel` has old Fatigue; Salvaging status true; no Situations refilled.
**When:** step 8.
**Then:**
- `OldFatigueRemoved {removedOld:['c:ysabel'], keptNew:['c:tomas']}` (AFT step-8 event; distinct from CORE-027 Dawn `FatigueAged`); `c:tomas` Fatigue marker remains (new).
- Endeavour records cleared (target/party/carried/beats/stages/attempt); `Salvaging=false`.
- `CycleClosed {cycle:5, nextCycle:6}`; then the phase controller emits `PhaseChanged`/`DawnStarted` for cycle 6 (CORE-010/020); no Situations refilled/added; `recoveryDue` preserved for the Dawn recovery stage.
- Spec: [AFT-170]; RC1.0 `manual.md:873–876, 712`.

### AFT-VEC-028 — Step 8 skipped when the game ends at step 7
**Given:** step 7 awards bring World to 10 (game ends).
**When:** step 7 completes.
**Then:** `GameEnded` emitted; **no** `OldFatigueRemoved`, **no** `CycleClosed`, **no** step-8 `AftermathStepCompleted`; phase = ended; scores/board frozen.
- Spec: [AFT-160.5]; RC1.0 `manual.md:871`.

### AFT-VEC-029 — Departure teardown order: secured zone
**Given:** depart a Secured Situation; zone has `power:w` (face down, strain 2, broken? no, attached `Cane`), `specialist:s` (attached), two World grogs, temporary holding `h1`, permanent holding `h2`, placed Plan `plan:1` (known identity), attached permanent on Situation; visiting party carries a tool attachment.
**When:** AFT-210/AFT-220 applies.
**Then (ordered):**
1. Attachments on Situation + assigned creatures discarded **before** survivors move (Cane discarded).
2. `power:w` to reserve: revealed face up, strain 2, broken state, used/Drive markers kept, surviving attachments kept (none left).
3. `specialist:s` to reserve (used marker kept) → no attachment left.
4. World grogs stop existing (tokens).
5. **Every holding in the zone destroyed** (secured override): h1 and h2 destroyed, markers freed.
6. Visiting-party attachment survives and travels home with its host.
7. `plan:1` becomes `unbound`, prepaid, marker/knownIdentity kept.
8. `recoveryDue=true`.
- Spec: [AFT-210, AFT-220]; RC1.0 `manual.md:845, 885, 950, 2385`.

### AFT-VEC-030 — Departure teardown: non-secured (concluded/salvaged/sacrificed) keeps permanent holdings and follows hosts
**Given:** depart a World-concluded Situation; zone has `power:w` + attached `Cane`, temporary holding `h1`, permanent holding `h2`, World grogs, Plan at Situation.
**When:** AFT-210 applies.
**Then:**
- `power:w` → reserve with Cane attached (inactive in reserve); h1 stops existing; **h2 → reserve** (not destroyed); grogs stop existing; Plan unbound; seals gone; `recoveryDue=true`.
- Spec: [AFT-210]; RC1.0 `manual.md:885, 2386`.

### AFT-VEC-031 — Recovery R1: reserved permanents placed, capacity/Unique enforced
**Given:** next Dawn after refill, `recoveryDue=true`; reserve: power `p:bell` (unique name "The Watching Bell"), specialist `s:fey`, permanent holding `h:lodge`; live zones with slots.
**When:** World `PLACE_RESERVED_PERMANENTS {assignments:[{permanentId:'p:bell', situationId:'sit:A'}, {permanentId:'s:fey', situationId:'sit:A'}, {permanentId:'h:lodge', situationId:'sit:B'}]}` (canonical; `RECOVERY_PLACEMENT` alias).
**Then:**
- Accepted: `ReservedPermanentsPlaced`; objects move with all history/face/markers/attachments; h:lodge becomes active (profile applies); recovery stage advances (CORE-025).
- Negative: destination with occupied power slot for `p:bell`, full support (4) for `s:fey`, occupied holding slot for `h:lodge`, or another "The Watching Bell" already in play/reserve → `ILLEGAL_TARGET` (Unique: card and token copy are the same power).
- Material already in a live zone cannot be selected.
- Spec: [AFT-240]; RC1.0 `manual.md:889, 1025, 1066, 2538`.

### AFT-VEC-032 — Recovery R2/R3: unbound Plans to live destinations; reveal; moved-Plan rule
**Given:** recovery due; Troupe has unbound Plan `plan:t`; World has none; live `sit:A`, `sit:B`.
**When:** Troupe submits `RECOVERY_PLAN_DESTINATIONS {assignments:[{plan:t, situationId:'sit:A'}]}` (World auto-empty), then reveal.
**Then:**
- `PlanDestinationsChosen` (private, protocol) then `PlanDestinationsRevealed {assignments:[{seat:'troupe', planId:'plan:t', situationId:'sit:A'}]}` (CORE-025) without revealing identity (if unknown).
- `plan:t` mode `placed`, `placedAt='sit:A'`, prepaid, `knownIdentity` unchanged, `movedThroughRecovery=true`.
- At a Challenge at A: the Plan counts as prepared for invocation (can be invoked in Reply); **not** prepared at A for cards that reward preparation there (*Preparations at the Ford* must not trigger).
- `recoveryDue=false` after reveal; `RecoveryCompleted` emitted (CORE-025).
- Negative: destination not live → `ILLEGAL_TARGET`; no live Situations at all → all Plans stay unbound (auto).
- Spec: [AFT-250, AFT-260]; RC1.0 `manual.md:890–893`.

### AFT-VEC-033 — Multiple departures still give one recovery
**Given:** one Aftermath with three departures (secured target + two World-concluded) and one held.
**When:** Aftermath completes; Dawn recovery stage.
**Then:**
- `recoveryDue` set once (`DeparturesResolved … recoveryDue:true`); exactly one recovery stage runs; a second Dawn with no departure runs no recovery.
- Spec: [AFT-230, AFT-270]; RC1.0 `manual.md:888`.

### AFT-VEC-040 — Example 2 conformance: "A crowded reckoning" (RC1.0)
**Given:** cycle 5 Aftermath; before awards Troupe 4, World 3; five live Situations with state exactly as `manual.md:1229–1239` / `manual2.md:1463–1473`:
- `charter` pos II — tonight's target, Secured cleanly, no seals; zone: temporary *Bailiff's Muster Hall*.
- `river` pos IV (final), Hold marker **unused** (unpaid under last Aftermath's cap), Ward Custodian assigned, two River escalation grogs in zone.
- `observatory` pos IV (final), its Hold **paid** at the last Aftermath.
- `stair` pos III (its Hold position), Hold unused.
- `conjunction` pos III (its Hold position), Hold unused.
- World `responses=0`.
**When:** Aftermath resolves; the only decision is the cap selection `['river','observatory','stair-hold']` (maximal ≤4).
**Then (ordered events, essentials):**
1. `AftermathStarted {cycle:5, afterDecline:false, target:'charter', nightOutcome:'secured'}`.
2. Step 1: no discharge; step completes.
3. Step 2: `CaptureRecorded {targetOutcome:'secured', worldConcluded:['river','observatory']}`.
4. Step 3: `PointRecorded {source:'securedAward', amount:2, situationId:'charter'}`; `PointRecorded {source:'worldConclusion', amount:2, situationId:'river'}`; `PointRecorded {source:'worldConclusion', amount:1, situationId:'observatory'}`; `DeparturesResolved {departures:charter(secured), river, observatory; recoveryDue:true}` — charter temporary holding destroyed; river Ward Custodian → reserve, two River grogs stop existing.
5. Step 4: `HoldRecorded {situationId:'stair', provisional:true}` (1) and `HoldRecorded {situationId:'conjunction', provisional:true}` (1) — offered total 2+1+1+1 = 5.
6. Step 5: `SituationIncomeCapped {offered 5, selected:['river2','observatory1','stairHold1'], paidTotal:4}`; `HoldPaid {situationId:'stair'}`; conjunction Hold stays unpaid (marker unused); no conclusion unpaid here (river/obs paid).
7. Step 6: 2 live → no sacrifice.
8. Step 7: `PointsAwarded`: Troupe 4+2=6; World 3+4=7; game continues (cycle 5, both <10).
9. Step 8: `CycleClosed` to cycle 6; `PhaseChanged dawn`; recovery due (three departures) for the next Dawn after refill; no old Fatigue removed (none).
**State assertions:** `stair.holdMarker='paid'`; `conjunction.holdMarker='unused'`; `recoveryDue=true`; `resolvedPile` has 3 entries with the right reasons; scores 6/7; World ledger empty; Troupe ledger empty.
**Alternate legal cap selections** (all sum 4): `[river2, observatory1, conjunction-hold]`; the World also could choose `[river2, stair-hold, conjunction-hold]` (2+1+1=4) — then both Holds paid and observatory conclusion unpaid (points lost; its reward still resolved and it departed). Assert both are accepted; any non-maximal selection rejected.
- Spec: [AFT-001..170, AFT-140, SCORE-050]; RC1.0 `manual.md:1225–1266`, `manual2.md:1459–1516`.

---

## B. Scoring ledger

### SCORE-VEC-001 — Secured award plus seals
**Given:** target Secured; `awardS=2`; two seals on it.
**When:** step 3 records; step 7 awards.
**Then:** Troupe ledger: `securedAward 2` + `seals 2` (aggregate or per-seal; total 4); World 0; cap irrelevant (Troupe never capped; seal bonus is part of Secured award); `manual.md:201, 208, 845`.

### SCORE-VEC-002 — Hold-paid reduction on conclusion; floor 0
**Given:** `sit:x` pos IV final; `holdMarker='paid'`; `awardW=2` → record 1. `sit:y` pos IV final; `holdMarker='paid'`; `awardW=1` → record 0 (floor).
**When:** step 3.
**Then:** World conclusion points: 1 and 0; both depart; rewards still resolve; cap applies to the 1; `manual.md:202, 847, 878`.

### SCORE-VEC-003 — Hold paid then Secured later gives full points; Hold never refunded
**Given:** `sit:z` Hold paid in cycle 3 (`holdMarker='paid'`); Troupe Secures it in cycle 4.
**When:** cycle 4 Aftermath step 3.
**Then:** Troupe records full printed `${awardS}` (no −1); hold marker remains paid; no refund; `manual.md:854`; `AFT-130/SCORE-040`.

### SCORE-VEC-004 — Cap excludes concessions, overruns and card points
**Given:** Situation income offered 4 (paid); concession points 2 recorded during Night; overrun point 1 recorded; Lucky Stranger card point 1 recorded.
**When:** step 7.
**Then:** World delta = 4+2+1+1 = 8; only the 4 was cap-limited; `manual.md:208, 869`; spec [SCORE-030].

### SCORE-VEC-005 — Cap maximality and whole awards
**Given/When/Then:** table of selection cases:
| Offered | Required valid selection(s) | Rejected |
|---|---|---|
| conclusions 3, 2 | `[3]` (paid 3) | `[2]` (not maximal), `[3,2]` (>4) |
| conclusions 3, 2, Holds 1,1 | `[3,1]` or `[2,1,1]` (paid 4) | `[3]` (not maximal), `[3,2]` |
| conclusions 2,2,2 | any two `2`s (paid 4) | any three |
| five Holds 1 | any four | any three |
- RC1.0 `manual.md:858–859`; spec [AFT-140].

### SCORE-VEC-006 — Due overrun/withdrawn target pays conclusion (capped) plus overrun point (uncapped)
**Given:** target at final position overran; overrun point already recorded (uncapped); its conclusion `awardW=2` recorded at step 3 with no Hold paid.
**When:** steps 2–7.
**Then:** World ledger: `overrun 1` (recorded at Night) + `worldConclusion 2` (Situation income); the 2 counts toward cap; the 1 does not; both awarded at step 7. Variant: target **withdrawn** while due → conclusion 2 only (no overrun/withdraw point); `manual.md:848, 500, 662`; SPEC-GAP-04 resolved reading.

### SCORE-VEC-007 — Lucky Stranger card point records once per game
**Given:** Luck Borrowed at the Fair holding; a Lucky Stranger grog is first counted in an allocation (Challenge allocation step 5).
**When:** allocation resolves; later another Lucky Stranger is counted.
**Then:** first: `PointRecorded {seat:'world', source:'card', amount:1}`, uncapped; second: no point ("once per game, first time in the game any Lucky Stranger…", `manual.md:1820`). Both players can cause it (the grog is Troupe-controlled; the point is the World's).
- Spec: [SCORE-010 #7]; RC1.0 `manual.md:206, 1820`.

Note: *Luck Borrowed at the Fair* is a Troupe holding that creates Lucky Stranger grogs; the point is nevertheless the **World's** ("the World records 1 point"), so a Troupe-controlled allocation can score for the World.

### SCORE-VEC-008 — Concession points are permanent and recorded at once
**Given:** Troupe concedes 2 unmet clauses in an Undertaking Challenge; later the endeavour is withdrawn/overrun and the Situation departs.
**When:** Night then Aftermath.
**Then:** at concession: `ClausesConceded` + `PointRecorded {source:'concession', amount:2}` (CORE/NIGHT; World, uncapped); no later withdrawal/overrun/Secure/Salvage/move/break/departure removes them; step 7 awards them even if the target departs; `manual.md:204, 651, 662`; spec [SCORE-020].

### SCORE-VEC-009 — Recorded points are public; step 7 clears them; scorePreview
**Given:** mid-Aftermath, recorded but unawarded points exist (e.g. secured award 2).
**When:** query `scorePreview`; then step 7.
**Then:** preview returns `score` + `recordedUnawardedTotal` + composition by source (public); `PointsAwarded` includes `clearedPointIds`; after step 7 both ledgers empty; scores updated; `awarded` flags set before deletion; `manual.md:197, 825`; spec [SCORE-050, SCORE-080, SCORE-090].

### SCORE-VEC-010 — Threshold does not stop the Night; both awards count before the winner
**Given:** Troupe at 9 with a pending 2-point Secured award; World leads 10? (invalid, game would have ended) — canonical case: Troupe 8, World 7; awards 2 and 4.
**When:** step 7.
**Then:** 10 / 11 → World wins 11–10; "reaching the threshold does not guarantee victory" (`manual.md:1266`; `manual2.md:1516`); Troupe cannot win by crossing first.
- Spec: [SCORE-060]; RC1.0 `manual.md:210`.

### SCORE-VEC-011 — Match concession
**Given:** playing, any phase (e.g. Night); Troupe player sends `ConcedeMatch {}` (CORE-003 canonical; protocol alias `CONCEDE_MATCH`).
**When:** engine reduces the command.
**Then:** `MatchConceded {seat:'troupe'}`, then `GameEnded {result:{winner:'world', reason:'concession', scores}}`; status ended; further `NIGHT_ACTION`/`AFTERMATH_CHOICE` rejected `GAME_ENDED`. Variant: during setup/lobby → `WRONG_PHASE`; already ended → `GAME_ENDED` (no mutation).
- Spec: [SCORE-070, SCORE-END-02]; RC1.0 `manual.md:212`.

---

## C. Setup and reference apparatus

### SETUP-VEC-001 — Deterministic deal from seed
**Given:** two identical fresh tables with `seed='vec-seed-1'`, same specVersion; a third with `seed='vec-seed-2'`.
**When:** `CreateMatch {troupePlayerId, worldPlayerId, seed}` on each (protocol alias `START_GAME {}`), then `FinishOpeningPlacement` after any prompted `PlaceOpeningSpecialist` calls.
**Then:**
- Same seed ⇒ identical dealt definitions/positions, identical queue order, identical aside set, identical deck orders, identical hands, identical state hash and event log.
- Different seed ⇒ a different deal with probability 1 (assert at least one difference).
- `replay(seed, commands)` reproduces the state hash; seed is stored in the log (SRV, not client state).
- Spec: [SETUP-010, SETUP-100]; RC1.0 `manual.md:159, 183`.

### SETUP-VEC-002 — Deal invariants
**Given:** any seed; `CreateMatch` (canonical; protocol alias `START_GAME`).
**When:** `DistrictDealt` event applied.
**Then:**
- Exactly 5 Situations dealt, all `minor`, at positions `[I, II, III, I, II]` in deal order (creationOrder 0–4);
- queue length 13 in face-up order; aside length 12 (SRV); dealt+queue+aside = the 30 definitions, pairwise disjoint;
- no Situation has Intel, seals, Steered state or a holding; each zone has empty power slot (except seed later) and 0 support.
- Spec: [SETUP-020, SETUP-VAL-14/15]; RC1.0 `manual.md:163–166`.

### SETUP-VEC-003 — Seed power at the first Situation dealt to II
**Given:** deal completed: deal index 1 received starting position II (creationOrder 2; CORE-001.2).
**When:** setup step 3.
**Then:**
- `SeedPowerPlaced {situationId: <deal index 1>, definitionId:'custodian-under-water'}` (CORE-001.4); that power slot has the seed face up, strain 0, unused, broken false; no other power there.
- Negative: seed never placed on any other II/III; seed is not in the World deck or any hand.
- Spec: [SETUP-030, SETUP-VAL-16]; RC1.0 `manual.md:168, 2554`.

### SETUP-VEC-004 — Opening arrivals before Gatehouse/specialists/draws; public faces
**Given:** starting five with escalation entries at I/II/III (e.g. deal index 2 starts at III with entries at I and III).
**When:** setup step 4(a).
**Then:**
- Arrivals resolve in deal order, positions I→start ascending within each Situation (CORE-001.5); each entry resolved exactly once; capacity enforced (a token with no free place is not created); `ArrivalResolved` per created piece;
- specialist/power entries enter **face up** (public entry); grogs use the faction muster profile; muster point enters as temporary holding; Power entries Strain 0 unused;
- no card has been drawn and no specialist placement has occurred yet when arrivals resolve (ordering assertion in event log);
- Unique same-step summoning rule applies when two entries name the same power.
- Spec: [SETUP-040(a), DEC-SETUP-04]; RC1.0 `manual.md:170, 1010–1029`.

### SETUP-VEC-005 — Opening specialists: ≤3, capacity shared with arrivals, face-down profile private
**Given:** after arrivals, zone `sit:levy` already has 2 support creatures; other zones have 0–1.
**When:** World sends `PlaceOpeningSpecialist {situationId:'sit:levy', profileId:'ward-custodian', faceDown:true}` and `PlaceOpeningSpecialist {situationId:'sit:stair', profileId:'sadistic-fey', faceDown:false}`, then `FinishOpeningPlacement {}` (CORE-002).
**Then:**
- Accepted: two tokens created with fresh markers, assigned, unused (`SpecialistPlaced` ×2); `sit:levy` support = 3 (≤4); placements are public; the face-down profile is World-private/server-only until revealed (public payload does not contain the profile id).
- Negative: 3 placements into a zone that would exceed 4 support → `ILLEGAL_TARGET`; 4 placements → `ILLEGAL_COMMAND`; non-start Situation target → `ILLEGAL_TARGET`; Troupe sending the command → `NOT_YOUR_TURN`; second `CreateMatch`/`PlaceOpeningSpecialist` (beyond 3 or after `FinishOpeningPlacement`) → rejected (`DUPLICATE_COMMAND`/`ILLEGAL_COMMAND`).
- Spec: [SETUP-040(c), SETUP-VAL-19, SPEC-GAP-10]; RC1.0 `manual.md:170–173, 2456`.

### SETUP-VEC-006 — Starting resources and first Dawn numbers
**Given:** setup complete through step 7.
**When:** first Dawn resolves.
**Then:**
- Pre-Dawn: `ResourcesInitialized` and `HandDrawn` for each; 5 Supplies each; Troupe 2 Vis; hands 5; effort 0; no Fatigue; scores 0; recorded points empty; no Intel; Hold markers unused; no seals; reserve/equipment/prepared/discards empty.
- First Dawn (`DawnStarted{cycle:1,first:true}`, CORE-020/026–028): no drift/refill/recovery; supplies 8/8; hands 6/6; starting creatures effort 2; 4 Day actions each; `cycle=1`; World active first.
- Negative: no Situation position changed; no recovery commands accepted (recoveryDue false).
- Spec: [SETUP-050, SETUP-070, SETUP-VAL-20/21]; RC1.0 `manual.md:175–184, 2555`.

### SETUP-VEC-007 — Data validation gate fails closed
**Given:** a build fixture with (a) a Situation whose Hold position ≠ final−1 (and not Hold:none); (b) a minor Situation with a power entry; (c) an escalation entry naming an unknown specialist profile; (d) a deck with 39 copies; (e) a faction with no muster-point arrival.
**When:** data build / `START_GAME`.
**Then:** build fails (`SETUP-VAL-03/05/06/02/08`); games cannot start (`UNKNOWN_DATA`); no partial state; error identifies the validation ID (non-leaking).
- Spec: [SETUP-090]; RC1.0 `manual.md:185, 1029, 1830`.

### SETUP-VEC-008 — Quick Reference parameter equality
**Given:** RC1.0 QR (`manual.md:2547–2587`).
**When:** CI runs QR mapping tests.
**Then:** each of these matches its chapter rule:
1. Setup counts/positions/resources/first-Dawn numbers = `manual.md:163–184`.
2. Dawn keeps "seals/Strain/broken state" and income = `manual.md:387–392`.
3. Seal "(free; unsealed stage, other route open)", Contain "(1; … −2)", Demobilise "(1; … Strain 0, including reserve)", Hire "creates the holding's named grog" = `manual.md:240–258, 434–435, 941–945`.
4. Night windows + Challenge steps + last-beat endings = `manual.md:447–512, 543–607`.
5. Aftermath Hold line/world award/panel effects/unpaid conclusions/concessions uncapped = `manual.md:852–869`.
6. Win line = `manual.md:210`.
- Spec: [SETUP-QR-03]; RC1.0 `manual.md:2549–2585`.

### SETUP-VEC-009 — Glossary is an index, not a rule source
**Given:** generated `glossary.json` from RC1.0.
**When:** build + engine startup.
**Then:**
- 144 terms; every term has `term/definitionText/seeRefs`; every `seeRef` resolves to a real chapter/section; every term maps to a spec ID or a declared external concept;
- aliases: `Tag`→`Keyword`; no duplicate terms; numbers in definitions equal canonical constants (cap 4, hand 7, Supplies 12, Vis 3, Intel 2, 6 beats, 3 responses, 3 plans, 4 holdings/3 grogs, zone 1/4/1);
- the engine never reads glossary text at resolve time (static check: no engine import of glossary data);
- a deliberately conflicting glossary fixture does not change engine behaviour.
- Spec: [SETUP-GLOSS-01..04, SETUP-VAL-12]; RC1.0 `manual.md:2394–2543`, `manual2.md:68`.

### SETUP-VEC-010 — Stale-term lexicon lint
**Given:** source tree + generated data.
**When:** lexicon lint runs.
**Then:** builds fail on `K3`, `pending points`, `Ethereal source`, `Recover a Plan`, `bound Plan`, `trait`, `one-shot`, `liquidation`, `copy limits`, `live grog profile`, `Steered marker` outside allowed contexts.
- Allowed: `pending` only for pending intervention effects/choices; `Bound` only as the lifetime keyword (and "Bound to that Situation" for grogs).
- Known tolerated exceptions until editorial cleanup: `manual.md:810`, `manual.md:1679`, `manual2.md:86` (recorded as SPEC-GAP-03); lint reports them as `known-editorial` warning, not failure.
- Spec: [SETUP-GLOSS-05]; RC1.0 `manual.md:197, 2414, 2454, 2497, 2499`, `manual2.md:62–68`.

### SETUP-VEC-011 — Ending hierarchy (timing appendix algorithm)
**Given/When/Then** — table-driven cases for `resolveEndings`:
| Case | Attempt result | Stage/beat state | Endeavour result | Aftermath departure |
|---|---|---|---|---|
| clean Securing on beat 3 | clear | securing | Secured | `secured` |
| any concession earlier, clear Securing | clear | securing, salvaging | Salvaged | `salvaged` |
| Prevent ends the sixth-beat attempt | prevent | last beat | overrun | non-final target stays; due target `worldConcluded` |
| last-beat Approach cleared | clear | approach, no beats | overrun | non-final target stays |
| Withdraw on any beat | — | — | withdrawn | non-final target stays; due target `worldConcluded` |
| failed Challenge on beat 6 | fail | last beat | overrun | non-final target stays |
| non-final target non-last-beat fail | fail | beats remain | none (continue Night) | none |
- Spec: [SETUP-TIM-100]; RC1.0 `manual.md:497–511, 654`.

### SETUP-VEC-012 — Compulsory-event / Ethereal / attachment algorithms
**Given/When/Then:**
1. **Compulsory chain:** a Drive fires during a Reconnoitre's event → resolve Drive (+1 Strain) and any resulting break before Intel gain/reveal; simultaneous Drives resolve by creation order; no extra intervention/Reply; chain fully resolves before next instruction. Second occurrence: Drive marker prevents refire.
2. **Anchor continuation:** Drive breaks the power being anchored during the attempt → ordinary break/retreat immediately; the paid attempt continues; final check does not break it/move it again; clean-anchor-caused break never retreats.
3. **Ethereal cleanup:** consumed Ethereal piece stays in play until attempt close; on close (including early Prevent/Negate): resolve outcome → discard invoked Plans → remove consumed piece once; already-left-play piece not removed again; carried grog destroyed by overrun not removed twice.
4. **Attachment matrix:** Secure (discard on Situation + assigned creatures before survivors move; visiting party survives with hosts) / other departure (Situation attachments discarded; surviving host attachments to reserve inactive; temporary/Bound hosts stop + attachments discarded) / creature leaves play (discard host attachments; broken power keeps them) / creature moves (attachments follow).
- Spec: [SETUP-TIM-200..500]; RC1.0 `manual.md:2339–2390`.

---

## D. Determinism / replay gates for this domain
1. Every Aftermath vector above MUST be replayable: given the log, `replay` reproduces state hash and score exactly.
2. No event may depend on map/object iteration order; capture/departure/event ordering uses creationOrder and policy order (DEC-AFT-06).
3. All choices are command-encoded; the timer default for every `AFTERMATH_CHOICE` is the non-inventive default in AFT-003/DEC-AFT-02 and MUST produce the same event log as an explicit equal choice.
4. Hidden data (deck order, hands, face-down identity, unknown Plan identity) never appears in Aftermath event payloads; recovery destinations are private until `PlanDestinationsRevealed`.
