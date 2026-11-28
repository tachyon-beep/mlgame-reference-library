# Reference apparatus — Setup, Glossary, Quick Reference, timing appendices (RC1.0)

**Status:** v0.1 · **owner:** PROC (WS3) · **implements:** RC1.0 `manual.md` §Setup (157–187), §Components/Resources/Cards (102–153), §Timing and edge cases (2335–2390), §Glossary (2394–2543), §Setup + Quick Reference (2547–2587), and `manual2.md` unique front matter (1–124).
**Companion docs:** `systems/PLAN.md` (spec rules), `systems/architecture.md` (determinism/authority), `systems/domain-model.md` (types), `systems/protocol.md` (commands/events), `systems/rules/aftermath-scoring.md` (S9), `systems/rules/core-loop.md` / `rules/situations.md` / `rules/creatures-powers.md` / `rules/holdings-intel-tags.md` (CORE/CREAT normative algorithms).
**Normative language:** MUST / MUST NOT / MAY. IDs use the allowed families `SETUP-…`, `SCORE-…` (end-of-game is scored in ch.1) and references to `AFT-…`. RC1.0 is frozen: this file *implements* it; nothing here changes the rules. `DECISION` = engine default where RC1.0 is silent; `SPEC-GAP` = rule/spec inconsistency to escalate.

---

## 0. Normative hierarchy — index, summary, derivative (SETUP-000)

RC1.0 gives four places a rule appears. Implementations MUST use the declared hierarchy:

| Layer | Normative status | RC1.0 evidence |
|---|---|---|
| Part One chapters (1–13) and card definitions | **Normative** | All rule text; `manual.md:191` "Part One: The Rules" |
| Glossary | **Index, not normative** — maps a term to its chapter; "Section numbers refer to Part One" | `manual.md:2394–2396`; Manual 2: "The Glossary is the index and the rules chapters are normative; where they differ, the chapters control." (`manual2.md:68`) |
| Setup + Quick Reference | **Non-normative one-screen summary**; points to the full procedure | `manual.md:2547–2587`; `manual.md:2557` "Full seven-step procedure: [Setup](#setup)." |
| Manual 2 unique front matter (pitch, "How a cycle feels", "Read the table", table diagram, teaching walkthrough) | **Teaching derivative, creates no rules** | `manual2.md:62` "This front matter is a teaching derivative of the rules chapters and creates no rules."; `manual2.md:68`; `manual2.md:91` "This is a simplified teaching layout. The canonical table at a glance is in chapter 2."; `manual2.md:64` |

**Ownership note:** the Setup *phase controller* and its resolution rules are owned by CORE (`systems/rules/core-loop.md` CORE-001/CORE-002/CORE-020). This section (`SETUP-*`) is the reference-apparatus contract: deterministic obligations, commands/events mapping, and the exact validation checks an implementation must run; it tracks CORE-001..002 and must not conflict with them.

**Contract SETUP-000 (MUST):**
1. The engine MUST implement rules from Part One/chapter algorithms and card data only. It MUST NOT parse Glossary/QR/Manual 2 prose to decide rules.
2. When the summary layers disagree with chapters, the chapters control; the discrepancy is a documentation defect to log (not a rules choice).
3. Every implementation-facing identifier/constant (caps, costs, counts) MUST be sourced from a single spec constant, never re-typed from the Glossary or QR.
4. The spec package (`systems/rules/*`) is the implementation authority; the manuals are the authority for the spec. Conflicts between a spec file and RC1.0 are `SPEC-GAP` (escalate, do not patch).

---

## 1. Setup contract

### SETUP-001 — Lobby → engine contract (MUST)
Setup is not part of the in-play phase loop. Canonical command: `CreateMatch {troupePlayerId, worldPlayerId, seed}` (CORE-001; accepted only when no match exists). `systems/protocol.md` §2.2 currently names this `START_GAME {}` — treat it as a deprecated alias pending SPEC-GAP-10/16. Resolution: CORE-001 runs SETUP-020..070 atomically up to the first setup decision (specialist placements, SETUP-040) or through the first Dawn; events per SETUP-080. Duplicate creation → `DUPLICATE_COMMAND`/rejection; seats incomplete → `ILLEGAL_COMMAND` (rule `SETUP-001`).

### SETUP-002 — Seats (MUST)
Exactly two seats: `troupe` and `world`, one player each (`manual.md:161` "One player is the Troupe, the other is the World."). Seat assignment is a lobby concern; the engine receives `seats: {troupe: playerId, world: playerId}`. All setup randomness is seeded from `meta.seed` (SRV, recorded in the event log; `systems/architecture.md` §3).

### SETUP-010 — Randomisation contract (MUST be deterministic)
Seeded RNG streams derived from `meta.seed` (CORE-001; DEC-CORE-01 allows separate streams per consumer; the contract here fixes the **logical draw order**, which must be replay-stable). Consumed in this exact order at setup:
1. Shuffle the **minor** Situation definitions, then deal the first five in deal order.
2. Shuffle the **remaining** Situation definitions (all minors not dealt + all majors), then take the first thirteen as the queue (face-up order = shuffle order).
3. Shuffle the Troupe deck.
4. Shuffle the World deck.
5. Draw the Troupe opening hand (five cards, in draw order).
6. Draw the World opening hand (five cards, in draw order).
No other setup step may consume RNG (opening arrivals, seed power, specialist placement, resources are deterministic/player choices). Stream partitioning is a CORE decision; whatever partition is used MUST reproduce the same dealt/queue/aside/hand results for a given seed and specVersion. No `Date.now()`, object-iteration order, locale sorts (`systems/architecture.md` §3.2). The shuffle algorithm MUST be fixed and versioned with the spec (`DECISION DEC-SETUP-01`: Fisher–Yates over the array in descending index order, implemented by `packages/engine/rng`; a change requires a new specVersion because replay must reproduce the deal). Record the engine/spec version in `meta.specVersion` (`RC1.0.0`) and the seed in the event log, not in client state.
`DECISION DEC-SETUP-02`: the shuffle/PRNG algorithm version is part of the engine version; games record `RC1.0.0` so a replay always uses the same algorithm.
RC1.0 refs: `manual.md:159, 163–166, 181, 183`.

### SETUP-020 — Step 2: Deal the district
**Algorithm (MUST):**
1. `situationPool = all 30 Situation definitions` (`manual.md:163`).
2. `minors = situationPool.filter(tier==='minor')` (RC1.0 data audit: 19 minors / 11 majors); shuffle (RNG step 1); take the first five as the **starting five**, in deal order `[I, II, III, I, II]` (`manual.md:164`; CORE-001.2).
3. For each dealt Situation in deal order: create a `SituationState` with `position = startPositions[dealIndex]`, zero Intel, unused Hold marker, no seals, empty zone, `arrivalsResolvedUpTo = 0`; `creationOrder = dealIndex + 1` (1-based, CORE-001.2); record `situation.definitionId`.
4. `remaining = situationPool minus the five dealt` (all 25); shuffle (RNG step 2); take 13 as the **queue** in order; the last 12 are **aside** (SRV only; `situationPoolAside`) (`manual.md:165–166`).
5. Emit `SituationsDealt {placements:[{situationId, definitionId, position, dealIndex}], creationOrder}`, `QueueCreated {definitionIds[13]}`, `AsideSet {count:12}` (aside ids SRV; public count is fine — public rules say the rest are "set aside unseen", `manual.md:166`).
**Validation:** the five dealt MUST all be `minor`; each starting Situation's starting position is exactly the scheduled I/II/III/I/II; the dealt five MUST be distinct definitions; queue 13, aside 12, disjoint, all from the pool (`SETUP-VAL-13..15`).
**Positions before start:** "The panels of positions before a Situation's starting position never apply" (`manual.md:164`) — model `position = start`; do not replay prior panels/effects.
RC1.0 refs: `manual.md:163–166, 185`.

### SETUP-030 — Step 3: Seed power
**Algorithm (MUST):**
1. The **first Situation dealt to II** = the Situation whose deal index is 1 (deal positions `[I,II,III,I,II]`; `manual.md:168, 2554`).
2. Place *Custodian Under Water* in that Situation's zone power slot: `face:'up'`, `strain:0`, `used:false`, `driveFired:false`, `broken:false`; `manual.md:168`.
3. That slot is now occupied: later arrivals use ordinary capacity/summoning rules; opening five are minors whose escalation lines bring no powers, so no immediate conflict (`manual.md:168`; data check `SETUP-VAL-05/06`). This is CORE-001.4.
4. Emit `SeedPowerPlaced {situationId, definitionId:'custodian-under-water', slot:'powerSlot', strain:0}` (CORE-001.4).
**Validation:** exactly one seed power; seed is NOT part of the World deck (`manual.md:109`); the target slot was empty; the seed definition exists and is Unique; the Situation is the deal-index-1 one (`SETUP-VAL-16`).
RC1.0 refs: `manual.md:109, 168, 2554`.

### SETUP-040 — Step 4: Opening arrivals, Gatehouse, opening specialists
**Order (MUST, as written):** (a) opening arrivals; (b) Troupe places *Greybank's Gatehouse* at its covenant; (c) World places up to three specialists; all before anyone draws a card (`manual.md:170`).

**(a) Opening arrivals algorithm:**
For the five starting Situations, in **deal order**, for each position from I up to its starting position (track order ascending), resolve every escalation entry at that position using the canonical arrival algorithm (owned by `rules/situations.md` + `rules/creatures-and-holdings.md`):
- entries: grog → token Bound to that Situation; specialist → token, unused, **face up** (public entry names it); power token → power in slot, Strain 0, **face up** (public entry names it); muster point → temporary holding (`manual.md:1010–1029`); capacity and Unique summoning apply (`manual.md:1026–1028`);
- the shared arrival-step rule "first in creation order summons, later duplicates do nothing" applies if two same-step power entries name the same Unique power (`manual.md:1015`);
- any printed Drive triggered by an arrival event resolves immediately, before the next entry (COMPULSORY-events algorithm, SETUP-TIM-200).
Emit `OpeningArrivalsResolved {perSituation:[{situationId, positions:[...], arrivals:[...]}]}`.
**(b) Gatehouse:** create the Troupe holding *Greybank's Gatehouse* as a token at `covenant.holdings` (capacity 4; start at 1) (`manual.md:170, 940`). Emit `CovenantInitialised` (or fold into `SpecialistsPlaced`/`SetupCompleted`; protocol currently has no such event — fold into `SetupCompleted` payload per DEC-SETUP-03).
**(c) Opening specialists (player decision; CORE-002):**
- The World places **up to three** specialist tokens among the five starting Situations (`manual.md:170–173`). Placement is **public**; each token may be **face up or face down**; if face down, the profile is chosen privately (`PRIV:<world>`, never public until revealed; RC1.0 hidden-entry policy; CORE-002); each gets a new marker, is assigned to that Situation, `used:false`; zone capacity applies (≤4 support places shared with grogs, counting any opening-arrival creatures already there); unused placements are lost; "No later Situation grants opening placements" (`manual.md:173`).
- Commands (CORE-002; protocol alignment pending — SPEC-GAP-10): `PlaceOpeningSpecialist {situationId, profileId, faceDown}` up to three times, then `FinishOpeningPlacement {}`. Preconditions: `phaseStep=setup:specialists`, actor is World, fewer than 3 placements, target ∈ starting five, free support place, `profileId` ∈ the 16 names. Illegal → `ILLEGAL_COMMAND`/`ILLEGAL_TARGET`/`NOT_YOUR_TURN`, no mutation.
- Emit `SpecialistPlaced {situationId, tokenId, faceDown}` (CORE-002) per placement — public payload must not leak a face-down profile; `FinishOpeningPlacement` then continues SETUP-050.
`DECISION DEC-SETUP-03`: the Gatehouse placement (CORE-001.6) has no dedicated protocol event; it is folded into `DistrictDealt` (covenant state initialised) and asserted by `SetupCompleted`/state validation. (A future protocol revision may add `CovenantInitialised`.)
`DECISION DEC-SETUP-04`: opening-arrival creatures are public entries and enter face up, so they MUST NOT be hidden (RC1.0 hidden-entry policy, `manual.md:1020–1021, 2456, 2466`).
RC1.0 refs: `manual.md:170–173, 940, 1010–1029, 2456`.

### SETUP-050 — Step 5: Starting resources and state
**MUST initialise exactly:** (`manual.md:175–179`)
- six starting Troupe creatures: `effort=0`, no Fatigue; in play, public; `used=false`;
- `score=0` both; `recordedPoints=[]` both; Intel 0 everywhere; `holdMarker='unused'` for all Situations; no seals; no Steered state;
- reserve empty; deployed tools empty; prepared Plans empty; discard piles empty; resolved pile empty;
- both players **5 Supplies**; Troupe **2 Vis**; World Vis 0;
- day actions 0 (granted at first Dawn); World responses 0 (granted at first Dusk).
This is CORE-001.9; emit `ResourcesInitialized {seats:{troupe:{supplies:5,vis:2}, world:{supplies:5,vis:0}}}` (CORE canonical name; protocol's `StartingResourcesSet` is an alias — SETUP-080).
RC1.0 refs: `manual.md:175–179, 129–136`.

### SETUP-060 — Step 6: Shuffle and draw
Each player shuffles their own deck and draws five cards; **there is no mulligan** (`manual.md:181, 145`). Store deck order SRV, hand PRIV; public: hand size only. This is CORE-001.10; emit `HandDrawn {seat, count:5}` per seat (CORE canonical) plus private `CardDrawn` per card; protocol's `HandsDrawn` aggregate is an alias (SETUP-080).
RC1.0 refs: `manual.md:181, 144–145`.

### SETUP-070 — Step 7: Begin (first Dawn)
Start cycle 1 with the **first Dawn**. The first Dawn skips drift, refill and recovery (`manual.md:183`), then runs the ordinary every-Dawn steps (`manual.md:387–392`):
1. reset Night-use/Drive/Steer markers (no-op at setup) and clear Stun (none);
2. Fatigue→old (none), raise available effort on the six starting creatures from 0 to **2**;
3. income: both gain **3 Supplies** (5→8), draw **one** card (hand 5→6), take **four Day actions**;
4. enter Day: cycle 1 is odd → **World acts first** (`manual.md:392, 2559`).
This is CORE-020/026–028. Emit `DawnStarted {cycle:1, first:true}`, then the Dawn step events (CORE-026..028: `MarkersReset`, `StunCleared`, `FatigueAged`, `EffortRaised`×, `SuppliesGained`, `CardDrawn` PRIV, `DayActionsGranted`, `DayStarted`); protocol's `SetupCompleted` aggregate may be emitted once at the end as a convenience (state assertions below remain normative).
**First-Dawn validation:** no Situation moved; no refill; no recovery (recoveryDue false); queue unchanged; activeSituation none; beat budget not yet set.
RC1.0 refs: `manual.md:183, 387–392, 2559`.

### SETUP-080 — Setup events and visibility
Canonical setup events (CORE-001/002 names take precedence; protocol aliases in parentheses): `MatchCreated` (`GameCreated`), `DistrictDealt` (aggregates `SituationsDealt`+`QueueCreated`+`AsideSet`; payload: starting five with positions, queue ids PUB, set-aside count PUB, seed placement), `SeedPowerPlaced`, `ArrivalResolved` per entry (`OpeningArrivalsResolved` aggregate alias), `SpecialistPlaced` per placement (`SpecialistsPlaced` alias), `ResourcesInitialized` (`StartingResourcesSet` alias), `HandDrawn` per seat + `CardDrawn` PRIV (`HandsDrawn` alias), `GameStarted`, then first-Dawn events (`DawnStarted`, CORE-026..028). Public: dealt positions/definitions, queue order/ids, aside count, seed placement, arrival types/entries (public entries face up), public specialist placements, counts. Private/SRV: aside ids, deck order/order, hand cards, face-down profiles (World-private), seed value (`systems/protocol.md` §5; CORE-001).
`DECISION DEC-SETUP-05`: event names not in `protocol.md` (`StartingResourcesSet`) fold into `SetupCompleted` to avoid protocol churn; payload shapes fixed (no leakage).

### SETUP-090 — Setup validation checks (the exact list an implementation MUST run)
Run at data-build (D) and at `START_GAME`/post-setup (R). Any failure aborts with `INTERNAL_INVARIANT` at build, or `UNKNOWN_DATA` for missing data at runtime; never start a game that fails.

| ID | Phase | Check |
|---|---|---|
| `SETUP-VAL-01` | D | Component manifest reconciles to 165 = 6 starting creatures + 40 Troupe deck + 40 World deck + 30 Situations + 1 seed power + 16 specialist reference cards + 28 holding reference cards + 4 attached permanents (`manual.md:37, 104–118`). |
| `SETUP-VAL-02` | D | Troupe deck and World deck each define exactly 40 copies; every card id resolves; copy counts and rules names are internally consistent (changelog audit: 29/31 rules names, decks 40/40). |
| `SETUP-VAL-03` | D | Exactly 30 Situation definitions; 19 minor + 11 major; every definition has a tier, a track I..final, at least one route per stage per position, a Hold position = final−1 or `none`, a Secured award 0–3, a World award 0–3 (`manual.md:1862–1864`; data audit). Minors: final position IV and tight from III (`manual.md:185`); majors: final III–V (`manual.md:224`) and tight from II (`manual.md:234, 236`). |
| `SETUP-VAL-04` | D | Every Situation has one domain and one detail from the printed tables (`manual.md:923–931`), and one of the eight factions (`manual.md:919`). |
| `SETUP-VAL-05` | D | Every escalation line respects the printed-entry budget: minor ≤2 entries and no power; major ≤3 entries and ≤1 power (`manual.md:1029`). |
| `SETUP-VAL-06` | D | Every escalation entry resolves: grog → the faction's muster-point profile; specialist → one of the 16 profiles; power → one of the 13 power profiles (9 card/seed + 4 token-only; `manual.md:113`; RC1.0 audit); muster point → a World holding definition (temporary role). |
| `SETUP-VAL-07` | D | Every printed reward holding resolves to an existing definition on the correct side (Troupe reward = Troupe holding; World-concluded reward = World holding) (`manual.md:1035–1038, 1830`). |
| `SETUP-VAL-08` | D | Every faction's muster point appears on at least one of its Situations (`manual.md:1830` invariant); all eight factions have a muster-point arrival. |
| `SETUP-VAL-09` | D | Reference inventory: exactly 16 specialist profiles (unique names), 28 holdings (13 World / 15 Troupe), 4 attached permanents, 4 token-only powers, 9 named power-token profiles; every definition id unique and referenced (`manual.md:111–113, 1793–1861`). |
| `SETUP-VAL-10` | D | Six starting Troupe creatures: Aelia = power; Ysabel/Martin/Caterina/Bran/Tomas = specialists; every card has printed effort and its capabilities; `Greybank's Gatehouse` (Troupe holding) and `Custodian Under Water` (seed power) exist (`manual.md:106, 109, 1830`). |
| `SETUP-VAL-11` | D | Unknown keyword/domain/detail/faction strings cannot appear: validate card and Situation metadata against the declared sets; `keyword` is canonical (`tag` alias) (`manual.md:1052–1078`). |
| `SETUP-VAL-12` | D | Glossary consistency: 144 glossary terms; each maps to a spec ID; See-column refs resolve; no duplicate terms; aliases (`Tag`→`Keyword`) declared (`manual.md:2394–2543`; SETUP-GLOSS-03). |
| `SETUP-VAL-13` | R | Exactly two seats filled, one `troupe`, one `world`, and `START_GAME` sent by the host. |
| `SETUP-VAL-14` | R | Exactly five Situations dealt, all minor, at positions `[I, II, III, I, II]` in deal order, with `creationOrder` 1–5 (CORE-001.2); `arrivalsResolvedUpTo=0`; no duplicate definition ids among them. |
| `SETUP-VAL-15` | R | Queue exactly 13 face-up definitions in shuffle order; aside exactly 12 SRV ids; dealt + queue + aside = 30, pairwise disjoint. |
| `SETUP-VAL-16` | R | Seed power is *Custodian Under Water* face up in the power slot of the Situation with deal index 1, `strain=0`, unused, broken=false; that slot has no other power; the seed is not in any deck. |
| `SETUP-VAL-17` | R | Opening arrivals resolved in deal order, positions I..start ascending per Situation, before Gatehouse/specialists/draws; capacity and Unique limits respected; every arrival on a starting Situation's line up to its start resolved exactly once. |
| `SETUP-VAL-18` | R | Covenant: exactly one holding (Gatehouse), zero waiting grogs; capacity values (holdings ≤4, waiting grogs ≤3) initialised. |
| `SETUP-VAL-19` | R | Opening specialists: ≤3 placements; each target is one of the five start Situations; each token unique, assigned, unused; zone support count (arrivals + placements) ≤4; placement public; face-down profile recorded privately (World-private/server, never public); unused placements lost. |
| `SETUP-VAL-20` | R | Starting resources/state: both 5 Supplies (before Dawn), Troupe 2 Vis / World 0; Intel 0; effort 0; no Fatigue; scores 0; `recordedPoints=[]`; all Hold markers unused; no seals; reserve/resolved pile/equipment/prepared Plans/discards empty; hands 5 each; deck sizes 35 each; day actions/responses 0. |
| `SETUP-VAL-21` | R | First Dawn: no drift/refill/recovery; supplies 8/8; hands 6/6; starting creatures effort 2; four Day actions each; `cycle=1`, `activeSeat='world'`; no recoveryDue; queue unchanged. |
| `SETUP-VAL-22` | R | Determinism: same seed + same `START_GAME`/`SETUP_SPECIALISTS` command log ⇒ identical state hash and identical event log after setup (`replayHash`); seed recorded in log. |
| `SETUP-VAL-23` | R | Redaction: setup snapshots/events expose no SRV/PRIV fields (aside ids, deck order, hands, face-down profiles); public counts only. |
| `SETUP-VAL-24` | R | Idempotency: duplicate `START_GAME`/`SETUP_SPECIALISTS` returns `DUPLICATE_COMMAND` without mutation; illegal placement fails atomically. |

### SETUP-100 — Determinism and replay
`SETUP-VAL-22` is a release gate. Seed mode `random` draws the seed via the host's configured RNG in the server (outside the engine) and stores it; `manual` uses a supplied seed (test fixtures). Replays use the stored seed + command log; setup is part of the log (`GameStarted` + events).
RC1.0 refs: `manual.md:159` ("there is no fixed opening to memorise"), `manual.md:183`.

### SETUP-110 — Error handling
Setup errors use the phase controller's rejection path (CORE: `CommandRejected`) mapped to protocol codes: `ILLEGAL_COMMAND` (wrong actor/phase), `ILLEGAL_TARGET` (placement target/capacity), `NOT_YOUR_TURN` (Troupe/other sends World's specialist command), `DUPLICATE_COMMAND`, `UNKNOWN_DATA` (invalid/missing definition), `INTERNAL_INVARIANT` (SETUP-VAL-* runtime failure), `VERSION_MISMATCH` (specVersion ≠ RC1.0.0). No partial mutation on failure.

---

## 2. Glossary contract (index, not normative)

### SETUP-GLOSS-01 — Status (MUST)
The Glossary is a **lookup index**: `manual.md:2394–2396` ("Glossary", "Section numbers refer to Part One"). Manual 2 states the authority rule: "The Glossary is the index and the rules chapters are normative; where they differ, the chapters control." (`manual2.md:68`). Implementation MUST treat it as a UI lookup/index mapping term → chapter anchor/rule ID. It MUST NOT be the source of a rule, cost, cap or algorithm; the engine constants and spec files are.

### SETUP-GLOSS-02 — Required structure (build artifact)
A generated `glossary.json` (build-time from `manual.md:2398–2543`) with one entry per term: `{term, aliases[], definitionText, seeRefs[{chapter}|{section}], specIds[], dataDerived:boolean}`. RC1.0 has **144 terms**; build MUST fail if the parsed count or required fields differ (`SETUP-VAL-12`). Keep `manual.md:line` for traceability. The client renders `definitionText` verbatim; it MUST NOT re-derive rules from it.

### SETUP-GLOSS-03 — Mapping/validation rules (MUST)
1. Every term maps to ≥1 spec ID (this package) or a declared external concept (e.g. flavour words). Terms owned by the aftermath/scoring/setup domain map as in SETUP-GLOSS-04; other terms are owned by CORE/CREAT/REF specs and must be mapped there.
2. Every `See` reference MUST resolve to a real chapter/section in RC1.0, including the named front-matter sections used by several entries ("Components", "Setup"). **SPEC-GAP-11** records that `manual.md:2396` says "Section numbers refer to Part One" while See cells cite "Components"/"Setup"; resolution: treat named sections as valid targets and note it in the index build.
3. Numbers appearing in glossary definitions (caps, limits, counts) MUST equal the canonical constants used by the engine; a build check compares them (e.g. Situation-income cap 4, hand limit 7, Supplies max 12, Vis max 3, Intel max 2/site, six beats, 3 responses/Dusk, 3 prepared Plans, 4 holdings/3 waiting grogs, zone 1 power/4 support/1 holding). `manual.md:208, 129–136, 147, 2464, 2543`.
4. Data-derived lists (factions, domains/details, component inventory) MUST come from `data/` schemas, not the glossary prose; the glossary is a display index for them.
5. Aliases: `Tag` is an alias for `Keyword` (`manual.md:2533, 2475`); use `Keyword` canonically in code/UI (`systems/PLAN.md` D9). A term with an alias gets `aliases:[secondary]`.
6. Deprecated/renamed vocabulary MUST be flagged, not silently accepted (SETUP-GLOSS-05 lint).

### SETUP-GLOSS-04 — Term → spec-ID map for this domain (excerpt; complete in traceability)
| Glossary term(s) | Normative owner | Spec ID(s) |
|---|---|---|
| Aftermath | Aftermath pipeline | `AFT-001..Aft-180` |
| Recorded points | Scoring ledger | `SCORE-000, SCORE-010, SCORE-020` |
| Situation income | Cap/categories | `SCORE-030, AFT-140` |
| Cap (Situation income) | Cap | `AFT-140, SCORE-030` |
| Hold, Hold position | Hold timing/markers | `AFT-130, AFT-140, SCORE-040` |
| Sacrifice | Capacity step | `AFT-150` |
| Depart / Resolved pile | Departure machine | `AFT-200, AFT-210` |
| Recovery | Recovery machine | `AFT-230..AFT-270` |
| Reward holding | Step-3 rewards | `AFT-120 (3e/3g)` |
| Conclude, World-concluded | Capture/step 3 | `AFT-110, AFT-120, SCORE-010` |
| Secured / Salvage / overrun / Withdraw | Endings + scoring | `AFT-110, SCORE-010` (rules home: core-loop) |
| Concede / Prevent / Negate | Night endings | core-loop (CORE), recorded by `SCORE-010 #5/#6` |
| Containment, Contain | Containment | `AFT-010` (+ core-loop Day action) |
| Response | Response economy | core-loop (CORE); step-1 discharge `AFT-010` |
| Score / Win | Scoring/end | `SCORE-050, SCORE-060, SCORE-END-01` |
| Setup / Queue / Situation pool / Deck / Hand | Setup/reference | `SETUP-020..070, SETUP-VAL-14/15/20` |
| Zone / Zone capacity | Situations/zones (CORE) | `rules/situations.md`; consumed by `AFT-240` |
| Unique | Powers/CREAT + recovery | `rules/creatures-powers.md`; `AFT-240` |
| Keyword / Tag | Keywords (CREAT) | `rules/holdings-intel-tags.md`; alias rule `SETUP-GLOSS-03.5` |

### SETUP-GLOSS-05 — Canonical lexicon and stale-term lint
RC1.0 applied a canonical lexicon (changelog decision 5). Implementations MUST use the right-hand column in code, events, UI and test names (`systems/PLAN.md` D9):

| Deprecated / older form | Canonical RC1.0 form | Evidence |
|---|---|---|
| K3 | RC1.0 | `manual.md:1`; `manual2.md:1` |
| pending points | **recorded points** | `manual.md:197, 177, 2499` |
| Ethereal source | **Ethereal piece** | `manual.md:2454, 2369–2379` |
| public source (entry identity) | **public entry** | `manual.md:2456, 2466, 1020` |
| Recover a Plan | **Reclaim a Plan** | `manual.md:2497` |
| bound Plans / a Plan bound at a Situation | **placed at a Situation / unbound** (Bound = lifetime keyword only) | `manual.md:2414, 2493` |
| trait (rules trait) | **keyword** (tag = alias) | `manual.md:1052–1056, 2475` |
| one-shot Supply gain/loss | **instantaneous Supply gain/loss** | `manual.md:754, 2367` |
| liquidation | *(removed; no procedure)* | `manual.md:148` (no longer present in RC1.0) |
| copy limits | *(removed)* | `manual.md` audit |
| live grog profile | **grog profile / current grog profile** | `manual.md:960–974, 2463` |
| Steered marker | **daily Steer marker** (World only) | `manual.md:117, 125, 2525` |
| “pending” (as points) | **recorded** | `manual.md:197` |

**Lint rules (build CI):** fail on the left-hand forms outside allowed contexts. Allowed exceptions: `pending` remains legitimate only for **pending intervention effects/choices** (`manual.md:532, 574–575, 1121`); `Bound` remains legitimate as the lifetime keyword (grogs, temporary holdings, attachments — `manual.md:1063`) and in the sentence "Bound to that Situation" for grogs (`manual.md:942, 995, 1019`).
**SPEC-GAP-03 (lexicon leftovers):** the RC1.0 stale-term audit claims 0, but three surviving usages of the old Plan vocabulary exist: `manual.md:810` ("a prepared Plan bound there"), `manual.md:1679` (Transfer Preparations: "prepared Plan bound to a live Situation… make it unbound") and `manual2.md:86` ("That binds them there. At most three prepared Plans per player may be bound or unbound."). Resolution: read them as placed at a Situation/unbound; scrub text in the next editorial pass.

### SETUP-GLOSS-06 — Where the glossary can mislead (guardrails)
Cases where the index is intentionally terse; implementation must defer to chapters/specs:
1. **Hold** ("offers 1 World point. If paid, mark it used…") — the full provisional-record/cap mechanics are `AFT-130/AFT-140`, not the glossary entry (`manual.md:2468`).
2. **Aftermath** ("the scoring phase") — it is an 8-step pipeline including non-scoring steps (`manual.md:2402, 831–878`).
3. **Overrun** ("+1 point, Fatigue on everyone committed") — omits carried-grog destruction; chapter/spec rules: `manual.md:501–505`, core-loop.
4. **Used marker** — omits grogs (their interventions mark used, `manual.md:993`); use the CREAT spec.
5. **Situation income** (lower-case definition) — includes only conclusions + Holds; cap details in `SCORE-030`.
6. **Response** — also spendable by discharge at Aftermath step 1 (glossary omits it; `manual.md:459, 837, 2429`).
Guardrail: the glossary's `See` target is the rule home; the summarized sentence is never authoritative.

---

## 3. Quick Reference contract

### SETUP-QR-01 — Status and rule (MUST)
`manual.md:2547–2587` is a **non-normative summary**; the chapters are normative (`SETUP-000`). The QR is optimised for table lookup, not completeness: it compresses Setup to four steps and explicitly points to the full procedure (`manual.md:2557` "Full seven-step procedure: [Setup](#setup)."), and it restates action parameters without every eligibility clause. The engine/UI MUST derive legality from the normative specs; the QR may be surfaced as a reference page only, labelled "summary — chapters control".
Manual 2's near-copy is a teaching derivative, and M2 labels both its term table ("teaching summary… chapters are normative", `manual2.md:68`) and its diagram ("simplified teaching layout… canonical table in chapter 2", `manual2.md:91`).

### SETUP-QR-02 — Mapping table (every QR block → normative home)
| QR block (line) | Content | Normative owner(s) | Spec IDs |
|---|---|---|---|
| Win (2549) | score 10+/cycle-10 end check | Scoring | `SCORE-060`, `SCORE-END-01` |
| SETUP 1–4 (2551–2555) | compressed setup + pointer to Setup | Setup | `SETUP-001..070`; mapping check `SETUP-VAL-14/16/19/20/21` |
| DAWN (2559) | drift/refill/arrivals/recovery/reset/income | Core loop | `CORE-*` (Dawn); this file's `SETUP-070` for first Dawn |
| DAY (2561–2564) | action costs/limits | Core loop + creatures/holdings | `CORE-*`, `CRE-*`, `HOLD-*`; parameters verified in SETUP-QR-03 |
| DUSK (2566) | discard/Intel/commit/decline/responses | Core loop | `CORE-*`, `NIGHT-*` |
| NIGHT (2568) | beats, windows, event ordering | Night/Challenge | `NIGHT-*`; event algorithm `SETUP-TIM-200` |
| CHALLENGE steps 1–7 (2570–2577) | Challenge pipeline | Challenge | `NIGHT-*` (+`SETUP-TIM-300/400`) |
| Concede / Fail / Attempt close (2579) | stage outcomes/cleanup | Challenge/Core | `NIGHT-*`, `SETUP-TIM-400` |
| END (2581) | ending/overrun outcomes | Night endings | `SETUP-TIM-100` (ending hierarchy) |
| AFTERMATH (2583) | 8-step summary | Aftermath + scoring | `AFT-001..180`, `SCORE-010/030/060` |
| REMEMBER (2585) | profiles/arrivals/attachments/slots/Intel/tight | Situations, creatures, holdings | `SIT-*`, `CRE-*`, `HOLD-*`, `INTEL-*` |

### SETUP-QR-03 — QR consistency checks (CI MUST run)
For each QR parameter/clause that duplicates a normative rule, a test asserts equality (these are the historically drifted items; RC1.0 has them aligned):
1. Setup: five minors at `[I,II,III,I,II]`, 13 queue, 12 aside, seed at first II, ≤3 specialists, 5 Supplies/2 Vis/5 cards, first Dawn skips drift/refill/recovery, 8 Supplies/6 cards/effort 2/four actions, World first (`manual.md:2552–2555` vs `163–183`).
2. Dawn keeps: "reset uses/Drives and daily Steer, clear Stun; keep seals/Strain/broken state; Fatigue becomes old; effort to 2 (1 fatigued)" (`manual.md:2559` vs `387–392`).
3. Day: `Seal (free; unsealed stage, other route open)` ↔ seal legality (`manual.md:2564` vs 240–258); `Contain (1; power with Strain, including reserve, −2)` ↔ `manual.md:434, 764`; `Demobilise (1; power with Strain at 0, including reserve)` ↔ `manual.md:435`; `Hire (creates the holding's named grog)` ↔ `manual.md:941–945`; `Reconnoitre (1 effort)`, `Distil (1 effort +2)`, `Rest (1…)`, `Disperse (3 +1 effort)` ↔ ch.3 action table.
4. Dusk/Night/Challenge/Concede/End lines ↔ ch.3–5 (windows: Challenge/anchor both; Reconnoitre/Regroup Reply-only; Withdraw neither; last-beat endings; overrun from Prevent/Negate on last beat) (`manual.md:2566–2581` vs 447–512, 543–607).
5. Aftermath line: Hold "still live after departures, at/past Hold and unpaid; offers 1, unless Hold: none"; World award "printed minus 1 if its Hold was paid, minimum 0"; "Step-4 panel effects still apply"; unpaid conclusions give rewards and depart; concessions/overruns uncapped (`manual.md:2583` vs `852–866`).
6. Win line ↔ `manual.md:210`.
`DECISION DEC-SETUP-05`: these checks live in `systems/testing/vectors/aftermath.md` (`SETUP-VEC-*`) so a QR/rule drift fails CI.

### SETUP-QR-04 — Known acceptable omissions
The QR may omit: full setup procedure (pointer at 2557), rare eligibility clauses, card-specific windows, recovery detail, hidden-information detail, and per-card costs. The UI MUST NOT present QR-only statements as legality; it links to the normative reference page or the spec-derived help text.

---

## 4. Timing appendices as algorithms

The RC1.0 appendix `# Timing and edge cases` has four sections (`manual.md:2335–2390`). These are normative; the engine implements them as algorithms below. They are called from the core-loop/Night specs.

### SETUP-TIM-100 — Ending hierarchy (three levels)
RC1.0 `manual.md:511`: "An attempt ends: clear, fail, Prevent or Negate. The stage or endeavour then resolves: Secured, Salvaged, Withdraw or overrun. A Situation then departs: Secured, Salvaged, World-concluded or Sacrificed. Each level is a separate question."
**Algorithm `resolveEndings`** (called at attempt end; consumed by Aftermath AFT-110):
```
attemptResult ∈ {clear, fail, prevent, negate}          # step 7 / step 4 / step 5
if attemptResult == clear and stage == securing:
    endeavourResult = (anyClauseConcededThisEndeavour ? salvaged : secured)
elif attemptResult ∈ {prevent, negate} and beatBudgetExhausted:
    endeavourResult = overrun
elif attemptResult == fail and beatBudgetExhausted:
    endeavourResult = overrun
elif withdraw chosen:                                  # only Troupe, any beat
    endeavourResult = withdrawn
elif last beat and stage in {approach, undertaking} and stageCleared:
    endeavourResult = overrun                           # ch.5 last-beat rule
else:
    endeavourResult = null                              # continue Night
# Aftermath mapping (no Situation departs during Night):
departureReason = secured  if endeavourResult == secured
                = salvaged if endeavourResult == salvaged
                = worldConcluded if situation.position == finalPosition (and not secured/salvaged)
                = null otherwise   # non-final overrun/withdraw target stays
```
Rules encoded: clearing Securing ends the endeavour immediately, even last beat (`manual.md:497–499`); any concession during the endeavour ⇒ Salvage (`manual.md:499, 653`); Prevent/Negate ending the sixth beat's attempt ⇒ overrun (`manual.md:507`); last-beat Approach/Undertaking clear ⇒ immediate overrun (`manual.md:654`); a new endeavour never inherits cleared stages (`manual.md:509`); a Situation only departs at Aftermath step 3/6 (`manual.md:844–866, 884`).
Cross-refs: CORE/NIGHT spec owns the attempt/stage resolution; this table is the contract for the `nightOutcome` consumed by `AFT-001`.

### SETUP-TIM-200 — Compulsory events within actions
RC1.0 `manual.md:2339–2348`: record an event when it happens, resolve every applicable compulsory Drive and resulting break **before continuing to the next instruction**; simultaneous Drives use Situation creation order (RC1.0 removed the old "then power order"); finish any compulsory chain; these events grant neither player another intervention or Reply.
**Algorithm `recordEventAndResolveCompulsory(state, event)`**:
```
record event in the action/step journal
loop:
  pending = compulsoryTriggers(event)      # Drives whose printed event matches, per power
  if pending empty: break
  order pending by creationOrder (ascending; tie: power id)    # deterministic
  for each trigger: fire Drive (+1 Strain), mark driveFired; if Strain hits 3 → resolve break
      break = reveal + retreat one position (unless caused by clean anchor) + end ongoing obstruction
      nested events from break/retreat (e.g. arrival at new position? none on retreat) recurse
  # continue loop until no compulsory triggers remain
continue with the next instruction
```
Applied at these hooks (RC1.0 appendix §Compulsory events, `manual.md:2343–2348`):
- **Reconnoitre:** after paying effort, record the Reconnoitre event, resolve Drives/breaks, then gain Intel or reveal the declared item; an item already revealed by a Drive yields no further reveal/retarget/refund (`manual.md:2343`).
- **Troupe reveal:** show identity, resolve Drives/breaks before another Intel spend/reveal/step; invoked-Plan reveal is paid (below); a World reveal for activation or a Drive reveal is not a Troupe reveal (`manual.md:2344`).
- **Plan invocation:** check legal choices/affordability → pay and reveal together → record invocation, any spell Cast, and for a Troupe invocation its troupe reveal → resolve Drives/breaks before next printed choice/effect/step (`manual.md:2345`).
- **Allocation:** pay and freeze whole package → resolve all commitment Drives/breaks before checking Negate; base Cast at step 6 resolves its own Drives/breaks before Counter-Magic (`manual.md:2346`).
- **Anchor:** a Drive can break the power whose anchor is attempted; ordinary break/retreat resolves immediately; the paid attempt continues with the declared anchor/leader and has no second break at the final check (`manual.md:2348`).
Invariants: no intervention/Reply windows are created; no double-resolution of the same Drive (driveFired per cycle); breaks resolve exactly once per Strain-3 crossing; all ordering deterministic.

### SETUP-TIM-300 — Reading changed requirements (panel/route re-read)
RC1.0 `manual.md:2350–2367`. Applies at Challenge step 4 and whenever requirements must be re-read:
1. Re-read the **declared route from the current panel**; apply its printed persistent requirement changes. Do not start from an earlier intervention's result (`manual.md:2354`).
2. Keep the capabilities named at invocation; check the intervention's printed eligibility against the just-read requirements and current levels (`manual.md:2355`).
3. If the intervention survives and is eligible, apply its changes **once**, within ordinary clause/level limits; never apply a transformation to its own already-changed result (`manual.md:2356`).
4. If a named clause is missing or another condition fails, the modifier does nothing on this read; no new choices/refund/reset; re-use these steps if the panel changes later; do not remember previous results (`manual.md:2357`).
Card-specific transformation table: The Gossip With Two Voices, The Merchant of Unlikely Certainties, The Visitor Who Knows a Better Way (`manual.md:2361–2365`) — encode as pure functions `applyModifier(current requirements, named choices) -> requirements` with their legality guards; Potent interactions as printed.
Fixed choices (`manual.md:2367`): named choices stay fixed for the attempt; final check uses current requirements against frozen sources; no route change/reallocation/extra boost/Cast. A power break ends ongoing modifiers/restrictions/suppression including effects applied at step 4; instantaneous Supply changes already resolved are neither reversed nor repeated (`manual.md:2367`).

### SETUP-TIM-400 — Ethereal at attempt close
RC1.0 `manual.md:2369–2379`. Algorithm:
1. **Consumption:** the first **paid intervention** or **committed contribution** consumes an Ethereal piece; mark consumed but keep it in play until attempt close with state/permissions intact. Reveal, carrying, declaration, compulsory Drive are not use; a cancelled intervention or suppressed contribution still consumes (`manual.md:2371`).
2. **Close (whenever an attempt ends, including early Prevent/Negate):** (a) resolve the attempt's outcome first, including ordinary consequences if it ends/overruns the endeavour — paid costs, recorded Casts and frozen contributions remain; cleanup does not undo them; (b) discard invoked Plans normally; (c) remove each consumed Ethereal piece still in play and apply attachment rule if it was a host — a removed token stops existing, a removed card goes to its owner's discard pile; if the source already left play do not remove it again (`manual.md:2373–2377`).
3. A carried grog already destroyed by an overrun is not removed a second time (`manual.md:2379`).
Invariant: each consumed piece is removed exactly once; cleanup events are ordered outcome→plans→ethereal.

### SETUP-TIM-500 — Attachments when pieces leave
RC1.0 `manual.md:2381–2390`. Attachment record: `{attachmentId, hostPermanentId, owner, controller, face}`. Algorithm `cleanupAttachments(piece, outcome)`:
| Case | Action | Evidence |
|---|---|---|
| Host leaves play | Discard the attachment to its owner's discard pile (no unattached-in-play state) | `manual.md:2383` |
| Secure of a Situation | Discard attachments on the Secured Situation **and on every creature assigned there before survivors move to reserve**; attachments on the visiting Troupe party are outside this cleanup and travel home with surviving hosts | `manual.md:2385` |
| Other Situation departure | Discard attachments on the departing Situation; attachments on surviving assigned powers/specialists/permanent holdings follow them to reserve (inactive); a temporary holding or Bound grog stops existing so its attachments are discarded | `manual.md:2386` |
| Creature leaves play (anchor removal, Ethereal cleanup, Disperse, overrun destroying carried grog) | Discard that host's attachments; a power that merely breaks stays in play with its attachments | `manual.md:2387` |
| Creature survives and moves (Relocate, summon, recovery, returning home) | Attachments follow the host; no independent reattachment action | `manual.md:2388` |
Meta-rules: apply the host's actual outcome **once**; an already-discarded attachment is not discarded again; visiting-party attachments survive Secure only while their hosts survive (`manual.md:2390`).
Cross-ref: departure/sacrifice/recovery callers in `AFT-210/AFT-220/AFT-240`; CREAT specs own attachment creation/movement.

---

## 5. End-of-game and match-concession handling

### SCORE-END-01 — Game end (normative home: scoring)
The game ends after the step-7 award if **either score ≥10** or **this is the tenth cycle's Aftermath**; higher score wins; tie = draw (`manual.md:210, 2549`). Full algorithm and event ordering are `SCORE-060`; the Aftermath controller stops immediately and skips step 8 (`manual.md:871`). Result payload per protocol `GameEnded {result:{winner, troupeScore, worldScore, reason:'score'|'cycles'}}`.
`DECISION DEC-SETUP-06`: where the QR says "at Aftermath step 7, either score at 10+ ends the game, as does the end check in the tenth cycle" (manual.md:2549), this means: one check at step 7 in every cycle with both conditions (score, cycle 10); the game ends on the first Aftermath where either holds.

### SCORE-END-02 — Match concession
Either player MAY concede the whole match at any time (`manual.md:212`); this is distinct from conceding a Challenge clause. Command `CONCEDE_MATCH` (`systems/protocol.md` §2.2) → opponent wins immediately; emit `MatchConceded`, then `GameEnded {result:{winner: opponent, reason:'concession', *scores*}}`; status ended; reject further in-game commands with `GAME_ENDED`. Legality/score semantics per `SCORE-070`. This includes during Night/Challenge/Aftermath/Dawn; during setup before both seats are filled it is rejected.

### SCORE-END-03 — Post-game state
After `GameEnded`: `meta.status='ended'`; `meta.result` set; no further phase transitions; queries (`project`, `replayHash`, `scorePreview`) remain available; snapshot/log frozen; the server keeps the event log for replay/audit. A rematch is a new game (new seed); out of v1 scope.

### SCORE-END-04 — End-of-game events and redaction
Events `GameEnded`/`MatchConceded` are public. Their payloads include both scores only — never hidden info (deck/hands/identity). The final projection marks the game ended; the client shows the result screen and disables commands.

---

## 6. Decisions, SPEC-GAPs and cross-references

### New DECISION log (this file)
| ID | Decision | Default |
|---|---|---|
| `DEC-SETUP-01` | Shuffle algorithm | Fisher–Yates descending index via seeded PRNG; version pinned to `RC1.0.0` (CORE-001; DEC-CORE-01 stream partition) |
| `DEC-SETUP-02` | Randomness scope | engine setup consumes RNG in exactly the SETUP-010 order; no other randomness |
| `DEC-SETUP-03` | Gatehouse/setup events | fold covenant init into `SetupCompleted` payload (no new event required) |
| `DEC-SETUP-04` | Opening-arrival faces | public entries enter face up (specialist/power names printed; grogs named profile) |
| `DEC-SETUP-05` | QR consistency tests | parameter-equality vectors in `aftermath.md` (`SETUP-VEC-*`) |
| `DEC-SETUP-06` | QR Win line | one step-7 check per cycle with both conditions (score / tenth cycle) |
| `DEC-SETUP-07` | Glossary data | generated `glossary.json` index; UI renders, engine never parses |
| `DEC-SETUP-08` | Setup specialist command | CORE-002 `PlaceOpeningSpecialist` ×≤3 + `FinishOpeningPlacement`; public placements, private face-down profile (SPEC-GAP-10 is protocol naming only) |
| `DEC-SETUP-09` | Validation gate | all SETUP-VAL-* are release gates; build fails on data checks, table creation refuses on runtime failures |
| `DEC-SETUP-10` | Manual 2 use | implemented as teaching/help content only; never a rules source |
| `DEC-SETUP-11` | Timing appendix ownership | the four algorithms are implemented in engine helpers called by core/Night; this file fixes their contract |
| `DEC-SETUP-12` | Command/event naming aliases | canonical = CORE/AFT spec names (`CreateMatch`, `PlaceOpeningSpecialist`, `FinishOpeningPlacement`, `ConcedeMatch`, `PLACE_RESERVED_PERMANENTS`, `DistrictDealt`, `ResourcesInitialized`, `HandDrawn`, `PointRecorded`, `OldFatigueRemoved`, `RecoveryCompleted`); protocol UPPER_SNAKE names are accepted as wire aliases until protocol.md is reconciled (SPEC-GAP-10/16) |

### SPEC-GAPs raised by this file
| ID | Location | Problem | Recommended fix |
|---|---|---|---|
| `SPEC-GAP-10` | `systems/protocol.md:53` vs `systems/rules/core-loop.md` CORE-001/002 | Protocol's setup surface is `START_GAME {}` only: it has no command for the World's up-to-three opening specialist placements (CORE-002 `PlaceOpeningSpecialist`/`FinishOpeningPlacement`) and no `CreateMatch` seed/player payload. CORE already specifies the commands. | Protocol.md must adopt CORE-001/002 commands (`CreateMatch`, `PlaceOpeningSpecialist`, `FinishOpeningPlacement`) — see SPEC-GAP-16 for the full naming-drift batch. |
| `SPEC-GAP-11` | `manual.md:2396` vs `2430, 2438, 2443, 2464, 2496, 2520, 2530` | Glossary says "Section numbers refer to Part One" but several See cells cite named front-matter sections ("Components", "Setup"). | Treat named sections as valid targets; note in the glossary index build. Editorial fix next pass. |
| `SPEC-GAP-12` | `systems/domain-model.md:100` | `steeredToday` is declared inside `SituationState` but commented "stored on World, not Situation"; RC1.0 has one **daily** Steer marker on the World, not per-Situation (`manual.md:125, 2525`). | Move to `PlayerState.world` as `dailySteerUsed:boolean`; reset at Dawn; setup validates false (SETUP-VAL-20). |
| `SPEC-GAP-13` | `systems/domain-model.md:216` | Departure paragraph still mentions a "Steered marker" that RC1.0 removed (only the daily Steer marker exists). | Delete "Steered marker"; keep "seals vanish". |
| `SPEC-GAP-14` | `manual.md:2533` | `Tag` is now an alias of `Keyword` but both glossary entries remain (`Tag | Alias for keyword`, `Keyword | …`). Fine as an index, but generated data must expose one canonical `keyword` field and an alias list. | Glossary build emits `aliases:['Tag']` on Keyword; no separate `Tag` concept in data. |
| `SPEC-GAP-15` | `manual.md:810` (Intel reveal text) | See SPEC-GAP-03: the same stale "bound" Plan vocabulary appears in the Intel reveal rule; the lint must include chapter text, not only the front matter. | Fold into SPEC-GAP-03 cleanup. |

### Cross-reference summary
| Interface | File |
|---|---|
| Command/event envelope, redaction, error codes | `systems/protocol.md` |
| Canonical entities/state fields | `systems/domain-model.md` |
| Determinism, seeded RNG, authority | `systems/architecture.md` |
| Setup-produced initial state consumed by Dawn | `systems/rules/core-loop.md` |
| Situation/zone/arrival algorithms called from Setup and Aftermath | `systems/rules/situations.md` |
| Creature/power/holding teardown helpers | `systems/rules/creatures-powers.md`, `rules/holdings-intel-tags.md` |
| Aftermath/scoring/end check | `systems/rules/aftermath-scoring.md` |
| Setup phase resolution ownership (CORE-001/002/020) | `systems/rules/core-loop.md` (CORE) | CORE-001..003, CORE-020..028; this file adds reference contract + validation |
| Data counts/schemas used by SETUP-VAL-* | `systems/data/`, `systems/data/schema/` (REF) |
| Tests for this file | `systems/testing/vectors/aftermath.md` (`SETUP-VEC-*`), `systems/testing/acceptance.md` |
| Traceability | `systems/traceability.md` |
