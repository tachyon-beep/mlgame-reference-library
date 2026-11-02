# Revision verification — do the new versions fix the findings?

**Check performed:** 3 November 2026 · baseline `old/manual.md` + `old/manual2.md` (identical to git `HEAD`, md5-verified) · revised `manual.md` (2,550 lines) + `manual2.md` (2,832 lines)
**Method:** every one of the 68 findings was re-checked against the new text by the four domain analysts (63 assigned findings) and the Lead (5 cross-cutting findings). Each row carries the new `file:line` and a verbatim quote; the Lead merged and mechanically re-verified all 68 rows against the cited line. Full matrix: `.team/recheck/status-merged.csv`; raw reports: `.team/recheck/{core,creatures,procedures,reference}.md`.
**Deliverable:** this report; the full row-level matrix is Appendix A.

> **Pass-2 update (3 Nov 2026):** the unambiguous fixes were applied after this report. 19 further findings are now fixed (9 of the 10 revision-created issues are closed; NEW-01 remains open), the manuals were normalised to LF and brought back into Part One/Part Three/back-matter identity. Current status: **27 fixed · 10 partial · 29 open · 1 superseded · 1 regressed**. See `FIX-PASS-2.md` for the applied-change log and the remaining decisions. The matrix in Appendix A below is the pre-pass-2 snapshot.

---

## 1. Verdict at a glance

**The revision is a substantial, correct fix pass — but it is a partial one.** It fixes the hardest lifecycle and sequencing defects (Hold vs departures, the Night window model, last-beat endings, event ordering inside actions, break-vs-applied-effects, anchor self-break, the phantom conclusion effect). It does **not** address the vocabulary layer (tag/keyword/source/bound/recover), most Minor gaps, or the reference-apparatus gaps. It also **introduces a new Major contradiction** in hidden entry, left by the attempted GAP-04 fix.

| Status | All 68 | Major (13) |
|---|---|---|
| **Fixed** | **9** (13%) | **7** |
| **Partially fixed** | **14** (21%) | **2** |
| **Not fixed** | **43** (63%) | **4** |
| **Superseded** (system removed) | 1 | 0 |
| **Regressed** (revision made it worse) | 1 | 0 |
| **New issues introduced** | **10** (1 Major, 5 Minor, 4 Info) | — |

Other checks: the card/dataset audit still **passes completely** (165 cards, 40/40 decks, 30 Situations, 19 minors/11 majors, 120 panels, 1,363 clauses, all rewards/escalations resolving, 0 data regressions); Part Three and the back matter are identical between both manuals; Part One differs by **exactly one line** (a stale reference to the deleted Steered marker — see NEW-02); the new appendix section is internally consistent with the revised chapters.

**Bottom line:** the rules are measurably better than the analysed baseline, and the most expensive ambiguities are gone. A second, much smaller pass — the twelve-step next pass in §8 plus the terminology batch — would take the register from 9 fixed to roughly 50 fixed and close all four remaining Major findings.

---

## 2. What the revision fixed (9 findings)

These are safe to treat as closed; the evidence is quoted in Appendix A.

| Theme | Findings fixed | What the new text establishes |
|---|---|---|
| **Hold vs Aftermath order** | GAP-01 (Major), EDGE-10 | Ch.1 now defines Hold income only for a Situation “still live after Aftermath step 3”; glossary, Setup reading note, Quick Reference and both examples agree. A Secure/Salvage at the Hold position no longer disputes a World point. The old one-shot ambiguity is replaced by “offered each step 4 while live at/past Hold and unpaid”. |
| **Night action windows** | GAP-02 (Major) | The false generic procedure (“any other action that is not a Challenge” gets an intervention + Reply) is replaced by a three-row window table: Challenge/anchor = intervention + Reply; Reconnoitre/Regroup = Reply only; Withdraw = neither; plus an explicit declare → Reply → pay effort → resolve order. |
| **Last-beat endings** | EDGE-01 (Major) | “If Prevent or Negate ends the sixth beat's attempt, the endeavour overruns normally”; mirrored in glossary Prevent/Negate, Quick Reference END and Example 4. |
| **Compulsory-event sequencing** | EDGE-04 (Major) | New appendix **“Compulsory events within actions”** defines immediate Drive/break resolution, with event-specific rules for Reconnoitre, Troupe reveals, Plan invocation and allocation; cross-referenced from ch.3, ch.4, ch.7 and ch.5 step 1b. |
| **Break vs applied effects** | EDGE-02 (Major) | Break now removes “ongoing intervention modifiers, restrictions and suppression … even if they took effect at step 4”, and a suppressed frozen contribution can count again at the final check. Appendix, glossary and a worked example agree. |
| **Anchor attempt vs own Drive** | EDGE-03 (Major) | Ch.7 spells out the full sequence when the target's Drive breaks it mid-attempt: ordinary break/retreat resolves, the paid attempt continues with the same anchor and leader, no second break or retreat; ch.5 step 7, appendix, glossary, tag row and Example 4 agree. |
| **Phantom conclusion effect** | GAP-03 (Major) | “Apply its printed World-conclusion effect” is deleted from step 3, the cap rule, the Hold note, glossary entries and examples; step 2 now captures “outcomes, awards and printed holding rewards”. |
| **Ethereal at 0 Supplies** | EDGE-18 | Example 4 states that a Hob whose Supply payment is reduced to 0 “pays no Supply, but still spends its response and is consumed”. (Residual: the Ethereal tag text in ch.12 remains silent on the 0-Supply case — the clarification exists only in Example 4.) |

### A. Fixed outright (9)

| ID | Sev | Old problem | New location | New evidence (verbatim, shortened) |
|---|---|---|---|---|
| GAP-01 | Major | Ch.1 defines a Held Situation without requiring it to remain live, but ch.10 resolves departures (step 3)… | manual.md:203; manual.md:2430; manual.md:2533; manual2.md:379 | `still live after Aftermath step 3, at or past its printed Hold position` |
| GAP-02 | Major | Ch.4's generic non-Challenge procedure promises an intervention window and a Reply for every action that is… | manual.md:487 | `declare the target, mode and person; the Troupe may invoke one eligible Reply` |
| GAP-03 | Major | Step 3 (and ch.1, the cap rule and Glossary) instruct players to apply a printed World-conclusion effect, but… | manual.md:830 (old 817) | “record its World award as Situation income (**minus 1 if its Hold was paid**, minimum 0), then it departs” |
| EDGE-01 | Major | Beat 6 of 6; the World invokes a Prevent or a surviving Negate and the attempt ends early. There is no… | manual.md:505; manual.md:2442; manual.md:2454; manual.md:2531; manual2.md:681 | `If Prevent or Negate ends the sixth beat's attempt, the endeavour overruns normally` |
| EDGE-02 | Major | A power applies a suppression at step 4, then its Drive fires and breaks it at step 5, before the attempt's… | manual.md:739, :2340, :2443, Example manual.md:1293 | :739 "remove its ongoing intervention modifiers, restrictions and suppression from any attempt whose outcome has not yet resolved, even if… |
| EDGE-03 | Major | Work an anchor on a power at Strain 2 whose Drive is 'first committed X contribution'; the Troupe commits the… | manual.md:745–747, :604, appendix :2321, Glossary :2375, tag :1047, Example :129 | :747 "Check the target power's unbroken state when declaring the attempt. Its Drive can still fire during the attempt." |
| EDGE-04 | Major | Reveals, Drives and breaks can fire outside the listed resolution points: a step-1b Intel reveal fires a… | manual.md:2314; manual.md:563; manual.md:728; manual.md:396; manual2.md:2596 | `resolve every applicable compulsory Drive and resulting break before continuing to the next instruction` |
| EDGE-10 | Minor | Cap leaves a Hold unpaid while the Situation stays at or past its Hold position. Ch.1 says the Situation 'is… | manual.md:203 (old 204); cf. :2430, :185 | “still live after Aftermath step 3, at or past its printed Hold position, and Hold unpaid” |
| EDGE-18 | Minor | An Ethereal World grog's Supply payment is reduced to 0 by Standing Arrangements. The World pays 1 response… | Example manual.md:1279; M2 Example manual2.md:1543 | :1279 "the Hob pays no Supply, but still spends its response and is consumed." |

---

## 3. What is only partially fixed (14 findings)

The main issue is closed, but a residual reference, a one-manual drift or a remaining sub-case keeps the row open. Three groups matter most:

1. **Hidden entry (GAP-04, Major) — the fix contradicts itself.** Ch.9 now has a clean public/private split and a “public source that names the profile identifies it” rule, but four unchanged passages still grant face-down entry to escalation arrivals and Hire (listed in §6 NEW-01). Until those are reconciled, GAP-04 is not closed and the new rule is contradicted by its own chapter.
2. **Reference/apparatus residuals (DUP-17, Major; DUP-03, DUP-14, DUP-24):** the Quick Reference now carries Seal/Demobilise/Contain legality and the Night windows (the Major defect), but remains a lossy third copy (4-step setup vs 7; “keep seals/Strain” omits broken state). Contain/containment still have two rates; Attempt/Fail/Clear still have no glossary entries; M2's term table remains a fourth copy.
3. **Hold accounting (EDGE-09):** the Glossary now says “If paid, mark it used”, but ch.10 step 4 still marks on record and step 5 unsets unpaid markers — a *new* glossary-vs-procedure contradiction (NEW-06) that must be fixed to close EDGE-09.

### B. Partially fixed (14)

| ID | Sev | New location | Residual gap |
|---|---|---|---|
| GAP-04 | Major | manual.md:777, :779–781, :783 | The undefined category "public creation choice" is replaced by an explicit public/private split: public = source/destination/type/payment/non-identity choices; private = opening/Recruit profiles and hand-deployed card;… |
| GAP-13 | Minor | manual.md:739, manual.md:2443 | The term is now defined operationally and tied to the three intervention effect types (same wording in :739 and :2340), so the "undefined term / no referent" gap is closed. **Residual:** the special noun is retained… |
| GAP-18 | Minor | manual.md:113 / manual2.md:134; residual manual.md:1807-1833 under manual.md:176 | Component accounting is clarified: the five copies need no extra reference pieces and the model is now explicitly nine profiles (verified: 4 token-only + 5 copies = 9 distinct escalation power names; 165/48 counts… |
| EDGE-05 | Minor | manual.md:567 (also manual.md:2318) | The sequencing hole is largely closed: step 2 and the appendix state that invocation Drives/breaks resolve **before any following choice or step**, and the appendix Plan-invocation bullet says `before the next printed… |
| EDGE-09 | Minor | manual.md:2430 vs :836, :843 | Rewritten Glossary now states the intended paid-then-mark semantics, but step 4 still marks on **record** and step 5 still unmakes payment; mark-then-unmark procedure survives. New conflict between glossary and step 4… |
| DUP-03 | Minor | manual.md:434 vs :752; fixed-adjacent :2514 | New QR now states the Day rate: “Contain (1; power with Strain, including reserve, −2)” (`:2514`). But ch.7 still lists both forms with no rates (`:752`), Glossary Containment (`:2399`) still merges them, and no rename… |
| DUP-07 | Minor | manual.md:781 | Source-holding sense removed, but "public source" adds an entry-origin sense; contributor source and Ethereal source remain. |
| DUP-10 | Minor | manual.md:916, :925–926, :941, :949, :1010 | One of the five roles is gone: the **source-instance** role (and Glossary "Source holding") was removed by the named-profile redesign (:921 "Record no source"), leaving four roles (temporary/permanent lifecycle, reward… |
| DUP-12 | Info | manual.md:779–781, :2420, :791–794, :400, :448, :563 | The identity/entry layer is substantially improved: public vs private parts of entry are enumerated, Glossary Face down now distinguishes unknown identity from public metadata, and the appendix adds a "Troupe reveal"… |
| DUP-13 | Info | manual.md:739, :2340, :2443; unchanged tag rows :1042, :1051 | The revision now names modifier/restriction/suppression explicitly in break, appendix and glossary, which reduces the contribution-vs-source confusion for the break case (and EDGE-02). **Residual:** card wording still… |
| DUP-14 | Info | manual.md:505; Glossary manual.md:2370–2510 | The new paragraph supplies part of the requested ending hierarchy (attempt vs endeavour) and the QR keeps `Fail`/`Attempt close` usage (M1:2529). Residual: the Glossary still has **no entries for Attempt, Fail or… |
| DUP-17 | Major | manual.md:2514, :2518 | The four cited drifts are fixed: Seal legality, Demobilise Strain-0, Contain −2, and the Night line now gives the full Challenge/anchor / Reconnoitre-Regroup / Withdraw distinctions (`:2518`). Residual: QR is still a… |
| DUP-19 | Info | manual.md:288 | M2 diagram updated (highest-reached removed); M1 diagram unchanged and still stale on track range; two diagrams remain. |
| DUP-21 | Info | manual.md:443 | Tool-passive and crew-definition duplication unchanged; current/live-profile repetition partly changed by the profile redesign. |

---

## 4. What remains open (43 findings)

**Four Major findings are untouched:**

| ID | Open Major finding | Why it still matters | Minimum fix |
|---|---|---|---|
| GAP-05 | Dangling external references + absent optional module | One base-game specialist's alternate mode is unreachable, two glossary entries define module-only terms, two links 404 | Ship the module, or mark module clauses module-only and fix both links |
| GAP-06 | Glossary coverage holes | Still no entries for Reconnoitre, Rest, Distil, Disperse, Deploy, Introduce, Relocate, Demobilise, Recover, Refill, Action or zone capacity; revision removed 3 entries and added 1 (125→123) | Regenerate the glossary from the action list in ch.3/ch.4 |
| GAP-07 | Transfer Preparations creates a face-up prepared Plan | Rules say prepared Plans are always face down; Intel reveal and *Names Written Before Nightfall* depend on it | Change the card to “bind it face down; identity stays known” |
| GAP-08 | Anchor attempts still written as “route” | Contribution/clause-answer Reply eligibility for anchors remains by analogy | One sentence: “for Work an anchor, read the anchor requirements as the declared route” |

The rest of the open register is Minor/Info and falls into five batches (full list in §4 table D below):

- **Vocabulary/duplication batch (14):** DUP-01, DUP-02, DUP-04, DUP-05, DUP-06, DUP-08, DUP-09, DUP-11, DUP-15, DUP-16, DUP-20, DUP-22, DUP-23, DUP-24. The revision did not execute WP-01's canonical lexicon, so Recover/Recovery, Rest/Regroup, Tag/Keyword/Trait, Source, Bound, one-shot and the five-verb scoring ledger all survive.
- **Lifecycle/ruling batch (18):** GAP-09, GAP-10, GAP-11, GAP-12, GAP-19, GAP-21, GAP-22; EDGE-06 (decline → containment), EDGE-07 (no-op actions), EDGE-08 (Stun vs assistant), EDGE-11 (recovery destinations), EDGE-12 (rebound Plan), EDGE-13 (due-target accounting), EDGE-14 (reward then sacrifice), EDGE-15 (Introduce arrival pump), EDGE-17 (reserve counts as “in play”), EDGE-19 (double summon), EDGE-20 (supply gate).
- **Card-data/apparatus batch (7):** GAP-14 (two orphan holdings), GAP-15 (keyword schema), GAP-16 (owner/controller), GAP-17 (copy limits), GAP-23 (M1 diagram), GAP-24 (card/holding naming), DUP-18 (card templates).

### D. Not fixed (43)

| Register | IDs |
|---|---|
| GAP | GAP-05, GAP-06, GAP-07, GAP-08, GAP-09, GAP-10, GAP-11, GAP-12, GAP-14, GAP-15, GAP-16, GAP-17, GAP-19, GAP-21, GAP-22, GAP-23, GAP-24 |
| EDGE | EDGE-06, EDGE-07, EDGE-08, EDGE-11, EDGE-12, EDGE-13, EDGE-14, EDGE-15, EDGE-17, EDGE-19, EDGE-20 |
| DUP | DUP-01, DUP-02, DUP-04, DUP-05, DUP-06, DUP-08, DUP-09, DUP-11, DUP-15, DUP-16, DUP-18, DUP-20, DUP-22, DUP-23, DUP-24 |

---

## 5. Superseded and regressed (2 findings)

### C. Superseded / regressed

| ID | Sev | Status | New location | Explanation |
|---|---|---|---|---|
| GAP-20 | Minor | SUPERSEDED | manual.md:941, :921; Glossary (Source holding entry deleted; it was old glossary :2440) | Source-holding/link/creation-profile system removed: no "source holding", "source link", "linked"/"unlinked" or "creation profile" string remains in either manual (grep = 0). Replacement is complete and specified: an active holding's… |
| EDGE-16 | Minor | REGRESSED | manual.md:1000; manual.md:1004 | Core collision unchanged: no rule makes the deck card and its token copy interchangeable, so the matching card in hand is still unplayable while the copy is in play (release only by Demobilise, `manual.md:435`). The revision's… |

**GAP-20 is a clean removal, not a fix:** the source-holding/link/creation-profile system was deleted wholesale and replaced by the named-profile model; no stale strings remain in either manual (grep 0/0). **EDGE-16 is the one regression:** the unchanged Unique collision (a token copy in play blocks the matching card in hand) is now amplified by the new repeat-arrival rule — after the copy is Demobilised, re-advancing into the escalation position can create a fresh copy and re-block the card.

---

## 6. New issues introduced by the revision (10)

| ID | Sev | Issue | Evidence (new text) | Fix |
|---|---|---|---|---|
| **NEW-01** | **Major** | **Hidden-entry contradiction.** The new rule says a public source that names a profile forces the creature face up, but four unchanged passages still grant face-down entry to escalation arrivals and Hire: the general route list still includes “recruitment and Hire”; arrival entries still say “face up or face down under Hidden”; the Hidden tag and Glossary say “Any World creature may enter face down” without the exception. | `manual.md:781` “A public source that names the profile identifies it”; vs `:777` “including opening placement, deployment, recruitment and Hire”; `:995–996` “face up or face down under Hidden”; `:1040` Hidden tag; `:2428` glossary Hidden | Update all four passages (remove Hire from the hideable list or qualify it; make named arrivals face up; add the exception to tag/glossary). This simultaneously closes GAP-04. |
| NEW-02 | Minor | **Steer redesign left stale M1 text and a manual drift.** M1:54 still says a Situation can be Steered only once in its life; M1:868 still sends a “Steered marker” away. M2 is clean on the departure line — this is the only Part One difference between the manuals. | `manual.md:54` “each Situation can be Steered only once in its life”; `manual.md:868` “Its seals and Steered marker go with it.”; `manual2.md:1044` “Its seals go with it.” | Delete the lifetime clause at M1:54; replace M1:868 with M2's wording; add a Part One identity check. |
| NEW-03 | Minor | **Ch.13 stale break summary.** “Different things stay different” still says a break removes only “obstruction or requirement modifiers”, omitting the new restrictions/suppression and applied-at-step-4 rule. | `manual.md:1096` | Add “ongoing modifiers, restrictions and suppression (including effects already applied at step 4)”. |
| NEW-04 | Minor | **M1 Example 4 lags M2 Example 4.** M2's expanded example adds the last-beat overrun, post-Reconnoitre Drive order and contingency overrun; M1's version was not updated, so the manuals teach different versions of the new rules. | `manual.md:1281/1283/1305` vs `manual2.md:1545/1547/1586` | Mirror the three additions into M1 Example 4. |
| NEW-05 | Minor | **Profile vocabulary churn.** The rewrite deletes “live profile/creation profile/source holding” but four Troupe Plan cards still say “live grog profile” (no longer defined), the section heading still says “Live grog profiles”, and the Holdings intro still says “base grog profile” beside the new printed/current/applicable terms. | `manual.md:1504/1510/1516/1521`; heading `:935`; intro `:1770` | Replace with “current grog profile”; retitle the section; align the Holdings intro. |
| NEW-06 | Minor | **Glossary Hold contradicts the step order.** Glossary now says “If paid, mark it used”; step 4 still marks on record and step 5 unsets an unpaid marker. This is a new contradiction inside the Hold fix and keeps EDGE-09 partial. | `manual.md:2430` vs `:836`, `:843` | Move marker-setting into step 5 (paid → mark) or say “record provisionally” in step 4. |
| NEW-07 | Info | **Quick Reference residuals.** It still says “printed minus 1 if Held” — “Held” is no longer a defined state; setup remains 4 steps vs 7 (Gatehouse placement still absent); the Dawn line omits “broken state”. | `manual.md:2533`, `:2503–2507` vs `:161–183`, `:2509` vs `:389` | Reword “if its Hold was paid”; link the remaining gaps to chapters. |
| NEW-08 | Info | **Appendix intro scope not updated.** The H1 intro still describes only panel changes and pieces leaving, not the new compulsory-event ordering section. | `manual.md:2310` vs `:2312` | Extend the intro sentence. |
| NEW-09 | Info | **Undefined “power order” now formalised twice.** The new appendix repeats the ch.7 tiebreak in normative-sounding language, but no power order is defined (and one power per zone). | `manual.md:730`, `:2314` | Define the order or delete the tiebreak in both places. |
| NEW-10 | Info | **CRLF line endings.** Both new manuals are CRLF while the baseline is LF, so `git diff` shows a whole-file change and the only way to review the revision is with normalisation. | `file manual.md`/`manual2.md` | Normalise to LF before committing; add `.gitattributes`. |

**Carry-over check on the earlier hints:** the earlier hint that Hold markers were removed was wrong — Hold markers are live (`manual.md:117/177/836`); only Steered and highest-reached markers were deleted. The earlier hint that M2 has a broken internal anchor was also wrong under the correct slug convention (all 70 M2 internal links resolve; only the two pre-existing external links dangle).

---

## 7. Design changes beyond the findings — and their side-effects

The revision is not only a fix pass; it also redesigns several systems. These changes are coherent and mostly well executed, but each carries an integration cost that the new issues above record.

| Design change | What changed | Effect on the register | Side-effects to watch |
|---|---|---|---|
| **Steer redesigned** | Lifetime “once per Situation” limit and the Steered marker removed; Steer is once per Day, repeatable on later Days, creates no arrival; a Situation that re-advances repeats its arrival. | No register row covered the lifetime limit itself; the fix leaves stale M1 text. | NEW-02 (stale M1:54/868 + the only Part One manual drift); examples and QR were updated; Checkpoint: “Steer back, arrive again” is now the intended strategy, not a loophole. |
| **Arrivals repeat** | Escalation arrivals fire **each time** a Situation advances into a position, not only the first time; highest-reached marker removed. | EDGE-19 unchanged; EDGE-16 made worse (a Demobilised power token can be recreated and re-block a deck card); 59 “arrivals” are now 59 repeatable printed entries, not a fixed count. | The repeat-arrival loop needs a design review (balance and reference notes); EDGE-16 needs the card/copy interchange rule. |
| **Grog profiles renamed and de-linked** | `source holding` / `source link` / `creation profile` / `live profile` removed; a grog name is one printed profile; active holdings grant their current profile; Willing Hand is the only recorded creation choice. | GAP-20 superseded cleanly; DUP-07/DUP-10/DUP-21 partly improved. | NEW-05 (cards still say “live grog profile”; heading/intro terminology mismatch); EDGE-16 unrelated. Examples 4 and the Holdings table were rewritten coherently. |
| **Break / anchor / event-order cluster** | Break cancels applied modifiers/restrictions/suppression; anchor attempts survive a Drive-break; a new appendix defines event resolution inside actions. | EDGE-01, EDGE-02, EDGE-03, EDGE-04 fixed — the revision's biggest success. | NEW-03 (ch.13 stale summary) is the only integration miss. |
| **Hidden-entry announcement** | Public/private split of entry information; public source naming a profile forces face up. | GAP-04 improved to PARTIAL only. | **NEW-01 (Major)** — the new rule contradicts four unchanged passages; fix those four and GAP-04 closes. |
| **Hold semantics** | Hold income requires the Situation to remain live after step 3; unpaid Hold can be offered again while live. | GAP-01 and EDGE-10 fixed. | NEW-06 — glossary says “if paid, mark”, step 4 still marks on record. |
| **Reference layer** | Glossary 125→123 (removals match removed systems; “Grog profile” added); Quick Reference rewritten with legality and chapter links; Manual 2 front matter synced. | DUP-17 partial; GAP-06 open (glossary still misses the action verbs). | NEW-07 (QR residuals), NEW-08 (appendix intro), DUP-24 (M2 fourth copy), GAP-06. |
| **Components/token model** | “Nine named power-token profiles”; five copies use existing card definitions and need no extra reference cards. | GAP-18 PARTIAL (accounting clarified; token-only profiles still under Holdings). | No count regression: 165/48 totals unchanged and reconcile. |
| **Lucky Stranger wording** | Scoring and holdings now use “any Lucky Stranger” consistently. | Not a register row; consistency improvement. | None. |

**Corpus effects:** Part Three changed only in 2 lines (Holdings intro, Lucky Stranger row); Part One changed in 117/146 semantic lines; back matter is identical between the manuals; Part One differs by one line (NEW-02). Counts all still pass. The new manuals are CRLF, which hides the reviewable diff (NEW-10).

---

## 8. Remediation status and the next pass

### 8.1 Status of the original twelve work packages

| WP | Original theme | Status after revision |
|---|---|---|
| WP-01 | Canonical lexicon and find/replace | **Not started** — 0 of the rename targets executed; only the profile/Steer systems forced incidental changes |
| WP-02 | Regenerate reference apparatus | **Partial** — Quick Reference got the Major fix; glossary coverage holes remain; M2 remains a fourth copy |
| WP-03 | Lifecycle and scoring-order rulings | **Partial** — Hold cluster fixed; EDGE-09 partial; EDGE-10 fixed; EDGE-13/14/15 untouched |
| WP-04 | Night/attempt step model | **Substantially done** — GAP-02, EDGE-01, EDGE-04 fixed; EDGE-05 partial; GAP-08 open |
| WP-05 | Entry and concealment | **Partial, with a new contradiction** — GAP-04 partial + NEW-01 |
| WP-06 | Plan and recovery state | **Not started** — GAP-07, GAP-11, EDGE-11, EDGE-12 open |
| WP-07 | Creature and power economy | **Partial** — EDGE-02/03 fixed; intervention price table, removal matrix, Unique/reserve, Ethereal tag text open |
| WP-08 | Holding and grog model | **Partial** — GAP-20 superseded; GAP-19/21 and DUP-10 remain |
| WP-09 | Card data and naming hygiene | **Mostly open** — GAP-15/16/17/18 (partial), GAP-24, DUP-18 |
| WP-10 | Optional module decision | **Not started** — GAP-05 |
| WP-11 | Diagrams and Manual 2 reconciliation | **Partial** — M2 diagram updated; M1 diagram stale; M1 Example 4 lags M2 |
| WP-12 | Regression test suite | **Still absent** — examples demonstrate several fixes, but there is no written test set |

### 8.2 The next pass, in order of return on effort

Each edit is small and closes named rows. Together they take the register from 9 fixed to roughly 50, and close all four remaining Major findings.

1. **Hidden-entry cleanup** (NEW-01; closes GAP-04): edit `manual.md:777` (drop/qualify “recruitment and Hire”), `:995–996` (named arrivals enter face up), the Hidden tag `:1040`, the Glossary Hidden `:2428`; add the Hire sentence in ch.11.
2. **Steer stale text** (NEW-02): delete the lifetime clause at `:54`; make `:868` match `manual2.md:1044`; add a Part One identity check.
3. **Ch.13 break summary** (NEW-03): update `:1096` to the new modifier/restriction/suppression wording.
4. **Hold marking order** (NEW-06; closes EDGE-09): move “mark the Hold used” into step 5 or say “record provisionally” in step 4; align the Glossary.
5. **Quick Reference residual** (NEW-07; closes DUP-17): “if its Hold was paid”; add broken state to the Dawn line; link the 4-step setup to the chapter.
6. **M1 Example 4 sync** (NEW-04): mirror the three M2 additions.
7. **Profile vocabulary** (NEW-05): four card lines, the section heading and the Holdings intro.
8. **The four open Majors** (GAP-05, GAP-06, GAP-07, GAP-08): module decision + links; glossary action verbs; Transfer Preparations face-down; anchor-as-route sentence.
9. **One-line rulings batch (Minor):** GAP-09, GAP-10, GAP-11, GAP-12, GAP-19, GAP-21, GAP-22, GAP-24; EDGE-06, EDGE-07, EDGE-08, EDGE-11, EDGE-12, EDGE-13, EDGE-14, EDGE-15, EDGE-17, EDGE-19, EDGE-20.
10. **Data batch:** GAP-14 (two orphan holdings), GAP-15 (keyword schema), GAP-16 (owner/controller), GAP-17 (copy limits), GAP-18 (token-only filing), GAP-23 (M1 diagram), EDGE-16 (card/copy interchange rule), DUP-18 (card templates).
11. **Lexicon batch (WP-01):** DUP-01, DUP-02, DUP-04, DUP-05, DUP-06, DUP-08, DUP-09, DUP-11, DUP-15, DUP-16, DUP-20, DUP-22, DUP-23, DUP-24.
12. **Publish the acceptance tests** from the original plan (T1–T15) with the corrections from this revision; they already exist as worked examples for the fixed rows.

---

## 9. Verification, confidence and limitations

**Verification performed for this report**

| Layer | Check | Result |
|---|---|---|
| Status evidence | Every one of the 68 status rows: quote substring-checked at the cited new line by the Lead's merge script | **68/68 pass** |
| Domain checks | CORE 60/60 quote strings; CREAT 100 quotes; PROC all quoted rows; REF full Part Three re-audit | all pass |
| Count/dataset audit | 165 = 6+40+40+1+30+16+28+4; decks 40/40; 30 Situations (19/11, 120 panels, 1,363 clauses); 16 specialists; 28 holdings (13/15); 4 permanents; 4 token-only powers; 13 rewards; escalation budgets | **PASS, variance 0** |
| Structural | 8-step Aftermath numbering across ch.10/ch.1/QR/glossary/examples; M1/M2 block identity; link resolution | consistent; Part One one-line drift; internal links resolve |
| Corpus | old baselines md5-identical to git HEAD; new files 2,550/2,832 lines | confirmed |

**Confidence:** high on the mechanical claims (quotes, counts, block identity) and on the FIXED/NOT FIXED classification; medium on the exact severity of the residual PARTIAL rows and on whether the revision's redesigns (repeat arrivals, named profiles) are intended balance changes or incidental; low only where a ruling is genuinely a design decision (EDGE-13/14/15, EDGE-19, GAP-21).

**Limitations:** no playtesting; the optional module is still absent; severity is judged by reading; line numbers refer to the new CRLF files; this report does not re-open findings that the revision intentionally superseded, except where a replacement rule is incomplete.

---

## 10. Repository state and housekeeping

- `manual.md` and `manual2.md` are **modified but uncommitted**; `old/` is untracked (it duplicates git `HEAD`, kept as the baseline). No commit was made during this check.
- The new files are **CRLF**; normalise to LF before committing so the revision diff is reviewable (NEW-10). A suggested commit message: `Rules revision: Night windows, Hold ordering, break/anchor sequencing; Steer and grog-profile redesign; analysis verification`.
- The original analysis documents (`systems-analysis.md`, `chapter-map.md`) describe the **baseline** edition; a banner now points to this verification report. Re-baselining them (new chapter line numbers, register closed-status) is only worth doing once the next pass in §8.2 settles the text.
- Offer: the four analysis artefacts plus this report can be committed together once you have made the §8.2 edits; the CRLF normalisation should be part of that same commit.

---

## Appendix A — full status matrix (68 findings)

### E. Full 68-row matrix

| ID | Sev | Status | New location(s) | Residual / next action |
|---|---|---|---|---|
| GAP-01 | Major | FIXED | manual.md:203; manual.md:2430; manual.md:2533; manual2.md:379 | Ch.1's Held row is rewritten to require the Situation to be **live after step-3 departures**, which resolves the capture-order divergence: a target… |
| GAP-02 | Major | FIXED | manual.md:487 | The false generic "any other action that is not a Challenge" procedure is replaced by an explicit **three-row window table** (Challenge/anchor =… |
| GAP-03 | Major | FIXED | manual.md:830 (old 817) | Clause deleted everywhere: step 3, cap (`:208`), cap detail (`:842`), Hold note (`:861`), Glossary Cap/Conclude (`:2387/:2398`), Ex2 note (`:1239`),… |
| GAP-04 | Major | PARTIAL | manual.md:777, :779–781, :783 | The undefined category "public creation choice" is replaced by an explicit public/private split: public =… |
| GAP-05 | Major | NOT FIXED | manual.md:44, manual.md:120 / manual2.md:141 | Both links unchanged; `additional-material/` still absent from the workspace. Module still load-bearing: Practical Deputy's branch `manual.md:1707`… |
| GAP-06 | Major | NOT FIXED | manual.md:2458–2459 (glossary) | Nine action verbs still have **no entry**: Reconnoitre (only mentioned inside Intervention/Reply text), Rest, Distil, Disperse, Deploy, Introduce,… |
| GAP-07 | Major | NOT FIXED | manual.md:1654 / manual2.md:1936 | Card text untouched; rules still state prepared Plans are face down (`manual.md:284` "Prepared Plans are also face down, but they are not… |
| GAP-08 | Major | NOT FIXED | manual.md:526 (also manual.md:541, manual.md:581) | Reply eligibility is still written around "the declared route"; no sentence says to read an anchor's requirements as its route for… |
| GAP-09 | Minor | NOT FIXED | manual.md:828 vs :868; cf. :927 | Same contradiction at shifted lines: step-3 Secured bullet destroys every World holding; the general departure list (cross-referenced by `:832`… |
| GAP-10 | Minor | NOT FIXED | manual.md:148 (old 149) | Unchanged; “liquidation” is still the only occurrence in either manual and names no procedure. |
| GAP-11 | Minor | NOT FIXED | manual.md:147 (also manual.md:408, manual.md:741, manual.md:2340, manu | "One-shot" remains undefined and still carries two senses: a currently-resolving Plan (M1:147, M1:408 `without counting resolving one-shots`) and an… |
| GAP-12 | Minor | NOT FIXED | manual.md:697; Glossary manual.md:2373–2495 (no Person entry) | Text unchanged; no glossary entry added. Grogs are creatures (:886) and the rules still never say which creatures count as persons for Fatigue, Push,… |
| GAP-13 | Minor | PARTIAL | manual.md:739, manual.md:2443 | The term is now defined operationally and tied to the three intervention effect types (same wording in :739 and :2340), so the "undefined term / no… |
| GAP-14 | Minor | NOT FIXED | manual.md:1805 / manual2.md:2087 | Reachability closure re-run on new text: Troupe 15/15 reachable; World 11/13. *The Counting House* (`manual.md:1782`) and *The Commission's Hall*… |
| GAP-15 | Minor | NOT FIXED | manual.md:1828 / manual2.md:2110; manual.md:1837 / manual2.md:2119 | Revision changed no keyword/tag text: *The Thing Beneath the Weir* still carries plural "keywords" with two tags, one a domain no rule names; the… |
| GAP-16 | Minor | NOT FIXED | manual.md:1092 / manual2.md:1268; cards manual.md:1470, 1504, 1510, 15 | No definitions added (Glossary has no Owner/Controller entry), no control-transfer effect added; card phrases "regardless of its controller" and… |
| GAP-17 | Minor | NOT FIXED | manual.md:151 / manual2.md:172 | Still no copy-limit or deck-construction rule anywhere in the revised rules; deck composition remains fixed by the two tables (hand 7 and three… |
| GAP-18 | Minor | PARTIAL | manual.md:113 / manual2.md:134; residual manual.md:1807-1833 under man | Component accounting is clarified: the five copies need no extra reference pieces and the model is now explicitly nine profiles (verified: 4… |
| GAP-19 | Minor | NOT FIXED | manual.md:949 | Phrase retained unchanged in the rewritten price/profile section; still no replace procedure. For the Troupe the only case remains… |
| GAP-20 | Minor | SUPERSEDED | manual.md:941, :921; Glossary (Source holding entry deleted; it was ol | Source-holding/link/creation-profile system removed: no "source holding", "source link", "linked"/"unlinked" or "creation profile" string remains in… |
| GAP-21 | Minor | NOT FIXED | manual.md:730; new appendix manual.md:2314 | No power order is defined anywhere, and a zone still holds at most one World power (:264), so the intra-Situation tie remains unexecutable;… |
| GAP-22 | Minor | NOT FIXED | manual.md:173 | The Setup sentence is unchanged and still reads as if no later specialists exist, contradicting Recruit (any of the sixteen profiles) and escalation… |
| GAP-23 | Minor | NOT FIXED | manual.md:295 | M1 table diagram still caps the track at IV; ch.2 allows III-V and The Working at the Unfinished Tower prints final V. M2 diagram has no range. |
| GAP-24 | Minor | NOT FIXED | manual.md:955 | Card/holding shared rules names unchanged; no naming convention added. |
| EDGE-01 | Major | FIXED | manual.md:505; manual.md:2442; manual.md:2454; manual.md:2531; manual2 | New paragraph in "Stages and how the endeavour ends" states that ending an attempt does not end the endeavour and spells out that a Prevent/Negate… |
| EDGE-02 | Major | FIXED | manual.md:739, :2340, :2443, Example manual.md:1293 | New rule explicitly cancels modifiers/restrictions/suppression even when applied at step 4 and restores a suppressed frozen contribution at the final… |
| EDGE-03 | Major | FIXED | manual.md:745–747, :604, appendix :2321, Glossary :2375, tag :1047, Ex | New anchor paragraph gives the full sequence: ordinary break/retreat resolves immediately, paid attempt continues with same anchor/leader, final… |
| EDGE-04 | Major | FIXED | manual.md:2314; manual.md:563; manual.md:728; manual.md:396; manual2.m | New appendix **"Compulsory events within actions"** (M1:2312–2321) gives the general immediate-resolution rule and event-specific orders (Reconnoitre… |
| EDGE-05 | Minor | PARTIAL | manual.md:567 (also manual.md:2318) | The sequencing hole is largely closed: step 2 and the appendix state that invocation Drives/breaks resolve **before any following choice or step**,… |
| EDGE-06 | Minor | NOT FIXED | manual.md:455 (also manual.md:820, manual.md:818) | Unchanged: the World still receives three responses "even if the Troupe declined", Aftermath still resolves `even after a decline` (M1:818), and step… |
| EDGE-07 | Minor | NOT FIXED | manual.md:422 (also manual.md:424) | Reconnoitre legality is unchanged and no no-op policy was added: both modes can be unavailable (2 Intel, no face-down item) while Rest remains… |
| EDGE-08 | Minor | NOT FIXED | manual.md:687 | Stun text is unchanged; the ambiguity about whether another party member may take the unassigned assistant slot after a Stun persists. |
| EDGE-09 | Minor | PARTIAL | manual.md:2430 vs :836, :843 | Rewritten Glossary now states the intended paid-then-mark semantics, but step 4 still marks on **record** and step 5 still unmakes payment;… |
| EDGE-10 | Minor | FIXED | manual.md:203 (old 204); cf. :2430, :185 | The one-shot "first Aftermath at which…" condition is gone. Hold income is offered at each step 4 while the Situation remains live at/past Hold and… |
| EDGE-11 | Minor | NOT FIXED | manual.md:873 (old 860) | No change to recovery steps; still no stated requirement that the destination be live, no Plan-limit/capacity rule, no no-live-Situation fallback. |
| EDGE-12 | Minor | NOT FIXED | manual.md:876 (old 863) | Unchanged; “rebound” still absent from the Glossary (no entry added in this revision). Reply eligibility (“prepared at the active Situation”, `:525`)… |
| EDGE-13 | Minor | NOT FIXED | manual.md:831 (old 818); cf. :332, :2533 | No one-line ruling added. Ch.2 due rule (`:332`) and QR (`:2533`) unchanged; the new attempt/endeavour paragraph (`:505`) defines *when* an overrun… |
| EDGE-14 | Minor | NOT FIXED | manual.md:833 (old 820); cf. :845–849 | Step 6 text unchanged, including “Sacrifice does not undo captured outcomes, recorded points, Fatigue, carried-grog destruction or a Hold already… |
| EDGE-15 | Minor | NOT FIXED | manual.md:432 (old 431); cf. :991, :865 | Introduce unchanged; arrivals still resolve “outside Dawn, when a Situation enters play, immediately” (`:991`); sacrifice still “sends surviving… |
| EDGE-16 | Minor | REGRESSED | manual.md:1000; manual.md:1004 | Core collision unchanged: no rule makes the deck card and its token copy interchangeable, so the matching card in hand is still unplayable while the… |
| EDGE-17 | Minor | NOT FIXED | manual.md:1001, :1041, :113 | No definition of "in play"/reserve for summoning added. Same tension: the operative clause requires "already in play", Unique counts the reserve, and… |
| EDGE-18 | Minor | FIXED | Example manual.md:1279; M2 Example manual2.md:1543 | The exact Standing Arrangements/Cheap-to-0 case is now stated: paying 0 Supplies still consumes the Ethereal source. **Residual:** clarification… |
| EDGE-19 | Minor | NOT FIXED | manual.md:987, :990, :1001, :1004 | Still no rule whether a power may be summoned more than once in the same arrival step; RAW sequential resolution still lets the later arrival pull… |
| EDGE-20 | Info | NOT FIXED | manual.md:1660 / manual2.md:1942 | Card text untouched; Supplies still cap at 12 (`manual.md:131` "Both |
| DUP-01 | Minor | NOT FIXED | manual.md:422 (Day) vs manual.md:474 (Night) | Both Reconnoitres remain distinct entries with the same effect/cost and the same wording drift ("any of your creatures" vs "committed or home… |
| DUP-02 | Minor | NOT FIXED | manual.md:424 (Rest) vs manual.md:475 (Regroup) | Rest, Regroup and Dawn auto-raise (M1:390) are still three separate written procedures for effort recovery; no "Effort recovery" box or… |
| DUP-03 | Minor | PARTIAL | manual.md:434 vs :752; fixed-adjacent :2514 | New QR now states the Day rate: “Contain (1; power with Strain, including reserve, −2)” (`:2514`). But ch.7 still lists both forms with no rates… |
| DUP-04 | Minor | NOT FIXED | manual.md:511–518 | One intervention window still has six separately written source models (power safe/Overdrive M1:513, prepared Plan 514, hand Plan 515, specialist… |
| DUP-05 | Minor | NOT FIXED | manual.md:1031, :2436, :2486; "trait" :890, :1094; Situation ref :1837 | Tag/Keyword glossary entries unchanged and near-identical; "trait" still used for the same concept (:890 "Printed traits determine permissions";… |
| DUP-06 | Minor | NOT FIXED | manual.md:147; manual.md:1038; manual.md:2385 | "Bound" is still both a lifetime tag (Tag table M1:1038, Glossary M1:2385 `A piece whose lifetime is tied to its Situation`) and the Plan-preparation… |
| DUP-07 | Minor | PARTIAL | manual.md:781 | Source-holding sense removed, but "public source" adds an entry-origin sense; contributor source and Ethereal source remain. |
| DUP-08 | Minor | NOT FIXED | manual.md:409 (old 408); cf. :871–876, :2512 | No rename or cross-reference added; QR still says “prepare/recover Plan” (`:2512`); ch.10 Dawn procedure is still “Recovery”. |
| DUP-09 | Minor | NOT FIXED | manual.md:197 (also manual.md:177, manual.md:853) | The scoring ledger still uses recorded/awarded/pending/gain/collect without canonical states: "pending" still appears undefined (Setup M1:177… |
| DUP-10 | Minor | PARTIAL | manual.md:916, :925–926, :941, :949, :1010 | One of the five roles is gone: the **source-instance** role (and Glossary "Source holding") was removed by the named-profile redesign (:921 "Record… |
| DUP-11 | Info | NOT FIXED | manual.md:425 / manual2.md:601; manual.md:435 / manual2.md:611; manual | No removal matrix or cross-reference added. Revision only sharpened Quick Reference eligibility (`manual.md:2514` "Contain (1; power with Strain,… |
| DUP-12 | Info | PARTIAL | manual.md:779–781, :2420, :791–794, :400, :448, :563 | The identity/entry layer is substantially improved: public vs private parts of entry are enumerated, Glossary Face down now distinguishes unknown… |
| DUP-13 | Info | PARTIAL | manual.md:739, :2340, :2443; unchanged tag rows :1042, :1051 | The revision now names modifier/restriction/suppression explicitly in break, appendix and glossary, which reduces the contribution-vs-source… |
| DUP-14 | Info | PARTIAL | manual.md:505; Glossary manual.md:2370–2510 | The new paragraph supplies part of the requested ending hierarchy (attempt vs endeavour) and the QR keeps `Fail`/`Attempt close` usage (M1:2529).… |
| DUP-15 | Info | NOT FIXED | manual.md:718, manual.md:999, manual.md:1041, manual.md:2491; manual.m | Repeated invariants are unchanged or re-stated: Unique appears in ch.7, ch.11, ch.12's Tag table and the Glossary; "the World never moves a Situation… |
| DUP-16 | Info | NOT FIXED | manual.md:501; manual.md:979; manual.md:1039; manual.md:2424 | The overrun rule and the Fragile tag still state the same removal twice, with "destroyed" vs "leaves play" vocabulary. The revision actually adds an… |
| DUP-17 | Major | PARTIAL | manual.md:2514, :2518 | The four cited drifts are fixed: Seal legality, Demobilise Strain-0, Contain −2, and the Night line now gives the full Challenge/anchor /… |
| DUP-18 | Info | NOT FIXED | manual.md:1438 / manual2.md:1720; manual.md:1602 / manual2.md:1884; ma | Card text is unchanged apart from the one Holdings row, so all six template families remain: contribution-Plan matrix, three "add a capability" World… |
| DUP-19 | Info | PARTIAL | manual.md:288 | M2 diagram updated (highest-reached removed); M1 diagram unchanged and still stale on track range; two diagrams remain. |
| DUP-20 | Minor | NOT FIXED | manual.md:153 vs manual2.md:62 | Contradiction unchanged. Manual 2 remains a second full specification layer; this revision had to edit its teaching text in at least five sections… |
| DUP-21 | Info | PARTIAL | manual.md:443 | Tool-passive and crew-definition duplication unchanged; current/live-profile repetition partly changed by the profile redesign. |
| DUP-22 | Info | NOT FIXED | manual.md:712; manual.md:761; manual.md:718–722 | Power/specialist definitions remain parallel templates with six Troupe/World variants and the shared intervention/anchor machinery still duplicated… |
| DUP-23 | Info | NOT FIXED | manual.md:2430, :836, :117, :2431, :1448 | Hold rules were rewritten for GAP-01, but the noun collision is untouched: Glossary still heads "Hold, Hold position"; "Hold markers" remain live in… |
| DUP-24 | Info | NOT FIXED | manual2.md:70 | Term table still there (16 rows), still the fourth definitions layer; rows for Arrivals/Steer/Holding were edited to track the revision but no… |
