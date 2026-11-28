# Enhancement plan — post-audit (2026-11-03, main @ 8da5a1d)

> **Superseded for sequencing by [`ROADMAP.md`](ROADMAP.md) (2026-11-04).** Kept for its evidence; sprint 1 (A1, A2, B1–B3, C1) has landed.

Three independent evaluations (player experience, engineering, platform/ops) run after audit rounds 1–3. Bugs are out of scope here; see `AUDIT-FIX-LOG.md`. Effort: S ≈ ≤1 day, M ≈ days, L ≈ 1–2 weeks, XL ≈ more.

## Evidence that drives the ranking

- **The board is not yet a board.** Situations render as field lists without per-stage A/B route requirements; the Troupe crew is not on the board (only in dropdowns); the action column is ~1,500 px of full rules text and unlabelled selects; the phone view is ~3,900 px tall with clipped selects; the log reads "Arrival Created — type musterPoint". No in-app rules help.
- **Games can't survive engine changes.** A table record stores a state snapshot and command *hashes* only (`apps/server/src/index.ts:19-36`); there is no ordered `{actor, command}` list, timer defaults aren't logged, and there's no schema/engine version. Old games can't be replayed, migrated or audited.
- **Hosting gaps.** Server binds `127.0.0.1` by default (`:698`); no WS heartbeat (proxies drop idle players); no fsync/.bak (a power cut can lose a table); every table stays in memory (~157 KB each; 5,000 tables ≈ 886 MB, 5.9 s boot); broadcasts are 60–90 KB full states with no `perMessageDeflate` (≈8× compressible).
- **Engine cost structure.** The event log is ~84% of `GameState` and the whole state is `structuredClone`d per command (0.9 ms at game end) — fine for humans, a blocker for search-based AI. 251 `any` (≈180 in the client, which imports no engine types). Seven World powers still get their effect from prose regexes; `windows.ts` parses printed text with 33 regexes. `packages/testkit` is empty; no card-conservation/bounds/determinism-twice invariants (two of three round-3 engine bugs were hand-multiset bugs found by reviewers, not tests).
- **No usable opponent.** `packages/engine/test/bot.ts` is random and reads full state (it would cheat).

## Recommended sequence

### Track A — make it playable by people (player experience)
1. **Readable board** (M): per-Situation stage × A/B route grid with seals/tight/Hold overlaid; Troupe crew strip (capabilities, effort, Fatigue/Stun); plain-language phase HUD ("World to act — Day, 4 actions left").
2. **Card tiles + zoom, phone layout** (M): compact hand tiles with a popover for rules text and one composer per selected card; phone tabs Board / Hand / Actions / Log (ux-spec §19.2).
3. **Guided Challenge wizard** (L): stepper showing frozen requirements, each source's possible contribution, prices, live met/unmet meter — every number from `legalCommands`/engine, never computed client-side.
4. **In-app rules drawer + glossary tooltips** (M), quoting canonical chapters; link disabled-control reasons to the rule.
5. **Hot-seat polish** (S–M): auto-prompt "pass to the Troupe" on seat change; "since you looked" summary from that seat's own projection only.
6. **Confirm step for irreversible actions** (S–M) — the rules-safe form of undo.
7. **Human playtest** — gate anything beyond this point on it.

### Track B — make it hostable (platform)
1. **Persist commands + version tables** (M, prerequisite for everything long-lived): append `{seq, actor, command, source: player|timer}`; record `schemaVersion`, engine git sha, data hash; on load, replay and compare `replayHash`; mismatches become read-only "legacy" tables. Policy for friends: deploy engine changes only between games.
2. **Deployability** (S–M): `HOST` env, `start` script, Dockerfile/systemd with restart, TLS reverse proxy with WS upgrade, trusted `X-Forwarded-For` for rate limits, `DATA_DIR` volume + nightly backup.
3. **WS heartbeat** (S), **fsync + .bak + compact JSON** (S), **security/caching headers** (S), **`perMessageDeflate`** (S).
4. Before public hosting: table lifecycle/TTL/archival with lazy load (M); hashed tokens + short-lived WS ticket + token expiry (M); per-table reclaim/invite lockout (S); structured logs/metrics (M); instance-scoped server state → `TableStore` on SQLite WAL (M→L).
5. Dev: test-only seed hook on `/start` behind an env flag (S, un-skips the face-down Deploy e2e); build web once in CI and run Playwright projects in one invocation; `failOnFlakyTests`; lint/format.

### Track C — engineering foundations (unlocks AI, expansions, safer refactors)
1. **`packages/testkit` + legal-walk invariant fuzz** (S–M): card conservation, `revealedHand` ⊆ hand, bounds, run-twice determinism; decide fate of unused `game-state.schema.json`.
2. **Event log out of `GameState` + typed event registry** (S–M): ~6× cheaper copies; typed events for the client/replay; conformance test (every emitted type registered and described). One-time table migration — do after B1.
3. **Typed effect primitives** (M): discriminated-union schema per primitive → generated types; removes most engine `any`.
4. **Structured windows/triggers in card JSON** (M): delete runtime prose regexes (keep the parser as a test-time cross-check against printed text using the existing 135 window cases).
5. **`packages/protocol`** (M): shared Command / projected state / legal descriptor / wire types; client `any` → ~0.
6. **Annotation-driven redaction** (M, high care) after C2; the hidden-info sweep is the guardrail.
7. **Split `phases.ts`/`challenge.ts` by domain + command registry** (L) after C1; the registry's candidate generators become a complete move generator.
8. Later: declarative Aftermath step table (M); per-copy card identity everywhere (L–XL, only when needed); client component tests (M).
- **Don't:** change RNG streams (invalidates every seed/replay) unless done together with B1 versioning.

### Track D — new functionality (after A1–A3 and B1)
- **Interactive tutorial** from manual2's first cycle (L): needs a `fixedSetup` option on `createGame` (also gives scenario/seed selection); pin the script with a test played through `reduce`.
- **AI opponent** (M for a sane World bot, L–XL for a competent one): a server-side seat agent that sees only `project(state, seat)` + `legalCommands` (test that it never reads full state); speeds up after C2/C7.
- **Board replay with scrubber** (M–L): frames via `project(replay(steps[0..n]), seat)`; needs B1; test every frame equals the live projection at that seq.
- **Outcome previews** (M): actor-only projected dry-run diffs (beware leaking hidden World effects).
- **Async/correspondence play** (L): opt-in "remember this seat on this device" / magic seat link, "your turn" notifications, "my games" list; public post-game replays.
- **Later:** accounts, matchmaking/lobby browsing, multi-instance (one owning process per table, after TableStore).

## Suggested first sprint
A1 readable board · A2 card tiles + phone layout · B1 command log + table versioning · B2/B3 deployability, heartbeat, fsync · C1 testkit invariants. Then run a human playtest before committing to A3 (wizard), the tutorial or the AI.
