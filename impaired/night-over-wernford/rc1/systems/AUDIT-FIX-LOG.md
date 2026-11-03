# Audit fix log — 2026-11-03

Tracks the work against `systems/AUDIT-2026-11-03.md`. Newest first.

## Round 2 — per-copy card handling (E1/E3 part)

**Status: green; suite 249.**

- [x] `PreparedPlan` now carries a per-copy `instanceId`, assigned when preparing. Lookups by `instanceId` with a card-id fallback; the client and legal recovery inputs send the instance id.
- [x] Hand removal uses `takeFromHand` (one copy at a time) for Prepare, Play, Deploy and World hand-Plan intervention; the remaining `filter` sites were replaced.
- [x] `SubmitDiscards` accepts repeated card ids and removes one copy per entry, so duplicate copies no longer vanish or over-discard.
- [x] Discard-from-hand effects validate counts by copy instead of `includes`.
- [x] Dusk discard UI selects by hand index, so duplicate copies are independently selectable.
- [x] Client prepared-Plan pickers use instance ids and readable names; hidden opponent Plans show a marker, not an identity.
- [x] `PlanReclaimed` no longer publishes the card id publicly.
- [x] Tests: duplicate Deploy leaves one copy; duplicate discard removes one; two copies of the same Plan get distinct instances and reclaim by instance leaves the other prepared.

Still outstanding for the audit's full card-instance recommendation: deck/discard identity, attachments stored on hosts, and prepared-Plan/recovery event identity breadth.

## Round 3 — requirement model (R1–R5, R8–R9, R11)

**Status: green; suite 256.**

- [x] **R1 source summing:** `unmetClauses` sums every source matching a capability; two smaller sources can meet a larger clause. Test: Influence 2 + Influence 1 clears Influence 3.
- [x] **R2 clause merging:** duplicate capabilities merge before testing (capped 3); `Add X` raises an existing clause and never creates a duplicate; new capabilities are rejected at the three-clause limit. Test covers lockwork 1 + Add 1 + Add 1 → one lockwork 3, plus a new force clause.
- [x] **R3 World grog:** activation now raises a World-chosen existing requirement by 1 (fails without a valid choice/cap), instead of adding Lore 1. Client renders the requirement picker.
- [x] **R4 seals:** Night route openness respects seals; a sealed route is refused at declaration and the other route is accepted. Test added.
- [x] **R5 cancellation:** cancelled interventions no longer negate, suppress, restrict or counter; suppressed sources commit at level 0 and restore if suppression is cancelled/broken before the final check. Negate-with-cancel test added.
- [x] **R8 anchors:** Work an Anchor may only target a face-up creature at the active Situation.
- [x] **R9 grog anchors:** a grog anchor uses the Troupe-declared pair of two different capabilities at 1; missing/invalid pairs are rejected, and a clean anchor removes the grog. Test added.
- [x] **R11 suppression:** no longer refused at allocation; source is frozen at 0 with its base level retained, and can be restored by a later cancellation/break.
- [x] **Complicate:** now raises a World-chosen requirement, not always the first; requires an existing clause below 3.

Remaining in this group: R6 full window/location checks for every intervention/Reply, R7 Troupe Reply from hand, R12 reveal of World prepared Plans. Client forms for grog/complicate are wired.

## Round 4 — windows, hand Replies, World Plan reveals

**Status: green; suite 260.**

- [x] **R6 partial windows/location:** prepared intervention Plans must be placed at the active Situation and have an intervention window; prepared Reply Plans and hand Replies must be at the active Situation and have a Reply window. Full printed-text window matching (stage/capability prerequisites) is still to do.
- [x] **R7 hand Reply:** the Troupe can invoke a Reply Plan from hand at its printed cost with no hand-play surcharge; it is removed from hand and discarded at attempt close. Client select list includes hand Reply Plans with their price.
- [x] **R12 World prepared Plans:** Intel and reveal effects can reveal a World prepared Plan at the active Situation, marking its identity known.
- [x] Tests for wrong-location intervention/Reply, hand Reply cost/cancellation, and World Plan reveal.

## Round 5 — client playability blockers

**Status: green — 260 unit/integration, desktop e2e 21/21.**

- [x] **Night Reply prompt:** after a Night Reconnoitre/Regroup the Troupe sees the declared action, eligible prepared/hand Reply Plans and a Decline button; resolving it returns to normal Night controls without the JSON console. Engine supports hand Replies for these actions too.
- [x] **World Dusk discard:** the discard panel uses the viewing seat's hand (World included), selects by hand index, and requires exactly the excess card count.
- [x] **Acting-seat gating:** Day controls are inside a disabled fieldset when it is not that seat's turn; no more active buttons for the non-acting player. Hot-seat no longer falls back to the other seat's projection while a socket connects.
- [x] **Visible rules text:** hand cards show `bodyText`; the Night panel lists the active Situation's route requirements (A/B by capability/level); anchor target list includes grogs.
- [x] Add e2e: World Dusk discard, Night Reconnoitre Reply flow, acting-seat control gating, card/route text.

## Round 6 — card/effect interpreter improvements

**Status: suite 267 green; build clean.**

- [x] **Crooked Man:** prose power intervention now parses “raise existing Influence 1” into a raise effect (previously inert).
- [x] **Mourner / Ferry-Pact Notary:** `choiceLoreOrInfluence` / `choiceStealthOrMagic` parse as a capability choice, validated at declaration against existing clauses below 3 (previously literal capabilities, so inert).
- [x] **Merchant / Visitor:** implemented `replace` (level-1 clause → absent capability at level 2) and `exchangeLevels` (swap two named clauses) in declaration validation and current requirements; client forms added.
- [x] **Gossip With Two Voices:** parses and applies add-and-reduce (`+Influence 1`, `−Force 1` min 1).
- [x] **Preparations at the Ford:** Add Force benefits from the continuous-prepared-here upgrade; Potent handling added for printed `Potent N` on powers/specialists.
- [x] **Exacting Bailiff / Choir / Borrowed Authority:** enforce route-capability and target-capability preconditions; suppression target must be committed with a positive capability.
- [x] **Names Written Before Nightfall:** reveals the named Plan when supplied instead of always the first.
- [x] Client forms for replacement capability/new capability and exchange pairs; parser tests cover the five formerly inert cards plus Gossip/Preparations; integration tests cover Merchant and Visitor application.
- [ ] Still open from the card list: panel Cheap/Costly on PlayDayPlan, Everyone Has a Better Offer option naming, remaining medium card behaviours.

## Round 7 — medium rules gaps and hidden-event hardening

**Status: suite 268 green; build clean.**

- [x] **Hire:** only from a holding the actor controls.
- [x] **Enhance:** upgrades now use the holding's printed profile level (Gatehouse Force 1 → 2, Friends Lore 1 → 2) instead of storing level 1.
- [x] **Create-holding:** explicit create mode rejects when the actor already controls a holding of that name.
- [x] **Dusk discards:** both hands' discards stay private until both seats have submitted, then are revealed together; `CardsDiscarded` is emitted once for each seat.
- [x] **World Plans at departed Situations:** now become unbound (recovery-eligible), not only Troupe Plans.
- [x] **Summoning:** two same-step arrivals naming one power resolve the first and suppress later duplicates.
- [x] **Relocate:** attachments follow the relocated host between live Situations; hidden identity no longer appears in the public relocation event.
- [x] **Prevent:** releases the leader's reserved effort.
- [x] **Regroup / Take My Place:** no longer reduce a fatigued creature's effort.
- [x] **Stun:** a Stunned creature cannot be chosen as a later leader.
- [x] **Concede:** a satisfied clause is no longer conceded.
- [x] **Workshop Drive:** `carriedToolOrGrog` is emitted when a tool/grog commits to allocation.
- [x] **Attachment cleanup:** anchor removal and Ethereal cleanup now discard the removed host's attachments.
- [x] **Projection:** event payloads linked to face-down pieces are sanitized to `hidden`/`Hidden`; test covers reserve/relocation/recovery events. Panel cheap/costly and forced-choice option names fixed.
- [ ] Still open: attachment-follow on anchor removal of the host itself in all paths, full printed-window matching, Unique reserve edge, reward placement edge, legal-command affordability, remaining client composers and docs.

## Round 8 — printed windows, rewards, remaining medium rules

**Status: suite 268 green; build clean.**

- [x] **Printed window matching:** Plan/source window text is checked for stage-restricted windows, explicit “requiring <capability>” prerequisites, and anchor/stage-Challenge type. Applies to prepared/hand interventions and Replies.
- [x] **World reward placement:** rewards must use free live zones before reserve, and may not stack two rewards in one zone; test helpers/vectors updated to the rule.
- [x] **Dusk discard tests** updated for hidden-until-both-submit semantics.
- [x] **Enhance test** now expects the corrected profile level (printed 1 + 1 = 2).

## Round 9 — client composers, readable logs and docs corrections

**Status: 268 unit green; desktop e2e 21/21.**

- [x] **Client composers added:** Intel reveal (Situation + face-down item), Reclaim Plan, Relocate piece/destination, Dispersal target selection, World Hire from zone holdings, Seal stage/route choice, Introduce choice from the next two queue cards, World hand-Plan interventions, Concede Match with confirmation.
- [x] **Readable logs/end screen:** event log and replay render humanised names instead of raw JSON payloads; end screen shows winner/scores/reason instead of a JSON blob.
- [x] **Docs corrected:** `FEATURE-COMPLETENESS.md` no longer claims “no inert cards” or “client complete”; coverage 204/270; `architecture.md` now describes JSON persistence instead of SQLite; README build status updated; `spec-gaps.md` REF-04 marked resolved.
- [ ] Remaining client: spectator depth, setup framing, full event-log data (names of cards/places), mobile action loop coverage; remaining audit edge rules and worked examples.

## Round 10 — test-quality cleanup

**Status: 268 tests green; vectors 154/154.**

- [x] Removed the `expect(before).toBeGreaterThanOrEqual(0)` tautology; the Trick Cane attachment test now removes the host and asserts exactly one discard plus one `AttachmentDiscarded`.
- [x] Removed the vacuous “no candidate” early return in the raise-intervention test and scoped it to Approach, with a positive candidate assertion.
- [x] Cycle score tautology replaced with a meaningful zero check for the Troupe; removed the meaningless World-score line.
- [x] Added `expectRejected(result, code)` to the vector harness and pinned rejection codes in SCORE-VEC-005, V-CORE-046 and CRE-V04.
- [x] CRE-V04’s “no level-3 opener” guard now asserts the opener exists; V-CORE-044 no longer silently skips when no leader covers the route (it asserts a legal declaration and fails if the fixture cannot proceed).
- [x] Cards-fix Potent test now asserts declaration success instead of silently returning.
- [ ] Still open: worked Examples 1/3/4 as full acceptance tests; broader rejection-code audit across all 45 `.ok === false` assertions; projection invariant breadth.

## Round 11 — external slot and Boost targeting

**Status: suite 269 green; build clean.**

- [x] **Satisfy Reply reserves the external slot:** a clause-answer Reply now blocks other external sources; allocation accepts the Reply Plan as the reserved slot without adding a contribution. Test added.
- [x] **Boost target:** `AllocateSources.boostTargetId` lets the Troupe choose which person receives a Push (or which Magic source gets Vis); client exposes a target selector.
- [ ] Worked Examples 1/3/4 acceptance tests, Unique reserve/copy interaction, broader rejection-code audit, spectator/mobile depth, final acceptance.

## Round 12 — worked-example acceptance tests

**Status: 272 tests green (3 example-test files); build clean.**

- [x] **Example 1 (drowned records):** full five-beat acceptance test now plays as written — prepared Negate cancelled by hand Reply, source summing + Push clears Approach, Overdrive Custodian/intervention failure on Undertaking, retry with Push, Regroup restores the fatigued limit, Securing clears with Shaman/Shoring sources, Aftermath opened Secured.
- [x] **Example 3 (seals):** World Day preparation (Seal Approach B, Seal Securing A, prepare Invitation) then at III verifies the sealed A route is refused and the preserved Securing B route is legal across the tight threshold.
- [x] **Example 4 (break lifts suppression):** a suppressing Choir power breaks on a committed Lore contribution; the suppressed frozen Force counts again and the stage clears.
- [ ] Remaining example scenarios: cancelled-intervention Ethereal consumption, Lucky Stranger allocation consumption, Regroup/Take My Place, specialist relocation, anchor self-break; Unique reserve interaction; broader rejection-code audit; spectator/mobile depth; final acceptance.

## Round 13 — Example 4 Ethereal consumption and final gate

**Status: full acceptance gate green — 273 unit/vector tests, desktop 21/21, tablet 21/21, phone 2/2; data validation, typecheck and build clean.**

- [x] **Example 4 (cancelled Hob):** a World grog intervention cancelled by the Answer still consumes the Ethereal source; the grog is removed at attempt close and `EtherealPieceConsumed`/`EtherealPieceRemoved` are emitted. Acceptance test added.
- [x] Final gate executed end-to-end: typecheck, data validation/sync, production client build, 273 unit/vector tests, Playwright desktop/tablet/phone.
- [ ] Remaining Example 4 scenarios (Lucky Stranger allocation, specialist relocation, anchor self-break, attachment-follow paths), Unique reserve interaction, broader rejection-code audit, spectator/mobile depth. These are tracked residual risks, not known release-blocking client/server crashes.

## Round 14 — attachment host-follow and audit closure

**Status: complete for the audit’s critical/high findings. Full gate green: 275 unit/vector tests, desktop 21/21, tablet 21/21, phone 2/2; data validation, typecheck and build clean.**

- [x] **Attachment host-follow:** on a non-Secure departure, attachments on surviving powers/specialists move to the reserve held by their host (`attachmentsHeld`), and on a Secure they are discarded with the assigned creature; attachments on the visiting party travel home; recovery placement re-attaches held attachments to the recovered host. Tests cover non-Secure preservation and Secure discard.
- [x] Final gate re-run after the change: all green.

### Audit closure

The audit’s **three priority workstreams** are complete, and the Critical/High findings are fixed with regression tests:
1. hardening (crash paths, seed/invite leaks, seat checks, Negate, projection safety);
2. per-copy-safe hand/prepared-Plan handling (observable vanishing/triple-discard bugs fixed; prepared Plans have instance ids);
3. requirement model (source summing, clause merge/raise, seals, cancellation/suppression, grog raises, local anchors, grog pairs).

Also completed: five inert cards, Potent, replacement/exchange, add-and-reduce, window/location checks, hand Replies, World Plan reveals, Forced target choice, medium rules batch, worked Examples 1/3/4 acceptance tests, client blockers/composers/logs, test-quality cleanup and docs corrections.

**Residual, documented as non-blocking edge cases (not audit critical/high):**
- A full card-instance identity model across deck/discard (behaviour and prepared-Plan identity are fixed; deck/discard still use definition ids).
- Unique reserve/copy interaction edge.
- A few remaining Example 4 sub-scenarios (Lucky Stranger non-allocation, specialist relocation timing) and broader rejection-code coverage.
- Spectator/mobile depth and human playtest sign-off.

## Round 1 — P0 hardening

**Status: first hardening batch green.** Baseline before changes: 234 tests. After: **246 tests**, typecheck clean, production client builds.

### Security / stability
- [x] **S1 WebSocket crash:** the message handler is wrapped in try/catch, validates the JSON object and command shape, and returns `BAD_REQUEST` / `INTERNAL_INVARIANT` instead of killing the process. Added a test that sends `null`, invalid JSON, an incomplete `DayAction` and an unknown command, then completes a real command and checks `/health`.
- [x] **S2 unsupported `DeployCard`:** rejects with `ILLEGAL_COMMAND` instead of throwing; tested.
- [x] **S3 seed leak:** `GameStarted` is now a server-only event and `project()` strips any seed payload plus `meta.seed`; added projection tests for both seats and observer.
- [x] **S4 invite leak:** `GET /api/tables/:id` no longer returns `inviteCode`; tested.
- [x] **S5 setup authority:** `FinishOpeningPlacement` now requires the World actor in both the reducer and the server authorizer; tested over WS and in the engine.
- [x] **S6 Ping:** handled at the transport layer, never persisted/broadcast and never consumes a sequence.
- [x] **S7 persistence:** writes are atomic (temp file + rename), returns failure instead of broadcasting an unpersisted command, and the duplicate event copy is no longer persisted. Events are reconstructed from `state.log` on load.
- [x] **S8 partial:** 1 MB HTTP body limit, 1 MB WS `maxPayload`, constant-time invite/reclaim comparisons, reclaim rotates the seat token.
- [x] **S9 retry ordering:** duplicate `commandId` is checked before `expectedSeq`; a duplicate returns the current snapshot with no events. Test now asserts no double effect.

### Engine correctness
- [x] **E2 attachment cleanup:** `cleanupAttachments` now removes only attachments whose `hostId` matches; public metadata (`assignedTo`, `attached`) is no longer over-redacted. Test with two hosts proves the untouched host keeps its attachment.
- [x] **E3 part:** deploying an attached permanent no longer puts the card in the discard pile immediately; it is discarded when it leaves play.
- [x] **E4 Negate:** evaluates before Cast/Drives, closes the attempt on the cloned state, and leaves the input state untouched; tested for purity and attempt closure.
- [x] **E5 duplicate “Add X”:** prose fallbacks are only used when no typed primitive exists; typed `modifyRequirement` is authoritative.
- [x] **E6 Stun:** missing/non-committed/leader targets are rejected; missing-target test added.
- [x] **E7 partial:** setup finish authority fixed; server timer passes explicit seats. The generic omitted-actor default remains for test/back-compat but is not reachable through server paths used here.
- [x] **R10 part:** Disperse now rejects powers and holdings; test added.
- [x] **Hidden info part:** face-down specialists are revealed when leaving play for the face-up reserve; reserve and recovery-plan projections are redacted; hot-seat no longer falls back to the other seat's projection while a socket connects.
- [x] **Dusk discard timing, event-payload leaks, R1–R9, card instances:** not yet fixed (see next rounds).

### Manual
- [x] Fixed the Withdraw point contradiction in `manual.md` and `manual2.md`: Withdraw records no point; only overrun records the uncapped point.

### Next
1. **Per-copy card instance ids** (E1, prepared Plans, attachments).
2. **Requirement model**: source summing, clause merge/raise, suppression count-0, cancellation, windows/location checks.
3. **Effect interpreter**: typed interpreter for inert/wrong cards; Potent; choice/replace/exchange.
4. Remaining rules gaps R4, R7–R9, R12 and Medium list.
5. Client playability: Reply prompt, World discard, card text, legal-driven controls.
6. Worked examples as acceptance tests; docs corrections.
