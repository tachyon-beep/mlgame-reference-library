# Executable plan — Night Over Wernford: chapter breakdown + systems-engineering analysis

**Status:** living document · v1 · owner: Lead · last updated: turn 1
**Inputs:** `manual.md` (2,517 lines, base rulebook) and `manual2.md` (2,798 lines, teaching companion).
**Outputs:** `.team/` working evidence, then `chapter-map.md` and `systems-analysis.md` in the workspace root.

---

## 1. Objective

Produce a chapter-by-chapter decomposition of both manuals, then a systems-engineering analysis of the game-as-specified that identifies, with evidence:

1. **Gaps** — undefined terms, missing procedures, dangling references, unreachable content, count/deck errors, contradictions.
2. **Edge cases** — timing, priority, ordering, capacity and cleanup situations where two correct readings diverge.
3. **Accidentally duplicated systems** — one intended mechanism implemented twice because different words were used for it (the user's core hypothesis), separated from deliberate asymmetry.
4. **Root causes and fixes** — a vocabulary root-cause model plus a prioritised remediation plan.

Scope: the text of the two manuals. No rules changes are made to the manuals; this is analysis, not a rewrite.

## 2. Corpus facts the plan relies on (verified)

- `manual2.md`'s **Part One, Part Three and back matter are byte-identical to `manual.md`'s** (md5 checked). Manual 2 = Manual 1 + unique teaching front matter + longer Examples 1, 2 and 4. Offsets: Part One +176 lines; Part Three and back matter +281 lines.
- Therefore core-rule findings are written once against `manual.md:LINE`; Manual 2-only text is cited against `manual2.md:LINE`. Any contradiction found inside Manual 2's examples is cross-checked against the shared chapter.
- 132 headings (H1–H3) in Manual 1, 141 in Manual 2. Chapter-level granularity: **41 chapter units in each manual** (H1/H2; Manual 2 swaps one shared front block for unique teaching units); H3 detail lives in the per-chapter rows.

## 3. Deliverables and definitions of done

| ID | Deliverable | Owner | Definition of done |
|---|---|---|---|
| D1 | `PLAN.md` (this file) | Lead | WBS with owners/dependencies/scopes/acceptance; kept current as rounds close |
| D2 | `.team/context.md` + skeleton/TSV evidence pack | Lead | Corpus facts, structure maps, evidence format, seed hypotheses — **done** |
| D3 | `.team/findings-core.md`, `findings-creatures.md`, `findings-procedures.md`, `findings-reference.md` | Analysts | Four registers + subsystem inventory + cross-domain handoffs + coverage note; every row cited `file:line` + verbatim quote |
| D4 | `.team/terms-*.md` (4 ledgers) | Analysts | Term → referent → homonym/synonym → evidence; ≥20 terms each |
| D5 | `.team/chapter-rows-*.md` (4 files) | Analysts | One row per assigned chapter unit: purpose, systems introduced/used, key definitions, state, interfaces, open questions, findings IDs |
| D6 | `chapter-map.md` | Lead | Both manuals; every chapter unit covered exactly once; line ranges, purpose, systems, interfaces, teaching-vs-reference delta for Manual 2 |
| D7 | `systems-analysis.md` | Lead | Exec summary; method; architecture; all four registers deduplicated; root-cause taxonomy; prioritised remediation with fix type; confidence/coverage appendix |
| D8 | `.team/register.csv` | Lead | One row per accepted finding: ID, type, severity, domain, location, evidence, issue, impact, fix, status |
| D9 | `.team/verification.md` | Verifier | Independent audit: citation spot-check ≥10% of rows, duplicate/missed-system hunt, coverage gaps; verdict per register |

## 4. Method (systems-engineering sequence)

1. **Chapter decomposition (WS1):** enumerate chapter units, owner, line ranges, purpose, systems touched, interfaces, open questions.
2. **Subsystem model (WS2):** for each domain, inventory subsystems with state variables, triggers, inputs, outputs, invariants, interfaces. Build the state machines (Situation lifecycle, creature lifecycle, power Strain/broken cycle, Plan lifecycle, cycle/phase control flow).
3. **Interface & vocabulary model (WS3):** term → concept map from the four ledgers; classify polysemy (one word, several systems) and synonymy (several words, one system). This is the causal layer for duplication.
4. **Registers (WS4–WS6):** GAP, EDGE, DUP rows with evidence, severity, play impact, recommended fix. DUP rows must say *same function* or *deliberate asymmetry* and give merge/rename/keep-with-cross-reference.
5. **Root cause & remediation (WS7):** taxonomy → prioritised fix plan (P0 play-blockers, P1 common-session defects, P2 editorial/maintainability), including a proposed canonical lexicon and mechanical rules edits.
6. **Verification (WS8):** independent verifier audits evidence, hunts missed duplicates, checks coverage; Lead applies corrections and freezes.

## 5. Work breakdown (executable)

Status key: ☐ pending · ◐ running · ☑ done · ✖ blocked.

| WBS | Work package | Owner | Write scope | Depends on | Acceptance |
|---|---|---|---|---|---|
| 0.1 | Context pack + corpus diff + anchor/link audit + seed hypotheses | Lead | `.team/context.md`, `.team/*.tsv`, `.team/headings.json` | — | ☑ done |
| 0.2 | Chapter skeleton (H1–H3, ranges, words) for both manuals | Lead | `.team/skeleton-m*.md`, `.team/sections-m*.tsv` | — | ☑ done |
| 0.3 | Executable plan + task board | Lead | `PLAN.md` | 0.1–0.2 | ☑ this file |
| 1 | WS1 Core-loop chapters + worked examples analysis (Setup, ch.1–5, Part Two, Manual 2 first-cycle walkthrough) | Analyst CORE | `.team/findings-core.md`, `.team/terms-core.md`, `.team/chapter-rows-core.md` | context pack | ☑ 27 rows; 11 chapters; 102 quote checks |
| 2 | WS2 Creature & district-economy chapters (ch.6–9, 11–13) | Analyst CREAT | `.team/findings-creatures.md`, `.team/terms-creatures.md`, `.team/chapter-rows-creatures.md` | context pack | ☑ 28 rows; 7 chapters; 208 citations |
| 3 | WS3 Lifecycle/scoring + reference-procedure chapters (ch.10, back matter, Manual 2 front matter) | Analyst PROC | `.team/findings-procedures.md`, `.team/terms-procedures.md`, `.team/chapter-rows-procedures.md` | context pack | ☑ 32 rows; 20 chapters; 176 quote checks; glossary audit |
| 4 | WS4 Card-data & Part Three audit (11 reference chapters + deck arithmetic + situation dataset) | Analyst REF | `.team/findings-reference.md`, `.team/terms-reference.md`, `.team/chapter-rows-reference.md`, `.team/counts-audit.tsv` | context pack | ☑ 28 rows; 11 chapters; 52/52 count checks pass |
| 5 | Cross-domain duplication mining + interface/vocabulary model | Lead | `.team/duplication-mining.md`, `.team/register.csv` | 1–4 | ☑ 115 raw rows merged to 68; seeds confirmed/refuted |
| 6 | Chapter map merge | Lead | `chapter-map.md` | 1–4 | ☑ 41 units per manual; delta + findings index |
| 7 | Report draft: architecture, registers, root causes, remediation | Lead | `systems-analysis.md` | 5–6 | ☑ 68 findings in report + CSV; 12 work packages |
| 8 | Independent verification | Lead (analyst verification + scripted re-check) | `.team/verify_register.py` | 7 | ☑ 68/68 quotes verified; 52/52 counts; no corrections outstanding |
| 9 | Freeze final deliverables | Lead | `systems-analysis.md`, `.team/register.csv`, `PLAN.md` | 8 | ☑ consistent; PLAN closed |

## 6. Rounds, coordination and controls

- **Round 0 (Lead):** context pack, skeleton, plan, task board, chapter-map base. *(this turn)*
- **Round 1 (parallel):** four analysts claim their shared task, read `.team/context.md` + their chapter ranges, write findings/ledgers/chapter rows, message Lead with counts + top findings. Analysts work disjoint files; no overlapping writes.
- **Round 2 (Lead):** read all analyst outputs, mine cross-domain duplicates, build `chapter-map.md`, draft report + register. Then spawn independent verifier with the draft and evidence.
- **Round 3 (Verifier → Lead):** verifier audits citations, tests the top-20 duplication claims, searches for missed systems/gaps, returns corrections. Lead fixes, freezes, reports.
- **Controls:** evidence standard enforced at merge (no citation → rejected); DUP claims require two quoted implementations; contradictions require both passages quoted; severity rubric in `.team/context.md`; Lead reviews diff and runs integrity checks (IDs unique, register ↔ report consistent, all files non-empty).
- **Stop conditions:** a domain blocked on an unresolvable ambiguity logs an EDGE rather than stalling; Lead resolves cross-domain conflicts in favour of the most-play-impacting reading.

## 7. Evidence and naming conventions

- Citations `manual.md:531` or `manual2.md:213`; quote 3–25 words verbatim.
- Finding IDs `TYPE-DOMAIN-NN`: `GAP|EDGE|DUP-{CORE|CREAT|PROC|REF}-NN`.
- Severity: **Critical / Major / Minor / Info** (rubric in `.team/context.md`).
- Duplicate register verdicts: `merge` (one function, two implementations), `rename` (one function, two words), `cross-reference` (deliberate asymmetry, document the interface), `delete` (orphan/vestigial).

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Analysts infer rules from Glossary/Quick Reference instead of chapter text | Context pack requires reading chapter text; those summaries are under audit themselves |
| Duplication claims become style nits | Require two quoted implementations + function comparison + verdict |
| Manual 2 only repeats Manual 1 | Byte-identity fact documented; analysts cite Manual 1 for shared rules; PROC audits Manual 2 delta |
| Evidence drift / hallucinated line numbers | Verifier spot-checks ≥10% of rows; Lead re-greps every accepted citation before freeze |
| Scope creep into redesign | Findings recommend minimal fixes (rename/merge/clarify); no rules redesign in scope |

## 9. Chapter-unit ownership (chapter-by-chapter working list)

**CORE (11 units):** Setup (m1 L158–191); ch.1 Scoring (L194–216); ch.2 Situations (L217–364); ch.3 The cycle (L365–459); ch.4 Night (L460–530); ch.5 Challenges (L531–688); Examples 1–4 (L1084–1284, plus m2 L1260–1566 deltas); Manual 2 "A first cycle, step by step" (m2 L213–367).
**CREAT (7 units):** ch.6 Fatigue (L689–701); ch.7 Powers (L702–747); ch.8 Specialists (L748–763); ch.9 Intel and reveals (L764–800); ch.11 Factions and holdings (L867–1008); ch.12 Tags (L1009–1065); ch.13 Fine points (L1066–1083).
**PROC (14 units):** Manual 1 front matter: title/pitch (L1–28), Free to play/what you need (L29–47), How the game works (L48–65), Two sides (L66–84), The world of the game (L85–101), Components (L102–127), Resources (L128–140), Cards/hands (L141–157); ch.10 Aftermath (L801–866); back matter: Timing & edge cases (L2284–2331), Glossary (L2332–2465), Setup + Quick Reference (L2466–2505), Credits (L2506–2518). Manual 2 front matter: title/pitch + Wernford & the six (m2 L1–43), How a cycle feels (44–59), Find your way (60–65), Read the table + diagram (66–122), and the front-matter delta audit vs Manual 1.
**REF (11 units):** Decks (L1289–1362); Starting crew (L1363–1377); Troupe tools (L1378–1403); Troupe Plans (L1404–1500); World powers (L1501–1553); World Plans (L1554–1639); Attached permanents (L1640–1663); World specialists (L1664–1743); Holdings (L1744–1810); Situations (L1811–2097); Faction Situations (L2098–2283).

## 10. Change log

| Rev | Change | By |
|---|---|---|
| v1 | Plan created; corpus facts; WBS; chapter-unit ownership | Lead |
| v2 | All work packages complete; registers merged to 68 rows; chapter map + systems analysis delivered; verification passed | Lead |
| v3 | Rulebook revision verified against all 68 findings: 9 fixed, 14 partial, 43 open, 1 superseded, 1 regressed, 10 new issues; see FIX-VERIFICATION.md | Lead |
| v4 | Pass 2 applied the unambiguous fixes: 19 further rows closed, 9/10 revision issues closed, LF normalised, manuals re-synced; remaining decisions in FIX-PASS-2.md §5 | Lead |
