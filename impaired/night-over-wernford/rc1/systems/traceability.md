# Traceability matrix — RC1.0 rules → spec → data → tests

**Status:** v0.1 · owner: Lead. “IDs” are the normative rule-ID prefixes in the target file. Line references inside the specs point at the frozen RC1.0 manuals.

| RC1.0 chapter / section | Specification | Data contract | Vectors |
|---|---|---|---|
| Front matter: Components, resources, cards/hands | `rules/reference-apparatus.md` (SETUP-*), `rules/core-loop.md` §0 (state model) | `data/cards.json` meta/counts | `testing/vectors/core-loop.md` setup vectors |
| Setup | `rules/reference-apparatus.md` (SETUP-*), `rules/core-loop.md` (CORE-001ff), `client/ux-spec.md` §5 | deal/queue/seed from `data/situations.json` + `cards.json` | `vectors/core-loop.md` setup; `vectors/client-ux.md` setup |
| ch.1 Scoring and winning | `rules/aftermath-scoring.md` (SCORE-*), `rules/core-loop.md` (CORE scoring hooks) | — | `vectors/aftermath.md` SCORE-VEC-* |
| ch.2 Situations (track/panel/route/clause/seals/zones/permanents/movement/Due/requirements) | `rules/situations.md` (SIT-*), `rules/core-loop.md` (SIT cross-refs) | `data/situations.json` (panels/routes/clauses/escalation/rewards) | `vectors/core-loop.md` SIT/Dawn/Day vectors |
| ch.3 The cycle (Dawn/Day/Dusk) | `rules/core-loop.md` (CORE-*; Dawn/Day/Dusk algorithms) | — | `vectors/core-loop.md` cycle/Dawn/Day/Dusk |
| ch.4 Night (beats, windows, endings) | `rules/core-loop.md` (NIGHT-*), `rules/situations.md` (due/capture) | — | `vectors/core-loop.md` Night/Challenge; `vectors/client-ux.md` |
| ch.5 Challenges (steps, sources/boosts, tools, concede/fail, World-says-no, Stun) | `rules/core-loop.md` (NIGHT-*, step algorithms), `rules/creatures-powers.md` (CRE-* effects), `rules/holdings-intel-tags.md` (INTEL-* reveal), `client/ux-spec.md` §12 | `data/cards.json` Plan/tool effect programs; `card-catalogue.md` | `vectors/core-loop.md` Challenge; `vectors/creatures-holdings.md` CRE-* |
| ch.6 Fatigue | `rules/creatures-powers.md` (CRE fatigue/effort), `rules/core-loop.md` (Dawn recovery) | `cards.json` crew effort fields | `vectors/creatures-holdings.md` CRE-* |
| ch.7 Powers | `rules/creatures-powers.md` (CRE-*: intervention prices, Drives, Strain/break/containment, anchors) | `data/cards.json` power definitions + `powerTokenDefinitions` | `vectors/creatures-holdings.md` power vectors |
| ch.8 Specialists | `rules/creatures-powers.md` (CRE-* specialist model), `rules/holdings-intel-tags.md` (HOLD-* creation) | `data/cards.json` specialists | `vectors/creatures-holdings.md` specialist vectors |
| ch.9 Intel and reveals | `rules/holdings-intel-tags.md` (INTEL-*), `rules/core-loop.md` (windows) | visibility matrix in `domain-model.md` §9 | `vectors/creatures-holdings.md` INTEL-* |
| ch.10 Aftermath | `rules/aftermath-scoring.md` (AFT-*, SCORE-*), `rules/core-loop.md` (phase contract) | `situations.json` awards/holdEffects/rewards | `vectors/aftermath.md` AFT/SCORE |
| ch.11 Factions and holdings | `rules/holdings-intel-tags.md` (HOLD-*), `rules/creatures-powers.md` (arrival contract) | `data/cards.json` holdings + factions; `situations.json` escalation/rewards | `vectors/creatures-holdings.md` HOLD-* |
| ch.12 Keywords (tags) | `rules/holdings-intel-tags.md` (keyword spec/table), `data/cards.json` keywords | `card-catalogue.md` primitive mapping | `vectors/creatures-holdings.md` keyword vectors |
| ch.13 Fine points | `rules/core-loop.md` (targeting/adjudication), `rules/creatures-powers.md` invariants | — | cross-cutting vectors |
| Part Two worked examples | integration scenarios in `testing/acceptance.md` (E2E-05..E2E-08) | full datasets | `vectors/core-loop.md` Examples 1–2; `vectors/aftermath.md` Example 2 |
| Part Three card reference | `data/cards.json`, `data/situations.json`, `rules/card-catalogue.md` | all 165 countable cards | `data/tools/validate.py` (68 checks) + `npm run validate:data` (64 checks) |
| Back matter: Timing and edge cases | `rules/reference-apparatus.md` (timing algorithms), `rules/core-loop.md` (compulsory chain) | — | vectors tagged EDGE-CORE/AFT |
| Back matter: Glossary | `rules/reference-apparatus.md` (index-not-normative contract) | `domain-model.md` field names | consistency checks in validation/audit |
| Back matter: Quick Reference | `rules/reference-apparatus.md` (mapping table) | — | `vectors/client-ux.md` |
| Manual 2 front matter (teaching layer) | `rules/reference-apparatus.md` (delta contract); Manual 2 marked derivative | — | not normative; checked for contradictions during RC1.0 review |
| Protocol / hidden information | `protocol.md` §5, §9; `architecture.md` §3 | visibility tags in `domain-model.md` §9 | `vectors/client-ux.md` privacy scenarios |
| Card effect representation | `effect-dsl.md`; `rules/card-catalogue.md` | `cards.json.behaviour` + `effects_map.py` | catalogue coverage check in validation |
| Determinism / replay | `architecture.md` §3, `domain-model.md` §10 | seed + event log schema | all vectors + replay hash gate |

## Coverage summary

- **Normative rule units:** ~650 rule IDs across the domain specs (CORE 101, CREAT/S7–S8 184, AFT/SCORE/SETUP 118, client ~230 UX/API rules).
- **Vectors:** 270 Given/When/Then scenarios (CORE 58, CREAT 52, AFT 57, client 103) + the two data validators (python 68 checks, TypeScript 64).
- **Cards/data:** 145 definitions = 165 countable cards; 30 Situations with 120 panels/720 printed routes; 13 rewards; 59 escalation entries; 8 faction musters; 13/13 World and 15/15 Troupe holdings reachable; data validators 68/68 (python) and 64/64 (TypeScript) PASS.
- **Client:** 39 screens/regions, 20 decisions, 20 speculation gaps resolved or defaulted; protocol frozen in `protocol.md` §9.
- **Open:** no blocking gaps. Remaining Minor/Info defaults are listed in `spec-gaps.md` and the owning specs.
