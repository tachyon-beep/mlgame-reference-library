# Canonical domain model — RC1.0

**Status:** v0.1 · owner: Lead · companion schemas: `data/schema/game-state.schema.json`
**Purpose:** one canonical set of types/fields shared by engine, server, client and tests. Detailed resolution algorithms live in `rules/*.md`; this file fixes names, shapes, visibility and lifecycles.

Visibility tags: `PUB` public, `PRIV:<seat>` visible to that seat only, `SRV` server/engine only. `seat` is `troupe` or `world`.

---

## 1. Game root

```ts
type GameState = {
  meta: {
    gameId: string;                 // PUB (table id)
    specVersion: 'RC1.0.0';         // PUB
    seed: string;                   // SRV (recorded in log; not sent to clients)
    createdAt: string;              // PUB
    config: GameConfig;             // PUB
    status: 'setup' | 'playing' | 'ended';  // PUB
  };
  cycle: number;                    // PUB, 1-based
  phase: Phase;                     // PUB
  activeSeat: Seat | null;          // PUB (null when engine resolves a phase transition)
  priority: { seat: Seat; reason: PriorityReason } | null; // PUB derived
  players: Record<Seat, PlayerState>;  // projection per seat
  situations: SituationState[];     // PUB (hidden fields per token type)
  queue: SituationInstanceId[];     // PUB order (definitions public; order public)
  situationPoolAside: SituationDefinitionId[]; // SRV (unseen set-aside)
  reserve: PermanentId[];           // PUB
  resolvedPile: ResolvedSituation[]; // PUB
  covenant: { holdings: HoldingId[]; waitingGrogIds: GrogId[] }; // PUB
  equipment: ToolId[];              // PUB (Troupe)
  pending: {
    decision: PendingDecision | null;      // PRIV to decision owner + public shape (see protocol)
    attempt: AttemptState | null;          // PUB while active; private commitments internal
    aftermath: AftermathState | null;      // PUB (step pointer); ledger PUB
    recovery: RecoveryState | null;        // PRIV destinations until reveal
  };
  log: { seq: number; lastEventId: string }; // PUB (seq only)
};
```

`GameConfig`: `{ seedMode: 'random'|'manual'; allowSpectators: boolean; timerSeconds?: number }`.

## 2. Phase controller

```ts
type Phase = 'setup'
  | { kind:'dawn'; stage:'drift'|'refill'|'arrivals'|'recovery'|'reset'|'income'|'enterDay' }
  | { kind:'day'; actionsLeft: Record<Seat, number>; passesInRow: number }
  | { kind:'dusk'; stage:'discard'|'intel'|'commit' }
  | { kind:'night'; beatsLeft: number; stage: ('approach'|'undertaking'|'securing'); activeSituationId?: SituationInstanceId; committedParty: CreatureRef[]; carried: CarriedRef[] }
  | { kind:'aftermath'; step: 1|2|3|4|5|6|7|8; ... }
  | { kind:'ended'; result: GameResult };
```

Phase invariants: exactly one phase object; `activeSeat` is null during automatic transitions; every phase transition emits `PhaseChanged`; Day ends after two consecutive passes or when a player with no actions passes; Night never begins without a Dusk commit; Aftermath always runs (even after decline).

## 3. Player state

```ts
type Seat = 'troupe' | 'world';
type PlayerState = {
  seat: Seat;
  name: string;                       // PUB
  resources: {
    supplies: number;                 // PUB 0..12
    vis: number;                      // PUB (Troupe 0..3; World always 0)
    intelBySituation: Record<SituationInstanceId, number>; // PUB (Troupe only; 0..2)
    responses: number;                // PUB (World 0..3, refresh at Dusk)
    dayActions: number;               // PUB
  };
  deck: CardId[];                     // SRV order; count PUB
  hand: CardId[];                     // PRIV:<seat>; count PUB
  discard: CardId[];                  // PUB
  score: number;                      // PUB
  recordedPoints: RecordedPoint[];    // PUB amounts/sources; recorded but unawarded
  preparedPlans: PlanState[];         // PUB markers/amount; identity PRIV unless revealed
  maxPreparedPlans: 3;                // PUB constant
  handLimit: 7;                       // PUB constant
  dailySteerUsed: boolean;            // PUB (World only; reset at Dawn; not a Situation marker)
  effectorPool?: never;               // (effort lives on creature profiles)
};
```

`RecordedPoint = { id; source: 'securedAward'|'seals'|'worldConclusion'|'hold'|'concession'|'overrun'|'card'; amount: number; awarded: boolean; note?: string }`.

## 4. Situations and zones

```ts
type SituationInstanceId = string;    // stable game-scoped id
type SituationState = {
  id: SituationInstanceId;            // PUB
  definitionId: SituationDefinitionId;// PUB
  position: 1|2|3|4|5;               // PUB
  highestPositionReached?: never;     // removed in RC1.0 (arrivals repeat on advance)
  creationOrder: number;              // PUB
  tier: 'minor'|'major';              // PUB (from definition)
  seals: { stage: 'approach'|'undertaking'|'securing'; route: 'A'|'B' }[]; // PUB ≤3
  holdMarker: 'unused'|'paid';        // PUB
  fundingMarker?: 'unused'|'used';    // PUB (card-specific panel effects)
  intel: number;                      // PUB 0..2 (Troupe counters at that Situation)
  zone: ZoneState;                    // PUB with hidden identities redacted
  preparedPlans: PlanMarker[];        // PUB marker/amount; identity PRIV
  attachedPermanents: AttachedPermanentId[]; // PUB (face/identity per visibility)
  escalatedArrivalsResolved: number[]; // SRV only; positions whose arrival has been resolved for this instance
};

type ZoneState = {
  powerSlot: PowerRef | null;         // PUB; face-down identity PRIV
  support: CreatureRef[];             // PUB; ≤4 shared specialist/grog
  holding: HoldingId | null;          // PUB; ≤1
  // attached permanents are on the Situation; Visiting Troupe creatures are not in the zone
};
```

Tracks/panels/routes/clauses come from the `situationDefinition` in `data/situations.json`: `positions[position] = { routes: {approach:{A:Clause[],B:Clause[]},...}, effects: [...] , keywordEffects: [...] }`. **Only the current position's panel is active**; struck-through routes are closed from the tight threshold; seals override tight threshold for the stage.

```ts
type Clause = { capability: 'Lockwork'|'Stealth'|'Influence'|'Force'|'Lore'|'Magic'; level: 1|2|3 };
type Keyword = string; // closed vocabulary from rules/holdings-intel-tags.md; Engineering carries moduleOnly:true in data
type RouteRef = { stage: Stage; route: 'A'|'B' };
```

Movement: `drift`, `steer` (World Day, once/day), `breakRetreat`, `printedEffect`, `shelterMove`. No other source may change position. Position changes never replay panel effects; a move is illegal if position does not change.

## 5. Permanents and creatures

```ts
type PermanentKind = 'situation' | 'creature' | 'tool' | 'holding' | 'attachedPermanent';
type PermanentId = string;
type PermanentRef = { kind: PermanentKind; id: string; controller: Seat; owner: Seat; face: 'up'|'down'; isToken: boolean; rulesName: string };

type CreatureRef = { id: string; kind: 'power'|'specialist'|'grog'; controller: Seat; assignedTo?: SituationInstanceId; slot?: 'powerSlot'|'support'; carried?: boolean };
```

### 5.1 Creature types (unified)

| Field | Power | Specialist | Grog |
|---|---|---|---|
| Troupe variant | Aelia (card; effort, capabilities) | five starting cards (effort, capabilities) | hired/carried external source; **Fragile** |
| World variant | card/token in a power slot; **Strain 0–3**, Drive, intervention, anchor, **Unique** | token with assignment; intervention, anchor; no Strain/Drive | token in a zone; Bound, local intervention; no effort/capabilities |
| effort | printed on profile (Troupe only) | printed (Troupe only) | none |
| capabilities | printed | printed | from grog profile (one per contribution) |
| state fields | `{ face, strain, broken, used, driveFired, obstruction, attached }` | `{ face, used, assignedTo, attached }` | `{ face, boundTo?, fragile, carried?, used?, sourceProfileId? }` |

```ts
type PowerState = { kind:'power'; controller:Seat; definitionId; face:'up'|'down'; strain:0|1|2|3; broken:boolean; used:boolean; driveFired:boolean; obstruction?: EffectRef[]; assignedTo?:SituationInstanceId|'reserve'; attached:AttachedPermanentId[] };
type SpecialistState = { kind:'specialist'; controller; definitionId; face; used:boolean; assignedTo?:SituationInstanceId|'reserve'; attached:AttachedPermanentId[] };
type GrogState = { kind:'grog'; controller; profileName:string; definitionId?; face; boundTo?:SituationInstanceId; fragile:boolean; carried?:boolean; used?:boolean; profileOverrides: CapabilityLevels };
```

Invariants: a zone has ≤1 power, ≤4 support creatures, ≤1 holding; a creature is assigned to at most one zone; Strain stays 0–3; broken iff Strain 3 except a clean-anchor state rule; `face:'down'` only for World creatures, and a named public entry must be `'up'`.

### 5.2 Powers lifecycle

`entered (Strain 0) → unbroken 0–2 → broken (3) → contained (<3) → unbroken`; used/Drive markers reset at Dawn; Strain and broken persist; break = reveal + retreat one position (unless clean-anchor-caused) + cancel ongoing modifiers/restrictions/suppression incl. applied-at-step-4 + keep paid costs/one-shot resolved effects; clean anchor breaks without retreat; anchor attempt continues if its target breaks via Drive.

### 5.3 Holdings and grog profiles

```ts
type HoldingState = {
  id: HoldingId; definitionId; controller: Seat; faction: Faction;
  lifetime: 'temporary'|'permanent';        // arrival vs reward/card
  provenance: 'starting'|'reward'|'card'|'arrival'; // how it entered
  isMusterPoint: boolean;                   // one of the eight faction rows

  assignedTo?: SituationInstanceId | 'covenant' | 'reserve';
  currentProfile: GrogProfile;      // printed + upgrades applied to this instance
  sourceName?: 'starting'|'reward'|'card'|'arrival';
};
```
`GrogProfile = { name; capabilities: {capability, level, altOf?}[]; keyword?: Keyword; hirePrice; faction; };`
Applicable profile for a grog = printed profile merged with every **active** holding its controller controls that creates that name: per capability take the highest level, alternatives become OR. No source/link record is stored; Willing Hand stores its one Hire-time choice on the grog.

### 5.4 Plans, tools, attachments

```ts
type PlanState = { cardId; owner:Seat; controller:Seat; mode:'hand'|'placed'|'unbound'|'resolving'|'discarded';
  placedAt?: SituationInstanceId; marker?: number; prepaid: boolean; knownIdentity: boolean; resolvingContext?: ActionRef };
```
Canonical words: **placed at a Situation** (not "bound"), **unbound** (prepared but not at a Situation). A revealed Plan stays face down with `knownIdentity:true`. Bound = lifetime tag only, never a Plan state.

Tools: deployed to Troupe equipment; ≤2 carried at Night; used marker per Night; may be Stunned/banned. Attachments: `{ id, definitionId, hostPermanentId, controller, face }` — follow host; discard when host leaves play, unless printed effect; cleanup order in `rules/core-loop.md`.

## 6. Attempt / Challenge

```ts
type AttemptState = {
  id; kind:'challenge'|'anchor'; situationId; stage: Stage; declaredRoute?: RouteRef; leaderCreatureId;
  reservedEffort: number; declaredClauses: Clause[];          // anchor requirements as declared
  step: 1|'1b'|2|'2b'|3|4|5|6|7;                              // explicit step pointer for replay
  intelRevealed: PermanentId[];                               // public reveal records
  intervention?: InterventionState;                           // source ref, costs paid, effect program, pending/cancelled/suppressed
  reply?: ReplyState;
  frozenAllocation?: Allocation;                              // leader/assistant/external/boost, committed capabilities
  clauseAnswerChoice?: { planId; capability; satisfies:boolean };
  recordedCasts: CastRecord[];
  freezes: AttemptFreeze;                                     // what cannot change after step 5
};
```
Ordering: declare → Intel reveals (each with immediate Drives/breaks) → intervention (pay+reveal together; drives/breaks before next choice) → step 2b forced public choices → Reply (pay+reveal; drives/breaks) → apply surviving effects (modifiers/Stun/suppression) → allocation+pay (freeze; commitment Drives/breaks) → base Cast → Counter-Magic → read requirements against frozen sources → clear/fail/concede.

## 7. Scoring and Aftermath

```ts
type Ledger = {
  recorded: RecordedPoint[];              // includes awarded flag
  situationIncome: { conclusions: RecordedPoint[]; holds: RecordedPoint[]; selectedForPayment: RecordedPoint[] };
  concessions: number; overruns: number; cardPoints: number;
};
type AftermathState = { step:1|2|3|4|5|6|7|8; captured: CaptureOutcome[]; departures: DepartureOutcome[];
  pendingRewards: HoldingDefinitionId[]; holdProvisional: SituationInstanceId[]; sacrificed: SituationInstanceId[]; };
```
Invariants: points are recorded when they arise and awarded together at step 7; Situation income (conclusions+Holds) ≤4 per Aftermath, whole awards only; Troupe points and concessions/overruns/card points uncapped; game ends after award at step 7 if either score ≥10 or cycle 10; Hold pays only if still live after step 3 and unpaid, then reduced later conclusion by 1; paid Hold is never refunded.

## 8. Departure & recovery

`departure reason ∈ {secured, salvaged, worldConcluded, sacrificed}`. On departure: Situation + zone teardown; World powers/specialists → reserve keeping markers/Strain/broken/attachments; World grogs stop existing; temporary holdings stop existing; permanent World holdings → reserve; attached permanents discarded unless Secure already removed; Situation's seals vanish; prepared Plans → unbound, stay prepaid and known-identity. Any departure makes recovery due; next Dawn after refill: World places reserved permanents (all at once, capacity applies), then both players secretly choose live destinations for unbound Plans or leave unbound, reveal together; a moved Plan counts as prepared at its new site for invocation but not for prep-reward cards.

## 9. Hidden information matrix

| Data | Visibility |
|---|---|
| deck order, RNG, unrevealed set-aside Situations | SRV |
| hand cards | PRIV:owner |
| face-down World creature identity | PRIV:world until revealed; other seat/observer redacted |
| power choices for hand-Deploy | PRIV:world until played |
| prepared Plan identity | PRIV:owner until revealed; marker/amount PUB |
| opening/Recruit chosen profile | PRIV:world until revealed |
| declared route/leader/paid costs/used markers | PUB |
| Intel counts, scores, recorded points, resource totals | PUB |
| private recovery destinations | PRIV until simultaneous reveal |
| all public board/zone/position/seal/Hold state | PUB |

## 10. Invariants (engine-enforced)

1. Exactly one active phase and at most one active command; command must match phase seat/priority.
2. Resources never below 0; Supplies/Vis/Intel/effort/Strain caps enforced; hand limit checked at Dusk; prepared-Plan limit 3.
3. A revealed identity stays revealed; a known Plan identity can remain face down.
4. A Situation moves only by the five mechanisms; position stays within I..final; declared route cannot change after step 5.
5. No effect applies twice through requirement rereads; one-shot Supply changes are not reversed.
6. Compulsory Drives/breaks resolve immediately when their event occurs, before the next printed choice/step; they grant no extra intervention/Reply.
7. Hidden fields never cross the redaction boundary in commands, events, errors, snapshots or timing-sensitive payload shapes.
8. Event log replay reproduces identical state hash; every state change is caused by exactly one recorded event.
