# Build log

Engine build follows `systems/build-plan.md`. One entry per milestone, newest first.

## M1 — scaffold, data, engine setup, dev server — **DONE** (v0.1.0)

**Repository layout (npm workspaces; `pnpm` unavailable in the build environment):**

```
package.json                 root scripts: test, typecheck, validate:data, dev:server
packages/data/               @rc1/data — loads systems data, schemas, 20-check validator
packages/engine/             @rc1/engine — types, deterministic RNG, setup pipeline, reducer,
                             projection/redaction, replay hash
apps/server/                 @rc1/server — REST lobby + WebSocket game channel + JSON persistence
apps/web/public/index.html   M1 dev table (create/join/start, opening specialist placement, Pass)
systems/                     the frozen implementation specification (this package)
```

**Implemented**

- [x] Extracted RC1.0 datasets loaded at runtime (`cards.json`, `situations.json`) with JSON-Schema validation.
- [x] Data validator: 20 checks (counts, decks, families, rewards, escalation, unique ids) — PASS.
- [x] Deterministic seeded RNG (sfc32) and Fisher-Yates shuffle; seed recorded in state.
- [x] Setup pipeline: five minors at I/II/III/I/II; 13 queue; 12 aside; seed power at first II; opening arrivals (muster/grog/specialist/power capacity); Gatehouse; six Troupe crew.
- [x] Setup commands: `PlaceOpeningSpecialist` (≤3, face up/down, identity redacted), `FinishOpeningPlacement` (resources, hands, first Dawn: 8 Supplies, 6 cards, effort 2, 4 actions, World first).
- [x] Event log, per-viewer per-seat projections/redaction, state hash + deterministic replay.
- [x] Server: create/join/start REST, WebSocket welcome/commands/events, seat authorisation, JSON persistence, dev table page.
- [x] Tests: 19 passing (data 3, engine setup/determinism 13, server/WS integration 3).
- [x] TypeScript typecheck clean.

**Dev commands**

```bash
npm install
npm run validate:data
npm run typecheck
npm test
npm run dev:server          # http://localhost:3000 — M1 dev table
```

**Known limits (next milestones):**

- Setup vectors are implemented as property/integration tests, not yet one-to-one with all 58 CORE vectors → M2 harness.
- Day/Dusk/Night/Challenge/Aftermath engines are not implemented yet (state and protocol shapes exist) → M2.
- Persistence is a JSON event/snapshot file per table; SQLite/event-sourcing hardening is M4.
- No React client; the M1 dev table is plain HTML/JS → M2 dev UI, M5 production client.
- Server has no timers/spectators/reconnect replay endpoint yet → M4.

## M2 — core-loop vertical slice — **IN PROGRESS**

Done so far:
- [x] Phase controller: setup → day → dusk → aftermath → dawn/ended.
- [x] Dawn pipeline: cycle-1 override; drift; interactive refill (`ChooseDawnRefill`); arrival resolution on advance/entry (grog/specialist/power/muster, capacity); resets/fatigue/effort/income.
- [x] Day loop: single-action alternation; two-pass Day end; `GainSupplies`, `DrawCard`, `PreparePlan`, `ReclaimPlan`, `DeployCard` (tools/powers), `HireGrog`, `Reconnoitre`, `Distil`, `Rest`, `Disperse`, `SteerSituation`, `IntroduceSituation`, `ContainPower`, `DemobilisePower`, `RecruitSpecialist`, `SealRoute`, `SpendIntel`, `Pass`.
- [x] Dusk: discard-to-7 submission, Intel window, commit/decline, 3 World responses.
- [x] Aftermath: step 1 interactive discharge/end; steps 2–8 automatic for M2 (capture, world conclusions, departures, provisional Holds, whole-award cap ≤4 with deterministic maximal subset, capacity/sacrifice, award + end check, cycle close → Dawn).
- [x] End conditions: score ≥10 after award; cycle 10; match concession; refusal to start in setup.
- [x] Night entry + Withdraw → Aftermath (full Challenge/beats still to come).
- [x] 10-cycle decline game completes and ends deterministically; replay hash equality; tests now 29 passing.
- [x] Night beat loop and stage order; Challenge/Work an anchor/Reconnoitre/Regroup/Withdraw declarations consume beats.
- [x] Challenge steps 1b→7: Intel window, World intervention, forced choice (basic), Troupe Reply, pending effects, allocation/payment, base Cast, Counter-Magic suppression (basic), requirement read, clear/concede/fail.
- [x] Intervention sources: power (safe/Overdrive), specialist, world grog, prepared Plan, hand Plan, Complicate (subset supported by M2 effect parser; unsupported cards report ILLEGAL_COMMAND rather than silently miscarrying).
- [x] Allocation: leader + one assistant + one external (carried tool/grog/Reply Plan), push/Vis boost, Magic Cast, counter-magic suppression.
- [x] Outcomes: stage clear (Secured/Salvaged on Securing), fail, overrun (Fatigue + carried grogs destroyed + World point), withdraw; attempt cleanup discards invoked Plans.
- [x] Anchor attempts: declared from a face-up creature, clean-match success breaks powers/removes specialists/grogs.
- [x] **Compulsory chain** (NIGHT-070/CRE-060..071): Drive trigger vocabulary derived from power data; drive fires once per cycle on the recorded event; reveal + Strain; break at 3 with retreat/cancel pending intervention; chain hooks at Intel reveal, Reconnoitre, Plan invocation, committed contributions and base Cast. Tested with drive-on-Force, Strain-3 break/retreat and break-cancels-intervention.
- [x] **Day-only Plan effects** (M3 start): create/enhance/gain holdings, draw/discard, reveals, Supplies, move power, move Plan — 7 Troupe + 4 World Day cards executable.
- [ ] Full card-effect engine (M3) — Night/Challenge effect catalogue, attachments, remaining card families.
- [ ] Reply cancellation/negation/prevention cards beyond basic parser; World Plan/hand Plan complete effect coverage (M3).
- [x] **Recovery pipeline** (AFT-240..260/CORE-025): interactive `PlaceReservedPermanents` (World, one batch, capacity-checked) and `RecoveryPlanDestinations` (both seats, secret then revealed), held between Dawn arrivals and resets; moves unbound Plans placed/unbound with public destination reveal.
- [x] **Unique powers and copy replacement**: summoning a named power from play/reserve into a freeing slot keeps Strain/broken/markers/face; Deploy-onto-own-token-copy replaces the copy while preserving state; duplicate named power elsewhere is rejected.
- [ ] Attachments lifecycle/cleanup matrix; Reconnoitre/Regroup Reply windows.
- [x] **Hot-seat dev table** (`apps/web/public/index.html`): create/join/start, dual-seat WebSocket connections, live board (Situations/zones/power/support/holding/seals/attachments), player resources/scores/hands, legal-command list, event log, setup specialist placement, quick-command presets and raw JSON command sender for every engine command.
- [x] **Executable vector harness:** registry + Playwright client suite now bind **202/270 vectors** (51 core, 47 creature, 54 aftermath, 50 client) — 75%; `npm run vectors:coverage` regenerates `systems/testing/VECTOR-COVERAGE.md`. Clean-anchor no-retreat bug found and fixed by CRE-V11.

## M3 — card-effect engine — **STARTED**

- [x] Generic Day-only Plan executor (`effects.ts`): create/enhance/gain holdings, draw/discard, ordered reveals, adjust Supplies, move power, move prepared Plan, choice enhancements.
- [x] `PlayDayPlan` command wired Payment/action, hand→discard, error atomicity; 7 Troupe + 4 World Day-only cards executable.
- [x] **Night/Challenge effect catalogue (core):** Stun at step 4, suppress-contribution (person/carried item), restrict-assistant, remote contain-Strain, Night Supply loss/gain, full forced-choice option application (raise/reduce clause, Supplies, advance Situation + arrivals), Prevent and Negate, Counter-Magic suppression, Reply cancellation (`The Answer Already Sent`) and clause satisfaction (`The Last Contingency`).
- [x] **Attachments & passives:** attach deployment for creature/Situation hosts, host-tracking and cleanup on host removal/departure; Paid in Advance (host intervention Cheap 1), Standing Arrangements (zone grog interventions Cheap 1), Trick Cane (Potent 2 raises printed +1), Writ of Personal Attendance (Barred tools at Approach). Attachment-aware intervention pricing and barred-tool allocation checks.
- [x] **Price modifiers & profiles:** specialist printed/effective intervention payments, Loud Alderman recruit discount at Common Opinion, holding upgrade aggregation into hired grog capabilities.
- [x] **Willing Hand** capability choice recorded at Hire; **Covenant Workbench** makes tool deployment Cheap 1; **hand-Plan Night rules** (printed cost + Costly 1, once per Night).
- [x] Lucky Stranger once-per-game card point; existing grogs benefit from holding Enhancements; Secure departure destroys World holdings (departure teardown bug fixed to include the holding slot).
- [x] Raise-type requirement parsing fixed (raise vs add); raise-choice validation; Standing Arrangements host restriction; Disperse detaches attachments from hosts. INTEL-V12/V13 and raise-focused unit test.
- [x] Overrun/withdrawn due-target capture fixed; same-type holding upgrades aggregate into grog profiles at max levels; vectors for overrun capture/scoring, cap exclusions, secured reward at full covenant, profile aggregation, visibility and opening-specialist capacity.
- [x] RecoveryDue emits once across multiple departures; vectors for data gates (validator/Quick Reference/glossary/stale terms), recovery multiplicity, sacrifice excess and reward-follows-sacrifice, end checks (step-8 skip, higher-total win, draw).
- [x] Core/Night ending vectors: second Dawn refill, refill-stop, final-position no-arrival, Prevent/Negate last-beat overruns, Counter-Magic suppression, forced-choice persistence after cancellation, last-beat Regroup overrun.
- [x] Aftermath remainder vectors: reward placement, zero-point conclusions, ineligible Holds, cap+Hold maximality, tenth-cycle end, secure/non-secure teardown (incl. departure power reveal fix), recovery R1/R2/R3.
- [x] Stun leader-target guard; vectors for Drive reveal/break, hidden-vs-public entry, Stun assistant boundaries, forced-choice-before-Reply, Potent+Cheap payment and keyword data contract.
- [x] Grog Hire stores the printed profile and aggregates Enhancements dynamically (so removed holdings stop contributing); anchor/Intel/Stun/illegal-cost/recovery vectors; holding/Intel data contracts.
- [x] Anchor own-Drive double-break fixed; Training capability-choice parsing fixed; vectors for anchor-Drive, specialist persistence, mid-stage break, Training, arrival kinds, reveal costs and Ethereal algorithm.
- [ ] Remaining board-wide Cheap/Costly sources.
- [ ] Effect-primitive coverage report + tests per card family.

## M4 — multiplayer hardening — **STARTED**

- [x] Durable tables: JSON events/state reloaded on server start (configurable data dir).
- [x] Reconnect/state endpoint: `GET /api/tables/:id/state?token=` returns projection + legal commands.
- [x] Replay endpoint: `GET /api/tables/:id/replay?token=` returns per-viewer filtered events + final projection.
- [x] Opt-in spectators: table config, `POST /spectate`, observer WebSocket welcome/events with public-only projection and rejected commands.
- [x] Server test suite covers state/replay auth, spectator projection/command rejection and restart persistence (84 tests total).
- [x] **Turn timers:** optional per-table `timerSeconds`; server schedules deadlines, broadcasts `deadlineAt`, and auto-submits non-inventive defaults (setup Finish, Day Pass, Dusk decline/discard, Night window defaults, Aftermath end/discharge decisions, Dawn refill/recovery). Client shows a countdown.
- [x] **Automatic client reconnect:** WebSocket reconnect with exponential backoff, welcome snapshot resync, read-only offline banner, test hook for deterministic reconnect tests.
- [x] **Hot-seat privacy cover:** initial and per-switch “Pass the device” gate renders no board in the DOM until the current seat reveals; manual Hide board.
- [x] **Seat reclaim:** per-seat reclaim codes issued at create/join and a `POST /reclaim` endpoint restoring the seat token; persisted tables backfill codes. No expiry yet.
- [x] **Card-coverage gate:** automated test asserts every card primitive is known, only Situation panels are bespoke, every card has a behaviour mapping, and family contracts are present.
- [x] **Command integrity:** server deduplicates WebSocket `commandId`s (no double effects) and rejects stale `expectedSeq` with a resync snapshot; the client sends both on every command.
- [ ] Seat-token expiry, async/multi-device support.

## M5 — production React client — **STARTED**

- [x] Vite + React TS app in `apps/web` (`npm run dev:web`, `npm run build:web`).
- [x] Lobby: create table, join by invite, spectate; localStorage session/resume.
- [x] Live game shell over WebSocket: reconnect snapshot, state/legal/event updates, leave.
- [x] Board: players/resources/scores, Situations with power/support/holding/seals/Intel/attachments, raw-state inspector, event log.
- [x] Command UI: setup specialists, Dawn refill/recovery, Day basics, Dusk discard/commit/decline, Night actions and Challenge step panels (Intel, intervention, forced choice, Reply, allocation, outcome), Aftermath discharge, end screen, advanced JSON command console.
- [x] Server serves the built client at `/` with `/dev` retaining the plain dev table; CI builds the client.
- [x] Card database endpoint (`/api/data`) and client card/situation name resolution.
- [x] Richer Day actions in client: play/prepare/deploy hand cards with smart choices, Hire, Recruit, Steer, Introduce, Seal, Reconnoitre/Rest/Distil, contain/demobilise; Work an Anchor at Night.
- [x] **Hot-seat mode** in the production client: create both seats on one device, seat-view switcher with per-seat projections (each hand stays private in the DOM), start/play both sides.
- [x] **Client intervention choice forms:** named Stun/suppression/restriction targets, remote containment power, forced-advance Situation, and capability-to-raise selectors wired to `DeclareIntervention.choices`.
- [ ] Visual polish/UX spec fidelity, replay viewer, reconnect/replay UI states, accessibility/tablet pass.
- [x] **Playwright client suite:** desktop + tablet projects run create/join/start, setup specialist, first Day, Gain Supplies, two-pass Dusk, localStorage reconnect, invalid invite, keyboard labelling, spectator public-only board and replay viewer (50 CLIENT-UX-VEC IDs bound: seats/privacy, illegal-command UX, keyboard Day flow, live alerts, spectator, replay, hot-seat cover, timers, reconnect (day and mid-Challenge), phone loop).
- [x] **Client polish:** replay modal, spectator-enabled table creation, connection-lost reconnect banner, turn indicator, aria-live errors, focus-visible styling and labelled controls.

## Next: M2 continued — Night/Challenge

Cycle controller (Dawn stages, Day actions/pass, Dusk discard/Intel/commit, Night beats, Challenge 1→7, Aftermath 1→8), vector harness bound to `systems/testing/vectors/core-loop.md`, and the hot-seat dev UI.


## Code-quality audit (2026-11-03)

- [x] **P0 hardening round 1** — see `systems/AUDIT-FIX-LOG.md`: WS crash guard, seed/invite leaks, setup authority, Ping, atomic persistence, attachment isolation, Negate purity, duplicate Add-X fallback, Stun/Dispere guards, projection redaction fixes, Withdraw contradiction. Suite 246 green.
- [x] **Per-copy cards round 1** — hand removal and discards remove one copy; prepared Plans have instance ids; duplicate Deploy/Prepare/Discard tests. Full deck/discard identity and host-stored attachments remain.
- [x] **Requirement model round 1** — source summing, clause merge/raise, World-grog raise, seal route openness, cancellation/suppression semantics, anchor local target and grog pairs, Complicate choice. Tests in `hardening.test.ts`.
- [x] **Windows/hand Reply/World Plan reveals:** location and window-kind checks for prepared Plans; Troupe hand Reply at printed cost; Intel/reveal effects can expose World prepared Plans.
- [x] **Client playability round 1:** Night Reply prompt (prepared/hand), World Dusk discard, acting-seat control gating, hot-seat projection fix, card body text and route requirement display; e2e added.
- [x] **Card/effect interpreter round 1:** five formerly inert cards are parsed/usable (choice raises, replace, exchange); Gossip add-and-reduce, Potent, Preparations upgrade, suppression preconditions and named Plan reveal fixed; client forms added.
- [x] **Rules medium batch:** Hire control, Enhance profile levels, create-name check, hidden Dusk discards, World Plan unbinding, first-summon wins, Relocate attachment following, Prevent effort release, Regroup/Stun fixes, satisfied-clause concession, Workshop Drive, attachment cleanup, projection event sanitization.
- [x] **Printed windows/reward placement:** stage/capability window preconditions checked for Plans and sources; World reward placement must fill free zones before reserve and cannot duplicate a zone.
- [x] **Client composers/logs/docs:** Intel/Reclaim/Relocate/Disperse/World-Hire/Seal/Introduce/World-hand-Plan/Concede controls; readable log/replay/end screen; stale FEATURE/architecture/README/spec-gap claims corrected.
- [x] **Test-quality round 1:** removed tautologies/vacuous guards, added pinned rejection-code assertions for key vectors, strengthened attachment/raise/Potent tests.
- [x] **External-slot reservation and Boost target:** satisfy Replies reserve the external slot; Push/Vis can target a chosen contributor; client selector added.
- [x] **Worked-example acceptance tests:** Example 1 five-beat clean line, Example 3 seals across the tight threshold, Example 4 break-lifts-suppression.
- [x] **Example 4 Ethereal-cancel test** and full acceptance gate (typecheck, data, build, 273 tests, desktop/tablet/phone Playwright).
- [x] **Attachment host-follow + audit closure:** non-Secure departure keeps host-held attachments for recovery, Secure discards them; final gate green (275 tests, desktop/tablet 21/21, phone 2/2).
- [ ] Residual non-blocking: full deck/discard instance identity, Unique reserve edge, a few Example 4 sub-scenarios, spectator/mobile depth, human playtest.
- [x] **Audit round 2 (independent re-review, branch `audit-fixes-2`):** server crash/leak/timer fixes (DEC-GAME-07/08), hidden-information leaks closed with a play-driven invariant suite, requirement model / printed windows / card effects (DEC-ENGINE-05..10), remaining rules + truthful `legalCommands` + worked Examples 1–4 through `reduce` (DEC-ENGINE-11..18), client phase panels and composers, web `.tsx` typecheck, and test/doc truthfulness (mandatory rejection codes, no silent fixture guards, pure data validator, protocol v0.2). Several round-1 "fixed" claims were found false — see `AUDIT-FIX-LOG.md` → "Audit round 2".
- [x] **Audit round 3 (external review `CODE-REVIEW.md` triaged, branch `audit-fixes-2`):** server survives malformed requests and validates data at startup; executed-test vector coverage (client IDs only from test titles in CI-run projects — 190/270, down from the comment-counted 204/270), data drift check, 56-check validator and python validator in CI; malformed commands rejected before `reduce`; hot-seat cover hardening, one-in-flight commands and safe reconnect resend (STALE auto-retry deliberately not done); CI runs desktop, tablet and phone Playwright; a single-copy Dusk `revealedHand` leak fixed (`4f79012`). See `AUDIT-FIX-LOG.md` → "Audit round 3".

## Language consolidation audit

- [x] Full-document terminology audit written to `systems/language-consolidation.md`: structural duplication (both manuals share 100% of normative sections), same-word/different-concept collisions, synonym clusters, undefined terms, canonical ladders and a P0–P2 consolidation plan.
- [ ] Editorial decisions in §8 and application of the canonical vocabulary (not started; language only, no rules changes).

## Release gate (RC1.0 web framework)

Re-measured on branch `r5-data` at `700ec6b` (round 5 data/tooling, 2026-11-04). Earlier figures in this log (234/246/…/275/530/601 tests, 28+1 Playwright, 18/18 or 21/21 Playwright, 202/270 or 204/270 vectors) are historical snapshots of their round; the vector figures before round 3 counted comment-only client tags.

- `npm run typecheck` — clean (packages, server, `apps/web` `.tsx` via `apps/web/tsconfig.json`, `e2e`, the Playwright config and `scripts`).
- `npm run validate:data` — **64/64** checks against canonical `systems/data` (`packages/data/src/validate.ts` is a pure module; the CLI is `validate-cli.ts`; counts are derived from the card entries and cross-checked against `meta.counts`).
- `python3 systems/data/tools/validate.py` — **68/68** (run in CI; it was 60/60 at `4f79012`, earlier misquoted as 61); `npm run schema:primitives -- --check` — ok; `node scripts/sync-data.mjs --check` — ok (no drift between `systems/data` and `packages/data`; run in CI).
- `npm run build:web` — ok (built once, reused by the e2e run via `E2E_PREBUILT=1`, as in CI). `apps/web/dist` is a build output and is not tracked.
- `npm test` — **952/952** across 28 files (engine 545, data 138, server 53, web 207, testkit 9).
- Playwright — desktop **29 passed + 1 seed-conditional skip**, tablet **30/30**, phone **3/3** in one invocation (`CI=1`, `failOnFlakyTests`, 7.8 min); CI runs all three projects.
- Vector coverage — `npm run vectors:coverage -- --check` → `systems/testing/VECTOR-COVERAGE.md`: **190/270, 70%** (core 54/58, creatures-holdings 47/52, aftermath 55/57, client 34/103). Engine vectors count when bound in the vector registry; client vectors count only when the ID is in the title of a test in a CI-run Playwright project (comment tags do not count — the old 204/270 did count them).
- Feature-complete declaration and residual non-blocking gaps: `systems/FEATURE-COMPLETENESS.md`; audit status: `systems/AUDIT-FIX-LOG.md`.
