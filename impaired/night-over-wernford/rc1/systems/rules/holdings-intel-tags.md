# Holdings, grog profiles, Intel, keywords and attachments — RC1.0 implementation spec

**Status:** v0.1 (WS2/S8) · owner: analyst-creatures · task: task-10
**Source of truth:** RC1.0 `manual.md` / `manual2.md` (frozen; cited `manual.md:LINE`; Manual 2 mirrors the shared blocks). Companion files: `systems/PLAN.md`, `README.md`, `architecture.md`, `domain-model.md`, `protocol.md`, `effect-dsl.md`. Related WS2 spec: `rules/creatures-powers.md`; vectors: `testing/vectors/creatures-holdings.md`.
**Normative language:** MUST / MUST NOT / MAY (RFC 2119). Fields `camelCase`; events past tense; visibility `PUB`, `PRIV:<seat>`, `SRV`. IDs: `HOLD-###`, `INTEL-###`, `DEC-HOLD-##`, `DEC-INTEL-##`, `SPEC-GAP-HOLD-##`, `SPEC-GAP-INTEL-##`. Cross-refs `CRE-###` from `creatures-powers.md`.

---

## 1. Holdings model and data contract

**HOLD-001 (definition).** A holding definition (reference-card data) is:

```ts
type HoldingDefinition = {
  id: HoldingDefinitionId;            // stable slug, e.g. "the-bailiffs-muster-hall"
  name: string;                       // rules name, printed in bold
  side: 'troupe' | 'world';
  faction: Faction | null;            // 8 World factions; null for Troupe holdings
  hirePrice: number;                  // 1..3
  grog: GrogProfileDefinition;        // exactly one printed grog profile per holding
  isMusterPoint: boolean;             // the eight faction-default rows (first eight rows)
  rewardOnly?: boolean;               // e.g. The Moneylenders' Row: never a temporary holding
  componentKind: 'holdingReferenceCard'; // 28 reference cards (13 World + 15 Troupe)
};
type GrogProfileDefinition = {
  name: string;                       // e.g. "Guard", "Debt Collector"
  contribution?: CapabilityEntry[];   // Troupe grogs: one fixed capability or an OR list
  interventionRestriction?: string[]; // World grogs: eligible capabilities (e.g. ["Influence","Lore"])
  keyword: KeywordSpec | null;        // zero or one keyword (RC1.0 `:1078`)
};
type CapabilityEntry = { capability: Capability; level: 1 | 2 | 3; orGroup?: number };
```
Reference data: 28 holdings = 13 World (8 musters + 4 printed-creation + 1 reward-only) + 15 Troupe (`:1799–:1830`; RC1.0 changelog). The `Creates` column carries exactly the fields above (`:1795`).

**HOLD-002 (instance state).**

```ts
type HoldingState = {
  id: HoldingId;
  definitionId: HoldingDefinitionId;
  controller: Seat;                      // PUB
  owner: Seat;                           // PUB (same as controller in base game)
  lifetime: 'temporary' | 'permanent';   // PUB: arrival vs reward/printed
  provenance: 'starting' | 'arrival' | 'reward' | 'card'; // PUB
  assignedTo: SituationInstanceId | 'covenant' | 'reserve'; // PUB
  currentProfile: GrogProfile;           // PUB: printed + this instance's upgrades
  isMusterPoint: boolean;                // PUB convenience copy from definition
  markerId: string;                      // PUB (tokendefinition instance id)
};
```
**HOLD-003 (roles are orthogonal — RC1.0 `:954`).** **Lifetime** (`temporary|permanent`), **provenance** (`starting|arrival|reward|card`), **function** (`isMusterPoint`) and **reward-only** are independent attributes, not one enum. A holding that arrived as a temporary muster point can later never be permanent; a permanent reward holding can also be a muster point (e.g. *The Bailiff's Muster Hall* won as a reward, `:1991`); a printed-card permanent is not a muster point. See `SPEC-GAP-HOLD-01`.

**HOLD-004 (capacity and location invariants).** World: **≤1 holding per zone** (`:939`, `:2543`); Troupe: **≤4 holdings at the covenant**, starts with *Greybank's Gatehouse* (`:940`, `:1830`); **≤3 Troupe grogs waiting at the covenant** (`:940`); holdings are tokens (never in hand/deck/discard; stop existing when removed) (`:2536`, `:280`). The covenant and zones are the only holding locations; `reserve` holds permanent World holdings only (`:273`, `:889`).

**HOLD-005 (visibility).** Holding existence, side, faction, hire price, printed and current grog profiles, location and marker are PUB (`:825`). No hidden holding state exists in the base game (holdings are public; only the Plan that creates one is hidden while in hand).

---

## 2. Entry routes and lifecycle roles

**HOLD-010 (creation/entry routes — every holding enters by exactly one).**

| Route | Creates | Lifetime | Provenance | RC1.0 |
|---|---|---|---|---|
| Starting holding | *Greybank's Gatehouse* at covenant | permanent | starting | `:940`, `:1830` |
| Escalation arrival "*its muster point*" | temporary World holding in the Situation's zone | temporary | arrival | `:1022`, `:1019` |
| Secured Situation reward | Troupe holding at covenant (gain rule) | permanent | reward | `:1036`, `:956` |
| World-concluded Situation reward | permanent World holding, empty surviving live zone or reserve | permanent | reward | `:1037`, `:850` |
| Printed Day-only Plan (*Establish a Holding*) | one named permanent World holding in a live zone with an empty slot | permanent | card | `:1673–:1675` |
| Named create-or-enhance Plan (Create mode) | the named Troupe holding at covenant | permanent | card | `:980`, `:1525–:1546` |
| Card effect (other) | as printed | as printed | card | clause `:958` |

Creation algorithms MUST validate: destination legality (zone/covenant/reserve), capacity (`HOLD-004`), controller, and rule-specific restrictions (e.g. *Establish a Holding* cannot replace or enter reserve, `:1675`; *Moneylenders' Row* is reward-only and never temporary, `:1809`). A Trope holding gain at a full covenant has an optional discard choice (`HOLD-036`).

**HOLD-011 (temporary).** A temporary holding, brought by an escalation line, **stops existing when its Situation departs** (Bound lifetime sense, `:948`, `:1063`). It is removed by departure cleanup, not by being "destroyed" separately; if its Situation is Secured, all holdings in the zone are destroyed (`HOLD-060`).

**HOLD-012 (permanent).** A permanent World holding gained as a reward or created by a printed card effect **goes to the reserve like a power** when its Situation departs and can be sent to a new zone by recovery (`:949`, `:885`). Permanent World holdings in reserve have no abilities (no Hire/Recruit) (`:273`, `:945`).

**HOLD-013 (Troupe holdings).** Troupe holdings never leave play except by the discard allowed when gaining a holding at a full covenant (`:952`, `:956`).

---

## 3. Hire

**HOLD-020 (`DAY_ACTION` kind `HIRE`).**
*Preconditions:* phase `day`; seat `activeSeat`; `dayActions > 0`; target holding controlled by seat, active (not in reserve); room:
- World: holding in a live zone and that zone has a free support place (`support.length < 4`).
- Troupe: holdings at covenant and `waitingGrogIds.length < 3`.
*Inputs:* `{ holdingId }`.
*Resolution (MUST, in order):*
1. Validate seat/phase/action, holding control/activity, room; compute Hire price = `definition.hirePrice` (no Cheap/Costly applies to Hire in the base game; a grog's printed Cheap affects only its own intervention Supply, never Hire price, `:994`).
2. Spend the Day action and pay that many Supplies (all-or-nothing).
3. Create one grog token with `profileName = definition.grog.name`, `controller = seat`, `face = 'up'` (Hire from a public holding with a known profile is a **named public entry**, `:942`, `:794`). **No source link/record is stored** (`:944`).
4. Place it: World → the holding's zone, `boundTo = situationId`, occupying a support place (`:942`); Troupe → covenant `waitingGrogIds` (`:943`).
5. If the profile is **Willing Hand**, the hiring player MUST choose one capability *at Hire* and record it on the token as `willingHandChoice` (`:972`, `:1006`, `HOLD-052`).
6. Emit `HoldingHired {holdingId, grogId, profileName, suppliesPaid}` and `GrogCreated {grogId, profileName, controller, boundTo?, face:'up'}`; PUB.
*Failure modes:* no room → `ILLEGAL_TARGET` (rule `HOLD-020`); holding in reserve → illegal (`:945`); insufficient Supplies/action → `INSUFFICIENT_RESOURCE`; no state change/refund on failure.

**HOLD-021 (World vs Troupe grog placement).** World grog goes into the holding's zone and is Bound to that Situation (`:942`); Troupe grog goes to the covenant and counts against the 3-waiting limit (`:943`). A grog therefore never chooses its zone.

**HOLD-022 (no source record / named profiles).** "Record no source: its capabilities come from its printed profile and any applicable active holdings" (`:944`); "Do not record where a grog came from or the profile it had when created" (`:962`). The engine MUST NOT store a `sourceHoldingId`/`creationProfile` on grogs. Exception: the Willing Hand Hire choice is recorded on the token (`:972`, `:947` DECISION).

**HOLD-023 (Lucky Stranger once-per-game).** "The first time in the game any Lucky Stranger is counted in an allocation, the World records 1 point" (`:1820`); this is a game-level flag (`luckyStrangerPointRecorded:boolean`), not per holding, checked by effect `onFirstAllocated`. It is outside the Situation-income cap (`:1820`).

**HOLD-024 (Hire events & markers).** Both sides can Hire (Day action for either player, `:941`). A created grog has `used=false`, `carried=false`; it is not "deployed" and does not cost a Deploy. Tokens are public pieces; the profile is public. A face-down grog is impossible on Hire (public profile → face up, `:942`).

---

## 4. Recruit

**HOLD-030 (`DAY_ACTION` kind `RECRUIT`).**
*Preconditions:* phase `day`; seat World; `dayActions>0`; 2 Supplies (subject to a printed Cheap); target Situation live and its zone holds a World holding (`:946`); free support place (`:436`); chosen one of the 16 World specialist definitions. The holding's **faction and definition are irrelevant** ("whatever the faction of the holding that allows it", `:946`).
*Inputs:* `{ situationId, specialistDefinitionId, face:'up'|'down' }`.
*Resolution:* validate → pay 2 Supplies + Day action (apply largest single Cheap: e.g. *The Loud Alderman* costs Cheap 1 when created at a Common Opinion Situation, `:1747`) → create specialist token at that zone support place, `assignedTo=situationId`, `used=false`, `face` as chosen (profile private if down) → emit `SpecialistRecruited {permanentId, definitionId, situationId, face}`; PUB (identity redacted if down). Never into the reserve (`:436`).
*Failure modes:* no World holding in zone / no free support place / insufficient Supplies → illegal; the created token may not exceed support cap.

**HOLD-031 (hidden Recruit).** Recruit is a legal hidden entry: the profile is chosen privately and announced only as a specialist token (`:790`, `:792`). `HOLDS-030` must record `hiddenIdentity` per `CRE-042`.

**HOLD-032 (specialist token lifecycle)** is owned by `CRE-076`–`CRE-088`; Recruit only creates it.

---

## 5. Troupe holding gain, covenant limit and discard

**HOLD-035 (gain procedure — RC1.0 `:956`).**
1. Validate the grant source (printed reward or card effect) names one holding (a card naming a choice grants only one of those choices, `:956`).
2. If covenant holdings == 4: the Troupe **MAY discard one of its holdings first**; if it does not (or cannot), the new holding is **not created** (no partial payment; reward lost when the source says so, `:1036`).
3. Create the named holding token at covenant with `provenance`, `lifetime='permanent'`, `currentProfile = printed profile`, `isMusterPoint` from definition.
4. This gain creates **no grog**; a later Hire is a separate Day action and payment and needs room under the 3-waiting-grog limit (`:956`).
5. Emit `HoldingGained {holdingId, definitionId, via:'securedReward'|'card'}` (+ `HoldingDiscarded` if a discard was chosen); PUB.
*Command gap:* the discard choice must be part of the resolving transaction (reward grant at Aftermath step 3 or a Day Plan resolution). `protocol.md` has no command for it → `SPEC-GAP-HOLD-06`.

**HOLD-036 (named create-or-enhance "Create" mode).** Create the named holding at covenant **only if the player controls no holding with that name**, using the four-holding limit and discard-replacement rule; the resolving Plan is not a holding and does not count (`:980`). A reward may still create another holding of the same name under the ordinary gain rule; instances remain separate (`:980`, `:966`). The three named investment Plans (*Greybank's Gatehouse*, *The Mercenary Hall*, *Friends at the Archive*) also have an Enhance mode (`HOLD-040`).

---

## 6. Enhance and holding profiles

**HOLD-040 (current profile = printed profile + upgrades; RC1.0 `:960–:968`).**
```ts
type GrogProfile = {
  profileName: string;
  capabilities: CapabilityEntry[];  // OR groups: one chosen at allocation
  keyword: KeywordSpec | null;      // never changed by capability upgrades
};
```
A holding starts with its grog's **printed profile** as its `currentProfile`; resolved upgrade cards change `currentProfile` immediately. Cards change only the attributes they name: Hire price, grog name, faction, keywords, effort and anchor are **not** changed by a capability upgrade (`:964`). A new capability at level 1 becomes another **OR** option; a raised level cannot exceed 3 (`:978`).

**HOLD-041 (Enhance transaction — named create-or-enhance Enhance mode).** Plan is a **Day-only Plan** (`:1525–:1546`): choose target holding instance and a legal printed option **before paying**; pay printed cost + Day action; mutate only that instance's `currentProfile`; it creates no grog and grants no Hire/extra action/use/contribution (`:978`). Enhance targets one holding **instance**, never every holding with the name (`:1529`); the enhancement mode has no additional controller restriction (`:980`). Discard the Plan after resolution. Emit `HoldingEnhanced {holdingId, profileBefore, profileAfter, chosenOption}`; PUB.

**HOLD-042 (alternative-capability validation).** For named investment Enhance modes, a legal option is: raise the listed fixed capability by 1 if it is 1 or 2 (max 3), or add the printed alternative capability at level 1 only if the current profile does not already offer it (e.g. Gatehouse: Force 1/2 → +1, or add Stealth 1 if current profile lacks Stealth, `:1529`). Adding Magic never grants Magus (`:1541`).

**HOLD-043 (*Training for the Work Ahead*).** Contract: requires an existing holding whose **current grog contribution profile** lists a **fixed** Force or Lore capability at level 1 or 2; raise one listed capability by 1 (max 3); choose holding and capability before payment, regardless of controller; create nothing (`:982`, `:1543–:1546`). A capability **merely available through the Willing Hand's Hire-time choice is not a fixed capability** in its holding's profile and is not a training target; a World grog's intervention clause restriction is not a contribution capability (`:982`, `:1546`).

**HOLD-044 (what Enhance never does).** Never readies a grog, resets its `used` marker, its consumption/status, its carrying limits or lifecycle (`:984`). A contribution already frozen in an attempt is unaffected by a later holding change (`:970`, `:596` frozen allocation).

**HOLD-045 (profile mutation → dependent grogs).** Because holdings grant profiles to matching grogs (`HOLD-050`), an Enhance instantly changes the **applicable profile** of every matching grog the controller controls. No per-grog state changes except the derived profile query. Two same-name holdings are independent: enhancing one does not enhance the other, although both can apply to the same grogs (`:966`).

**HOLD-046 (Troupe grog printed profiles).** E.g. `Guard (Force 1)`, `Mercenary (Force 2)`, `Willing Hand (1 in one capability chosen at Hire)`, `Culvert Runner (Stealth 1 OR Lockwork 1)`, `Improvised Crew (Force 1 OR Lockwork 1 OR Lore 1)` (`:1814–:1828`). A profile offering alternatives is still OR: one mode at final allocation, frozen with the package (`:970`, `:1001–:1002`).

---

## 7. Applicable grog profile model

**HOLD-050 (named-profile model, RC1.0 `:962–:974`).**
- "Every grog name is one printed profile … Every grog with that name has the same printed profile, whichever holding or effect created it" (`:962`).
- **Active holding:** in play outside the reserve (`:966`).
- **Holdings grant their profile:** while a holding is active, its current profile applies to **every grog its controller controls that has the holding's grog name**, wherever that grog is and however it was created (`:966`).
- **Applicable profile** = printed profile merged with every applying current profile: for each capability use the **highest level** offered (levels never add); every capability offered by any of them is an **OR option** (`:968`).
- When a holding stops being active or leaves play, re-read the grog from its printed profile and the profiles that still apply; "nothing remembers an earlier level" (`:968`).
- Two same-name holdings have independent current profiles; both may apply (`:966`).

**HOLD-051 (algorithm — MUST).**
```
applicableProfile(grog) :=
  base = definition(printed profile of grog.profileName)
  candidates = [base] ++ [h.currentProfile
                 for h in holdings
                 where h.controller == grog.controller
                   and h.definition.grogProfile.name == grog.profileName
                   and h.assignedTo != 'reserve'  // active
                   and h.id in play]
  for each capability c:
      level(c) = max(level of c in any candidate, default 0)
      orOptions(c) = true if any candidate offers c as an alternative (OR), else false
  return { profileName, capabilities: [ {c, level(c), or: true if offered by >1 source or OR} ], keyword: base.keyword }
```
`applicableProfile` is a **derived query**, never persisted as mutable grog state; cache may be invalidated on any holding/upgrade/controller change (`DEC-HOLD-01`).
- For **Willing Hand**: its printed profile is "level 1 in one capability chosen at Hire"; the chosen capability is the printed entry, while holding profiles still add by name (`:972`).
- For **World grogs**: applicable profile is not used for contributions (they have none); intervention capability restrictions come from the printed profile/definition (`:992–:994`). The profile is still displayed/derivable.
- **No source/link records**: never store `sourceHoldingId`; state must survive holding removal with only printed + still-applying profiles (`:944`, `:974`).

**HOLD-052 (Willing Hand).** Well Regarded's grog: printed profile "1 in one capability chosen at Hire; keyword none" (`:1818`). At Hire the hiring player chooses one capability at level 1 and it is marked on the token (`:972`, `:1006`, domain-model needs a field → `SPEC-GAP-HOLD-03`). It is the only grog choice recorded at creation (`:972`). At allocation it contributes that fixed capability; it is not re-chosen (`:1002`). It is not a fixed capability of its holding's profile for *Training* (`:982`).

**HOLD-053 (freezing).** At final allocation the engine reads the applicable profile and freezes the chosen capability/level with the package (`:628`, `:1001`). Later holding changes do not alter the frozen contribution (`:970`).

**HOLD-054 (faction/keyword inheritance).** A created grog's faction: for Hire use the holding's faction even if the surrounding Situation has another faction (`:937`); a token with no printed faction takes the faction of whatever created it (`:919`). World specialist tokens use their printed faction (the holding's faction does not restrict Recruit, `:946`). Grog keywords are exactly the printed profile keyword (zero or one; Bound/Fragile are lifecycle rules not extra keywords, `:1078`); the applicable profile does not change the keyword (`:964`).

**HOLD-055 (display/public profile).** Keep one public current profile beside each enhanced holding (`:964`); players can derive every grog's applicable profile from public data. Any client state projection MUST expose `applicableProfile` for public display (no hidden data involved).

---

## 8. Leaving play, destruction, recovery and sacrifice

**HOLD-060 (holding removal matrix).**

| Case | Temporary holding | Permanent World holding | Troupe holding |
|---|---|---|---|
| Situation Secured | destroyed (`:950`, `:845`) — departure cleanup | destroyed (`:950`, `:845`) | n/a (covenant) |
| Situation departs (salvage/conclude/sacrifice) | stops existing (`:948`, `:885`) | moves to reserve (`:949`, `:885`) | n/a |
| Recovery | not applicable (gone) | may be placed from reserve into a live zone with empty holding slot, capacity applies (`:889`) | n/a |
| Gain at full covenant | n/a | n/a | may discard one (`:956`) |
| Sacrificed Situation | stops existing | moves to reserve (ordinary departure) (`:885`) | n/a |

**HOLD-061 (order at departure).** Departure cleanup (CORE/AFT owns the pipeline, `:880–:893`) MUST process holdings as part of zone teardown after Secure destruction check: Secure destroys every World holding before survivors move; otherwise temporary holdings stop existing and permanent ones move to reserve. Attachments on a departing Situation are discarded; attachments on surviving permanent holdings follow them to reserve (`:2385–:2386`).

**HOLD-062 (rewards at step 3 and sacrifice at step 6).** A permanent World holding gained as a reward this Aftermath goes to the reserve if its Situation is sacrificed (`:866`, RC1.0 ruling). Reward placements happen after all step-3 departures; step-6 sacrifice sends surviving pieces to the ordinary destinations.

**HOLD-063 (holding markers/source links).** When a holding leaves play: its profile stops applying (`:974`); surviving grogs keep identity/faction/keyword/Willing Hand choice/used marker; then free the holding's marker. A new holding with the same name or marker begins with its own printed profile and adds nothing until enhanced (`:974`). No source links exist to clear (`HOLD-051`).

**HOLD-064 (controller/owner).** Owner = player whose deck/setup/card effect provided the permanent; controller = player who controls it; no rule changes either, and "regardless of controller" changes neither (`:1117`). In the base game owner == controller for all holdings; Enhance may target regardless of controller (`:1529`, `:1546`).

---

## 9. Escalation lines and arrival contract

**HOLD-070 (data contract).** Each Situation definition carries `escalation: Array<{position: 1..final, entries: ArrivalEntry[]}>` (`:1010`). `ArrivalEntry` is one of:
```ts
type ArrivalEntry =
  | { kind:'grog'; profileName?: string }            // default: Situation faction's muster-point row profile
  | { kind:'specialistToken'; definitionId: string } // 16 World specialist profiles
  | { kind:'powerToken'; rulesName: string; tokenDefinitionId: string } // 9 power-token profiles
  | { kind:'musterPoint'; holdingDefinitionId: HoldingDefinitionId };   // faction's World holding, temporary
```
The District line prints faction, domain/detail, escalation and rewards (`:1864`, `:1882`). Each faction's muster point appears on at least one of its Situations (`:1830`, data validation; RC1.0 decision 8 added *The Counting House* at *The Wool Price Falls* I `:2318` and *The Commission's Hall* at *The Saint's Bones Go Missing* I `:2228`).
**Printed-entry budget (data validation, `:1029`):** a minor's line prints ≤2 entries and never a power; a major's ≤3 and ≤1 power. Entries may repeat on later advances; capacity/Unique limit what actually appears.

**HOLD-071 (when arrivals resolve — RC1.0 `:1012–:1017`).**
- **Each time** the Situation **advances to** a position (drift into it, entering play with catch-up, Shelter move) → resolve that position's entries.
- **Entering play beyond I:** resolve arrivals for every position up to its start in track order (setup starting II/III; any entry effect) (`:1012`).
- **Moving back creates nothing** and does not count as advancing (`:1013`).
- A Situation that stays at its final position at Dawn does not move and gets no arrival (`:1013`).
- Arrivals are not panel effects; only the current panel applies (`:1013`).
- Order contexts: **Dawn** — choose all refills after drift, then resolve arrivals of every Situation that advanced or entered, in creation order, before recovery (`:1015`); **outside Dawn** — when a Situation enters play, immediately (`:1016`); **Shelter** — at Challenge step 4 when the Situation moves (`:1017`, `:1641`).

**HOLD-072 (resolution algorithm for one advance).**
1. Build `newlyReached = [fromPosition+1]` for a normal advance; for entering play at start position s: `[1..s]`; for Shelter: the single destination position.
2. Process positions ascending, entries in printed order, Situations in `creationOrder` for the shared Dawn step.
3. For each entry, check capacity/eligibility then create/summon:
   - `grog`: free support place? create World grog of the Situation's faction Bound to it with the named profile or faction muster-row profile; **creates no holding and no source link**; the grog has the same named profile as one Hired from that row (`:1019`).
   - `specialistToken`: free support place? create specialist token, unused, **face up** (public entry names it) (`:1020`); specialists are not Unique.
   - `powerToken`: create at Strain 0, face up, in a free power slot (`:1021`); if the named power is already in play/reserve → **summon** it instead (`CRE-093`); if power slot occupied → nothing arrives (`:1028`).
   - `musterPoint`: no holding in zone? create the named World holding as a **temporary** holding (`:1022`, `:954`).
   - If no free place (support/holding/power slot): entry not created (`:1028`); emit `ArrivalBlocked`? use `ArrivalResolved` with `outcome:'capacityBlocked'`.
4. A single arrival step summons a given Unique power at most once: first in creation order summons; later arrivals naming it do nothing (`:1015`, `CRE-094`).
5. Emit `ArrivalResolved {situationId, position, entryIndex, kind, outcome:'created'|'summoned'|'capacityBlocked', permanentId?}` PUB for each; `MusterPointArrived`/`HoldingGained` for holdings; `PowerSummoned` for summons.

**HOLD-073 (opening arrivals).** Setup resolves the starting five's arrivals for every position up to their starting positions, in deal order, then the World places up to three specialists (openings are public placements but identity may be face down), before drawing (`:168–:173`). Opening arrivals are free and count as the normal entry for capacity (`:170`).

**HOLD-074 (no permanent "resolved positions" state).** Because arrivals repeat, the engine MUST NOT store an "ever-resolved" position set. Resolution is event-driven on each advance (`:1012–:1013`); any dedupe guard is per advance only. See `SPEC-GAP-HOLD-04`.

**HOLD-075 (events/visibility).** Arrivals are PUBLIC: the Situation and its printed line are public; created tokens are public pieces (power/specialist entries are named public entries → face up; grogs are public profiles → face up; temporary holdings public) (`:1020–:1022`, `:825`).

---

## 10. Rewards

**HOLD-080 (Secured reward).** A Situation may print a **reward holding** for one outcome (`:1035`). On Secured: the Troupe gains it under the ordinary Troupe holding-gain rule (`HOLD-035`); if it cannot make room at a full covenant (after the optional discard), the reward is lost (`:1036`). No grog is created; a later Hire is a separate action (`:1040`).

**HOLD-081 (World-concluded reward).** After all Aftermath step-3 departures, the World gains its reward holdings as **permanent** holdings in the order it chooses; for each choose a surviving live zone with an empty holding slot; if none remains put it in reserve; a zone may hold only one holding and rewards cannot replace existing holdings (`:1037`, `:850`). Set-aside rewards are captured at step 2 before removals (`:842`).

**HOLD-082 (no reward cases).** Salvage and sacrifice give no outcome reward; withdrawal or overrun gives no reward by itself; a withdrawn/overrun target that is World-concluded still gives its printed World-concluded reward (`:1038`, `:848`).

**HOLD-083 (reward + destruction at step 3).** Rewards and destruction of holdings happen at Aftermath step 3 with departures (`:951`); a Secured target's zone holdings are destroyed before moving survivors to reserve (`:845`).

**HOLD-084 (events).** `RewardHoldingGained {definitionId, controller, destination}` PUB, `HoldingGained`/`HoldingDestroyed {holdingId, cause:'secure'|'sacrifice'|'departure'}` PUB.

---

## 11. Intel and reveal

**INTEL-001 (Intel resource).** `intelBySituation[situationId] ∈ 0..2`, Troupe only, PUBLIC counters (`:810`, `:825`, `domain-model` §3). Intel belongs to a specific Situation; when the Situation departs its zone and Intel cease to exist (`:884`, `:2542`).

**INTEL-002 (gain).** Reconnoitre gains 1 Intel at the chosen Situation (max 2) (`:815`, `:422`, `:476`). No other base source gains Intel. Gain clamp must not exceed 2; excess is lost (gain attempt still resolves).

**INTEL-003 (spend windows — exactly three, `:804–:807`, `:400`, `:450`, `:570`).**
| Window | Timing | Locations | Command |
|---|---|---|---|
| Day turn start | before choosing the Day action; a pass (forced or voluntary) still counts as a Day turn | any live Situation (`:810` "at a Situation") | `INTEL_REVEAL` in `day` phase before action (`SPEC-GAP-HOLD-05`) |
| Dusk | before the Troupe declares target/party | any live Situation | `INTEL_REVEAL` in Dusk `intel` stage |
| Challenge/anchor step 1b | after declaration, before the World intervenes | **active Situation only** | `CHALLENGE_STEP {step:'1b', input:{reveals:[...]}}` |

No other Intel window exists; Intel not spent is kept. Spending 1 Intel is the cost; spent Intel is gone (`:810`).

**INTEL-004 (legality).** `INTEL_REVEAL` is legal iff: correct window/seat; `intelBySituation[situationId] ≥ 1`; at that Situation at least one **face-down item** remains: a face-down World creature or a prepared **placed** Plan (`:810–:811`). If nothing face down remains there, Intel cannot be spent there (`:811`). Unbound Plans cannot be newly revealed (`:813`). Choosing a face-down item of which nothing is face down is illegal (`ILLEGAL_TARGET`), no Intel spent.

**INTEL-005 (resolution algorithm — atomic).**
1. Validate `INTEL-004`; choose target item (the Troupe chooses; it may choose a creature or placed Plan but not inspect identity first).
2. Spend 1 Intel: decrement, emit `IntelSpent {situationId, amount:1, remaining}` PUB.
3. Resolve the reveal instruction as one paid instruction: `ItemRevealed {targetRef, identity, channel:'intel', situationId}` PUB; convert target to face up (creature) or set `knownIdentity=true` (placed Plan); if the target was already known/face up by the time this resolves (e.g. a Drive revealed it earlier in the chain), emit `ItemAlreadyRevealed`/no-op instead — no retarget, no refund (`:2343–:2344` semantics).
4. Resolve the compulsory chain (the reveal is a **Troupe reveal** event; e.g. The Commissioner No One Has Met's Drive fires, `:1851`, `:2344`) before another Intel spend or the next step.
5. A revealed Plan remains **face down** at its Situation with its identity known through every later legal move, including recovery and becoming unbound (`:821`). A revealed World creature is turned face up permanently (`:821`).

**INTEL-006 (reveal channels — canonical table, RC1.0 `:817`).**

| Channel | Cost | Intel spent? | Window | Target scope | Notes |
|---|---|---|---|---|---|
| Intel spend | 1 Intel at that Situation | yes | three windows | one face-down creature or placed Plan at that Situation | must have a face-down item |
| Day Reconnoitre | 1 Day action + 1 available effort (from any Troupe creature with printed effort) | no | Day action | any named live Situation; gain 1 Intel **or** reveal one face-down item | requires at least one available mode (`:2367`) |
| Night Reconnoitre | 1 beat + 1 available effort (committed **or home** person) | no | Night action (active Situation) | active Situation; gain 1 Intel **or** reveal one face-down item | Reply-only window (`:476`, `:486`) |
| Card *Word from Both Banks* | Day action + printed cost | no | Day | two different live Situations, each with ≥1 face-down item; name/reveal two items in chosen order | resolve immediate reveal consequences before the second (`:1511–:1513`) |
| Card *Names Written Before Nightfall* | Reply + printed cost | no | Reply to a Reconnoitre declared to gain Intel | reveal a named prepared Plan at the active Situation (after gaining Intel) | only if a Plan remains prepared there (`:1493–:1495`) |
| Plan invocation (World or Troupe) | as printed/prepaid | no | invocation | the invoked Plan's identity | revealed when invoked (`:537`, `:1603+`) |
| Transfer Preparations | Day action + printed cost | no | Day | the moved Plan | reveal, unbind, then place face down at destination with identity known (`:1677–:1679`) |
| World Plan reveal (intervention) | n/a | no | step 2 | the invoked World Plan | revealed before the Reply so the Troupe may cancel (`:802`) |
| Automatic reveals | none | no | trigger | activation, Drive firing, break, enter reserve/leaves play; **Work-anchor declaration requires face up** | `:798`, `:1103` |
| Removal reveal | removal cost | no | removal | piece leaving play | face-down creature revealed as it is removed (`:425`, `:750`, `:885`) |

**INTEL-007 (Reconnoitre — one procedure, two windows).** Declare target, mode and person; the Troupe may invoke one eligible Reply; then pay any effort and resolve. **After paying effort, record the Reconnoitre event and resolve Drives/breaks before gaining Intel or making the declared reveal**; if the chosen item is already face up because of a Drive, no further reveal/retarget/refund occurs (`:489`, appendix `:2343`). Day: any live Situation, effort from a creature with printed effort (`:422`); Night: active Situation, committed or home person (`:476`). Intel gain capped at 2.

**INTEL-008 (reveal semantics).** A reveal shows an item's identity to both players (`:821`, Glossary `:2509`); it never exposes unrelated cards (`:821`). A revealed prepared Plan stays face down with known identity through every later legal move (`:821`); a Plan returned to hand after being revealed stays **face up beside the hand** and still counts as in hand (`:409`). A face-down creature's identity, once revealed, never becomes unknown (`:798`).

**INTEL-009 (public/private visibility matrix — WS2).** | Data | Visibility | RC1.0 |
|---|---|---|
| deck order, aside Situations, RNG | SRV | `:827`, architecture |
| hand contents, Plan identity while unrevealed | PRIV:owner | `:827` |
| face-down World creature identity | PRIV:owning seat + SRV until revealed (`CRE-042`; domain-model says SRV → `SPEC-GAP-CRE-02`/`SPEC-GAP-INTEL-03`) | `:796–:798` |
| face-down creature type, zone, assignment, markers, attached permanents | PUB | `:798`, `:825` |
| World power Strain/broken/used/drive markers, face down or not | PUB | `:825` |
| prepared Plan owner, Situation, amount paid, Plan marker number | PUB | `:825` |
| placed Plan identity unless revealed | PRIV:owner | `:827` |
| Intel counts per Situation, resources, scores, recorded points | PUB | `:825` |
| holdings, hire price, printed/current profiles, faction, location | PUB | `:825` |
| covenant state (holdings, waiting grogs), equipment | PUB | `:825` |
| reveal events (identity shown) | PUB (atomic conversion) | `:821`, `protocol.md` §5 |
| recovery destination choices (unbound Plans) | PRIV until simultaneous reveal | `:890–:891` |

**INTEL-010 (anti-leak invariants).** Projections, logs, error payloads and queries MUST NOT include: unrevealed hidden identity, another seat's hand, deck order, private Plan identities, private recovery destinations (`architecture.md` §3, `protocol.md` §5). Error messages report codes/rule IDs only (`protocol.md` §7). Redaction tests MUST enumerate every WS2 event/snapshot field.

**INTEL-011 (commands/events).** `INTEL_REVEAL {situationId, targetId}` for Day-turn/Dusk; `CHALLENGE_STEP {step:'1b', input:{reveals:[{targetId}]}}` in attempts; events `IntelSpent`, `ItemRevealed`, `ItemAlreadyRevealed`, `IntelGained`, `ReconnoitreRecorded`, `PlanIdentityRevealed`. Protocol gaps: Day-turn and Dusk windows both share one command; add explicit `window:'dayTurnStart'|'dusk'` validation and allow step 1b repeat spends (`SPEC-GAP-HOLD-05`, `SPEC-GAP-INTEL-01`).

---

## 12. Keywords, tag-table semantics and payment order

**INTEL-100 (canonical vocabulary).** RC1.0 canonical term is **keyword** (also called a tag); "trait" no longer exists in the rules (`plan D9`, `:1056`, `Glossary:2475`, `:2533`). A keyword is "a word printed on a card or a reference card that gives it a rule, or that other cards can name" (`:1056`). Every component uses the same keywords; a component either has a keyword or it does not; duplicates do not add (`:1056`).

```ts
type KeywordSpec =
  | { keyword:'Ethereal'|'Bound'|'Fragile'|'Hidden'|'Unique'|'Spell'|'Anchor' }
  | { keyword:'Barred'; subject:'tools'|'creatures'|'helpers'|'capability'; capability?: Capability }
  | { keyword:'Cheap'; payment:PaymentScope; amount:1|2|3 }
  | { keyword:'Costly'; payment:PaymentScope; amount:1|2|3 }
  | { keyword:'Potent'; amount:1|2|3 }
  | { keyword:'Attach' }
  | { keyword:'Arcane'|'Engineering' };      // panel-granted
type NameableLabel = 'Magus' | 'Crime' | Faction | Domain | Detail; // no rules of their own
```
`schema` validation: each card/profile/panel keyword list MUST contain only known keyword specs; grog profiles MUST have zero or one keyword (`:1078`).

**INTEL-101 (keyword sources).**
- Printed on card/profile data (`keywords: KeywordSpec[]`); grog profile zero or one (Bound/Fragile lifecycle rules are not extra keywords, `:1078`).
- Panel-granted: the current Situation panel gives **Arcane** (base pool, e.g. *The Working at the Unfinished Tower* II/III) or **Engineering** (optional module only — not included; base data MUST NOT grant it, `:1074`, `:1732`, `:2405`).
- Attachments do not change a grog profile's keyword count but can add their printed effect (`:1078`); e.g. *Trick Cane* grants the host Potent 2 (`:1694`).
- Nameable labels (Magus, Crime, factions, domains, details) are printed words other cards may name; they give no unprinted ability (`:1073`).

**INTEL-102 (keyword rules — canonical table; must be implemented as passive/triggered effect programs).**

| Keyword | Rule (RC1.0) | Implementation |
|---|---|---|
| **Ethereal** | First paid intervention or committed contribution consumes it; keep in play until attempt close; removed even if cancelled/suppressed; reveal/carry/compulsory Drive are not use (`:1062`, `:2369–:2379`) | `onFirstUse{consume:true, removeAt:'attemptClose'}`; cross-ref `CRE-055` |
| **Bound** | Leaves play when its bound Situation departs; World grogs, temporary holdings, attachments on Situations use this lifetime sense; a Plan is **placed**, not Bound (`:1063`, `:2414`) | `onHostSituationDeparture{destroy}`; lifecycle tag only |
| **Fragile** | Reminder of the overrun rule: a carried Troupe grog leaves play if its endeavour overruns; every Troupe grog has this lifecycle rule (`:1064`, `:2461`) | `onOverrun{destroy if carried}`; cross-ref `CRE-071`/night pipeline |
| **Hidden** | World creature may enter face down unless a public entry names its profile; no price/capacity/ability change (`:1065`, `:2466`) | entry rule `CRE-040` |
| **Unique** | Only one with this rules name in play, counting reserve; card and token copy same power; escalation naming an existing Unique power summons it (`:1066`, `:2538`) | uniqueness service `CRE-090` |
| **Barred (X)** | X cannot contribute or use abilities here while the printed restriction applies; Court bars tools at Securing III–IV (carried grogs count as tools) (`:1067`, `:1709`) | allocation/step-5 predicate `isBarred(target, situation, stage, route)` |
| **Cheap/Costly (payment) N** | Reduce/increase that Supply payment by N; apply largest of each once; stop at 0; payment-specific scope (`:1068–:1069`, `:1082`) | price resolver `INTEL-104` |
| **Potent N** | Replace a creature's printed +1 clause additions or raises with +N, capped at 3; use highest simultaneous N, never add; Plans/Complicate not Potent (`:1070`) | modifier magnitude resolver; cross-ref `CRE-054` |
| **Attach** | Permanent enters on its printed legal host and follows it (`:1071`, `:1086–:1096`) | attachment subsystem `HOLD-100+` |
| **Anchor** | Creature's printed weak point; clean anchor breaks a power without moving its Situation, or removes a specialist/grog; earlier Drive break resolves normally; only a grog uses the two capability-1 clauses fixed at declaration (`:1072`) | cross-ref `CRE-080`–`CRE-088` |
| **Magus/Crime/factions/domains/details** | Nameable only; no ability; Magic capability alone is not Magus; a detail does not imply its parent domain (`:1073`) | `NameableLabel` fields; effect conditions may name them |
| **Arcane/Engineering** | Panel-granted word; only cards that name it care; Engineering is module-only (not included in this release) (`:1074`) | dynamic `situation.keywords` while at position; data flag `moduleOnly` |
| **Spell** | Invoking this Plan records a Cast; preparing does not (`:1075`) | cross-ref `CRE-061`/`CRE-062` |
| **Stunned/Fatigued** | Stun ends at Dawn; Fatigue ages at Dawn/clears at cycle close; Rest removes either age (`:1076`) | cross-ref `CRE-100`–`CRE-104`, CORE ch.6 |

**INTEL-103 (stacking rules).** Duplicate keywords do not add (`:1056`). Simultaneous Potent: highest N (`:1070`). Cheap/Costly: largest applicable Cheap and largest applicable Costly once each, then stop at 0 and pay once (`:1082`). Barred: same printed restriction does not stack (boolean). Unique: instance count, not stacking. Hidden/Ethereal/Bound/Fragile/Anchor/Spell are flags/triggers.

**INTEL-104 (payment-order algorithm — MUST; used by every Supply payment).**
```
resolveSupplyPrice(base, paymentContext):
  price = base                        // printed price, or chosen safe/Overdrive, or 1, or hand-play price
  cheap = max(amount of all applicable Cheap(paymentContext))
  costly = max(amount of all applicable Costly(paymentContext))
  price = max(0, price - cheap + costly)   // clamp >= 0 once
  pay once (single transaction)
```
- World hand-play surcharge = one Costly 1 modifier combined with other modifiers, not an extra payment (`:519`, `:1082`).
- These keywords never change responses, effort or Day actions (`:1082`); they do not change payments already made (`:1082`).
- A global panel price applies to both players (`:1090`).
- `Paid in Advance`/`Standing Arrangements` Cheap apply to interventions only as printed (including safe/Overdrive price) (`:1697–:1705`).

**INTEL-105 (dynamic panel keywords).** Panel effects grant keywords to the Situation while that panel is current (e.g. *Arcane*, `:1074`; *Open exchange*/*Conflicting commitments* are price effects, not keywords). The engine MUST expose `situationKeywords(situationId)` = current panel keywords. Cards/profiles that name a keyword (e.g. Bound Savant reads Arcane) test this set. Data validation: base pool MUST NOT contain *Engineering* anywhere (module not included); *Practical Deputy*'s Engineering alternative is implemented but flagged `moduleOnly` and unreachable in base data (`:1074`, `:1732`, `:2405`, `SPEC-GAP-HOLD-07`).

**INTEL-106 (data contract & validation).** Card/profile JSON carries `keywords: KeywordSpec[]`; panel JSON carries `keywordEffects`/`panelKeywords`; the compiler MUST validate: known IDs/params; grog profiles ≤1; no `trait` field anywhere (renamed at RC1.0, `:1056`); no Engineering in base data; no duplicated identical keyword (duplicates harmless but should be rejected/warned for data hygiene).

**INTEL-107 (visibility).** All keywords and nameable labels are printed/public (`:825`); dynamic panel keywords are public. No hidden keyword state exists in the base game.

---

## 13. Attached permanents

**HOLD-100 (definition contract).** 4 base attached permanents (`:1691–:1709`): each `{id, name, cost, faction?, unique?, attachHost, effectProgram}`. Host specs:
- `faceUpCreature` — *Trick Cane*, *Paid in Advance* (`:1694`, `:1704`).
- `liveSituation` with faction restriction/fallback — *Standing Arrangements*: a live Situation of the Failing Market, or any live Situation if none is live; choice checked at attaching (`:1697–:1698`).
- `liveSituation` — *Writ of Personal Attendance* (`:1708`).

**HOLD-101 (state).** `AttachedPermanentState {id, definitionId, hostPermanentId, controller, owner, face:'up'}`. The attachment is **always face up**, uses **no power/support/holding place**, several may share a host; ordinary Cheap/Costly/Potent/Unique rules apply (`:1088`).

**HOLD-102 (Deploy).** Shared Day action `DEPLOY_ATTACHMENT {cardId, hostId}`: choose a legal host, pay the card's printed cost once, put it beside the host. The card and host keep their own owner/controller; a legal host need not benefit from the effect — apply only abilities/resources it actually has (`:1090`). Not a Plan invocation and not a Cast. Events: `AttachmentDeployed {attachmentId, hostId}` PUB.

**HOLD-103 (follow the host).** The attachment shares its host's location and moves with it; it stays attached when a power breaks, when an assigned creature moves to reserve, or when a visiting creature returns home; attachments in reserve have no abilities; it moves only with its host or through a printed effect — no independent reattachment action (`:1092`). Relocate/summoning/recovery/returning home carry it (`:2388`).

**HOLD-104 (removal/cleanup matrix — RC1.0 `:1086–:1096`, appendix `:2381–:2390`).**

| Case | Attachment result |
|---|---|
| host leaves play | discard to owner's discard pile (`:1094`, `:2383`); attachments on a departing Situation are discarded (`:2386`) |
| Disperse attachment alone | attachment removed; host stays (`:1094`, `:2383`) |
| Secure | discard attachments on the Secured Situation and on every creature **assigned there before** survivors move to reserve; attachments on the visiting Troupe party travel home (`:2385`) |
| Other Situation departure | attachments on the departing Situation discarded; attachments on surviving assigned powers/specialists/permanent holdings follow to reserve and are inactive; a temporary holding or Bound grog stops existing so its attachments are discarded (`:2386`) |
| creature leaves play (anchor/Disperse/overrun/Ethereal cleanup) | discard that host's attachments (`:2387`) |
| power breaks only | attachment stays attached; power remains in play (`:2387`, `:1092`) |
| creature survives and moves | travels with host (`:2388`) |

**HOLD-105 (effect primitives).** Attachments are passive EffectPrograms bound to `hostPermanentId`: `Potent 2` on host's printed +1 interventions (*Trick Cane*, `:1694–:1695`); host intervention Supply `Cheap 1` (*Paid in Advance*, `:1704–:1705`); zone grog intervention Supply `Cheap 1` (*Standing Arrangements*, `:1699`); `Barred(tools)` at Approach Challenges (*Writ of Personal Attendance* — not suppression/intervention; applies at final allocation, carries grogs count as tools, does not bar at Undertaking/Securing/anchors, `:1708–:1709`). Effects use the modifier resolvers of `INTEL-102`/`INTEL-104`.

**HOLD-106 (events/visibility).** `AttachmentDeployed`, `AttachmentMoved {attachmentId, hostId}` (implicit only — no independent move event unless a printed effect moves it), `AttachmentDiscarded {attachmentId, cause}`; PUB. Attachments are public permanents (`:825`).

**HOLD-107 (SPEC-GAP integration).** `domain-model.md` has `AttachedPermanentId` in creature/Situation state and `PermanentRef`; protocol has no attachment event family; effect-dsl has `passive` window and `createPermanent`/`createToken` but no typed `attach` operation — add `attachPermanent{cardId, hostId}` and `discardAttachment` primitives. Logged `SPEC-GAP-HOLD-08`.

---

## 14. Factions, domains and details

**HOLD-130 (faction data).** Enumerations (`:917–:919`): `Lord's Writ, River, Common Opinion, Unquiet Dead, New Mills, Fae Queen's Hunt, Failing Market, Commission`. Every World power, specialist, holding and Situation belongs to exactly one faction (`:919`); a token takes its printed faction, or if none (e.g. grogs) the faction of whatever created it (Hire → holding's faction, `:937`, `:919`); a Situation prints its faction in the District line (`:1864`). A faction has **no rules of its own** except where a rule/card names it (`:919`, Glossary `:2457`).

**HOLD-131 (domain/detail).** Domain ∈ `{Magic, Faerie, Infernal, Divine, Mundane}`; detail is one of the domain-specific printed values (`:923–:931`). `Supernatural` = any domain except Mundane (`:933`, Glossary `:2529`). A card may refer to either level; a detail does not imply its parent domain; domains/details are independent of factions (`:933`, `:1073`). Domains/details have no rules of their own (`:933`).

**HOLD-132 (data/validation).** Situation definition carries `faction`, `domain`, `detail`, `escalation`, `rewards`. Validation MUST enforce: known enum values; exactly one faction/domain/detail per Situation; every World creature/holding definition that prints a faction uses a known faction; every faction's muster point appears on ≥1 Situation (`:1830`); escalation printed-entry budgets (`HOLD-070`). Troupe holdings print no faction (`:1814–:1828`); Troupe starting creatures print no faction (`:1416–:1423`) — the membership sentence at `:919` is scoped to World pieces + Situations (`SPEC-GAP-HOLD-09`).

**HOLD-133 (visibility).** Faction, domain, detail and panel keywords are PUBLIC printed data (`:825`, `:1864`); no hidden class fields.

---

## 15. Commands (WS2 holdings/Intel/tag scope)

**HOLD-140.** Commands are those of `protocol.md` §2.2; payload details normative for WS2 (merge required — `SPEC-GAP-HOLD-05`/`06`):

| Command type | Payload | Preconditions | Resolution / events |
|---|---|---|---|
| `DAY_ACTION` `{action:{kind:'HIRE', holdingId}}` | see `HOLD-020` | phase day, action, holding active+room | pay price; create grog; `HoldingHired`,`GrogCreated` |
| `DAY_ACTION` `{kind:'RECRUIT', situationId, specialistDefinitionId, face}` | `HOLD-030` | World, World holding in zone, free support, 2 Supplies | create specialist; `SpecialistRecruited` |
| `DAY_ACTION` `{kind:'PLAY_DAY_PLAN', cardId, targets, choices}` | card effect program | Plan in hand, Day-only, affordability, legal targets/choices before payment | resolve transaction; e.g. `establishHolding`, `invitations`, `wordFromBothBanks`, `enhanceHolding`, `training`; `HoldingGained`,`HoldingEnhanced`,`ItemRevealed` |
| `DAY_ACTION` `{kind:'DEPLOY_ATTACHMENT', cardId, hostId}` | `HOLD-102` | attachment card in hand, legal host chosen before payment | pay; `AttachmentDeployed` |
| `DAY_ACTION` `{kind:'RECONNOITRE', situationId, mode, targetId?, effortFrom}` | `INTEL-007` | Day action, effort available, at least one mode available | pay effort; `ReconnoitreRecorded`; chain; then `IntelGained`/`ItemRevealed` |
| `INTEL_REVEAL` `{situationId, targetId}` | `INTEL-003`/`INTEL-005` | correct window; Intel ≥1; face-down item | `IntelSpent`,`ItemRevealed`; chain |
| `CHALLENGE_STEP {step:'1b', input:{reveals:[{targetId}]}}` | `INTEL-003` | attempt step 1b, active Situation, Intel ≥1 | same, may repeat per Intel with chain between |
| `AFTERMATH_CHOICE {step:1, choice:{discharges:[{powerId,supplies}]}}` | `CRE-074` | Aftermath step 1 | `ContainmentDischarged` (cross-ref CRE) |
| `AFTERMATH_CHOICE {step:3, choice:{rewardZoneChoices:[...], discardHoldingId?}}` | `HOLD-035/080/081/084` | Aftermath step 3 | `RewardHoldingGained`, `HoldingGained`, `HoldingDiscarded` |
| `RECOVERY_PLACEMENT {permanentIds}` / `RECOVERY_PLAN_DESTINATIONS` | `HOLD-061`/`protocol.md` | Dawn recovery due | `ReservedPermanentsPlaced`, `PlanDestinationsRevealed` |
| Automatic: arrivals at Dawn/entry/Shelter | `HOLD-071` | advance into position | `ArrivalResolved`, `MusterPointArrived`, `HoldingGained`, `PowerSummoned` |

**HOLD-141 (queries).** `holdingView(state, holdingId)` (definition+state+currentProfile, PUB); `grogApplicableProfile(state, grogId)` (derived PUB); `hireOptions(state, seat, holdingId)`; `recruitOptions(state, situationId)`; `intelRevealTargets(state, situationId)` (Troupe only, hides identities); `keywordState(state, permanentId)` (PUB); `attachmentHosts(state, cardId)`.

**HOLD-142 (failure modes).** Illegal: no room/limit, holding inactive/reserve, wrong phase/seat, unaffordable, illegal host/choice, no face-down item (Intel spend), plan not Day-only, target controller restriction fails. Legal no-ops: none for Hire/Recruit/Enhance (they always change the board if legal); Intel spend always consumes Intel (no legal no-op except already-known target → still spends and emits reveal/no-op per `INTEL-005`).

---

## 16. Invariants (engine-enforced, WS2)

**HOLD-150.**
1. ≤1 World holding per zone; ≤4 Troupe holdings at covenant; ≤3 waiting Troupe grogs (`:939–:940`).
2. Every holding has exactly one printed profile; current profile only diverges by resolved upgrades; Hire price/name/faction/keyword/effort/anchor never change by upgrade (`:964`).
3. No `sourceHoldingId`/`creationProfile` fields exist; grog capabilities resolve only from printed + active applying profiles (`:944`, `:962`, `:968`).
4. Applicable profile: max level per capability (never sum), OR alternatives, frozen at allocation (`:968`, `:1001`).
5. Temporary holdings exist only while their Situation lives; permanent World holdings in reserve have no abilities (`:948–:949`, `:273`).
6. Holdings never change controller/owner via any base rule; Enhance may target regardless of controller (`:1117`, `:1529`).
7. Arrivals resolve on every advance into a position; backward moves create none; no permanent "ever resolved" set exists (`:1012–:1013`).
8. Printed-entry budgets hold in data: minor ≤2/no power; major ≤3/≤1 power (`:1029`); each faction has ≥1 muster-point Situation (`:1830`).
9. Intel ∈ 0..2 per Situation, Troupe only, spent only in the three windows; 1 Intel = 1 reveal; reveal makes identity known; revealed Plan stays face down known (`:804–:821`).
10. Keywords: known vocabulary only; grog profile ≤1; duplicates don't add; highest Potent; largest Cheap/Costly once; payment clamp ≥0 (`:1056`, `:1078`, `:1082`).
11. Attachments are always face up, follow hosts, use no slot; host leaving play discards them exactly once (`:1088–:1096`, `:2390`).
12. Every World piece/Situation has exactly one faction; Troupe pieces have none; faction/domain/detail give no rules (`:919`, `:933`).

---

## 17. SPEC-GAPs (RC1.0 / spec-integration defects)

**SPEC-GAP-HOLD-01 — `HoldingState.role` conflates orthogonal roles.** `domain-model.md` §5.3 has `role: 'temporary'|'permanent'|'reward'|'musterPoint'`, but RC1.0 `:954` says these "are roles, not separate types": a permanent reward holding can also be a muster point (e.g. *The Bailiff's Muster Hall* as a World-concluded reward, `:1991`); a temporary arrival holding is also a muster point. Recommendation: replace `role` with `lifetime`, `provenance`, `isMusterPoint`, `rewardOnly` (from definition) as in `HOLD-002`/`HOLD-003`.

**SPEC-GAP-HOLD-02 — `sourceName` naming conflicts with "record no source".** `domain-model.md` §5.3 `HoldingState.sourceName` is safe as holding provenance, but the name invites confusion with the removed grog source record (`:944`). Recommendation: rename to `provenance: 'starting'|'arrival'|'reward'|'card'` and document that no grog→holding link exists.

**SPEC-GAP-HOLD-03 — missing Willing Hand and grog fields.** `domain-model.md` §5.1 `GrogState` has no field for the Willing Hand Hire choice, and `profileOverrides: CapabilityLevels` is undefined/contradicts the no-source model. Recommendation: `GrogState = { kind:'grog'; controller; profileName; face; willingHandChoice?: Capability; boundTo?: SituationInstanceId; fragile:boolean /*derived from controller==Troupe*/; carried?:boolean; used?:boolean }` and no persisted applicable profile.

**SPEC-GAP-HOLD-04 — `SituationState.escalatedArrivalsResolved` contradicts repeat arrivals.** See `SPEC-GAP-CRE-07`: RC1.0 requires an arrival on **every** advance into a position (`:1012–:1013`); a permanent resolved-position set suppresses repeats. Recommendation: resolve on the advance event; store only transient per-advance bookkeeping (e.g. `lastAdvance:{cycle,from,to}`, SRV), never an ever-resolved list.

**SPEC-GAP-HOLD-05 — protocol lacks Intel windows and DayAction kinds.** `protocol.md` lists `INTEL_REVEAL` under Dusk only, while RC1.0 allows Intel at Day-turn start and step 1b (`:804–:807`, `:570`), and does not enumerate `DayAction` kinds for Hire/Recruit/Enhance/Deploy-attachment. Recommendation: add `window` validation (`dayTurnStart|dusk|step1b`) or separate commands, and the `DayAction` union from `HOLD-140`/`CRE-110`.

**SPEC-GAP-HOLD-06 — no command for covenant-full discard/gain choice.** RC1.0 `:956` gives the Troupe a choice (discard one holding first) inside a reward/card-gain transaction; `protocol.md` has no command/choice field for it. Recommendation: extend `AFTERMATH_CHOICE` step 3 with `discardHoldingId?` and allow the same choice inside Day-Plan resolutions (`Invitations to Unlikely Suppers` etc.) as a `beforePayment`/`onResolution` choice in the effect program.

**SPEC-GAP-HOLD-07 — `Keyword` type and module-only data flag undefined.** `domain-model.md` references `Keyword` but never defines it; `effect-dsl.md` trigger enum includes `'...'` and `grantKeyword` without a typed param; *Arcane/Engineering* need a panel-grant mechanism + `moduleOnly` data flag so base validation can assert Engineering absent (`:1074`). Recommendation: adopt `KeywordSpec`/`NameableLabel` from `INTEL-100`, add `panelKeywords` to Situation data, validate base pool has no Engineering.

**SPEC-GAP-HOLD-08 — attachment operation/event family missing.** protocol/effect DSL have no typed attachment deploy/follow/cleanup primitives (`attachPermanent`, `discardAttachment`), and no attachment events. Recommendation: add `attachPermanent{cardId,hostId}` / `discardAttachment{id,cause}` operations; events `AttachmentDeployed`, `AttachmentMoved`, `AttachmentDiscarded`; secure/departure cleanup hooks owned jointly with AFT/CORE.

**SPEC-GAP-HOLD-09 — faction membership scope wording.** RC1.0 `:919` says "Every World power, specialist, holding and Situation belongs to one faction" but Troupe holdings/creatures print none (`:1814–:1828`, `:1416–:1423`); the intended scope is World pieces + Situations. Recommendation: implement faction as nullable for Troupe pieces; no rules depend on a Troupe piece's faction in the base game; validate World/Situation non-null.

**SPEC-GAP-HOLD-10 — Plan "placed" terminology integration.** RC1.0 canonicalises Plan states to **placed at a Situation / unbound** (`:2493`, `:2497`), but `domain-model.md` `PlanState.mode` uses `'placed'|'unbound'` correctly while `protocol.md` command notes and several spec names still use "bound"/"prepared". Recommendation: keep engine enums `placed|unbound|hand|resolving|discarded`; never use Bound as a Plan state (Bound is the lifetime tag only, `:2414`).

**SPEC-GAP-INTEL-01 — protocol Intel-window command surface.** `protocol.md` lists `INTEL_REVEAL` only in the Dusk table, but RC1.0 allows Intel at the start of each Troupe Day turn and at Challenge step 1b (`:400`, `:450`, `:570`, `:804–:807`). The command also needs per-window location rules (Day/Dusk any live Situation; step 1b active Situation only) and multi-spend support at 1b. Recommendation: add `window` validation (`dayTurnStart|dusk|step1b`) or separate commands; step-1b spends run through `CHALLENGE_STEP {step:'1b'}` with the compulsory chain between spends. (Cross-ref `SPEC-GAP-HOLD-05` for the DayAction surface.)

**SPEC-GAP-INTEL-02 — prepared-Plan identity visibility is under-specified.** `domain-model.md` §5.4 has `knownIdentity:boolean` but no field/rule for where an unrevealed Plan's identity lives or how projection changes on reveal; RC1.0 requires identity private until revealed, then known through all later moves, and a revealed Plan stays face down (`:796`, `:821`, `:827`, `:409`). Recommendation: store `identity` server-side and project it to the owner always, to the opponent only when `knownIdentity`; keep `knownIdentity` PUB; events `PlanIdentityRevealed` (owner-private) and `ItemRevealed` (public on reveal). (Cross-ref `DEC-INTEL-03`.)

**SPEC-GAP-INTEL-03 — hidden World identity owner-visibility.** Same underlying defect as `SPEC-GAP-CRE-02`: `domain-model.md` §9 marks a face-down World creature's identity `SRV until revealed`, but RC1.0 requires the owning World to keep the identity record (`:796`) and the server must project it to the owner on reconnect. Recommendation: `PRIV:world` + `SRV`; opponents/observers never see it before reveal; reveal converts to PUB atomically. Owned jointly with `creatures-powers.md`.

---

## 18. DECISIONs (manual silent — recommended defaults)

| ID | Decision | Default |
|---|---|---|
| `DEC-HOLD-01` | Applicable profile evaluation | Derived lazily via query; recomputed after any holding create/enhance/leave/controller change; never stored as mutable grog state; frozen only per attempt allocation (`:596`, `:970`) |
| `DEC-HOLD-02` | Upgrade ordering with two same-name holdings | Each holding's `currentProfile` independent; applicable merge takes max level per capability; enhancement applies immediately; no recompute of already-frozen allocations (`:966–:970`) |
| `DEC-HOLD-03` | Holding token identity | `HoldingId` unique per token; `definitionId` shared; marker freed on leave; new holding with same name is a new instance (`:974`) |
| `DEC-HOLD-04` | Hire price modifiers | No base effect modifies Hire price; only an explicit card that names the Hire payment may apply Cheap/Costly (none in base). Grog printed Cheap never affects Hire (`:994`, `:1082`) |
| `DEC-HOLD-05` | Reward placement choice granularity | World chooses reward order and zone one reward at a time; each placement validated against the current board; fallback reserve if no empty zone (`:1037`) |
| `DEC-HOLD-06` | Temporary holding destruction vs stop-existing | Both produce "token stops existing"; record `reason:'secure'` vs `'departure'` for the log only (`:948`, `:950`) |
| `DEC-HOLD-07` | Arrival entry order within a position | Printed order in the data (array order); positions ascending; across Situations `creationOrder` (`:1015`, `:1029`) |
| `DEC-INTEL-01` | Intel window location choice | Day-turn and Dusk windows may target any live Situation; step 1b only the active Situation; target must have ≥1 face-down item (`:804–:811`) |
| `DEC-INTEL-02` | Reveal of an already-known face-down item | Reveal instruction is atomic: if the item is already face up/known when the instruction resolves (e.g. a Drive revealed it), emit a no-op reveal event; the Intel is still spent, no retarget/refund (`:2343–:2344`; literal `:810` "reveals one face-down item") |
| `DEC-INTEL-03` | Prepared Plan identity representation | Store Plan identity server-side; `knownIdentity` PUBLIC flag; projection shows identity to owner always and to opponent iff `knownIdentity`; revealed Plan remains `faceDown`/`placed` (`:796`, `:821`, `:827`) |
| `DEC-INTEL-04` | Intel counters when zone departs | Intel at a departed Situation is destroyed with the zone; no transfer (`:884`) |
| `DEC-INTEL-05` | Keyword data representation | Use `KeywordSpec` objects with typed params (not free strings) so the build validator can check payment scope/parameters; `NameableLabel` separate (`INTEL-100`) |
| `DEC-INTEL-06` | Panel keyword lifetime | Keyword exists only while the Situation's current panel grants it; re-read on every position change; no lingering (`:1074`) |
| `DEC-INTEL-07` | Reveal channel ordering when several trigger | Channel instruction resolves first, then compulsory Drives/breaks chain; card effects that reveal two items resolve consequences before the second reveal (`:1513`, appendix `:2344`) |

---

## 19. RC1.0 traceability

| Spec | RC1.0 source |
|---|---|
| `HOLD-001`–`HOLD-005` | `:1793–:1830`, `:935–:958`, `:273`, `:939–:940`, `:2542–:2543` |
| `HOLD-010`–`HOLD-013` | `:941–:958`, `:1019–:1022`, `:1673–:1675`, `:1830`, `:885` |
| `HOLD-020`–`HOLD-024` | `:404–:425`, `:941–:945`, `:990–:996`, `:1806`, `:1820` |
| `HOLD-030`–`HOLD-032` | `:436`, `:946`, `:1747`, `:770–:782` |
| `HOLD-035`–`HOLD-036` | `:956`, `:980`, `:1525–:1546`, `:1830` |
| `HOLD-040`–`HOLD-046` | `:960–:984`, `:1525–:1546`, `:1814–:1828` |
| `HOLD-050`–`HOLD-055` | `:960–:974`, `:1001–:1006`, `:937`, `:1078`, `:1818` |
| `HOLD-060`–`HOLD-064` | `:845`, `:880–:893`, `:948–:952`, `:2385–:2386`, `:1117` |
| `HOLD-070`–`HOLD-075` | `:1010–:1029`, `:168–:173`, `:1830`, `:1864`, `:1991`, `:2228`, `:2318` |
| `HOLD-080`–`HOLD-084` | `:842`, `:845`, `:850`, `:1033–:1040`, `:866` |
| `INTEL-001`–`INTEL-011` | `:400`, `:450`, `:489`, `:570`, `:802–:827`, `:1511–:1513`, `:1493–:1495`, `:1677–:1679`, `:2343–:2344`, `:2509` |
| `INTEL-100`–`INTEL-107` | `:1052–:1084`, `:1074`, `:1694–:1709`, `:2361–:2365`, `:2454`, `:2466`, `:2475`, `:2482`, `:2531`, `:2533`, `:2538` |
| `HOLD-100`–`HOLD-107` | `:1086–:1105`, `:1691–:1709`, `:2381–:2390` |
| `HOLD-130`–`HOLD-133` | `:915–:933`, `:2446`, `:2457`, `:2529` |
| `HOLD-140`–`HOLD-150` | `protocol.md`, `domain-model.md` §5.3/§9, `:802–:827`, `:1056–:1082`, `:1793–:1830` |
