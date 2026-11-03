# Enhancement roadmap (2026-11-04, main @ 6dc6114)

Supersedes the sequencing in `ENHANCEMENTS-2026-11.md` (kept for its evidence). Sources: that plan, `CODE-REVIEW-2.md` §6 and `review2/*.md` roadmaps, and the "not done" lists in `AUDIT-FIX-LOG.md` rounds 3–5. Bugs are out of scope here. Effort: S ≤ ½ day · M ≤ 2 days · L ≤ 1 week · XL > 1 week.

## Where we are

**Done.** Every defect from both external reviews and audit rounds 1–5 is fixed. Sprint 1 also landed:

- readable board, crew strip, hand tiles and phone tabs;
- a command log with table versioning;
- deployability: Docker, heartbeat, fsync and `.bak`;
- the testkit with an invariant fuzzer;
- per-parameter legal gating;
- closed effect-payload validation.

Gates on `main`:

| Gate | Result |
|---|---|
| Unit tests | 1,008 |
| Playwright | 67 tests across desktop, tablet and phone (2 seed-dependent skips) |
| Vector coverage | 189/270; client 33/103 |

**The deciding fact.** The engine, server and tooling are now ahead of the player experience. Nobody outside the dev loop has played a full game. The single most important next step is a **human playtest**, and the first phase below exists to make that playtest worth running.

## Phase 1: make a first game learnable (before the playtest)

| # | Item | Effort | Why / done when |
|---|---|---|---|
| P1 | **Guided Challenge wizard** | L | The Night is the game's climax but renders as one line. Show the 7 steps, who acts, the frozen route, leader and interventions, a met/unmet checklist, and inline reasons. Move focus to the step heading. Every number comes from `legalCommands` or the engine and is never computed client-side. *Done when* VEC-96 can be honestly reclaimed and a first-time player can finish a Challenge without the manual. |
| P2 | **Rules help and glossary** | M | Contextual `?` per panel and per step, plus keyword popovers (Tight/Seal/Strain/Hold/Overdrive) quoting the canonical lexicon (`systems-analysis.md` §9.2). Disabled-control reasons link to the rule. |
| P3 | **Board target-picking and sticky phone HUD** | M | Highlight legal targets on the board from the `input.payloads` descriptors that already exist, and dim illegal ones. Phone gets a sticky confirm bar and bottom-sheet composers. *Done when* VEC-100 can be reclaimed. |
| P4 | **Event-log richness** | S–M | Timestamps, phase tags, visibility badges, filters and a timeout marker (UX-LOG-01/02/04, UX-TIMER-04). Card and place names instead of ids. |
| P5 | **Confirm step for irreversible actions** | S | This is the rules-safe form of undo: a declaration, a commit or a discard can't be taken back. |
| P6 | **Deterministic e2e seeds** | S | Use `ALLOW_TEST_SEED` to pick a deal with a deployable power, so the face-down Deploy test never skips. |

**Then run the playtest (Q6).** Two to four sessions, both seats, hot-seat and two-device. Record:

- where people stall;
- rules questions;
- game length;
- perceived balance;
- any desync or crash.

Gate everything below on what it shows. Phases 2–4 can run in parallel with Phase 1 if there is capacity, because they don't touch the UI.

## Phase 2: foundations that remove whole bug classes

| # | Item | Effort | Depends on | Why / done when |
|---|---|---|---|---|
| F1 | **Contract invariants v2** | S | – | Add "accepted ⇒ listed enabled by `legalCommands`" to `checkInvariants`. Raise the vector assertion floor from 1 to 2 by strengthening the 28 single-assert vectors. Gate direct state mutation in vectors with an allowlist. Bind the 11 unbound engine vectors (acceptance gate 2). |
| F2 | **`@rc1/protocol` with a typed event registry** | M | – | One package for the shared `Command`, `GameEvent`, frame and legal-descriptor types, imported by the engine, server and web. That removes ~190 client `any`s. A machine-readable event schema `{type, fields, visibility}` generates the `protocol.md` tables and a conformance test over walks. `describe.ts` becomes exhaustive. Closes ENG-18 payload drift and L-11 deny-list redaction risk. |
| F3 | **Typed effect-primitive registry** | L | F2 helps | The engine exports a handler registry keyed by primitive `type`. `primitives.ts` payload types become the handler's input types. `SUPPORTED`/`ENGINE_READS` in `card-coverage.test.ts` are derived from the registry rather than hand-maintained. Add a per-card executed-behaviour smoke test. Replaces most `rulesName` hard-coding (~900 LOC) and the 7 prose-regex World powers over time. |
| F4 | **Single legality predicate** | L | F2, F3 | `reduce`, `legalCommands` and the client share one `can(state, seat, command)` path. Candidate generators become a complete move generator, which the AI and outcome previews need. |
| F5 | **Event log out of `GameState`** | M | B1 (done) | The log is 83% of state, and cloning costs 0.7 ms with it versus 0.1 ms without. `project()` shares an immutable event slice. Needs a one-time table migration (schemaVersion 3). This unlocks the replay scrubber, AI search and smaller WebSocket frames. |
| F6 | **Split `phases.ts`/`challenge.ts` by domain, with a command registry** | L | F1, F4 | Only behind the invariants. Never big-bang. |
| F7 | **Mutation testing** | L | – | Run Stryker on `packages/engine/src` to find untested rule branches, and turn survivors into vectors. |

## Phase 3: platform, needed only beyond a trusted friend group

| # | Item | Effort | Why / done when |
|---|---|---|---|
| H1 | **`TableStore`** | M–L | An append-only per-table command log plus periodic snapshots, lazy loading by an index of `meta` only, and a bounded LRU. Only in-progress tables are replayed. This removes O(n²) whole-record rewrites and the remaining boot cost of stale in-progress games before `/health`. Read-compatible with schemaVersion 2. |
| H2 | **Seat auth v2** | M | Hashed tokens and reclaim codes at rest (HMAC with `SECRET_KEY`), one-time WebSocket tickets, `Authorization: Bearer` instead of `?token=`, sliding token expiry and a reclaim TTL. A prerequisite for async play. |
| H3 | **Observability** | S–M | Structured JSON logs (`command.*`, `timer.*`, `auth.fail`, `ws.*`, `persist.fail`) and a `/metrics` endpoint. A richer `/health` reporting uptime, build hash, table counts (live/ended/legacy), replays at boot, active timers and the last persistence error. |
| H4 | **Remaining DoS limits** | S–M | `server.maxConnections`, per-IP and per-table socket caps, rate limits on `/state` and `/replay`, and a per-IP active-table cap. Optionally, delta `events` frames: state only on resync or phase change. |
| H5 | **Table lifecycle** | S–M | `DELETE`/archive, `TABLE_TTL_HOURS`/`LOBBY_TTL_HOURS`, `MAX_TABLES`, a prune job, and a dev default `DATA_DIR` outside the repo. `apps/server/data` currently holds about 1,000 leftover test tables. |
| H6 | **Deploy hardening, part 2** | S | HSTS, Permissions-Policy and COOP examples for the TLS proxy. `--read-only --cap-drop ALL --no-new-privileges` guidance. A backup-restore drill. |
| H7 | **Multi-instance** | XL | Deferred. One owning process per table behind a consistent-hash proxy. Only after H1–H3, and only if scale demands it. |

## Phase 4: new functionality, chosen by playtest results

| # | Item | Effort | Depends on | Notes |
|---|---|---|---|---|
| D1 | **Async/correspondence play** | L | H2 | "My games" list, seat links, turn notifications (Notification API and title badge, later web-push or email), and timers as nudge schedules. The largest product unlock after the wizard, because two-player tabletop games rarely happen at one screen. |
| D2 | **Replay as a board with a scrubber** | M–L | F5 | Frames are `project(replay(steps[0..n]), seat)`. Test that every frame equals the live projection at that seq. Shareable post-game replays. |
| D3 | **Interactive tutorial** | L | P1, P2 | Manual 2's first cycle scripted, which needs a `fixedSetup` option on `createGame`. That option also gives scenario and seed selection. Pin the script with a test played through `reduce`. |
| D4 | **AI opponent** | M sane / XL strong | F4, F5 | A server-side seat agent that sees only `project(state, seat)` plus `legalCommands`. A test proves it never reads the full state. Start with a World bot for solo practice. |
| D5 | **Outcome previews** | M | F4 | Actor-only dry-run diffs ("this will cost 3 Supplies and seal route A"). Beware leaking hidden World effects; the hidden-info sweep is the guardrail. |
| D6 | **Spectator depth and presence** | S–M | – | A public-only banner, following the current Night step, an optional delayed view, and "opponent connected / last updated" (CLIENT-08/13). |
| D7 | **Hot-seat hardening** | S | – | Wipe the hidden seat's private slice from memory on a viewer switch (CLI-11). Validate the stored session's shape. An optional PIN, and "since you looked" summaries from that seat's own projection. |
| D8 | **Later** | – | – | Accounts, matchmaking and lobby browsing. Only after async play has proven demand. |

## Quality and process, done alongside the phases

| # | Item | Effort | Why |
|---|---|---|---|
| Q1 | **Docs-figure automation** | S–M | `scripts/status.mjs` runs the gates with JSON reporters and writes `systems/STATUS.md` with the commit hash. CI fails on stale quoted figures, which ends the "docs say 601, HEAD says 821" class. |
| Q2 | **Lint and format** | S–M | Biome, in one dedicated reformat commit so the history stays readable, with per-area coverage thresholds after that. |
| Q3 | **Vector gate v2** | S–M | Two-way binding: a spec heading with no registry entry fails unless allowlisted with a reason. Coverage floors per area. |
| Q4 | **Release hygiene** | S | `1.0.0` package versions, `packageManager`, git and image tags with labels, a changelog, and `npm run build` that is a real build (it is currently a typecheck alias). Sync-script stale-file detection (N12). |
| Q5 | **Dev-chain advisories** | S | Upgrade vitest and vite majors when convenient. Production dependencies have 0 advisories. |

## Recommended order

1. **P6, P5, P4** — quick, and they make the playtest smoother. *(≈2 days)*
2. **P1 wizard and P2 rules help**, with **F1 invariants v2** alongside. *(≈1.5 weeks)*
3. **P3 board targeting.** *(≈2 days)*
4. **Human playtest.** Fix what it finds before anything else.
5. **F2 protocol package**, then **F3 effect registry.** *(≈1.5 weeks)*
6. **Choose by the playtest.**
   - If people want to play remotely: **H2 → D1** (async play), with **H3/H5**.
   - If people want to learn or practise alone: **D3 tutorial** or **F4/F5 → D4 AI**.
7. **H1 TableStore and H4** before any public hosting.
8. **Q1/Q2** whenever a sprint has slack. **F6 refactor** only behind F1 and F4.

## Don't

- **Don't change the RNG algorithm or stream layout** (DEC-STACK-10) without a table migration story; it invalidates every recorded game and seed.
- **Don't deploy outcome-changing engine releases mid-game.** Existing tables turn legacy (DEC-STACK-11). Deploy between games, and say so in release notes.
- **Don't build accounts, matchmaking, multi-instance or a strong AI before the playtest.** The bottleneck is clarity and fun, not scale.
- **Don't add title-only client vectors.** Every claimed `CLIENT-UX-VEC-NN` must be an executing, asserting test of the whole vector text.
- **Don't big-bang refactor the rules modules.** Land the invariants first and refactor behind them.
