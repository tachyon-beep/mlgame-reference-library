# Night Over Wernford — RC1.0

A two-player tabletop game of preparation, pressure and the price of a job done well, set in Mythic Europe (the *Ars Magica* setting). One player runs the Troupe — the crew of Greybank covenant — and the other runs the World: bailiffs, neighbours, fey, restless dead and old debts.

This repository holds the **RC1.0 release-candidate rulebook**, the chapter map, and the systems-engineering analysis behind it. `manual.md` and `manual2.md` are the current RC1.0 text; earlier editions and the analysed baseline are in `old/` and git history.

## Status

- **Rulebooks:** `manual.md` (base rulebook) and `manual2.md` (teaching companion), both at **RC1.0**. Manual 2 shares its rules blocks byte-identically with Manual 1; it adds teaching front matter and a first-cycle walkthrough.
- **Implementation:** playable end-to-end (online two-seat, hot-seat, spectator) but **not yet feature-complete** — see [`systems/FEATURE-COMPLETENESS.md`](systems/FEATURE-COMPLETENESS.md). Three code-audit rounds on 2026-11-03; the second, independent review found several first-round “fixed” claims false, and the third triaged an external review (`CODE-REVIEW.md`) and fixed its open items ([`systems/AUDIT-FIX-LOG.md`](systems/AUDIT-FIX-LOG.md)). Round 5 (second external review [`CODE-REVIEW-2.md`](CODE-REVIEW-2.md)) tightened the data and tooling gates. Measured at `700ec6b`: `npm test` 952 passing (28 files: engine 545, data 138, server 53, web 207, testkit 9), `npm run validate:data` 64/64, python data validator 68/68, spec-vector coverage 190/270 (`systems/testing/VECTOR-COVERAGE.md`; client vectors count only when the ID is in the title of a test in a CI-run Playwright project); Playwright desktop 29 passed + 1 seed-conditional skip, tablet 30/30, phone 3/3 (one invocation, no flaky retries) — all three projects run in CI.
- **Analysis:** complete — 68 findings (24 gaps, 20 edge cases, 24 duplications), verified. The fix passes closed the whole register: 67 fixed and 1 superseded, with 0 open. See `RC1.0-CHANGELOG.md`.

## Layout

| Path | What it is |
|---|---|
| `manual.md` | Base rulebook (revision baseline) |
| `manual2.md` | Teaching companion (shares most of its text with `manual.md`) |
| `chapter-map.md` | Chapter-by-chapter decomposition: 41 units per manual, line ranges, purpose, systems, interfaces, Manual 2 delta |
| `systems-analysis.md` | Architecture, gap/edge/duplication registers, root-cause model, remediation plan, acceptance tests |
| `PLAN.md` | The executable plan used to run the analysis (now closed) |
| `.team/` | Evidence trail: raw analyst registers, term ledgers, per-chapter rows, count audit, register builder and citation verifier |

## Working with the fixed rules

1. **Where to edit.** Chapters 1–10 are the core heist procedure; 11–13 add the district. Fix canonical rules in `manual.md` first.
2. **Keep Manual 2 in sync.** Manual 2 is a copy of the shared blocks, not an independent ruleset. Edit the shared chapters once, then mirror into `manual2.md` (or regenerate the shared blocks). See `systems-analysis.md` §8.3.
3. **Use the fix backlog.** `systems-analysis.md` §9.1 gives twelve work packages (WP-01 … WP-12) with covered findings, fix type and acceptance condition. §9.2 is the canonical lexicon for renames, §9.3 the highest-value mechanical edits, §9.4 the table-testable acceptance suite (T1–T15).
4. **Priorities.** P0 = the 13 Major findings (lifecycle ordering, Night windows, mid-step event sequencing, anchor own-Drive, hidden entry, phantom conclusion effect, Quick Reference legality, optional-module references). Everything is indexed to chapters in `systems-analysis.md` Appendix B.
5. **Verification.** `python3 .team/verify_register.py` re-checks every evidence quote at its cited line; `python3 .team/build_register.py` rebuilds `register.csv` and the register tables.

## Build and run (RC1.0 implementation)

```bash
npm install
npm run validate:data       # data gate (packages/data/src/validate-cli.ts)
npm run typecheck           # engine/server/data + web .tsx
npm test                    # vitest: engine, data, server, web model
npm run vectors:coverage    # regenerate systems/testing/VECTOR-COVERAGE.md
npm run build:web           # production client into apps/web/dist (untracked)
npm run test:e2e            # Playwright desktop/tablet/phone (builds the client, temp data dir)
npm run dev:server          # production client at http://localhost:3000 (dev table: /dev)
npm run dev:web             # Vite client dev server (proxy to the game server)
```

The TypeScript monorepo contains `packages/data` (RC1.0 datasets + validation), `packages/engine` (deterministic setup pipeline, reducer, per-seat projection, `legalCommands`, replay hash), `apps/server` (REST lobby + WebSocket game channel), `apps/web` (production React client), and Playwright end-to-end tests. Status and outstanding audit work: [`systems/BUILD-LOG.md`](systems/BUILD-LOG.md), [`systems/AUDIT-FIX-LOG.md`](systems/AUDIT-FIX-LOG.md).

## Implementation specification (RC1.0)

The implementation-facing systems breakdown for a playable web framework is in [`systems/`](systems/): architecture, domain model, command/event protocol, effect DSL, per-domain rules specs, extracted card/Situation JSON, client UX/API spec, 270 acceptance vectors, traceability and build plan. Start at [`systems/README.md`](systems/README.md).

## Analysis highlights

- **Accidental duplication is real, and it has a shape.** The same function is re-implemented per phase, per seat or per creature type: Day/Night Reconnoitre; Rest / Regroup / Dawn effort recovery; the World intervention machinery for powers, specialists, grogs and Plans; Contain vs Aftermath containment; Recover a Plan vs Dawn Recovery; Tag vs Keyword vs Trait. The homonyms **Source**, **Bound**, **Recover**, **Hold/holding** and **recorded/pending** are the other half of the word-drift.
- **Refuted hypotheses:** Disperse and Demobilise are not mirror removals; the exhaustion family is five distinct state machines; the action economies are genuinely distinct; the power/specialist type split is deliberate (only their shared machinery duplicates).
- **Counts reconcile:** 165 cards = 6 crew + 40 Troupe deck + 40 World deck + 1 seed + 30 Situations + 48 reference cards; 19 minor / 11 major Situations; 52/52 analysis count checks pass (the `.team` count audit — distinct from the implementation's `validate:data` gate).
- **Dataset holes found by the analysis, closed in RC1.0:** two World holding reference cards could never enter play (GAP-14) — RC1.0 makes *The Counting House* and *The Commission's Hall* muster-point arrivals, so 13/13 World holdings are reachable ([`RC1.0-CHANGELOG.md`](RC1.0-CHANGELOG.md) decision 8, [`systems/data/validation.md`](systems/data/validation.md)); the two dangling external references (the optional Advanced Situations module and `manual-2.html`) were removed and the module marked not included (changelog decision 3).

## Conventions

- Branch `main`; commit messages imperative ("Fix Hold timing…", "Rename source→origin holding…").
- Canonical chapters are normative; glossary, Quick Reference and Manual 2 summaries are indexes and must not carry rules not present in a chapter.
- The `.team/` evidence trail is kept for traceability — don't delete it in a rules revision.

## Licence

The game text in the manuals is released under **CC BY-SA 4.0**, as stated in their credits; it derives from *Ars Magica* material licensed by Trident, Inc. d/b/a Atlas Games. The analysis documents are project working notes for the same rules text.
