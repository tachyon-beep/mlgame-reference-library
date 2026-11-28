# Chapter map — *Night Over Wernford (RC1.0)* (both manuals)

**Purpose.** A chapter-by-chapter decomposition of the two manuals, giving for every chapter unit its line range, what it does, which game systems it defines or uses, and where it interfaces with other chapters. This is the structural index for the systems-engineering analysis in `systems-analysis.md`.

**Corpus.** `manual.md` (2,517 lines, the base rulebook) and `manual2.md` (2,798 lines, the teaching companion). `manual2.md`'s Part One, Part Three and back matter are **byte-identical** to `manual.md`'s; Manual 2 adds unique teaching front matter and expands Examples 1, 2 and 4. Offsets: Part One +176 lines, Part Three/back matter +281 lines, Components/Setup +21 lines.

**Chapter unit** = H1/H2 heading block. Both manuals have **41 units**. Manual 1: 8 front-matter units + Setup + 13 rule chapters + 4 worked examples + 11 reference chapters + 4 back-matter units. Manual 2 replaces Manual 1's front matter with 6 teaching units and adds "A first cycle, step by step", and contains the same 13 rule chapters, 4 examples (two expanded), 11 reference chapters and 4 back-matter units.

> **Revision status (3 November 2026):** this document analyses the **pre-revision baseline** (`old/manual.md`, git `HEAD`). The rulebooks have since been revised; the per-finding verdict on the new text is in **`FIX-VERIFICATION.md`** (9 fixed, 14 partial, 43 open, 1 superseded, 1 regressed, plus 10 new issues).

**How to read:** "Defines" = systems whose canonical rule is in this chapter; "Uses" = systems defined elsewhere that this chapter operates; "Interfaces" = the hand-offs that matter for later analysis.

---

## 1. Manual 1 — `manual.md`

### Front matter and apparatus (units F-01 … F-08, S-01)

| Unit | Chapter | Lines | Purpose | Defines | Uses | Interfaces / analysis notes |
|---|---|---|---|---|---|---|
| F-01 | Title, pitch and feature list | 1–28 | Sets the two-player premise, the Troupe/World roles, the win condition feel, and eight design promises ("every Night is a heist with a clock", "imperfect success is real", etc.). | — (orientation only) | Core concepts by name only | Promises here are tested against the rules: sealing routes, imperfect success (Salvage), World can win outright, anchors, hiring. Any promise the rules do not deliver is a GAP candidate. |
| F-02 | Free to play; what you need | 29–47 | Licence stance (CC BY-SA 4.0), component inventory (165 cards), proxy guidance. | Card inventory; proxy practice | Part Three card definitions; Components | Inventory numbers must reconcile with Part Three (see `counts-audit.tsv`); link to `manual-2.html` is dangling. |
| F-03 | How the game works | 48–65 | Five-phase summary, five live Situations, ten-cycle limit, win condition, and a one-paragraph "Night in thirty seconds" example. | Phase names and order; win condition headline | ch.3 (cycle), ch.1 (scoring), ch.5 (concede/Salvage) | Summary copy of ch.3 procedures — drift risk; "Night in thirty seconds" mixes concede and Salvage without defining them. |
| F-04 | Two sides, two games | 66–84 | Asymmetry model for the two players (information, initiative, means, presence, scoring, losing mistake) and tempo guidance. | The asymmetry doctrine | ch.1, ch.3, ch.9, ch.11 | This is the interface contract between the two player economies; check whether rules elsewhere preserve the stated asymmetry. |
| F-05 | The world of the game | 85–101 | Setting, Greybank's six crew, the World as a district rather than a villain. | Faction/setting tone (no rules) | ch.11 (factions), Part Three crew profiles | Manual 2 rewrites this material (m2 F-02) with a crew table — duplicate presentation of the same canon. |
| F-06 | Components | 102–127 | Physical component list: cards, tokens, markers, counters, covenant area, table conventions. | Token/definition distinction; marker inventory; table conventions | Part Three; ch.2 (permanents), ch.9 (slips), ch.11 (source links) | "Token" vs "card" vs "counter" vocabulary originates here; the marker list is the de facto state-variable inventory for the whole game. |
| F-07 | Resources at a glance | 128–140 | Resource table: Supplies, Vis, Intel, effort, Day actions, responses; start/gain/max. | Resource ceilings and refresh | ch.3 (Dawn/Dusk), ch.5 (effort), ch.11 (Hire) | Single-table model of six economies; check consistency against chapter-level restatements. |
| F-08 | Cards, hands and limits | 141–157 | Crew definition; hand/deck/discard; opening hand, draw, hand-limit 7 at Dusk; tools/Plans states; three-prepared limit; three-crew commit limit; rules-name/lore-subtitle rule; reading path. | Card zones; Plan states; copy-limit/name rule | ch.3 (Day/Dusk), ch.4 (invoke), Part Three | "One-shot" first appears here (undefined); rules-name vs lore subtitle conflicts with holdings sharing card names (GAP-L-08). |
| S-01 | Setup | 158–191 | Seven-step setup: seats; deal five minors at I/II/III/I/II + 13-card queue + 12 aside; seed power in the first II; opening arrivals and up to three specialists; starting resources; draw five; first Dawn specifics; "reading the opening". | Deal procedure; opening arrivals; seed power placement; opening specialist placement | ch.2 (tracks/arrivals), ch.11 (escalation), ch.7 (power), ch.8 (specialists), ch.9 (hidden) | Opening state is the initial condition for every simulation; "publicly places … face up or face down" is ambiguous (GAP-L-07); opening narrative matches the 19-minor/11-major data. |

### Part One — the rules (chapters 1–13)

| Unit | Chapter | Lines | Purpose | Defines | Uses | Interfaces / analysis notes |
|---|---|---|---|---|---|---|
| 1 | Scoring and winning | 194–216 | Point sources table, "recorded then awarded together" ledger, Situation-income cap 4, end-of-game check, match concession. | Scoring ledger; cap; end condition | ch.10 (award at step 7), ch.5 (concession), ch.8 (Hold), ch.11 (card points) | Three vocabularies (recorded/pending/awarded) meet here — see GAP-L-04; one card-specific rule (*Luck Borrowed at the Fair*) is embedded in the core scoring table. |
| 2 | Situations | 217–364 | The Situation model: track of positions I–V, panels, routes/clauses, Hold position, tight threshold, awards, tier; Seals; zones and reserve; permanents (card vs token); how Situations move; Due; requirements and clause levels. | Situation state machine; route/clause grammar; zone model; permanence model; movement rules; Due | ch.3 (drift/Steer), ch.5 (Challenge), ch.10 (capture), ch.11 (arrivals), ch.12 (tags) | Canonical data model for the whole game; table-diagram track range I–IV is stale vs final position V (GAP-L-01); "only current panel applies" is a key invariant restated in several chapters. |
| 3 | The cycle | 365–459 | Phase control flow: Dawn (drift, refill, arrivals, recovery; resets, fatigue/effort, income); Day (alternating actions; passing; Intel-reveal window; action tables for both players); Dusk (discard, Intel, commit/decline, responses); Night launch. | Cycle state machine; Day-action list; Steer/Introduce/Relocate/Contain/Demobilise/Recruit/Seal/Day-only-Plan/Deploy/Hire actions; Dusk commitment | ch.2, ch.4, ch.5, ch.6, ch.7, ch.8, ch.9, ch.10, ch.11 | Largest rule surface in the book; duplicate efforts with ch.4 (Reconnoitre) and ch.11 (Hire); containment appears here, ch.7 and ch.10. |
| 4 | Night | 460–530 | Night control flow: five beat actions (Challenge, Reconnoitre, Regroup, Work an anchor, Withdraw); intervention/Reply windows; stages and ending taxonomy; the single-intervention rule (six intervention types); Reply rules; reveal/discard/Cast timing. | Night action set; ending taxonomy; intervention/Reply grammar; response spend | ch.5 (Challenge steps), ch.7 (power activation), ch.8 (specialist), ch.9 (reveal), ch.10 (outcomes) | Nested budget model (beat/response/Reply) is the most interface-dense part; "one answer to each World move" is the stated invariant. |
| 5 | Challenges | 531–688 | The Challenge procedure: seven steps; declaration/Intel; intervention; Reply; pending effects; allocation/freezing; base Cast/Counter-Magic; satisfaction; sources and boosts; tools; concede-or-fail; the "World says no" effect list; Stun. | Challenge state machine; source model (leader/assistant/external/boost); freezing; concession; Stun | ch.2 (routes), ch.3 (beats), ch.4 (window), ch.6 (Fatigue), ch.7 (Strain/break), ch.12 (tags) | Core conflict resolution engine; "sources never change after step 5" is a key invariant; tools/push/Vis are the three boost routes (all duplicated in card text). |
| 6 | Fatigue | 689–701 | One Fatigue marker per person; new/old sides; effects (can't push; Dawn effort cap); removal by Rest and Aftermath close. | Fatigue state machine | ch.3 (Dawn/Aftermath), ch.5 (Push), ch.10 (step 8) | Tiny chapter that duplicates recovery rules elsewhere (Rest/Regroup/Dawn) — good testbed for CD-02/EDGE-L-01. |
| 7 | Powers | 702–747 | Power and World-power definitions; activation (safe/Overdrive); Drive triggers; breaking; anchors; containment. | Power mechanics: Strain 0–3, intervention, Drive, anchor, break, containment | ch.4 (activation window), ch.10 (containment), ch.12 (tags/anchors), Part Three powers | Parallel definition with ch.8 (specialist) — duplicated creature-type machinery (CD-17); four restatements of Unique across ch.7/11/12/glossary. |
| 8 | Specialists | 748–763 | Specialist and World-specialist definitions; assignment; local intervention; persistence; removal by Disperse/anchor; Relocate. | Specialist mechanics | ch.3 (Recruit), ch.4 (intervention), ch.11 (removal), ch.12 (anchors) | Deliberately asymmetric twin of powers; "world specialist has intervention+anchor but no Strain/Drive" is a parameter difference, not a type difference — merge candidate (CD-04/17). |
| 9 | Intel and reveals | 764–800 | Hidden World creatures and identity records; reveal triggers; Intel's single job; three spend windows; reveal semantics; public/private knowledge split. | Concealment model; Intel resource; reveal rules; knowledge model | ch.3 (Dusk), ch.4 (step 1b), ch.11 (entry choices), ch.12 (Hidden tag) | Two reveal mechanisms (Reconnoitre vs Intel spend) — see CD-03; knowledge model is the "interface contract" for bluffing; hidden-entry option is stated once and omitted elsewhere (CD-08). |
| 10 | Aftermath | 801–866 | Eight-step close: containment; capture; departures/awards; Hold; cap; sacrifice; award/end check; close cycle; plus departures-and-recovery five-step procedure. | Cycle-close state machine; scoring pipeline; departure/recovery model | ch.1 (scoring), ch.2 (positions), ch.11 (holdings/rewards) | Ordering is the most consequential edge-case surface in the game; duplicated reward-placement rule with ch.11 (GAP-L-02); capture/"concluded" semantics need checking. |
| 11 | Factions and holdings | 867–1008 | Factions, domains/details; holdings and Hire; Troupe covenant; live grog profiles (base/current/creation/source); enhancing and named create-or-enhance; support places; World/Troupe grogs; escalation lines (arrival order, arrival kinds, capacity, budget, Unique/summon); rewards. | Faction model; holding model; grog/profile model; arrival model; reward model | ch.2 (zones), ch.3 (Hire), ch.4 (intervention), ch.7/8/9, ch.10 (rewards), ch.12 (tags), Part Three | Largest reference chapter; five holding nouns (temporary/permanent/source/reward/muster) = CD-14; arrival vs summon vs recovery vs relocate = movement vocabulary cluster; name collision between card and holding names. |
| 12 | Tags | 1009–1065 | The tag system and the tag table (Ethereal, Bound, Fragile, Hidden, Unique, Barred, Cheap, Costly, Potent, Attach, Anchor, Magus/Crime/factions/domains/details, Arcane/Engineering, Spell, Stunned/Fatigued); grog keywords; payment order; attached permanents; working an anchor on a creature. | Tag/effect vocabulary; cost-modifier algebra; attachment model; anchor targets | ch.2, ch.4, ch.5, ch.6, ch.7, ch.9, ch.11 | Overloaded vocabulary (tag/keyword/trait/printed word = CD-05); "Bound" homonym (CD-07); the tag table is the de facto effect-type taxonomy. |
| 13 | Fine points | 1066–1083 | Adjudication doctrine: price changes; target/control rules; results-over-fiction; satisfy vs clear; "different things stay different"; every-effect anatomy; no hidden machinery. | Meta-rules for reading cards; separation doctrine | all | This is the closest thing to a systems-engineering statement of invariants ("no general stack of effects"); useful cross-check for accidental duplicates (it explicitly disambiguates several lookalike mechanics). |

### Part Two — worked examples

| Unit | Chapter | Lines | Purpose | Defines | Uses | Interfaces / analysis notes |
|---|---|---|---|---|---|---|
| P2-1 | Example 1: The drowned records | 1088–1181 | Full cycle walkthrough: Day prep, Dusk commit, Approach/Undertaking/retry/Regroup/Securing, Aftermath steps. | — (validation case) | ch.3–5, ch.7, ch.9, ch.10 | Canonical worked trace; Manual 2 expands it (+56 lines) — compare for drift. |
| P2-2 | Example 2: A crowded reckoning | 1182–1226 | Aftermath adjudication of multiple conclusions, Holds, cap and sacrifice. | — (validation case) | ch.1, ch.10, ch.11 | Best test of the scoring/cap ordering; Manual 2 expands (+16 lines). |
| P2-3 | Example 3: The bailiff bricks up the back stair | 1227–1254 | Seal-heavy Situation: route control, zero-point job, Funding, reward holding. | — (validation case) | ch.2 (seals), ch.3 (Seal), ch.10, ch.11 | Matches Manual 2 verbatim. |
| P2-4 | Example 4: Anchors and vanishing help | 1255–1284 | Interactions: grog anchors, attachment cleanup, changed requirements, source removal, Steer. | — (validation case) | ch.2, ch.7, ch.12, ch.10 | Manual 2 expands (+33 lines); dense edge-case coverage. |

### Part Three — card reference

| Unit | Chapter | Lines | Purpose | Defines | Uses | Interfaces / analysis notes |
|---|---|---|---|---|---|---|
| P3-01 | The decks | 1289–1362 | Two 40-card deck tables (Troupe *Stone, Ash and Water*; World *Pressures and Obligations*) with type/cost/copies. | Deck composition, copy counts | ch.3 (cards), Part Three entries | Arithmetic reconciles (verified in `lead-checks.md` §3). |
| P3-02 | Starting Troupe crew | 1363–1377 | Six starting creature profiles (Aelia power; five specialists). | Starting profiles | ch.7, ch.8, ch.11 | Aelia is a "power" with effort, not a World power — same word, two systems (glossary Power). |
| P3-03 | Troupe tools | 1378–1403 | Nine tool profiles (six table rows + three prose entries): contribution and Day passives. | Tool data | ch.3 (Deploy), ch.5 (carry/use), ch.12 (Attach) | Tool count matches deck table. |
| P3-04 | Troupe Plans | 1404–1500 | Twenty Plan definitions with windows/effects, including named create-or-enhance cards and Day-only Plans. | Plan data; Day-only modifiers; named create-or-enhance | ch.3, ch.4, ch.5, ch.11, ch.12 | "One-shot"/preparation wording in rules must match these windows — check each Plan for window text drift. |
| P3-05 | World powers | 1501–1553 | Nine power profiles (eight deck powers + the seed *Custodian Under Water*). | Power data (intervention/Drive/anchor/faction/keyword) | ch.7, ch.9, ch.11 | Every profile repeats the same schema — a natural place to check schema consistency. |
| P3-06 | World Plans | 1554–1639 | Nineteen World Plan definitions (interventions, Day-only plays, attached permanents' parents). | Plan data | ch.3, ch.4, ch.11, ch.12 | Night Plans have printed windows and costs; the World's once-per-Night hand-play rule interacts with all of them. |
| P3-07 | Attached permanent cards | 1640–1663 | Four attached-permanent definitions (Trick Cane, Standing Arrangements, Paid in Advance, Writ of Personal Attendance). | Attachment data | ch.3 (Deploy), ch.12 (Attach), appendix cleanup | Attachment cleanup rules are in the appendix; card text assumes them. |
| P3-08 | World specialists | 1664–1743 | Sixteen standing specialist profiles (opening placement and Recruit choices). | Specialist data | ch.8, ch.9, ch.11 | Many share the same "pay 1 response + 1 Supply, modify a clause" skeleton — schema duplication; some reference the optional module. |
| P3-09 | Holdings | 1744–1810 | Twenty-eight holding definitions (13 World, 15 Troupe) with hire price and grog profile; eight faction muster points; **plus the four token-only power definitions appended under the same H2** (32 entries, no subheading). | Holding data; grog profiles | ch.11 (Hire/Enhance/rewards), ch.2 (zones) | Muster-point rows are both table rows and the default-grog source for arrivals — dual use (CD-14). |
| P3-10 | Situations (base pool) | 1811–2097 | Eighteen Situation cards: tier, track/final/Hold/tight, awards, per-position route tables, panel effects, faction/domain/detail, escalation line, reward. | Situation dataset | ch.2, ch.3, ch.10, ch.11 | Dataset is internally consistent (19 minor/11 major; final V case); panel trait changes (Arcane) are test cases for EDGE-L-05. The Situation reference promises a 'keyword' field that the data prints as domain/detail (GAP-15). |
| P3-11 | Situations of the factions | 2098–2283 | Twelve faction-flavoured Situation cards. | Situation dataset | ch.2, ch.3, ch.10, ch.11 | Same schema as P3-10; combined 30-card pool. |

### Back matter

| Unit | Chapter | Lines | Purpose | Defines | Uses | Interfaces / analysis notes |
|---|---|---|---|---|---|---|
| B-01 | Timing and edge cases | 2284–2331 | Three appendix procedures: reading changed requirements mid-attempt; Ethereal cleanup at attempt close; attachments when pieces leave. | Edge-case procedures for panel change, Ethereal, attachment cleanup | ch.2, ch.5, ch.7, ch.12 | This appendix is itself a patch over duplicated systems — every item here points to a mechanism with multiple owners. |
| B-02 | Glossary | 2332–2463 | 125-term glossary with see references. | Term definitions (summary layer) | all | Zero orphan terms (each is used before the glossary); but it duplicates chapter rules and has known gaps (Status, Bound-homonym, Source-polysemy). |
| B-03 | Setup + Quick Reference | 2466–2505 | One-page setup recap, phase/action checklists, Challenge reminder, Aftermath checklist, "Remember" list. | Procedure summaries | all | Third copy of core procedures; a key drift source (verify every line against chapters). |
| B-04 | Credits and licence | 2506–2518 | Licensing and provenance. | — | — | Only non-rules content in the book. |

---

## 2. Manual 2 — `manual2.md` — what is different

Manual 2's shared blocks are byte-identical (Components L123–212; Part One L368–1260; Part Three L1566–2565; back matter L2565–2798). Only the units below carry new or changed text. Its purpose is teaching, not a second ruleset: the risk is that its explanations are a second specification of the same systems (see CD-20 and the PROC register).

| Unit | Chapter | Lines | Delta vs Manual 1 | Systems emphasised | Analysis note |
|---|---|---|---|---|---|
| F-01 | Title, pitch, companion note | 1–22 | New framing: dated "teaching companion", different vignette, explicit "both players are trying to win", six-beats/three-stages summary, end condition, base-game note. | Overview; win condition | More explicit "the World is not a referee" statement than Manual 1 — check consistency with ch.10 Aftermath (no intervention/Reply windows). |
| F-02 | Wernford and the six from Greybank | 23–43 | New setting section with a crew table and "what is at stake" column; replaces Manual 1's prose (m1 F-05). | Setting/canon | Duplicate presentation of the same canon; check crew facts match Part Three profiles. |
| F-03 | How a cycle feels | 44–59 | New phase-decision table plus tempo/material paragraphs; duplicates ch.3 and m1 F-04. | Cycle summary; asymmetry | Second summary of ch.3 procedures — drift check against ch.3 and Quick Reference. |
| F-04 | Find your way through the book | 60–65 | New reading-path guidance and internal links. | Navigation | Link targets cross-checked: all internal anchors resolve; no external refs here. |
| F-05 | Read the table before you deal | 66–86 | New 15-term table-vocabulary table (Situation, queue, zone, arrivals, permanent, attach, token, crew, power, specialist, Steered marker, holding/Hire, Enhance, covenant, Plan, reserve/resolved pile). | Vocabulary subset | Duplicates the glossary's definitions; divergences here would be high-impact for new players (PROC delta audit). |
| F-06 | Table diagram | 87–122 | New full-layout ASCII diagram (players' decks/hands/discards, reserve, queue, zones, resolved pile, tracks, covenant, equipment). | Physical table model | Duplicates Manual 1's ch.2 diagram with a different, expanded layout; Manual 1's copy has the stale track range. |
| F-07 | Components, resources, cards/hands | 123–178 | Byte-identical to m1 102–157 (+21 offset). | — | No delta. |
| S-01 | Setup | 179–212 | Byte-identical to m1 158–191 (+21). | — | No delta. |
| T-01 | A first cycle, step by step | 213–367 | New: full guided opening — district and arrivals, both hands, first Dawn, Day, Dusk, beats 1–3 (Approach/Undertaking/Securing), Aftermath, Dawn 2. | Whole core loop | A second worked trace alongside Part Two Example 1; check it agrees with the rules chapters beat for beat (CORE/PROC overlap). |
| CH1–CH13 | Part One | 368–1260 | Byte-identical to m1 192–1084 (+176). | — | No delta; all Manual 1 rule findings apply. |
| P2-1 | Example 1 | 1264–1413 | Expanded +56 lines vs m1 1088–1181. | Challenge/Aftermath trace | New material includes Aftermath steps 7–8 labelling and more intervention detail — compare with ch.10 and m1 example (drift check). |
| P2-2 | Example 2 | 1414–1474 | Expanded +16 lines. | Aftermath/cap | Extra scoring detail; check cap arithmetic still agrees with ch.1/ch.10. |
| P2-3 | Example 3 | 1475–1502 | Identical. | — | — |
| P2-4 | Example 4 | 1503–1565 | Expanded +33 lines. | Anchors/attachments/cleanup | Extra cleanup and source-change detail; check against B-01 appendix. |
| P3-01–11 | Part Three | 1566–2565 | Byte-identical to m1 1285–2284 (+281). | — | No delta. |
| B-01–04 | Back matter | 2565–2798 | Byte-identical to m1 2284–2517 (+281). | — | No delta. |

---

## 3. Chapter → findings index

Every chapter unit is mapped to the consolidated findings whose primary evidence sits in its line range; the generated table is in `.team/chapter-findings.md`. Densities: ch.3 The cycle (10), ch.10 Aftermath (8), ch.7 Powers and ch.11 Factions and holdings (7 each), ch.5 Challenges (4), ch.4 Night (3), ch.9 Intel (3), glossary (3). The mapping is regenerated from `.team/register.csv`, so a finding's chapter home and the register never drift.

## 4. System → chapter traceability (where each system is defined / operated / restated)

| System | Canonical definition | Operated in | Restated (drift surface) |
|---|---|---|---|
| Scoring & points ledger | ch.1 (194–216) | ch.10 (818–841), Quick Ref (2468, 2498–2500) | ch.3 phase table (60), m2 F-03, m2 examples |
| Situation track/panel/routes | ch.2 (217–260) | ch.5, ch.10, Part Three data | ch.3 Dawn (382), Quick Ref (2476), m2 term table |
| Seals | ch.2 (241–259) | ch.3 Day (436), ch.10 step 3 (815) | summary in F-03/F-04, m2 F-03 |
| Zones/permanents/reserve | ch.2 (261–287) | ch.3, ch.9, ch.10, ch.11 | Quick Ref "Remember" (2502), m2 diagram |
| Cycle/phase control | ch.3 (365–459) | ch.4, ch.10 | m1 F-03, m2 F-03, Quick Ref |
| Day actions | ch.3 (393–442) | ch.4 (Night equivalents), ch.11 | Quick Ref (2479–2481), m2 F-03 |
| Night beats/endings | ch.4 (460–530) | ch.5, ch.10 | Quick Ref (2483–2498), m2 F-03 |
| Challenge procedure | ch.5 (531–688) | examples, card windows | Quick Ref (2487–2496), m2 T-01 |
| Fatigue/effort | ch.6 (689–701) + ch.3 Dawn (389) | ch.5, ch.11 (effort belongs to profile), ch.10 step 8 | Quick Ref, glossary, m2 F-03 |
| Powers/Strain/Drives/anchors | ch.7 (702–747) | ch.4 (507), ch.10 (807), ch.11 (981–984) | ch.8 parallel, ch.12 anchors, glossary |
| Specialists | ch.8 (748–763) | ch.3 (435), ch.4 (510), ch.11 (910, 954) | glossary, Part Three profiles |
| Intel/reveals/hidden | ch.9 (764–800) | ch.3 (399, 421, 447), ch.4 (473, 557), ch.11 (768–772) | ch.12 Hidden, Quick Ref, m2 diagram |
| Aftermath/departures/recovery | ch.10 (801–866) | next-cycle Dawn (384), ch.11 (912–915, 990–995) | Quick Ref (2500), m2 example |
| Factions/domains/details | ch.11 (879–897) | ch.11 arrivals/rewards, Part Three | glossary |
| Holdings/Hire/profiles | ch.11 (899–948) | ch.3 (411), ch.10 (820), Part Three holdings | glossary, Quick Ref (2502) |
| Escalation/arrivals/summon | ch.11 (966–988) | ch.3 Dawn (383), ch.10 | Quick Ref, m2 F-05 |
| Tags/effects/costs | ch.12 (1009–1065) | all card text | glossary, Quick Ref |
| Adjudication doctrine | ch.13 (1066–1083) | appendix | — |
| Card data | Part Three (1285–2284) | all rules | deck tables, m2 term table |
| Edge-case procedures | B-01 (2284–2331) | ch.4/5/7/12 references | glossary see-refs |
| Term definitions | Glossary (2332–2463) | all | m2 F-05 term table |

---

## 5. Coverage and open items

- Every Manual 1 unit is covered above; all 41 are accounted for.
- Manual 2 deltas are listed for all 41 units (23 shared-identical units are flagged, not duplicated).
- Per-chapter content notes, open questions and finding IDs are merged from the analysts' `chapter-rows-*.md` files into a companion table in the final report appendix (`systems-analysis.md`, Appendix B).
- Known chapter-level issues at time of writing: stale track range in the Manual 1 table diagram (GAP-L-01); duplicated reward-placement rule with missing fallback (GAP-L-02); dangling `manual-2.html` and optional-module references (GAP-L-03); Manual 2's teaching front matter is a second specification of ch.3/ch.9/ch.10 systems (CD-20).
