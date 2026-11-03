# Engine review — `packages/engine` correctness, determinism, projection & rules fidelity

**Reviewer:** engine-reviewer (task-1) · **Date:** 2026-11-03 · **Baseline commit:** `ff1af17`
**Mode:** read-only. Only this file written. Scratch probes ran from `/tmp/engine-review/*.ts` via
`cd /home/john/amrunner && npx tsx /tmp/engine-review/probeN.ts` (no repo files touched; no source edits).

## 1. Baseline & method

Baseline (verified by Lead, re-used here): `npm run typecheck` clean; `npm run validate:data` 20/20;
`npm test` **275/275** green (engine unit 118, vector registry 154, data/server remainder).

Additional execution in this review (all against the real engine + `CardDatabase.load()`):

| Probe | What it exercised | Result |
|---|---|---|
| determinism/purity walk | started → 2 Day actions → 2 passes → Dusk discard → Decline → Aftermath → Dawn cycle 2; **every input state deep-frozen** before each `reduce` | 56 events, seq strictly monotonic/unambiguous, two runs produce identical `replayHash`; no frozen-object mutation throw → handlers do not mutate their input |
| recovery contract | hand-built `dawn:recovery` state (same shape `cycle.test.ts:240-262` builds) | instanceId rejected / cardId accepted (ENG-04) |
| projection scan | `project()` of recovery-secret state, hidden specialist intervention state | two hidden-info leaks (ENG-03, cross-ref L-02/L-03) |
| window matrix | hand-built Night attempt states + real `DeclareIntervention`/`InvokeReply` | printed source/stage windows not enforced (ENG-01/ENG-02) |
| Reconnoitre matrix | Day + Night reveal paths, with/without `itemId`, prepared-Plan target | 3 defects (ENG-06/ENG-07) |
| night-action reply | prepared Plan placed at a different Situation | accepted (ENG-05) |
| recovery uniqueness | reserve power with a same-name power already in play | accepted (ENG-08) |
| INTEL window | Night step 1b `SpendIntel` at a non-active Situation | accepted (ENG-09) |

Scope covered: all 12 files in `packages/engine/src` read in full (3,916 LOC); `packages/engine/test/**`
(8 files + 1,700-line vector registry skimmed by category); spec cross-checks in `systems/rules/core-loop.md`,
`creatures-powers.md`, `situations.md`, `aftermath-scoring.md`, `manual.md` (ch.1–10), `decisions.md`,
`systems/AUDIT-2026-11-03.md`, `AUDIT-FIX-LOG.md`, `BUILD-LOG.md`.

**Cross-review dedupe (not re-reported as new here):** Lead `review/lead.md` already has L-02 (Dusk secret
discards leak through `project`), L-03 (hidden creature activation never revealed — my probes independently
confirmed the specialist variant and the state-vs-event disagreement), L-04 (hidden power deploy missing),
L-07 (`reduce` throws on malformed commands), L-11 (deny-list event redaction), L-12 (RNG streams differ from
`decisions.md`), L-13 (`replay()` actor-less helper). Those are real; I found no evidence that they were fixed.

---

## 2. Findings

### P0 — exploitable / crash / wrong game outcome / data corruption

**None new.** No reducer purity/aliasing bug, no nondeterminism, no RNG misuse, no unbounded loop, no
state-corrupting crash path *inside* the engine was found (see §4). Highest engine-only severity is P1 below.

---

### P1 — high

#### ENG-01 [BUG/DEVIATION] Printed **source** windows are never validated (Round 8 fix is incomplete)
- **Where:** `packages/engine/src/challenge.ts:404-482` (power/specialist/worldGrog/complicate branches);
  `windowProblem()` exists (`challenge.ts:29-44`) and is called **only** for prepared Plans (`:455`) and hand
  Plans (`:466`). `creatures-powers.md:136` (step 2 validation) and CRE-059 require the source's printed
  window to be checked.
- **Evidence/repro:** seed `vector-seed-01`, Night attempt at **Approach**, *The Lantern-Bearer at Noon*
  (printed window “local **Securing** stage Challenge, once per Night”) face up at the active Situation →
  `DeclareIntervention{sourceKind:'specialist'}` returns `ok:true`, response + 1 Supply spent, `Magic 1`
  clause applied at Approach. Same for *Sadistic Fey* (Approach/Securing only) used at Undertaking and
  *The Keeper of Unmarked Paths* (Approach only) used later. `AUDIT-FIX-LOG.md` Round 8 claims
  “Plan/source window text is checked”; only Plans are.
- **Impact:** the World can fire stage-restricted interventions at the wrong stage; changes which
  Challenges are defensible and which clauses/drives appear. Direct RC1.0 rules violation (`manual.md:517`,
  printed windows) in the most-used interactive window.
- **Fix:** call the same window validator for every source kind (power/specialist/worldGrog), and replace the
  free-text matcher with structured rule data (see ENG-02 + roadmap I1). Add per-card window vectors.

#### ENG-02 [BUG] Plan stage-window matcher misses the “an X stage Challenge” phrasing
- **Where:** `packages/engine/src/challenge.ts:36-37` —
  `text.match(/(?:at|while the endeavour is at)\s+(approach|undertaking|securing)/)`.
- **Evidence/repro:** *Measure Twice, Descend Once* (window “Reply to **an Approach** stage Challenge or Work
  an anchor”) prepared at the active Situation; attempt at **Securing**, step 3 →
  `InvokeReply{planId}` returns `ok:true`. The regex needs “at ”/“while … at ”, so “an Approach stage
  Challenge” never matches; only plans worded “… while the endeavour is **at Securing**” are enforced
  (e.g. *Hold the Result Together*). Same hole on the intervention-Plan side.
- **Impact:** stage-restricted Reply Plans can be used outside their printed stage — illegal boosts/cancels
  and wrong outcomes (exactly the class the audit's R6 item targeted).
- **Fix:** structured window metadata per card (`{windowKind, stages:[...]}`), generated from data, and a
  legality predicate shared with `legalCommands`. Until then, also match `(?:an?|the)\s+(approach|…)` and
  `(?:stage|challenge).*?(approach|…)` patterns; add a test per reply/intervention Plan.

#### ENG-03 [BUG, hidden info] Secret recovery Plan destinations are exposed by `project()`
- **Where:** `packages/engine/src/project.ts:46-53` — for a non-viewer it replaces only `planId` with
  `'hidden'` and keeps `situationId`; `AFT-250` (`aftermath-scoring.md:278-279`) grades destinations
  `PRIV:<seat>` until the simultaneous reveal (`RecoveryDestinationSubmitted` is correctly `server`).
- **Evidence/repro:** state `pending.recovery={placed:true, plans:{troupe:[{planId, situationId:'s1'}], world:null}}`
  → `project(state,'world').pending.recovery.plans.troupe` = `[{planId:'hidden', situationId:'s1'}]`.
- **Impact:** the opponent (and any spectator) learns the hidden destination before their own submission, i.e.
  the one piece of secret information Recovery has. Same class as Lead L-02; distinct field/location.
- **Fix:** redact to `{planId:'hidden', situationId:null}` for non-owners while `!revealed`; add a projection
  test for the recovery window (currently none asserts `situationId`).

#### ENG-04 [BUG, command contract] `RecoveryPlanDestinations` rejects the IDs that `legalCommands` advertises
- **Where:** `packages/engine/src/phases.ts:789-791` validates `unbound.some(p => p.cardId === a.planId)`;
  `packages/engine/src/reduce.ts:176` advertises `planId: p.instanceId ?? p.cardId`. Every Plan prepared since
  the per-copy fix has an `instanceId`, so a legal-command-driven client is always rejected.
- **Evidence/repro:** unbound plan `{instanceId:'plan-999', cardId:'a-rest-before-dawn'}`; legal input
  `plans:["plan-999"]`; `RecoveryPlanDestinations{assignments:[{planId:'plan-999'}]}` →
  `ILLEGAL_TARGET "Not one of your unbound Plans."`; sending the non-unique `cardId` is accepted.
- **Impact:** recovery R2 is unusable through the advertised contract; with duplicate copies of a Plan the
  cardId path silently targets the first copy (per-copy identity regression at the exact point Round 2 was
  meant to fix). The web client only ever sends `assignments:[]` (`apps/web/src/Game.tsx:401`), which is why
  no test catches it.
- **Fix:** validate with `findPreparedPlan(actorPlayer, a.planId)` (instance-id first) and expose instance ids
  only; add a recovery test that submits a real instance id.

#### ENG-05 [DEVIATION] Night-action Reply (Reconnoitre/Regroup) ignores where the prepared Plan sits
- **Where:** `packages/engine/src/challenge.ts:1181-1211` (`handleNightActionReply`): resolves
  `findPreparedPlan(troupe, planId)` from **any** Situation, checks only that the window text mentions
  regroup/reconnoitre (`:1202`). Compare the attempt path, which correctly requires
  `mode==='placed' && situationId===attempt.situationId` (`:686`).
- **Evidence/repro:** *Names Written Before Nightfall* prepared at `s2`; Night target `s1`;
  `pending.nightAction={kind:'reconnoitre',mode:'intel'}`; `InvokeReply{planId}` → `ok:true`
  (`PlanInvoked, ReplyInvoked, EffortSpent, ReconnoitrePerformed, IntelGained, …`).
- **Impact:** the Troupe can reply from a Plan prepared at a different Situation, bypassing the “prepared at
  the active Situation” rule (`manual.md:530-535`, `core-loop.md:298`) and the R6/Round-4 fix (which covered
  attempt Replies only). Also makes the pre-reply location of hidden Plans inferable from the reply list.
- **Fix:** apply the same placed-at-active-Situation + `windowProblem` checks as `handleInvokeReply`’s attempt
  branch; add a wrong-location vector for the night-action path.

---

### P2 — medium

#### ENG-06 [DEVIATION, missing reveal channel] Reconnoitre can never reveal a prepared Plan (Day **and** Night)
- **Where:** Day: `phases.ts:344-375` + `findPieceAt`/`findFaceDownAt` (`phases.ts:560-565`) search only
  `zone.support`/`zone.powerSlot`. Night: `challenge.ts:300-303` (declaration validation) and
  `challenge.ts:1228-1231` (resolution) likewise only search zone creatures.
- **Spec:** `core-loop.md:215` CORE-040 — “`mode=reveal` requires a face-down item there (**creature or
  placed Plan**)”; `core-loop.md:264` NIGHT-004; `manual.md:815-817` “reveal one face-down item there of your
  choice: a creature or a prepared Plan”.
- **Evidence/repro:** place only a face-down prepared Plan at the target Situation →
  Day `Reconnoitre{mode:'reveal', itemId:<planInstanceId>}` → `ILLEGAL_TARGET "No face-down item to reveal
  there."`; same with no `itemId`; same at Night. (Day Intel at the same state *does* reveal the Plan, so the
  engine has the capability elsewhere — it is the Reconnoitre path that is missing it.)
- **Impact:** the only no-Intel reveal channel cannot see the main hidden-plan mechanic; Troupe must pay
  Intel instead. Changes scouting/plan-denial play and the Reconnoitre-vs-Intel action tradeoff.
- **Fix:** extend the candidate search to both seats’ placed Plans at that Situation (`plan.mode==='placed'`,
  `situationId===sit.id`, `!knownIdentity`), set `knownIdentity=true` and emit `ItemRevealed` with the
  plan instance id (mirror `handleSpendIntel`).

#### ENG-07 [BUG, silent no-op] Night Reconnoitre reveal without `itemId` costs a beat + effort and reveals nothing
- **Where:** `challenge.ts:300-303` accepts a declaration when *any* face-down item exists and leaves
  `pending.nightAction` without `itemId` (`:307`); `challenge.ts:1228-1230` then only reveals when
  `na.itemId` is truthy.
- **Evidence/repro:** face-down specialist at the active Situation; `NightAction{kind:'Reconnoitre',
  mode:'reveal'}` (no `itemId`) → accepted; `DeclineReply` → `EffortSpent`, `BeatSpent`,
  `ReconnoitrePerformed`, **0 `ItemRevealed` events**, item still `face:'down'`, effort 2→1, beats 6→5.
- **Impact:** a legal command silently discards a beat and a creature’s effort (Night-deciding resource);
  violates the “no-op actions are illegal where a needed choice is absent” principle (`manual.md:2367`, CORE-032 / `core-loop.md:195`) and can lose the Night. Client has no reveal composer, so raw-command use hits this.
- **Fix:** either require `itemId` (reject when absent, as with Stun/suppress targeting) or auto-pick the
  first face-down item and persist it in `pending.nightAction` at declaration.

#### ENG-08 [DEVIATION] Recovery placement ignores same-name power uniqueness
- **Where:** `phases.ts:743-780` `handlePlaceReserved` — only slot/capacity checks; no
  `rulesName` uniqueness scan. `AFT-240` validation 3 (`aftermath-scoring.md:269`) and CRE-092
  (`creatures-powers.md:300`, `manual.md:1025`) forbid a second same-named power in play/reserve.
- **Evidence/repro:** reserve power `Custodian Under Water`(copy), another same-name power already in play,
  free slot elsewhere; `PlaceReservedPermanents` → **accepted**, so two same-named powers are now in play.
- **Impact:** bypasses the Unique keyword bookkeeping that the rest of the power pipeline assumes; enables
  duplicate-named powers (summoning/demobilise/`sameNameElsewhere` deploy checks then behave inconsistently)
  and is a rules violation visible to players.
- **Fix:** before placing a power, reject when any other power in play or in reserve has the same
  `rulesName` (excluding the piece itself); reuse the deploy path’s uniqueness helper; add a vector.

#### ENG-09 [DEVIATION] Night step-1b Intel window accepts a non-active Situation
- **Where:** `phases.ts:567-581` `handleSpendIntel` — the night window check (`:569-570`) never compares
  `situationId` to `state.night.targetSituationId`; the lookup is “any live Situation” (`:572`).
- **Spec:** `core-loop.md:283` NIGHT-012 — “`SpendIntel{situationId=active, itemId?}`”.
- **Evidence/repro:** attempt at step `1b` with 1 Intel at `s2` (≠ active `s1`), hidden specialist at `s2`;
  `SpendIntel{situationId:'s2'}` → `ok:true`, `s2` item flips face up.
- **Impact:** the Troupe can pre-reveal hidden pieces at Situations it has not reached yet during a Night
  (out-of-sequence information, and it skips the intended “Intel only at the active Situation” constraint).
- **Fix:** in the night branch assert `situationId === attempt.situationId` (reject otherwise); keep the
  Dusk/Day “any live Situation” windows as-is.

#### ENG-10 [DEVIATION] `movedThroughRecovery` is not modelled — “prepared here” upgrades wrongly apply
- **Where:** `finalizeRecovery` (`phases.ts:720-741`) just flips `mode='placed', situationId=dest`;
  `handleDeclareIntervention` derives `preparedHere=true` from `plan.mode==='placed' && plan.situationId===sit.id`
  (`challenge.ts:450-457, 499-506`) and then applies `upgradeIf` (e.g. *Preparations at the Ford*). `AFT-260`
  (`aftermath-scoring.md:285`) requires a `movedThroughRecovery` flag so cards rewarding preparation there do
  not apply to Plans merely moved by recovery (`manual.md:893`).
- **Impact:** Plans relocated through recovery get a +1 clause upgrade they are not entitled to; wrong
  requirement levels in a Night. No test covers recovery-then-Preparations-at-the-Ford.
- **Fix:** add `movedThroughRecovery?: boolean` to `PreparedPlan`; set on recovery placement, clear on
  reclaim/re-prepare; gate `upgradeIf` on `!movedThroughRecovery`. Add an acceptance test.

#### ENG-11 [KNOWN STILL PRESENT, contract] `legalCommands` is a static, wrong-seat wish list
- **Where:** `reduce.ts:143-179`. Specifically: all 18 `DayAction:*` kinds are listed for whichever seat is
  active (`:154`) — including Troupe-only (`Reconnoitre/Distil/Rest/Disperse`) for the World and World-only
  (`Steer/Introduce/Relocate/Contain/Demobilise/Recruit`) for the Troupe — with `enabled:true` and no
  affordability/room/target data; Aftermath decisions (cap/sacrifice/rewards/discharge lists) are never
  listed (`:168-171`); `DeclareIntervention`/`InvokeReply`/`AllocateSources` are bare strings with no legal
  (source, payment) pairs — CRE-059 requires “every legal (source,payment) pair and every required target
  choice” (`creatures-powers.md:162`); `RecoveryPlanDestinations.input` is wrong (ENG-04).
- **Impact:** the client cannot drive legality from the protocol; it re-implements rules, and the list is
  actively misleading (shows impossible actions). Known audit medium; still present and now with concrete
  examples. Underlies many client workarounds.
- **Fix:** single predicate per command in the handlers, exported and reused by `legalCommands`; emit full
  descriptors with `enabled:false, disabledReason`; add a drift test asserting “enabled ⇒ reduce accepts a
  canonical instance” across vectors.

#### ENG-12 [KNOWN STILL PRESENT, authorisation] `actorDefault` silently authorises omitted actors
- **Where:** `reduce.ts:74-82`: an omitted `actor` defaults to the command’s owner/active seat, so
  `reduce(ctx, state, cmd)` is always authorised. Audit E7 residual; fix log says server paths pass actor.
- **Impact:** any embedder/replay/test path using the public `reduce` API without an actor bypasses seat
  checks (`FinishOpeningPlacement` fixed its own seat check, but `CommitEndeavour`, `NightAction`,
  `AftermathChoice`, etc. still trust the default). Not exploitable through `apps/server` today.
- **Fix:** make `actor` required (or default to `null` and reject with `NOT_YOUR_TURN`); keep a separate
  `reduceForOwner` helper for tests. Update `replay()` per Lead L-13.

---

### P3 — minor / nit / cleanup

| ID | Location | Finding | Impact/Fix |
|---|---|---|---|
| ENG-13 | `challenge.ts:623-629` | After an intervention with a forced choice, `step='2b'` but `activeSeat` stays `'world'` while the **Troupe** owns the decision. Verified: `activeSeat=world` at step 2b. | Turn indicator/apps that gate on `activeSeat` show the wrong actor between two commands; set `activeSeat='troupe'` (as `handleForcedChoice` then does) and emit `TurnStarted`. |
| ENG-14 | `challenge.ts:586-597` | “Must change requirement” is not enforced (CRE-115; `manual.md:528,993`; `core-loop.md:289`): an add-type specialist (Bound Savant/Lantern-Bearer etc.) whose capability is already at level 3 on the route, or a `mustChangeRequirement` card on a route where the add merges to no change, is accepted as a paid no-op. | Enforce net-change check against `currentRequirements` for all sources; reject with `ILLEGAL_COMMAND`. |
| ENG-15 | `challenge.ts:676-747` | A Reply **contribution** Plan is accepted even when none of its offered capabilities matches the declared route (`manual.md:532`, `core-loop.md:298`). It then fails at allocation after being consumed. | Validate offered ∩ current requirements at invocation; reject otherwise. |
| ENG-16 | `phases.ts:235-244` | `ReclaimPlan` returns the card to the hidden hand and drops the revealed marker; `core-loop.md:204` CORE-036 says a revealed Plan “remains face up beside hand and counts as in hand” (identity stays public). | Add `knownIdentity`/revealed state to hand entries (or a `revealedCards` set) and keep `PlanReclaimed` payload identity-safe while preserving knowledge. |
| ENG-17 | `phases.ts:218-234` | `PlayDayPlan` event order differs from CORE-037 (`DayPlanPlayed → card-effect events → CardDiscarded`); implementation emits effect events first, then `DayActionTaken`, `DayPlanPlayed`, and pushes to discard before both. | Consumers diffing event streams for logs/replays see out-of-order causes; reorder to spec. |
| ENG-18 | `challenge.ts:1047-1066`, `phases.ts` events | Anchor break/resolution bypasses `breakPower`: no `StrainChanged`, no retreat-cancellation path; `CreatureRemoved`/`TokenCeased`/`GrogDispersed` names drift. Event-payload contract drifts broadly: `InterventionInvoked{sourceKind,price,definitionId,choices}` vs spec `{sourceType,payment,planId,namedTargets,pending}`; `PowerContained{powerId,…}` vs spec `{permanentId,…}`; `InterventionApplied` dumps the whole state object (incl. hidden `sourceId`/`definitionId`); `PlanDestinationsRevealed` has `{}` instead of assignments. | No event-schema validation test exists, so drift is invisible (`protocol §3`); add a per-event schema check against the spec tables, then align payloads. |
| ENG-19 | multiple | Dead code / dup logic: `rngCursor` never used (`types.ts:251`); `phases.ts:2` imports `makeRng, shuffle` unused; `compulsory.ts:64-85` `while (guard++ < 8)` can only run once (all paths `return`), dead guard; `challenge.ts:1136` `finishOrContinue` `_attempt` unused; `challenge.ts:42` no-op condition; `challenge.ts:776-780` `loseAll` branch identical to non-loseAll; cap application duplicated inline (`phases.ts:1027-1058`) vs helper (`:1203-1220`); requirement building triplicated (`challenge.ts:105-145`, `:633-642`, `:119-145`). | Maintenance risk + ~150 LOC removable; consolidate (roadmap I2/I3/I8). |
| ENG-20 | `reduce.ts:84-141` | `Ping` returns an event with `seq = state.log.seq` while neither appending nor incrementing; a caller that persists returned events creates a duplicate seq (audit S6 fixed only at transport). `reduce` also has no `StartGame` equivalent for resumed tables. | Engine-level contract wart; document/Ping-removal or return `events:[]`. |

---

## 3. Improvement roadmap (concrete refactors, expected payoff)

| ID | Enhancement | Impact | Effort | Files touched |
|---|---|---|---|---|
| I1 | **Structured window/cost rule data.** Add to `cards.json` behaviour: `window:{kind, stages?, requiresCapability?, anchor?, oncePerNight?}` generated/validated from the printed text; a single `windowProblem()` predicate over that data used by *all* source kinds and both Reply paths. | Kills ENG-01/ENG-02 class (two P1 rules bugs) and prevents new phrasings from regressing; enables `legalCommands` descriptors. | M (1–2 d) + data regen | `systems/data/*.json`, `packages/data`, `challenge.ts`, `card-coverage.test.ts` |
| I2 | **Single legality predicate per command + handler table.** Replace `reduce.ts` switch + `legalCommands` prose with a `COMMANDS` registry: `{shape, can(state,ctx,actor) → {ok,rule}|{error}, apply(), events()}`; `handlers` switch becomes map lookup with exhaustive `never` check; `legalCommands` derives descriptors from the same `can`. | Fixes ENG-11 by construction; removes ~300 LOC duplication; typed command coverage; rejection `rule` ids become reliable (`CommandError.rule` almost never populated today). | L (3–4 d) | `reduce.ts`, `phases.ts`, `challenge.ts`, `types.ts`, tests |
| I3 | **Split the two 1.3k-line files by domain.** `phases/day.ts` (action table, ~400 LOC switch → registry), `phases/dawn.ts`, `phases/dusk.ts`, `phases/aftermath.ts` (declarative step enum 1→8 replacing magic ints `30/31/51/61`), `challenge/attempt.ts`, `challenge/intervention.ts`, `challenge/reply.ts`, `challenge/allocation.ts`, `challenge/nightActions.ts`. | `phases.ts` 1,386 + `challenge.ts` 1,260 LOC are unauditable as units (this review found 10 defects by reading them once); modules mirror the spec sections and the rulebook's own chapters. | L (3–5 d) | engine src tree, imports only elsewhere |
| I4 | **One effect interpreter.** Merge `effects.ts` (Day), `challenge.ts:170-256` (Night) and the prose regex fallbacks into a typed primitive interpreter with generated per-card tests; delete dual parsing. | Removes regex-driven behaviour, makes card coverage per-primitive provable, cuts duplicated semantics (`hasSupported`, `applyEffect`). Testability: table-driven card vectors. | L (3–5 d) | `effects.ts`, `panelEffects.ts`, `challenge.ts`, `card-coverage.test.ts`, data |
| I5 | **Instance-id model end-to-end.** `cards.ts` records get `{instanceId, definitionId}` through deck/hand/discard/equipment/prepared/recovery/events; kill all `cardId`-as-identity lookups (`findPreparedPlan` fallback, `RecoveryPlanDestinations`, discard piles). | Closes ENG-04 + the residual E1 class (duplicate copies), and lets projection/event payloads be exact. | M–L (2–4 d) | `cards.ts`, `types.ts`, `phases.ts`, `challenge.ts`, server payloads, client |
| I6 | **Projection hardening.** Per-event-type allowlist schema + generic `*Id` redaction; selectively redact `pending.attempt`, `pending.recovery.plans[].situationId`, `pending.dusk.discarded[other]`; add an **automated hidden-info invariant test**: play every vector, project for both seats + observer, assert no other-seat hand/deck/unknown plan id/identity/seed/recovery destination appears in JSON. | Catches ENG-03, L-02, L-03/L-11 class with one test; makes redaction additive-safe. | M (1–2 d) | `project.ts`, new `projection.test.ts` |
| I7 | **Determinism & invariant tooling.** Random legal-walk generator (driven by `legalCommands` + canonical descriptors) that replays twice and asserts equal `replayHash`; invariants each step: seq monotonic/unique, `log.seq === events.length+1`, card conservation (deck+hand+discard+prepared+invoked constant), token ids unique, supplies ∈[0,12], 4 actions, ≤4 support, slots consistent. Plus per-domain RNG streams per `decisions.md` (L-12). | Catches the class of bug the green suite missed (silent no-ops, illegal commands, recovery/seq drift) and makes refactors I2/I3 safe. | M (1–2 d) | new testkit file, `rng.ts`, `setup.ts`, `reduce.ts`, CI |
| I8 | **Aftermath as declarative state machine.** Enum steps + explicit transitions; one `applyCap` used by both decision and auto path; typed `AftermathDecision` handlers registered in a map (currently `phases.ts:1027-1058` duplicates `:1203-1220`). | Removes magic phase ints and duplicated scoring logic where data corruption is highest-cost; testability of AFT vectors improves. | S–M (1–2 d) | `phases.ts` (→ `aftermath.ts`) |
| I9 | **Event-schema validation test.** Load `protocol.md`/spec event tables into a test fixture list `{eventType, requiredFields, visibility}` and assert every emitted event across vectors matches; assert all `payload` ids referencing face-down pieces are redacted. | Catches ENG-18 drift and visibility regressions; makes protocol the source of truth. | S (0.5–1 d) | new test file, `types.ts` |
| I10 | **Projection cost.** `project()` `structuredClone`s the entire state incl. the growing `log.events` for every viewer on every command (`project.ts:43`); at 10 cycles this is O(log²) copying. Project state once + incremental per-seat redaction, or cache the public log slice. | Server latency/GC under long games (500-byte events × thousands × 3 viewers). | S–M | `project.ts`, `apps/server` |

**Missing test categories** (few/no tests today, each would have caught a finding here): hidden-info matrix for
projection (ENG-03/L-02); printed-window legality per source/stage (ENG-01/02); recovery per-copy ids and
uniqueness (ENG-04/08); night-action Reply location (ENG-05); Reconnoitre reveal matrix incl. Plans and
default targeting (ENG-06/07); night Intel window location (ENG-09); recovery→“prepared here” interaction
(ENG-10); `legalCommands` vs `reduce` drift (ENG-11); reducer purity fuzz with deep-freeze; malformed-command
fuzz (L-07); event-schema conformance (ENG-18).

---

## 4. Verified sound (checked, no finding)

- **Reducer purity & error atomicity.** Read every entry point: all mutating handlers begin with
  `structuredClone` (`phases.ts:156,178,571,...`, `challenge.ts:275,364,387,...`, `reduce.ts:34`);
  validation that fails before cloning returns the input state untouched, and failures after mutating the
  clone return the original `state` (e.g. `handleDayAction` after partially applying `executeDayPlan`,
  `phases.ts:227-228`). Executed a 6-command walk with every input deep-frozen: no mutation attempts, all
  commands succeeded. No shared object references observed across successive states.
- **Determinism / replay.** Two identical runs of the same command sequence produced identical
  `replayHash`; `replayHash` uses a key-sorted stable stringify (`project.ts:91-99`). No `Date`, `Math.random`,
  `crypto` randomness or I/O in engine src; RNG is seeded only from `state.meta.seed`
  (`setup.ts:119`, `reduce.ts:36`) and single-use per call. RNG algorithm-stream divergence from
  `decisions.md` is Lead L-12, not a determinism bug today (verified same-seed identical hashes).
- **Event sequencing.** `emit()` = `state.log.seq + events.length`, `commitEvents` appends exactly once;
  56-event walk had strictly monotonic unique seqs; `Ping` is the only duplicate-seq path (ENG-20, transport
  strips it). Creation `EventFactory` seq and post-setup `log.seq` align.
- **Authorisation (through server paths).** Phase/seat/turn guards exist on every interactive command
  (`requireDayTurn`, `NOT_YOUR_TURN` checks in all window handlers, setup World-only). The only holes are the
  API-level `actorDefault` (ENG-12) and the earlier-fixed `FinishOpeningPlacement`.
- **Loops bounded.** `runCompulsoryChain` guard 8 (and effectively one-shot), `advanceAftermath` guard 12,
  `resolveDawn`-style refill loop terminates on live≥5/queue empty, maximal-subset search is O(2^n) with
  n ≤ ~5 candidates. No unbounded loop found.
- **Projection basics.** `project()` strips `meta.seed`, `aside`, both decks/hand contents (counts kept),
  unknown prepared-Plan identity, unknown face-down permanent identity in zones/reserve/creatures, and
  filters `server`-only events; `GameStarted` seed scrubbing test exists (`hardening.test.ts:35-47`). Known
  leaks are listed elsewhere (ENG-03, L-02, L-03/L-11).
- **Rules points checked and correct:** Dawn drift/reset/income/refill pipeline (CORE-026/028/022) incl. first
  Dawn 8 Supplies/6 cards/effort 2/four actions and World-first odd-cycle order (manual:183/373/392);
  End check score ≥10 or 10th-cycle Aftermath, higher score wins, tie = draw (manual:210/2549);
  Dusk discard hidden-until-both-submitted then simultaneous reveal (CORE-060); overrun = all committed
  Fatigue + carried grogs destroyed + uncapped 1 World point; Withdraw records no point (manual:511/846);
  Secured award +1/seal, World-conclusion award −1 if Hold paid, Situation-income cap 4 with maximal whole
  awards; Secured destroys World holdings and discards Situation/assigned-creature attachments while party
  attachments follow home; step-4 Holds at/past Hold position and Funding once per Situation; Day action
  costs/reclaim/prepare/deploy/seal/steer/introduce/relocate/contain/demobilise (CORE-033–050) match the spec
  table except where noted above; Contain may legally unbreak a broken power (CRE-073) — not a bug; Stun
  cannot target the leader; `WorkAnchor` requires face-up local target and rejects broken powers; grog raise
  cap 3 and pair validation are enforced; Ethereal consumption/attempt-close cleanup and the break-cancels-
  intervention restoration path work as specified (Example 4 behaviour); recovery reserve placement is public
  and batch/atomic; Plan invocation reveal-on-use is correct for the attempt path (prepared World Plans are
  removed and `PlanInvoked` publishes identity).
- **Data/spec alignment spot checks:** `finalPosition ∈ {III,IV,V}` and `holdPosition ∈ {II,III,IV,null}`;
  Funding effect exists only on *The Bailiff Calls the Households* and its hard-coded II/III position window
  matches the printed text; panel effects (`Provisioning`, `News at the tables`, Arcane cheap/costly,
  Reorganisation) are global-replace semantics and the engine applies them as replace/once.
