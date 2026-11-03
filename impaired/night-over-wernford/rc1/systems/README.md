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
| [`data/schema/`](data/schema/) | JSON Schemas: `card`, `situation`, `game-state` |
| [`data/validation.md`](data/validation.md) | Data build: counts, parse rules, recorded validation output (60-check run; the validator has 61 checks at `4f79012`) |
| [`data/tools/`](data/tools/) | `extract.py`, `effects_map.py`, `validate.py` (deterministic data build) |
| [`client/ux-spec.md`](client/ux-spec.md) | Screens, flows, visibility, error handling |
| [`client/api-usage.md`](client/api-usage.md) | Client side of the protocol, reconnect/replay |
| [`testing/acceptance.md`](testing/acceptance.md) | End-to-end acceptance scenarios |
| [`testing/vectors/core-loop.md`](testing/vectors/core-loop.md) | 58 core/Setup/Situation/Night/Challenge vectors |
| [`testing/vectors/creatures-holdings.md`](testing/vectors/creatures-holdings.md) | 52 creature/holding/Intel/keyword vectors |
| [`testing/vectors/aftermath.md`](testing/vectors/aftermath.md) | 57 aftermath/scoring/setup vectors |
| [`testing/vectors/client-ux.md`](testing/vectors/client-ux.md) | 103 client/UX/privacy/reconnect vectors |
| [`traceability.md`](traceability.md) | RC1.0 chapter → spec → data → test |
| [`build-plan.md`](build-plan.md) | Delivery phases, vertical slice, definition of done |
| [`decisions.md`](decisions.md) | Build decisions and defaults |
| [`spec-gaps.md`](spec-gaps.md) | Consolidated gap triage: integration resolutions + remaining Minor/Info defaults |
| [`testing/acceptance.md`](testing/acceptance.md) | End-to-end acceptance scenarios and release gates |
| [`client/api-usage.md`](client/api-usage.md) | Client protocol/state application, reconnect/resync, redaction, control→command map |
| [`data/validation.md`](data/validation.md) | Data build: counts, parse rules, recorded validation output (60-check run; the validator has 61 checks at `4f79012`) |
| [`data/tools/`](data/tools/) | Deterministic extraction, effect mapping and validator |

## Status

**RC1.0 rulebook frozen (all 68 review findings closed); implementation playable end-to-end but not yet feature-complete.** The specification, card/Situation data, schemas, client UX/API spec, 270 acceptance vectors, traceability and build plan are in place. At `4f79012` (audit round 3): `python3 data/tools/validate.py` 61 PASS; `npm run validate:data` 56/56; `npm test` 601 passing (19 files); vector coverage 190/270 (`testing/VECTOR-COVERAGE.md` — engine vectors bound in the registry, client vectors only when the ID is in the title of a test in a CI-run Playwright project); Playwright desktop 28 passed + 1 seed-conditional skip, tablet 28 + 1 skip, phone 2/2, all run in CI. Status and gate detail: [`BUILD-LOG.md`](BUILD-LOG.md) (release gate), [`FEATURE-COMPLETENESS.md`](FEATURE-COMPLETENESS.md), [`AUDIT-FIX-LOG.md`](AUDIT-FIX-LOG.md).
