# Enhancement roadmap (2026-11-04, main @ 07117d2)

This roadmap supersedes the sequencing in `ENHANCEMENTS-2026-11.md`, which is kept for its evidence. Sources: that plan, `CODE-REVIEW-2.md` §6 and the `review2/*.md` roadmaps, the "not done" lists in `AUDIT-FIX-LOG.md` rounds 3–5, and the UX spec (`client/ux-spec.md`). Bugs are out of scope here. Everything below is either an enhancement or a recorded deferral.

**Effort scale:** S ≤ ½ day · M ≤ 2 days · L ≤ 1 week · XL > 1 week. Estimates assume one engineer, or one agent plus an independent reviewer, which is how rounds 3–5 were run.

**How to read an item.** Each item has six parts:

| Part | What it covers |
|---|---|
| Goal | Why it matters |
| Scope | What is in and what is explicitly out |
| Design | A proposed approach; the implementer may improve it but must keep the invariants named |
| Done when | Testable acceptance criteria |
| Risks | What could go wrong |
| Breakdown | The effort split into tasks |

---

## 0. Where we are

**Done.** All defects from both external reviews and audit rounds 1–5 are fixed. Sprint 1 also landed:

- readable board, crew strip, hand tiles and phone tabs;
- a command log with table versioning;
- deployability: Docker, heartbeat, fsync and `.bak`;
- the testkit with an invariant fuzzer;
- per-parameter legal gating, where `legalCommands` exposes `input.payloads/rejected/dims`;
- closed effect-payload validation in both validators.

Gates on `main`:

| Gate | Result |
|---|---|
| Unit tests | 1,008 |
| Playwright | 67 tests across desktop, tablet and phone (2 seed-dependent skips) |
| Vector coverage | 189/270; client 33/103 |

**Deciding fact.** The engine, server and tooling are now ahead of the player experience, and nobody outside the dev loop has played a full game. The plan therefore builds toward a **human playtest** and uses its results to choose between the large Phase 4 investments.

**Shape of the plan**

```
Phase 1 (learnable first game) ──► Playtest ──► Phase 4 choice (async play │ tutorial │ AI)
Phase 2 (foundations) ── runs alongside, no UI dependency ──► unlocks F4/F5-dependent features
Phase 3 (platform) ── only when hosting goes beyond a trusted group
Q items ── whenever a sprint has slack
```

---

## Phase 1: make a first game learnable (before the playtest)

| # | Item | Effort | Reclaims |
|---|---|---|---|
| P1 | Guided Challenge wizard | L | VEC-96 |
| P2 | Rules help and glossary | M | – |
| P3 | Board target-picking and sticky phone HUD | M | VEC-100 |
| P4 | Event-log richness | S–M | UX-LOG-01/02/04, UX-TIMER-04 |
| P5 | Confirm step for irreversible actions | S | – |
| P6 | Deterministic e2e seeds | S | removes 2 skips |
| P7 | Aftermath stepper and scoring panel polish | M | UX-AFTER-01..05, UX-SCORE-01..06 |

### P1 — Guided Challenge wizard (L)

**Goal.** The Night Challenge is the core of the game: seven steps with alternating ownership, frozen elements and costs that can't be refunded. Today it renders as a compact panel in `apps/web/src/game/panels/NightPanel.tsx` (371 lines). The UX spec already defines the target in §12 (UX-CHAL-01..16).

**Scope.**
- **In:** a stepper shell for both Challenge and Work-an-anchor. It shows:
  - per-step ownership badges and a persistent "declared / frozen / paid so far" strip;
  - a per-clause met/unmet meter;
  - per-step composers for 1, 1b, 2, 2b, 3, 5 and 7, with read-only panels for 4 and 6;
  - early-end panels for Prevent and Negate;
  - a locked-package view after the freeze.
- **In:** focus moves to the step heading when the step changes (VEC-96).
- **Out:** animations and an outcome preview (that is D5).

**Design.**
- New `apps/web/src/game/wizard/` folder with `ChallengeWizard.tsx`, one `Step*.tsx` per step and `wizardModel.ts`. `wizardModel.ts` holds pure selectors over the projected state: the current step, owner, frozen package and paid costs.
- **The one hard rule: every number comes from the engine.**
  - The met/unmet meter reads `pending.attempt.requirements` (recomputed by the engine at step 5) and the frozen `SourcesAllocated`.
  - Prices and eligibility come from `legalCommands` descriptors: `input.prices` for hand Plans and `input.payloads/rejected` for allocations.
  - The client never computes a requirement level or price itself.
- **Step 5 allocation table:**
  - leader capability: matching capabilities plus "contributes nothing";
  - assistant and assistant capability: from `assistantCapabilities`;
  - external: from `externalCapabilities`;
  - boost.
  
  Each cell's options are the legal payload values, and a disabled cell shows `rejected[].reason`.
- If the step-5 preview ("this package meets Lore 3") needs the engine, add a pure `previewAllocation(state, payload)` export in `legal.ts` that returns the per-clause totals from a dry run. It is actor-only, so it reveals nothing new.
- **UX-CHAL-03 "engine resolving" state.** The wizard renders from the last state frame only. While a command is in flight (`hooks.ts` one-in-flight slot), the step body shows "Resolving…" and the controls are disabled.
- Keep `NightPanel.tsx` for the Night action menu (Challenge, Work anchor, Reconnoitre, Regroup, Withdraw). It opens the wizard when `pending.attempt` exists.

**Done when.**
- Every row of UX-CHAL-01..16 is implemented or explicitly deferred in AUDIT-FIX-LOG.
- New Playwright tests:
  - a full Challenge from declare to clear;
  - a Challenge with an intervention and a Reply;
  - a Prevent early end;
  - an anchor attempt;
  - keyboard-only completion with focus on each step heading (reclaim **CLIENT-UX-VEC-96** and raise the client floor to 34).
- A unit test checks that `wizardModel` agrees with the engine on owner and step for every Challenge state in a 14-seed walk, using testkit `walk()` and `project()`.
- No client-side arithmetic on requirement levels or prices. A grep-based lint in `gate.test.ts` fails on `level +` or `cost +` patterns in `wizard/`.

**Risks.**
- **Hidden-info regressions.** The World's intervention list shows face-down power or specialist entries; their labels must come from the projected state only. Extend the `hidden-info.test.ts` DOM sweep to the wizard.
- **Phone layout.** Seven steps don't fit across a phone screen. Use a compact "Step 3 of 7" header with a dropdown rail.

**Breakdown.**

| Task | Effort |
|---|---|
| Shell, step model and strip | 1 d |
| Steps 1, 1b and 2 | 1 d |
| Steps 2b, 3 and 4 | 0.5 d |
| Step 5 table | 1 d |
| Steps 6–7, concede/fail and early ends | 0.5 d |
| Accessibility and focus | 0.5 d |
| e2e tests | 1 d |

### P2 — Rules help and glossary (M)

**Goal.** Players can answer "why can't I…?" and "what is Tight?" without leaving the table.

**Scope.**
- **In:**
  - a rules drawer (UI-46) with chapter and section navigation;
  - contextual `?` buttons per phase panel and wizard step;
  - keyword popovers for Tight, Seal, Strain, Hold, Overdrive, Ethereal, Unique, Cheap/Costly, Drive and similar terms;
  - disabled-control reasons that link to the rule they cite.
- **Out:** a full manual reader with search (later), and any rules text that isn't in `manual.md`.

**Design.**
- **Build step.** A script, `scripts/build-rules.mjs`, extracts `manual.md` chapters 1–13 and the glossary into `apps/web/src/rules/rules.json` at build time. The extract is keyed by heading anchor and records the source line ranges. Run it in `build:web`.
- **CI check.** CI checks that the generated file is current (`--check`), in the same way as `sync-data`.
- **Glossary.** Built from the canonical lexicon in `systems-analysis.md` §9.2. Each term carries a short definition plus a link to the chapter anchor. Glossary text must quote or paraphrase only text present in a chapter (the CLAUDE.md editing rule).
- **Error-to-rule mapping.** Engine rejection messages already carry rule-specific text. Add an optional `rule?: string` anchor to the `legalCommands` disabled reason and to `CommandError` where one is known. Start with the 20 most common rejections, measured from bot walks with `walk().stats`.

**Done when.**
- The drawer opens from every panel, and Esc returns focus.
- Every glossary term resolves to an anchor that exists.
- The `build-rules --check` gate runs in CI.
- At least 20 rejection reasons link to a rule.
- A unit test checks that every `rule` anchor exists in `rules.json`.

**Risks.**
- Drift between `manual.md` and the extract. Mitigated by the CI check.
- Size: the manual is about 2,600 lines, so lazy-load the drawer chunk.

**Breakdown.**

| Task | Effort |
|---|---|
| Extractor and check | 0.5 d |
| Drawer UI | 0.5 d |
| Glossary popovers | 0.5 d |
| Rejection anchors and tests | 0.5 d |

### P3 — Board target-picking and sticky phone HUD (M)

**Goal.** Choose targets by tapping the board instead of using dropdowns. This is essential on phones and part of CLIENT-UX-VEC-100.

**Scope.**
- **In:**
  - a "picking mode" that highlights legal targets (Situations, pieces, routes, crew) for the active composer and dims illegal ones with a reason on hover or long-press;
  - a sticky phase HUD and a sticky confirm bar on phones;
  - bottom-sheet composers below 600 px.
- **Out:** drag-and-drop.

**Design.**
- The composer declares its pending parameter, for example `{ dim: 'situationId' }`.
- `Board.tsx` and the crew strip read the legal values for that dimension from `input.payloads` (already per-parameter since round 5) and render each as legal, illegal-with-reason or irrelevant.
- A tap sets the parameter, and the dropdown stays in sync because both use one composer state.
- **Keyboard parity:** in picking mode, arrow keys move between legal targets.

**Done when.**
- On a 390×844 viewport, Playwright passes with no horizontal scroll, ≥44 px targets, an auto-expanding decision panel and a sticky HUD, choosing a target by tapping the board. This reclaims **CLIENT-UX-VEC-100**, raising the floor to 35 together with P1.
- A unit test checks that the highlighted set equals the legal values of `input.payloads` for every descriptor dimension in a walk sample.

**Risks.**
- When `payloadsComplete` is false (the 240-probe budget runs out), unprobed values must render as "unknown", not "illegal". The gate already behaves this way after D1/D2 in round 5; the board must follow the same rule.

**Breakdown.**

| Task | Effort |
|---|---|
| Picking-mode state and highlights | 1 d |
| Phone sheet and sticky bars | 0.5 d |
| Keyboard parity and tests | 0.5 d |

### P4 — Event-log richness (S–M)

**Goal.** The log becomes the game's narrative and a debugging aid (UX-LOG-01/02/04, UX-TIMER-04, UI-38).

**Scope.**
- **In:**
  - a server timestamp per event;
  - grouping by cycle, phase and beat;
  - actor and visibility badges ("private to you");
  - filters for cycle, phase, actor, family, "only mine" and text;
  - a timeout marker for timer-sourced commands;
  - an event detail popover with state deltas;
  - card and place names everywhere.
- **Out:** an export button; that comes with the D2 replay.

**Design.**
- The server already stores `at` per command. Add `at` to outbound events in `broadcast()`, the same value for every event a command produced, and record the `source` (`player` or `timer`).
- `describe.ts` already covers all emitted types. Add a `family` field, a `phaseTag` and an optional `delta` (for example Supplies 7 → 5, computed from consecutive projected states the client already holds).
- A visibility badge is shown when `event.visibility` names only the viewer.

**Done when.**
- A timeout produces a visible "auto-declined (timer)" entry.
- The filters work, with a unit test for each.
- Playwright checks the grouping headers and one delta.
- No hidden information appears: the `hidden-info` sweep covers the new fields.

**Breakdown.**

| Task | Effort |
|---|---|
| Server `at`/`source` | 0.25 d |
| `describe` metadata | 0.5 d |
| UI grouping and filters | 0.75 d |
| Detail popover | 0.5 d |

### P5 — Confirm step for irreversible actions (S)

**Goal.** Undo is impossible: the rules make declarations and payments final. This is the rules-safe form of undo.

**Scope.** Confirm before:
- Dusk discards;
- a Challenge declaration (step 1);
- an intervention or Reply that pays Supplies;
- Pay & freeze (step 5);
- concede or fail (step 7);
- sacrifice (Aftermath step 6);
- Concede match.

There is also a per-device "don't ask again for routine actions" option. It never applies to Concede match.

**Design.** A `ConfirmBar` component inside the composer, not a modal, so hot-seat Hide & pass stays reachable. It summarises the payload in words using `describe.ts` helpers and the engine's `input.prices`.

**Done when.**
- Each listed action needs two activations.
- Keyboard confirm works.
- e2e tests are updated (helpers click through the confirm).

### P6 — Deterministic e2e seeds (S)

**Goal.** Remove the two seed-dependent skips ("World can Deploy a power from hand face down") so the test always runs.

**Design.**
- The server already accepts a test seed on `/start` when `ALLOW_TEST_SEED=1`, and `playwright.config.ts` sets it.
- Add `scripts/find-seed.ts`, which uses testkit `walk()` to find a seed whose World opening hand holds a deployable power, and pin it in the spec.
- A unit test re-checks that the pinned seed still has the property, so an engine or data change that breaks it fails loudly in `npm test`, not silently in e2e.

**Done when.** The CI-mode run reports 67 passed and 0 skipped.

### P7 — Aftermath stepper and scoring panel polish (M)

**Goal.** Aftermath decides the score. UX-AFTER-01..05 and the UX-SCORE ledger are only partly rendered today (`AftermathPanel.tsx`, 107 lines).

**Scope.**
- A progress rail for steps 1–8.
- Step 5 cap selection with a running total and the rule "as close to 4 as whole awards allow".
- Step 6 sacrifice count.
- A score panel with a "why" breakdown.
- End-check messages.

**Design.** Options come from the Aftermath descriptors in `legalCommands`, which already list the open decisions. The `scorePreview` totals come from engine events (`PointsAwarded`, `SituationIncomeCapped`), not client arithmetic.

**Done when.**
- Playwright drives a full Aftermath with a cap choice and a sacrifice.
- A unit test checks that the score panel totals equal `players.*.score` over a walk.

---

## Playtest (Q6) — protocol

- **Who:** two to four sessions, each with two people new to the game plus one observer from the project. Run at least one hot-seat session and one session on two devices over the network.
- **Setup:**
  - Deploy the current `main` with Docker behind TLS.
  - Create the first session's table with the turn timer off (0), and one later session with a 120 s timer.
  - Give players Manual 2 and the in-app help only.
- **Record:**
  - the time to finish the first cycle and the full game;
  - every stall longer than 30 s, with its phase and step, and what the player was looking for;
  - every rules question, and whether the in-app help answered it;
  - perceived balance (who won, and whether it felt fair);
  - any desync, crash, reconnect or rejected command (server logs plus the browser console);
  - a five-question exit survey: clarity, fun, length, "would play again", and "would play remotely or async".
- **Output:** `systems/PLAYTEST-1.md`, with findings triaged into bug, UX, rules-clarity and balance. Bugs and UX blockers are fixed before Phase 4 starts.
- **Decision rule for Phase 4:**

| What the playtest shows | Start with |
|---|---|
| Players want to play remotely or across days | H2 → D1 (async play) |
| Players struggle to learn | D3 (tutorial) |
| Players want solo practice | F4/F5 → D4 (AI) |

---

## Phase 2: foundations that remove whole bug classes

| # | Item | Effort | Depends on |
|---|---|---|---|
| F1 | Contract invariants v2 | S–M | – |
| F2 | `@rc1/protocol` with a typed event registry | M | – |
| F3 | Typed effect-primitive registry | L | F2 helps |
| F4 | Single legality predicate and move generator | L | F2, F3 |
| F5 | Event log out of `GameState` | M | – |
| F6 | Split `phases.ts`/`challenge.ts` by domain | L | F1, F4 |
| F7 | Mutation testing | L | – |

### F1 — Contract invariants v2 (S–M)

**Goal.** Make "the tests passed" mean more. Round 5 showed invariants catch what reviewers otherwise find by hand: six of the seven engine findings would have been caught.

**Scope and design.**

1. **Accepted ⇒ listed.** In `checkInvariants` (`packages/testkit/src/invariants.ts`), assert that every command `walk()` gets accepted is covered by an enabled `legalCommands` descriptor whose `input.payloads` (when complete) contain it. Part of this exists in `legal-commands.test.ts`; promote it to an invariant run on every walk.
2. **Vector assertion floor 2.**
   - Raise the floor in `vector-harness.test.ts` from 1 to 2.
   - Strengthen the 28 vectors that make a single assertion. Each needs at least one state assertion and one event assertion.
   - Add a direct-mutation allowlist: 41 vectors mutate state before acting, and each must give a reason.
3. **Bind the 11 unbound engine vectors** (acceptance gate 2 in `systems/testing/acceptance.md`; listed in `VECTOR-COVERAGE.md`).
4. **Projection invariants.**
   - `project(s, seat)` is idempotent.
   - `project` never contains a key not reachable from the public schema. This runs over the walk too.

**Done when.**
- All four are green.
- Engine vectors are bound 58/58 core, 52/52 creatures-holdings and 57/57 aftermath, or each remaining gap carries an allowlist reason.
- The invariant test runs in under 20 s.

**Breakdown.**

| Task | Effort |
|---|---|
| Accepted ⇒ listed (1) | 0.5 d |
| Assertion floor (2) | 1 d |
| Unbound vectors (3) | 0.5 d |
| Projection invariants (4) | 0.5 d |

### F2 — `@rc1/protocol` with a typed event registry (M)

**Goal.** A single source of truth for the wire: commands, events, frames and legal descriptors. Today:

- the engine owns the types, the server re-imports them, and the client is about 190 `any`s;
- event payload shapes have drifted (ENG-18);
- redaction is a deny-list (L-11).

**Design.**

1. **New package `packages/protocol`.**
   - It holds `Command` (moved from the engine's `types.ts`), `GameEvent<T>`, `ServerFrame`/`ClientFrame`, `LegalDescriptor` and `ErrorCode`.
   - The engine re-exports these for compatibility.
2. **Event registry.** `events.ts` maps each event type to its payload shape, a default visibility and a `redact` rule, for example `{ type: 'CardDrawn', payload: { cardId: 'hidden-to-others' } }`. The registry drives:
   - (a) TypeScript types via mapped types;
   - (b) a runtime conformance check in `checkInvariants` (every emitted event's payload matches the registry);
   - (c) the `protocol.md` §3 tables, generated by `scripts/gen-protocol-docs.mjs` with a `--check` mode in CI;
   - (d) exhaustiveness in `describe.ts` (`satisfies Record<EventType, …>`).
3. **Client types.** The client imports the protocol types, and `AnyState` is replaced by `ProjectedState`. Fix the type errors file by file, following the client file order in `apps/web/src/game`.

**Done when.**
- Client `any` count is under 20, counted with a grep in CI that ratchets downward.
- Every emitted event type is registered, and the conformance invariant is green.
- The protocol docs are generated and checked in CI.

**Risks.**
- **Churn.** It touches every client file, so land it in three commits: types moved; registry plus conformance; client typing.
- **Payload drift.** Fixing it changes event payloads, which changes the replay hash only if events live in the hashed state, and they do until F5. Expect existing tables to turn legacy, so deploy between games.

**Breakdown.**

| Task | Effort |
|---|---|
| Package and moves | 0.5 d |
| Registry and conformance | 1 d |
| Docs generator | 0.25 d |
| Client typing | 1–1.5 d |

### F3 — Typed effect-primitive registry (L)

**Goal.** Close the loop between card data and engine behaviour. Round 5 made payloads closed (`packages/data/src/primitives.ts`). But the engine still dispatches some effects by card name (`rulesName`; about 900 lines across `challenge.ts`, `phases.ts` and `effects.ts`), and `SUPPORTED`/`ENGINE_READS` in `card-coverage.test.ts` are hand-maintained.

**Design.**

1. **Handler registry.** `packages/engine/src/effects/registry.ts` exports `HANDLERS: { [T in PrimitiveType]: Handler<PayloadOf<T>> }`. `PayloadOf<T>` is generated from `primitives.ts`, so a payload key the handler doesn't read is a type error in one direction and a coverage-test failure in the other.
2. **Card coverage derived from the registry.** `card-coverage.test.ts` builds `SUPPORTED` from `Object.keys(HANDLERS)` and `ENGINE_READS` from handler metadata.
3. **Per-card smoke test.** For each of the 145 definitions, build a minimal fixture where the card's window is open, invoke it, and assert at least one event from its declared primitives. This catches "inert card" regressions.
4. **Migrate the name-dispatched cards to primitives one family at a time:**
   - World powers, including the 7 prose-regex Drives;
   - Plans;
   - specialists;
   - holdings.

   Each migration commit must leave the walk and replay hashes unchanged for unaffected seeds (golden-replay test from F1).

**Done when.**
- `rulesName` dispatch is under 10 sites, each with a documented reason.
- The per-card smoke test covers 145/145.
- `SUPPORTED` and `ENGINE_READS` are derived, not hand-maintained.

**Risks.** Behaviour change during migration. Mitigation: golden replays of 40 seeded bot games pinned before the migration, and every commit must keep them identical unless the change is an intended rules fix with a DEC entry.

**Breakdown.**

| Task | Effort |
|---|---|
| Registry and types | 1 d |
| Derived coverage and smoke test | 1 d |
| Migrations | 2–3 d |

### F4 — Single legality predicate and move generator (L)

**Goal.** Today legality lives in `reduce` (authoritative), in `legalCommands` (dry-running candidates through `reduce`; 543 lines of candidate generators) and implicitly in client defaults. The dry-run design is correct but costs about 2 ms per seat per command, and the candidate generators are hand-written per command.

**Design.**
- Introduce a command registry: `{ type, candidates(state, seat), validate(state, seat, cmd) → ok | reason, apply(...) }`.
  - `reduce` dispatches through the registry.
  - `legalCommands` becomes `candidates` filtered by `validate`, so it no longer needs a full `reduce` clone.
  - The result is a complete move generator `moves(state, seat)`.
- Keep the dry-run as a test-time oracle: a property test that `validate` agrees with `reduce` on every candidate in walks.

**Done when.**
- The `legalCommands` p95 is under 0.5 ms.
- Move-generator completeness is shown by the "accepted ⇒ listed" invariant from F1, with no exceptions.
- The bots use `moves()`.

**Risks.** It is a large refactor of the reducer front door. Do it after F1, and migrate the command types one at a time behind the oracle.

**Breakdown.**

| Task | Effort |
|---|---|
| Registry skeleton and oracle | 1 d |
| Day and Dawn commands | 1 d |
| Night and Challenge | 1.5 d |
| Aftermath and setup | 1 d |
| Performance pass | 0.5 d |

### F5 — Event log out of `GameState` (M)

**Goal.** The event log is about 83% of the end-game state (56.8 KB). `structuredClone` per command costs about 0.7 ms with it and about 0.1 ms without. `project()` clones the whole state per viewer per command. This blocks the scrubber, the AI search and smaller WebSocket frames.

**Design.**
- Make `GameState.log` an append-only external structure. `reduce` returns `{ state, events }`, and the server or harness appends to the log.
- `replayHash` excludes the log. That is a deliberate hash change: bump `SPEC_VERSION`.
- Add a table **schemaVersion 3**. The loader migrates v2 by replaying, and on success writes v3. Tables that fail stay legacy.
- `project()` takes `(state, log, seat)` and returns the projected log incrementally.

**Done when.**
- Clone cost is under 0.15 ms at game end.
- Projected WebSocket frames shrink by at least 50%, measured with `review2/repros/lead-perf.ts`.
- v2 tables migrate in a test.
- The hidden-info suite stays green.

**Risks.** It touches every test that reads `state.log`; use testkit helpers to absorb that. It is a migration, so ship it between games.

**Breakdown.**

| Task | Effort |
|---|---|
| Engine API | 0.5 d |
| Server v3 and migration | 0.5 d |
| `project` | 0.5 d |
| Test fallout | 0.5 d |

### F6 — Split `phases.ts`/`challenge.ts` by domain (L)

**Goal.** Readability and safer edits. The two files are 1,457 and 1,465 lines.

**Design.**
- Split by domain:
  - `phases/` into `setup`, `dawn`, `day`, `dusk` and `aftermath`;
  - `challenge/` into `attempt`, `intervention`, `reply`, `allocation`, `cast`, `check` and `nightActions`.
- Use the F4 command registry as the seams.
- Pure moves only: no behaviour change, and golden replays stay identical.

**Done when.** No file is over 500 lines, golden replays are byte-identical, and coverage is unchanged.

**Prerequisites.** F1, and F4 (or at least the registry skeleton). Never as a single big-bang commit.

### F7 — Mutation testing (L)

**Goal.** Find untested rule branches without re-reading 5,000 lines of code.

**Design.**
- Run Stryker (`@stryker-mutator/core` with the vitest runner) on `packages/engine/src`, scoped per module, nightly or manually. It is too slow for every PR.
- Triage the surviving mutants into new vectors or invariants, and record the mutation score per module in `systems/testing/MUTATION.md`.

**Done when.** A baseline score is recorded for every module, the top 20 survivors are triaged, and a ratchet in a manual workflow keeps the score from dropping.

---

## Phase 3: platform, needed only beyond a trusted friend group

| # | Item | Effort |
|---|---|---|
| H1 | `TableStore` (append-only log, snapshots, lazy load) | M–L |
| H2 | Seat auth v2 | M |
| H3 | Observability | S–M |
| H4 | Remaining DoS limits and delta frames | S–M |
| H5 | Table lifecycle | S–M |
| H6 | Deploy hardening, part 2 | S |
| H7 | Multi-instance | XL (deferred) |

### H1 — `TableStore` (M–L)

**Goal.** Several problems stem from writing one JSON file per table:

- every command rewrites the whole record, which makes total write cost O(n²);
- boot parses every file;
- stale in-progress games replay before `/health` answers;
- there is no seam for SQLite or multi-instance later.

**Design.**
- A `TableStore` interface in `apps/server/src/store/`:

  ```
  meta(id)
  list()
  appendCommand(id, rec)
  snapshot(id, state, seq)
  load(id)
  archive(id)
  ```

- `FileTableStore` lays each table out as `data/<id>/`:
  - `meta.json`: seats, token hashes after H2, setup, config and verdict;
  - `log.jsonl`: one fsynced append per command;
  - `snapshot.json`: written every N = 25 commands and on disconnect, using temp + rename and a `.bak`.
- **Boot** reads only `meta.json`, which builds the index. A table body loads on first access into a bounded LRU (default 200).
- **Verification** replays from the last verified snapshot plus the log tail.
- **Read-compatibility** with schemaVersion 2: the old single-file format is migrated on first load.
- `index.ts` (1,296 lines) loses its persistence code to the store. That is also the first step of splitting the server file.

**Done when.**
- Per-command persistence cost is O(1) (benchmark: 500 commands, flat latency).
- Boot with 5,000 tables takes under 2 s to `/health`.
- v2 migration is tested.
- A crash during append is tested: a truncated last line is ignored with a log line.
- All server tests pass against `FileTableStore`, and a `MemoryTableStore` exists for tests.

**Risks.**
- **Data loss in migration.** Keep the v2 file as `<id>.v2.json` until a successful v3 load.
- **Concurrency on one table.** One process owns each table, so the in-memory lock is sufficient.

**Breakdown.**

| Task | Effort |
|---|---|
| Interface and memory store | 0.5 d |
| File store | 1.5 d |
| Migration | 0.5 d |
| LRU and lazy verify | 0.5 d |
| Tests and benchmark | 1 d |

### H2 — Seat auth v2 (M)

**Goal.** Today tokens and reclaim codes are stored in plaintext, sent in `?token=` URLs (which leak into logs and history), and never expire. This is a prerequisite for async play (D1).

**Design.**
- **Hashed secrets at rest.** Store `HMAC-SHA256(SECRET_KEY, token)` and the reclaim-code equivalent. `SECRET_KEY` comes from the environment; the server refuses to start without it unless `NODE_ENV=development`.
- **WebSocket tickets.** `POST /api/tables/:id/ticket` with `Authorization: Bearer <token>` returns a 60 s single-use ticket bound to the table and seat. The socket URL carries `?ticket=`.
- **REST** accepts `Authorization: Bearer`. `?token=` stays accepted for one release with a deprecation log, then is removed.
- **Expiry.**
  - Seat token: sliding 60-day expiry.
  - Reclaim code: 10 minutes, single use.
  - Spectator tokens: 7 days.
- **Client.** `net.ts` fetches a ticket before each `new WebSocket` and stores the token in `localStorage` as today. Hot-seat holds two tokens.

**Done when.**
- No plaintext secret is in table files, checked by a grep test over `DATA_DIR`.
- Tickets are single-use and expire, with tests.
- Bearer works on every token route.
- Old tables are migrated: their tokens are hashed on first load.

**Breakdown.**

| Task | Effort |
|---|---|
| Hashing and migration | 0.5 d |
| Tickets | 0.5 d |
| Bearer and deprecation | 0.25 d |
| Expiry | 0.25 d |
| Client | 0.5 d |

### H3 — Observability (S–M)

**Goal.** Today the server has no record of which commands were rejected, why a timer fired, or why authentication failed.

**Design.**
- **Structured logs.** One JSON line per event: `{ ts, level, evt, tableId, seat, ... }`. Events:
  - `command.accepted` and `command.rejected` with `{ type, code, ms }`;
  - `timer.armed`, `timer.fired` and `timer.default`;
  - `auth.fail`;
  - `ws.open`, `ws.close` with a code, and `ws.slow_consumer`;
  - `persist.fail` and `table.legacy`.
- `LOG_FORMAT=pretty` for development.
- **`/metrics`** in Prometheus text format, with no dependency: counters for the events above, gauges for live tables, open sockets and active timers, and histograms for command latency and frame size.
- **`/health`** reports `{ ok, uptime, buildHash, tables: { live, ended, legacy }, replaysAtBoot, activeTimers, lastPersistenceError }`.

**Done when.**
- Every event above is emitted in a test.
- `/metrics` parses with a Prometheus text-format regex test.
- DEPLOY.md shows a log query recipe.

### H4 — Remaining DoS limits and delta frames (S–M)

**Scope.**
- `server.maxConnections`.
- At most 3 sockets per seat and 20 per table.
- Per-token rate limits on `/state` and `/replay`, with ETag/304 on `/replay`.
- A cap on active tables per IP.
- **Optional:** delta frames, where an `events` frame carries only events plus `seq`, and the full state is sent on resync, phase change or request. This is protocol v0.3 and needs a client change in `hooks.ts`.

**Done when.** Each limit has a test, protocol.md is updated, and with delta frames enabled the mean frame is under 5 KB, measured with the `server-dos.ts` repro.

### H5 — Table lifecycle (S–M)

**Scope.**
- `DELETE /api/tables/:id`: a seat token can delete a lobby, finished or legacy table, which moves it to `archive/`.
- `TABLE_TTL_HOURS` (finished or legacy, default 720) and `LOBBY_TTL_HOURS` (unjoined, default 48).
- `MAX_TABLES`.
- A prune job at boot and hourly, with log lines.
- The development `DATA_DIR` defaults to `.dev-data/`, which is git-ignored. Clean the about 1,000 leftover test tables in `apps/server/data`, after checking nothing there is wanted.

**Done when.** The TTL prune is tested with fake clocks, `MAX_TABLES` returns 503 with a message, and `/health` shows the counts by state.

### H6 — Deploy hardening, part 2 (S)

Add to DEPLOY.md:
- HSTS, Permissions-Policy and COOP examples for the Caddy and nginx configurations;
- the flags `--read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges`;
- a backup-restore drill script, `scripts/restore-drill.sh`: restore the latest backup into a temporary `DATA_DIR`, boot, and check that every table loads non-legacy.

The CI docker job also runs with `--read-only`.

### H7 — Multi-instance (XL, deferred)

One owning process per table behind a consistent-hash proxy keyed by table id, with `TableStore` on shared storage or SQLite WAL per node. Timers are owned by the owning process. Revisit only after H1–H3, and only when one process can't carry the load. One process should handle hundreds of concurrent games, given about 2 ms of CPU per command.

---

## Phase 4: new functionality, chosen by playtest results

| # | Item | Effort | Depends on |
|---|---|---|---|
| D1 | Async/correspondence play | L | H2, P4 |
| D2 | Replay as a board with a scrubber | M–L | F5 (preferably) |
| D3 | Interactive tutorial | L | P1, P2 |
| D4 | AI opponent | M (sane) / XL (strong) | F4, F5 |
| D5 | Outcome previews | M | F4 |
| D6 | Spectator depth and presence | S–M | – |
| D7 | Hot-seat hardening | S | – |
| D8 | Accounts, matchmaking, lobby browsing | XL | D1 proven |

### D1 — Async/correspondence play (L)

**Goal.** Two-player tabletop games rarely happen at one screen or at one time. The engine and persistence already support play without pauses.

**Scope.**
- A "my games" list per device (seat links stored locally) and resume links.
- A turn-change notification: the Notification API, a title badge and the favicon dot. Web-push and email come later.
- Timers become nudge schedules, for example a reminder after 24 h. An optional "auto-decline after N days" uses only DEC-GAME-07 non-strategic defaults.
- A "since your last visit" summary from the seat's own projection.

**Design.**
- `GET /api/my-games`, given a list of tokens (Bearer, after H2), returns status, whose turn it is and the last update.
- `ServiceWorker` for notifications, with no push server at first.
- The server stores a per-seat `lastSeenSeq` to build the summary.

**Done when.**
- Two browsers play a full game across reloads and days, simulated with fake clocks in Playwright.
- Notifications fire on a turn change.
- The summary lists only events visible to that seat, checked by the hidden-info sweep.

**Breakdown.**

| Task | Effort |
|---|---|
| My-games API and UI | 1 d |
| Notifications | 1 d |
| Nudges | 0.5 d |
| Summary | 0.5 d |
| Tests | 1 d |

### D2 — Replay as a board with a scrubber (M–L)

**Goal.** Learning, debriefs and bug reports (UX-REPLAY-01..04). Today the replay is a static log list.

**Design.**
- `GET /replay` returns the projected log plus the setup.
- The client builds frames with `project(replay(steps[0..n]), viewer)`, or with server-supplied keyframes every 25 commands plus deltas.
- The scrubber, play/pause, step, phase jumps and search reuse the `Board` and `EventLog` components in read-only mode.
- Shareable post-game replay links: a read-only public token issued at game end, public projection only.

**Done when.**
- A test checks that every frame at seq n equals the live projection the viewer received at seq n. It compares recorded WebSocket frames from an e2e run with scrubber frames.
- Observers can open a replay only if spectators are allowed (UX-SPECT-03).

**Risk.** Without F5, a full replay per scrub step is about 42 ms per game, which is acceptable with keyframes. F5 makes it trivial.

### D3 — Interactive tutorial (L)

**Goal.** Teach the first cycle (Manual 2's walkthrough) by playing it.

**Design.**
- Add a `fixedSetup` option to `CreateGameOptions` (`packages/engine/src/setup.ts`). It specifies the dealt Situations, queue order, hands and deck order, and bypasses the shuffles. The same option gives scenario and seed selection to players and makes P6-style tests trivial.
- The tutorial script is a list of `{ say, expect: commandMatcher, highlight }` steps, played against a scripted World.
- A pinned test plays the whole script through `reduce`.

**Done when.**
- The tutorial completes cycle 1 in under 10 minutes for a new player (measured at the playtest).
- The script test is green.
- A data or engine change that breaks the script fails CI.

### D4 — AI opponent (M for a sane World bot, XL for a strong one)

**Design.**
- A server-side seat agent, `apps/server/src/agents/`, that receives only `project(state, seat)` plus `legalCommands(seat)`, exactly what a human client gets.
- A test proves the agent never reads the full state: the agent module is given a projected state only, and its import graph excludes `GameState` accessors.
- **v1:** heuristic scoring over `moves()` from F4, with a one-ply lookahead using determinised sampling of hidden information (sample the opponent's hidden cards consistent with the public history).
- **v2:** MCTS with information-set sampling, which needs F5 for cheap clones.
- Seat option at table creation: "World: AI (easy)".

**Done when.**
- The v1 bot beats the random testkit bot in over 80% of 200 seeded games.
- The no-cheating test passes.
- It never stalls a table: a fallback uses DEC-GAME-07 defaults.

### D5 — Outcome previews (M)

**Goal.** Answer "what will this do?" before committing ("costs 3 Supplies, seals route A, 2 Strain").

**Design.** `previewCommand(state, seat, cmd)` dry-runs the command and returns `project(after, seat)` diffed against `project(before, seat)`. Only the actor's own projection is used, so hidden World effects can't leak. Where the result depends on hidden information, the preview says "depends on hidden information" instead of guessing.

**Done when.** The hidden-info sweep is extended to previews: a preview must be identical across perturbations of the opponent's secrets.

### D6 — Spectator depth and presence (S–M)

**Scope.**
- A public-only banner.
- "Follow" mode, which tracks the current phase, Night step and the active Situation.
- An optional delayed spectator view of N commands, as anti-cheat for streams.
- "Opponent connected / last active" for seats (CLIENT-08/13). The server already tracks sockets per seat; add a presence event.

### D7 — Hot-seat hardening (S)

**Scope.**
- Wipe the hidden seat's private slice from memory when the viewer switches (CLI-11). Today both projections stay in React state.
- Validate the stored session's shape on load, and discard a malformed one with a notice.
- An optional 4-digit PIN per seat before reveal.
- "Since you looked" summaries from that seat's own projection.

**Done when.** A heap-snapshot or state-inspection test shows no trace of the other seat's hand after a switch, and VEC-92 is strengthened to assert it.

### D8 — Later

Accounts, matchmaking and lobby browsing come only after D1 shows real remote demand. They depend on H1–H3.

---

## Quality and process, alongside the phases

| # | Item | Effort | Detail |
|---|---|---|---|
| Q1 | Docs-figure automation | S–M | `scripts/status.mjs` runs the gates with JSON reporters and writes `systems/STATUS.md` (commit hash, tests per area, vector coverage, e2e counts, validator counts). The prose docs reference STATUS.md instead of quoting figures, and CI fails if a quoted figure doesn't match. This ends a recurring class of review finding. |
| Q2 | Lint and format | S–M | Biome. One dedicated "format the repo" commit, added to `.git-blame-ignore-revs`. Then lint in CI with a small rule set: no unused locals, no floating promises, no explicit `any` in new code via a ratchet. After that, `@vitest/coverage-v8` thresholds per package at current levels minus 1%. |
| Q3 | Vector gate v2 | S–M | Two-way binding: every `### ID` heading in `systems/testing/vectors/*.md` must be registered or allowlisted with a reason. A per-area floor. A client vector claim requires the test to reference the vector's "Then" clauses, checked by a reviewer checklist, not automation. |
| Q4 | Release hygiene | S | Package versions `1.0.0`, `packageManager` in the root `package.json`, `npm run build` that really builds (web, plus a server tarball check), git tag plus Docker image tag and OCI labels (`org.opencontainers.image.revision` = build hash), a generated `CHANGELOG.md` from commit subjects (area prefixes already exist), and sync-script stale-file detection (N12). |
| Q5 | Dev-chain advisories | S | Upgrade the vitest and vite majors when convenient; production dependencies already have 0 advisories. Do it in its own PR with a full gate run. |

---

## Recommended order (with rough calendar)

| Week | Work | Exit criterion |
|---|---|---|
| 1 | P6, P5, P4; start F1 | 0 e2e skips; log grouped and filtered; confirms in place |
| 2–3 | P1 wizard, P2 rules help; finish F1 | VEC-96 reclaimed; invariants v2 green |
| 3 | P3 board targeting, P7 Aftermath polish | VEC-100 reclaimed; client floor 35 |
| 4 | **Playtest**, then fix what it finds | `PLAYTEST-1.md`; blockers closed |
| 5–6 | F2 protocol, then start F3 | client `any` < 20; event conformance in CI |
| 7+ | Branch on the playtest: **H2 → D1** or **D3** or **F4/F5 → D4**; then H1, H3, H5 before any public hosting | as per item |
| any | Q1/Q2 when a sprint has slack; F6 only after F1 + F4; F7 when coverage plateaus | – |

---

## Cross-cutting rules for every item

- **Engine is the only rules authority.** Client numbers come from `legalCommands`, events or projected state; never recompute a price, level or legality in the client.
- **Hidden information.** Every new surface (wizard, log fields, previews, replay, summaries, AI) is added to the `hidden-info.test.ts` sweep or its DOM equivalent before merge.
- **Outcome changes.** Any engine change that alters outcomes gets a DEC entry, a note in `AUDIT-FIX-LOG.md`, and "deploy between games" in its release note, because existing tables turn legacy (DEC-STACK-11).
- **Vectors are earned.** A `CLIENT-UX-VEC-NN` ID goes in a test title only when the test asserts the vector's full "Then" clause.
- **Review.** Each item is implemented and then independently reviewed against the code and the manual, not against the implementer's summary, before merge.

## Don't

- **Don't change the RNG algorithm or stream layout** (DEC-STACK-10) without a table migration story; it invalidates every recorded game and seed. `fixedSetup` (D3) must bypass shuffles, not alter them.
- **Don't deploy outcome-changing engine releases mid-game.** Existing tables turn legacy (DEC-STACK-11).
- **Don't build accounts, matchmaking, multi-instance or a strong AI before the playtest.** The bottleneck is clarity and fun, not scale.
- **Don't add title-only client vectors.**
- **Don't big-bang refactor the rules modules.** Land F1 first, then refactor behind it.
