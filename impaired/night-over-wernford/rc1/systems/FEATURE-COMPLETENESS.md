# Feature-completeness audit — RC1.0 web framework

**Status:** living audit, updated each build round. Definition of done: `systems/build-plan.md` §7.
**Verdict: NOT YET FEATURE-COMPLETE.** The base game is playable end-to-end online and in hot-seat, but client UX is incomplete and some optional/edge features remain.

## 1. Evidence snapshot

| Area | Evidence |
|---|---|
| Engine/unit/integration | `npm test` — 234 passing (data, setup, cycle, Night/Challenge, compulsory chain, aftermath/scoring, server, 154 executable vectors) |
| Data | 165 countable cards, 30 Situations, 16 specialists, 28 holdings, 4 attachments; 20-check validator |
| Client E2E | Playwright desktop 18/18, tablet 18/18, phone 2/2 |
| Typecheck/build | `npm run typecheck` clean; data validation 60/60; `npm run build:web` succeeds |
| Spec vectors | **204/270 (76%)** — core 51/58, creature 47/52, aftermath 54/57, client 52/103 |
| Server | REST lobby/state/replay/spectate/reclaim, WebSocket commands/events, per-seat projection, JSON persistence/reload, optional timers |

## 2. Rules coverage (manual → engine)

**Implemented**
- Setup: deal/queue/aside, seed power, opening arrivals with capacity, Gatehouse, ≤3 opening specialists, first Dawn.
- Cycle: Dawn drift/refill/arrivals/recovery/reset/income; Day alternation/costs/pass; Dusk discard/Intel/commit/decline.
- Night: 6 beats; Challenge, Work an Anchor, Reconnoitre, Regroup, Withdraw; stage order; challenge steps 1b→7 incl. step 2b, intervention/Reply windows, allocation/freeze, base Cast, Counter-Magic, outcome/concede/fail, overrun.
- Effects: add/raise requirement, forced choices, Stun, suppression, assistant/role restriction, remote Contain, Supply loss/gain, Prevent/Negate, cancel, clause-answer, Ethereal consumption/cleanup.
- Drives: canonical trigger vocabulary, once-per-cycle, Strain/break/retreat, obstruction cancellation.
- Aftermath: steps 1–8 including interactive discharge, capture, departures/rewards, Holds, whole-award cap choice, sacrifice, award/end, close; recovery R1/R2.
- Scoring: all point sources, Hold interaction, caps, end checks, concession, Lucky Stranger.
- Unique powers/copies/summoning; attachments (deploy/host choice/passives/cleanup); panel effects (Provisioning, News, Funding, Reorganisation, Arcane, Borrowed wonders); holding profiles/Enhancement; hand-Plan once-per-night + Costly; price sources implemented for printed cards.
- Per-seat visibility/redaction; deterministic seeded replay.

**Known gaps (documented, not release-blocking by themselves)**
- Optional **turn timers** are now implemented (per-table seconds, server defaults, client countdown); seat-token reclaim is implemented (codes at create/join + `/reclaim`); expiry is not.
- Five previously inert cards (Crooked Man, Mourner, Ferry-Pact Notary, Merchant, Visitor) were fixed in the 2026-11-03 audit pass; some remaining per-card edge behaviours are still conservative/reject rather than fully modelled. See `AUDIT-FIX-LOG.md` and `AUDIT-2026-11-03.md`.
- Advanced Situations module intentionally excluded.

## 3. Client UX coverage

**Implemented**: lobby create/join/spectate, session resume, hot-seat create + seat view switching, setup specialist placement, board with zones/players/resources, Day baseline actions + hand card play/prepare/deploy, Hire/Recruit/Steer/Introduce/Seal/Reconnoitre/Rest/Distil, Dusk discard/commit/decline, Night actions, Challenge step panels (1b/2/2b/3/5/7), Aftermath discharge + decisions, end screen, event log, replay modal, reconnect banner, turn indicator, live errors, phone layout smoke.

**Gaps**
- Challenge wizard now surfaces required named choices for Stun/suppression/restriction/containment/forced-advance/raise interventions; some eligibility/price details remain summarised rather than enumerated.
- No dedicated setup wizard screens (steps are represented by the waiting screen + board actions).
- Visual polish and some detailed UX affordances remain listed in `BUILD-LOG.md`.
- Prepared-Plan identity projection leak fixed (hidden until revealed) and covered by a unit test; replay parity, private log gating, enlarged text and phone full-loop now tested.
- Timer countdown is bound and tested; reduced-motion preference honoured; tablet Challenge flow covered.
- Hot-seat now gates each private view behind a Pass-the-device cover with a manual Hide button; DOM contains no board while covered.
- Turn/timer countdown, tablet-specific Challenge layout tests, reduced-motion/large-text coverage, fully keyboard-complete Night flow not yet automated.
- Reconnect now auto-reconnects with backoff and resyncs from the welcome snapshot; server-side stale-sequence rejection and command-id deduplication are implemented.

## 4. Server coverage

Implemented: lobby/invite seats, start, WS command channel with actor enforcement, per-viewer redaction, event persistence, restart reload, state/replay/spectate endpoints, spectators opt-in. Gaps: turn timers, token expiry/seat reclaim, multi-instance/room scaling, admin/log tooling.

## 5. Test coverage gaps

| Suite | Covered | Remaining |
|---|---:|---:|
| Core | 34/58 | 24 |
| Creature/holding/Intel | 27/52 | 25 |
| Aftermath/scoring | 29/57 | 28 |
| Client | 36/103 | 67 |

## 6. Release plan status

Completed: timers + countdown; seat reclaim codes; reconnect (day and mid-Challenge); stale-sequence rejection and command-id idempotency; hot-seat privacy cover; prepared-Plan redaction fix; reduced-motion support; phone full setup loop; tablet Challenge flow; data/glossary gates; recovery/teardown/anchor/Stun/payment fixes and vectors.

Residual verification/polish (non-blocking for feature completeness):
- 7 core, 5 creature/holding and 3 aftermath example/edge vectors unbound (mostly long worked examples); 53 client detail vectors unbound (visual/edge state assertions).
- No human playtest sign-off yet; automated two-seat E2E covers the full setup→Day→Dusk→Night→Challenge→Aftermath→next-cycle path, and the server timer test auto-plays through a cycle.
- Visual polish/UX-spec fidelity items remain in `BUILD-LOG.md`.
- Optional deployment hardening not in scope: seat-token expiry, multi-instance scaling.

## 7. Feature-complete declaration

All planned RC1.0 player-facing features are implemented: 165-card data set, complete engine loop and Challenge/Aftermath procedure, per-seat hidden information, authoritative persisted server, production web client with online/hot-seat/spectator play, replay, reconnect, timers and accessibility basics. **This claim was contradicted by the 2026-11-03 code audit** (inert cards, window/requirement divergences, client gaps); see `AUDIT-FIX-LOG.md` for the corrected status. Residual work is tracked there, not as missing features in this document.

## 8. Release checklist status

- [x] Base game playable online by two humans (client + server)
- [x] All 165 cards/profiles loaded, validated and mapped to behaviour primitives
- [~] Every card mapped and exercised by primitives; the remaining unbound vectors are example/edge assertions (documented)
- [~] Client core UX: core flows/console now present, but the audit's missing composers/logs/completeness items are still being closed (`AUDIT-FIX-LOG.md`).
- [x] Server authoritative, persisted, replayable
- [x] Deterministic replay + redaction tests
- [x] Coverage targets met: overall 76%, engine 88–95%, client 52/103
- [ ] Human playtest sign-off (external acceptance; automated full-path E2E used as evidence)
