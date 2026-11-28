# Systems specification — Night Over Wernford RC1.0

Implementation-facing breakdown of the RC1.0 rules for a playable web framework.

## Start here

| File | What it is |
|---|---|
| [`PLAN.md`](PLAN.md) | Scope, method, deliverables, workstreams, defaults, definition of done |
| [`architecture.md`](architecture.md) | System components, authority model, data flow, determinism and deployment |
| [`domain-model.md`](domain-model.md) | Canonical entities, state fields, visibility, lifecycle state machines |
| [`protocol.md`](protocol.md) | Commands, events, queries, redaction rules |
| [`effect-dsl.md`](effect-dsl.md) | How card text maps to typed engine effects |
| [`rules/core-loop.md`](rules/core-loop.md) | Setup, cycle, Day, Dusk, Night, Challenge — normative algorithms |
| [`rules/situations.md`](rules/situations.md) | Situation tracks, zones, seals, arrivals, permanents |
| [`rules/creatures-powers.md`](rules/creatures-powers.md) | Powers, specialists, grogs; Strain/Drives/anchors/break/containment |
| [`rules/holdings-intel-tags.md`](rules/holdings-intel-tags.md) | Holdings/profiles, Hire, Intel/reveals, keywords, attachments |
| [`rules/aftermath-scoring.md`](rules/aftermath-scoring.md) | Aftermath order, scoring ledger, departures/recovery, end check |
| [`rules/reference-apparatus.md`](rules/reference-apparatus.md) | Setup steps, glossary/QR contract, timing appendices |
| [`rules/card-catalogue.md`](rules/card-catalogue.md) | Every card mapped to engine effect primitives |
| [`data/cards.json`](data/cards.json) | 145 card/profile definitions (165 countable cards; deck copies carried) |
| [`data/situations.json`](data/situations.json) | 30 Situation records with routes/clauses/panels/escalation/rewards |
| [`data/schema/`](data/schema/) | JSON Schemas: `card` (its `$defs.effect` is generated from `packages/data/src/primitives.ts`), `situation`, `game-state` (non-normative) |
| [`data/validation.md`](data/validation.md) | Data build: counts, parse rules, the two data gates and their recorded output |
| [`data/tools/`](data/tools/) | `extract.py`, `effects_map.py`, `validate.py` (deterministic extraction, effect mapping, python validator) |
| [`client/ux-spec.md`](client/ux-spec.md) | Screens, flows, visibility, error handling |
| [`client/api-usage.md`](client/api-usage.md) | Client protocol/state application, reconnect/resync, redaction, control→command map |
| [`testing/acceptance.md`](testing/acceptance.md) | End-to-end acceptance scenarios and release gates |
| [`testing/vectors/core-loop.md`](testing/vectors/core-loop.md) | 58 core/Setup/Situation/Night/Challenge vectors |
| [`testing/vectors/creatures-holdings.md`](testing/vectors/creatures-holdings.md) | 52 creature/holding/Intel/keyword vectors |
| [`testing/vectors/aftermath.md`](testing/vectors/aftermath.md) | 57 aftermath/scoring/setup vectors |
| [`testing/vectors/client-ux.md`](testing/vectors/client-ux.md) | 103 client/UX/privacy/reconnect vectors |
| [`traceability.md`](traceability.md) | RC1.0 chapter → spec → data → test |
| [`build-plan.md`](build-plan.md) | Delivery phases, vertical slice, definition of done |
| [`decisions.md`](decisions.md) | Build decisions and defaults |
| [`spec-gaps.md`](spec-gaps.md) | Consolidated gap triage: integration resolutions + remaining Minor/Info defaults |

## Status

**RC1.0 rulebook frozen (all 68 review findings closed); implementation playable end-to-end but not yet feature-complete.** The specification, card/Situation data, schemas, client UX/API spec, 270 acceptance vectors, traceability and build plan are in place. Measured at `700ec6b` (round 5 data/tooling): `python3 data/tools/validate.py` 68/68; `npm run validate:data` 64/64; `npm test` 952 passing (28 files: engine 545, data 138, server 53, web 207, testkit 9); vector coverage 190/270 (`testing/VECTOR-COVERAGE.md` — engine vectors bound in the registry, client vectors only when the ID is in the title of a test in a CI-run Playwright project); Playwright desktop 29 passed + 1 seed-conditional skip, tablet 30/30, phone 3/3 (one invocation, no flaky retries), all run in CI. (At `4f79012` the python figure was 60/60, earlier misquoted as 61.) Status and gate detail: [`BUILD-LOG.md`](BUILD-LOG.md) (release gate), [`FEATURE-COMPLETENESS.md`](FEATURE-COMPLETENESS.md), [`AUDIT-FIX-LOG.md`](AUDIT-FIX-LOG.md). After the round-5 merge (`6dc6114`): `npm test` 1,008 passing (32 files); vector coverage 189/270 (client 33/103); Playwright 65 passed + 2 seed-conditional skips in one CI-mode run. What comes next: [`ROADMAP.md`](ROADMAP.md).
