# RC1.0 — implementation specification plan (web framework)

**Status:** kickoff · RC1.0 rulebook is frozen for this pass (68/68 findings closed)
**Goal:** turn the RC1.0 manuals into an **implementation-ready systems specification** — enough to build a playable web framework without re-reading the rulebook during development.
**Location:** `systems/` · **Owner:** Lead + five workstreams (four domain analysts + client/UX).

---

## 1. What "implementation-ready" means

A developer must be able to implement each rule from the spec alone. Therefore every workstream produces:

1. **Entities & state** — fields, types, defaults, ownership, visibility (public/private/server-only), lifecycle.
2. **Commands** — the player/engine actions, with legality predicates, cost handling, and side effects.
3. **Resolution algorithms** — numbered, deterministic steps, including ordering of compulsory events (the RC1.0 appendix).
4. **Events** — the observable facts emitted (for the log, client sync, replays and tests).
5. **Invariants & edge cases** — what must always hold; the cases that were ambiguous before RC1.0 and how they are now settled.
6. **Data dependencies** — which card fields / tables the rule reads.
7. **Test vectors** — Given/When/Then scenarios, including the ten Major findings' scenarios and the worked examples.
8. **Traceability** — each rule IDs its RC1.0 source (`manual.md:line` at time of writing).

Normative language: **MUST / MUST NOT / MAY** follow RFC 2119. Rule IDs: `CORE-…`, `SIT-…`, `NIGHT-…`, `CRE-…`, `HOLD-…`, `INTEL-…`, `AFT-…`, `SCORE-…`, `DATA-…`, `CLIENT-…`, `API-…`.

---

## 2. Technology baseline (defaults, adjustable)

These are defaults so the spec is concrete; they are flagged decisions (see §7):

| Layer | Default | Rationale |
|---|---|---|
| Language | **TypeScript** monorepo (`pnpm` workspaces) | one language client+server, strong JSON typing |
| Engine | `packages/engine` — pure deterministic reducer, no I/O, no randomness except an injected seeded RNG | testable, replayable, sharable with client |
| Data | `packages/data` — JSON card/situation datasets + Zod schemas generated/validated | card data is data, not code |
| Server | Node (`apps/server`) — authoritative game host, WebSocket + REST lobby, event log persistence | hidden information and anti-cheat require server authority |
| Client | React + Vite (`apps/web`) — table, hand, situation panels, challenge wizard, log | browser-first, fast iteration |
| State | event-sourced: commands → validated events → deterministic state projection; snapshots for reconnect | replay, audit, tests |
| Persistence | SQLite for v1 (event log + snapshots + seats) — *superseded by DEC-STACK-05: v1 ships a JSON file per table (state incl. event log, seats, tokens) in the server data dir; SQLite deferred* | zero-ops, upgradeable |
| Auth | invite-link + display name, no accounts in v1 | playable quickly |
| Hidden information | server redaction per viewer; clients never receive private data they cannot know | core requirement of the game |
| Tests | Vitest for engine + data validation; Playwright for the vertical slice | engine truth + UI regression |
| RNG | seeded PRNG (PCG/xoshiro) injected via engine context; seed recorded in event log — *superseded by DEC-STACK-10: sfc32 derived from `state.meta.seed` inside the engine (not injected via context); seed recorded in state, not the event log* | deterministic replay |

**Non-goals for v1:** AI opponent, matchmaking, campaigns, art production, tournament tooling, mobile-native apps, asynchronous play.

---

## 3. Deliverables and ownership

| ID | Deliverable | Owner | Path | Acceptance |
|---|---|---|---|---|
| S0 | This plan + system index | Lead | `systems/PLAN.md`, `systems/README.md` | reader can navigate the package |
| S1 | Architecture + authority model | Lead | `systems/architecture.md` | components/interfaces/data flow; deployment view; determinism rules |
| S2 | Canonical domain model + state schema | Lead | `systems/domain-model.md`, `systems/data/schema/game-state.schema.json` | every entity/field/visibility/lifecycle; single source for engine + client |
| S3 | Command/event protocol + redaction | Lead | `systems/protocol.md` | every command, event, query; legality preconditions; per-viewer redaction |
| S4 | Effect DSL contract | Lead | `systems/effect-dsl.md` | how card text becomes typed effects; examples for each effect family |
| S5 | Core-loop rules spec (setup, cycle, Day, Dusk, Night, Challenge) | CORE analyst | `systems/rules/core-loop.md` | commands/events/algorithms/test vectors |
| S6 | Situations & spatial model spec (tracks, zones, reserve, seals, arrivals, permanents) | CORE analyst | `systems/rules/situations.md` | complete state machine + data contract |
| S7 | Creatures, powers, specialists, grogs spec | CREAT analyst | `systems/rules/creatures-powers.md` | six state machines, interventions, Drives, anchors, break/containment |
| S8 | Holdings, profiles, Intel, tags, attachments spec | CREAT analyst | `systems/rules/holdings-intel-tags.md` | Hire/Enhance/recovery, public/private, keyword rules |
| S9 | Aftermath, scoring, departures/recovery spec | PROC analyst | `systems/rules/aftermath-scoring.md` | ordered pipeline, ledger, cap, Hold, end check, recovery |
| S10 | Setup/reference-apparatus contract | PROC analyst | `systems/rules/reference-apparatus.md` | setup steps, glossary/QR as index-not-normative, timing appendix |
| S11 | Card data extraction + JSON schemas | REF analyst | `systems/data/*.json`, `systems/data/schema/*` | all 165 cards/30 Situations, validated counts, stable IDs |
| S12 | Card behaviour catalogue (windows/effects/eligibility) | REF analyst | `systems/rules/card-catalogue.md` | each card mapped to engine effect primitives |
| S13 | Web client/UX spec + API usage | CONSOLE (new) | `systems/client/ux-spec.md`, `systems/client/api-usage.md` | screens, flows, visibility, states, error handling |
| S14 | Acceptance tests + conformance vectors | All + Lead | `systems/testing/acceptance.md`, `systems/testing/vectors/` | Given/When/Then covering examples + all Major fixes + setup/aftermath paths |
| S15 | Traceability matrix | Lead | `systems/traceability.md` | every chapter → spec IDs → data → tests |
| S16 | Build plan / milestones / definition of done | Lead | `systems/build-plan.md` | vertical slice, phases, risks, estimates |
| S17 | Implementation decisions log | Lead | `systems/decisions.md` | every unresolved build decision with recommendation |

---

## 4. Specification rules for all authors

1. **Read RC1.0 manuals only** (`manual.md`, `manual2.md` — current text; Part One/Part Three/back matter are identical between manuals, Manual 2 front matter is teaching-only).
2. Use **IDs** for every normative rule. Cross-reference other spec files by ID.
3. Prefer **tables and JSON examples** over prose. State field names in `camelCase`; events in past tense (`CardDrawn`, `StageCleared`).
4. Every command lists: **preconditions** (whose turn/phase, costs available, target legality), **inputs**, **resolution** (numbered), **events emitted**, **state changes**, **failure modes** (illegal vs no-op), and **authored test vectors**.
5. Every event lists payload + visibility (public / player-private / system).
6. **Determinism:** any ordering the rules leave implicit must be made explicit here and justified from RC1.0; if the manual is silent, log it as an implementation decision (`DECISION`) with a recommended default — do not invent hidden rules.
7. **Hidden information:** mark each state field as `public`, `private:<seat>`, or `server-only`; the client spec must only use public/own-private data.
8. No manual edits. Only write your assigned files. Reference manual lines when a rule is subtle.
9. If you find a contradiction in RC1.0, flag it as `SPEC-GAP` in your file and message the Lead; do not patch the manual.

---

## 5. Workstreams (parallel)

| WS | Owner | Scope | Outputs |
|---|---|---|---|
| WS0 | Lead | Architecture, domain model, protocol, DSL, indexes, traceability, build plan, decisions | S0–S4, S15–S17 |
| WS1 | CORE | Chapters 1–5 + Setup + Part Two examples → core loop + situations | S5, S6, vectors |
| WS2 | CREAT | Chapters 6–9, 11–13 → creature/power/holding/Intel/tag specs | S7, S8, vectors |
| WS3 | PROC | Chapter 10 + back matter + Manual 2 front-matter contract → aftermath/scoring/setup/reference | S9, S10, vectors |
| WS4 | REF | Part Three → extracted data + schemas + card behaviour catalogue | S11, S12 |
| WS5 | CONSOLE | Client/UX/API spec | S13 |

**Integration:** Lead merges vectors into `systems/testing/`, builds traceability, resolves duplicate/conflicting definitions, then runs a consistency review (IDs, events, schema refs) and freezes v0.1 of the spec package.

---

## 6. Rounds

1. **Kickoff (this round):** plan + architecture + domain model + protocol skeleton; five workstreams claim tasks and produce their files.
2. **Integration:** Lead reconciles overlapping definitions, checks every event/command has a spec home, fills gaps, produces traceability + build plan.
3. **Consistency review:** cross-check spec vs RC1.0 on the highest-risk rules (Night ordering, Drive/break, scoring pipeline, hidden info); fix; freeze `systems/SPEC-v0.1`.
4. **Hand-off:** build plan with vertical slice; next step is scaffolding the monorepo and implementing the engine against vectors.

---

## 7. Decisions to confirm before/during implementation (defaults chosen)

| # | Decision | Default |
|---|---|---|
| D1 | Stack | TypeScript monorepo (engine/data/server/web) |
| D2 | Play mode v1 | Two-player online by invite, plus local hot-seat for development |
| D3 | Authority | Server-authoritative; engine deterministic; client only proposes commands |
| D4 | Persistence | SQLite event log + snapshots; upgrade path to Postgres — *superseded by DEC-STACK-05 (JSON file persistence in v1)* |
| D5 | Auth | Invite links + display names, no accounts |
| D6 | UI scope v1 | Card faces rendered from data (no art), table + hands + panels + log |
| D7 | Rule enforcement | Engine enforces legality; UI disables illegal actions but never solely relies on it |
| D8 | Replays | Event log replays deterministic; seed stored |
| D9 | Terminology | Use RC1.0 canonical terms (keyword, placed/unbound, reserve, recorded points) in code and UI |
| D10 | Test gate | Every merged rule change must pass the vector suite; data build must validate schemas and counts |

---

## 8. Definition of done for the spec package

- A developer can implement the engine from `systems/` without opening the manuals except for flavour text.
- Every RC1.0 chapter maps to spec IDs in `traceability.md`; no orphan rules or events.
- Card data validates against schemas and reconciles to 165 cards / 30 Situations / 16 specialists / 28 holdings / 4 attachments / 40+40 deck copies.
- Acceptance suite covers: full worked examples, the ten Major findings' scenarios, setup/aftermath pipelines, hidden-information checks, and the eleven former edge rulings.
- Client spec covers the complete turn loop, all visibility states, reconnect/replay and error paths.
- Build plan names the vertical slice and has a testable definition of done.
