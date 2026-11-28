# Systems-engineering analysis — *Night Over Wernford (RC1.0)*

**Analysis of:** `manual.md` (2,517 lines, base rulebook) and `manual2.md` (2,798 lines, teaching companion)
**Deliverables:** this report; `chapter-map.md` (chapter-by-chapter decomposition); `.team/register.csv` (machine-readable register); `.team/counts-audit.tsv` (52 count checks); raw analyst files in `.team/`
**Team:** Lead + four domain analysts (core loop, creature/district economy, lifecycle/reference procedures, card data). All findings merged and re-verified by the Lead.

> **Revision status (3 November 2026):** this document analyses the **pre-revision baseline** (`old/manual.md`, git `HEAD`). The rulebooks have since been revised; the per-finding verdict on the new text is in **`FIX-VERIFICATION.md`** (9 fixed, 14 partial, 43 open, 1 superseded, 1 regressed, plus 10 new issues). The subsequent fix pass is logged in **`FIX-PASS-2.md`** (current status: 27 fixed, 10 partial, 29 open, 1 superseded, 1 regressed).

---

## 1. Executive summary

### 1.1 What this is

The game is specified twice over. A systems analysis must therefore answer three questions the user asked:

1. **What are the chapters?** — `chapter-map.md` decomposes both manuals into 41 chapter units each, with line ranges, purpose, systems introduced/used and interfaces.
2. **Where is the specification incomplete or ambiguous (gaps and edge cases)?** — 44 consolidated findings: **24 gaps** (8 Major, 16 Minor) and **20 edge cases** (4 Major, 15 Minor, 1 Info).
3. **Which systems are accidentally duplicated because a different word was used for the same idea?** — 24 consolidated duplication findings (1 Major, 11 Minor, 12 Info). The user's hypothesis is **partly confirmed, partly refuted**, and the confirmed part is precisely characterisable.

### 1.2 Headline numbers

| Measure | Result |
|---|---|
| Consolidated findings (after de-duplicating four analysts' registers) | **68** (from 115 raw analyst rows; ~41% were overlapping views of the same defect) |
| Gaps | 24 (8 Major, 16 Minor) |
| Edge cases | 20 (4 Major, 15 Minor, 1 Info) |
| Duplication findings | 24 (1 Major, 11 Minor, 12 Info) |
| Critical findings (play cannot proceed) | **0** |
| Quotations mechanically verified at their cited line | **68/68** consolidated rows; analysts independently re-verified 102 + 208 + 176 evidence strings and 52 count checks |
| Card/dataset arithmetic checks passed | **52/52** (variance 0; 165 cards, 40/40 decks, 30 Situations, 19 minors / 11 majors, 59 escalation arrivals in budget) |
| Broken internal anchors | 0 of 47 |
| Dangling external references | 2 (`manual-2.html`; absent optional Advanced Situations module) |
| Chapter units covered | 41 + 41 (Manual 2 has 31 byte-identical units, 6 unique front-matter units, 1 unique walkthrough, 3 expanded examples; Example 3 identical) |

### 1.3 The ten issues to fix first

Ordered by expected impact per unit of editing effort. Full rows are in sections 5–7.

1. **Hold timing vs departure order (GAP-01, Major).** Ch.1 says a Situation "is Held" at or past its Hold position; ch.10 departs it at step 3 before the Hold step 4, so Securing at the Hold position pays no Hold point. One World point turns on a very common Secure. Fix: add "and remains live after step 3".
2. **Night window model contradicts itself (GAP-02, Major).** Ch.4 promises a World intervention and a Troupe Reply for *every* non-Challenge action; Reconnoitre/Regroup are Reply-only and Withdraw neither. Replace with a three-row window table.
3. **Compulsory events are not sequenced inside actions (EDGE-04, Major).** Reveals, Drives and breaks can fire at step 1b, during a Day Reconnoitre, or between intervention and Reply; two tables will resolve them at different moments and change the panel.
4. **Anchor attempts can trip their own target (EDGE-03, Major).** Committing the capability that satisfies the anchor can fire the target power's Drive, break it and move the Situation — defeating the "clean anchor never moves it" promise. Needs an explicit ruling.
5. **Aftermath asks for a field that does not exist (GAP-03, Major).** Step 3 says "apply its printed World-conclusion effect"; no base Situation prints one. Every conclusion is affected.
6. **Hidden entry is self-contradictory (GAP-04, Major).** The general rule makes Hire, Recruit, deployment and openings optionally face down, but also requires publicly identified entries to reveal; "public creation choice" is never defined.
7. **Break versus already-applied effects (EDGE-02, Major).** A power that breaks at step 5 may or may not cancel a suppression it applied at step 4; the stage result can change.
8. **Overrun after Prevent/Negate on the final beat (EDGE-01, Major).** The budget is exhausted, but the attempt ended by card; whether overrun (Fatigue + destroyed grogs + point) fires is unstated.
9. **The Quick Reference drops legality conditions (DUP-17, Major).** It lists Seal/Demobilise/Contain without their prerequisites, so a player using it as a checklist can take illegal actions. Regenerate it from the chapters.
10. **The optional module and its dependants (GAP-05, Major).** Two dangling links; one base-game specialist's alternate mode is unreachable; two glossary entries define module-only terms; five power tokens are uncounted.

### 1.4 Verdict on the word-drift hypothesis

The user's hypothesis — *systems were accidentally duplicated because the wrong word was used when describing them* — is supported, with a precise mechanism. The pattern is not "two entirely separate subsystems doing the same thing"; it is **one function implemented once per phase, per seat, or per creature type, with a different name each time**, plus **one word reused for two unrelated functions**. The table below separates what is confirmed from what is not.

| Verdict | Clusters | Evidence |
|---|---|---|
| **Confirmed: one procedure, two or more implementations** | Reconnoitre (Day action vs Night beat) — same effect and cost, different currency and target scope; effort recovery (Rest vs Regroup vs Dawn raise); World paid intervention (power vs specialist vs grog vs Complicate vs Plans); Contain vs Aftermath containment; Recover a Plan vs Dawn Recovery; Tag vs Keyword vs Trait; scoring vocabulary (recorded/pending/awarded/gain/pay); holding role nouns and creation pipelines; concealment/reveal channels | DUP-01, 02, 03, 04, 05, 08, 09, 10, 12; full rows in §7 |
| **Confirmed: one word, two unrelated systems** | **Source** = clause contributor / origin holding / Ethereal piece; **Bound** = Plan preparation state / lifetime tag; **Recover** = Plan to hand / reserved material to zones; **Hold** = position clock / holding; **Concede** = clause / match; **Power** = Troupe effort creature / World Strain creature | DUP-06, 07, 08, 23; term ledgers |
| **Confirmed: repeated invariant across rule layers** | Unique (4 statements + 2 summon exceptions); World-never-moves-forward; Hold:none; tool Day passive; crew definition; table diagrams; Quick Reference/Glossary/Manual 2 as extra specification layers | DUP-15, 17, 19, 20, 21, 24 |
| **Refuted: not duplication** | Disperse vs Demobilise (disjoint targets — not mirror removals); the exhaustion family (Fatigue, Strain, Stun, Suppressed, broken, effort-zero are five distinct state machines); the action economies (Day action, beat, response, Reply, once-Night/cycle/lifetime are genuinely distinct stores); the power/specialist type split (deliberate symmetric twins — the shared machinery is the duplicate, not the type names) | §4.4 |
| **Nuanced: deliberate asymmetry with a duplicated surface** | Disperse/Work an anchor/Sacrifice removal family; Contain (rename needed, rates differ); two table diagrams; card-template repetition | DUP-11, 18, 19 |

The strongest single piece of evidence for word drift is structural: **two byte-identical rulebooks share 41 chapter units with no drift, yet inside that stable text the same function appears under different names in different chapters**, and the summary layers (glossary, quick reference, Manual 2) are *independently worded copies* rather than pointers. The glossary audit found 96/125 entries faithful, 15 lossy, 6 drifting, 2 circular, 4 with citation defects and 2 module-dependent — and nine core action verbs are missing altogether.

---

## 2. Corpus, chapter decomposition and method

### 2.1 The two manuals are one rulebook plus one teaching layer

| Block | `manual.md` | `manual2.md` | Identity |
|---|---|---|---|
| Components + resources + cards/hands + Setup | 102–191 | 123–212 | **byte-identical** (md5) |
| Part One: Rules, chapters 1–13 | 192–1084 | 368–1260 | **byte-identical** (+176) |
| Part Two: Worked Examples | 1084–1284 | 1260–1566 | Examples 1, 2, 4 expanded; Example 3 identical |
| Part Three: Card Reference | 1285–2284 | 1566–2565 | **byte-identical** (+281) |
| Back matter (timing, glossary, quick reference, credits) | 2284–2517 | 2565–2798 | **byte-identical** (+281) |
| Unique to Manual 2 | — | 1–122 front matter; 213–367 "A first cycle, step by step" | Teaching layer |

Consequences: (a) core-rule findings are written once against `manual.md`; (b) Manual 2's unique material is a **fourth specification layer** (after chapter text, glossary, quick reference), which is a maintenance risk rather than a rule conflict — the delta audit found **no substantive contradiction** between Manual 2's walkthrough/expanded examples and the shared rules; (c) the byte-identical core means the duplication risk inside the rule text is genuine authorial drift, not manual-fork drift.

### 2.2 Chapter decomposition

`chapter-map.md` gives the full decomposition: 41 units per manual (8 front-matter units + Setup + 13 rule chapters + 4 worked examples + 11 reference chapters + 4 back-matter units; Manual 2 replaces Manual 1's 8 front-matter units with 6 teaching units and adds "A first cycle"). For every unit it records purpose, systems defined, systems used, interfaces and analysis notes. Manual 2's delta table lists exactly which units carry new text (7 unique units), which are shared-identical (31 units) and which are expanded (3 examples).

The chapter decomposition drove the analysis: each analyst owned a contiguous set of chapters, and the merged register is indexed back to chapter units (Appendix B) so every finding has a home chapter and every chapter has findings.

### 2.3 Method

The analysis followed a systems-engineering sequence:

1. **Corpus integrity and decomposition.** md5 block comparison; heading/line/word extraction; chapter skeleton; anchor and external-link audit.
2. **Subsystem modelling.** Four analysts modelled their chapters as state machines: purpose, state variables, triggers, inputs/outputs, invariants, interfaces. Six core subsystems (scoring ledger, Situation model, cycle controller, Night/endeavour, Challenge/attempt, action economies), eight creature/economy subsystems (creature types, power lifecycle, specialist lifecycle, grogs, holdings, Intel/concealment, tag layer, attachments), eight lifecycle/reference subsystems (cycle controller, Aftermath step machine, Situation lifecycle, departure/recovery, scoring ledger, resources, setup, reference apparatus), and the card data model (nine card families).
3. **Interface and vocabulary model.** Four term ledgers (169 terms total) were merged into a concept map; homonyms and synonyms were classified, and the duplication hypothesis was tested against every candidate pair.
4. **Register mining.** GAP (missing/undefined/contradictory specification), EDGE (timing, priority, ordering, capacity, cleanup, state-reachability cases with competing readings), DUP (same function, several implementations; same word, several functions; repeated invariant across layers) — every row with `file:line` and a verbatim quote.
5. **Root-cause analysis.** Duplication cases were classified by mechanism (R1–R8, §4.2), separating accidental duplication from deliberate asymmetry.
6. **Remediation planning.** Findings were prioritised by play impact and grouped into P0/P1/P2 with a canonical lexicon and a regression-test plan (§9).
7. **Verification.** Independent analysts verified their own quotes (102/208/176 checks, plus a 52-check count audit and a 30-Situation/720-route/1363-clause data parser). The Lead merged 115 raw rows into 68, removed overlaps, re-verified **68/68** primary quotations mechanically, and re-ran the count/dataset checks independently.

**Severity rubric** (from `.team/context.md`): **Critical** = play cannot proceed or a stated number is wrong; **Major** = a common game situation yields a wrong or undefined result; **Minor** = rare edge or editorial defect with low play impact; **Info** = consistency/maintainability observation. No Critical findings were found; the game is playable, but not unambiguously so at the margins.

---

## 3. System architecture

### 3.1 System inventory

The game is best modelled as a **shared district state machine with two asymmetric player controllers**. The shared objects (Situations, zones, queue, markers) are written by both players through different action sets; the only hidden state is the World's creature identities and both players' hands/deck order.

| # | Subsystem | Purpose | Core state | Defined in | Operated in |
|---|---|---|---|---|---|
| S1 | **Scoring ledger** | Convert outcomes into two point totals; decide the end | troupe/world score; recorded-points pool; Situation-income total; cap selection; game-over flag | ch.1 | ch.10 steps 3–8; card points |
| S2 | **Situation model** | Job as a position track with panels, routes, Hold, seals, tier | position, final position, current panel, route open/closed, seals[3], Hold position/marker, Steered marker, highest reached, creation order, due | ch.2 | ch.3 Dawn (drift), ch.3 Day (Steer/Seal/Introduce), ch.7 (break), ch.10 (capture/departure) |
| S3 | **Cycle controller** | Drive Dawn→Day→Dusk→Night→Aftermath | cycle, phase, first-cycle flag, current player, Day actions, passes, recovery-due, responses, beat budget, target/party/carried, salvaging | ch.3 | ch.4, ch.10 |
| S4 | **Night / endeavour** | Resolve one job under six beats and three stages | active Situation, party, carried, beats, stages cleared, outcomes, used markers, pending effects | ch.4 | ch.5 |
| S5 | **Challenge / attempt** | One attempt as a seven-step transaction with frozen sources | declared route/anchor, leader+reserved effort, pending intervention/Reply, allocation, frozen sources, chosen clause-answer capability, casts, suppressed/prevented/negated | ch.5 | ch.5 + card windows |
| S6 | **Creature model** | Three types × two seats × six state machines | power: Strain 0–3/broken/Drive/used/obstruction; specialist: assignment/used/anchor; grog: source link/creation profile/Bound/Fragile/carried | ch.6–9, ch.11–12 | ch.3 Day, ch.4, ch.10 |
| S7 | **Holding / profile economy** | Create, improve and link hired help | holding instance, marker, base/current/creation profile, source link, capacity (1/zone, 4 covenant, 3 waiting), temporary/permanent, reward | ch.11 | ch.3 (Hire/Recruit/Enhance), ch.10 |
| S8 | **Intel / concealment** | Hidden identity and the reveal economy | face state, identity slip, Intel 0–2, known/revealed, Plan marker/amount public | ch.9 | ch.3 Day turn, ch.3 Dusk, ch.5 step 1b, card effects |
| S9 | **Tag / effect layer** | Shared vocabulary of permissions, costs and lifecycle rules | tag set, keyword, Cheap/Costly/Potent modifiers, Ethereal/Bound/Unique/Attach, payment order | ch.12 | all card text and actions |
| S10 | **Reference apparatus** | Chapter text, glossary, Quick Reference, Manual 2 teaching layer, anchors | definitions, step numbers, cross-references | ch.1–13 + back matter + Manual 2 | lookup/teaching |
| S11 | **Card data model** | Nine card families and their schemas | deck tables, profiles, token definitions, Situation datasets, rewards, escalation lines | Part Three | all rules |

### 3.2 Control flow

```
SETUP (deal 5 minors at I/II/III/I/II; queue 13; 12 aside; seed power; opening arrivals; 3 specialists; 5 Supplies/2 Vis; draw 5)
  │
  ▼
CYCLE n ──────────────────────────────────────────────────────────────┐
  DAWN: [after first: drift → refill (queue, choose 1 of next 2) → arrivals (creation order) → recovery]
        all Dawns: reset used/Drive/Steer/Stun → Fatigue old + effort raise → income (3 Supplies, 1 card, 4 actions)
  DAY:  alternate one paid action each; World first on odd cycles; two consecutive passes end Day
        both: Gain/Draw/Prepare/Recover/Play Day-only/Deploy/Hire
        Troupe: Reconnoitre/Distil/Rest/Disperse   World: Steer/Introduce/Relocate/Contain/Demobilise/Recruit/Seal
  DUSK: discard to 7 → Intel reveal → commit or decline (target, 1–3 party, ≤2 carried) → World gets 3 responses
  NIGHT (if committed): 6 beats × one action (Challenge/Reconnoitre/Regroup/Work an anchor/Withdraw)
        each attempt: declare → Intel → intervention → Reply → effects → allocate/freeze → Cast → check
  AFTERMATH (always): 1 containment → 2 capture → 3 departures/awards/rewards → 4 Holds → 5 cap → 6 sacrifice
                      → 7 award + end check → 8 close (old Fatigue)
  │  (if score ≥10 or cycle 10: end; else next cycle)
  └──────────────────────────────────────────────────────────────────┘
```

### 3.3 Key state machines and their invariants

| Machine | States / transitions | Invariants (as specified) | Weak point found |
|---|---|---|---|
| **Situation** | queue → live (I) → drift/Steer/break/printed → final → due → captured → departed (Secured/Salvaged/World-concluded/Sacrificed) → resolved pile | 4 movement mechanisms only; move legal only if position changes; only current panel applies; declared route sticks; seal > tight threshold; seals/Steered survive movement | Hold-vs-departure ordering (GAP-01); stale diagram (GAP-23); unsequenced break moves (EDGE-04) |
| **Power** | entered → unbroken (Strain 0–2) → broken (Strain 3) → contained → unbroken; used marker; face; assignment | Unique; Drives once per cycle; break moves Situation back one; clean anchor breaks without moving; Strain not reset at Dawn | Break vs applied effects (EDGE-02); anchor own-Drive (EDGE-03); "then by power" (GAP-21) |
| **Specialist** | created (opening/Recruit/arrival) → assigned → used → moved (Relocate/recovery) → removed (Disperse/anchor/departure) | persistence after resolution; markers/attachments follow; one power slot, four support places | Hidden-entry contradiction (GAP-04); removal matrix absent (DUP-11) |
| **Grog** | created (Hire/arrival) → linked/unlinked → carried (Troupe) or Bound (World) → used → removed (overrun/Fragile/Bound departure/Disperse/anchor) | effort belongs to profile; Troupe grog counts as carried tool; World grog Bound | Source-link rules unreachable (GAP-20); Fragile redundant (DUP-16) |
| **Plan** | hand → prepared/bound face down (≤3) → invoked (resolving, outside count) → discarded; recovered to hand; unbound on departure → rebound at recovery | prepared Plans face down; invoked Plan leaves hand/prepared; no extra Reply; prepayment not refundable | Face-up transfer state (GAP-07); rebound eligibility (EDGE-12); one-shot wording (GAP-11) |
| **Scoring ledger** | points recorded as they arise → capped selection for Situation income (≤4) → awarded together at step 7 → end check → clear | Troupe points uncapped; concessions/overrun/card points uncapped; seal bonus part of Secured award; paid Hold reduces later conclusion by 1 | Held-vs-departure (GAP-01); five verbs for one ledger (DUP-09); cap mark-then-unmark (EDGE-09) |
| **Departure/recovery** | departure → recovery due → next Dawn after refill: reserve placement (all at once) → unbound-Plan destinations (secret) → reveal | several departures = one recovery; capacity applies; bound Plans cannot move; rebound Plan not "prepared at" new site | Departure rules omitted in ch.10's departure text (GAP-09); destination legality (EDGE-11); rebound state (EDGE-12) |

### 3.4 Interface contracts with the highest defect density

| Interface | Contract | Defects |
|---|---|---|
| Situation ⇄ scoring | capture must precede Hold scoring for once-per-Aftermath semantics | GAP-01 |
| Challenge ⇄ power/Drive/break | Drives/breaks resolve at defined steps only | EDGE-02, EDGE-03, EDGE-04, GAP-21 |
| Challenge ⇄ Plan windows | one intervention, one Reply, no second window | GAP-02, EDGE-05, EDGE-08 |
| Entry ⇄ concealment | "publicly identified" entries reveal; others may hide | GAP-04 |
| Holding ⇄ grog profile | source link / creation profile / current profile with unlink order | GAP-19, GAP-20, DUP-10, DUP-21 |
| Part Three ⇄ chapter text | card verbs must resolve to chapter procedures | GAP-07, GAP-15, DUP-18 |
| Reference apparatus ⇄ canon | glossary/QR are indexes, not second specs | GAP-06, DUP-17, DUP-20, DUP-24 |
| Manual 1 ⇄ Manual 2 | Manual 2 is teaching-only, cites shared rules | DUP-19, DUP-20, DUP-24 |

---
## 4. Vocabulary and duplication root cause

### 4.1 Concept → term map

The four term ledgers (169 entries) were merged into the concept map below. "Canonical" is the recommended single term; "drift" lists the variants actually used in the corpus. This table is the direct answer to "what did I name twice?".

| Concept | Canonical term | Drift / competing terms | Where the drift sits |
|---|---|---|---|
| A job/problem on the table | **Situation** | problem, job, trouble, encounter | prose only (rules are consistent) |
| One player's whole team | **crew** | team, creatures, party (party = committed subset) | Components vs ch.11 |
| Creature types | **power / specialist / grog** | "World power", "World specialist", "World grog" | qualified vs unqualified use; six state machines under three names |
| A creature's weak point | **anchor** | anchor attempt, working an anchor | ch.7 vs ch.8 vs ch.12 |
| A Situation's step on its track | **position** | panel (the position's contents), stage (the phase) | ch.2; panel/position sometimes interchanged |
| A way through a stage | **route** | path, way, hard route ◆ | ch.2, ch.5 |
| A requirement component | **clause** | requirement, capability, level | ch.2, ch.5 |
| A resource unit | **the named resource** | counters/markers/tokens | ch.2, Components, Manual 2 ("permanent marker") |
| Day-turn currency | **Day action** | action (bare) | ch.3 vs ch.4 ("each action uses one beat") |
| Night currency | **beat** | action (bare), attempt | ch.4 |
| World answer currency | **intervention** (spends 1 of 3 **responses**) | response, intervention, activation | ch.4, glossary; "intervention" is the purchase, "response" the currency |
| Troupe answer | **Reply** | reaction, response | ch.4; never "reaction" in rules |
| Hidden identity | **face down / unknown identity** vs **face up / revealed** | known, concealed, hidden | ch.9; Plans can be face down and known |
| Stored World off-board | **reserve** | recovery, reserve area | ch.2, ch.10 |
| Departed Situations | **resolved pile** | discard pile, resolved | ch.10 |
| Points before award | **recorded points** | pending points, scored, gained, paid, collected | ch.1, ch.10, setup, QR |
| Clock before a Situation concludes | **Hold position / Hold income** | Hold, Hold marker, holding slot | ch.1, ch.2, ch.10 |
| An establishment that hires | **holding** | muster point, source holding, reward holding | ch.11 |
| The instance that made a grog | **origin holding** (recommended) | source, source holding | ch.11 |
| A clause contributor | **source** | external source, contributor | ch.5, ch.11 |
| A card consumed by use | **Ethereal piece** (recommended) | Ethereal source | ch.12, appendix |
| A Plan placed at a Situation | **prepared / bound** | placed, pinned, unbound (when displaced) | ch.3, ch.10 |
| Returning a Plan to hand | **reclaim a Plan** (recommended) | Recover a Plan | ch.3 |
| Dawn re-placement | **recovery** | redeploy, reposition | ch.10 |
| A printed word with a rule | **keyword** (recommended) | tag, trait, printed word, label | ch.12, ch.11, Part Three |
| Improving a holding | **Enhance** | upgrade, improve, training | ch.11 |
| Removing a piece | **no canonical term**; four procedures | Disperse, Demobilise, Work an anchor, Contain, Sacrifice | ch.3, ch.4, ch.10, ch.12 |

### 4.2 Taxonomy of duplication mechanisms

| Mechanism | Definition | Confirmed clusters | Count |
|---|---|---|---|
| **R1 Homonym overload** | One word, two or more unrelated systems | Source, Bound, Recover/Recovery, Hold/holding, Concede, Power (Troupe vs World), action/use/end/fail | 7 terms |
| **R2 Synonym drift** | One system, two or more words | Reconnoitre, effort recovery, intervention pricing, tag/keyword/trait, recorded/pending, one-shot, current/live profile, external slot | 8 clusters |
| **R3 Parallel asymmetric twins** | Troupe and World versions implemented separately rather than as one parameterised rule | powers vs specialists vs grogs (six state machines); intervention machinery; Hire vs Recruit; Disperse vs Demobilise (names only) | 4 clusters |
| **R4 Phase duplication** | Day and Night versions of the same action | Reconnoitre, Rest/Regroup, Develop/Prepare vs Invoke | 3 clusters |
| **R5 Repeated invariant** | Same rule restated in several chapters/layers | Unique ×4 + summon ×2; World-never-forward ×2; Hold:none ×2; tool passive ×2; crew definition ×2; table diagrams ×2; Quick Reference + Glossary + Manual 2 as extra copies | 7 clusters |
| **R6 Type-driven lifecycle** | Lifecycle rules keyed to object type instead of one state machine | removal verbs (discard/destroy/stop existing/leave play/remove/sacrifice); Plan vs creature face-down states | 2 clusters |
| **R7 Summary-layer drift** | Glossary / Quick Reference / Manual 2 disagree with chapter text | glossary omissions + lossy entries; QR drops legality; Manual 2 fourth copy; onboarding contradiction | 4 clusters |
| **R8 Orphans after renaming** | Vocabulary left behind by a changed model | one-shot, liquidation, "then by power", obstruction, copy limits, owner/controller, muster point | 7 terms |

### 4.3 What makes a duplication *accidental* (and what does not)

A duplication is accidental when the two implementations are **functionally interchangeable but textually independent** — neither cites the other, both are written as if they were the only rule, and a change to one would silently diverge the other. Ten clusters meet that test:

1. **Reconnoitre (Day/Night)** — same effect, same 1-effort cost, two rule blocks with different wording; only the target scope and currency differ.
2. **Effort recovery** — Rest, Regroup and Dawn raise are three procedures for one resource, with a cap difference a reader can miss.
3. **World paid intervention** — five source types, one procedure, five independent price texts.
4. **Contain vs Aftermath containment** — one name, two rates, one glossary entry that hides the difference.
5. **Recover a Plan vs Dawn Recovery** — one verb, two unrelated operations.
6. **Tag vs Keyword vs Trait** — one metadata layer, three or four names, with card-data fields using a different word from the rules chapter.
7. **Source** — three referents in one subsystem cluster.
8. **Bound** — Plan placement state vs lifetime lifecycle tag.
9. **Scoring ledger vocabulary** — recorded/pending/awarded/gain/pay/collect for one ledger.
10. **Holdings** — one object, five role nouns, five creation pipelines, no axis statement.

These are the "wrong word talking to the AI" cases in the strict sense: each is a coherent idea that was described a second time with new vocabulary, and the text does not know it already has it.

**Deliberate asymmetries** (documented, not defects): the Troupe/World rules differ in currency (Day actions vs responses), information (investigate vs bluff), scoring (Secured vs conclusions) and lifecycle (effort/Fatigue vs Strain/Drive). These are core design, not drift — but their **surface vocabulary** still needs an index (DUP-11, DUP-22).

### 4.4 Refuted seeds (kept here because the user asked for them)

| Seed hypothesis | Verdict | Why |
|---|---|---|
| Disperse and Demobilise are mirror removals | **Refuted** | Targets are disjoint: Disperse removes World specialists/grogs/attachments; Demobilise removes the World's *own* power at Strain 0. They share only a prose skeleton and a Day-action frame; verdict is cross-reference, not merge (DUP-11). |
| Exhaustion family is one fragmented system | **Refuted** | Fatigue (person, effort cap), Strain (power load), Stun (action lock), Suppressed (contribution zero), broken (power state), effort-zero (resource poverty) are five distinct machines with different clocks and interactions. Merging would be a design change (DUP refutation; glossary "Status" is under-inclusive, GAP-06). |
| Seven action economies are one re-implemented currency | **Refuted** | Day action, beat, response, Reply, once-Night, once-cycle, once-lifetime are separate stores with different owners, scopes and reset clocks (§3.2). Only the words overlap (`action`, `use`). |
| Power vs specialist are duplicate creature types | **Nuanced** | The type split is deliberate; the duplicated part is the shared World intervention/anchor machinery, which is implemented three times (DUP-04, DUP-22). |
| Every duplicated system is accidental | **Refuted** | Many "duplicates" are deliberate asymmetric twins; the report separates them by function comparison and by whether either implementation cites the other. |

### 4.5 Repeated-invariant duplication (the maintenance layer)

Even where no rule is wrong today, the text contains multiple independent statements of single invariants. The highest-value examples: Unique (ch.7, ch.11, ch.12, glossary), the summon exception (ch.11, ch.12), "the World never moves a Situation forward" (ch.2 twice), Hold:none (ch.2, ch.10), tool Day passive (ch.3, ch.5), crew definition (Components, ch.11), the table diagram (Manual 1 ch.2, Manual 2 front matter), and the whole Quick Reference and glossary as third and fourth copies. These are not bugs; they are the substrate that produced the R7 drift (nine missing glossary action verbs, QR dropping legality). The remediation plan treats them as generated/index layers, not norm text.

---
## 5. GAP register — missing, undefined or contradictory specification

**Reading the register.** 24 rows, ID order. "Evidence" is a verbatim quote at the cited line (verified). "Source" maps back to the raw analyst/Lead rows (`CORE GAP-CORE-nn`, etc.) in `.team/findings-*.md`. Thematic index:

| Theme | Rows |
|---|---|
| Lifecycle ordering and phase semantics | GAP-01 (Hold vs departure), GAP-03 (phantom conclusion effect), GAP-09 (Secure destroys holding vs reserve), GAP-22 (setup placements) |
| Night / Challenge procedure model | GAP-02 (window contradiction), GAP-08 (anchor inherits route wording), GAP-13 (obstruction), GAP-21 (then by power) |
| Entry, concealment and creatures | GAP-04 (hidden entry), GAP-12 (person) |
| Reference apparatus and optional module | GAP-05 (dangling refs/module), GAP-06 (glossary holes), GAP-17 (copy limits), GAP-18 (token accounting) |
| Card/Plan state and naming | GAP-07 (face-up prepared state), GAP-11 (one-shot), GAP-24 (card/holding names) |
| Data schema and reachability | GAP-14 (2 orphan holdings), GAP-15 (keyword schema) |
| Vocabulary / orphan systems | GAP-10 (liquidation), GAP-16 (owner/controller), GAP-19 (replacing holding), GAP-20 (source-in-reserve), GAP-23 (stale diagram) |

| ID | Sev | Subsystem | Location | Evidence (quote) | Issue | Fix / recommendation | Source |
|---|---|---|---|---|---|---|---|
| GAP-01 | Major | Situation lifecycle / scoring | manual.md:204 | the first Aftermath at which it is at or past its Hold position | Ch.1 defines a Held Situation without requiring it to remain live, but ch.10 resolves departures (step 3) before Holds (step 4) and step 4 covers only remaining live Situations. A target Secured or Salvaged while standing on its Hold position is therefore never Held. Example 1 secures the Scriptorium at III (its Hold position) and records no Situation income. | 1 World point is disputed whenever the Troupe Secures a job at its Hold position (a common pre-final panel). Add 'and remains live after step 3' to ch.1/Glossary Hold, with a cross-reference to ch.10 step 4. | CORE GAP-CORE-02 + PROC EDGE-PROC-01 |
| GAP-02 | Major | Night / window model | manual.md:482 | The World may intervene and the Troupe may Reply (below) | Ch.4's generic non-Challenge procedure promises an intervention window and a Reply for every action that is not a Challenge. In fact only Work an anchor has both; Reconnoitre and Regroup are Reply-only and Withdraw has neither (manual.md:478, :485). No step list fixes when a non-Challenge Reply resolves relative to effort payment. | Players can claim a World window on Reconnoitre/Regroup or a Reply to Withdraw; Reply-vs-effort ordering is undefined. Replace with a three-row window table (Challenge/anchor; Reconnoitre/Regroup; Withdraw) and a declare-or-Reply-pay-effort-resolve sequence. | CORE GAP-CORE-01 + REF EDGE-REF-03 |
| GAP-03 | Major | Aftermath | manual.md:817 | apply its printed World-conclusion effect, then it departs | Step 3 (and ch.1, the cap rule and Glossary) instruct players to apply a printed World-conclusion effect, but no base Situation card prints such a field. Card data ends with the rank line, panel table and District/reward line; panel effects are current-panel effects only and the final panel is often blank. | Every World conclusion asks for a nonexistent field and invites replaying the final panel (forbidden by 'only the current panel applies'). Delete the clause or define the field; if the intent is the reward, merge it with the next sentence. | PROC GAP-PROC-02 |
| GAP-04 | Major | Intel / hidden information | manual.md:768 | including opening placement, deployment, recruitment and Hire | The hidden-entry rule allows any World creature to enter face down and calls 'public creation choices' public, but that category is never enumerated. Hire's identity is fixed by the public holding profile; escalation lines print the creature's name; setup placements are explicitly hideable. The passages contradict each other, and setup's 'publicly places' is ambiguous. | Cannot decide whether a hired or escalation token may be face down; affects Intel targets and whether a known-identity power blocks Work an anchor until revealed. Define 'publicly identified entry' per route and make each entry method point to one rule. | CREAT GAP-CREAT-01 + Lead GAP-L-07 |
| GAP-05 | Major | Reference apparatus / optional module | manual.md:120 | additional-material/advanced-situations.md | Two external references are dangling: the optional Advanced Situations module (absent) and the 'illustrated manual' link manual-2.html (the sibling file is manual2.md). The missing module is load-bearing: it supplies Engineering, which gates a base-game specialist's alternate mode, and the glossary's Arcane/Engineering and Magus entries. | The base game remains playable only because Practical Deputy's module branch explicitly falls back; one of sixteen specialist profiles has an unreachable mode and two glossary entries define terms only the module supplies. Ship the module, or mark module clauses module-only and fix the link. | CREAT GAP-CREAT-09 + PROC GAP-PROC-06/-07 + REF GAP-REF-02 + Lead GAP-L-03 |
| GAP-06 | Major | Reference apparatus / glossary | manual.md:2423 | World Day action: pay 2 to create a chosen World specialist | The 125-entry glossary has alphabetical holes where core action verbs should be: Reconnoitre, Rest, Distil, Disperse, Deploy, Introduce, Relocate, Demobilise, Recover; also missing are Action, Refill, zone capacity, resolved pile, discard pile and hand. Manual 2 claims the glossary indexes terms. | Table lookup fails for most named actions, including the two the duplication hypothesis centres on. Regenerate the glossary from a canonical action list; add the missing entries or an explicit 'not defined here' index. | PROC GAP-PROC-01 + CORE GAP-CORE-07 + Lead GAP-L-06 |
| GAP-07 | Major | Plan / prepared state | manual.md:1630 | bind that same physical card face up at the named destination | Transfer Preparations mandates a prepared Plan that is face up, while the rules state prepared Plans are always face down and a revealed prepared Plan stays face down with known identity. No rule defines a face-up prepared state; two other cards' legality (Intel reveal; a reveal Plan) depends on it. | A third Plan-concealment state exists with undefined rules. Change the card to 'bind it face down; its identity stays known', matching manual.md:791. | REF GAP-REF-03/-06 |
| GAP-08 | Major | Challenge / anchor attempt | manual.md:535 | Working an anchor uses the same steps | An anchor attempt inherits the Challenge procedure, but Reply eligibility, contribution matching and clause-answer Plans are written around 'the declared route'. An anchor has printed requirements, not a route, so what a contribution Plan must match and what a clause-answer Plan chooses is left to analogy. | Anchor Replies are a core way to remove specialists and powers; unclear whether a contribution Plan must match an anchor clause. Add 'for Work an anchor, read the anchor requirements as the declared route'. | CORE GAP-CORE-05 |
| GAP-09 | Minor | Aftermath departure cleanup | manual.md:855 | permanent World holdings move to the reserve | Within ch.10, step 3 destroys every World holding in a Secured zone, but the general departure rule (cross-referenced by step 3) sends permanent World holdings to the reserve. Ch.11 and the Quick Reference confirm destruction, so the exception is real but ch.10's own departures text omits it. | Read from ch.10 alone, a permanent World holding returns to reserve instead of being destroyed (a recurring producer). Add the Secured-zone exception to the departure rule. | PROC GAP-PROC-05 |
| GAP-10 | Minor | Vocabulary / orphan term | manual.md:149 | recovery or liquidation cannot select an invoked Plan | 'Liquidation' occurs exactly once in both manuals and names no procedure. It appears alongside recovery as an operation that can select a Plan. | A player looking for the liquidation system finds none; a deleted subsystem is still referenced. Delete the word or restore the procedure. | PROC GAP-PROC-04 |
| GAP-11 | Minor | Plan vocabulary | manual.md:148 | resolving one-shots do not count towards that limit | 'One-shot' is undefined and means two different things: a Plan currently resolving (here and at :407) and an instantaneous Supply effect (ch.7/:734, ch.13/:1078, appendix/:2305). In the Plan sense it names no distinguishable class, because every Plan is a one-use card. | Readers cannot tell which Plans the prepared-limit exclusion covers. Replace with 'a Plan that is currently resolving' and 'an instantaneous Supply effect'. | Lead GAP-L-05 |
| GAP-12 | Minor | Creature vocabulary | manual.md:691 | A person has at most one Fatigue marker. | 'Person' is never defined, although Fatigue, Push, Withdraw, overrun and many cards key off it. The rules appear to mean the six starting Troupe creatures, but grogs are also creatures and the text never says which can be a person. | Ambiguity over whether a grog can take Fatigue or be a Push/Withdraw target. Add a glossary entry: 'Person - a creature with printed effort (the six starting Troupe creatures)'. | CREAT GAP-CREAT-03 |
| GAP-13 | Minor | Power state | manual.md:732 | Its ongoing obstruction stops. | 'Obstruction' is defined only in the Glossary and used only in break/cancellation clauses. No rule creates an ongoing obstruction: printed interventions last only for the attempt, and every effect must state duration, so the only obstruction is an unresolved attempt's pending effect. | Readers may infer powers have persistent board effects that must be tracked. Reword to 'its pending or applied intervention effects on unresolved attempts' and drop the special noun. | CREAT GAP-CREAT-05 |
| GAP-14 | Minor | Card data / holdings reachability | manual.md:1781 | The World's eight faction holdings arrive with Situations as temporary holdings | Reachability closure: no escalation line names The Counting House (Failing Market muster row) or The Commission's Hall (Commission muster row); neither is a Situation reward; Establish a Holding lists only four other World holdings. Eleven of thirteen World holdings are reachable; two of 28 holding reference cards are orphaned. | Two reference cards can never enter play, and the 'eight faction holdings arrive or are won' claim is false for two. Add each to an escalation line, a World-concluded reward, or the Establish a Holding list. | REF GAP-REF-01 |
| GAP-15 | Minor | Card data / keyword schema | manual.md:1804 | keywords: Infernal, Potent 2 | The Thing Beneath the Weir is the only profile with plural 'keywords' and two tags; every other power/specialist header prints exactly one. Infernal is a domain, and no base rule or card names it. Separately, the Situation reference promises a 'keyword' field that no Situation prints (it prints domain/detail). | Schema inconsistency: unclear whether both tags are keywords; one is inert. Print 'keyword: Potent 2', record Infernal only if a rule names it, and change the Situation reference to 'domain and detail'. | REF GAP-REF-04 + GAP-REF-06 |
| GAP-16 | Minor | Ownership vocabulary | manual.md:1074 | regardless of controller, including your own | 'Owner' and 'controller' are treated as distinct concepts and cards target 'regardless of its controller', but neither term is defined in rules or Glossary and no effect changes control. Every preparable Plan/bound card is controlled by its owner. | Undefined vocabulary invites inventing a control-transfer rule. Define both terms or remove the distinction and the clauses. | REF GAP-REF-08 |
| GAP-17 | Minor | Deck / copy limits | manual.md:152 | identifies the card in deck lists, copy limits, references and errata | No copy-limit or deck-construction rule exists in Part One. Deck composition is fixed by the two tables; the only limits are hand 7 and three prepared Plans. 'Copy limits' has no referent. | Harmless today, but the rules promise a concept they never define and block future deck variants. Delete 'copy limits' or state explicitly that deck lists are fixed. | REF GAP-REF-07 |
| GAP-18 | Minor | Component accounting / data model | manual.md:113 | plus token copies of The Watching Bell | The data model contains nine power tokens at any time (four token-only reference cards plus five token copies of card/seed powers), but the 165 count includes only the four reference cards; the five token copies have no counted component. The four token-only power profiles are also filed under Holdings with no subheading. | Component accounting undercounts power tokens and players must proxy five without a listed piece; a reader enumerating holdings finds 32 entries. List the five token copies as reference pieces and add a token-only-powers subheading. | REF GAP-REF-09 + GAP-REF-05 |
| GAP-19 | Minor | Holding lifecycle | manual.md:932 | Replacing a holding loses its improvements | 'Replacing a holding' is described as a known transition, but there is no general replace procedure: for the Troupe it exists only as discard-at-full-covenant when gaining; World holdings may not be replaced at all. | A state transition described in the text cannot be performed for World holdings. Name the only real case or add a defined World replace procedure. | CREAT GAP-CREAT-07 |
| GAP-20 | Minor | Holding / grog source links | manual.md:928 | A source in reserve is inactive but keeps its links | Orphan rule: linked grogs can only be World grogs, and a World holding enters the reserve only when its Situation departs, at which moment every Bound grog there stops existing; Troupe holdings never leave play. The reserve-source link rule has no reachable state. | Dead rule in the base game and a maintenance hazard if a future card moves a holding. Delete the clause or add the card that moves a holding without removing its Situation. | CREAT GAP-CREAT-08 |
| GAP-21 | Minor | Power / Drive ordering | manual.md:723 | then by power | Drives that fire at the same moment resolve in Situation creation order, then by power. No order among powers is defined, and a zone holds at most one power, so a same-moment tie inside one Situation cannot arise; across Situations each Drive's event is local. | An unexecutable tiebreak that invites inventing a power order. Delete 'then by power' or define a power order. | CREAT GAP-CREAT-04 |
| GAP-22 | Minor | Setup / specialist creation | manual.md:174 | Placements you don't use are lost. No later Situation grants new ones. | The sentence reads as if no later specialists exist, contradicting Recruit (any of sixteen profiles) and escalation specialist arrivals. | Setup readers may conclude specialists are a finite opening resource. Reword to 'no later Situation grants opening placements'. | PROC handoff (CREAT/PROC joint) |
| GAP-23 | Minor | Situation model / reference diagram | manual.md:296 | track I-II-III-IV | The ch.2 'table at a glance' diagram caps the track at IV, while ch.2 text allows final positions III-V and The Working at the Unfinished Tower prints final position V. Manual 2's separate diagram omits the range and does not repeat the error. | The stale diagram can make the V-track Situation look illegal. Update the diagram to I-V (or omit the range) and correct the duplicate diagram policy. | Lead GAP-L-01 |
| GAP-24 | Minor | Card naming | manual.md:938 | Named create-or-enhance cards have two modes | Four Plan cards share their rules name with holding tokens (Greybank's Gatehouse, The Mercenary Hall, Friends at the Archive, plus the Training card naming holdings' capabilities). The rules rely on 'named' to disambiguate card vs holding, while the rules-name clause also promises copy limits (undefined). | Players can confuse the card with the holding it creates; copy/unique checks have no stated cross-type rule. Add a naming convention: card name + 'card'/'holding' qualification in rules text. | Lead GAP-L-08 |
**Gap assessment.** Eight Major gaps cluster around two systemic causes: (a) the **Aftermath/Situation lifecycle** was specified in two places (ch.1 summary vs ch.10 procedure) and the summary was not updated when capture-order was added — GAP-01 and GAP-03 are both "summary says do X, procedure cannot"; (b) the **reference apparatus was generated from an older action list** — GAP-05, GAP-06, GAP-18 all trace to missing or stale generated layers. The Minor gaps are mostly orphan terms and unreachable data. No gap prevents a determined table from playing; all eight Major gaps are resolved by a single explicit ruling each, and each ruling is named in the row.

## 6. EDGE register — timing, priority, ordering and state-reachability

**Reading the register.** 20 rows; four are Major. Each row gives a concrete scenario, the competing readings, and a recommended ruling. Thematic index:

| Theme | Rows |
|---|---|
| Compulsory events vs the step model | EDGE-02 (break cancels applied suppression), EDGE-03 (anchor own-Drive), EDGE-04 (Drives/reveals mid-action), EDGE-05 (forced choice step 2b) |
| Endings and their accounting | EDGE-01 (overrun after Prevent/Negate), EDGE-13 (overrun/withdraw at final position) |
| Dusk/decline boundaries | EDGE-06 (decline → responses → containment) |
| Hold accounting under the cap | EDGE-09 (mark-then-unmark), EDGE-10 (unpaid Hold later) |
| Action legality | EDGE-07 (no-op actions), EDGE-08 (Stun vs assistant role) |
| Plan/recovery state | EDGE-11 (recovery destinations), EDGE-12 (rebound Plan invocation) |
| Aftermath ordering | EDGE-14 (reward then sacrifice), EDGE-15 (Introduce arrival pump) |
| Unique/reserve/summon | EDGE-16 (token copy vs hand card), EDGE-17 (reserve counts as in play), EDGE-19 (double summon same Dawn) |
| Card/data traps | EDGE-18 (Ethereal at 0 Supplies), EDGE-20 (vacuous supply gate) |

| ID | Sev | Subsystem | Location | Evidence (quote) | Scenario / ambiguity | Readings / recommended ruling | Source |
|---|---|---|---|---|---|---|---|
| EDGE-01 | Major | Night / overrun | manual.md:495 | If the beat budget runs out without a Secure, a Salvage or a Withdraw | Beat 6 of 6; the World invokes a Prevent or a surviving Negate and the attempt ends early. There is no Secure, Salvage or Withdraw and the budget is 0. Does overrun fire? The cleanup appendix's 'if it ends or overruns' suggests yes, but no passage says a Prevented/Negated final attempt causes overrun. | Reading A: overrun fires literally (all committed take Fatigue, carried grogs destroyed, +1 World point). Reading B: the attempt ended by card, not exhaustion. State it in ch.4's overrun bullet. | CORE EDGE-CORE-01 |
| EDGE-02 | Major | Power break / effect cleanup | manual.md:732 | Cancel its still-pending intervention effects and remove its remaining obstruction | A power applies a suppression at step 4, then its Drive fires and breaks it at step 5, before the attempt's outcome resolves. Does the already-applied suppression still bite at step 7? The break rule cancels still-pending effects and remaining obstruction, but a suppression applied at step 4 is neither 'still-pending' nor a requirement modifier. | Readings: removed (suppression is an intervention effect on an unresolved attempt) vs persists (applied at step 4, not listed). A broken power's effect can decide the stage. List the effect types cancelled (modifier/suppression/restriction/Stun) vs kept (one-shot Supply). | CREAT EDGE-CREAT-01 |
| EDGE-03 | Major | Anchor attempt / break | manual.md:738 | sets the named power to Strain 3, breaking it | Work an anchor on a power at Strain 2 whose Drive is 'first committed X contribution'; the Troupe commits the matching capability at step 5, the target's own Drive fires, Strain reaches 3, the power breaks and the Situation moves back one position. The clean-anchor no-move promise is then defeated, and the target is broken at step 7 although it was legal when declared. | Readings: the break's move stands (separate recorded event) vs the clean-anchor rule governs the whole attempt. Also undefined whether the step-7 check is valid on a now-broken target. Define that Drives and breaks resolve even during anchors and that a broken target fails cleanly without undoing the move. | CREAT EDGE-CREAT-02 |
| EDGE-04 | Major | Event sequencing inside steps | manual.md:772 | Reveal it before it activates, when a Drive fires or it breaks | Reveals, Drives and breaks can fire outside the listed resolution points: a step-1b Intel reveal fires a reveal-Drive that can break the power and move the Situation before the intervention window; a Day Reconnoitre can fire a Drive although 'nothing interrupts a Day action'; one card instructs resolving 'immediate reveal consequences', a term defined nowhere. | No general sequencing rule exists for compulsory events triggered mid-action, and different tables will resolve them at different moments, changing the panel and the attempt. Add one rule: a Drive/break resolves immediately when its event occurs, including mid-step, before continuing. | CORE EDGE-CORE-02/-05/-06 + REF EDGE-REF-02/-04 |
| EDGE-05 | Minor | Challenge step model / card windows | manual.md:1586 | then the Troupe immediately chooses to accept or refuse, before its Reply | Three World cards insert a forced public Troupe choice between the intervention (step 2) and the Reply (step 3), but ch.5's summary and step list have no choice step. The three cards word the timing differently; only two define what happens if invocation Drives/breaks move the Situation before the choice. | Ordering hole that can make the choice apply to a changed panel. Add a normalised step 2b (resolve forced public choices) and use one wording on all three cards. | REF EDGE-REF-02 |
| EDGE-06 | Minor | Decline / Aftermath | manual.md:454 | The World receives three responses, even if the Troupe declined | Troupe declines at Dusk; Aftermath still resolves. The World holds three usable responses, and Aftermath step 1 lets it spend each unused response plus 1 Supply to reduce Strain. Nothing in ch.3 or the Response glossary entry connects decline to containment. | A declined cycle can still heal three Strain for three Supplies. Text favours this but no sentence says so; state 'decline skips only the Night; the World still receives responses and may spend them at Aftermath step 1'. | CORE EDGE-CORE-03 + PROC EDGE-PROC-03 |
| EDGE-07 | Minor | Action legality | manual.md:421 | either gain 1 Intel there (maximum 2), or reveal one face-down item there | A Situation already has 2 Intel and no face-down items. The Troupe declares Reconnoitre there. Is the action illegal (no mode available) or legal with no effect? Rest, by contrast, is explicitly legal on a creature that does not need it. | No general no-op/legality policy exists; two actions imply opposite policies. State one policy: an action is legal if its printed conditions are met; Reconnoitre additionally requires at least one available mode. | CORE EDGE-CORE-04 |
| EDGE-08 | Minor | Stun / challenge roles | manual.md:681 | nobody substitutes for them | The World Stuns Bran at step 2/4; Bran was going to be the assistant. At step 5 the Troupe may still choose at most one assistant from the party. Does 'nobody substitutes for them' lock the role, or may another party member take the unassigned assistant slot? | Reading A: Stun only removes that person's contribution, another may assist. Reading B: the role is locked and the assistant slot is lost. Reword to clarify that another party member may take an unassigned role. | CORE EDGE-CORE-06 |
| EDGE-09 | Minor | Aftermath / Hold accounting | manual.md:823 | record 1 point as Situation income and mark the Hold used | Step 4 records every qualifying Hold and marks it used; step 5 may then decide a Hold is unpaid under the cap, and step 5's note requires its marker to be left unused. The procedure is described mark-then-unmark. | A literal reader marks the Hold used and later reduces the conclusion award by 1; the intended reading is provisional marking. Reword step 4 to 'record provisionally' or mark in step 5. | PROC EDGE-PROC-02 |
| EDGE-10 | Minor | Aftermath / Hold timing | manual.md:830 | A Hold that isn't paid leaves its marker unused. | Cap leaves a Hold unpaid while the Situation stays at or past its Hold position. Ch.1 says the Situation 'is Held' at the first Aftermath at which it is at/past Hold (one-shot); step 4's unused-marker condition and the note that an unpaid Hold does not reduce the later award suggest it may pay at a later Aftermath. | Readings differ on timing and whether the marker is ever used; net points are the same. Clarify: an unpaid Hold may be paid in any later Aftermath while the Situation remains at/past Hold, or declare it lost. | PROC EDGE-PROC-09 |
| EDGE-11 | Minor | Recovery | manual.md:860 | secretly chooses a destination Situation for each of their unbound Plans | Recovery lets a player choose a destination Situation for each unbound Plan but never states that the destination must be live, whether capacity/Prepared-Plan limits apply, or what happens if no live Situation exists (possible when the queue is exhausted). | Resolution is by inference only; a player could rebind to a departed Situation or exceed the three-prepared limit. State legality and the no-live-Situation fallback. | PROC EDGE-PROC-04 |
| EDGE-12 | Minor | Recovery / Plan state | manual.md:863 | A rebound Plan has not been prepared at its new Situation | A Plan rebound through recovery is 'not prepared at its new Situation' for card rewards, yet Reply eligibility requires a Plan 'prepared at the active Situation or from hand'. If read strictly, a rebound Plan can never be invoked at its new Situation, making recovery pointless. | The scoped qualifier implies rebound Plans are prepared for invocation but not for prep-reward cards. Reword explicitly and define 'rebound' in the glossary. | PROC EDGE-PROC-05 |
| EDGE-13 | Minor | Endings / overrun / withdraw | manual.md:818 | stays on the table, with no points, unless it was also World-concluded above | The Troupe overruns or withdraws while the target is at its final position (due). Step 3 says the overrun target stays on the table unless also World-concluded; ch.2 says a due target concludes unless Secured/Salvaged. The same target therefore both overruns (uncapped +1) and concludes (capped award); players read them as alternatives. | Needs one explicit ruling: a due overrun/withdrawn target is World-concluded and pays its conclusion award subject to the cap, while the overrun point remains uncapped. | PROC EDGE-PROC-06 + EDGE-PROC-10 |
| EDGE-14 | Minor | Aftermath ordering | manual.md:820 | After all step-3 departures, the World gains its set-aside reward holdings | A World-concluded Situation's reward holding is placed at step 3 into a surviving zone; step 6 then sacrifices that same Situation as excess. Does the freshly gained permanent holding stay or follow the departure to reserve? 'Sacrifice does not undo captured outcomes, recorded points, ...' does not mention rewards. | Literal rules place the reward, then send the holding to reserve at sacrifice; surprising and unstated. Add a sentence to step 6 or the reward rule. | PROC EDGE-PROC-07 |
| EDGE-15 | Minor | Introduce / sacrifice | manual.md:431 | Introduce a Situation | The World Introduces a Situation during Day (1 Supply + 1 action); its escalation arrival resolves immediately on entry; at Aftermath step 6 it may be sacrificed as excess. Sacrifice sends surviving powers and specialists to reserve. This is a legal arrival pump with no stated guard. | Whether the arrival survives the sacrifice is unstated; if it does, the action buys a free arrival for 1 Supply. Confirm intent or add a guard/one-line ruling. | PROC EDGE-PROC-08 |
| EDGE-16 | Minor | Unique / token copies | manual.md:982 | cannot be deployed, Relocated or sent to a zone by recovery | An escalation token copy of a deck power arrives while the matching card is in the World's hand. The Unique rule forbids deploying the card while a power with that name is in play; no rule discards, substitutes or states that the hand card is unplayable. The only release is Demobilise on the World's own token. | A card in hand can be dead indefinitely; players may disagree whether a token copy 'is' the power. State that card and token copy are interchangeable, or that playing the card replaces the copy. | REF EDGE-REF-01 |
| EDGE-17 | Minor | Unique / reserve | manual.md:983 | When an arrival names a power that is already in play, it summons that power | A summons-named power (the seed Custodian) is in the reserve after its host Situation departed. The summon rule says 'already in play'; Unique says 'counting the reserve'. Is the reserve power summoned, or is a token copy created (illegal duplicate state)? | Readings disagree on whether reserve powers can be summoned. Define 'in play' to include the reserve for Unique/summon checks. | CREAT EDGE-CREAT-03 |
| EDGE-18 | Minor | Ethereal / cost reduction | manual.md:1019 | The first paid intervention or committed contribution consumes it | An Ethereal World grog's Supply payment is reduced to 0 by Standing Arrangements. The World pays 1 response and 0 Supplies. Is that a 'paid intervention' that consumes the Ethereal source? | Readings: any activation cost paid counts vs Supplies > 0 required. State that a paid intervention reduced to 0 Supplies still counts. | CREAT EDGE-CREAT-04 |
| EDGE-19 | Minor | Arrivals / summoning order | manual.md:972 | resolve all newly reached arrivals in creation order | At one Dawn two Situations both reach a position naming the same Unique power; in creation order the first summons it to zone A, then the second summons it from A to zone B. The first arrival's result is undone. | RAW sequential summons makes the last zone win; a shared-arrival reading might forbid re-claiming. State whether a power may be summoned more than once in one arrival step. | CREAT EDGE-CREAT-05 |
| EDGE-20 | Info | Card text / supply gate | manual.md:1636 | while World will have fewer than 12 Supplies after paying for this invocation | Supplies cap at 12 and the card costs 1, so after paying the World always has at most 11 (<12); the gate is effectively always true and can fail only if a Cheap 1 discount makes the payment 0 with exactly 12 Supplies. The condition looks like a real restriction but is nearly vacuous. | Looks like an intended pre-payment check; players may argue the reading. Reword to the intended supply condition. | REF EDGE-REF-05 |
**Edge-case assessment.** The four Major edge cases all concern **compulsory events firing outside the step lists** — a symptom of the Challenge procedure being specified first for the four card-driven steps and later decorated with Drives, breaks and reveals that can fire at any step boundary. One general rule ("a compulsory event resolves immediately when it occurs, including mid-step, before continuing") plus one normalised choice step would close the whole cluster. The Minor edge cases are lifecycle corners (recovery, Hold accounting, sacrifice ordering) and single-card interactions; most need one sentence each.

## 7. DUP register — accidental duplication, homonyms and repeated layers

**Reading the register.** 24 rows. "Implementation A (quote)" is the primary quoted implementation at the cited line; the issue/verdict column names the second implementation and the recommended action: **merge** (one function, two implementations), **rename** (one function, two words), **cross-reference** (deliberate asymmetry, document the interface), **delete** (orphan/vestigial), **regenerate** (generated layer that has drifted). Verdict tally (approximate, rows carry several actions): ~3 merge/consolidate, ~9 rename/homonym, ~6 cross-reference, ~2 delete/merge-redundant, 1 regenerate, ~4 normalise/reconcile.

| ID | Sev | Subsystem | Location | Implementation A (quote) | Duplication and verdict | Recommended action | Source |
|---|---|---|---|---|---|---|---|
| DUP-01 | Minor | Night / Day actions | manual.md:421 | either gain 1 Intel there (maximum 2), or reveal one face-down item there | Reconnoitre exists twice: as a Day action (M1:421, any live Situation, 1 action + 1 effort) and as a Night beat (M1:473, active Situation, 1 beat + 1 effort). Same effect and cost; only the currency and target scope differ, and the wording drifts ('any of your creatures' vs 'committed or home person'; 'a creature or a prepared Plan' vs 'one face-down item'). | Merge into one procedure with two access points; keep one wording. Highest-value single confirmation of the user's word-drift hypothesis. | CORE DUP-CORE-01 + Lead DUP-L-03 |
| DUP-02 | Minor | Effort recovery | manual.md:423 | Remove any Fatigue and restore 1 effort, up to 2 | Rest (Day, 1 Supply, removes Fatigue + restores 1 effort) and Regroup (Night beat, restores 1 effort, cap 1 while fatigued) are two implementations of effort recovery; a third is Dawn auto-raise. Card modifiers of Regroup repeat the same template. | Keep the deliberate Day/Night asymmetry but publish one 'Effort recovery' box stating the three procedures and the cap difference (Rest can reach 2 on a fatigued creature; Regroup caps at 1). | CORE DUP-CORE-02 + REF DUP-REF-02 + Lead DUP-L-02 |
| DUP-03 | Minor | Power repair | manual.md:433 | Reduce the Strain of a power in play that has Strain by 2 | Contain (Day action, 1 Supply, -2 Strain) and Aftermath containment (unused response + 1 Supply, -1 Strain) are the same repair function with different rates and currencies; ch.7 repeats the Aftermath form and the Glossary collapses both into one entry without the rate difference. | Rename the Aftermath form (e.g. 'discharge responses') and state both rates wherever 'containment' appears. | CORE DUP-CORE-03 + PROC DUP-PROC-05 + CREAT DUP-CREAT-08 |
| DUP-04 | Minor | World intervention economy | manual.md:713 | Safe: pay 2 Supplies. No Strain. | One paid local intervention is implemented per source type: power (safe 2 Supplies / Overdrive 1 Supply + Strain), specialist (1 response + printed Supply), World grog (1 response + 1 Supply), Complicate (2 Supplies), Plans (response + prepaid/printed cost). The rules present one intervention window but no single price table or shared procedure text. | Merge the procedure text into one parameterised 'World intervention' rule and keep the price formulas as per-source parameters in a table. | CORE DUP-CORE-05 + CREAT DUP-CREAT-03 + REF DUP-REF-06 + PROC DUP-PROC-10 |
| DUP-05 | Minor | Tag / keyword / trait | manual.md:1013 | A tag is a word printed on a card or a reference card | One labelling mechanism carries four names: tag (rules chapter), keyword (every card profile field, and a glossary entry), trait (prose and situation panels), and 'printed word' (tag-table header). The definitions of Tag and Keyword are near-identical; the Situation reference promises a 'keyword' field where the data prints domain/detail. | Rename to one canonical term (keyword/tag), reserve 'trait' for panel-granted labels or delete it, fix the data-schema fields, and keep one definition with the tag table as its typed enumeration. | CREAT DUP-CREAT-01 + REF GAP-REF-06 + Lead DUP-L-05 |
| DUP-06 | Minor | Prepared state / lifecycle | manual.md:407 | bind it face down to a live Situation | Bound is two unrelated mechanisms: a Plan preparation state (prepared/bound/unbound; M1:148, :407, :856) and a lifetime tag for grogs, temporary holdings and attachments (M1:1020, :953). The Glossary's single 'Bound' entry covers only the lifetime sense; ch.10 uses 'unbound' for departing Plans while ch.12 uses 'Bound' for departing grogs. | Rename the Plan state (e.g. 'placed at a Situation' vs 'displaced/unplaced') or rename the tag (e.g. 'Tied'); add a homonym note. | CORE DUP-CORE-07 + Lead DUP-L-07 |
| DUP-07 | Minor | Source vocabulary | manual.md:2439 | Anything that contributes to a clause: the leader, an assistant or the external source | Three unrelated referents share the noun 'source': contribution source (leader/assistant/external), source holding (the holding instance that created a grog), and Ethereal source (a tagged piece consumed by first use). All three live in the same creature/economy subsystem cluster. | Rename two: 'origin holding' for the grog link and 'Ethereal piece' for the tag; keep 'source' only for clause contributors. Add homonym indexing. | Lead DUP-L-06 + CREAT term ledger |
| DUP-08 | Minor | Plan / recovery | manual.md:408 | Return one of your prepared Plans, bound or unbound, to your hand | The verb 'recover' carries two unrelated systems: the Day action Recover a Plan (return to hand) and Dawn Recovery (send reserved material and unbound Plans to live Situations). Ch.10 then uses 'recovery' for a five-step procedure while the Day action is also called recovery. | Rename the Day action (e.g. 'Reclaim a Plan'); keep Recovery for the Dawn procedure; define 'rebound' in the glossary. | PROC DUP-PROC-04 + Lead DUP-L-09 |
| DUP-09 | Minor | Scoring ledger | manual.md:198 | recorded the moment they arise, but they are awarded together | One ledger is presented in at least three vocabularies: recorded/awarded (ch.1, ch.10 step 7), pending (setup:178; ch.10:840), and gain/pay/collect (ch.1 table; ch.10 steps 3-5). 'Pending' is never defined; ch.1's 'When' column mixes record-time with award-time, and one row (overrun) says Aftermath although the point is recorded during Night. | Define three canonical states (Recorded -> Pending? -> Awarded) and use them everywhere; every point source should state both moment-recorded and step-awarded. Delete 'pending' if Recorded covers it. | CORE DUP-CORE-06 + PROC DUP-PROC-06 + GAP-PROC-09 + Lead GAP-L-04 |
| DUP-10 | Minor | Holdings model | manual.md:979 | that faction's World holding, as a temporary holding | One holding object is described by five role nouns (temporary/permanent lifecycle, source instance, reward provenance, muster point function) and created by five pipelines (Hire is not creation; escalation, reward, card effect, named create/enhance Plan). Nothing states the axes; 'muster point' has no distinguishing rule because every World holding permits Hire. | Add one holding table with orthogonal attributes (temporary\|permanent; linked\|unlinked; acquired by reward\|card\|arrival) and use role adjectives rather than redefining the noun. | CREAT DUP-CREAT-07 + REF DUP-REF-05 + Lead CD-14 |
| DUP-11 | Info | Removal of pieces | manual.md:424 | Remove one named specialist, grog or attached permanent from play | Removal is four procedures with disjoint targets: Disperse (Troupe Day; World specialists/grogs/attachments), Demobilise (World Day; its own power at Strain 0), Work an anchor (Night beat; power break or creature removal), Contain/Sacrifice (repair/excess Situations). Disperse and Demobilise look like mirror twins but are not: their targets do not overlap. | Ensure the asymmetry is documented: a single removal matrix (author, phase, cost, legal targets, destination) would prevent misreading Demobilise as Disperse's twin. | REF DUP-REF-01 + CREAT DUP-CREAT-04/-05 (refutes Lead seed) |
| DUP-12 | Info | Concealment / reveal | manual.md:784 | 1 Intel at a Situation reveals one face-down item there | One concealment model has five reveal channels: Intel spend, Day Reconnoitre, Night Reconnoitre, and card effects that reveal two items or a named Plan without Intel. Two information states share 'face down' (creature identity vs Plan identity), and the Intel windows are restated in ch.3, ch.5 and ch.9. | Publish one reveal-channel list stating which channels cost Intel; define 'face down' (physical orientation) vs 'unknown identity' (information state); make ch.9 the single window list. | CREAT DUP-CREAT-09 + CREAT DUP-CREAT-06 + REF DUP-REF-04 + Lead DUP-L-03 |
| DUP-13 | Info | Effect vocabulary | manual.md:659 | A named contribution counts as 0 for this attempt | Four words disable a source: suppression (contribution 0), restriction (cannot fill a role), Barred (cannot contribute/use abilities), Stun (cannot act/contribute/spend). Cards use 'suppress' for both contribution-level and source-level effects; rules distinguish them but the words invite conflation. | Keep the taxonomy but normalise card wording to the exact tag and cross-reference the 'ways the World says no' table. | REF DUP-REF-07 |
| DUP-14 | Info | Endings / denial | manual.md:660 | The attempt ends before allocation | One 'stop the attempt' concept is implemented at four steps: cancel (step 3), Prevent (step 4), Negate (step 5), Counter-Magic (step 6); plus stage fail, withdrawal, overrun and departures. The timing table makes it deliberate, but the words 'end', 'fail' and 'cancel' span all levels and the glossary lacks Attempt/Fail/Clear entries. | Keep the timing taxonomy; add one ending-hierarchy table (attempt outcome -> endeavour outcome -> departure reason) and the missing glossary entries. | CORE DUP-CORE-09 + REF DUP-REF-08 |
| DUP-15 | Info | Repeated invariants | manual.md:712 | Every World power is Unique. | The Unique invariant is stated four times (ch.7, ch.11, ch.12, Glossary) and its summon exception twice (ch.11, ch.12); 'the World never moves a Situation forward' is restated twice in ch.2; the Hold:none rule is restated in ch.2 and ch.10 with pay/record drift. | Keep one normative statement and back-reference it; treat the other appearances as index entries. This is rule-layer duplication, not a mechanics duplicate. | Lead DUP-L-11 + Lead DUP-L-12 + CORE (seed 5) |
| DUP-16 | Info | Overrun / grog lifecycle | manual.md:497 | every carried grog is destroyed | Overrun destroys every carried grog unconditionally, while the Fragile tag makes every Troupe grog leave play on overrun. Since all carried grogs are Troupe grogs, the tag adds no case the overrun rule does not already cover; 'destroyed' and 'leaves play' also differ in vocabulary for the same token result. | Merge into one sentence and keep Fragile as flavour or a reminder; otherwise a player may reason that a grog without Fragile survives an overrun (none exists in the base game). | CORE DUP-CORE-04 |
| DUP-17 | Major | Reference apparatus / Quick Reference | manual.md:2481 | Relocate (power 2/specialist printed); Contain (1); Demobilise (1) | The Quick Reference is a third copy of the action procedures that drops legality and parameters: Seal is listed 'free' without 'other route open/one per stage'; Demobilise without 'power at Strain 0'; Contain without '-2 Strain'; and its Night line omits the Reply-only/neither distinction. It also compresses Setup from seven steps to four and drops the Gatehouse placement. | Summary layers must be generated from canonical chapters or carry explicit pointers; never let the Quick Reference be the only place a legality condition appears. Regenerate the Quick Reference from ch.3/ch.4. | PROC DUP-PROC-02/-03 + CORE handoff (GAP-CORE-01) + Lead CD-20 |
| DUP-18 | Info | Card-text templates | manual.md:1578 | Add Force 1 to this attempt's chosen route | Card data repeats templates that diverge in wording: seven Troupe contribution Plans share a Reply/capability-pair/external-slot template; three World Plans are the same 'add a capability' card with one word changed; three named create-or-enhance cards repeat ch.11's two-mode text; eleven Day-only Plans repeat the same 'Day action from hand only; cannot be prepared' line; three specialists cite the same exception rule under three different descriptions; two Troupe spell Plans overlap on Magic 2. | Normalise the templates and reference shared rules from card text; publish the capability matrix so players can see the overlaps. Reduces the maintenance surface substantially. | REF DUP-REF-09/-10/-11/-12/-13 |
| DUP-19 | Info | Table diagrams | manual.md:289 | The table at a glance | Two different table-layout diagrams describe the same game: Manual 1's ch.2 diagram and Manual 2's front-matter diagram (manual2.md:91-119). They differ in content and framing, and the Manual 1 copy carries the stale I-IV track range. | Keep one canonical diagram, generated from the zone model; Manual 2's teaching diagram should either match or explicitly be a simplified variant. | Lead DUP-L-10 + PROC |
| DUP-20 | Minor | Manual pair / teaching layer | manual.md:154 | add the district around it | Manual 2 is a second full specification layer: it restates ch.3 in 'How a cycle feels', the glossary in 'Read the table', and the core loop in a first-cycle walkthrough, and it contradicts Manual 1's onboarding advice ('skim ch.11-13' vs 'read ch.11-13 before playing'). No substantive rule contradiction was found in the examples, but every rules change must now be mirrored in four places. | Reconcile the reading path; mark Manual 2's term table and cycle summary as teaching derivatives of canonical chapters; add a maintenance note in both files. | PROC DUP-PROC-12 + CORE DUP-CORE-11 + Lead CD-20 |
| DUP-21 | Info | Boilerplate repeats | manual.md:442 | A tool's printed Day passive works while it is deployed, without being carried | Several rules are stated verbatim/near-verbatim in two chapters with wording drift: the tool Day-passive rule (ch.3:442 vs ch.5:627), the crew definition (Components:143 vs ch.11:873), and the 'current/live grog profile' terminology (ch.11:924 vs 928; Quick Reference:2502). | Pick one normative location per rule and have the other cite it; normalise 'current grog profile' in rules and card text. | Lead DUP-L-13/-15 + CREAT DUP-CREAT-02 |
| DUP-22 | Info | Creature-type parallelism | manual.md:706 | A power is a creature type available to either player. | Powers and specialists are defined with identical sentence skeletons and parallel Troupe/World variants, and grogs form a third variant: six state machines under three type names. The duplication of the World intervention/anchor machinery is the main cost; the type distinction itself is deliberate. | Keep the type names, merge the shared machinery (DUP-04), and publish one creature-type matrix (has effort/capabilities/Strain/Drive/intervention/anchor/slot vs support place). | CORE/CREAT DUP-CREAT-10 + Lead CD-17 |
| DUP-23 | Info | Hold vs holding | manual.md:2395 | Hold, Hold position | Three near-identical nouns pair with three different systems: Hold position/Hold income (a Situation clock), holding (a token producer), Hold marker (a state marker). The glossary separates Hold and Holding, but prose uses 'Hold markers' beside 'holding slots' and card names such as Hold the Result Together. | Add a term-index note and always qualify: 'Hold position', 'Hold income', 'holding (establishment)'. Consider renaming the income clock to 'Due' family wording. | Lead/CREAT term ledger |
| DUP-24 | Info | Glossary / Manual 2 term table | manual2.md:68 | Term \| What it means at the table | Manual 2's 'Read the table' term table duplicates fifteen glossary definitions (Situation, queue, zone, arrivals, permanent, attach, token, crew/creature, power, specialist, Steered marker, holding/Hire, Enhance, covenant, Plan, reserve/resolved pile) with teaching wording; spot checks found no substantive contradictions, but it is a fourth copy after chapters, glossary and Quick Reference. | Mark it as a teaching summary and cross-reference the glossary; keep it out of errata scope by declaring the glossary normative. | PROC DUP-PROC-12 |
**Duplication assessment.** The confirmed accidental duplicates are concentrated in three places:

1. **The action catalogue.** Reconnoitre (Day/Night), Rest/Regroup, Contain/containment, and the intervention price formulas are all the same functions re-expressed per phase or per source type. The engine is coherent; the catalogue is not.
2. **The vocabulary of state.** Source, Bound, Recover, Hold/holding, recorded/pending are homonyms and synonyms for state that the engine tracks unambiguously. A canonical lexicon (§9.2) resolves them without any rules change.
3. **The summary layers.** Glossary, Quick Reference, Manual 2's term table and the table diagrams are independently worded copies; the Quick Reference's dropped legality conditions are the one Major duplication defect, and the glossary's nine missing action verbs are the most visible symptom of drift.

The duplication is **not** random: it clusters exactly where a later feature was added to an earlier vocabulary (Ethereal added a new sense to "source"; hold clocks reused the noun "holding"; preparation reused "bound"; recovery reused "recover"). That is the signature of incremental design under vocabulary churn — and the reason it is fixable by naming.

---
## 8. Manual-pair analysis — Manual 1 vs Manual 2

### 8.1 What the pair is

Manual 2 is not a second edition; it is **Manual 1's rulebook plus a teaching layer**:

- **Byte-identical** (md5 verified): Components/Setup block, all of Part One, all of Part Three, all back matter — 31 of Manual 2's 41 chapter units are the same text with an offset (one further unit, Example 3, is identical too).
- **Expanded**: Examples 1 (+56 lines), 2 (+16), 4 (+33); Example 3 identical.
- **Unique**: title/pitch, "Wernford and the six from Greybank", "How a cycle feels", "Find your way through the book", "Read the table before you deal" (15-term table), a full table diagram, and "A first cycle, step by step" (155 lines).

### 8.2 Consistency verdict

The delta audit found **no substantive rule contradiction** between Manual 2's unique text and the shared rules. The first-cycle walkthrough reconciles end-to-end (Supplies 8→6→8→7→5 Troupe and 8→6→4→6→5→4 World; hands 6→5→4; responses 3→0; three beats; seal bonus; Aftermath steps 1–8; Dawn-2 drift/refill/arrival/recovery). The expanded examples add detail that is consistent with the chapters and resolve two shared-text ambiguities (break-then-clause-answer capability; own-creature Disperse). Two Manual 2 clarifications are worth promoting into the shared chapters because the rules text is weaker than the teaching text:

1. The Night-window summary ("Reconnoitre and Regroup permit only an eligible Reply; Withdraw permits neither", `manual2.md:51`) is exactly the fix for GAP-02.
2. The refill/position-I arrival demonstration (`manual2.md:320`) resolves GAP-CORE-04 (a question the rules leave to ch.11).

### 8.3 Duplication risk is editorial, not mechanical

There are now **four textual layers that can disagree**: chapter text (normative), glossary, Quick Reference, and Manual 2's teaching summaries. Today they mostly agree — the only onboarding contradiction is "skim chapters 11–13" vs "read chapters 11–13 before playing" (DUP-20). The risk is that a future rules edit must be mirrored in all four layers; the Quick Reference already carries a Major drift (DUP-17) and the glossary is missing nine action verbs (GAP-06). Recommendation: declare chapters normative, treat the other three as generated indexes, and add a build check that fails when a glossary term or Quick Reference action line does not trace to a heading or chapter (see §9.3, WP-02).

## 9. Remediation plan

The plan is executable as an editing backlog: twelve work packages, each with covered findings, fix type, size and acceptance condition. No rules redesign is proposed; every fix is a clarification, a rename, or a deletion of vestigial text.

### 9.1 Work packages

| WP | Fix theme | Findings covered | Fix type | Size | Acceptance condition |
|---|---|---|---|---|---|
| WP-01 | Canonical lexicon and find/replace | DUP-05, -06, -07, -08, -09, -10, -23; GAP-10, -11 | Rename / delete deprecated terms | M | A grep for deprecated terms (§9.2) outside the "formerly" clause returns zero hits; all card text uses canonical terms |
| WP-02 | Regenerate the reference apparatus | GAP-06, GAP-12; DUP-17, -20, -24 | Generate glossary/QR/Manual 2 summary from canonical chapters | M | Every named action has a glossary entry or an explicit "see chapter" pointer; no legality rule appears only in the Quick Reference; Manual 2 term table is marked "teaching summary" |
| WP-03 | Lifecycle and scoring-order rulings | GAP-01, -03, -09; EDGE-09, -10, -13, -14, -15 | Add ordering clauses and one explicit ruling per row | S | Worked Example 2 annotated with the ruling; new acceptance tests T1, T11, T13 pass |
| WP-04 | Night/attempt step model | GAP-02, -08; EDGE-02, -03, -04, -05, -08 | Add window table, step 2b, event-resolution rule, effect-cancellation list, anchor-as-route sentence | M | A reader can derive every window from one table; tests T2–T5 pass |
| WP-05 | Entry and concealment | GAP-04 | Define "publicly identified entry"; one entry matrix; fix setup wording | S | Each entry method states face-up/down and public/private identity in one place |
| WP-06 | Plan and recovery state | GAP-07, -11; EDGE-11, -12 | Face-down invariant, "reclaim" rename, rebound wording, one-shot removal, recovery legality | S | Cards affected by the face-down rule list no contradictions; test T9 |
| WP-07 | Creature and power economy | GAP-13, -21; EDGE-16, -17, -18, -19; DUP-04, -11, -15, -16, -22 | Intervention price table, removal matrix, Unique/reserve definitions, Ethereal ruling, delete vestigial rules | M | Price table covers all six source types; removal matrix covers all five procedures; test T7 |
| WP-08 | Holding and grog model | GAP-14, -19, -20, -22; DUP-10, -21 | Holding-attribute table, reachability fix for 2 holdings, source-link rules, profile naming | S | All 28 holdings reachable; all 13 World holdings have an arrival/reward/card route; one profile term used everywhere |
| WP-09 | Card-data and naming hygiene | GAP-15, -16, -17, -18, -24; DUP-18 | Schema fixes, count the 5 token copies, normalise card templates, card/holding naming convention | M | 165-card count statement covers token copies; keyword fields conform to one schema; no template duplicates a rule from a chapter |
| WP-10 | Optional module decision | GAP-05 | Ship the module, or mark module-only clauses and fix both links | S–L | No dangling link; no base card mode depends on absent material |
| WP-11 | Diagrams and Manual 2 reconciliation | GAP-23; DUP-19, -20 | One canonical table diagram; align teaching diagram; reconcile reading paths | S | Both manuals' diagrams match the zone model; one beginner reading order stated once |
| WP-12 | Regression test suite | All Major findings | Convert examples + new scenarios into acceptance tests (§9.4) | M | The tests are runnable by a human at a table or as a written checklist; every Major finding has a test |

Sizes: S < half a day, M half a day to two days for one editor, L requires the missing module or a design decision.

### 9.2 Canonical lexicon (rename table)

| Deprecated / drifting term | Canonical term | Notes |
|---|---|---|
| pending points, scored, gained, paid, collected | **recorded points** (then **awarded**) | Three states only: Recorded → Awarded → Score. Reserve "gain" for effects with no cap |
| live profile, live grog profile | **current grog profile** | Base (printed) and creation (recorded at Hire) are the other two |
| source holding | **origin holding** | Keeps "source" for clause contributors and the Ethereal piece |
| Ethereal source | **Ethereal piece** (or "Ethereal card/token") | Same noun no longer does triple duty |
| Recover a Plan | **Reclaim a Plan** | Reserves Recovery for the Dawn procedure |
| trait, printed word, label, tag | **keyword** (tag table remains the enumeration) | Card data already uses `keyword:` |
| tag (as a count noun for the whole layer) | **keyword** | "Tag" may remain as the table's historical name with a definition pointer |
| Bound (Plan state) | **prepared at a Situation** / **displaced** when unbound | Bound remains the lifetime tag for grogs/holdings/attachments |
| Containment (Aftermath) | **Aftermath containment (discharge responses)** | Day action is **Contain (-2 Strain)** |
| muster point, reward holding, source holding, temporary/permanent holding | **holding** + attributes | Use adjectives only: temporary/permanent; reward-created; origin; muster-point role |
| Hold (income clock) | **Hold position / Hold income** | Always qualify; "holding" is the establishment |
| external slot, external contributor, external-source place | **external source** | One name for the slot |
| one-shot | **resolving Plan** / **instantaneous Supply effect** | Delete the term |
| liquidation | (delete; no referent) | Remove from `manual.md:149` |
| owner / controller | **controller** (if no transfer exists) | Define or remove |
| copy limits | (delete; decks are fixed lists) | Or state a deck-construction rule |
| action (bare) | **Day action** or **Night action** as appropriate | Never use "action" unqualified |
| attempt, fail, clear | Add glossary entries | ch.5 uses them throughout |

### 9.3 Mechanical edits (highest-value examples)

1. `manual.md:204` — append "and remains live after step 3" to the Held row (GAP-01).
2. `manual.md:481–485` — replace the generic non-Challenge procedure with a three-row window table; add "declare → (Reply) → pay effort → resolve" for Reconnoitre/Regroup (GAP-02).
3. `manual.md:817` — delete "apply its printed World-conclusion effect" or define the field; merge with the reward sentence (GAP-03).
4. `manual.md:768` — define "publicly identified entry" per route; make Hire/arrival/Deploy point to it (GAP-04).
5. `manual.md:732` — replace "obstruction" with "pending or applied intervention effects on unresolved attempts" and list which effect types a break cancels (GAP-13, EDGE-02).
6. `manual.md:738` — add "Drives and breaks resolve during an anchor attempt as at any step; a target broken at the check fails cleanly and the move already made is not undone" (EDGE-03).
7. `manual.md:495` — add "including an attempt ended early on the final beat by Prevent or Negate" (EDGE-01).
8. `manual.md:535` — add "for Work an anchor, read the anchor's printed requirements as the declared route" (GAP-08).
9. `manual.md:1630` — change "face up" to "face down; its identity stays known" (GAP-07).
10. `manual.md:855` — add the "except a Secured target's holdings, which are destroyed" carve-out (GAP-09).
11. `manual.md:2423–2425` — insert the nine missing action entries and Refill/Action/Zone capacity/resolved pile/discard pile/hand (GAP-06).
12. `manual.md:2481` — regenerate the Quick Reference World-action line from ch.3, including Seal/Demobilise/Contain legality (DUP-17).
13. `manual.md:296` — replace "track I-II-III-IV" with "track I to its printed final position (III–V)" (GAP-23).
14. `manual.md:174` — replace "No later Situation grants new ones" with "No later Situation grants opening placements" (GAP-22).

### 9.4 Regression / acceptance test plan

The strongest tool already exists: Manual 2's first-cycle walkthrough is a near-complete executable trace. Turn it into a written test suite and add the cases the analysis found. Each test states initial state → action → expected result.

| Test | Scenario | Expected |
|---|---|---|
| T1 | A Situation is Secured while at its Hold position | No Hold income this Aftermath (GAP-01 ruling) |
| T2 | Final beat: Prevent/Negate ends the attempt with 0 beats left | Overrun does NOT fire (or does — whichever is ruled; the test freezes the ruling) (EDGE-01) |
| T3 | Power suppresses a source at step 4, then breaks at step 5 | Suppression cancelled for the attempt's check (EDGE-02) |
| T4 | Anchor attempt commits the capability that satisfies the anchor; target's Drive fires | Break resolves; Situation moves; check on broken target fails (EDGE-03) |
| T5 | Step-1b Intel reveal fires a reveal-Drive that breaks the power | Break resolves immediately; new panel read before intervention (EDGE-04) |
| T6 | World Hires a grog face down | Ruling: legal or not; test freezes the entry rule (GAP-04) |
| T7 | Unique power in reserve; arrival names it | Summon from reserve (EDGE-17) |
| T8 | Troupe declines; World has 3 responses at Aftermath step 1 | Containment available (EDGE-06) |
| T9 | Recovery due; player has unbound Plans; no live Situation exists | Ruling: Plans stay unbound (EDGE-11) |
| T10 | Rebound Plan at new Situation; Troupe tries to invoke it | Legal as prepared; not "prepared at" for reward cards (EDGE-12) |
| T11 | Cap leaves a Hold unpaid | Marker unused; later conclusion pays full (EDGE-09/10) |
| T12 | Transfer Preparations moves a Plan | Plan face down, identity known (GAP-07) |
| T13 | Due target overrun/withdrawn | World-concluded award + uncapped overrun point both apply (EDGE-13) |
| T14 | Two same-Dawn arrivals name one Unique power | Ruling fixed; last-slot or once-per-step (EDGE-19) |
| T15 | Ethereal grog's intervention reduced to 0 Supplies | Still consumed (EDGE-18) |

## 10. Verification, confidence and limitations

### 10.1 Verification performed

| Layer | Check | Result |
|---|---|---|
| Corpus | md5 block comparison Manual 1 vs 2 | 4 identical blocks; offsets confirmed |
| Corpus | heading/line/word extraction, 132 + 141 headings | structure map reproducible |
| Links | 47 internal anchors | 0 broken; 2 external dangling |
| Analyst work | CORE 102 quote checks; CREAT 208 citations; PROC 176 quote checks + 125-entry glossary audit; REF 52 count checks + 30-Situation parser (120 panels, 720 routes, 1363 clauses) | all pass |
| Merge | Lead de-duplicated 115 raw rows → 68 | source mapping retained per row |
| Merge | **68/68 primary quotations re-verified by script at cited line** | 0 failures |
| Counts | independent Lead re-check of 165 cards, 40/40 decks, 19/11 tiers, Hold = final−1, escalation budgets, all 30 situations | matches analyst audit, variance 0 |
| Consistency | Aftermath step numbering across ch.10 / ch.3 / QR / glossary / both examples | consistent (step 7 award+end check; step 8 close) |
| Manual 2 delta | expanded examples + first-cycle walkthrough vs shared rules | no substantive contradiction |

### 10.2 Confidence

- **High confidence** in the structural and count findings (mechanically verified), the duplication clusters with two quoted implementations, and the Major lifecycle/ordering gaps (each has a concrete worked-example case).
- **Medium confidence** in severity weighting of the Minor rows: severity is judged by expected play impact, not measured in playtests; a group may find a Minor edge more common than estimated.
- **Medium confidence** in the "intended design vs accident" classification of deliberate asymmetries: the report gives evidence and a verdict per row, and the user can override any verdict without affecting the underlying quotes.
- **Low confidence, flagged as questions not defects:** whether some asymmetries (e.g., Contain's two rates; Fragile redundant with overrun) are deliberate calibration or residue; the content of the absent optional module.

### 10.3 Limitations

1. **Textual only.** No playtesting was performed; the analysis models the specification, not observed play.
2. **The corpus is the two files in this folder.** The optional Advanced Situations module and the illustrated manual referenced by Manual 1 are absent, so their content could not be audited; findings about them concern references and blast radius only.
3. **Physical components** (art, die-cuts, actual marker counts) are out of scope; counts are textual.
4. **Manual 2's shared blocks** are analysed once against Manual 1; a finding in the shared text applies to both manuals even where the report cites `manual.md`.
5. **No rules changes were made** to either manual; all remediation is proposed, not applied.

---

## Appendix A — count and dataset audit (summary)

Full arithmetic is in `.team/counts-audit.tsv` (52 checks, all pass, variance 0). Summary:

| Check group | Checks | Result |
|---|---|---|
| Total cards 165 = 6 + 40 + 40 + 1 + 30 + 48; reference cards 48 = 16 + 28 + 4 | C01–C02 | pass |
| Holdings 28 = 13 World + 15 Troupe; Situation 30 = 18 base + 12 faction | C03–C04 | pass |
| Troupe deck 40 = 10 tool copies + 30 Plan copies (29 rules names); World deck 40 = 8 power + 4 permanent + 28 Plan copies (31 rules names) | C05–C13 | pass |
| Situation dataset: 120 panel rows; 720 route entries; 1,363 clauses; one hard route per stage constant; struck routes only from tight threshold; Hold = final−1 (28) or Hold:none (2); minor final IV/tight III; major tight II | C14–C22 | pass |
| Escalations: 59 arrivals; minors ≤2 and never a power; majors ≤3 and ≤1 power; grog faction/muster row match 100% | C23–C26 | pass |
| Rewards: 13, side-matched; every named holding exists | C27 | pass |
| Reachability: 15/15 Troupe holdings; 11/13 World holdings (2 orphaned → GAP-14) | C28–C29 | 2 defects |
| Deck-table vs profile reconciliation: 60/60 cost/type; 71/71 profile field blocks complete; every window is a defined class | C30–C33 | pass |

**Independent Lead checks:** 19 minor + 11 major Situations; all 19 minors final IV; major finals 9×IV, 1×III, 1×V; Hold = final−1 in all 30; escalation budgets hold for all 30; 47/47 anchors resolve; two dangling external references.

## Appendix B — chapter coverage index

Every chapter unit has findings, and every finding is indexed to a chapter (generated from `register.csv`). The full table is in `.team/chapter-findings.md`; summary of the distribution:

- **Densest chapters:** ch.3 The cycle (10 findings), ch.10 Aftermath (8), ch.7 Powers and ch.11 Factions and holdings (7 each), ch.5 Challenges (4), ch.4 Night (3), ch.9 Intel (3), Glossary (3).
- **Front matter:** Components (GAP-05, GAP-18), Cards/hands (GAP-10, GAP-11, GAP-17, DUP-20), Setup (GAP-22), Manual 2 term table (DUP-24).
- **Reference layers:** World Plans (GAP-07, EDGE-05, EDGE-20, DUP-18), Holdings (GAP-14, GAP-15), ch.12 Tags (EDGE-18, DUP-05), ch.13 Fine points (GAP-16).
- **Chapters without a primary-location finding:** ch.8 Specialists — its issues are logged under ch.7 (intervention machinery), ch.11 (removal) and ch.12 (anchor wording); ch.1 and ch.2 carry only two findings each, both cross-referenced to ch.10.
- The complete chapter-by-chapter decomposition with purpose, systems and interfaces is `chapter-map.md` §1 (Manual 1) and §2 (Manual 2 deltas), plus §3 (system→chapter traceability).

## Appendix C — provenance of the merged register

| Source | Raw rows | File | Used in merged IDs |
|---|---|---|---|
| Lead structural checks | 20 candidates | `.team/lead-checks.md` | GAP-11, -23, -24; DUP-07, -15, -19, -21, -23; cross-checks |
| CORE (Setup, ch.1–5, examples, M2 walkthrough) | 27 | `.team/findings-core.md` | GAP-01, -02, -08, -11, -22; EDGE-01, -04, -06, -07, -08; DUP-01, -02, -03, -04, -06, -09, -14, -15, -16, -22 |
| CREAT (ch.6–9, 11–13) | 28 | `.team/findings-creatures.md` | GAP-04, -12, -13, -19, -20, -21; EDGE-02, -03, -17, -18, -19; DUP-05, -10, -12, -13, -21, -22, -23 |
| PROC (ch.10, back matter, M2 front matter) | 32 | `.team/findings-procedures.md` | GAP-03, -06, -09, -10; EDGE-06, -09, -10, -11, -12, -13, -14, -15; DUP-02, -03, -08, -09, -17, -20, -24 |
| REF (Part Three, data audit) | 28 | `.team/findings-reference.md` | GAP-05, -07, -14, -15, -16, -17, -18; EDGE-05, -16, -20; DUP-05, -11, -12, -13, -14, -18 |
| Merged register | **68** | `.team/register.csv` | 24 GAP + 20 EDGE + 24 DUP |

De-duplication note: the biggest overlaps were the Hold/score-order cluster (CORE + PROC + Lead → GAP-01), the intervention cluster (CORE + CREAT + REF + PROC → DUP-04), the removal cluster (REF + CREAT → DUP-11), and the module blast radius (CREAT + PROC + REF → GAP-05). Raw files are retained for traceability.

## Appendix D — deliverables and reproduction

| File | What it is |
|---|---|
| `systems-analysis.md` | This report: architecture, registers, duplication analysis, remediation plan |
| `chapter-map.md` | Chapter-by-chapter decomposition of both manuals (41 + 41 units; Manual 2 delta) |
| `.team/register.csv` | Machine-readable register: 68 rows × 9 fields |
| `.team/counts-audit.tsv` | 52 count/dataset checks with arithmetic and verdicts |
| `.team/findings-core.md`, `-creatures.md`, `-procedures.md`, `-reference.md` | Raw domain analyses (115 rows, subsystem inventories, term ledgers, coverage notes) |
| `.team/terms-core.md`, `-creatures.md`, `-procedures.md`, `-reference.md` | 169-term ledgers (homonyms/synonyms flagged) |
| `.team/chapter-rows-*.md` | Per-chapter rows (purpose, systems, state, interfaces, open questions) |
| `.team/lead-checks.md` | Lead's independent structural/count checks and candidate findings |
| `.team/build_register.py`, `.team/verify_register.py` | Build and quotation-verification scripts |

Reproduction: `python3 .team/build_register.py` rebuilds `register.csv` and the three register tables; `python3 .team/verify_register.py` re-checks every evidence quote at its cited line. Both are deterministic over the two manuals.
