# Shared context — Night Over Wernford (K3) systems analysis

Read this before analysing. The Lead has already verified the corpus facts below; don't re-derive them.

## Corpus facts (verified by md5)

| File | Lines | Words (approx) | Role |
|---|---|---|---|
| `manual.md` | 2517 | ~39k | Base rulebook ("Manual 1") |
| `manual2.md` | 2798 | ~42k | Teaching companion ("Manual 2 · A teaching companion to the K3 base game") |

Byte-identical blocks (md5 verified):

| Block | manual.md lines | manual2.md lines |
|---|---|---|
| Components + Resources + Cards/hands + Setup | 102–191 | 123–212 |
| **Part One: The Rules** (chapters 1–13) | 192–1084 | 368–1260 |
| **Part Three: Card Reference** | 1285–2284 | 1566–2565 |
| **Back matter** (Timing & edge cases → EOF) | 2284–2517 | 2565–2798 |

Part Two (Worked Examples) differs: Manual 2 expands Example 1 (+56 lines), Example 2 (+16), Example 4 (+33); Example 3 is identical. Manual 2's front matter is unique: intro (L1–36), "Wernford and the six from Greybank" (L23–43), "How a cycle feels" (L44–59), "Find your way through the book" (L60–65), "Read the table before you deal" + term table (L66–86), Table diagram (L87–122), **"A first cycle, step by step"** (L213–367).

Consequence for analysis: **Part One, Part Three and backend are one text**, so core-rule findings apply to both manuals unless the line range is in Manual 2-only front matter or the expanded examples. Cite `manual.md:LINE` for shared rules; cite `manual2.md:LINE` for Manual 2-only text. When a Manual 2 worked example contradicts a shared rule, cite both.

## Structural map

- `.team/sections-m1.tsv`, `.team/sections-m2.tsv` — `start_line<TAB>end_line<TAB>level<TAB>title<TAB>words` for every H1/H2 section. This is the chapter map.
- `.team/headings.json` — every H1–H4 heading with line number, both files.
- `.team/glossary-terms.tsv` — all 125 glossary terms with line numbers (manual.md glossary L2332–2463).
- `.team/term-counts.tsv` — naive occurrence counts for ~100 terms in both files.
- `.team/links-m1.tsv`, `.team/links-m2.tsv` — all markdown links.
- `.team/chapter-refs.txt` — in-text "chapter N" references.

Part One chapters (manual.md): 1 Scoring L194 · 2 Situations L217 · 3 The cycle L365 · 4 Night L460 · 5 Challenges L531 · 6 Fatigue L689 · 7 Powers L702 · 8 Specialists L748 · 9 Intel and reveals L764 · 10 Aftermath L801 · 11 Factions and holdings L867 · 12 Tags L1009 · 13 Fine points L1066.
Part Two: Examples L1084–1284. Part Three: Decks L1289, crew L1363, tools L1378, Troupe Plans L1404, World powers L1501, World Plans L1554, attached permanents L1640, World specialists L1664, holdings L1744, Situations L1811 (18 cards), faction Situations L2098 (12 cards). Back matter: Timing L2284, Glossary L2332, Setup+Quick Reference L2466, Credits L2506.

## Verification facts already established (do not re-report as new)

1. Internal anchor links: 47 links, 0 broken (all `#anchors` resolve).
2. Two external file references are dangling: `manual-2.html` (manual.md:44 — the actual file is `manual2.md`) and `additional-material/advanced-situations.md` (manual.md:120, manual2.md:141). Neither file exists in this folder. This is a known gap; assess its blast radius (which rules/cards depend on the module), don't just restate it.
3. `manual2.md` line numbers = `manual.md` line + 176 inside Part One, +281 from Part Three onward (part-two expansions shift between). Use these offsets when comparing.
4. Manual 2's "A first cycle, step by step" contains Aftermath steps 1/2/3/7/8; shared ch.10 has 8 numbered Aftermath steps. Chapter 3 summary table and Quick Reference say "Aftermath step 7" for the end check — check consistency, don't assume.
5. The manual states 165 cards = 6 crew + 40 Troupe deck + 40 World deck + 1 seed power + 30 Situations + 16 specialist refs + 28 holding refs + 4 power refs. Part Three lists every card; **audit the arithmetic and the listed counts** (this is task-reference's job).

## What we are producing

A systems-engineering analysis of the game-as-specified, not a rewrite. Four registers, all evidence-based:

- **DUP** — accidentally duplicated systems/mechanisms (the user's core hypothesis: a system got implemented twice because different words were used for it — e.g. one desired "remove a piece" system appearing as `Disperse` for Troupe targets and `Demobilise` for World powers; one "recover effort" system appearing as `Rest` (Day) and `Regroup` (Night); one "hidden information" system appearing as face-down creatures, hidden-token slips, `Hidden`, `Intel`/reveal, and prepared Plans). Distinguish *accidental duplication* (same function, two implementations/names, merge or rename) from *deliberate asymmetry* (defensible, but document the interface).
- **GAP** — missing/undefined specification: dangling references; procedures with no defined outcome or order; terms used but not defined; state that cannot be transitioned; unreachable/orphan content (esp. optional-module content in a base game); deck/count arithmetic errors; contradiction between two passages.
- **EDGE** — interaction/timing cases where the rules are ambiguous or contradictory: simultaneous triggers, priority, "once per Night"/"once per cycle"/"once per lifetime" limits, state cleanup, marker leaks, capacity collisions, empty-deck/empty-queue, zero-value cases, ordering of steps that can change the result.
- **SYS/ARCH** — the system inventory and interface model that frames the above: subsystem purpose, state variables, triggers, inputs/outputs, invariants, and interfaces to other subsystems.

Also required from each analyst: **term ledger** mapping each term you see to its referent(s), flagging synonyms and homonyms (same word, different systems). This feeds the Lead's concept map.

## Evidence and format rules

- Every finding must cite `file:line` and include a verbatim quote of 3–25 words. No finding without a citation.
- Verify the quote at that line before writing it. Do not cite ranges from memory.
- IDs: `GAP-CORE-01`, `EDGE-CORE-01`, `DUP-CORE-01` etc. (CORE, CREAT, PROC, REF). One finding = one row.
- Severity rubric:
  - **Critical** — play cannot proceed correctly or a stated number/deck is wrong; two players reading it will disagree on a fundamental outcome.
  - **Major** — a common game situation yields a wrong or undefined result; ambiguity will be hit in most sessions.
  - **Minor** — rare/edge situation, or terminology/editorial defect with low play impact.
  - **Info** — consistency/maintainability observation, not a play blocker.
- Findings file format: markdown. Sections in this order: (1) Subsystem inventory for your domain; (2) GAP register; (3) EDGE register; (4) DUP register; (5) Cross-domain handoffs; (6) Coverage note (what you read, line ranges, and anything you could not verify). Tables preferred. Keep rows terse but complete.
- Term ledger format: markdown table `Term | Definition as used | Referent/system | Homonyms/synonyms | Evidence`.
- Do not edit `manual.md` or `manual2.md`. Do not edit another analyst's files. Write only the files named in your task.

## Seed duplication hypotheses (test, refute, extend — do not just assert)

These are candidate *word-drift* duplications from the Lead's pass. Each analyst should test the ones in their domain and add new ones. For each: quote both implementations, say whether they are the same function or genuinely different, and recommend (merge / rename / keep with cross-reference).

1. **Removal of a piece from play**: `Disperse` (Day, Troupe, 3 Supplies + 1 effort, specialist/grog/attachment) vs `Demobilise` (Day, World, 1 Supply, power at Strain 0) vs `Work an anchor` (Night beat, removes specialist/grog or breaks power) vs `Contain` (reduces Strain) vs `Sacrifice` (Aftermath capacity). How many removal systems does one concept actually have?
2. **Effort recovery**: `Rest` (Day action, 1 Supply, removes Fatigue + restores 1 effort) vs `Regroup` (Night beat, restores 1 effort) vs Dawn auto-raise vs `Push` (spends Fatigue for +1). Two recovery procedures for the same resource.
3. **Hidden information / reveal**: `Hidden` entry, face-down creatures, hidden-token identity slips, `Intel` spend-to-reveal (three windows: Day turn, Dusk, Challenge step 1b), `Reconnoitre` reveal-as-effect, prepared Plans face down, "known" plans. One concealment concept implemented repeatedly.
4. **Creating/adding a piece**: `Hire` (grog from holding, both players) vs `Recruit` (World specialist at a holding zone) vs `arrival`/escalation line vs `summon` vs `Deploy` (deployable power/permanent from hand) vs `recovery` vs `Introduce a Situation` vs Dawn `refill`. Separate "creature enters play" from "Situation enters play" and see which pipelines are redundant.
5. **Moving a piece between zones**: `Relocate` (World Day) vs `summon` (arrival moves a power) vs `recovery` (reserve → live zone) vs `Steer` (Situation position) vs `drift` (Dawn position advance) vs `recovery` again. Two different meanings of "move" (position vs placement).
6. **Action economies**: Day actions (4/turn), Night beats (6/endeavour), World responses (3/Night), "once per Night" hand-play, "once per cycle" Drives, "once per lifetime" Steer, "at most once" uses. Are these seven distinct economies, or has one currency been re-implemented under different names? Check especially `response` vs `intervention` vs `Reply` vs `action` vs `beat` vs `use`.
7. **Exhaustion/damage**: `Fatigue` (new/old, persons) vs `Strain` (0–3, powers) vs `Stun` (status) vs `Suppressed` (contribution) vs `effort = 0` vs `broken`. Same "incapacitate" function, five mechanisms?
8. **Points pipelines**: printed Secured award vs World conclusion award vs `Hold` income vs concession points vs overrun point vs card points vs cap-at-4. "Recorded" vs "pending" vs "awarded together" — check whether the accounting is one ledger with consistent verbs or two overlapping ones.
9. **Homonyms deliberately present (verify they are one definition, or accidental split)**: `Hold`/`Holding`/`Hold marker`/`Hold income`; `Bound` (grog lifetime) vs `bound` (prepared Plan); `Source` (leader/assistant/external) vs `Source holding` vs `Ethereal source`; `Power` (creature type; Aelia) vs `World power` (intervention/Drive/Strain) vs `power slot` vs `power token`; `Specialist` (Troupe starting creatures) vs `World specialist`; `Temporary holding` vs `permanent World holding` vs `reward holding` vs `source holding` vs `muster point`; `Tag` vs `Keyword` (glossary definitions are near-identical — high suspicion).
10. **Asymmetric twins**: `Reconnoitre` (Day action) vs `Reconnoitre` (Night action); `Prepare` (Day) vs `Invoke` (Night) vs `Play` (Day-only Plan); `Withdraw` vs `fail` vs `concede` vs `overrun` vs `Prevent`/`Negate` — one ending taxonomy or several overlapping ones? `Intel`/`reveal` windows; `Hire` (Troupe covenant) vs `Recruit` (World holding).
11. **Intervention types**: power activation, prepared Plan, hand Plan, specialist activation, local World grog activation, `Complicate`, plus specialist/power `Drives`. Are these six variants of one "World paid response" system, and are the cost formulas consistent?
12. **Manual 2 duplicates Manual 1 teaching material**: "How a cycle feels" vs ch.3; "Read the table" term table vs Glossary; "Wernford and the six" vs "The world of the game"; first-cycle walkthrough vs Worked Example 1. Maintenance duplication: identify substantive contradictions, not just repeated text.

## Analysis discipline

- Read the actual text of your assigned line ranges — do not infer rules from the Quick Reference or Glossary alone (they are lossy summaries and are themselves under audit).
- When two passages disagree, quote both and state which one another rule depends on.
- Prefer a small number of well-evidenced findings over a long list of style nits.
- If you cannot resolve a question, log it as an EDGE with the competing readings, not as a fact.
- Report cross-domain suspicions to the Lead in section 5 rather than quietly switching domains.

## Output files

- CORE → `.team/findings-core.md`, `.team/terms-core.md`
- CREAT → `.team/findings-creatures.md`, `.team/terms-creatures.md`
- PROC → `.team/findings-procedures.md`, `.team/terms-procedures.md`
- REF → `.team/findings-reference.md`, `.team/terms-reference.md`, plus any count-audit TSV in `.team/`

Finish by messaging the Lead (target: `lead`) with: counts by type/severity, your top 5 findings (ID + one-line), and files written. Keep the message under 250 words.
