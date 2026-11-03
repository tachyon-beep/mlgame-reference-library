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
