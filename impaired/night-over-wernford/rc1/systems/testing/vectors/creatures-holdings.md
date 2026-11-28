# Test vectors — creatures, powers, holdings, Intel, keywords and attachments (RC1.0)

**Status:** v0.1 (WS2/S7–S8 vectors) · owner: analyst-creatures · task: task-10
**Targets:** `systems/rules/creatures-powers.md` (`CRE-###`) and `systems/rules/holdings-intel-tags.md` (`HOLD-###`, `INTEL-###`). RC1.0 citations are `manual.md:LINE`.
**Harness conventions**
- Each vector drives the pure engine: `reduce(state, command) → {ok, events, state}`; RNG only during setup (seeded). Vectors are deterministic; no wall-clock/locale ordering.
- Every vector lists: fixture (`Given`), the single command under test (`When`), then expected `state` assertions, ordered `events`, and error codes with `rule` for negative cases (`protocol.md` §7).
- "PUB" marks assertions on projected public state; any secret assertion is marked `PRIV:world`/`PRIV:troupe` (server-side tests only) and MUST NOT appear in the opposing client projection.
- IDs: `CRE-V##` (creatures/powers), `HOLD-V##` (holdings/profiles), `INTEL-V##` (Intel/reveal/keywords/attachments).

---

## A. Creature and power vectors

### CRE-V01 — Safe power activation: price, used marker, no Strain
**Spec:** `CRE-051` #1, `CRE-052`; **RC1.0:** `manual.md:731–:735`, `:524`.
**Given** a World power *The Watching Bell* unbroken at Strain 1, unused, in the active Situation's power slot; World has 1 response, 3 Supplies; attempt at step 2.
**When** `CHALLENGE_STEP {step:2, input:{intervention:{sourceType:'power', sourceId:bell, payment:'safe'}}}`.
**Then**
- `world.responses` 1→0; `world.resources.supplies` 3→1; `bell.used=true`; `bell.strain=1`; `bell.broken=false`.
- events in order: `InterventionInvoked{sourceType:'power', payment:{response:1, supplies:2}, pending:true}` … `InterventionApplied` at step 4.
- no `DriveFired`, no `StrainChanged`.
**Negative variant** same command in Day phase → `WRONG_PHASE`; response 0 → `INSUFFICIENT_RESOURCE` (rule `CRE-051`).

### CRE-V02 — Overdrive legality and Strain
**Spec:** `CRE-051` #1; **RC1.0:** `:733` ("Legal only at Strain 0 or 1").
**Given** power at Strain 0 unused; 1 response, 1 Supply.
**When** intervention with `payment:'overdrive'`.
**Then** Supplies 1→0; `strain=1`; `used=true`; `StrainChanged{delta:+1, cause:'overdrive'}`; no break.
**Negative variants:** Strain 2 → `ILLEGAL_COMMAND` (`rule CRE-051`), no payment/state change; 0 Supplies → `INSUFFICIENT_RESOURCE`.

### CRE-V03 — Used marker persists through cancellation/containment/relocation; reset at Dawn
**Spec:** `CRE-051` #1, `CRE-071` step 6, `CRE-140` #5; **RC1.0:** `:735`, `:766`, `:389`.
**Given** power used this Night; then cancelled Reply; then Day Contain; then Relocate; then Dawn.
**Then** after each of cancellation/contain/relocate: `used=true` (individually asserted); after Dawn reset: `used=false`, `driveFired=false`; `strain` and `broken` unchanged by Dawn.

### CRE-V04 — Interventions that cannot legally change the attempt are illegal
**Spec:** `CRE-050`, `CRE-051` #4/#5, `DEC-CRE-11`; **RC1.0:** `:528`, `:522`.
**Given** attempt whose requirements have no clause Complicate could raise (all clauses at 3 or no clause), World has response + 2 Supplies.
**When** intervention `{sourceType:'complicate', payment…}` targeting an attempt where it cannot change a requirement.
**Then** `ILLEGAL_COMMAND` with `rule:'CRE-050'`; response/Supplies unchanged; no `InterventionInvoked`.
**Contrast:** a legal action whose effect changes nothing (e.g. Contain a Strain-0 power) resolves (`CRE-073`, `:2367`).

### CRE-V05 — Intervention price modifiers: hand Plan surcharge, Cheap/Costly once, clamp at 0
**Spec:** `CRE-051` #5–#6, `INTEL-104`, `DEC-CRE-08`; **RC1.0:** `:519`, `:1082–:1084`.
**Given** World Plays a printed-cost-2 World Plan from hand under a global Costly 1; also owns *Standing Arrangements* in the zone for a local grog intervention; a *Paid in Advance* attached to a power; Supplies 5.
**When** (a) hand Plan intervention; (b) local grog intervention with Cheap 1; (c) power safe activation with attachment Cheap 1.
**Then** (a) Supplies 5→2 (2 printed + Costly 1, only once per Night); (b) Supplies 1→0 (grog base 1, largest Cheap once; response still 1); (c) safe price 2→1, Overdrive 1→0 allowed; no effect on responses/effort/Day actions. Prepared Plan invocation costs 0 Supplies but 1 response.

### CRE-V06 — Drive fires on the recorded event; face-down power revealed before Strain
**Spec:** `CRE-060`, `CRE-062`, `CRE-064`; **RC1.0:** `:739`, `:742`, `:744`.
**Given** face-down *The Watching Bell* (Drive: first Troupe Cast here this cycle) at Strain 0 in active Situation; attempt step 3 Troupe invokes a spell Plan; Bell unused, Drive unfired.
**When** Troupe Reply spell Cast is recorded.
**Then** ordered events: `ReplyInvoked`, `CastRecorded`, `PowerRevealed {identity:'The Watching Bell'}`, `DriveFired {driveEvent:'troupeCastHere', strainBefore:0, strainAfter:1}`, `StrainChanged`; `driveFired=true`; no break; resolution continues with Reply resolving.
**Contrast:** a committed Force contribution later suppressed still recorded an event, so a Drive watching it fires (`:744`).

### CRE-V07 — Drive once per cycle; no Drive in reserve; relocation does not replay
**Spec:** `CRE-060`, `CRE-062`, `CRE-063`; **RC1.0:** `:739`, `:745`, `:389`.
**Given** *The Crooked Man* (first Reconnoitre here each cycle) at a Situation, Drive already fired this cycle; same power later Relocated to another Situation; another power sits in reserve.
**When** (a) a second Reconnoitre at the same Situation; (b) a Reconnoitre at the new Situation after Relocate; (c) any event while a power is in reserve.
**Then** (a) no `DriveFired`; (b) no `DriveFired` (Drive marker kept through Relocate; earlier events not replayed); (c) reserve powers fire no Drives (`:745`, `:273`). Next Dawn resets `driveFired`.

### CRE-V08 — Drive-triggered break: retreat, reveal, cancel pending modifier, keep costs
**Spec:** `CRE-071`, `CRE-072`, `CRE-078`; **RC1.0:** `:749–:754`.
**Given** power at Strain 2, unused, Drive unfired, Situation at position III; attempt step 2: World activated the power's intervention (pending +1 clause), then step 5 a committed contribution fires its Drive (`+1 Strain`).
**Then** `DriveFired`, `StrainChanged{delta:+1}`, `PowerBroke`, `PowerRevealed` (if down), `SituationMoved{from:3,to:2,reason:'breakRetreat'}`; `strain=3`, `broken=true`; the power's pending/ongoing modifier/restriction/suppression removed from the unresolved attempt; paid response/Supplies and used marker stay; step 7 checks the **new panel** with frozen sources.
**Negative:** at position I no move is emitted; break still cancels effects.

### CRE-V09 — Break cancels suppression applied at step 4; frozen contribution counts again (Example 4)
**Spec:** `CRE-071` step 4, `EDGE-02 fix`; **RC1.0:** `:752`, `:2367`, `:1318` (Example 4 "A break lifts applied suppression").
**Given** *The Choir of Unsettled Dead* (Drive: first committed Lore here) at Strain 2, suppresses Bran's Force at step 4; at step 5 Bran commits Force and Tomas commits Lore.
**When** the committed Lore fires the Choir's Drive → break.
**Then** `PowerBroke`; suppression cancelled; at step 7 Bran's **frozen** Force value counts (not 0); the Choir's retreat happens immediately; no reallocation and no second Reply.

### CRE-V10 — Break keeps an instantaneous Supply loss while cancelling modifiers
**Spec:** `CRE-071` step 5, `DEC-CRE-03`; **RC1.0:** `:754`, `:2367`.
**Given** an intervention applied at step 4 that made the Troupe lose 2 Supplies (instantaneous, resolved) plus a requirement modifier from the same power; the power breaks at step 6 (base-Cast Drive).
**Then** the Supply loss remains (not refunded/re-applied); the requirement modifier is removed; final check uses current requirements vs frozen sources; recorded events remain.

### CRE-V11 — Clean anchor breaks a power without retreat and cancels obstruction
**Spec:** `CRE-083`; **RC1.0:** `:758`, `:1072`.
**Given** unbroken face-up power at Position III, Strain 2, with an ongoing modifier on an unresolved attempt; Troupe declares Work an anchor with a clean (all-clauses-met) allocation.
**When** `WORK_ANCHOR_STEP` step 7 resolves a clean match.
**Then** `AnchorSucceeded{outcome:'powerBroken'}`; `strain=3`, `broken=true`; `SituationMoved` is **not** emitted (no retreat); unresolved obstruction cancelled; beat/effort/costs stay spent; no stage cleared, no concession.

### CRE-V12 — Anchor target's own Drive breaks it mid-attempt: continue, no second break (Example 4)
**Spec:** `CRE-082`; **RC1.0:** `:760`, `:613`, `:2348`, `:1316` (Example 4 "The anchor's target breaks first").
**Given** *The Ledger Nobody Can Read* (Drive: first committed Lore here) face up, Strain 2, Drive unused, at a Situation at III; Troupe works its anchor `Lore 2 AND Lockwork 1` (Tomas leads, Martin assists), World declines.
**When** step 5 commits Lore 2 + Lockwork 1 → Ledger's Drive fires (Strain 3, break, retreat to II).
**Then** sequence: `DriveFired`, `PowerBroke`, `SituationMoved{from:3,to:2}`, then step 7 `AnchorSucceeded`/check against the declared anchor; the already-broken Ledger does **not** break or move again; paid sources stay paid; no re-declaration; no stage cleared; `refunds = none`.
**Contrast:** if the clean anchor itself caused the break (no Drive), no retreat occurs (CRE-V11).

### CRE-V13 — Anchor failure: costs stay, retry allowed, clean-anchor only
**Spec:** `CRE-084`; **RC1.0:** `:758`, `:1102`.
**Given** Work-anchor attempt whose clauses are unmet at step 7.
**Then** `AnchorFailed`/attempt-fail event; beat + committed effort/costs stay paid; no concession, no removal, no Situation move; a later beat may retry if the target is still eligible.

### CRE-V14 — Contain (Day) vs discharge (Aftermath); decline still gives responses
**Spec:** `CRE-073`, `CRE-074`, `DEC-CRE-10`; **RC1.0:** `:434`, `:765`, `:837`, `:457–:459`.
**Given** broken power at Strain 3; World has 1 Supply + Day action; separately an Aftermath step 1 with 2 unused responses and 2 Supplies; separately a declined cycle (Troupe did not commit).
**When** (a) Day `CONTAIN`; (b) Aftermath `AFTERMATH_CHOICE {step:1, choice:{discharges:[…]}}`; (c) decline + Aftermath.
**Then** (a) Supplies −1, Strain 3→1, `broken=false`, used/Drive markers unchanged, no reveal; (b) each discharge spends 1 response + 1 Supply for −1 Strain, repeating while affordable, then remaining responses lost; (c) World still received 3 responses and MAY discharge them at Aftermath step 1 — decline skips only the Night.
**Negative:** Day Contain with no Supplies → `INSUFFICIENT_RESOURCE`; over-reduction clamps at 0.

### CRE-V15 — Relocate and Demobilise state rules
**Spec:** `CRE-076`, `CRE-077`; **RC1.0:** `:433–:435`.
**Given** power at Strain 2, broken=false, used+drive markers set, attachment attached, face down; a Bound grog; a second full-power zone; power at Strain 0.
**When** Relocate the power; Demobilise the Strain-0 power; attempt Relocate on the Bound grog.
**Then** relocated power keeps controller/Strain/broken/markers/attachments/face, destination needs room, pays printed price, `PowerRelocated`; Demobilise removes a Strain-0 power (face-down revealed as discarded, no refund) `PowerDemobilised`; Demobilise at Strain ≥1 is `ILLEGAL_TARGET`; Bound grog Relocate is `ILLEGAL_TARGET`.

### CRE-V16 — Unique card and token copy are the same power; card may replace its own copy
**Spec:** `CRE-090`–`CRE-092`; **RC1.0:** `:1024–:1025`, `:411`, `:2538`.
**Given** World has *The Exacting Bailiff* card in hand while its token copy is in a live power slot at Strain 2, broken=false, used+Drive markers set, attachment attached; World has printed cost.
**When** Day `DEPLOY_POWER {cardId, targetCopyId}`.
**Then** token removed; card inserted in the same slot with `{strain:2, broken:false, used:true, driveFired:true, face, attachments}`; `PowerCopyReplaced`, `PowerDeployed`; attachment host updated; no cost for a second copy; same-name uniqueness preserved.
**Negative:** Deploy the card while the same-name power is in the reserve but not the target copy → `ILLEGAL_TARGET` (rule `CRE-092`).

### CRE-V17 — Summoning from zone/reserve; occupied slot; one summon per arrival step
**Spec:** `CRE-093`–`CRE-096`; **RC1.0:** `:1026–:1028`, `:1015`, `:1027`.
**Given (a)** *Custodian Under Water* card in the reserve after its host departed; *Conjunction Above the Unfinished Tower* advances to III (arrival names Custodian), power slot free. **(b)** same arrival but destination slot occupied. **(c)** one Dawn: two Situations advance into positions both naming the same Unique power that is in a third zone.
**When** arrivals resolve.
**Then** (a) Custodian summoned from reserve to the slot, keeping Strain/broken/markers/attachments, revealed; `PowerSummoned`; old location emptied. (b) nothing arrives (no token copy) — slot stays occupied; no extra copy. (c) creation order: first arrival summons the power to its zone; later arrival naming it does **nothing**; only one summon this step; no duplicate instance.
**Shelter variant:** the same summon resolves at Challenge step 4; old zone loss for this attempt and no extra intervention/Reply (`CRE-095`).

### CRE-V18 — Hidden entry, public entry and reveal triggers
**Spec:** `CRE-040`–`CRE-047`; **RC1.0:** `:790–:798`, `:825–:827`.
**Given** World opening-places a specialist face down (profile private); later a Hire from a public holding; later a face-down power with Strain 2.
**Then** (a) opening token: `face='down'`, identity stored and visible only `PRIV:world`; PUB shows type/zone/markers; (b) Hire token MUST be `face='up'` (named public entry) and no hidden identity exists; (c) face-down power: PUB has `strain`, `broken`, `used`, `driveFired`, zone; Troupe projection has no identity; when it activates/Drives/breaks/enters reserve/leaves play → `PowerRevealed`/`ItemRevealed` and identity becomes PUB permanently; a known identity never becomes unknown by movement.

### CRE-V19 — Specialist local intervention and persistence
**Spec:** `CRE-053` (specialist), `CRE-085`; **RC1.0:** `:776–:780`.
**Given** World specialist *Ward Custodian* (window: any stage Challenge with Lore clause <3; cost 1 response + 1 Supply) assigned to the active Situation, unused; another specialist assigned elsewhere.
**When** (a) legal intervention; (b) same specialist second time that Night; (c) specialist assigned elsewhere tries to intervene; (d) specialist is removed after its modifier resolved.
**Then** (a) response −1, Supply −1, `used=true`, pending modifier, `SpecialistActivated`/`InterventionInvoked`; (b) `ILLEGAL_TARGET` (used); (c) `ILLEGAL_TARGET` (not at active Situation); (d) removal/movement does not undo the resolved modifier for that attempt (`Persistence`).

### CRE-V20 — Stun boundaries and the assistant ruling
**Spec:** `CRE-100`–`CRE-105`; **RC1.0:** `:686–:702`, `:698`.
**Given** committed party {leader, Bran (assistant candidate), Caterina}; *A Summons You Cannot Ignore* invoked at step 2 targeting Bran (non-leader, available effort, positive capability matching route); tool variant with an unused carried tool.
**When** intervention survives step 4.
**Then** `StunApplied`; Bran cannot contribute/lead/spend effort/use abilities; Bran stays in party; **another party member may take the unassigned assistant slot at allocation**; leader can never be Stunned (illegal target); a Stunned tool cannot contribute/supply ability, stays carried, keeps used marker; Stun ends at next Dawn; receiving effort does not end Stun; cancelling the intervention prevents Stun but keeps paid costs.

### CRE-V21 — Ethereal: consume on paid use even at 0 Supplies; clean up once
**Spec:** `CRE-055`, `DEC-CRE-07`; **RC1.0:** `:1062`, `:1304`, `:2369–:2379`.
**Given** World grog *Hob* (keyword Ethereal) in a zone with *Standing Arrangements* / *Paid in Advance* so its intervention Supply payment is 0; Troupe Reply cancels the intervention; separate variant where the grog is only revealed/carried/Drive-fired.
**When** intervention paid and later cancelled; attempt closes.
**Then** `used=true`; `EtherealPieceConsumed`; on attempt close `EtherealPieceRemoved` → token stops existing (even though cancelled and 0 Supplies paid); reveal/carry/Drive alone never consume; a source already removed is not removed again; a World power may still break before cleanup.

### CRE-V22 — Work an anchor on a specialist/grog removes it; attachments discarded
**Spec:** `CRE-083` #2, `CRE-087`; **RC1.0:** `:1101`, `:2387`.
**Given** face-up World specialist with anchor and an attached *Trick Cane*; Troupe works its anchor with a clean match.
**When** step 7 clean.
**Then** `AnchorSucceeded{outcome:'creatureRemoved'}`; token stops existing (or card discarded); its attachments go to owners' discard piles; `CreatureRemoved{reason:'anchor'}`; Situation does not move; no concession possible.

### CRE-V23 — Break during an ordinary stage attempt: re-read panel, frozen sources
**Spec:** `CRE-054`, `CRE-071`, `DEC-CRE-12`; **RC1.0:** `:752`, `:2352–:2357`, `:607`, `:1314` (Example 4 "Reread the current panel after a break").
**Given** Stage Challenge at position III where a committed Lore contribution fires the local power's Drive at step 5 → break retreats to II; contributions frozen.
**Then** step 7 reads the **current panel** (position II), applies surviving modifiers once, checks frozen sources; a cancelled modifier from the broken power no longer applies; no reallocation/refund; stage may clear/fail/concede per current requirements.

### CRE-V24 — Forced public choice (step 2b) before the Reply
**Spec:** `CRE-057`; **RC1.0:** `:556–:557`, `:577`, `:1635–:1641`, `:1587`.
**Given** World invokes *The River Keeps Its Price* (forced choice) as its intervention, Drives/breaks resolved; Troupe has ≥1 Supply.
**When** step 2b resolves.
**Then** the Troupe's forced public choice is recorded as `ForcedChoiceResolved` **before** `ReplyInvoked`; choice fixed/public; if the intervention is cancelled at step 3 the choice's pending effect does not apply; no extra Reply/allocation.

---

## B. Holdings and profile vectors

### HOLD-V01 — Hire a World grog: price, Bound placement, capacity
**Spec:** `HOLD-020`, `HOLD-021`; **RC1.0:** `:941–:945`.
**Given** World controls *The Riverside Shrine* in a live zone, 1 Supply, free support place, Day action.
**When** Day `{kind:'HIRE', holdingId}`.
**Then** Supplies 1→0; action spent; grog created `profileName:'River Spirit'`, `face:'up'`, `boundTo:situationId`, in zone support; `HoldingHired`, `GrogCreated`; no `sourceHoldingId`/`creationProfile` fields exist; PUB profile.
**Negative:** 4 support creatures already → `ILLEGAL_TARGET` (`rule HOLD-020`), no payment; holding in reserve → illegal.

### HOLD-V02 — Hire a Troupe grog: covenant, 3-waiting limit
**Spec:** `HOLD-020`, `HOLD-021`; **RC1.0:** `:943`, `:940`.
**Given** Troupe has *Greybank's Gatehouse* at covenant, 2 waiting grogs, 1 Supply, Day action.
**When** Hire.
**Then** grog added to `covenant.waitingGrogIds` (3 total), `face:'up'`, no Bound field; `HoldingHired`,`GrogCreated`; Hire again before a grog leaves → `ILLEGAL_TARGET` (3-grog cap); Hire from a holding in reserve impossible.

### HOLD-V03 — Recruit requires a foothold holding, not its faction
**Spec:** `HOLD-030`, `HOLD-031`; **RC1.0:** `:946`, `:436`, `:1747`.
**Given** a live Situation whose zone holds *The Counting House* (Failing Market); free support place; World 2 Supplies + action.
**When** Recruit *Ward Custodian* (River) face down.
**Then** token created at that zone, `face:'down'`, identity `PRIV:world`; `SpecialistRecruited`; holding faction irrelevant; no reserve placement.
**Negative:** zone without a World holding → `ILLEGAL_TARGET`; no support place → illegal; 1 Supply → `INSUFFICIENT_RESOURCE`.

### HOLD-V04 — Named create-or-enhance, Create mode, and full-covenant discard
**Spec:** `HOLD-036`, `HOLD-035`; **RC1.0:** `:980`, `:956`, `:1525–:1529`.
**Given** Troupe controls no *Greybank's Gatehouse*; covenant has 3 holdings; 2 Supplies + Day action.
**When** play *Greybank's Gatehouse* Plan choosing Create.
**Then** token created at covenant with printed profile (`Guard Force 1`), no grog; `HoldingGained`; Plan discarded; covenant 4.
**Variant:** covenant already has 4 → create only after discarding one holding in the same resolution; if the player declines, no holding is created and the Plan is still discarded/payment kept.
**Negative:** a second Create while controlling a same-name holding → `ILLEGAL_COMMAND` (Create requires controlling none).

### HOLD-V05 — Enhance raises current profile; existing grogs benefit; no resets
**Spec:** `HOLD-040`–`HOLD-045`; **RC1.0:** `:978`, `:964`, `:984`, `:1324` (Example 4 "The same Guard grows").
**Given** Troupe has *Greybank's Gatehouse* (Force 1) and one Guard hired from it, Guard's `used=true` this Night; 2 Supplies + Day action.
**When** play *Greybank's Gatehouse* Enhance option (raise Force 1→2).
**Then** holding `currentProfile` Force 2; the existing Guard's applicable profile Force 2 immediately (no new Hire); Hire price/name/faction/keyword/effort/anchor unchanged; Guard `used` marker unchanged; `HoldingEnhanced`; Plan discarded.
**Negative:** raise a capability already at 3 → `ILLEGAL_COMMAND`; add an alternative the current profile already offers → illegal; target "every holding with the name" impossible (instance only).

### HOLD-V06 — Training and Willing Hand exclusion
**Spec:** `HOLD-043`, `HOLD-052`; **RC1.0:** `:982`, `:1543–:1546`, `:972`.
**Given** holding A current profile lists fixed Force 1 (training target); holding B (Well Regarded) grog with `willingHandChoice='Stealth'`; a World holding whose grog intervention is restricted to Influence/Lore.
**When** play *Training for the Work Ahead* on A; attempt Training on B's Willing Hand choice; attempt Training on the World grog's intervention restriction.
**Then** A Force 1→2 (max 3); B's Hire-choice is not a fixed profile entry → `ILLEGAL_TARGET`; intervention restriction is not a contribution capability → `ILLEGAL_TARGET`; created nothing.

### HOLD-V07 — Applicable profile: independent same-name holdings, max levels, OR, no memory
**Spec:** `HOLD-050`–`HOLD-055`, `HOLD-045`; **RC1.0:** `:962–:974`, `:1328` (Example 4 "Two Archives, one kind of Scribe").
**Given** holdings A and B both produce `Scribe` (printed Lore 1); A enhanced to Lore 2; a Scribe controlled by the Troupe; B left at printed profile; also a *Culvert Runner* (Stealth 1 OR Lockwork 1) and a holding upgraded to offer Lockwork 2.
**When** compute `grogApplicableProfile`.
**Then** the Scribe offers Lore 2 (max of A=2, B=1) — both holdings apply; Culvert Runner offers Stealth 1 OR Lockwork 2; contribution chooses exactly one mode at allocation and freezes it; levels never sum.
**Variant:** A leaves play → profile drops to printed Lore 1 immediately (B offers no more); no memory of earlier level; no source link exists to clear.

### HOLD-V08 — Holding leaves play: profile stops, grogs keep state
**Spec:** `HOLD-063`; **RC1.0:** `:974`, `:885`.
**Given** enhanced Archive A with grogs and a used marker; A discarded for covenant space.
**When** A leaves play.
**Then** A's profile stops applying; all surviving Scribes re-read printed + remaining applying profiles; grogs keep identity/faction/keyword/Willing Hand choice/used marker; A's marker freed; a new same-name holding starts at its printed profile and adds nothing until enhanced.

### HOLD-V09 — Temporary vs permanent holding departure; Secure destroys
**Spec:** `HOLD-011`, `HOLD-012`, `HOLD-060`; **RC1.0:** `:948–:950`, `:845`, `:885`.
**Given** a zone with a temporary muster holding, a permanent World holding, and a Secured target's holdings.
**When** (a) the zone's Situation departs without Secure; (b) a target is Secured.
**Then** (a) temporary holding stops existing; permanent holding moves to reserve (keeps profile state); `HoldingRemoved`/`HoldingMoved`; (b) every World holding in the Secured zone is destroyed before survivors move to reserve; attachments discarded per Secure cleanup.

### HOLD-V10 — Escalation arrivals repeat on advance; nothing on backward move; catch-up
**Spec:** `HOLD-071`–`HOLD-074`; **RC1.0:** `:1012–:1017`, `:1042`.
**Given** a Situation at II whose II entry is one grog and whose III entry is one grog; it advances to III; later the World Steers it back to II; next Dawn it drifts to III again; separately a starting Situation dealt at III.
**When** arrivals resolve.
**Then** first III advance: `ArrivalResolved` at III; Steer to II: no arrival; next Dawn drift to III: arrival resolves **again** (new grog if capacity); a Situation that stays at its final position at Dawn gets none; a Situation entering at III resolves I, II, III entries in track order.
**Negative:** backward move MUST NOT emit `ArrivalResolved` (even though it changes the panel).

### HOLD-V11 — Arrival kinds, faction defaults, muster point, capacity
**Spec:** `HOLD-070`–`HOLD-075`; **RC1.0:** `:1019–:1022`, `:1028`, `:1797`.
**Given** a Failing-Market Situation with entry `its muster point` at I and `a grog of the Failing Market` at III; a Hunt Situation with a grog entry.
**When** entries resolve.
**Then** muster point creates *The Counting House* as a temporary holding (no holding slot conflict); faction grog uses the muster-point row profile (`Debt Collector`, `keyword: Crime`, **not** Account-Caller); a Hunt arrival is a `Hob` with Ethereal; no holding/source link created for grog entries; if support/holding/power slot is full, the entry is not created (`outcome:'capacityBlocked'`); specialist/power entries are face up because the public entry names them.

### HOLD-V12 — Rewards: Secured gain, World-concluded placement, sacrifice interaction
**Spec:** `HOLD-080`–`HOLD-084`; **RC1.0:** `:1035–:1038`, `:845–:850`, `:866`.
**Given** a Situation printing a reward holding; (a) Troupe Secures with covenant space; (b) Troupe Secures at a full covenant and declines to discard; (c) World-concluded with one surviving empty zone; (d) World-concluded with no empty zone; (e) a permanent reward gained this Aftermath and its Situation then sacrificed.
**When** Aftermath resolves.
**Then** (a) Troupe gains token at covenant `HoldingGained`, no grog; (b) reward lost, no holding created; (c) World gains permanent holding in that zone; (d) holding placed in reserve; (e) reward holding goes to reserve at sacrifice (not destroyed by the sacrifice).

### HOLD-V13 — Role orthogonality and data contract
**Spec:** `HOLD-001`–`HOLD-003`, `SPEC-GAP-HOLD-01`; **RC1.0:** `:954`, `:1795–:1830`.
**Given** definition *The Bailiff's Muster Hall* gained as a World-concluded reward; the data manifest of 28 holdings.
**When** the state is created / manifest validated.
**Then** holding has `lifetime='permanent'`, `provenance='reward'`, `isMusterPoint=true` simultaneously; a `role` enum is NOT used (spec gap); manifest validates 13 World + 15 Troupe, 8 muster rows first, 1 reward-only (*Moneylenders' Row*), 4 *Establish a Holding* set; each faction has ≥1 muster entry.

### HOLD-V14 — Hire price and Lucky Stranger rules
**Spec:** `HOLD-020`, `HOLD-023`; **RC1.0:** `:994`, `:1820`.
**Given** *Luck Borrowed at the Fair* (hire 1) and a *Cheap 1* grog profile; a Lucky Stranger allocated for the first time.
**When** Hire; then allocate the Stranger as external source; then allocate another Lucky Stranger later in the game.
**Then** Hire costs the printed 1 (grog Cheap does not reduce Hire price); first allocation records 1 World point once per game outside the income cap (`LuckyStrangerPointRecorded`); later Lucky Strangers never re-record; no per-holding flag.

---

## C. Intel, keyword and attachment vectors

### INTEL-V01 — Intel gain cap and per-Situation storage
**Spec:** `INTEL-001`, `INTEL-002`; **RC1.0:** `:815`, `:422`.
**Given** Situation with Intel 1; Troupe has a creature with effort, Day action.
**When** Day Reconnoitre choosing `gainIntel`.
**Then** Intel 1→2; effort spent; `ReconnoitreRecorded`, `IntelGained`; second gain attempt at 2 → `ILLEGAL_COMMAND` (Reconnoitre needs at least one available mode; no-cap gain not allowed) — or if allowed as a no-op, Intel stays 2 and no event; spec chooses illegal (`SPEC-GAP-HOLD-05` integration note).

### INTEL-V02 — The three Intel windows
**Spec:** `INTEL-003`; **RC1.0:** `:804–:807`, `:400`, `:450`, `:570`.
**Given** Troupe 1 Intel at a face-down-item Situation; an attempt at step 1b; a Dusk before declaring; a Day turn (including a forced pass).
**When** `INTEL_REVEAL`/step-1b reveal in each.
**Then** legal at Day-turn start (any live Situation), Dusk (any live Situation), step 1b (active Situation only); illegal mid-Day-action, during Night outside step 1b, or in Aftermath (`WRONG_PHASE`/`ILLEGAL_COMMAND`). A forced pass still opens the Day-turn window (`:400`).

### INTEL-V03 — Intel spend reveals a creature; identity becomes public
**Spec:** `INTEL-004`–`INTEL-006`; **RC1.0:** `:810`, `:821`.
**Given** face-down World specialist at Dusk with 1 Intel there; Troupe spends.
**When** `INTEL_REVEAL {situationId, targetId}`.
**Then** Intel 0; `IntelSpent`, `ItemRevealed{identity}`; creature `face='up'` permanently; identity PUB for both seats; no requirement/cost/specialist effect (`:819`).
**Variant:** target Plan → identity known but Plan stays `faceDown`/`placed` (`INTEL-V04`).

### INTEL-V04 — Plan reveal semantics; unbound Plans cannot be revealed
**Spec:** `INTEL-005`, `INTEL-008`; **RC1.0:** `:810`, `:813`, `:821`, `:409`.
**Given** a placed Plan (face down) at a Situation; an unbound Plan elsewhere; 1 Intel.
**When** reveal the placed Plan; attempt to reveal the unbound Plan.
**Then** placed Plan keeps `face:'down'` and `knownIdentity=true`; identity known through recovery/unbinding; if later Reclaimed to hand it stays face up beside the hand and still counts in hand; unbound Plan cannot be newly revealed (`ILLEGAL_TARGET`, no Intel spent).

### INTEL-V05 — Intel spend requires a face-down item; Reconnoitre ordering
**Spec:** `INTEL-004`, `INTEL-007`; **RC1.0:** `:811`, `:489`, `:2343`.
**Given** a Situation with 2 Intel but nothing face down; separately a face-down item whose Drive (reveal-watch) will reveal it when the Reconnoitre event is recorded.
**When** (a) attempt Intel spend where nothing is face down; (b) Day/Night Reconnoitre declared to reveal that item.
**Then** (a) `ILLEGAL_TARGET` ("Intel can't be spent there"), no Intel spent; (b) pay effort → `ReconnoitreRecorded` → Drives/breaks → then declared gain/reveal; if the item was already revealed by the Drive, no further reveal/retarget/refund of effort.

### INTEL-V06 — Reveal channels and their costs
**Spec:** `INTEL-006`; **RC1.0:** `:817`, `:1511–:1513`, `:1493–:1495`, `:1677–:1679`, `:537`.
**Given** Day *Word from Both Banks* (2 different Situations, each ≥1 face-down item); Reply *Names Written Before Nightfall* on a Reconnoitre declared to gain Intel; Day *Transfer Preparations*; a Plan invocation.
**Then** Word reveals two named items in chosen order, resolving immediate consequences before the second, spending no Intel; Names Written reveals a named placed Plan at the active Situation after the Reconnoitre gain; Transfer Preparations reveals the moved Plan, unbinds then re-places it face down with identity known; invocation reveals the invoked Plan; only Intel spends Intel; the others spend their own action/card window.

### INTEL-V07 — Visibility/leak matrix (public vs private)
**Spec:** `INTEL-009`, `INTEL-010`, `architecture.md` §3; **RC1.0:** `:825–:827`, `:798`.
**Given** a state with a face-down power, a hidden specialist identity, a prepared Plan, hands and deck order.
**When** `project(state,'troupe')` and `project(state,'world')`.
**Then** both projections contain: position/zone/face-down pieces' type+markers, power Strain/used/drive markers, Intel counts, holdings/profiles; Troupe projection lacks hidden identities; World projection may include its own recorded hidden identities (per `DEC-CRE-01`); neither projection contains hands of the other seat, deck order, or private Plan identities; error payloads contain no hidden values (`protocol.md` §5/§7); reveal atomically makes the field public for both later snapshots.

### INTEL-V08 — Ethereal keyword boundaries
**Spec:** `INTEL-102` (Ethereal), `CRE-055`; **RC1.0:** `:1062`, `:1834`, `:2371`.
**Given** *The Reed-Crowned Guest* (Ethereal power token) with Drive fired by Reconnoitre; later its paid intervention; separate a reveal-only and a carried-only case.
**When** each use occurs.
**Then** Reconnoitre-fired Drive does not consume it; first **paid intervention** consumes it (`EtherealPieceConsumed`), stays in play until attempt close, then removed; reveal/carry/Drive are not use; cancelled/suppressed use still consumes; a World power can still break before cleanup; a carried grog destroyed by overrun is not removed a second time.

### INTEL-V09 — Potent, Cheap/Costly and the payment-order algorithm
**Spec:** `INTEL-102`–`INTEL-104`; **RC1.0:** `:1068–:1070`, `:1082–:1084`, `:1694–:1699`.
**Given** host with *Trick Cane* (Potent 2) and its own printed +1; a payment with two Cheap 1 sources and one Costly 1; a printed-cost-2 hand Plan under global Costly 1.
**When** resolve each payment/modifier.
**Then** Potent: highest simultaneous N replaces printed +1 (not additive), cap 3; Plans/Complicate never Potent; payment: largest Cheap + largest Costly applied once each, clamp at 0, single payment; hand surcharge Costly 1 once/night; words never change responses/effort/Day actions; paid amounts unaffected by later modifier changes.

### INTEL-V10 — Barred (tools) does not bar creatures or suppress
**Spec:** `INTEL-102` (Barred); **RC1.0:** `:1067`, `:1708–:1709`, `:2127` (Court panel).
**Given** *Writ of Personal Attendance* attached at a live Situation; Troupe carries a tool and a grog; a creature with a matching capability could lead/assist.
**When** an Approach stage Challenge at that Situation final allocation.
**Then** tools (and carried grogs, which count as tools) cannot contribute; creatures may still lead/assist; this is Barred, not suppression or an intervention; Barred does not apply at Undertaking/Securing/anchors.

### INTEL-V11 — Keyword data contract and module-only data
**Spec:** `INTEL-100`, `INTEL-101`, `INTEL-105`, `INTEL-106`, `SPEC-GAP-HOLD-07`; **RC1.0:** `:1056`, `:1074`, `:1078`, `:2405`.
**Given** card/profile JSON and panel data.
**When** build validation runs.
**Then** every keyword validates against the known `KeywordSpec`/`NameableLabel` set; grog profiles have ≤1 keyword; no `trait` field exists; Bound/Fragile are lifecycle rules not extra grog keywords; no base-pool panel grants **Engineering** (module not included); *Arcane* is granted by base-pool panels only where printed; *Practical Deputy*'s Engineering alternative is flag `moduleOnly:true` and unreachable in base data; panel keyword effects expire with the panel.

### INTEL-V12 — Attachments: deploy, follow, break, secure, removal
**Spec:** `HOLD-100`–`HOLD-105`; **RC1.0:** `:1086–:1096`, `:2383–:2390`, `:1694–:1709`.
**Given** *Trick Cane* in hand, a legal face-up creature host, 2 Supplies + Day action; later the host power breaks; later the situation is Secured; separately a Disperse targeting only the Cane.
**When** Deploy attachment; resolvents.
**Then** deploy pays 2 + action, `AttachmentDeployed`, no slot use, always face up; when the host breaks the attachment stays attached and in play; Secure discards attachments on the Situation and assigned creatures before survivors move (visiting party attachments travel home); Disperse of the attachment alone leaves the host; if the host leaves play, attachment is discarded exactly once.

### INTEL-V13 — Standing Arrangements host-choice and effect
**Spec:** `HOLD-100`, `HOLD-105`; **RC1.0:** `:1697–:1699`, `:1084`.
**Given** *Standing Arrangements* (Unique) in hand; a live Failing-Market Situation; separately no Failing-Market Situation live; a local World grog intervention with 1 Supply price.
**When** attach; later attach when none live; pay a grog intervention in the zone.
**Then** first attaches only to the Failing-Market live Situation; when none is live it may attach to any live Situation; the choice is checked when attaching and later board changes never detach it; while attached, grog intervention Supply payments in that zone are Cheap 1 (response and once-per-night still required); the response is unchanged (`:1084`).

### INTEL-V14 — Faction/domain/detail data and inheritance
**Spec:** `HOLD-130`–`HOLD-133`; **RC1.0:** `:915–:933`, `:1864`, `:1830`.
**Given** Situation definitions with faction/domain/detail/escalation/rewards; a World grog created by Hire; an escalation grog of the Situation's faction; a World specialist Recruited regardless of holding faction.
**When** definitions are validated and tokens created.
**Then** every Situation has exactly one known faction/domain/detail; every World piece has a faction (printed or creator's: Hire→holding faction, escalation→Situation faction, Recruit→profile faction); Troupe holdings/creatures have no faction (nullable); `supernatural = domain != Mundane`; detail does not imply domain; faction/domain/detail grant no rules; each faction has ≥1 muster arrival; printed-entry budgets hold per tier.

---

## D. RC1.0 rulings coverage (in this domain)

| RC1.0 ruling | Vectors |
|---|---|
| Decision 1 — hidden-entry policy (named public entry face up; opening/Recruit/hand-Deploy may hide) | `CRE-V18`, `INTEL-V07` |
| Decision 2 — Unique card/token identity and deploy-onto-copy | `CRE-V16`, `CRE-V17` |
| Decision 3 — optional module not included; Engineering module-only; Arcane base | `INTEL-V11` |
| Decision 4 — *Transfer Preparations* face down with identity known | `INTEL-V06`, `INTEL-V03` |
| Decision 5 — canonical lexicon (keyword/tag, placed/unbound, Ethereal piece, recorded points) | `INTEL-V04`, `INTEL-V11`, `HOLD-V08` |
| Decision 6 — decline still gives responses for containment | `CRE-V14` |
| Decision 6 — no-op actions resolve | `CRE-V04`, `CRE-V14` |
| Decision 6 — Stun does not block an unassigned assistant | `CRE-V20` |
| Decision 6 — summoning includes the reserve; repeated summons in one arrival step resolve once | `CRE-V17` |
| Decision 6 — reward holdings follow a sacrificed Situation to reserve | `HOLD-V12` |
| Decision 6 — recovery destinations must be live (holding recovery) | `HOLD-V09`, `HOLD-V12` |
| Decision 9 — repeatable Steer and repeating arrivals intended; named-profile grog model | `HOLD-V10`, `HOLD-V07` |
| Worked Example 4 — break lifts applied suppression | `CRE-V09` |
| Worked Example 4 — anchor's target breaks first | `CRE-V12` |
| Worked Example 4 — cancelled Ethereal intervention still consumes (incl. 0 Supplies) | `CRE-V21` |
| Worked Example 4 — reread current panel after a break | `CRE-V23` |
| Worked Example 4 — same Guard grows / two Archives | `HOLD-V05`, `HOLD-V07` |

---

## E. Coverage note

**Covered by this file:** all RC1.0 rules in chapters 6–9 and 11–13 that are creature/holding/Intel/tag-bound: effort/fatigue interfaces, power activation/prices/Drives/compulsory events/break/containment/anchor/Unique/summoning/hidden entry/Stun; Hire/Recruit/Enhance/profiles/Willing Hand/roles/departures/recovery/rewards/escalation arrivals; Intel windows/channels/reveal semantics/visibility; keyword table/payment order/panel keywords; attached permanents and cleanup; faction/domain/detail data.
**Not covered here (owned elsewhere):** scoring ledger/Aftermath pipeline (`AFT-…`), Situation tracks/panels/seals/Steer positioning (`SIT-…`/`CORE-…`), Challenge route/requirement maths and ending hierarchy (`NIGHT-…`), card-data extraction/counts (`DATA-…`/`REF`), client rendering/redaction UX (`CLIENT-…`/`API-…`). Vectors that cross those boundaries assert only the WS2-owned portion and the emitted event ordering.
**Fixture note:** every "Given" state is constructible from setup + a short scripted sequence; no vector depends on RNG beyond the seed. Engine tests MUST assert both `events` order and the final state hash (replay determinism, `architecture.md` §3).
**Open spec gaps affecting vectors:** `SPEC-GAP-CRE-01` (no "Enfeeble" term; Stun only), `SPEC-GAP-CRE-02`/`SPEC-GAP-INTEL-03` (hidden-identity visibility owner vs SRV), `SPEC-GAP-CRE-03`/`SPEC-GAP-HOLD-05` (protocol command surface: DayAction kinds, Aftermath discharge, Intel windows, copy-deploy), `SPEC-GAP-CRE-04` (`ItemRevealed` vs `IntelRevealed`), `SPEC-GAP-HOLD-01`/`02`/`03` (holding role enum, provenance naming, grog fields), `SPEC-GAP-HOLD-04`/`SPEC-GAP-CRE-07` (repeat arrivals vs `escalatedArrivalsResolved`), `SPEC-GAP-HOLD-06` (covenant-full discard choice), `SPEC-GAP-HOLD-07` (Keyword type + module flag), `SPEC-GAP-HOLD-08` (attachment operations/events). Vectors that assert the recommended defaults are marked `DEC-…` in their Spec line and MUST be re-run if the Lead changes a decision.
