# SITUATIONS — implementation specification (RC1.0)

**Deliverable:** S6 · **Owner:** WS1 (CORE analyst) · **Status:** draft for Lead integration.
**Contents:** 31 SIT rules · 19 situation-domain events (plus borrowed CRE/AFT events) · 9 DEC-SIT decisions · 6 SPEC-GAP-SIT · engine API + data contract.
**Normative source:** RC1.0 `manual.md` (§Setup, ch.2, ch.3 Dawn/Day, ch.7 Breaking, ch.10 departures, ch.11 Escalation/Rewards, ch.12 Unique/Attachments, appendix "Compulsory events"). Line refs are to `manual.md` at time of writing. Companion files: [`core-loop.md`](core-loop.md) (CORE-*, NIGHT-*), `domain-model.md`, `protocol.md`, `effect-dsl.md`; `DATA-*` (REF) owns the extracted Situation dataset; `AFT-*` (PROC) owns Aftermath capture/departures/scoring; `CRE-*` owns creature/power state. RFC 2119 language; IDs `SIT-*`; fields camelCase; events past tense.

---

## 1. District entities and runtime state

### 1.1 `DistrictState` (PUB except as noted)

| Field | Type | Notes |
|---|---|---|
| `situations` | `SituationInstance[]` | all live Situations (normally 5; may briefly exceed) |
| `queue` | `{cardId, situationDataId}[]` | face-up public order; index 0 = head; "next two" = head + 1 (SIT-063) |
| `setAside` | `situationDataId[]` | SERVER (contents unseen; count PUB) |
| `resolved` | `{situationId, reason}[]` | public resolved pile (SIT-052) |
| `creationCounter` | int | monotonic; last creation order issued (SIT-023) |
| `recoveryDue` | bool | set by any departure (AFT-*) |

### 1.2 `SituationInstance` — the mutable runtime object

| Field | Type | Default | Visibility | Notes |
|---|---|---|---|---|
| `situationId` | string | — | PUB | stable instance id |
| `dataId` | string | — | PUB | key into Situation data (DATA-*); both players know all card text |
| `position` | int (1..`finalPosition`) | start position | PUB | Roman numerals I..V in UI |
| `creationOrder` | int | — | PUB | arrival order; settles simultaneous Drives (CORE-023) |
| `enteredCycle` | int | — | PUB | cycle of entry |
| `holdMarker` | `unused / paid` | `unused` | PUB | Hold used only if its point is paid at cap (AFT) |
| `holdIncomeProvisional` | bool | false | PUB | set at Aftermath step 4, resolved at step 5 (AFT-030) |
| `seals` | `{stage: "approach"/"undertaking"/"securing", route: "A"/"B"}[]` | [] | PUB | ≤1 per stage; permanent |
| `intel` | int 0–2 | 0 | PUB | Troupe counters |
| `powerSlot` | `PowerInstance / null` | null | PUB (identity if hidden PRIV/SERVER, SIT-072) | |
| `supportPlaces` | `CreatureInstance[]` (specialists + grogs) | [] | PUB type/markers; identity per CRE-* | max 4 |
| `holdingSlot` | `HoldingInstance / null` | null | PUB | at most 1 World holding |
| `situationAttachments` | `AttachedPermanentInstance[]` | [] | PUB | not slot-limited |
| `placedPlans` | `PreparedPlanInstance[]` | [] | PUB owner/marker/paid, identity PRIV unless known | not permanents |
| `newlyEnteredThisDawn` | bool | false | SERVER/derived | refill bookkeeping |
| `advancedThisDawn` | bool | false | SERVER/derived | drift bookkeeping |
| `resolvedArrivalPositionsThisStep` | int[] | [] | SERVER | repeated-summon guard (SIT-060/061) |
| `departedReason` | `secured/salvaged/worldConcluded/sacrificed` / null | null | PUB | set on departure |

### 1.3 Other zone-related objects (owned by CRE-* / AFT-*; listed for interface)

- `ReserveState{ powers[], specialists[], permanentHoldings[] }` — public, always face up, no abilities/Drives, keeps Strain/broken/used/attachments (RC1.0 273).
- `CovenantState{ holdings[] (≤4), waitingGrogs[] (≤3) }` and `TroupeEquipment{ deployedTools[] }` (RC1.0 306, 118).
- `HiddenIdentity` — profile/card chosen privately; `PRIV:<controller>` + SERVER; revealed per SIT-072/RC1.0 ch.9.

---

## 2. Situation data contract (S11 DATA-*)

**SIT-001 — canonical data shape.** Each Situation is one record; all fields are immutable card data (prose card text is derived by UI). The engine reads only these fields; `DATA-*` MUST validate them.

```json
{
  "dataId": "belowTheDrownedScriptorium",
  "rulesName": "Below the Drowned Scriptorium",
  "tier": "minor",
  "finalPosition": 4,
  "holdPosition": 3,
  "tightThreshold": 3,
  "securedAward": 2,
  "worldConclusionAward": 2,
  "faction": "theRiver",
  "domain": "Mundane",
  "detail": "Learning",
  "hardRoutes": { "approach": "A", "undertaking": "A", "securing": "A" },
  "panels": [
    {
      "position": 1,
      "routes": {
        "approach": { "A": [{ "capability": "lockwork", "level": 2 }, { "capability": "stealth", "level": 1 }],
                      "B": [{ "capability": "force", "level": 3 }] },
        "undertaking": { "A": [{ "capability": "lore", "level": 3 }],
                         "B": [{ "capability": "magic", "level": 2 }, { "capability": "lockwork", "level": 1 }] },
        "securing": { "A": [{ "capability": "force", "level": 2 }, { "capability": "lore", "level": 1 }],
                      "B": [{ "capability": "stealth", "level": 2 }, { "capability": "magic", "level": 1 }] }
      },
      "panelEffects": []
    }
  ],
  "escalation": [
    { "position": 2, "entries": [{ "kind": "grog", "profileName": "riverSpirit", "bound": true }] }
  ],
  "rewards": { "secured": "friendsAtTheArchive", "worldConcluded": null },
  "keywords": []
}
```

- `holdPosition = null` encodes **Hold: none** (RC1.0 233). It MUST equal `finalPosition − 1` whenever non-null (validated in cards).
- `tightThreshold` = 3 for minors, 2 for majors (RC1.0 234–236).
- `panels` MUST contain exactly one entry per position 1..`finalPosition`; each stage has exactly routes `A` and `B`, each with 1–3 distinct capabilities at level 1–3 (RC1.0 224–227, 340).
- **Struck/closed routes are NOT stored data**: closure is derived from `tightThreshold` + `hardRoutes` + seals (SIT-010). `DATA-*` must validate that the printed struck marks agree with the derivation; this removes a stale-flag class (`DEC-SIT-01`).
- `hardRoutes[stage]` is constant across the whole track (RC1.0 cards print one ◆ per stage; if data ever varies per panel, raise SPEC-GAP-SIT-01).
- `escalation` entries: `kind ∈ {grog, specialist, power, musterPointHolding}`; minor ≤2 entries, never a power; major ≤3, ≤1 power (RC1.0 1029). `grog` carries `profileName` (defaults to the faction's muster-point row, RC1.0 1019); `specialist` carries `profileId`; `power` carries `powerProfileId`; `musterPointHolding` carries `holdingName`.
- `rewards` = outcome → holding name or null (RC1.0 1035–1038).
- `panelEffects[]` are typed effect references resolved by `effect-dsl.md`; each carries `timing ∈ {passive, global, aftermathStep4, onEntry, onMovement}` and `scope ∈ {local, global}` (`DEC-SIT-02`; AUTHORED data validation: e.g. *The Bailiff Calls the Households* Funding is `aftermathStep4`; *The Boundaries That Moved* Reorganisation is `global/passive`; *The Working at the Unfinished Tower* Arcane is `passive` keyword grant; *Court Where Borrowed Wonders Fail* Barred is `passive/local`).
- `keywords[]` = the Situation's base keywords (if any); a panel may grant/remove keywords (e.g. Arcane on *The Working at the Unfinished Tower* at II–III, RC1.0 2058–2069).
- `Data schema MUST also carry the printed `routes` text for UI; the engine uses the structured clauses only.

**SIT-002 — runtime instance creation.** When a Situation enters play (`enterSituation(dataId, startPosition, creationOrder)`): create `SituationInstance` with `position = startPosition`, `holdMarker = unused`, `seals = []`, `intel = 0`, empty slots; the zone starts empty; *the panels before the start position never apply* (RC1.0 164). Emit `SituationEntered{...}`.

---

## 3. Track, panel, route, clause model

**SIT-010 — current panel.** `currentPanel = situationData.panels.find(p => p.position === instance.position)`; only the current panel applies; panels never stack; movement never replays a previous panel's effect (RC1.0 230). Emit `PanelChanged{situationId, fromPosition, toPosition}` on every position change (UI re-render).

**SIT-011 — route openness (normative derivation).** For a live Situation, stage `s`, route `r ∈ {A,B}`:

```
isRouteOpen(sit, s, r):
  seal = sit.seals.find(x => x.stage === s)
  if seal: return r !== seal.route          // sealed route closed at every position;
                                            // the other route is the only open route and
                                            // the tight threshold never closes it (RC1.0 249-250)
  if sit.position >= data.tightThreshold:   // tight from this position on
      return r === data.hardRoutes[s]       // only the hard route ◆ may be declared (RC1.0 234)
  return true                               // earlier positions offer both routes
```

- A seal whose stage has "the other route open" is the only seal legality condition (SIT-032).
- Once a route is declared for an attempt, it **stays declared** even if it closes during the attempt; the attempt reads its requirements from the current panel (SIT-012; RC1.0 238; stored on the attempt, not on the Situation).

**SIT-012 — requirements read.** `getRequirements(attempt)` returns, for the declared route (or the anchor's printed requirements):
1. the current panel's structured clauses for that route/stage — a list `{capability, level}` where duplicate demands for one capability are combined into one clause capped at 3 (RC1.0 340);
2. then, if a panel change occurred, re-apply remaining modifiers once per Timing appendix ("Reading changed requirements", RC1.0 2350–2367). The appendix is applied by the attempt resolver (NIGHT-*), not by SIT; SIT supplies the raw current clauses.
- A route lists 1–3 distinct capabilities; a modifier adding a 4th capability, or raising a clause already at 3, is illegal (RC1.0 342–343).
- The printed `hardRoutes`/struck-route rendering is derived; do not store per-instance route-open flags.

**SIT-013 — route state transitions.** Route openness changes only through: (a) movement crossing the tight threshold; (b) a seal being placed; (c) a seal never changing. There is no other route-closing effect in the base pool. Emit `RouteStateChanged{situationId, stage, route, open}` on each transition (derived event, useful for UI/log).

**SIT-014 — situations are public.** Position, seals, tier, Hold state and zone contents are public; only hidden creature identities and prepared-Plan identities are private (RC1.0 825).

---

## 4. Seals

**SIT-030 — SealMarker.** `{stage, route}` on the Situation; max one per stage (≤3 per Situation). Permanent: survives movement, break, Dawn resets; removed only when the Situation departs (RC1.0 253).

**SIT-031 — legality (`canSeal`).** Target must be a live Situation; stage has no existing seal; route ∈ {A,B}; **the stage's other route must be open at the current position** (RC1.0 247). Consequences: before the tight threshold either route may be sealed; at/after the threshold the only closed route may be sealed (because the other — hard — route is the open one) (RC1.0 256–258).

**SIT-032 — effect.** Sealed route is closed at every position, now and later, whatever the panel says; the stage's other route becomes its only open route at every position and the tight threshold never closes it (so sealing the ◆ route before the threshold decides which route survives tightening: the seal, not the ◆, decides) (RC1.0 248–251).
**SIT-033 — price.** When this Situation is Secured, award +1 per seal (part of the Secured award; never on Salvage or World awards) (RC1.0 252). Emit `SealPlaced{situationId, stage, route, sealedRouteCount, securedAwardDelta:1}`. Delete/undo is impossible; no event exists.

---

## 5. Zones, capacity and the reserve

**SIT-020 — `ZoneState` and capacity.** Each live Situation has one zone holding:
| Slot | Capacity | Notes |
|---|---|---|
| power slot | 1 World power | face up or hidden; power tokens/cards |
| support places | 4, shared by World specialists **and** World grogs | visiting Troupe creatures/carried items use no places (RC1.0 265, 271) |
| holding slot | 1 World holding | permanent or temporary token |
| attached permanents | no slot limit | on the Situation or on creatures |
| placed Plans | no slot limit | not permanents; private identity |
| Troupe Intel | 0–2 counters | |
| seal markers | ≤3 | |
**SIT-021 — `canPlace(zone, pieceType)`:** power → `powerSlot == null`; specialist/grog → `supportPlaces.length < 4`; holding (World) → `holdingSlot == null`; attached permanent → legal host only; troupe creature/tool → no zone capacity (they are not assigned). `Hire`/`Recruit`/arrival/Relocate/recovery all consult this predicate (RC1.0 173, 936–958, 1028).

**SIT-022 — reserve.** `ReserveState` for World powers, specialists and permanent World holdings not at any Situation (with attachments). Always face up, no abilities, no Drives; keeps Strain, broken state and used/Drive markers (RC1.0 273). Powers/specialists/units move there through recovery, departure or sacrifice; `Unique` counts reserve (RC1.0 1066, 2538).

**SIT-023 — covenant/equipment.** Troupe holdings (≤4) and waiting grogs (≤3) at the covenant; deployed tools in shared equipment; visiting Troupe creatures are simply in the active Situation's physical area without using World slots (RC1.0 118, 142–149, 271, 304–307).

---

## 6. Permanents: card vs token, identity, lifecycle

**SIT-070 — permanent types.** `permanentType ∈ {situation, power, specialist, grog, tool, holding, attachedPermanent}`. A permanent is a **card** (comes from a deck or setup) or a **token** (created from a definition); type rules follow the type, not the medium (RC1.0 275–286).

**SIT-071 — card vs token removal semantics.**
- Card leaves play → its owner's discard pile, unless a rule sends it elsewhere (departed Situation → resolved pile) (RC1.0 282).
- Token leaves play → **stops existing**; marker is freed; wherever a rule says discard/destroy/remove a permanent, a token instead stops existing (RC1.0 280, 2536).
- `owner` = player whose deck/setup/card effect provided the permanent; `controller` = player who controls it; no rule changes either (RC1.0 1117).
- Face: World creatures may be face down (hidden); Troupe creatures/holdings/Situations are public; placed Plans are face down but are not permanents (RC1.0 284).
- Attachments are always face up, take no slot, live on exactly one host, follow the host, and are discarded when the host leaves play (RC1.0 1086–1096; cleanup order 2381–2390).

**SIT-072 — hidden identity.** `face = down` stores `identityChoice` (PRIV:<controller> + SERVER); public fields include type, assignment/zone, markers, attachments, payment. Reveal on: activation, Drive firing, break, Troupe reveal, entering reserve, leaving play; permanent once revealed (RC1.0 790–798). A named public entry cannot be hidden (RC1.0 790–794).

---

## 7. Movement

**SIT-040 — the four movement mechanisms.** A Situation's position changes only by (RC1.0 312–318):
1. **Dawn drift** — +1, clamp at `finalPosition`; no scoring, no Cast (CORE-021);
2. **Steer** — −1, clamp at I; no arrival; once per Day across the board; same Situation steerable again on later Days (CORE-044);
3. **power break** — −1, clamp at I; no arrival (NIGHT-070; RC1.0 751);
4. **explicit printed effect** — direction and amount as printed; arrival behaviour per SIT-042.
`moveSituation(situationId, delta, cause)` is the only mutator: clamps to `[1, finalPosition]`, returns `{moved: boolean, from, to}`; a move that does not change the position is a legal no-op for break (minimum I) and illegal for Steer ("must be above I"); generic effects may legally "move 0" only if the card says so (RC1.0 318).
- A move records `PositionChanged`; backward moves never create arrivals; forward moves into a position resolve that position's arrivals per SIT-042.
- `Shelter on Their Terms` advances a named Situation one position at Challenge step 4 and **resolves its arrivals at once**, including summoning (RC1.0 1017, 1027).

**SIT-041 — events for movement.** `SituationDrifted` (CORE-021), `SituationSteered` (CORE-044), `SituationMovedByBreak` (NIGHT-070), `SituationMovedByEffect {effectSource}` (printed effects). Each has `{situationId, fromPosition, toPosition, cause}`; PUB. On any position change emit `PanelChanged` (SIT-010).

**SIT-042 — arrival triggers (normative).** Arrivals resolve on **advance into a position**, never on a backward move (RC1.0 1012–1013):
- `advance` means: Dawn drift, an explicit forward movement effect, or entry into play at a position (starting five catch-up; refill at I; Introduce at I).
- Triggers: (a) Setup catch-up for starting Situations (positions up to start, track order) (RC1.0 1012); (b) Dawn shared arrival step for Situations that advanced or entered this Dawn (CORE-024); (c) immediately when a Situation enters play outside Dawn (Introduce; any effect) (RC1.0 1016); (d) Shelter's advanced Situation at Challenge step 4 (RC1.0 1017, 1027); (e) any other forward movement caused by a printed effect — resolve immediately for the entered position (`DEC-SIT-03`).
- A Situation that stays at its final position at Dawn does not move and gets no arrival (RC1.0 1013).
- Arrivals are not panel effects; only the current panel applies (RC1.0 1013).

**SIT-043 — post-movement state machine** (per position change; engine steps in this order): 1. update `position`; 2. emit move event(s); 3. if forward/entry and this trigger resolves arrivals → SIT-060; 4. recompute panel-derived data (routes/keywords/panel effects); 5. emit `PanelChanged`; 6. run compulsory-event chain for any recorded movement event (movement itself is not a Cast and fires no Drive by itself, but card effects may emit events; NIGHT-070). Backward moves skip step 3.

---

## 8. Due and conclusion

**SIT-050 — due (derived predicate).** A live Situation is **due** iff `position === finalPosition` during Night (`isDue(sit) = sit.position >= data.finalPosition`). It is not a stored flag; it is evaluated at Aftermath capture. A Situation moved back below its final position before the Aftermath capture is no longer due (RC1.0 332–334). `due` is used by AFT capture and by overrun/withdraw handoff (NIGHT-030). Emit `SituationBecameDue`/`SituationNoLongerDue` as derived UI events when the predicate flips.

**SIT-051 — situation becomes due only through Dawn drift or the Troupe accepting Shelter** (because the World never moves a Situation forward, RC1.0 320, 334).

**SIT-052 — departure (AFT-owned; SIT fields).** On departing: set `departedReason ∈ {secured, salvaged, worldConcluded, sacrificed}`, remove zone and Intel counters, append to `resolved`, free the slot for refill, set `recoveryDue = true`; World powers/specialists → reserve; grogs/temporary holdings stop existing; permanent holdings → reserve; Situation attachments discarded; its placed Plans become `unbound` (prepared, not placed) and stay prepaid (RC1.0 884–886). Secure additionally destroys World holdings and assigned attachments before moving survivors (RC1.0 845). Emit `SituationDeparted{reason}`, `PermanentMovedToReserve`, `TokenCeased`, `CardDiscarded`, `PlanUnbound`, `RecoveryDue`.

---

## 9. Arrivals and creation order

**SIT-060 — `ArrivalEntry`.** Data per position: `{kind: grog|specialist|power|musterPointHolding, profile fields}`. Resolution `resolveArrival(entry, situation)`:
1. **Capacity check** (SIT-021): if no free place for the piece's type → nothing arrives; emit `ArrivalSuppressed{reason:"capacity"}` (RC1.0 1028).
2. **Unique/summoning** (power entries only): if a power with the same rules name is already in play **or in the reserve**, this is a **summon**: if the destination power slot is free, move the existing power there immediately keeping Strain, broken state, used/Drive markers, attachments and face (revealed if hidden); if the slot is occupied, nothing arrives (RC1.0 1025–1026). A card and a token copy are the same power. Emit `PowerSummoned` or `ArrivalSuppressed`.
3. **Create the piece**:
   - grog: World grog token, `boundToSituationId = situation`, named profile (default faction muster-point row), face up; no holding created (RC1.0 1019).
   - specialist: World specialist token, unused, face up (public entry names it) (RC1.0 1020).
   - power token: World power token, Strain 0, face up, in the power slot (RC1.0 1021).
   - muster-point holding: the faction's World holding as a **temporary** token in the holding slot (RC1.0 1022).
4. Emit `ArrivalResolved{situationId, position, kind, profileId|holdingName, instanceId}` PUB.

**SIT-061 — creation order and repeated summons.** Situations are resolved in **creation order** (CORE-023). If several arrivals in the **same arrival step** name the same Unique power, the first in creation order summons it and later arrivals naming it do nothing (RC1.0 1015). "Same step" = the whole Dawn shared arrival step, or one immediate entry-resolution batch, or one Shelter step-4 batch. Track `resolvedArrivalPositionsThisStep` per step to enforce once-per-step. (`DEC-SIT-04` for cross-Situation batch boundary.)

**SIT-062 — repeated arrivals across steps.** An entry arrives **each time** its Situation advances to that position, even if it has been there before; a Situation steered back and then drifting forward again re-triggers the arrival (RC1.0 1012–1013, 1042). No highest-reached marker exists in RC1.0.

**SIT-063 — queue and refill.**
- The queue is public and face-up; the next two cards are at its head (RC1.0 165).
- Refill (CORE-022) — engine offers the World the next two (or only one; if queue empty, stop). World command `ChooseDawnRefill{queueCardId}`; remove and place at I. The unchosen card stays at the head; the World may keep passing over it indefinitely (RC1.0 383).
- `IntroduceSituation` uses the same next-two choice during Day (CORE-045) and gives the new Situation `creationOrder = ++creationCounter`; its position-I arrival resolves immediately.
- The queue is finite: 13 cards; remaining shortfalls are left unfilled (RC1.0 383, 876).

**SIT-064 — escalation budget validation (DATA-*).** A minor's escalation line prints ≤2 arrival entries and never a power; a major's prints ≤3 entries and ≤1 power (RC1.0 1029). Validate at data build.

**SIT-065 — arrival events are PUBLIC.** Arrivals are named public entries → face up; their creation is public (RC1.0 790, 1020–1021).

---

## 10. Situation state machine

| State | Entered by | Allowed transitions | Exit / event |
|---|---|---|---|
| `created` | `enterSituation` (setup/refill/Introduce) | → `live` after entry arrivals resolve | `SituationEntered` |
| `live@I..final` | position set | move ±1 (SIT-040); seal placed; intel/zone changes; Hold marker update | `PanelChanged`, `SealPlaced` |
| `live@final` | position reaches `finalPosition` | due; may be moved back (SIT-040) before capture | `SituationBecameDue` |
| `departing` | Aftermath capture step 2–3 / sacrifice step 6 | remove zone contents | `SituationDeparted` |
| `resolved` | departure complete | terminal | appended to `resolved` |

Per-Situation predicates/helpers: `isLive`, `isDue`, `isTight`, `isHoldEligible`, `hasSeal(stage)`, `openRoutes(stage)`, `requirements(stage, route)`, `capacity(type)`.

---

## 11. Engine API (pure functions the reducer exposes)

| Function | Signature | Rules |
|---|---|---|
| `dealDistrict(rng)` | → `{situations, queue, setAside}` | SIT-001, CORE-001 |
| `enterSituation(dataId, startPosition, creationOrder, rng)` | → `SituationInstance` | SIT-002 |
| `currentPanel(sit)` | → `PanelData` | SIT-010 |
| `isRouteOpen(sit, stage, route)` | → bool | SIT-011 |
| `currentRequirements(sit, stage, route)` | → `Clause[]` | SIT-012 |
| `moveSituation(sit, delta, cause)` | → `{moved, from, to}` | SIT-040 |
| `resolveArrivalStep(situationsInCreationOrder)` | → events | SIT-060–062 |
| `canSeal(sit, stage, route)` / `placeSeal(...)` | → bool / events | SIT-031–033 |
| `canPlace(zone, type)` | → bool | SIT-021 |
| `chooseRefill(district, queueCardId)` | → events | SIT-063 |
| `isDue(sit)` | → bool | SIT-050 |
| `departSituation(sit, reason)` | → events | SIT-052 |

All functions MUST be pure and deterministic given `(state, rng)`; no wall-clock, no I/O.

---

## 12. Event catalogue (SIT domain)

| Event | Payload | Visibility | Emitted by |
|---|---|---|---|
| `SituationEntered` | `{situationId, dataId, position, creationOrder, via}` | PUB | SIT-002 |
| `RefillChosen` | `{queueCardId, situationId, creationOrder}` | PUB | CORE-022 |
| `SituationDrifted` | `{situationId, from, to}` | PUB | CORE-021 |
| `SituationSteered` | `{situationId, from, to, pricePaid}` | PUB | CORE-044 |
| `SituationMovedByBreak` | `{situationId, from, to, powerId}` | PUB | NIGHT-070 |
| `SituationMovedByEffect` | `{situationId, from, to, effectId}` | PUB | SIT-040 |
| `PanelChanged` | `{situationId, position, keywords}` | PUB | SIT-010 |
| `RouteStateChanged` | `{situationId, stage, route, open}` | PUB | SIT-013 |
| `SealPlaced` | `{situationId, stage, route, count}` | PUB | SIT-033 |
| `ArrivalResolved` | `{situationId, position, kind, profileId/holdingName, instanceId}` | PUB | SIT-060 |
| `ArrivalSuppressed` | `{situationId, position, kind, reason}` | PUB | SIT-060 |
| `PowerSummoned` | `{situationId, powerId, fromZone}` | PUB | SIT-060 |
| `SituationBecameDue` / `SituationNoLongerDue` | `{situationId}` | PUB | SIT-050 |
| `SituationDeparted` | `{situationId, reason}` | PUB | SIT-052 |
| `PlanUnbound` | `{planInstanceId, owner}` | PUB (identity only if known) | SIT-052 |
| `PermanentMovedToReserve` | `{pieceId, kind}` | PUB | SIT-052 |
| `TokenCeased` / `CardDiscarded` | `{pieceId}` / `{cardId, owner}` | PUB | SIT-071/SIT-052 |
| `HoldRecorded` / `HoldPaid` | `{situationId, amount}` | PUB | AFT-120/AFT-140 (fields defined at SIT-030) |
| `RecoveryDue` | `{situationId}` | PUB | SIT-052 |

---

## 13. Invariants

1. Single source of truth for a Situation's panel/route state: `position` (+ seals). Route openness is derived, never stored separately (SIT-010).
2. `1 ≤ position ≤ finalPosition`; a move clamps; a legal Steer always changes the position; backward moves never create arrivals.
3. At most one seal per stage, ≤3 per Situation, never removed before departure.
4. A zone never exceeds capacity; a failed capacity check never partially creates an arrival.
5. Unique: only one piece with a rules name may be in play, counting the reserve; a card and a token copy are the same power (RC1.0 1024, 2538).
6. Arrivals resolve in creation order and each entry resolves at most once per arrival step; repeated advances across steps re-trigger.
7. `creationOrder` is unique and monotonic; it never changes and is never reused.
8. `isDue` is derived, never stored; capture uses the state at Aftermath capture time.
9. Cards never leave play into a token-shaped void: card → discard/resolved pile; token → ceases to exist.
10. Private identity fields never enter public events; public entries are always face up.

---

## 14. DECISIONS (manual silences)

- **DEC-SIT-01 — Struck routes derived, not data.** Closure derives from `tightThreshold` + `hardRoutes` + seals; the data build cross-checks the printed struck marks and fails on mismatch.
- **DEC-SIT-02 — Panel-effect typing.** `panelEffects` entries must carry `timing`/`scope` from `effect-dsl.md`; prose remains UI-only. If a card's effect cannot be typed, `DATA-*` raises a build error.
- **DEC-SIT-03 — Forward printed moves trigger arrivals.** Any forward movement into a position resolves that position's arrivals immediately, unless the effect explicitly says otherwise, because RC1.0 1012 says arrivals happen each time the Situation advances (the three listed *order cases* in RC1.0 1014–1017 are not an exhaustive trigger list; Shelter is called out because it moves during a Challenge step).
- **DEC-SIT-04 — Arrival-step boundary.** One "arrival step" = all arrivals resolved in one shared Dawn step, one immediate entry trigger, or one Shelter step-4 trigger. The repeated-summon guard applies within one step only (RC1.0 1015).
- **DEC-SIT-05 — Multiple entries at one position** resolve in printed left-to-right order (DEC-CORE-03); if data ever has two entries of the same type at one position, the first that fits capacity arrives and the next is capacity-suppressed.
- **DEC-SIT-06 — Situation keywords.** `keywords` on the instance = data base keywords + keywords granted by the current panel; removed when the panel changes (only cards/effects that name a keyword care; RC1.0 1056–1075).
- **DEC-SIT-07 — Departure bookkeeping order.** The AFT spec owns steps; SIT requires: read all departure consequences before removing anything, then remove, then expose events in step order (RC1.0 842, 884–886).
- **DEC-SIT-08 — Queue contents are public data.** `queue` entries expose `cardId`+`dataId` to both players (the cards are face up, RC1.0 159/165); `setAside` identities stay SERVER.
- **DEC-SIT-09 — Place vs prepare terminology.** Runtime Plan state uses `prepared: true|false` + `placement: situationId|unbound` ("placed at a Situation" canonical; "Bound" is reserved for the lifetime keyword, RC1.0 decisions §7/§9.2).

---

## 15. SPEC-GAPS

- **SPEC-GAP-SIT-01 — Hard route constancy.** RC1.0 prints ◆ per stage once per Situation and struck routes at threshold; the model assumes `hardRoutes[stage]` is constant over the track. If future data varies it per panel, the model requires a per-panel `hardRoutes` field. Flag for `DATA-*`.
- **SPEC-GAP-SIT-02 — Panel-effect semantics.** Panel effects are prose in the card data; RC1.0 gives timing for some (step-4 Funding; global Reorganisation/News; local Barred) but not a general timing taxonomy. `DEC-SIT-02` defines one; `DATA-*`/`effect-dsl.md` must confirm each card.
- **SPEC-GAP-SIT-03 — "Advance" for non-Dawn printed moves.** RC1.0 1012 ("each time the Situation advances") vs 1014–1017 (three listed order cases) leaves generic printed forward moves under-specified; `DEC-SIT-03` chooses "immediate arrival trigger". Recommend one clarifying sentence in ch.11.
- **SPEC-GAP-SIT-04 — Temporary holding vs existing holding on arrival.** Capacity rule (RC1.0 1028) means a muster-point arrival into a zone that already has a holding is suppressed; the manual does not say explicitly that a temporary holding arrival cannot replace a permanent one. `DEC-SIT-05`/SIT-021 applies (no replacement). No behavioural ambiguity, but worth one sentence.
- **SPEC-GAP-SIT-05 — Arrival step boundary prose.** "The same arrival step" (RC1.0 1015) has no formal boundary for immediate (non-Dawn) triggers; `DEC-SIT-04` defines it. Lead may want to canonicalise in `protocol.md`/`rules/aftermath-scoring.md`.
- **SPEC-GAP-SIT-06 — Situation "keywords" storage.** RC1.0 grants Arcane/Engineering via the current panel (ch.12); the data contract must store per-panel keyword grants. If the dataset stores them as prose, `DATA-*` must extract them.

---

## 16. SITUATIONS TRACEABILITY

| Spec | RC1.0 source |
|---|---|
| SIT-001–002 | ch.2 220–287; ch.11 1008–1022; Part Three 1862–2333 |
| SIT-010–014 | ch.2 The track 222–239; Requirements 336–363 |
| SIT-030–033 | ch.2 Seals 240–259 |
| SIT-020–023 | ch.2 Zones/reserve 260–274; ch.11 935–958, 986–1007; Components 102–126 |
| SIT-070–072 | ch.2 Permanents 275–307; ch.9 788–828; ch.12 1086–1096 |
| SIT-040–043 | ch.2 How Situations move 310–329; ch.7 Breaking 747–755; appendix 2341–2348 |
| SIT-050–052 | ch.2 Due 330–334; ch.10 831–894 |
| SIT-060–065 | ch.11 Escalation lines 1008–1032; ch.3 Dawn 380–385; Setup 163–173 |

