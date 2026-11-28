# Creatures, powers, specialists and grogs — RC1.0 implementation spec

**Status:** v0.1 (WS2/S7) · owner: analyst-creatures · task: task-10
**Source of truth:** RC1.0 `manual.md` / `manual2.md` (frozen; cited `manual.md:LINE`). Companion files: `systems/PLAN.md`, `README.md`, `architecture.md`, `domain-model.md`, `protocol.md`, `effect-dsl.md`. Related WS2 spec: `holdings-intel-tags.md`; vectors: `testing/vectors/creatures-holdings.md`.
**Normative language:** MUST / MUST NOT / MAY (RFC 2119). Field names are `camelCase`; events past tense; visibility tags `PUB`, `PRIV:<seat>`, `SRV` per `domain-model.md` §9. IDs: `CRE-###`, `DEC-CRE-##`, `SPEC-GAP-CRE-##`.

---

## 1. Entity model — the six creature state machines

**CRE-001 (RC1.0 `:903–:909`, `:725–:727`, `:774–:776`, `:990–:1006`).** A **creature** is exactly one of three types — `power`, `specialist`, `grog` — and each type has two distinct seat variants (Troupe, World). There is no fourth type; **crew** is the collective noun for a player's creatures (`:903`, Glossary `:2435`). The engine MUST model six machines with the shared types in `domain-model.md` §5 and the differences below.

| Machine | definitionId source | Effort | Capabilities | Unique lifecycle state |
|---|---|---|---|---|
| Troupe power (`Aelia`) | crew card | printed, 0–2 | printed | person; Fatigue; no Strain/Drive/anchor |
| World power | World deck card or token profile | none | none | `strain 0–3`, `broken`, `used`, `driveFired`, `obstruction`, face, Unique, intervention, Drive, anchor |
| Troupe specialist (five) | crew card | printed, 0–2 | printed | person; Fatigue; no anchor |
| World specialist | specialist token definition | none | none | `assignedTo`, `used`, face, intervention (`:776–:780`) |
| Troupe grog | holding `Creates` profile | none | profile contribution (1) | `carried`, `used`, Fragile, Willing Hand choice, no anchor |
| World grog | holding `Creates` profile or arrival | none | none (intervention only) | `boundTo`, `used`, face, local intervention, rule-supplied anchor (`:990–:996`) |

**CRE-002.** Troupe starting creatures (six cards) are `person`s: only they have printed effort, can join the party, lead, assist, Push, take Fatigue (`:910`, Glossary `:2488`). World creatures and grogs MUST NOT gain effort (`:910`).

**CRE-003.** A card and a token of the same permanent type follow the same rules (`:283`); a token that leaves play stops existing, a card goes to its owner's discard pile unless a rule sends it elsewhere (`:279–:282`).

**CRE-004 (visibility).** Permanent face, zone, assignment, markers, Strain and attached permanents are PUB; a face-down World creature's **identity** is not (see `CRE-040`). Both players have full definitions of all cards (`:825`), so only the chosen identity is private.

---

## 2. Effort and capability model

**CRE-010 (effort as a per-creature resource).** `printedEffort` is a profile field: the six starting Troupe creatures have 2 (`:1414–:1423`); nothing else has printed effort. Runtime state: `availableEffort: 0..2` per Troupe starting creature; `reservedEffort` lives only inside an `AttemptState` (`domain-model.md` §6). Effort is never a player-level pool (`:910`).

**CRE-011 (Dawn restoration).** At Dawn: set `availableEffort = 2`, or `1` if the creature is fatigued, **if lower**; never reduce (`:389–:390`, `:715`). First Dawn: starting creatures begin at 0 effort and are raised to 2 (`:176`, `:2555`).

**CRE-012 (spending).** Effort may be spent only from `availableEffort > 0` and only by legal actions: Day Reconnoitre/Distil/Disperse/leader reservation; Night leader reservation, Reconnoitre, Regroup. A creature that is Stunned cannot spend (`:698`). Effort spent during Day is not restored before Night; only Rest restores it (`:443`).

**CRE-013 (restoration sources, RC1.0 consolidation).** `Rest` (Troupe Day action, 1 Supply): choose a creature with printed effort, remove any Fatigue and restore 1 effort up to 2 (`:424`, `:715`). `Regroup` (Night action): committed person, restore 1 up to 2, but only up to 1 while fatigued (`:477`, `:715`). Receiving effort does not end Stun (`:699`). No other restoration exists except printed effects (e.g. *Take My Place at the Winch* `:1497`).

**CRE-014 (Fatigue interaction).** Fatigued = has a Fatigue marker, either side (`:708–:713`). A fatigued person cannot Push (`:631`); Dawn caps effort at 1 but never reduces; Fatigue ageing/removal is chapter 6/10 (CORE/AFT scope) and the engine MUST keep the `new|old` side (`:710–:713`).

**CRE-015 (capabilities).** Six capabilities `Lockwork|Stealth|Influence|Force|Lore|Magic`, each printed at level 0–3 (`:338`, `:349–:358`). A Troupe creature's contribution is one chosen capability it prints (`:628`). World creatures have no own capabilities: specialists/grog interventions modify attempts by printed rules. Grog contribution comes from its **applicable profile** (`HOLD-050`), one capability at its level, frozen at final allocation (`:628`, `:970`, `:1001`).

**CRE-016 (person-targeted effects).** Effects that name a "person"/"committed person" target only creatures with printed effort (`Glossary:2488`); the engine MUST expose `isPerson(creature)`.

---

## 3. Placement, assignment, slots and capacity (interfaces to CORE/SIT)

**CRE-030 (zone contract, RC1.0 `:262–:273`, `:986–:988`).** A live Situation's zone holds: the Situation; **≤1 World power** in `powerSlot`; **≤4 World support places** shared by World specialists + World grogs; **≤1 World holding**; attached permanents on the Situation; placed Plans; 0–2 Troupe Intel; seals. The reserve is the World's public holding area for powers/specialists/permanent holdings not assigned to a Situation (`:273`); reserve permanents are always face up, have no abilities, fire no Drives, and keep Strain/broken/used markers (`:273`).

**CRE-031 (assignment values).**
- World power: `assignedTo: situationId | 'reserve'` (a live zone's `powerSlot` or reserve).
- World specialist: `assignedTo: situationId | 'reserve'` (zone support or reserve, `:776`).
- World grog: `boundTo: situationId` (it is Bound; never relocates, `:995`).
- Troupe grog: `carried` flag and covenant waiting; Troupe creatures: `party`/`home` per Dusk commit (`:451–:456`).

**CRE-032 (capacity predicates; MUST be used by every creator).**
- `canEnterPowerSlot(situationId)` = `zone.powerSlot == null` (or a permitted copy replacement, `CRE-091`).
- `canEnterSupport(situationId)` = `zone.support.length < 4` (World specialists/grogs share; powers never use support, `:986–:988`).
- `canEnterHolding(situationId)` = `zone.holding == null` (`HOLD-0xx`).
- Visits/carried items never occupy World slots (`:271`).

**CRE-033 (movement matrix).**

| Move | Applies to | Trigger | State rules |
|---|---|---|---|
| Relocate | power/specialist | World Day action, printed price | keep controller, Strain, broken, markers, attachments, face; destination needs room; Bound grog illegal (`:433`) |
| Summon | power only | escalation arrival naming an in-play/reserve power | see `CRE-093`; slot must be free or nothing arrives (`:1026–:1028`) |
| Recovery | reserved power/specialist/permanent holding | Dawn after departure | free, all at once, zone capacity applies (`:888–:892`) |
| Break retreat | the power's Situation | break (`CRE-071`) | position −1, min I (`:751`) |
| Departure | all pieces in zone | Situation departs | see `CRE-075`/`HOLD-060` |
| Return home | visiting Troupe creatures | end of Night | home; attachments travel (`:2388`) |

**CRE-034.** Movement of any creature/attachment MUST NOT replay earlier events or Drives (`:745` "Relocation does not replay earlier events"; `:1631`). A Drive watches only events recorded after the piece's arrival at that Situation.

**CRE-035 (reserve abilities).** Reserve permanents have no abilities and no Drives; their `strain/broken/used/driveFired/attachments` are preserved (`:273`). Any action that requires a piece to have abilities (Hire, intervention, Drive) is illegal while it is in reserve.

**CRE-036.** Assignment is PUB. A face-down creature's assignment is public like every marker (`:798`).

---

## 4. Entry routes, face and hidden identity

**CRE-040 (entry route table).** Every World creature enters through exactly one route; the route determines what is announced, the default face, and identity privacy (`:790–:796`, `:170–:173`, `:436`, `:942`, `:1019–:1022`).

| Route | Who/trigger | Cost | Default face | Identity announced? |
|---|---|---|---|---|
| Opening placement | Setup, World places up to 3 specialists | free | up **or** down (profile private) | no (private profile) |
| Recruit | World Day action at a zone holding a World holding | 2 Supplies + action; Cheap 1 for The Loud Alderman at a Common Opinion Situation (`:1747`) | up **or** down (profile private) | no |
| Deploy power from hand | World Day action | printed card cost + action | up **or** down (card private) | no |
| Hire grog | either player's Day action from a holding | holding hire price + action | **up** | yes — public holding/profile → **named public entry** |
| Escalation arrival | Situation reaches a position | free | **up** | yes — arrival names profile/power → **named public entry** |
| Seed power | Setup | free | up | yes (public) |
| Recovery | Dawn after departure | free | up | permanent, already known |
| Summon | escalation arrival naming an existing power | free | existing face preserved, revealed if down | yes |
| Printed card effect | as printed | as printed | as printed/default up | per print |

A **named public entry** — an escalation arrival naming a power or specialist, or Hire from a public holding with a known grog profile — MUST enter face up (`:790`, `:794`). Choosing face down cannot conceal an identity already known to both players (`:794`).

**CRE-041 (announcement payload).** On any entry the acting player MUST announce: the action/effect (`entrySource`), the destination, creature type, payment including price modifiers, and any printed choice **other than** the hidden identity (`:792`). For face-down opening/Recruit/reclaimed-hidden effects the profile/card is chosen privately; for a face-down power Deployed from hand the card is not named (`:792`).

**CRE-042 (hidden identity record).** On face-down entry the owner chooses a legal profile and records it once, fixed for the token's life: `identity: definitionId` stored `SRV` and shown to the owning `PRIV:<seat>`; the physical slip/proxy is the table representation (`:796`). The engine MUST expose `hiddenIdentity` only to the owning seat while `face == 'down'`; a reveal converts it to PUB atomically.

**CRE-043 (reveal triggers — automatic).** A face-down World creature is revealed immediately when: it activates (`:517`), its Drive fires (revealed before Strain is added, `:742`), it breaks (`:750`), a Troupe reveal chooses it (`:798`), or it enters the reserve / leaves play (`:798`). Once revealed it stays face up (`:798`). A known identity never becomes unknown through movement or a face-down marker (`:798`).

**CRE-044 (relocate/summon face).** Relocate keeps the face (`:433`, `:798`); summoning reveals a face-down power as it moves (`:1026`); recovery places face up (reserve always face up, `:273`).

**CRE-045 (preconditions using face).** Work an anchor requires a **face-up** target (`:758`, `:1103`); Intel/Reconnoitre may reveal face-down items (`INTEL-0xx`); the World may activate a face-down power after revealing it as chosen (`:517`).

**CRE-046 (hidden identity & Unique).** Unique checks operate on `rulesName` including hidden identities (server knows all; `CRE-090`). No client receives another seat's hidden identity before reveal (`architecture.md` §3).

**CRE-047 (invariants).** `face == 'down'` only for World creatures and placed Plans (never Troupe creatures/holdings/Situations, `:284`); `face == 'down'` requires `hiddenIdentity` for the owner; a named public entry MUST be `face='up'` at creation (domain-model.md §10 invariant 7).

---

## 5. World interventions — canonical price table and resolution

**CRE-050 (one intervention per attempt).** On each stage Challenge or Work-anchor attempt the World spends **at most one response on exactly one** eligible source (`:515–:522`, `:528`). The World has **3 responses per Night**, granted at Dusk (`:457`), even if the Troupe declined. An intervention must be legal against the declared action and route when invoked (`:528`); an intervention that would not legally change the attempt is illegal ("You can't buy a modifier that would have no effect just to trigger a Drive", `:528`).

**CRE-051 (CANONICAL PRICE TABLE — normatively referenced by `effect-dsl.md` §4).** Every intervention costs **1 response**; the Supply/other costs are per source. Plan-levels are paid at invocation once, with the single largest applicable Cheap and largest applicable Costly applied once each in this order (`:524`, `:1082`; `HOLD-1xx` payment order).

| # | Source | Window/eligibility | Response | Supplies | Other costs | Limits |
|---|---|---|---|---|---|---|
| 1 | World power activation | local: active Situation's unbroken power, not used this Night; printed window may narrow | 1 | safe **2**, or Overdrive **1** | Overdrive adds **+1 Strain** | Overdrive legal only at Strain 0–1; once/Night; mark used (`:731–:735`, `:517`) |
| 2 | World specialist activation | local: assigned to active Situation, unused; follow printed window | 1 | printed price (normally 1; some 2) | mark used; Ethereal consumes | once/Night; named targets fixed at invocation (`:776–:780`) |
| 3 | Local World grog | local, once/Night | 1 | **1** (Cheap may reduce; 0 allowed) | mark used; Ethereal consumes | raise one existing clause +1 (Potent: +N, cap 3); must change requirement; cannot add capability/affect an anchor (`:990–:994`) |
| 4 | Complicate | any Challenge/anchor attempt | 1 | **2** | — | raise one existing requirement +1, cap 3; must change it; cannot add a capability (`:522`) |
| 5 | Invoke prepared Plan placed at the active Situation | its printed Night window | 1 | **0** (prepaid) | Plan's own effect; may consume Ethereal | holds until attempt close; may be cancelled (`:518`) |
| 6 | Play Plan from hand | its printed Night window | 1 | printed price **+ Costly 1** hand-play surcharge | Plan's own effect | **at most once per Night** (`:519`, `:1082`) |

Notes: Cheap/Costly apply to the *Supplies* number only (never responses/effort/Day actions, `:1082`); "stop at 0" means a payment cannot become negative (`:1082`); Overdrive's Strain is not a Supply cost and is not reduced by Cheap. Prepared/hand Plan invocation reveals the Plan and records its invocation (and Cast if spell) before its effects resolve (`CRE-062`, appendix `:2345`). A Plan played from hand is placed at the active Situation for that use (`:519`, Plan lifetime `:2493`).

**CRE-052 (resolution algorithm — Challenge/Work-anchor step 2, MUST).**
1. Validate phase/step (`CHALLENGE_STEP`/`WORK_ANCHOR_STEP` step 2), seat = world, response > 0, at most one intervention this attempt, source legal for the declared action/route/mode.
2. Validate source-specific costs and modifiers: target power unbroken/unused; specialist assigned to active Situation/unused/window; grog local/used; Complicate would legally change a requirement; Plan prepared-at-Situation or in hand with printed window; at least one required named target legal at invocation.
3. Determine payment: compute Supplies from printed/chosen price, apply largest Cheap and largest Costly once each, clamp at 0; deduct response + Supplies; mark `used` on the activating power/specialist/grog; mark Ethereal source consumed for attempt-close cleanup (`:573`, `:1019`, `Ethereal` appendix `:2369`).
4. Record event order: `InterventionInvoked` (public: source type refs, price paid, target refs where public) → if Plan: record invocation and, for spell, `CastRecorded` (public) and Plan reveal (`PlanIdentityRevealed` if it was unknown and the invocation reveals it); then the Plan's Troupe-reveal if the invoker is Troupe? *(World invocations reveal the World's Plan: identity of a prepared Plan becomes known/public at invocation.)*
5. Resolve the **compulsory chain**: any Drives/breaks triggered by the invocation (World Plan invoked / spell Cast / any recorded event) per `CRE-060`, before any following choice or step (`:574`, appendix `:2345`).
6. If the effect prints a forced public choice (e.g. *The River Keeps Its Price*, *Shelter on Their Terms*), enter **step 2b** (`CRE-057`).
7. Hold the effect `pending` (store `InterventionState {sourceRef, effectProgramId, namedTargets, chosenPayment, pendingStatus:'pending'}`) until step 4 (`:575`).
8. Emit `InterventionPending`/or reuse `InterventionInvoked` with `pending:true`; on step 4 apply unless cancelled (`:584–:586`).
9. Illegal attempts MUST fail atomically with `ILLEGAL_COMMAND`/`INSUFFICIENT_RESOURCE` and a rule ID; no costs are paid, no markers set (`protocol.md` §7).

**CRE-053 (source-specific legality details).**
- Power: one per Night, local, used marker blocks re-use; safe/Overdrive choice made at invocation (`:731–:735`).
- Specialist: assignment = active Situation; printed window may be narrower (Approach/Undertaking/Securing/existing clause etc.); "must legally change the declared requirements unless its printed effect instead restricts or suppresses a source, or changes Supplies" (`:778`).
- World grog: may only *raise one existing clause* by 1 (+Potent), cannot add a capability, cannot affect an anchor (`:993`); a grog definition may narrow eligible capabilities or print Cheap/Potent/Ethereal (`:994`).
- Complicate: `:522`.
- Plans: `:518–:519`, `:526–:539`.

**CRE-054 (modifier-application rules on read).** Requirement-changing interventions last for the attempt; at step 4 and whenever requirements are re-read the engine MUST follow the appendix order: re-read the declared route from the current panel; keep the originally named capabilities/targets; re-check printed eligibility against the current requirements; apply the surviving change once within clause/level limits; if a named clause is missing/condition fails the modifier does nothing on this read (no new target, refund, or reset). Never apply a transformation to its own already-changed result (`:2352–:2357`, specific cards `:2361–:2365`). Final check uses current requirements vs frozen sources (`:607`).

**CRE-055 (Ethereal source consumption).** The first **paid intervention** or **committed contribution** consumes an Ethereal piece; mark consumed, keep in play until attempt close even if cancelled or suppressed; reveal/carry/declaration/compulsory Drive are not use; a consumed source gains no second use; cleanup removes it at attempt close (or early Prevent/Negate) after outcome resolution (`:1062`, `:2369–:2379`). "Paid" includes an intervention discounted to 0 Supplies: the response/element cost was paid (RC1.0 Example `:1304`: "the Hob pays no Supply, but still spends its response and is consumed"). DECISION `DEC-CRE-07`.

**CRE-056 (cancellation).** A cancellation Reply stops the intervention's effect but never refunds costs, the used marker, a consumed Ethereal, a Cast or a placement (`:539`, `:582`, `:735`). A cancelled intervention still triggers Drives it already recorded (recorded event, not outcome, `:744`).

**CRE-057 (step 2b — forced public choices).** If the surviving intervention prints a forced public choice, the Troupe resolves that choice **after** invocation Drives/breaks and **before** its Reply (`:556–:557`, `:577`, `:1633–:1641`). Store the choice in AttemptState (`forcedChoice`), fixed and public; its effects stay pending until step 4 where applicable (`:1635–:1641`).

**CRE-058 (intervention events).** Single canonical events: `InterventionInvoked {sourceType, sourceId, situationId, payment:{response,supplies,strain?}, planId?, namedTargets?, forcedChoice?}`, `InterventionCancelled`, `InterventionApplied`, `PlanInvoked` (protocol `InterventionInvoked` family), `CastRecorded`. All PUB except hidden identities inside `namedTargets` if a target is face down — a face-down target is named by ref id only (protocol §3).

**CRE-059 (authority + determinism).** The engine MUST resolve the whole intervention transaction (validate→pay→drive chain→pending) in one `reduce` call; no client-side payment computation is authoritative. Legal-command descriptors must expose every legal (source, payment) pair and every required target choice.

---

## 6. Drives and compulsory-event ordering

**CRE-060 (Drive state).** Each World power definition carries one `drive` trigger description; `PowerState.driveFired:boolean` is per-cycle (`:739`). When the Drive's recorded event happens **at the power's own Situation** while the power is `unbroken` and `!driveFired`: emit `DriveFired` (PUB), reveal if face down (`:742`), set `driveFired=true`, `strain += 1`, and resolve the compulsory chain immediately; if Strain reaches 3, break immediately (`CRE-071`). The Drive's "event" is always the **recorded event**, not the outcome: a committed contribution counts even if later suppressed; a spell counts as Cast even if cancelled (`:744`). Preparing a Plan and moving a Situation are not Casts; reserve powers fire no Drives; Relocation does not replay earlier events (`:745`).

**CRE-061 (canonical Drive event vocabulary — MUST replace the `...` in `effect-dsl.md` Trigger).**

| Trigger id | Meaning (recorded at the power's Situation) | Base powers using it |
|---|---|---|
| `troupeCastHere` | first Troupe Cast recorded here this cycle | The Watching Bell, The River Keeps Its Price (`:1556`, `:1588`) |
| `committedForceHere` | first committed Force contribution here this cycle | Custodian Under Water (`:1561`) |
| `reconnoitreHere` | first Reconnoitre recorded here this cycle | The Crooked Man, The Reed-Crowned Guest (`:1566`, `:1837`) |
| `worldPlanInvokedHere` | first World Plan invocation here this cycle | The Exacting Bailiff (`:1571`) |
| `committedLoreHere` | first committed Lore contribution here this cycle | The Council of Neighbours, The Choir of Unsettled Dead, The Ledger Nobody Can Read (`:1576`, `:1581`, `:1844`) |
| `carriedToolOrGrogContributionHere` | first carried tool or grog contribution committed here this cycle (even if later suppressed) | The Workshop That Never Closes (`:1593`) |
| `committedInfluenceHere` | first committed Influence contribution here this cycle | The Gossip With Two Voices, The Thing Beneath the Weir (`:1598`, `:1858`) |
| `troupeRevealHere` | first Troupe reveal at this Situation this cycle, by any means (Intel, Reconnoitre, card) | The Commissioner No One Has Met (`:1851`) |

Notes: a "committed contribution" is recorded at step 5 when the frozen package is committed, before any suppression outcome (`:744`); an "invoked Plan" is recorded at invocation (`:526`); a "Troupe reveal" is recorded when the Troupe reveal instruction resolves, not for the World revealing for activation or a Drive reveal (`appendix:2344`). The Reed-Crowned Guest's Drive "does not consume it" (`:1837`) — its own firing is not use (§CRE-055).

**CRE-062 (record points for the compulsory chain — normative order).**
1. Record the event with `{eventId, kind, situationId, cycle, actor, payload}` in the attempt/action context. Event kinds include: `troupeCast`, `committedContribution{capability}`, `reconnoitre`, `worldPlanInvoked`, `troupeReveal`, `paidIntervention`, `planInvoked`.
2. Snapshot the set of Drives that match: power at that Situation, `unbroken`, `!driveFired`, trigger matches event, once-per-cycle. (At most one power per Situation; see `DEC-CRE-02` for cross-Situation simultaneity.)
3. Resolve matched Drives in **Situation creation order** for cross-Situation simultaneous events (`:743`, appendix `:2341`); the engine MUST process in ascending `creationOrder`.
4. For each: emit `DriveFired`, reveal if down, set marker, add Strain, then immediately execute `CRE-071` if Strain = 3.
5. Continue the chain: a break's effects, reveals and cleanup can record further events? RC1.0 limits: reveal is not a Cast; a break's retreat is not a Cast; a Drive is not a paid intervention. Only events that genuinely occur (e.g. a reveal) may match `troupeRevealHere`; the Troupe/World reveal instruction triggers the chain before the next instruction (`appendix:2344`). The engine MUST finish the chain before the next instruction/step and MUST NOT grant an extra intervention or Reply (`:741`, appendix `:2341`).

**CRE-063 (compulsory hook points — where the engine MUST run the chain).**

| Action/step | Hook point | RC1.0 |
|---|---|---|
| Day action (any) | after each action instruction whose effect records an event; before the action finishes | `:396`, `:741` |
| Intel reveal (Day turn start / Dusk / step 1b) | after each reveal, before another Intel spend or the next step | `:563`, `:570`, appendix `:2344` |
| Reconnoitre (Day or Night) | after paying effort and recording the Reconnoitre event, before gaining Intel/revealing | `:489`, appendix `:2343` |
| Plan invocation (intervention or Reply or Day-only? Day-only Placing is not invocation) | check legal choices/affordability, pay+reveal together, record invocation/Cast, resolve chain, then next printed choice/effect/step | `:574`, `:581`, appendix `:2345` |
| Allocation (step 5) | pay+freeze package, resolve commitment Drives/breaks, then check Negate | `:596–:598`, appendix `:2346` |
| Base Cast (step 6) | record Cast, resolve chain, then Counter-Magic | `:602–:604` |
| Anchors | a Drive can break the anchor's target mid-attempt; see `CRE-082` | `:760`, appendix `:2348` |

**CRE-064 (events from the chain).** `DriveFired {powerId, situationId, driveEvent, strainBefore, strainAfter}` PUB; `PowerRevealed {permanentId}` with `{ identityRef? }` PUB (identity shown); `PowerBroke {powerId}` PUB; `StrainChanged` (or `StrainGained`) PUB; `SituationMoved {situationId, from, to, reason:'breakRetreat'}` PUB (owned by CORE/SIT but emitted inside this transaction).

**CRE-065 (failures/determinism).** If the chain would produce an illegal state (e.g. Strain > 3) the engine MUST clamp to 3 and break once per triggering event; a Drive cannot fire twice in one cycle; replay MUST reproduce event order exactly (no object-iteration ordering; use explicit `creationOrder`, then `seq` of the recorded event).

---

## 7. Strain, break and containment

**CRE-070 (Strain domain).** `strain: 0|1|2|3`; `broken = (strain === 3)` except the transient clean-anchor transaction (`:749–:752`, `:766`). Strain persists through Dawn, movement, Relocate, recovery and departure-to-reserve (`:389`, `:433`, `:885`).

**CRE-071 (break algorithm — MUST, RC1.0 `:749–:754`).** Trigger: Strain reaches 3 by any means except the clean-anchor transaction. Order:
1. Set `broken=true`, keep `strain=3`, emit `PowerBroke`.
2. Reveal the power if face down; emit `PowerRevealed` (reveal before event continues).
3. Retreat its Situation one position, minimum I (`moveSituation(-1, reason:'breakRetreat')`), read the new panel, emit `SituationMoved`. Movement MUST not exceed bounds; at I no retreat occurs.
4. Cancel the power's **ongoing obstruction**: cancel still-pending intervention effects, and remove its ongoing intervention **modifiers, restrictions and suppression** from any attempt whose outcome has not yet resolved, including effects already applied at step 4. A contribution suppressed by that power can count again at the final check using its frozen value (`:752`).
5. Keep: paid costs, Casts, commitments, cleared stages, recorded points, and any **instantaneous** Supply gain/loss already resolved at step 4 (not reversed, not re-applied); a break before step 4 cancels a still-pending Supply effect normally (`:754`).
6. Keep the power in its slot at Strain 3; keep its used and Drive markers; keep attachments (`:750`, `:2387`).
7. If the break happened during an anchor attempt on this power, apply `CRE-082` continuation; otherwise the attempt (if any) continues under the ordinary Challenge rules (requirement re-read at step 7).
8. Emit final `BreakResolved`/`PowerBroke` payload with `{powerId, situationId, fromPosition, toPosition, cancelledEffects:[...], keptState:[...]}`.

**CRE-072 (clean-anchor break).** When the break is caused by a **clean anchor**, do NOT retreat the Situation; the anchor cancels the target's unresolved obstruction and sets Strain 3 (`:758`). This is a distinct transaction (`CRE-083`), not `CRE-071`'s retreat path.

**CRE-073 (containment — Day).** World Day action `CONTAIN`: pay **1 Supply**; reduce one power's Strain by **2** (minimum 0), including a power in the reserve; if `strain<3` set `broken=false`; markers are not reset; does not reveal (`:434`, `:764`). Emit `PowerContained {powerId, strainBefore, strainAfter, source:'dayAction'}`.

**CRE-074 (containment — Aftermath step 1 "discharge").** RC1.0 renamed this procedure: the World may *discharge unused responses* — **each unused response + 1 Supply reduces one power's Strain by 1**, repeating while affordable; then remaining responses are lost (`:837`, `:765`, Glossary `:2429`). This is the only other repair; it is NOT the Day Contain action. Requires a World choice command (`SPEC-GAP-CRE-03`). Emit `ContainmentDischarged {spends:[{powerId, supplies}]}`.

**CRE-075 (unbreak and containment state).** Any power with Strain < 3 is unbroken again (`:766`); used/Drive markers are reset only at Dawn (`CRE-090`; `:766`). A broken power's cancelled obstruction does not return when it is unbroken (the effects were cancelled; only a new intervention creates a new obstruction).

**CRE-076 (Demobilise).** World Day action: pay 1 Supply, remove a power in play that **has Strain and is at Strain 0**, face up or face down, even one in reserve; a face-down power is revealed as it is discarded; no refund (`:435`). A card goes to its owner's discard pile; a token stops existing. Removing a deck power this way does not remove its token-copy identity from play unless that copy is the removed piece (`CRE-093`). Emit `PowerDemobilised {powerId, wasFaceDown}`.

**CRE-077 (Relocate state rules).** Keep controller, Strain, broken, used/Drive markers, attached permanents and face; pay printed Relocate price (base powers 2, specialist printed 1/2); destination must be a different live zone with room for the type; Bound grogs cannot Relocate; earlier events are not replayed (`:433`, `:745`). Emit `PowerRelocated`/`SpecialistRelocated {permanentId, from, to}`.

**CRE-078 (transition table).**

| From | Trigger | To | Notes |
|---|---|---|---|
| unbroken 0 | Overdrive/+Drive | unbroken 1 | used marker set only for Overdrive activation |
| unbroken 1 | +Drive | unbroken 2 | |
| unbroken 2 | +Drive | broken 3 | retreat + cancel effects |
| broken 3 | Contain Day (−2) | unbroken 1 | markers kept |
| broken 3 | Aftermath discharge (−1 each) | unbroken 2 | responses spent |
| broken 3 | Break again | broken 3 | a Drive cannot fire again that cycle; no second retreat from the same event |
| any | clean anchor | broken 3 without retreat | `CRE-083` |
| unbroken 0 | Demobilise | removed | only strain 0 |
| any | departure (non-Secure) | reserve | keeps Strain/broken/markers/attachments (`:885`) |
| any | Secure departure | reserve, attachments discarded | (`:845`, `:2385`) |

**CRE-079 (failure modes).** Contain/Demobilise on an illegal target (`strain` missing, not 0, no abilities in reserve for Demobilise? — RC1.0 explicitly allows reserve, `:435`) MUST return `ILLEGAL_TARGET` with rule id; no Supply spent. Overdrive at Strain 2 MUST be rejected. Break MUST NOT trigger twice from one event.

---

## 8. Anchors and Work an anchor

**CRE-080 (anchor definitions).**
- World power: printed anchor clauses, e.g. "Lockwork 2 AND Lore 1" (`:1557`); target must be **unbroken and face-up** at declaration (`:758`).
- World specialist: printed anchor, e.g. "Influence 1 AND Magic 1" (`:1719`); face-up.
- World grog: its anchor is **two different capabilities at 1**, chosen by the Troupe at declaration and fixed for the attempt (`:995`, `:478`, `:1072`); the relevant rules apply (`:1072`).
- Troupe grogs have no anchor (`:1003`); Troupe starting creatures have no anchor (`:1414`, `:1418–:1423`).

**CRE-081 (declaration).** Work an anchor is a Night action (`:478`) resolving through the Challenge step pipeline (`:547`, `:478`). Step 1 MUST: spend a beat; name a face-up creature at the active Situation with an anchor (power unbroken); name a committed leader with 1 available/reserved effort; for a grog, fix the two capability-1 clauses. The anchor's printed requirements are read as the declared route wherever chapter 5 says "route" (`:547`). Intel may be spent at 1b (`:570`). A face-down creature must be revealed before declaration by a legal channel (`:1103`).

**CRE-082 (own-Drive break continuation — normative, RC1.0 `:760`, appendix `:2348`, ch.5 `:613`).**
1. Legality of the target's unbroken state is checked **at declaration** only; a Drive may still fire during the attempt.
2. If the target's Drive breaks it before the final check: resolve the ordinary break immediately, including the one-position retreat and the end of its obstruction (`CRE-071`).
3. Continue the **paid** attempt with the **same** declared anchor clauses and leader; do not re-declare, re-price or re-target.
4. At step 7 use the frozen sources against the anchor's **current modified requirements** (re-read survivors; the broken power's own ongoing modifiers are cancelled).
5. A clean match has **no additional effect** on the already-broken power; a failed match does not undo its Drive break. Neither result moves the Situation again, refunds costs, clears a stage or permits concession. (Only the clean-anchor-caused break omits the ordinary retreat.)

**CRE-083 (clean anchor success).** If every clause of the anchor is met at step 7:
1. For a **power**: set `strain=3`, `broken=true`, cancel its unresolved obstruction, **without** moving the Situation (`:758`); emit `AnchorSucceeded`, `PowerBroke` (no retreat).
2. For a **specialist or grog**: the creature **leaves play**: token stops existing; a card is discarded; its attachments go to owners' discard piles; the Situation does not move (`:1101`).
3. No stage is cleared; no concession possible on anchor attempts (`:658`). No points or Casts are created by the anchor itself.
4. Emit `AnchorSucceeded {targetId, targetKind, outcome:'powerBroken'|'creatureRemoved'}`; attachments cleanup events.

**CRE-084 (anchor failure).** "Anything else fails": beat and committed costs stay paid; nothing is conceded or cleared; may retry later with a later beat (`:1102`, `:758`). Prevented/Negated anchor attempts end early and never reach step 7 (`:658`).

**CRE-085 (persistence).** Once a source's modifier has resolved, removing or moving the source does not undo it for that attempt (`:780`); this applies to World specialists and, by the same rule, any resolved intervention source. Disperse/Work an anchor on a specialist later cannot retroactively undo a resolved modifier.

**CRE-086 (grog anchor pair and modifications).** The declared pair is the anchor's requirement base; legal requirement modifiers still apply (`:478` "legal requirement modifiers still apply"), and a contribution Plan's eligibility is checked against the anchor's current requirements (`:547` clause-answer rule; `DEC-CRE-04`). The pair never changes during the attempt (`:567`).

**CRE-087 (Disperse interaction).** Disperse (Troupe Day action) removes a named specialist, grog or attached permanent anywhere, including reserve; a token stops existing, a card is discarded, a face-down creature is revealed as it goes; cost 3 Supplies + 1 effort (`:425`). Removal via anchor/Disperse/overrun/Ethereal cleanup discards that host's attachments (`:2387`).

**CRE-088 (commands/events).** Work an anchor uses `WORK_ANCHOR_STEP` (`protocol.md` §2.2) with `kind:'anchor'`; declaration payload includes `{creatureId, anchorClauses?: [{capability, level:1},{capability,level:1}]}`; steps mirror Challenge. Events: `AnchorDeclared`, `AnchorSucceeded`, `AnchorFailed`/`StageFailed?` (use `AttemptFailed` family), `CreatureRemoved {permanentId, reason:'anchor'}`, `PowerBroke` (no retreat).

---

## 9. Unique identity, card/token copies and summoning

**CRE-090 (Unique invariant).** Only one power with a given `rulesName` may be in play, **counting the reserve**; a card and a token copy with the same rules name are **the same power** (`:731`, `:1024–:1026`, Glossary `:2538`). Every World power is Unique (`:1066`). The engine MUST key uniqueness on `rulesName`, not `cardId`/`tokenId`.

**CRE-091 (deploy card onto its token copy — RC1.0 decision 2).** If the named card is in hand while its token copy is in play, the World MAY Deploy the card **onto that copy**: replace the copy with the card in the same slot, keeping Strain, broken state, used and Drive markers, attachments and face (`:1025`, `:411`). Algorithm:
1. Day action `DEPLOY_POWER {cardId, targetCopyId}`; validate the target is the controller's token copy in a live power slot, same `rulesName`, slot not otherwise occupied; validate printed cost payable.
2. Pay printed cost + Day action; remove the token copy; insert the card instance at the same `assignedTo`/`powerSlot`; copy state `{strain, broken, used, driveFired, face, hiddenIdentity, attachments}` onto the card. Attachments stay attached (update `hostPermanentId`).
3. Emit `PowerCopyReplaced {cardId, tokenId, slotRef}`, `PowerDeployed`; PUB; identity now the public card.
4. If the card is played any other way while a same-name power is in play/reserve, the action is illegal (`:1025`).

**CRE-092 (deploy/relocate/recovery uniqueness check).** A named power MUST NOT be deployed, Relocated, or sent to a zone by recovery while another power with the same name is in play, in a zone or in the reserve, face up or face down (`:1025`). Deploy-onto-own-copy is the sole exception; Demobilise removes a power (its card to discard) and frees the name for a future card copy only if no other copy remains.

**CRE-093 (summoning).** When an escalation arrival names a power that is already **in play or in the reserve**, it **summons** that power instead of creating a token (`:1026`): if the arriving Situation's power slot is free, the existing power moves there immediately, keeping Strain, broken state, used marker, Drive marker and attached permanents, and is revealed if it was face down; if the slot is occupied, nothing arrives. The seed power is covered (Conjunction Above the Unfinished Tower summons Custodian Under Water wherever it is, `:1026`).
- Card/token identity: the moved piece may be the card or a token copy (same power). Summoning a card from the reserve places the physical card in the slot.
- Ceiling: exactly one power per slot; after a summon the old zone has none (unless another effect moved it back).

**CRE-094 (one summon per arrival step).** If more than one arrival in the same arrival step names the same Unique power, the **first in creation order** summons it and later arrivals naming it do nothing (`:1015`; decision 6). Implement by resolving arrivals sequentially in `creationOrder`, with an in-step `summonedThisStep: Set<rulesName>` guard.

**CRE-095 (summoning during Night / Shelter).** Arrivals caused by accepting *Shelter on Their Terms* resolve at Challenge step 4, including summoning. A summoned power leaves its old zone immediately; its printed "here" now means the destination; it is absent from the active zone for the rest of this attempt and later beats unless another effect moves it back; later commitments/Casts/other events at the old zone cannot fire its Drive; events already resolved keep Strain/fired markers; earlier events at the destination are not replayed. The current Challenge continues at its original Situation with the chosen intervention and Reply; summoning grants no additional intervention or Reply and does not cancel Shelter's modifier (`:1027`, `:1641`).

**CRE-096 (arrival token identity).** Escalation power-token definitions exist for 9 profiles: the 4 token-only powers plus 5 token copies of card powers, used only when the named power is not already in play; otherwise the arrival summons (`:113`). The engine data layer MUST expose `tokenDefinitionId` per named power with `{cardId?, tokenOnly:boolean, rulesName}`.

**CRE-097 (face/identity on summon).** A summoned power is revealed on summon; a token copy that replaces an unrevealed... (no case: token copies arrive only via named public entry → face up, `:1021`). A card moved by summon keeps its current face unless revealed by the summon.

---

## 10. Stun and the disable vocabulary (Enfeeble note)

**CRE-100 (RC1.0 has no "Enfeeble").** The RC1.0 text contains **no term Enfeeble/Enfeebled** (grep: 0 in both manuals). The task brief's "Enfeeble/Stun interactions" therefore maps to the RC1.0 disable vocabulary plus **Stun**; this spec uses Stun only. See `SPEC-GAP-CRE-01`; do not add an invented Enfeeble mechanic.

**CRE-101 (disable vocabulary, RC1.0 `:686–:702`).** Four words stop a source differently and MUST NOT be unified:
- **suppression**: a paid/named contribution counts as 0 for the attempt; source stays committed; history stands; felt step 7 (`:674`, `:2531`).
- **restriction**: a named person cannot fill a role (e.g. assist), felt step 5 (`:673`).
- **Barred (X)**: X cannot contribute or use abilities at that Situation while the printed restriction applies (keyword; `:1067`).
- **Stun**: shuts a crew member or carried tool down until Dawn (`:686–:702`).

**CRE-102 (Stun source/window).** Only one card Stuns: *A Summons You Cannot Ignore* (`:690`) as a World Plan intervention. Apply at step 4 if the intervention survives; cancelling prevents it; paid costs remain (`:697`, `:1609–:1611`).

**CRE-103 (Stun targeting).** Legal targets: (a) a committed crew member who is **not** the attempt's leader and has available effort; or (b) an unused carried tool; either way the target must offer a positive capability matching the declared route including a pending modifier; name the target at invocation; the leader can never be Stunned (`:692–:696`).

**CRE-104 (Stun effects).** A Stunned crew member cannot contribute, lead a later action, spend effort or use an ability; stays in the party and keeps its place; no one substitutes for them, **but another party member may still take an unassigned role such as assistant at allocation** (`:698`, RC1.0 ruling). Stunned tool cannot contribute or supply its ability; stays carried; keeps its used marker (`:700`). Stun does not remove effort, inflict Fatigue, clear/fail a stage, or reverse an earlier contribution (`:701`). May receive effort (Regroup/*Take My Place at the Winch*) but cannot spend it (`:699`). Ends at the next Dawn reset; Regroup/Rest do not end it (`:702`). Model: `StunnedStatus {targetId, until:'dawn'}`; `canContribute/canSpendEffort/canLead = false`; `canReceiveEffort = true`; cleared by Dawn reset (`:389`).

**CRE-105 (non-interaction with break).** A power break cancels its own ongoing modifiers/restrictions/suppression, not Stun from a Plan (`:752`, `:2367`); a Plan's suppression is cancelled only by cancelling that Plan (`:1661`).

---

## 11. Commands (WS2 creature scope)

Command names follow `protocol.md`; payload shapes below are normative for WS2 and MUST be merged into `protocol.md` §2. All commands return ordered events and atomically validated state.

**CRE-110 `DAY_ACTION` (creature-related kinds).** Common preconditions: phase=`day`, `activeSeat`, `dayActions>0`, and any Supplies/effort noted. WS2 kinds (full DayAction union is shared with CORE):

- `DEPLOY_POWER {cardId, situationId, face:'up'|'down', targetCopyId?}` — deploy a deployable World power from hand: enters an empty power slot at a live Situation at Strain 0 and unused; OR replaces the controller's own token copy of the same rules name in that slot, keeping state (`:411`, `:1025`). Events: `PowerDeployed` (+`PowerCopyReplaced` when replacing). A face-down deploy has a private card choice (`CRE-041`).
- `HIRE {holdingId}` — see `HOLD-020`; events `HoldingHired`, `GrogCreated`.
- `RECRUIT {situationId, specialistDefinitionId, face:'up'|'down'}` — see `HOLD-030`; event `SpecialistRecruited`; identity private if down.
- `DISPERSE {targetId}` — Troupe Day action: pay **3 Supplies + 1 available effort** from any Troupe creature with printed effort; remove one named specialist, grog or attached permanent from play wherever it is (token stops existing; card to its owner's discard pile; a face-down creature is revealed as it goes; not a Challenge/Cast) (`:425`). Events: `CreatureRemoved{reason:'disperse'}` or `AttachmentDiscarded`; `GrogDispersed` for grogs.
- `REST {creatureId}` — pay 1 Supply; remove any Fatigue and restore 1 effort up to 2 (`:424`). Event `FatigueRecovered`/`EffortRestored`.
- `RECONNOITRE_DAY {situationId, mode:'gainIntel'|'reveal', targetId?, effortFrom}` — spend 1 available effort; named live Situation; gain 1 Intel (max 2) or reveal one face-down item (`:422`, `:815`). Events: `ReconnoitreRecorded`, `IntelGained`, `ItemRevealed`.
- `DISTIL {effortFrom}` — spend 1 effort from a creature with positive Magic + 2 Supplies; gain 1 Vis max 3 (`:423`).

World Day kinds in WS2 scope: `RELOCATE {permanentId, destinationSituationId}` (pay printed price; `:433`), `CONTAIN {powerId}` (`:434`), `DEMOBILISE {powerId}` (`:435`), `RECRUIT`, plus `STEER`, `INTRODUCE`, `SEAL` owned by CORE/SIT. All commands MUST be validated by the engine and emit the events in `CRE-120`/`HOLD-1xx`/`INTEL-1xx`.

**CRE-112 `NIGHT_ACTION` / `WORK_ANCHOR_STEP`.** Challenge and Work-anchor actions resolve via `CHALLENGE_STEP`/`WORK_ANCHOR_STEP` (`protocol.md` §2.2); `NIGHT_ACTION` begins the action and spends the beat; subsequent inputs use the step command. Step inputs for WS2: step 2 `{intervention?: {sourceType:'power'|'specialist'|'grog'|'complicate'|'preparedPlan'|'handPlan', sourceId?, payment?:'safe'|'overdrive', planId?, namedTargets?}}`; step 2b `{forcedChoice}`; step 5 `{allocation:{leaderContribution?, assistantId?, externalSourceId?, boost?:'push'|'vis', grogMode?}}`. Work an anchor step 1 adds `{anchor:{targetId, pair?}}`.

**CRE-113 `INTEL_REVEAL` (step 1b/Day/Dusk)** — owned with `INTEL-020`; step 1b uses `CHALLENGE_STEP {step:'1b', input:{reveals:[{targetId}]}}` and may be repeated per Intel window with the compulsory chain between spends (`:570`).

**CRE-114 `AFTERMATH_CHOICE` extension** — step 1 containment/discharge and step 6 sacrifice already in protocol; WS2 needs step 1 choice (see `SPEC-GAP-CRE-03`).

**CRE-115 failure modes.** All WS2 commands MUST distinguish **illegal** (predicate fails: wrong phase/seat, no response, used, wrong slot/assignment, unbroken requirement, insufficient Supplies/effort, target face-down where face-up required) → `ILLEGAL_COMMAND`/`ILLEGAL_TARGET`/`INSUFFICIENT_RESOURCE` with a `ruleId`; vs **legal no-op** (action resolves with no net change) which RC1.0 allows for actions whose effect changes nothing (`appendix:2367`) — but an intervention that cannot change a requirement is illegal, not a no-op (`:528`).

---

## 12. Events (WS2 payloads and visibility)

**CRE-120.** Events are past tense, immutable, one per atomic state transition, `{type, payload, visibility}`; visible payloads never contain another seat's hidden identity/hand/deck (`protocol.md` §3, §5).

| Event | Payload (fields) | Visibility | Trigger/rule |
|---|---|---|---|
| `PowerDeployed` | `permanentId, definitionId, situationId, slot:'powerSlot', face` | PUB (`identityRef` omitted when face down) | Deploy (`:411`) |
| `PowerCopyReplaced` | `cardId, replacedTokenId, situationId` | PUB | Unique copy replacement (`:1025`) |
| `PowerRelocated` | `permanentId, from, to, pricePaid` | PUB | Relocate (`:433`) |
| `PowerSummoned` | `permanentId, from:'zone'|'reserve', situationId, previousSituationId?` | PUB | Summon (`:1026`) |
| `PowerRevealed` | `permanentId, identityRef` | PUB | reveal triggers (`:798`) |
| `PowerContained` | `permanentId, strainBefore, strainAfter, source:'dayAction'|'aftermathDischarge'` | PUB | Contain (`:434`, `:765`) |
| `PowerDemobilised` | `permanentId, wasFaceDown` | PUB | Demobilise (`:435`) |
| `PowerBroke` | `permanentId, situationId, fromPosition, toPosition, reason:'strain3'|'cleanAnchor'|'drive'` | PUB | break (`:749–:752`) |
| `StrainChanged` | `permanentId, delta, strainAfter, cause` | PUB | any Strain change |
| `DriveFired` | `permanentId, situationId, driveEvent, strainBefore, strainAfter` | PUB | Drive (`:739`) |
| `UsedMarkerSet` | `permanentId, source` | PUB | activation (`:735`) |
| `SpecialistRecruited` | `permanentId, definitionId, situationId, face` | PUB (identity if face down redacted) | Recruit (`:436`) |
| `SpecialistRelocated` | `permanentId, from, to, pricePaid` | PUB | Relocate |
| `AnchorDeclared` | `attemptId, targetId, targetKind, anchorClauses, leaderId` | PUB | Work an anchor (`:478`, `:567`) |
| `AnchorSucceeded` | `attemptId, targetId, outcome:'powerBroken'|'creatureRemoved'` | PUB | clean match (`:758`, `:1101`) |
| `CreatureRemoved` | `permanentId, reason:'anchor'|'disperse'|'overrun'|'departure'|'etherealClose'|'secure'` | PUB | removal matrix (`:441`) |
| `StunApplied` | `targetId, targetKind:'crew'|'tool', attemptId` | PUB | `A Summons You Cannot Ignore` (`:1611`, `:686–:702`) |
| `InterventionInvoked` | `attemptId, sourceType, sourceId?, payment{response,supplies,strain?}, planId?, namedTargets?, pending:true` | PUB except hidden identity values | step 2 (`:573–:575`) |
| `InterventionCancelled` | `attemptId, interventionRef` | PUB | Reply (`:582`) |
| `InterventionApplied` | `attemptId, effectRef` | PUB | step 4 (`:584`) |
| `ForcedChoiceResolved` | `attemptId, cardId, choice` | PUB | step 2b (`:577`) |
| `EtherealPieceConsumed` | `permanentId, attemptId` | PUB | `:1062`, `:2371` |
| `EtherealPieceRemoved` | `permanentId, stillInPlay:false` | PUB | attempt close (`:2377`) |
| `HoldingHired` / `GrogCreated` | see `HOLD-1xx` | PUB | Hire |
| `GrogProfileApplied` | `grogId, profileName, capabilityLevels` | PUB | allocation/query (`HOLD-050`) |
| `IntelSpent` / `ItemRevealed` | see `INTEL-1xx` | PUB | Intel |
| `GrogDispersed` | `grogId, reason` | PUB | Disperse (`:425`) |

Protocol additions required (WS2): `StrainChanged`, `PowerDeployed`, `PowerSummoned`, `PowerCopyReplaced`, `UsedMarkerSet`, `SpecialistRelocated`, `ForcedChoiceResolved`, `EtherealPieceConsumed`, `EtherealPieceRemoved`, `GrogProfileApplied`; resolve the `ItemRevealed` vs `IntelRevealed` naming collision (`SPEC-GAP-CRE-04`).

---

## 13. Queries (WS2 extensions)

**CRE-130.** In addition to `protocol.md` §4:
| Query | Returns |
|---|---|
| `creatureView(state, viewer, creatureId)` | PUB fields (type, controller, assignment, markers, Strain) + identity only if revealed or viewer is owner; effort/capabilities for Troupe creatures (PUB) |
| `interventionOptions(state, attemptId)` | legal sources with computed Supplies (after Cheap/Costly/surcharge), required targets/choices, disabled reasons |
| `breakPreview(state, powerId)` | next Strain event sequence: would break? retreat target, effects that would be cancelled, attachments kept |
| `anchorPreview(state, attemptId)` | declared clauses, current modified requirements, frozen sources, success/failure outcome |
| `uniqueConflicts(state, rulesName)` | all card/token instances of a rules name with locations (server query only) |
| `drivePreview(state, situationId, eventKind)` | powers that would fire on a recorded event and resulting Strain/break chain |

Queries MUST be pure, deterministic and redaction-safe; `uniqueConflicts`/hidden-identity portions are SRV-only.

---

## 14. Invariants (engine-enforced, WS2)

**CRE-140.**
1. `strain ∈ {0,1,2,3}`; `broken == (strain === 3)` outside the clean-anchor transaction; no second break without a new Strain event.
2. A zone has ≤1 power, ≤4 World support creatures (specialists+grogs), ≤1 World holding; reserve counts for Unique.
3. At most one power with a given `rulesName` in play or reserve (card+token identity unified); a card may only be deployed onto its own token copy (`CRE-091`).
4. A power/specialist never moves except by Relocate, summoning, recovery, departure-to-reserve, or a printed effect (`:439`); Bound grogs never Relocate.
5. A used marker is set exactly when an activation/intervention cost was paid, and is never restored by cancellation, containment or relocation (`:735`); Drive markers clear only at Dawn (`:389`).
6. Every recorded event resolves its compulsory chain before the next instruction; Drives add Strain at most once per cycle per power; a chain grants no extra intervention or Reply (`:741`, `:2341`).
7. A break cancels the power's ongoing modifiers/restrictions/suppression on unresolved attempts (including applied step 4), but never reverses paid costs, Casts, commitments, cleared stages, recorded points or instantaneous Supply effects (`:752–:754`).
8. A face-down World creature's identity is never visible to the non-owning seat before reveal; PUB fields of face-down pieces are type/zone/markers/Strain (`:798`, `:825`); named public entries are never face down (`:790`, `:794`).
9. Anchor target legality is checked at declaration; a mid-attempt Drive break continues the paid attempt without a second break or move (`:760`).
10. Ethereal pieces are removed at attempt close exactly once; an already-removed piece is not removed again (`:2377`).
11. Every state change is produced by exactly one event and replay reproduces the same event order/state hash (`architecture.md` §3, `domain-model.md` §10).

---

## 15. SPEC-GAPs (RC1.0 contradictions / spec-integration defects)

**SPEC-GAP-CRE-01 — "Enfeeble" has no RC1.0 referent.** The task brief asks for "Enfeeble/Stun interactions", but neither manual contains Enfeeble/enfeebled (grep 0; RC1.0 `:686–:702` defines **Stun** and the four-word disable vocabulary). Default: implement Stun only; do not invent an Enfeeble mechanic; ask the Lead to correct the brief or rename if Enfeeble was intended to replace Stun.

**SPEC-GAP-CRE-02 — domain-model visibility for hidden World identities.** `domain-model.md` §9 marks "face-down World creature identity" and "opening/Recruit chosen profile" as `SRV until revealed`. RC1.0 requires the World to *choose and keep* the identity record ("Write its rules name on a face-down slip … Keep that record", `:796`); on reconnect the World's own client must show its token's identity or the game is unplayable. Recommendation: OWNER gets `PRIV:world` (and `PRIV:troupe` for no case); other seat/observers get nothing; the engine stores it `SRV` for validation. Update `domain-model.md` §9 and `protocol.md` redaction rules.

**SPEC-GAP-CRE-03 — protocol command surface is insufficient for WS2.** `protocol.md` §2.2 does not enumerate `DayAction`/`NightAction` kinds and has no command for: Aftermath step-1 **discharge** allocations (multiple response+Supply spends on one/many powers); Day-start and step-1b Intel reveals distinct from the Dusk `INTEL_REVEAL`; deploying a card power onto its token copy (`targetCopyId`); attachment Deploy host choice (Deploy action must require `hostId`); covenant-full holding-gain discard choice. Recommendation: extend the payloads as specified in `CRE-110`–`CRE-114`, add `AFTERMATH_CHOICE{step:1, choice:{discharges:[{powerId,supplies}]}}`, and allow `INTEL_REVEAL` in `dayTurnStart`/`challengeStep1b` windows (or new commands). Until merged, treat these as required protocol additions for S7/S8.

**SPEC-GAP-CRE-04 — event vocabulary gaps/ambiguity.** `protocol.md` §3 lists no events for: Strain change, power deploy/summon/copy replacement, used-marker set, specialist relocation, forced step-2b choice, Ethereal consumption/removal, grog-profile application. It also mentions both `ItemRevealed` (in `INTEL_REVEAL` notes) and `IntelRevealed` (Day events). Recommendation: adopt the `CRE-120` event list and one canonical name for identity reveal (`ItemRevealed` for generic items; `IntelRevealed` only as the Intel-command wrapper event, or vice versa — Lead to choose; spec vectors use `ItemRevealed`).

**SPEC-GAP-CRE-05 — effect-dsl Drive trigger enumeration incomplete.** `effect-dsl.md` §3 uses `'firstCastHere'|'firstCommitForceHere'|'firstReconnoitreHere'|'firstRevealHere'|'firstPaidInterventionHere'|...`. The canonical set of RC1.0 Drives is `CRE-061`; the DSL MUST import those eight trigger IDs, remove invented ones (`firstPaidInterventionHere` matches no base Drive), and map card data accordingly.

**SPEC-GAP-CRE-06 — `PowerState.obstruction` shape undefined; terminology residual.** `domain-model.md` §5.1 gives `obstruction?: EffectRef[]`; RC1.0 defines obstruction as a power's **ongoing intervention modifier, restriction or suppression** and requires break cancellation keyed by the source power and the unresolved attempt (`:2482`, `:752`). Recommendation: define `type OngoingEffectRef = { effectId; kind:'modifier'|'restriction'|'suppression'; sourcePermanentId; attemptId?; appliedAtStep?:4; payload }` and keep the field name `obstruction` for traceability (or rename `ongoingEffects`; do not change behaviour).

**SPEC-GAP-CRE-07 — `SituationState.escalatedArrivalsResolved` conflicts with repeat arrivals.** `domain-model.md` §4 stores `escalatedArrivalsResolved: number[]` (positions whose arrival has been resolved for this instance). RC1.0 requires arrivals to resolve **again every time the Situation advances into a position** (`:1012–:1013`). A permanent resolved-list will suppress repeats if treated literally. Recommendation: resolve arrivals as part of each position-advance event with no persistent "ever resolved" list; if a guard is needed to avoid double-resolving one advance, store `lastAdvance: {cycle, fromPosition, toPosition}` (server-only), not a set of positions.

**SPEC-GAP-CRE-08 — power Drive event "recorded at which step" precision.** RC1.0 says Drives read recorded events and resolve immediately (`:744`, appendix `:2341–:2346`), but the step-5 commitment Drives fire after allocation/payment and **before** Negate (`:597`); the spec fixes this order in `CRE-062`/`CRE-063`. No manual contradiction found — logged as a resolution-ordering assumption for the Lead's consistency review, not a defect.

**SPEC-GAP-CRE-09 — simultaneous Drives across Situations.** RC1.0 says simultaneous Drives resolve in Situation creation order (after removing "then by power", `:743`); no base event is recorded at more than one Situation, so no tie can arise. DECISION `DEC-CRE-02` fixes creationOrder ordering for future/multi-location effects.

**SPEC-GAP-CRE-10 — World power identity in reserve vs Unique copy.** RC1.0 makes summoning work "in play or in the reserve" (`:1026`) but does not say whether a **card** deck power in the reserve and a separate token copy of the same name can coexist under Unique. The engine MUST treat them as one power (`:1024–:1026`) and block creating a second instance; no rule change, spec-enforced.

---

## 16. DECISIONs (manual silent — recommended defaults)

| ID | Decision | Default |
|---|---|---|
| `DEC-CRE-01` | Hidden identity representation | `identity` stored as definitionId; visibility `SRV` + owning seat `PRIV`; reveals convert to PUB atomically; face-down choice fixed at creation |
| `DEC-CRE-02` | Simultaneous Drives ordering | Ascending `SituationState.creationOrder`; within one Situation ≤1 power so no power tiebreak; if a future event is recorded at multiple Situations, process creationOrder then recorded-event seq |
| `DEC-CRE-03` | Break operation order | (1) strain/broken, (2) reveal, (3) retreat+panel, (4) cancel ongoing effects, (5) keep costs/instantaneous effects, (6) anchor-continuation if applicable; events in that order |
| `DEC-CRE-04` | Anchor "current modified requirements" | Start from the declared pair/printed clauses; re-apply surviving modifiers on re-read; duplicate capability clauses combine to one capped-3 clause; frozen sources unchanged |
| `DEC-CRE-05` | Relocate vs face | Relocate keeps face; summon reveals; recovery reveals; entering reserve reveals first (`:273`, `:798`) |
| `DEC-CRE-06` | Unique key | `rulesName` string; a card and its token copy are one identity; token copy defs carry `tokenOnly` + `cardId?` |
| `DEC-CRE-07` | Ethereal "paid" at 0 Supplies | Payment of the response/activation counts as paid even if discount reduces Supplies to 0 (RC1.0 Example `:1304`) |
| `DEC-CRE-08` | Intervention cost modifier application | largest Cheap + largest Costly once each to the chosen Supplies price (safe/Overdrive/printed/1/hand price), clamp ≥0; hand surcharge is Costly 1 added once; never modifies responses/effort/Day actions (`:1082`) |
| `DEC-CRE-09` | Complicate on an anchor | Allowed: raises one existing requirement of a Challenge or anchor attempt by 1, cap 3, cannot add a capability (`:522`); it does not change the printed anchor for later attempts |
| `DEC-CRE-10` | Cover/repair records | Day Contain and Aftermath discharge are distinct commands/events; both may unbreak; used/Drive markers never reset except Dawn (`:766`) |
| `DEC-CRE-11` | No-op vs illegal | Actions with no net effect may resolve (`appendix:2367`); an intervention that cannot change a requirement is illegal (`:528`); Reconnoitre requires at least one available mode (`appendix:2367`) |
| `DEC-CRE-12` | Power break during unresolved attempt | Retreat occurs immediately even mid-Challenge; step 7 re-reads current panel; requirement changes from cancelled effects are not re-applied (`:752`, `:2352`) |

---

## 17. RC1.0 traceability (rule groups → manual lines)

| Spec | RC1.0 source |
|---|---|
| `CRE-001`–`CRE-004` | `manual.md:725–727`, `:774–776`, `:903–:913`, `:990–:1006`, `:2488` |
| `CRE-010`–`CRE-016` | `:708–:715`, `:338–:362`, `:389–:390`, `:424`, `:443`, `:477`, `:628`, `:2488` |
| `CRE-030`–`CRE-036` | `:262–:273`, `:433`, `:439`, `:986–:988`, `:885` |
| `CRE-040`–`CRE-047` | `:170–:173`, `:284`, `:436`, `:517`, `:742`, `:750`, `:790–:798`, `:825–:827`, `:1020–:1021`, `:1073` |
| `CRE-050`–`CRE-059` | `:457`, `:513–:539`, `:573–:575`, `:1062`, `:1082`, `:2369–:2379` |
| `CRE-060`–`CRE-065` | `:737–:745`, `:2341–:2348`, `:1556–:1858` |
| `CRE-070`–`CRE-079` | `:747–:754`, `:434–:435`, `:764–:766`, `:837`, `:885`, `:2387` |
| `CRE-080`–`CRE-088` | `:478`, `:547`, `:567`, `:686–:702`, `:758–:760`, `:1067`, `:1072`, `:1101–:1105`, `:2348` |
| `CRE-090`–`CRE-097` | `:113`, `:411`, `:919`, `:1024–:1028`, `:1066`, `:1641`, `:2538` |
| `CRE-100`–`CRE-105` | `:686–:702`, `:1067`, `:1609–:1611`, `:2531`, `:2344` |
| `CRE-110`–`CRE-120` | `:396`, `:410–:425`, `:433–:435`, `:469–:489`, `:549–:614`, `:2383–:2390`, `protocol.md` |
| `CRE-130`–`CRE-140` | `domain-model.md` §5/§10, `architecture.md` §3, `protocol.md` §3–§5 |
