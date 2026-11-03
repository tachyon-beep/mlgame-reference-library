# Engine review — RC1.0 at HEAD `11d0d61` (independent re-audit)

**Reviewer:** engine-reviewer (task-1) · **Date:** 2026-11-04 · **Baseline:** `main @ 11d0d61` (13 commits after the previous audit's `ff1af17`)
**Mode:** read-only. Only `review2/engine.md` and `review2/repros/engine-*.ts` written; no source/spec/test changes, no commits.
**Prior audit:** `CODE-REVIEW.md`, `review/engine.md`, `review/lead.md` (ENG-01…20, L-02/03/04/07/11/12/13). This report re-verifies each engine finding at HEAD, then reports new issues, then (most importantly) ranked engineering improvements.

**Repros:** `review2/repros/engine-prior-status.ts` (prior status) · `engine-new-findings.ts` (E2-01…E2-07) · `engine-sweep.ts` (property sweep) · `engine-perf.ts` (measurements) · `engine-drives.ts` (Drive vocabulary). Run with `npx tsx review2/repros/<file>.ts`.

---

## 1. Verdict

**The engine is substantially fixed and the previous P1/P0 engine findings are closed — but it is not fully rules-faithful yet.** The prior audit's 20 engine items plus the relevant Lead findings are all FIXED except two PARTIALs (`ENG-18` event-payload drift, `ENG-19` dead code) and one deliberate documentation resolution (`L-12`). The rewritten `windows.ts`, `legal.ts`, `validate.ts`, projection hardening and testkit are real, not cosmetic: 272 targeted engine tests pass, a 501-command four-seed bot sweep finds no rules-projection or `legalCommands`-truthfulness violations, and the old leak repros are clean.

**New findings are P2/P3 only (no new P0/P1).** Seven are rules/state defects: allocation accepts non-matching contributions (and fires Drives from them), summoning and token-copy replacement break attachments, World hand-Plans underprice global Cheap, `phase.beatsLeft` goes stale after Night actions, live-vs-JSON `replayHash` differs, and an ended game retains `pending.aftermath`/`night`. These are narrow, fixable, and mostly share one root cause: attachment/host identity and price/window rules are hand-coded rather than modelled once.

**Bottom line:** RC1.0 engine play is credible; fix E2-01/02/03/04 (a day) and add the invariant/effect-model foundations below to stop this class recurring.

---

## 2. Prior-finding status at HEAD

Evidence: `npx tsx review2/repros/engine-prior-status.ts` output plus the listed tests (all green, §8).

| ID | Prior claim | Status | HEAD evidence |
|---|---|---|---|
| ENG-01 | Printed source windows never validated | **FIXED** | `windowProblem()` now called for power/specialist/preparedPlan/handPlan (`challenge.ts:480,501,537,550`); repro: Lantern-Bearer (Securing-only) at Approach → `ILLEGAL_COMMAND "That window is only open at securing."`; `windows.test.ts` legal+illegal row per card |
| ENG-02 | Stage matcher misses "an Approach stage Challenge" | **FIXED** | `windows.ts:92` regex handles it; Measure Twice at Securing → `ILLEGAL_COMMAND "…only open at approach."`; `windows.test.ts:309` |
| ENG-03 | Recovery destinations leak | **FIXED** | `project.ts:46-53`; repro: world sees `[]` for troupe plans pre-reveal; `hidden-info.test.ts` "Recovery destinations stay secret" |
| ENG-04 | Recovery rejects advertised instanceIds | **FIXED** | `phases.ts:783-789`; repro: `legalCommands.input.plans=["plan-999"]`, submitting instance id accepted |
| ENG-05 | Night-action Reply ignores Plan location | **FIXED** | `challenge.ts:1327-1328`; repro: Plan at another Situation → `ILLEGAL_TARGET "…not at the active Situation."` |
| ENG-06 | Reconnoitre cannot reveal prepared Plans | **FIXED** | `phases.ts:585-601`, `challenge.ts:300-322`; `c3-rules.test.ts` C3-4 (Day+Night) |
| ENG-07 | Night reveal without `itemId` silent no-op | **FIXED** | item fixed at declaration (`challenge.ts:320-322`); repro: `itemId` recorded, `ItemRevealed` after resolve; DEC-ENGINE-14 |
| ENG-08 | Recovery ignores same-name power uniqueness | **FIXED** | `phases.ts:830`; `f-eng.test.ts:176` (recovery + Relocate) |
| ENG-09 | Night 1b Intel accepts non-active Situation | **FIXED** | `phases.ts:630`; repro/test `f-eng.test.ts:146` |
| ENG-10 | `movedThroughRecovery` not modelled | **FIXED** | `preparedAt` cleared on recovery/transfer (`phases.ts:800`, `effects.ts:217`); DEC-ENGINE-09; `c2-rules.test.ts` C2-12 |
| ENG-11 | `legalCommands` static wrong-seat wish list | **FIXED** | new `legal.ts` probes `reduce`; `legal-commands.test.ts` property test; my 501-command sweep: 0 "accepted but not listed"/"enabled but rejected" violations |
| ENG-12 | `actorDefault` authorises omitted actors | **FIXED (decision)** | seat-ambiguous commands refuse without actor (`reduce.ts:91,102`); DEC-ENGINE-20; `f-eng.test.ts:402` |
| ENG-13 | Forced choice leaves `activeSeat=world` | **FIXED** | `challenge.ts:750`; `f-eng.test.ts:215` |
| ENG-14 | "Must change requirement" unenforced | **FIXED** | cumulative simulation `challenge.ts:607-632`; `c2-rules.test.ts:73` |
| ENG-15 | Reply contributions not route-matched | **FIXED** | `challenge.ts:872`; `windows.test.ts:190` |
| ENG-16 | `ReclaimPlan` loses revealed status | **FIXED** | `revealedHand` model (`types.ts:63-68`, `phases.ts:262`); `f-eng.test.ts:249-360` |
| ENG-17 | `PlayDayPlan` event order wrong | **FIXED** | `phases.ts:246-252`; `f-eng.test.ts:377` |
| ENG-18 | Event payload/schema drift | **PARTIAL** | drift persists: `PlanDestinationsRevealed {}` (`phases.ts:811`), per-seat `PointsAwarded` (`:1433`), `GameEnded {winner,…}` vs SCORE-060 result (`:1442`), `AftermathStarted {declined}` (`:1027`), `SituationIncomeCapped` offered/selected as numbers not point ids (`:1308`); still no event-schema conformance test |
| ENG-19 | Dead code | **PARTIAL** | `npx tsc -p tsconfig.json --noEmit --noUnusedLocals`: `rngCursor` (`types.ts:265`), `maxSubsetSum`/`findCreature`/`STAGES`/`Ev` and two all-unused imports in `phases.ts`, unused imports in `challenge.ts`/`effects.ts` |
| ENG-20 | `Ping` returns duplicate-seq event | **FIXED** | `reduce.ts:100` returns `events: []`; repro confirms |
| L-02 | Dusk discards leak | **FIXED** | `project.ts:54-62`; old `review/repros/dusk-leak.ts` at HEAD: opponent sees `["hidden","hidden","hidden"]` |
| L-03 | Hidden creature activation not revealed | **FIXED** | `revealBeforeActivation` (`challenge.ts:38-43`); repro: events `PowerRevealed → SuppliesSpent → ResponseSpent → InterventionInvoked`; `hidden-info.test.ts` C1-2 |
| L-04 | Hidden power deploy missing | **FIXED** | `DeployCard.faceDown` (`types.ts:274`, `phases.ts:286`); repro: slot `face=down`, troupe projection `"hidden"`; `c3-rules.test.ts` C3-5 |
| L-07 | `reduce` throws on malformed commands | **FIXED** | `validate.ts`; old fuzz now 0 throws of 54; `f-eng.test.ts` randomized fuzz |
| L-11 | Event redaction deny-list, un-fuzzed | **PARTIAL** | deny-list still at `project.ts:21` (`sourceId` etc. not generic); but play-driven non-interference test added (`hidden-info.test.ts` Part 2, 7 seeds) — it found no leak |
| L-12 | RNG algorithm/streams differ from decisions | **FIXED (documented)** | DEC-STACK-10 (`decisions.md:67`) records as-built sfc32/2 streams; determinism verified; core-loop refs updated |
| L-13 | `replay()` cannot replay actor-specific commands | **FIXED** | `index.ts:16-36` accepts `{command, actor}`; `f-eng.test.ts:419` |

---

## 3. New findings

| ID | Sev | Finding | Location | Evidence |
|---|---|---|---|---|
| E2-01 | P2 | `AllocateSources` accepts assistant/external/leader contributions whose capability matches **no** current clause; a non-matching leader contribution still triggers the "committed X contribution" Drive | `challenge.ts:965-1052` (leader `:976`, assistant `:990-1004`, tool `:1017-1045`) | repro: Lore-only route; `AllocateSources{leaderCapability:'force'}` accepted, Custodian Strain 0→1 via `DriveFired committedForce`; assistant Force on Lore-only route accepted and pays effort |
| E2-02 | P2 | Unique-power **summoning** moves the power but leaves its attached permanents behind in the old Situation (manual: "keeping … attached permanents") | `phases.ts:903-923` (summon branch; `moveHostAttachments` not called, `cards.ts:67`) | repro: arrival summons The Reed-Crowned Guest; `PowerSummoned` ok, but `att-1` stays in old `situation.attached`, target Situation `attached=[]`, host `attachmentsHeld=null` |
| E2-03 | P2 | Deploying a power card onto its **own token copy** creates a new instance id but does not re-link attachments, so they stop applying (Paid in Advance/Trick Cane) and are orphaned | `phases.ts:286-291` (new `pw-N`; `ref.attached` copies ids; `sit.attached[].hostId` kept) | repro: attach Paid in Advance to `pw-copy`, deploy The Watching Bell card → new power `pw-8`, attachment `hostId=pw-copy`, attach list `["att-7"]` on host but no match → attachment dead |
| E2-04 | P2 | World **hand-Plan** Supply price ignores global Cheap/Costly panel modifiers (Ch.12 "largest applicable Cheap and largest applicable Costly once each") | `challenge.ts:552` (`cost + 1` only) vs correct paths `challenge.ts:824`, `phases.ts:224,242` | repro: tower at III (Plans Cheap 1), printed cost 2 → engine charges 3; rules 2+1−1 = 2 |
| E2-05 | P2 | `phase.beatsLeft` is not updated when a Night Reconnoitre/Regroup spends a beat → public state says one more beat than `night.beatsRemaining` | decrements `challenge.ts:300,324,345,373`; `phase.beatsLeft` only set at commit `phases.ts:1011`, challenge `challenge.ts:281`, attempt close `:1282`; never in `resolveNightAction`/`finishOrContinue` (`challenge.ts:1370-1418,1290-1294`) | repro: after Regroup declared/resolved `phase.beatsLeft=6`, `night.beatsRemaining=5`; client projection carries `beatsLeft:6` |
| E2-06 | P2 | `replayHash(state)` ≠ `replayHash(JSON round-trip(state))` because handlers leave `undefined`-valued keys that JSON drops; `replay().hash` returns the live-state hash while DEC-STACK-11 compares round-tripped hashes | `project.ts:100-108` `stable()`; `reduce.ts:49`/`phases.ts:722,749,777`; `index.ts:36`; server compensates `apps/server/src/index.ts:177,240` | repro F2: `ded85c5a…` vs `91e079d3…`; undefined keys `["setup"]` (later `dawn`, `dusk`, `night`); sweep: 489/501 states mismatch |
| E2-07 | P3 | Game ending at Aftermath step 7 leaves `pending.aftermath` (step 7) and `state.night` in the ended state; AFT-006.9/SCORE "stop immediately" expects the aftermath records cleared/archived | `phases.ts:1437-1443` (ended return before step 8 cleanup) | repro: ended state `aftermath:{step:7,…}`, `night` non-null; `project(observer)` shows the step-7 ledger |
| E2-08 | P3 | Night-action Reply *Names Written Before Nightfall* accepts invocation **without** naming a Plan and auto-picks the first hidden Plan at resolution; card says "Name one such Plan when invoking" | `challenge.ts:1352-1358` validates only when `targetId` supplied; fallback `:1401-1404` | code + manual.md:1495; `windows.test.ts` only exercises the named case |
| E2-09 | P3 | Global price modifiers are **summed** instead of "largest Cheap / largest Costly once": `daySupplySurcharge += costly`, `planPriceDelta -= cheap; += costly` | `panelEffects.ts:35-37`, `GlobalPanelState` `:18-24`; consumers `phases.ts:196-197`, `:224,242` | latent with today's data (one plan-price and one day-price panel in `situations.json`); wrong as soon as two live panels carry the same price modifier (manual.md:1082) |
| E2-10 | P3 | `AftermathChoice{kind:'discharge'}` lacks the step/decision guard (`am.step===1`, `!am.decision`); only responses=0 later prevents misuse today | `phases.ts:1046-1058` | code; responses are zeroed at step-1 end (`:1031,1050-1062`), so safe today, fragile |
| E2-11 | P3 | Event-log gaps: opening-arrival power capacity is silently swallowed at setup (no `ArrivalSuppressed`); `InterventionApplied` dumps the whole intervention object; recovery reveal emits `PlanDestinationsRevealed {}` and private `PlanReplaced` per seat instead of the public assignments | `setup.ts:104-113`; `challenge.ts:897`; `phases.ts:803,811` | code + repro event dumps |
| E2-12 | P3 | Dead code/failed-cleanup list as ENG-19 (above) | see ENG-19 | `tsc --noUnusedLocals` |

### Detail

**E2-01 — allocation source matching (P2).** Repro: `engine-new-findings.ts` F3. A Lore-only route, leader Tomas (Lore 2/Force 1) contributes Force: accepted, `SourcesAllocated.frozen=[{kind:'leader',capability:'force',level:1}]`, and because the Custodian sits at the active Situation its Drive fires (`DriveFired {event:'committedForce',strainBefore:0,strainAfter:1}`). Assistant Bran contributes Force to the same Lore-only route: accepted, his effort is spent.
Rules: *"a compulsory leader … may contribute nothing; at most one assistant, who pays 1 effort and **must contribute a positive capability that matches a current requirement**"* (`manual.md:622-623`); *"Each source contributes one chosen positive capability to **one matching clause**. Sources on the same clause add together; surplus never moves to another clause."* (`manual.md:626-627`); tool: *"Choose one of its printed capabilities, contribute it to one matching clause"* (`manual.md:640`). The command shape also makes "leader contributes nothing" inexpressible (`leaderCapability` required, `validate.ts:141-145`).
Fix: after freezing, require every allocated source to match `a.requirements` (reject otherwise, or add an explicit `leaderContribution?: null` and exclude non-matching sources from Drive events); reuse the same predicate as E2-03's effect model. Add tests: non-matching assistant/tool rejected; leader-no-contribution accepted and fires no cast/commitment Drive.

**E2-02 — summoning leaves attachments behind (P2).** Repro F6: `resolveArrivals` (Dawn step 3) summons The Reed-Crowned Guest from Situation A to B; the attachment object stays in A's `attached` array (`hostId=pw-existing`), B has none, and the host's `attachmentsHeld` is null. On A's later departure the attachment will be discarded as host-less; card passives (`attachmentsOn(state, powerId)` scans all Situations, so Paid in Advance silently stops/applies from a departed zone).
Rules: *"When an arrival names a power that is already in play or in the reserve, it **summons** that power … the existing power moves here immediately, keeping its Strain, broken state, used marker, Drive marker and **attached permanents**"* (`manual.md:1026`).
Fix: extract one `movePieceWithAttachments(state, pieceId, fromSituation|null, toSituation, events)` used by Relocate, recovery, summoning and copy replacement; it must rewrite `attached[i].hostId` where needed, move the objects between `situation.attached`, and carry `attachmentsHeld`. Add an invariant: every `attached[].hostId` refers to a piece reachable in the same state.

**E2-03 — copy replacement drops attachment links (P2).** Repro F7: `DeployCard` onto its own token copy is accepted (`PowerCopyReplaced`, keeps Strain), but the new instance id is `pw-8` while `sit.attached[0].hostId` remains `pw-copy`; the new power's `attached` list still holds the stale id. Result: the attachment no longer satisfies `attachmentsOn(local, source.id)` (Paid in Advance/Trick Cane effects vanish) and is discarded when the Situation departs.
Rules: *"Replace the copy with the card in the same slot, keeping its Strain, broken state, used and Drive markers, **attachments** and face"* (`manual.md:1025`).
Fix: when replacing, re-host attachments (same helper as E2-02) before emitting `PowerCopyReplaced`, and include the moved attachment ids in the event.

**E2-04 — hand-Plan price ignores global Cheap (P2).** Repro F4: The Working at the Unfinished Tower at III prints *"Open exchange (global): Plans are **Cheap 1** while this applies"*; a printed-cost-2 World Plan invoked from hand (`Someone Knows the Old Name`) is charged **3** by the engine (`challenge.ts:552` = cost+1) where the Payment-order rule gives **2**: start 2, apply largest Cheap 1 and the hand-play Costly 1 once each (`manual.md:1082`, hand price `manual.md:519`, "the two Costly-1 modifiers do not add" `manual.md:1084`). Same missing composition for a global Costly-2 on a Cheap-bearing Plan.
Fix: one `price(base, {cheap:[], costly:[]})` helper (`base − max(cheap) + max(costly)`, floor 0) used by every payment site (Day actions incl. surcharge, Prepare/PlayDayPlan, World hand Plan/Reply-from-hand, specialist/grog/power; attachment Cheap and Paid in Advance feed the `cheap` list). Tests: matrix of price sources × payment types.

**E2-05 — stale `phase.beatsLeft` (P2).** Repro F1. `reduce` accepted the NightAction; the handle command state and every subsequent projection carry `phase.beatsLeft=6` while `night.beatsRemaining=5` (same after resolve, and after every Reconnoitre/Regroup). Challenge declarations are correct because `startAttempt` re-sets `phase`; `finishAttempt`/`finishOrContinue` set it from `night.beatsRemaining` for attempts, but the Night-action path never does.
Impact: `PhaseState.beatsLeft` is a public state field (client fallback `apps/web/src/game/board.ts:244`); protocol/invariant consumers can read a wrong beat track. No outcome effect found.
Fix: after any beat decrement/att prompt close, set `state.phase.beatsLeft = night.beatsRemaining`; add `phase.beatsLeft === night.beatsRemaining` to `checkInvariants` (it currently checks neither).

**E2-06 — live vs persisted `replayHash` (P2).** Handlers leave own `undefined` keys (`pending.setup`, then `dawn`, `dusk`, `night`), which `stable()` serialises as the literal `undefined`; JSON persistence drops them, so the same logical state hashes differently. Server avoids a false `legacy` verdict only because it hashes round-tripped copies on both sides (`apps/server/src/index.ts:177,240`; DEC-STACK-11 records "replayHash of the JSON round-trip"). Public API does not: `replay().hash` (`index.ts:36`) hashes the live state, so any tool/operator/test comparing it with a persisted-state hash fails on every game after command 1.
Fix: make `replayHash` canonical — `stable()` should treat `undefined` as absent (or hash `JSON.parse(JSON.stringify(state))`); add `expect(replayHash(s)).toBe(replayHash(roundTrip(s)))` to the determinism suite and have `replay()` return the canonical hash; document the versioned hash as part of the persistence contract.

**E2-07 — ended state keeps aftermath/night (P3).** Repro F5 (a walked game, seed `sweep-alpha`): `phase={kind:'ended',result:{winner:'world',reason:'score',…}}`, `meta.status=ended`, yet `aftermath={step:7,…}` and `night` remain; `project(observer)` exposes the unfinished step-7 ledger. AFT-006.9 requires `pending.aftermath` empty/archived once the game ends; "stop immediately" means no step 8, but the transient pipeline state should not survive into `ended`.
Fix: in the step-7 end branch archive (`emit GameEnded` then `state.aftermath = null; state.night = null`) or keep a `finalAftermath` snapshot deliberately; extend invariants (`ended ⇒ !aftermath && !night`). `reduce` already refuses all commands after the end, so no legality hole.

**E2-08 — Names Written requires a target (P3).** `handleNightActionReply` validates `targetId` only when supplied (`challenge.ts:1352-1358`) and at resolution falls back to "first face-down Plan" (`:1401-1404`). Manual: *"Invoke only if a Plan remains prepared face down at the active Situation, regardless of its controller. **Name one such Plan when invoking**"* (`manual.md:1495`); named choices are fixed for the attempt (`manual.md:2367`). Fix: require `targetId` for `reveal` primitives with `target:'preparedPlan'`; remove the fallback; add a rejection vector.

**E2-09 — price modifiers sum (P3, latent).** `panelEffects.ts:35-37` accumulates `costly`/`cheap` deltas across live Situations; Ch.12 says apply the largest of each once (`manual.md:1082`, `:2421`). With today's data at most one source of each kind is live, so no current wrong charge; adding a second price panel silently double-charges. Fold into the E2-04 price helper.

**E2-10/11/12 (P3).** Missing aftermath-discharge step guard (`phases.ts:1046`); setup opening-arrival power capacity silently swallowed (`setup.ts:104-113` — no `ArrivalSuppressed`, unlike `resolveArrivals`); event-payload drift and dead code per ENG-18/19. Fixes are small; the event registry improvement (§6.3) removes the payload drift class.

---

## 4. Rulebook / specification deviations (summary)

| Deviation | Code | Rule quote |
|---|---|---|
| Non-matching agent contributions accepted; leader cannot contribute nothing | `challenge.ts:976-1052` | `manual.md:622-627` ("may contribute nothing", "must contribute a positive capability that matches a current requirement", "one matching clause") |
| Hand-Plan price misses global Cheap/Costly; sums instead of largest | `challenge.ts:552`, `panelEffects.ts:35-37`, `phases.ts:196` | `manual.md:1082` Payment order; `manual.md:519` hand price; `manual.md:2421` |
| Summoned power's attachments do not follow | `phases.ts:903-923` | `manual.md:1026` Summoning |
| Copy replacement orphans attachments | `phases.ts:286-291` | `manual.md:1025` Unique/replace copy |
| Ended game retains aftermath state | `phases.ts:1437-1443` | `aftermath-scoring.md:92` AFT-006.9; `:208` AFT-160.5 |
| Names Written auto-picks an unnamed Plan | `challenge.ts:1352-1358,1401-1404` | `manual.md:1495`; `manual.md:2367` ("named choices stay fixed") |
| Event payload drift (recovery reveal, PointsAwarded, GameEnded, …) | `phases.ts:811,1433,1442`; `challenge.ts:897` | protocol §3 event table; `aftermath-scoring.md` AFT-005/SCORE-050/060; `AFT-260` |

---

## 5. Potential improvements & enhancements (most important)

Ranked by leverage. Effort: S ≤ 0.5 d, M ≤ 2 d, L ≤ 1 week, XL > 1 week.

| # | Enhancement | Value | Effort | Why it matters / sketch |
|---|---|---|---|---|
| 1 | **One "piece move" primitive that owns attachment lifecycle** | High | S | Root cause of E2-02/03 (and future recovery/relocate/route changes). `movePiece(state, piece, fromSituationOrNull, toSituationOrNull, events)` rewrites `attached[].hostId`, moves `attachmentsHeld`, emits `AttachmentFollowedHost/Recovered`; migrate Relocate, recovery, summoning, copy replacement onto it. Add invariant "every attached hostId resolves to a piece". |
| 2 | **One price function with a modifier set** | High | S | Root cause of E2-04/09. `price(base, {cheap:number[], costly:number[]}) = max(0, base - max(cheap) + max(costly))`; every payment site calls it with the printed keywords, attachments, hand-play surcharge and active global panels. Table tests for each payment class; kills a whole deviation class. |
| 3 | **Single legality predicate per command + typed effect interpreter** | High | L | Replace ~900 LOC of prose/`rulesName` hard-coding (Lucky Stranger, Paid in Advance, Standing Arrangements, Names Written, A Rest Before Dawn, Take My Place…) with a typed effect executor over data (`gainPoint`, `attachPassive`, `reveal`, `contribute`, `priceModifier`). Then `reduce`/`legalCommands`/the client share one `can()`/`apply()`; E2-01 (allocation matching) becomes a declarative "source must match a clause" rule. Prior roadmap I1/I2/I4 still the right shape; the engine is now small enough to do it incrementally module-by-module. |
| 4 | **Strengthen testkit invariants (4 checks caught 6 of my 7 findings)** | High | S–M | Add: `phase.beatsLeft === night.beatsRemaining`; attachment `hostId` resolvability; `ended ⇒ !aftermath && !night`; `replayHash(s) === replayHash(round-trip(s))`; situation-universe conservation (mine: `situations+queue+aside` constant, `resolvedPile` count); "accepted ⇒ listed enabled by `legalCommands`" (my sweep check). Run them in the existing 14-seed walk — this is the cheapest regression barrier in the repo. |
| 5 | **Event registry + conformance/redaction tests** | High | M | Machine-readable `{eventType, requiredFields, visibility}` derived from `protocol.md`/spec tables; assert every emitted event matches in all vectors/walks, and that payloads under visibility redaction contain no hidden partition. Closes ENG-18/L-11 permanently, lets `describe.ts`/server autocomplete be generated, and makes the protocol doc executable. |
| 6 | **Canonical state hashing + replay contract** | Med | S | E2-06: hash canonical JSON (drop `undefined`, sorted keys, version prefix), expose `stateHash(state)` + include an engine/data/spec stamp; make `replay()` return the canonical persisted hash; add a round-trip test. Enables safe migrations/legacy detection and future snapshot stores. |
| 7 | **Split the event log out of `GameState` / make cloning cheap** | Med–High | M | Measured: event log is 84–85 % of state JSON (54 KB of 65 KB at 496 events; 80 of 94 KB at 726 events); cloning it dominates `reduce` (clone with log 0.65–1.05 ms vs 0.10 ms without). `project()` clones the whole thing per viewer per command (`project.ts:43`). Sketch: keep `log` as an append-only structure with event deltas; clone only the rules state and append events; `project` clones state then references an immutable event slice; or snapshot-compress every 50 events (DEC-ARCH-05 already proposes cadence). Directly hits the <5 ms/command NFR headroom at 10 cycles. |
| 8 | **Bot/legal-walk as first-class AI and soak harness** | Med | M | `testkit/walk.ts` nearly there: enumerate `legalCommands.input.options` into a typed move tree, add a scored/heuristic policy (clear the active route, value Holds), run 10-cycle self-play ×100 seeds with invariants + determinism, emit replay fixtures and a `gameHash`. Doubles as QA (already caught real bugs), balance telemetry and a dev autoplay mode; also gives the client an AI opponent cheaply. |
| 9 | **Rules-as-data layer: windows, prices, event payloads generated from spec** | Med–High | L | `windows.ts` parses prose and `unknownWindowWording` guards vocabulary drift; extend the same idea to price modifiers, attachment passives, forced-choice effects and event payload schemas, generated/validated from `systems/` + `systems/data/` in CI. Prevents the *next* "data has a phrasing the parser ignores" bug and makes card edits safe. |
| 10 | **Replay/observability: deterministic trace + state timeline** | Med | M | Add `{seq, type, visibility, payload}` JSONL trace export next to `replayHash`, a `stateHash` per event, and `engineVersion/dataHash` in the trace header; a `replay --verify` CLI. Server gains a per-command timing/diagnostic log (architecture.md §10 wants it), and bug reports become reproducible fixtures. |
| 11 | **API hygiene / contract hardening** | Low–Med | S | `replayHash` versioning (above); remove `rngCursor`; `EngineContext` could cache data lookups (`findCard` is O(n) linear scan on every probe — `db.findCard` is used hot in `legalCommands` and hidden-info); make `actor` required in a `reduceForSeat` fast path; publish `specVersion`+`dataHash` from the engine package for DEC-STACK-11. |
| 12 | **Aftermath as a declarative step machine** | Low | S | E2-07/10 and ENG-19's `maxSubsetSum` duplicate vanish if the 8 steps become `{step, enter, decisions, apply}` entries; the current magic `phase` ints (`30/31/51/61`) are the one part of the pipeline still hard to audit. |

**Do first (cheapest highest value):** #1, #2, #4 (≈1 day); then #5 and #6; then #3/#7 as a sprint.

---

## 6. Verified sound (checked, no finding)

- **Prior leak repros at HEAD:** Dusk discards (`hidden` ×3), recovery destinations (`[]`), hidden-power activation (reveal before payment), hidden deploy (face-down + projection `hidden`) — all fixed (`engine-prior-status.ts`).
- **Projection:** play-driven hidden-information invariant suite (7 seeds, non-interference + identity-link scans) green; my sweep (501 accepted commands, both seats + observer) found no seed leak, no non-public event in observer projection, no cross-seat event routing (`engineNewFindings` F-checks + `hidden-info.test.ts`).
- **Determinism/purity:** same seed → same initial hash; `replay()` over recorded `{command,actor}` reproduces identical state and hash; `reduce` does not mutate its input (re-run of the prior audit's mutation probe: ok; every mutating handler clones first); no `Date`/`Math.random`/IO in engine `src` (grep).
- **Event log:** strictly monotonic unique seq in walks; `Ping` produces no event; per-command singleton/element checks from `checkInvariants` pass across 14 invariant seeds.
- **Rules points re-checked and correct:** every card's printed Night window (legal+illegal case per card in `windows.test.ts`), all 13 World-power Drive texts map to a canonical compulsory event (`engine-drives.ts`: 13/13, 0 unmapped), Dusk simultaneous discard reveal, prepared-Plan instance handles / no-identity-oracle (`c2-rules.test.ts` C2-9/11), requirement add/raise/replace/exchange simulation, Reply/location/stage/affordability gates, overrun vs Withdraw vs Salvage/Secure ending taxonomy, recovery R1–R3 atomic/unique, Aftermath step order + Situation-income cap (maximal whole awards code read), departure teardown and Secure destruction, seals route checks, first-Dawn numbers (8 Supplies/6 cards/4 actions/effort 2/World first), situation universe conservation and `resolvedPile` in every sweep state, `legalCommands` truthfulness on 501 accepted commands (0 violations).
- **Malformed commands:** old 54-payload fuzz → 0 throws; randomized/mutated fuzz green (`f-eng.test.ts`); rejections keep the input state object.
- **Performance (measured, `engine-perf.ts`):** at cycle 2 (41 KB state) `reduce` ≈0.88 ms, `project` 1.2 ms, Day `legalCommands` 1.9 ms; at end (65–94 KB, 496–726 events) clone 0.65–1.05 ms, `replayHash` 0.9–1.3 ms. All inside the spec's <5 ms/command today, but state size is 84–85 % event log, so it degrades with game length (improvement #7).

---

## 7. Gates run (exact commands)

| Command | Result |
|---|---|
| `npx vitest run packages/engine/test/{windows,c2-rules,c3-rules,f-eng,night,prepare-family,legal-commands,hidden-info,invariants}.test.ts` | **272 passed / 9 files**, 12.35 s (includes legalCommands↔reduce property, hidden-info 7-seed sweep, 14-seed invariant fuzz, run-twice determinism) |
| `npx tsx review2/repros/engine-prior-status.ts` | all re-verified items FIXED; ENG-18/19 PARTIAL |
| `npx tsx review2/repros/engine-new-findings.ts` | F1–F7 reproduce as detailed above (F1/F4/F5 outputs printed; F2 hash mismatch; F3 drive; F6/F7 attachment ids) |
| `npx tsx review2/repros/engine-sweep.ts 450` | 4 seeds / 501 commands, 2–5 cycles, all ended; **0** legalCommands-truthfulness, phase/step, situation-conservation or event-routing problems; 489 live-vs-round-trip hash mismatches; beat-track mismatches in all 4 seeds |
| `npx tsx review2/repros/engine-perf.ts` | measurements in §6 |
| `npx tsx review2/repros/engine-drives.ts` | 13/13 power Drives mapped |
| `npx tsc -p tsconfig.json --noEmit --noUnusedLocals` | dead-code inventory for ENG-19/E2-12 (normal `typecheck` is clean per Lead baseline) |

No source, spec or test files were modified; only `review2/` was written.
