# RC1.0 card & Situation data — build notes and validation

**Owner:** WS4 (REF) · **Source of truth:** `manual.md` RC1.0 (`md5 d657b3238801cf60eafe5c30ab5f66af`) and `manual2.md` (`md5 63050ac746e5bffea4b1277f83445a86`). No manual edits were made.

**Files**

| File | Role |
|---|---|
| `systems/data/cards.json` | 145 definition records = 165 countable RC1.0 cards (deck copies carried in `copies`); family/kind/cost/deck/faction/keywords + parsed rules payload + curated engine `behaviour` (effect primitives). |
| `systems/data/situations.json` | 30 full Situation records: tier, final/Hold/tight, awards, per-position routes (capabilities+levels, hard/closed flags), panel effects, district, escalation, rewards, keywords, source lines. |
| `systems/data/schema/card.schema.json` | JSON Schema 2020-12 for `cards.json` (`$defs.effect` generated from `packages/data/src/primitives.ts`). |
| `systems/data/schema/situation.schema.json` | JSON Schema 2020-12 for `situations.json`. |
| `systems/rules/card-catalogue.md` | Generated behaviour catalogue: every definition mapped to engine effect primitives, windows, targets, costs, duration, state flags, custom-code flags. |
| `systems/data/tools/extract.py` | Parser/builder (manual.md → both JSON datasets + catalogue). |
| `systems/data/tools/effects_map.py` | Curated per-card engine-effect mapping (the only hand-authored rules layer). |
| `systems/data/tools/validate.py` | Python schema + count + cross-reference + source-trace validator (68 checks incl. the pinned-count check). |
| `packages/data/src/primitives.ts` | Closed payload definition per effect-primitive `type` (source of `card.schema.json` `$defs.effect`; regenerate with `npm run schema:primitives`, then `npm run sync:data`). |
| `packages/data/src/validate.ts` | TypeScript data gate (`npm run validate:data`, 64 checks). |

**Regenerate / validate**

```bash
python3 systems/data/tools/extract.py     # writes cards.json, situations.json, card-catalogue.md
python3 systems/data/tools/validate.py    # 68 checks; exit 0 = PASS
npm run schema:primitives -- --check     # card.schema.json $defs.effect == primitives.ts
npm run validate:data                    # TypeScript gate, 64 checks
```

Part Three is identical in both manuals: `manual.md:1334-2334` = `manual2.md:1618-2618` (1,001 lines, verified). All definitions cite their Part Three source line in `source.line` (validated).

## 1. Count reconciliation (RC1.0 components)

| Claim | Expected | Actual | Result |
|---|---:|---:|---|
| Total countable cards = 6+40+40+1+30+16+28+4 | 165 | 165 | PASS |
| Countable breakdown | crew 6; Troupe deck 40; World deck 40; seed power 1; Situations 30; specialists 16; holdings 28; token-only powers 4 | same | PASS |
| Reference cards = 16+28+4 | 48 | 48 | PASS |
| Troupe deck | 40 copies, 29 names (9 tools / 20 Plans; 10 tool + 30 Plan copies) | 40, 29 (9/20; 10+30) | PASS |
| World deck | 40 copies, 31 names (8 powers / 19 Plans / 4 permanents; 8+28+4 copies) | 40, 31 (8/19/4; 8+28+4) | PASS |
| Situations | 30 (19 minor / 11 major), 2 Hold: none, 120 panel rows, 720 printed routes | same | PASS |
| Specialists / holdings / attached permanents / token-only powers | 16 / 28 (13 World + 15 Troupe) / 4 / 4 | same | PASS |
| Rewards | 13 = 8 Secured (Troupe) + 5 World-concluded (World) | 13 = 8+5, all resolve to correct-side holdings | PASS |
| Escalation entries | 59 entries (10 muster-point entries, 8 distinct faction muster points, 1 Quiet) | same | PASS |
| Named power-token profiles | 9 = 4 token-only reference cards + 5 token copies of card/seed powers | 9 | PASS |
| World-holding reachability | 13/13 (RC1.0 adds the two missing muster points to Situations) | 13/13 | PASS |
| Troupe-holding reachability | 15/15 (start + Secured rewards + Invitations list) | 15/15 | PASS |
| Definitions in cards.json | 145 distinct (165 countable - deck-copy multiplicity) | 145 | PASS |
| Definition ids | unique, kebab-case | 145 unique | PASS |

## 2. Validation result — 68/68 PASS (python), plus the TypeScript gate

Two gates validate the canonical `systems/data` (both in CI): `python3 systems/data/tools/validate.py` (below) and
`npm run validate:data` (`packages/data/src/validate.ts`, a separate check set). Effect-primitive payloads are closed
per primitive `type` by the table in `packages/data/src/primitives.ts`; `card.schema.json` `$defs.effect` is generated
from it (`npm run schema:primitives`, CI `-- --check`) so both gates enforce the same payload contract. A shared mutation
corpus (`packages/data/test/mutation-corpus.test.ts`) runs crafted mutations against both gates and fails if any passes
both. The python validator isolates each section (a malformed shape is a named `FAIL … (crashed)` line, not a traceback)
and pins its check count.

```
RC1.0 data validation — 68/68 checks passed

PASS  schema: cards.json validates against card.schema.json
PASS  schema: situations.json validates against situation.schema.json
PASS  counts: countable cards = 165
PASS  counts: 165 breakdown 6+40+40+1+30+16+28+4
PASS  counts: reference cards = 48
PASS  counts: definitions = 145
PASS  decks: Troupe 29 names / 40 copies
PASS  decks: World 31 names / 40 copies
PASS  decks: Troupe tools+Plans 10+30 copies
PASS  decks: World powers+Plans+permanents 8+28+4 copies
PASS  counts: 6 crew
PASS  counts: 1 seed power
PASS  counts: 30 Situations
PASS  counts: 16 specialists
PASS  counts: 28 holdings = 13 World + 15 Troupe
PASS  counts: 4 attached permanents
PASS  counts: 4 token-only power reference cards
PASS  counts: meta.counts.byFamily equals the per-family entry counts (same keys)
PASS  situations: 30 = 19 minor + 11 major
PASS  situations: 2 Hold: none
PASS  situations: 13 rewards = 8 Secured + 5 World-concluded
PASS  escalation: 59 entries
PASS  escalation: 10 muster-point entries
PASS  escalation: 1 Quiet Situation
PASS  panels: 120 position rows
PASS  panels: 720 printed routes (120x3x2)
PASS  situations: quiet <=> no escalation; keywords = panel-granted keywords
PASS  ids: unique card definition ids
PASS  ids: situation cards match situations.json ids
PASS  cards: family/kind/deck/countsToward/controller/copies coupling
PASS  keywords: all card keywords in RC1.0 vocabulary
PASS  factions: every factioned card has a valid factionId
PASS  factions: 8 Situation factions present
PASS  factions: 8 Situation factionIds present
PASS  factions: faction name <-> factionId mapping agrees (cards, districts, grog entries)
PASS  rewards: 13 rewards resolve to correct-side holdings
PASS  escalation: 59 entries resolve to existing definitions
PASS  escalation: 8 distinct faction muster-point holdings
PASS  escalation: 9 named power-token profiles (4 token-only + 5 copies)
PASS  escalation: 6 specialist profiles referenced
PASS  escalation: printed-entry budgets hold (minor<=2/no power, major<=3/<=1 power)
PASS  escalation: exactly 8 World muster-point rows
PASS  escalation: one muster row per faction
PASS  escalation: every faction's muster point appears on a Situation
PASS  reachability: 13/13 World holdings reachable (was 11/13 pre-RC1.0)
PASS  reachability: 15/15 Troupe holdings reachable (start + rewards + Invitations)
PASS  tracks: 120 panels valid (counts, tier/tight/Hold, awards, hard/closed routes, clauses)
PASS  panels: Arcane keyword active at Working II-III and absent IV
PASS  cards: every family has its required rules payload fields
PASS  source: every definition traces to its manual.md Part Three line
PASS  cards: rulesName alias present on every definition
PASS  tokens: 9 named power-token profiles (4 token-only + 5 token copies)
PASS  tokens: every power-token profile names an arrival Situation
PASS  tokens: arrivalSources are exactly the Situations whose escalation lists the power
PASS  tokens: tokenCopy flag on the five copy powers
PASS  tokens: every escalation power entry covered by a token definition
PASS  situations: securedReward 8 / worldConcludedReward 5 convenience fields
PASS  situations: Funding holdEffects expose Aftermath-step-4 effects (II, III)
PASS  behaviour: all 145 definitions mapped to effect primitives
PASS  behaviour: all primitives are typed
PASS  behaviour: every primitive payload matches its closed per-type definition
PASS  behaviour: profile primitives agree with the card fields they restate
PASS  behaviour: custom-code cards flagged
PASS  catalogue: card-catalogue.md covers every definition
PASS  catalogue: countable-item reconciliation section present (165 total)
PASS  manuals: Part Three identical in manual.md and manual2.md
PASS  manuals: dataset source range matches the RC1.0 Part Three headings
PASS  validator: ran exactly 67 checks (no section skipped)

RESULT: PASS — 165 countable cards, 40/40 deck copies, 30 Situations (19/11), 16 specialists, 28 holdings, 4 attached permanents, 13 rewards, 59 escalation entries, 8 faction musters, 9 power-token profiles all reconcile.
```

## 3. Parsing and conversion rules

1. **Source block.** Extract `manual.md` from `# Part Three: Card Reference` to (excluding) `# Timing and edge cases` → lines 1334–2334. Every record stores `source.line`; the validator re-checks the name occurs on that line.
2. **Decks.** Rows between each deck-table header and `**Total**`; `copies` is the printed value (sums 40/40). One definition per distinct rules name; deck copies are **not** duplicated as records.
3. **Profiles.** Match `**Name** · *meta*`; parse `meta` segments (`Type, cost N`, `controller:`, `Relocate N`, `faction:`, `keyword(s):`, `Unique`, seed marker). A block runs until the next profile heading.
4. **Plans.** First body line is `Window: …`; classify `dayOnly`, `Reply`, or `intervention`; remainder is `bodyText`. Two World Plans print the whole entry on the `Window:` line (SPEC-GAP-01); for those `bodyText` duplicates `window.text` and consumers should use `behaviour.primitives`.
5. **Situation panels.** Rows `| I..V |` split into three stage cells + panel-effect cell. Stages `approach/undertaking/securing`; routes `A`/`B`; `◆` = hard; `~~…~~` = closed; route clauses split on ` AND ` as `Capability N` (capability enum + level 1–3, ≤3 clauses).
6. **Track flags.** `tight` = position index ≥ `tightFrom` (computed); `final` = last printed row. Minor: final IV / tight III; major: tight II. `Hold` = position before final, or `null` for Hold: none (holdIncome false).
7. **Closed-route rule.** Before tight: no route closed. At/after tight: exactly the non-hard route is closed; the hard route is constant across positions and matches the printed “hard routes” list. Panel `sameAs` (`As at III.`, `Funding as at II.`) is preserved and resolved for `holdEffects`.
8. **Panel effects.** Text kept verbatim; structured where the RC1.0 text is unambiguous: `scope` (global/local), `effectName`, keyword `grantsKeyword`/`removesKeyword`, `planPriceModifier`/`dayActionPriceModifier`, `gainSupplies`/`drawAction` replacements, `timing`, `barred`, `oncePerSituation`. Hold-step effects (Aftermath step 4) also appear in `situations.json.holdEffects` (the two *The Bailiff Calls the Households* Funding panels).
9. **Escalation.** Split the escalation segment on `;`. Entry types: `musterPoint` (temporary holding), `grog` (Situation faction), `specialistToken` (named specialist profile), `powerToken` (named power, optional `atFinalPosition`). `Quiet (no arrivals)` → `quiet: true`, empty `escalation`. Faction names are normalised to canonical display form + `factionId` slug.
10. **Rewards.** `if Secured, the Troupe gains *X*` → `{outcome: secured, winner: troupe}`; `if World-concluded, the World gains *X* as a permanent holding` → `{outcome: worldConcluded, winner: world}`. `holdingId` resolves against cards.json. Convenience fields `securedReward` (8) and `worldConcludedReward` (5) are also emitted for the aftermath spec.
11. **Holdings.** `Creates` cell = `GrogName (profile; keyword: K). extra`; parse contribution options (`Cap N OR …`), World intervention restriction (`… only`), Willing Hand `capabilityChoice`, keyword (zero/one), and extra rule text. `roles` are derived from the RC1.0 tables *and* the Situation data: `musterPoint` (first 8 World rows), `temporaryArrival` (referenced by a Situation muster entry), `rewardHolding` (named by a Situation reward), `establishable` (*Establish a Holding* list), `rewardOnly` (*The Moneylenders' Row*), plus `troupeHolding`/`startingHolding`.
12. **IDs / engine mapping.** `id` = kebab-case rules name (apostrophes dropped). The three Plan↔holding name pairs are disambiguated: `greybanks-gatehouse-plan` / `greybanks-gatehouse-holding`, `the-mercenary-hall-plan` / `the-mercenary-hall-holding`, `friends-at-the-archive-plan` / `friends-at-the-archive-holding`. `rulesName` = the printed rules name on every record (key for Unique). Engine state should store these ids as `definitionId` / `cardId`-definition references.
13. **Factions / keywords.** `faction` = canonical display name (`The River`); `factionId` = slug (`river`). `keywords` holds only *printed keyword values* (Magus, Ethereal, Crime, Potent 2, Cheap 1, Cheap (its own intervention) 1, Unique); Situation `keywords` holds panel-granted keywords only (`Arcane` for *The Working at the Unfinished Tower* II–III). Inert/printed words are retained, not interpreted.
14. **Engine-facing extras.** `meta.powerTokenDefinitions` exposes the 9 named power-token profiles (4 token-only definitions + 5 copies that reuse their card definition) with `arrivalSources`, matching CRE-096; the five copy powers carry `tokenCopy: true`. World power deck cards have `window.default: true` (RC1.0 prints no Window field for them; the chapter-4 default applies). Custom-code cards are flagged in `behaviour.custom` and listed in the catalogue.

## 4. Ambiguities, assumptions and SPEC-GAPs

| ID | Severity | Location | Issue | Data workaround / recommendation |
|---|---|---|---|---|
| SPEC-GAP-01 | Minor (data shape) | `manual.md:1682`, `:1685` | Two World Plans print the complete entry on the `Window:` line (*Guard the Weak Point*, *Everyone Has a Better Offer*), so `window.text` necessarily contains the effect text. | `bodyText` duplicates the line; consumers must use `behaviour.primitives`. Recommend errata split the Window sentence from the effect. |
| SPEC-GAP-02 | Minor (integration) | `manual.md:1025`, `:113` | A power card and its token copy are the same power; there is no second card definition. Engine state `permanentRef` (`game-state.schema.json`: kind/id/controller/owner/face) has no explicit card-vs-token marker. | Data exposes `tokenCopy: true` on the five powers and `meta.powerTokenDefinitions` (4 token-only + 5 copy profiles, with `arrivalSources`). CRE-090 requires uniqueness keyed on `rulesName`; recommend engine adds `isToken` to power permanents and resolves `definitionId` through cards.json. |
| SPEC-GAP-03 | Minor (vocabulary) | `manual.md:1783` | *The Ferry-Pact Notary* prints keyword “Cheap (its own intervention) 1”, not the keyword-table form “Cheap (payment) N”. | Raw printed keyword retained; `behaviour` adds `priceModifier: ownIntervention Cheap 1` with `effectiveSupplies: 0`. Recommend canonical keyword in the spec. |
| SPEC-GAP-04 | Info | `manual.md:1857`, `:1777` | Potent-effective values are printed in prose (*The Thing Beneath the Weir* “Force 1 (Force 2, because it is Potent 2)”; *The Door-Knocker* “+1 … replaced by +2”). | Data carries both `printedLevel/printedAmount` and `effectiveLevel/effectiveAmount` in primitives; engine must apply Potent (keyword rules), not hard-code per card. |
| SPEC-GAP-05 | Info | `manual.md:2018`, `:2019`, `:1988`, `:2128` | Panel `sameAs` references (“Funding as at II.”, “As at III.”) depend on “only the current panel applies”; naive stacking duplicates effects. | Data keeps `sameAs` and additionally resolves `holdEffects` (Funding at II/III). Rules spec must state panels never stack. |
| SPEC-GAP-06 | Info | `manual.md:2019` | *The Working at the Unfinished Tower* IV prints “Arcane is absent”, while keywords are per-panel; an explicit “remove” could be read as an effect that persists. | Data encodes `removesKeyword` for clarity but consumers should treat a keyword as active only when the current panel grants it. |
| SPEC-GAP-07 | Info | `cards.json` vs `situations.json` | Each Situation appears as a summary index row in cards.json and as the full record in situations.json (intentional: cards.json is the 165-card index). | Validation asserts ids match. Treat `situations.json` as canonical for track/panel/escalation/reward data; cards.json rows are identity/index entries only. |
| SPEC-GAP-08 | Info | `manual.md:1554-1599` | Card World-power profiles print no Window field; the default (stage Challenge or Work an anchor) lives in chapter 4, not on the card. | Data marks `window.default: true` with the chapter-4 text. |
| SPEC-GAP-09 | Info | `manual.md:1631` | *The Bailiff's New Posting* moves a power as a Day Plan (1 Supply) and cannot retrieve from reserve, unlike the Relocate action (2 Supplies, reserve reach). | Data encodes `cannotTakeFromReserve`, marker/attachment preservation and no-Drive-replay; engine must treat it as a printed exception (chapter 13 “printed effects”). |
| SPEC-GAP-10 | Info (cross-spec) | `manual.md:1587`, `:1635`, `:1685` | Three cards require the forced-choice window (step 2b). CORE/CREAT specs reference a step 2b and `ForcedChoiceResolved`; data encodes `timing: afterInvocationDrivesBeforeReply`. | No data gap; keep the protocol step 2b authoritative for *The River Keeps Its Price*, *Shelter on Their Terms*, *Everyone Has a Better Offer*. |
| SPEC-GAP-11 | Info | `manual.md:1732` | *Practical Deputy*'s alternate mode depends on the optional Advanced Situations module, which is “not included in this release”. | Data flags `moduleAlternate` with `absentFromRelease: true`; engine must ignore the alternate in base play (ordinary Force option remains). |

**Count-vs-brief note.** The assigned brief expected **59 escalation entries** and **8 faction musters**; RC1.0 keeps 59 printed entries (the two reachability fixes replaced the first grog entry with a muster-point entry on *The Saint's Bones Go Missing* and *The Wool Price Falls* rather than adding entries). Actual: 59 entries, **10 muster-point entries** covering **8 distinct faction muster points**, all 8 factions represented. Both numbers are validated above.

## 5. Coverage note

Read for extraction/cross-check: `manual.md` Part Three in full (1,001 lines, including the new `### Token-only World powers` subheading); ch.1 scoring, ch.2 Situations/tracks, ch.3 Day and Dusk, ch.4 Night/interventions/Replies, ch.7 Powers, ch.8 Specialists, ch.11 holdings/grog profiles/escalation/rewards, ch.12 Keywords/attached permanents/anchor, ch.13 fine points, Timing appendix, Glossary and Quick Reference for terminology checks. Verified RC1.0 manual pair identity for Part Three and Components.

Not verified / out of scope: the optional Advanced Situations module (absent from the release by design), art/rendering, live-play balance, and the Manual 2-only tutorial prose. Physical deck randomness/order is an engine concern; the data supplies the fixed copy pool (40/40). Data reflects `manual.md` md5 `d657b3238801cf60eafe5c30ab5f66af`.
