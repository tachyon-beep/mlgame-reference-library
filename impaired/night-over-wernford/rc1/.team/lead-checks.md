# Lead verification checks (v0.1)

Independent mechanical checks made while analysts work. These are *evidence for the final report* — not yet the register; final IDs are assigned at merge. All line numbers verified against current `manual.md`.

## 1. Corpus structure (verified)

- `manual.md` 2,517 lines; `manual2.md` 2,798 lines.
- Byte-identical blocks: Components+Setup (m1 102–191 = m2 123–212), **Part One** (m1 192–1084 = m2 368–1260), **Part Three** (m1 1285–2284 = m2 1566–2565), **back matter** (m1 2284–2517 = m2 2565–2798).
- Manual 2 unique: front matter m2 1–122 + "A first cycle, step by step" m2 213–367. Part Two: Example 1/2/4 expanded (m2 1264–1565), Example 3 identical.
- Chapter-level units: 41 per manual (H1/H2). 132 headings H1–H3 in m1; 141 in m2.

## 2. Internal link / cross-reference audit

- 47 internal `#anchor` links in manual.md: **0 broken**.
- Dangling external references: `manual-2.html` (manual.md:44) — the sibling file in this folder is `manual2.md`; `additional-material/advanced-situations.md` (manual.md:120, manual2.md:141) — neither file nor `additional-material/` exists.
- In-text "chapter N" references resolve to existing chapters 1–13; "chapters 1–10" (manual.md:154), "chapters 11–13" (511, 1033, 2465), "chapters 5–6" (1033) all valid.
- All "Aftermath step N" references resolve to the 8 numbered steps in ch.10; "step 7" (award/end check) is used consistently in ch.1, ch.10, Quick Reference and Manual 2's Example 1. No step-numbering defect found. (The earlier suspicion of a 7-vs-8 mismatch is refuted: step 7 = award/end check, step 8 = close.)

## 3. Count / dataset audit (independent of analyst-reference)

| Claim | Source | Checked count | Verdict |
|---|---|---|---|
| 165 cards total | Components manual.md:104–120 | 6 crew + 40 Troupe deck + 40 World deck + 1 seed + 30 Situations + 16 specialists + 28 holdings + 4 power refs = 165 | ✅ |
| Troupe deck 40 | manual.md:1291–1322 | 29 entries; 10 tool copies + 30 Plan copies = 40 | ✅ |
| World deck 40 | manual.md:1324–1357 | 31 entries; 8 power + 4 permanent + 28 Plan copies = 40 | ✅ |
| 30 Situations | manual.md:1811–2283 | 18 + 12 = 30 (19 minor, 11 major) | ✅ |
| Setup deals 5 minors | manual.md:164–165 | 19 minors ≥ 5; remaining 25 = 14 minor + 11 major; queue 13 / aside 12 works | ✅ |
| 16 World specialists | manual.md:1666 | 16 profiles listed (Sadistic Fey … The Visitor Who Knows a Better Way) | ✅ |
| 28 holdings (13 World + 15 Troupe) | manual.md:1744–1810 | 28 table rows: 13 World (8 muster points + 5 others) + 15 Troupe | ✅ |
| 4 attached permanents | manual.md:1640–1663 | 4 cards | ✅ |
| 9 World power profiles | manual.md:1501–1553 | 8 deck powers + seed *Custodian Under Water* | ✅ |
| 19 Troupe Plan / 9 tool profiles | manual.md:1378–1500 | 20 Troupe Plan names match deck table; 9 tool names | ✅ |

Situation metadata consistency (parsed all 30):
- Minors: all final position **IV**, tight from III, Hold at III except 2 with Hold: none — matches setup text (manual.md:186).
- Majors: 9 final **IV**, 1 final **III** (*The Boundaries That Moved*), 1 final **V** (*The Working at the Unfinished Tower*), all tight from II.
- Hold position = the position before final in every case (IV→III, III→II, V→IV). ✅
- Escalation budget rule (manual.md:986): all 19 minors ≤2 arrivals and no power; all 11 majors ≤3 arrivals and ≤1 power. ✅
- Every Situation has two routes (A/B) per stage; hard route ◆ marked; seal rules operate on routes. No malformed track found.

**Defect found:** the "table at a glance" diagram in ch.2 says `SITUATION card (track I-II-III-IV, current panel)` (manual.md:296) while ch.2:225 defines the final position as "between III and V" and *The Working at the Unfinished Tower* prints final position **V** (manual.md:1961). Stale diagram/spec contradiction (GAP candidate; Minor, but misleading). Manual 2's separate table diagram (manual2.md:91–119) omits the track range, so it does not repeat the error.

## 4. Systematic near-duplicate rule scan (sentence similarity)

Method: extracted 1,461 rule sentences (skipping card tables/headers), candidate pairs by shared content words, then SequenceMatcher ≥0.62, excluding card-card and glossary-glossary pairs. Top findings:

| Similarity | Locations | Pair | Interpretation |
|---|---|---|---|
| 0.94 | manual.md:234 / 823 | "Hold: none pays no Hold income and never marks a Hold paid" vs "records no Hold income…" | Same rule restated in ch.2 and ch.10 with pay/record drift; duplicated maintenance surface |
| 0.90 | 706 / 752 | "A power is a creature type available to either player" / "A specialist is…" | Parallel Troupe/World creature-type definitions — structural duplication |
| 0.86 | 442 / 627 | tool Day passive "without being carried" / "whether or not it is carried" | Same tool rule restated in ch.3 and ch.5 |
| 0.84 | 512 / 951 | Complicate "must change that requirement, cannot add" / grog "must change a requirement, cannot add… or affect an anchor" | Parallel intervention-modifier wording |
| 0.80 | 820 / 994 | reward placement rule; ch.10 copy adds "if none remains, put it in reserve", ch.11 copy omits the fallback | **Duplicate rule with a missing fallback in one copy** — genuine divergence (GAP) |
| 0.79 | 390 / 2476 | Dawn income (3 Supplies, 1 card, 4 actions) — ch.3 vs Quick Reference | Expected summary layer; check for drift |
| 0.75 | 743 / 807 | containment by response+Supply — ch.7 vs ch.10; ch.10 adds "repeating while it can afford to" | One procedure, two texts |
| 0.74 | 820 / 994 | reward holding order wording | as above |
| 0.70 | 321 / 333 | "World never moves a Situation forward" restated twice in ch.2 | Deliberate emphasis; still duplicated invariant |
| 0.70 | 970 / 125 | highest-reached marker convention restated (ch.11 vs ch.2/components) | Duplicated convention |
| 0.68 | 964 / 960 | Willing Hand capability-choice rule stated twice in ch.11 | Duplicated rule within one chapter |
| 0.66 | 561 / 566 | "Record any spell's Cast and resolve Drives" vs "Record its Cast, then resolve Drives…" | Step-by-step restatement drift |

## 5. Lead candidate findings (to reconcile with analyst registers)

IDs are provisional; `GAP/EDGE/DUP-L-xx`. Analysts may supply stronger rows; merge, don't duplicate.

| Provisional ID | Type | Location | Finding | Severity |
|---|---|---|---|---|
| GAP-L-01 | GAP | manual.md:296 vs 225, 1961 | Table-diagram track range `I-II-III-IV` contradicts "final position between III and V" and the V-track Situation | Minor |
| GAP-L-02 | GAP | manual.md:994 vs 820 | World reward-placement rule is duplicated across ch.11 and ch.10; only ch.10 includes the "if none remains, reserve" fallback | Major |
| GAP-L-03 | GAP | manual.md:44, 120; manual2.md:141 | Dangling references to `manual-2.html` and the absent optional module; module-dependent content (Engineering, *Practical Deputy*, Arcane/Engineering traits) appears in base cards | Major |
| GAP-L-04 | GAP | manual.md:178, 840, 795 | Scoring state has three vocabularies: "recorded", "pending", "points recorded but not yet awarded"; "pending" is never defined and "score" vs "points" is not disambiguated | Minor |
| GAP-L-05 | GAP | manual.md:148, 407, 734, 1078, 2305 | "one-shot" is undefined and means two different things: a resolving Plan vs an instantaneous Supply effect | Major |
| GAP-L-06 | GAP | manual.md:2443 vs 2451, 729, 1019 | Glossary "Status" covers only Stunned/Fatigued; Suppressed, broken, used, consumed are also conditions with their own reset rules but no common taxonomy | Minor |
| GAP-L-07 | GAP | manual.md:171–173 vs 768 | Setup says the World "publicly places" specialists, then says each token may be "face up or face down"; "publicly" is ambiguous (placement public vs identity public) | Minor |
| GAP-L-08 | GAP | manual.md:918 vs 1455–1499 | "Named create-or-enhance" cards and holdings share the same rules names (*Greybank's Gatehouse*, *The Mercenary Hall*, *Friends at the Archive*), while deck copy limits and holdings are different object types; text relies on "named" to disambiguate | Minor |
| GAP-L-09 | GAP | manual.md:2332–2463 vs 2284–2331 | Glossary has 125 terms and zero orphan terms (every term is used before the glossary); however the glossary cross-references "See chapter N" for terms whose *rules* are only in card text; sample needed for terms with no chapter rule (analyst-procedures) | Info |
| DUP-L-01 | DUP | 424 vs 434 | Disperse vs Demobilise: two Day actions, each "remove one token from play", split by actor/target | Major |
| DUP-L-02 | DUP | 423 vs 474 | Rest vs Regroup: two effort-recovery procedures with different fatigue caps | Major |
| DUP-L-03 | DUP | 421 vs 473 | Reconnoitre appears as both a Day action and a Night action with near-identical effect/cost | Major |
| DUP-L-04 | DUP | 712–716, 756, 951 | Power/specialist/grog interventions are three copies of one "paid response modifies requirement" procedure | Major |
| DUP-L-05 | DUP | 1013, 1017, 2401, 2342 | Tag / Keyword / Trait / "printed word" are overlapping names for one metadata layer | Major |
| DUP-L-06 | DUP | 613/2439, 908/2440, 1019/2309 | "Source" has three unrelated referents | Major |
| DUP-L-07 | DUP | 407/862, 1020/953 | "Bound" is both a Plan preparation state and a lifetime lifecycle tag | Major |
| DUP-L-08 | DUP | 382 vs 431 | Refill and Introduce implement the same "choose one of the next two queue cards" mechanic twice | Major |
| DUP-L-09 | DUP | 408 vs 858–863 | "Recover a Plan" (to hand) vs "Recovery" (reserve material to zones) — same verb, different systems | Major |
| DUP-L-10 | DUP | 289–308 vs manual2.md:91–119 | Two different table-layout diagrams for the same table (Manual 1 ch.2 and Manual 2 front matter); one is stale | Minor |
| DUP-L-11 | DUP | 712/981/1023/2458 | "World powers are Unique" stated four times plus summon exception twice | Info |
| DUP-L-12 | DUP | 234 vs 823 | Hold: none rule duplicated with pay/record drift (see similarity scan) | Minor |
| DUP-L-13 | DUP | 442 vs 627 | Tool Day-passive rule duplicated across ch.3 and ch.5 with wording drift | Minor |
| DUP-L-14 | DUP | 213 vs 633 | "Concede" = clause concession vs match concession; glossary defines only the clause sense | Minor |
| DUP-L-15 | DUP | 873 vs manual.md:143 | Crew defined twice (Components and ch.11) with different wording | Info |
| EDGE-L-01 | EDGE | 423 vs 474 | Rest (removes Fatigue then restores up to 2) vs Regroup (up to 1 while fatigued): a fatigued creature recovered by Rest can reach 2 effort while Regroup caps at 1; no shared statement of precedence | Major |
| EDGE-L-02 | EDGE | 454, 807 | Dusk gives the World 3 responses "even if the Troupe declined"; Aftermath step 1 lets the World spend unused responses for containment. A declined cycle therefore still permits Strain containment — intended or loophole? undefined | Minor |
| EDGE-L-03 | EDGE | 148, 407 | Plan-limit exclusion says "resolving one-shots do not count"; no definition of the class; can a Plan be forced to resolve and then be re-prepared in the same cycle? | Minor |
| EDGE-L-04 | EDGE | 768, 905–909 | Hidden entry option is general ("including … Hire"), but Hire (ch.3/ch.11) never restates face-up/face-down; a Hired grog's identity is derived from a public holding profile, so hiding it may be legal but meaningless — confirm intended | Minor |
| EDGE-L-05 | EDGE | 1966–1968, 1688 | Arcane trait appears/disappears between panels (III has it, IV removes it); specialist eligibility that reads "currently has Arcane" may change mid-attempt only via panel change; the rules say eligibility is fixed at invocation — confirm interaction | Minor |

## 6. Still to verify at merge

- Reconcile analyst DUP rows with DUP-L-xx (avoid double counting).
- Verify every accepted citation in the final register (grep the quoted string).
- Decide whether Manual 2's teaching duplication is a defect or documented companion layering (PROC).
- Confirm severity rubric application is consistent across the four findings files.
