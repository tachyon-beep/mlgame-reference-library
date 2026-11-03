# Effect DSL — turning card text into engine effects

**Status:** v0.1 · owner: Lead · companion: `rules/card-catalogue.md`, `data/cards.json`
**Rule:** card behaviour is **data** first. Every card compiles to a typed `EffectProgram`; anything that cannot be expressed with the primitives is an explicit `customResolver` with its own engine unit test, listed in the catalogue.

---

## 1. Program shape

```ts
type EffectProgram = {
  id: string;                      // stable, e.g. "tool.quiet-passage-kit"
  cardId?: string;                 // owner card/profile, absent for panel/scenario effects
  window: EffectWindow;            // when the effect can be used/resolves
  trigger?: Trigger;               // for compulsory/passive effects (Drives, panel effects, attachments)
  condition?: Condition;           // additional legality/eligibility beyond the window
  costs?: Cost[];                  // paid at use time (one transaction)
  targets?: TargetSpec[];          // chosen at declaration unless the card says otherwise
  choices?: ChoiceSpec[];          // ordered choices made before payment/resolution when printed
  operations: Operation[];         // resolved in order
  duration?: Duration;             // default: instant
  visibility?: 'public'|'owner';   // effect events visibility, default public
  notes?: string;
  customResolver?: string;         // REQUIRED if operations cannot express the text
};
```

At use time the engine performs one atomic transaction: **validate window + condition + targets + choices + costs → pay → fixed timeline (Drives/breaks where RC1.0 requires) → resolve operations → emit events**. Costs are never refunded; cancelled effects do not refund; choices are fixed once the window passes.

## 2. Windows

| Window | Used by |
|---|---|
| `dayAction` | Day-only Plans, tools with Day passives, Hire/Deploy etc. |
| `dayPassive` | tool/attachment/creature passive during Day |
| `prepare` | Plans with a Night window (prepared during Day) |
| `nightChallengeReply` | Troupe Reply Plans |
| `nightChallengeIntervention` | World Plans / power / specialist / grog interventions |
| `challengeStep4` | effects applied when pending intervention resolves |
| `challengeStep5` | allocation/payment triggers |
| `challengeStep6` | base Cast / Counter-Magic |
| `challengeStep7` | final requirement check / clause-answer effects |
| `attemptClose` | Ethereal cleanup, normal discard |
| `onArrival` | escalation arrivals, muster points |
| `aftermathStep1..8` | containment/exchange, rewards, Hold/panel effects, cap, sacrifice, award |
| `onDeparture` | departure/recovery effects |
| `onEvent` | Drives (compulsory triggers), reveal-trigger effects |
| `passive` | continuous modifiers (keywords, attachments) |

## 3. Triggers (compulsory and passive)

```ts
type Trigger =
 | { kind:'drive'; event: 'firstCastHere'|'firstCommitForceHere'|'firstReconnoitreHere'|'firstRevealHere'|'firstPaidInterventionHere'|... ; perCycle:true }
 | { kind:'panel'; situationPosition: number | 'tight' }
 | { kind:'keyword'; keyword: 'Ethereal'|'Bound'|'Fragile'|'Hidden'|'Unique'|'Barred'|'Cheap'|'Costly'|'Potent'|'Attach'|'Anchor'|... }
 | { kind:'onReveal'|'onDeparture'|'onSecure'|'onConclusion'|'onOverrun'|'onHire'|'onEnhance' };
```
Compulsory triggers resolve immediately when their event occurs (RC1.0 appendix): a Drive adds Strain, may break immediately (retreat + cancel ongoing effects), then the action continues. An effect program's operations may themselves generate triggers; the engine resolves the compulsory chain before the next instruction and does not grant extra intervention/Reply.

## 4. Costs

| Cost | Semantics |
|---|---|
| `response` | World response; only one intervention per attempt; 3 per Night |
| `supplies(n)` | Supplies, modified by Cheap/Costly at the application point |
| `vis(n)` | Troupe Vis |
| `effort(fromCreature)` | available effort |
| `fatigue(self)` | take new Fatigue |
| `strain(n)` | add Strain (may break) |
| `discard(card)` / `consumeEthereal` | discard/consume source after use |
| `dayAction` / `beat` | consume the phase currency |
| `prepayment` | Plan already paid when placed; invoking costs no Supplies |
These map 1:1 to RC1.0 price rules; the canonical price table is in `rules/creatures-powers.md`.

## 5. Targets and choices

```ts
type TargetSpec = {
  role: 'target'|'host'|'destination'|'source'|'plan'|'creature'|'situation'|'holding';
  kinds?: PermanentKind[];
  controller?: 'self'|'opponent'|'any';
  location?: 'live'|'zone'|'reserve'|'covenant'|'hand'|'prepared';
  state?: ('faceUp'|'faceDown'|'unbroken'|'broken'|'atHoldPosition'|'live')[];
  capability?: Capability; level?: number;
};
type ChoiceSpec = { id:string; kind:'capability'|'clause'|'card'|'mode'|'number'; when:'beforePayment'|'onResolution'; options: OptionRef[] };
```
Choices are fixed at the printed moment; later panel changes do not reopen them. A clause-answer Plan reserves the external slot and freezes its capability choice.

## 6. Operations

| Operation | Meaning |
|---|---|
| `addCapability{who,capability,level,withinLimits}` / `raiseClause{capability,by,max}` / `replaceClause{from,to,level}` / `satisfyClause{id}` | requirement manipulation |
| `suppressContribution{target}` / `restrictRole{role}` / `stun{target,until:'dawn'}` / `cancelEffect{target}` | neutralisation |
| `applyRequirementModifier{modifier}` | one of the printed modifier classes |
| `gainSupplies{n,max}` / `loseSupplies{n}` / `gainVis` / `gainIntel{situation}` / `spendIntel` | resources |
| `draw{n,seat}` / `discard{card}` / `reveal{target}` / `hide` | card/info flow |
| `createPermanent{definition,location}` / `createToken` / `createHolding` / `enhanceHolding{holding}` / `hireGrog{holding}` / `relocate{target,dest}` / `removePermanent{target,reason}` | board changes |
| `moveSituation{id,delta,reason}` / `sealRoute` / `steer` / `introduceSituation` | Situation changes |
| `setStrain`/`addStrain`/`containPower`/`breakPower` | power state |
| `recordPoints{source,amount}` / `gainHolding{definition}` / `concedeClause` | scoring |
| `startAttempt` / `endAttempt{outcome}` / `enterStep{n}` / `freezeAllocation` | Challenge control (engine-reserved for core rules; card programs may only request printed sub-effects) |
| `setMarker{name,value}` / `clearMarker` | card-specific markers |
| `custom{resolverId,args}` | escape hatch; must exist in engine registry + test |

Operations that mutate scoring/creation use engine services so caps and award timing are enforced centrally (cards may **record** points, never award them; only Aftermath step 7 awards).

## 7. Durations

`instant` (default), `attempt`, `untilDawn`, `untilCycleEnd`, `permanent`, `whileAttached`, `whilePreparedAtSituation`. Duration scope is explicit; no effect persists by implication.

## 8. Example programs

### 8.1 Contribution Plan (Reply)
```json
{
  "id": "plan.the-route-we-prepared", "window": "nightChallengeReply",
  "condition": { "planInHand": true, "matchesDeclaredRoute": "atLeastOne" },
  "operations": [
    { "op": "contributeCapability", "who": "plan", "choose": "atAllocation", "capability": ["Lockwork","Stealth","Lore","Influence"], "level": 2, "slot": "external" },
    { "op": "recordCastIfSpell" }
  ]
}
```
### 8.2 Intervention modifier (power)
```json
{ "id":"power.the-watching-bell.intervention", "window":"nightChallengeIntervention",
  "costs":[{"kind":"response"},{"kind":"supplies","n":2,"orOverdrive":{"supplies":1,"strain":1}}],
  "operations":[{"op":"addCapability","who":"attempt","capability":"Magic","level":1,"withinLimits":true}] }
```
### 8.3 Day-only Plan
```json
{ "id":"plan.windfall", "window":"dayAction", "costs":[{"kind":"dayAction"}],
  "operations":[{"op":"gainSupplies","n":3,"max":12}] }
```
### 8.4 Named create-or-enhance
```json
{ "id":"plan.greybanks-gatehouse", "window":"dayAction", "choices":[{"id":"mode","kind":"mode","when":"beforePayment","options":["create","enhance"]}],
  "operations":[{"op":"createHolding","definition":"greybanks-gatehouse","location":"covenant","ifControlledNoneWithName":true},
                 {"op":"enhanceHolding","definition":"greybanks-gatehouse","capability":"Force","raise":1,"max":3,"alternative":["Stealth",1],"ifMode":"enhance"}] }
```
### 8.5 Situation panel effect (Arcane / Open exchange / Costly)
```json
{ "id":"situation.the-working-at-the-unfinished-tower.panel.arcane", "window":"passive", "trigger":{"kind":"panel","situationPosition":2},
  "operations":[{"op":"grantKeyword","keyword":"Arcane"}], "duration":"whileAtPosition" }
```
### 8.6 Escalation arrival
```json
{ "id":"situation.wool-price-falls.arrival.1", "window":"onArrival", "trigger":{"kind":"panel","situationPosition":1},
  "operations":[{"op":"createPermanent","definition":"the-counting-house","as":"temporaryHolding","location":"zone"}] }
```

## 9. Compilation and validation

1. `data/cards.json` carries `effects: EffectProgram[]` for every card/profile plus `customResolvers: string[]`.
2. A build-time compiler validates: known window/operation/cost/trigger IDs, target refs exist, choice cardinalities, and that any `customResolver` is registered.
3. `card-catalogue.md` lists each card → program IDs → any custom code → test vector.
4. Runtime asserts: effect targets legal at declaration and resolution; no hidden-state read outside the resolver's seat context; operations append events only through the event factory.
5. `SPEC-GAP` rule: if a card cannot be expressed, do **not** silently approximate — log the gap, add a custom resolver with an explicit test, and report to the Lead.

## 10. Open DSL decisions

| ID | Decision | Default |
|---|---|---|
| `DEC-DSL-01` | Effect IDs namespaced by family | `family.card-slug` |
| `DEC-DSL-02` | Requirement modifier representation | ordered modifier list with source/eligibility snapshot |
| `DEC-DSL-03` | Choice freezing | choice recorded in attempt state at printed moment |
| `DEC-DSL-04` | Custom resolver count budget | aim <10 cards; each has engine test + catalogue entry |
| `DEC-DSL-05` | Card data versioning | effect programs carry `dataVersion` |
