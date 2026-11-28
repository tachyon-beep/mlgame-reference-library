# Investigation & fix queue — after the revision verification

> **Final (RC1.0):** every queue item is closed (67 fixed, 1 superseded, 0 open) — see `RC1.0-CHANGELOG.md`.
>
> **Update (pass 2 applied):** the unambiguous fixes from this queue have been applied to both manuals — see `FIX-PASS-2.md`. Remaining items are the decisions in §5 of that file: hidden entry (NEW-01/GAP-04), unique copy (EDGE-16), optional module (GAP-05), Transfer Preparations (GAP-07), the lexicon batch, the eleven EDGE rulings, EDGE-05 step 2b, GAP-14 holding placement, and the design-intent confirmations.

**Status snapshot:** 68 findings = **9 fixed · 14 partial · 43 open · 1 superseded · 1 regressed**, plus **10 new issues** created by the revision (1 Major, 5 Minor, 4 Info).
**Source of truth:** `FIX-VERIFICATION.md`, `.team/recheck/status-merged.csv`, `.team/register.csv`, `systems-analysis.md`.
**Editing rule:** the two manuals share Part One/Part Three/back matter, so every shared-text edit is made once and mirrored:
- Manual 2 Part One = Manual 1 + 176 lines (one line currently differs — NEW-02)
- Manual 2 Part Three = Manual 1 + 282; Manual 2 back matter = Manual 1 + 282
- Manual 2 front matter/tutorial/examples are unique; M1 Example 4 currently lags M2 (NEW-04)

The queue is grouped by **what is needed to proceed**, not by finding type: decisions first (they block edits), then mechanical cleanup, then the remaining registers.

---

## Bucket A — decisions needed (blocking)

| # | Question | Why it blocks | Options (recommended first) |
|---|---|---|---|
| A1 | **Hidden-entry policy** (GAP-04 + NEW-01) | The new rule says a public source naming a profile forces face up, but four passages still allow face-down escalation/Hire. Can't fix without knowing intent. | **A. Face up when the entry source is public and names the profile; face down only for opening placement, Recruit and hand Deploy** — then delete Hire from the hideable list and update the four passages. B. Keep escalation arrivals hideable as an explicit exception. C. Remove hidden entry for escalation/Hire entirely, keep Hidden only for opening/Recruit/Deploy. |
| A2 | **Steer + repeat-arrival redesign** (NEW-02, EDGE-19, EDGE-16) | The revision made Steer repeatable per Day and arrivals repeat on each re-advance. Confirm intent, then clean stale text and decide the repeated-summon interaction. | **A. Keep both changes; clean M1:54/:868; rule: a Unique power may be summoned once per arrival step (later claims don't move it).** B. Keep repeatable Steer, but restore first-time-only arrivals. C. Last-arrival-wins for a contested summon. |
| A3 | **Grog profile model** (NEW-05, GAP-19, DUP-10/21) | Named profiles + “active holding grants its profile to every matching grog its controller controls” is a real design change. Confirm, then fix four Plan cards, the section heading and the Holdings intro. | **A. Keep the named-profile model; fix card/heading/intro wording to “current grog profile”.** B. Keep model but limit the benefit to grogs Hired from that holding (reintroduce link by stealth). C. Revert to source-linked profiles. |
| A4 | **Unique token copy vs deck card** (EDGE-16, regressed) | A token copy in play blocks the matching card in hand; repeat arrivals now recreate copies. Needs one interchange rule. | **A. Card and token copy are the same power: playing the card is legal, and it replaces/consumes the copy (or the copy is simply a marker of the card).** B. Keep copies independent; remove the “cannot deploy while another copy is in play” clause. C. Keep current, add Demobilise workaround text only. |
| A5 | **Optional module** (GAP-05) | Two dangling references; *Practical Deputy* has a dead mode; Magus/Arcane/Engineering glossary entries depend on absent material. | **A. Mark module content module-only, remove module definitions from the base glossary, fix `manual-2.html`; base game self-contained.** B. Ship the Advanced Situations module and keep references. C. Cut all module clauses from base cards and glossary. |
| A6 | **Transfer Preparations (face-up prepared Plan)** (GAP-07) | Card mandates a state the rules forbid; two other cards' legality depends on it. | **A. Change card to “bind it face down; its identity stays known”.** B. Define a face-up prepared state (larger rules change: Intel, reveal channels, concealment). |
| A7 | **Hold marking order** (NEW-06, EDGE-09) | Glossary now says “if paid, mark”; ch.10 marks on record then unsets. | **A. Move marking to step 5 (paid → mark); reword step 4 to “record provisionally”.** B. Keep step-4 marking and reword glossary to match (keeps the mark-then-unmark oddity). |
| A8 | **Glossary scope** (GAP-06) | Nine action verbs + supporting terms absent; Confirm we should generate entries and whether Reconnoitre becomes one shared definition. | **A. Add all missing entries; define Reconnoitre once (Day/Night variants in one entry); mark glossary as index, chapters normative.** B. Only add the missing action verbs. C. Leave glossary as-is. |
| A9 | **Terminology/lexicon batch** (14 DUP rows) | Renames touch rules + card text broadly. | **A. Approve the canonical lexicon in `systems-analysis.md` §9.2** (Reclaim a Plan, keyword, origin holding, Ethereal piece, current grog profile, recorded points, etc.). B. Approve only mechanical-safe renames (Recover/Recovery, Boundary terms) and defer others. |
| A10 | **Manual parity + examples** (NEW-04, DUP-19/20/24) | Two manuals now differ (one Part One line + M1 Example 4 lag); M2 remains a fourth spec layer. | **A. Sync M1 Example 4 from M2, enforce Part One identity, keep M2 teaching layer but mark it derivative.** B. Make M2 the sole authority and derive M1 examples. C. Accept divergence, add a manual-differences note. |
| A11 | **Repo / housekeeping** | Revised manuals are uncommitted; CRLF makes the diff unreviewable; old analysis docs target the baseline. | **A. Normalise CRLF→LF, commit the revision + verification report, keep `old/` as a tagged baseline, re-baseline analysis docs after edits settle.** B. Commit as-is (CRLF) now. C. Leave uncommitted until the next pass is done. |

---

## Bucket B — revision-created defects to fix now (10)

| ID | What | Primary locations | Fix | Effort |
|---|---|---|---|---|
| NEW-01 | Hidden-entry contradiction | `manual.md:777, :995–996, :1040, :2428` (+M2 mirrors) | Depends on A1; four-to-five edits | S |
| NEW-02 | Stale Steer text + one-line M1/M2 drift | `manual.md:54`, `:868`; `manual2.md:1044` | Delete lifetime clause; align departure line with M2 | S |
| NEW-03 | Ch.13 stale break summary | `manual.md:1096` (+M2) | Replace with modifier/restriction/suppression wording | S |
| NEW-04 | M1 Example 4 lags M2 | `manual.md:1281/1283/1305` vs `manual2.md:1545/1547/1586` | Mirror the three M2 additions | S |
| NEW-05 | “Live grog profile” left in cards/heading; “base grog profile” intro | `manual.md:1504/1510/1516/1521`; `:935`; `:1770` (+M2) | Depends on A3; replace with canonical term | S |
| NEW-06 | Glossary Hold vs step 4/5 | `manual.md:2430` vs `:836`, `:843` (+M2) | Depends on A7 | S |
| NEW-07 | Quick Reference residuals (“if Held”, 4-step setup, broken state) | `manual.md:2533`, `:2503–2507`, `:2509` (+M2) | Reword/link | S |
| NEW-08 | Appendix intro scope | `manual.md:2310` (+M2) | Extend intro sentence | S |
| NEW-09 | Undefined “power order”, now twice | `manual.md:730`, `:2314` (+M2) | Depends on ruling E12 | S |
| NEW-10 | CRLF line endings | both manuals | Normalise to LF + `.gitattributes` | S |

---

## Bucket C — the four open Major findings

| ID | Finding | Fix | Effort |
|---|---|---|---|
| GAP-05 | Dangling external refs + absent module | Depends on A5 | S–L |
| GAP-06 | Glossary coverage holes | Depends on A8; generate entries | M |
| GAP-07 | *Transfer Preparations* face-up state | Depends on A6 | S |
| GAP-08 | Anchor attempts written as route-only | One sentence in ch.5: “for Work an anchor, read the anchor's printed requirements as the declared route” | S |

---

## Bucket D — partial findings: exact residual to close each (14)

| ID | Residual | Depends on |
|---|---|---|
| GAP-04 (Major) | Four passages still contradict the public-source rule | A1 + NEW-01 |
| GAP-13 | “Obstruction” noun retained; ch.13 old wording | NEW-03 |
| GAP-18 | Token-only powers still filed under Holdings | Data edit (G) |
| EDGE-05 | No normalised forced-choice step 2b; three cards word it differently | Ruling E4 |
| EDGE-09 | Mark-on-record vs mark-if-paid | A7 + NEW-06 |
| DUP-03 | Contain rates still split across ch.7/glossary | Lexicon + one cross-reference |
| DUP-07 | “Source” still = contributor / Ethereal source / public entry source | Lexicon (A9) |
| DUP-10 | Four holding role nouns remain (temporary/permanent; reward; muster point) | Lexicon + holding table |
| DUP-12 | Five reveal channels still dispersed; “face down” shared with Plans | Cross-reference table |
| DUP-13 | Disable vocabulary (suppress/restrict/Barred/Stun) not normalised | Lexicon |
| DUP-14 | No Attempt/Fail/Clear glossary entries; “end/fail” overload | A8 |
| DUP-17 | QR now legal-but still lossy (setup 4 vs 7; broken state) | NEW-07 |
| DUP-19 | M1 diagram stale; M2 updated | A10 / one diagram edit |
| DUP-21 | Tool-passive + crew-definition repeats unchanged | Mechanical repeats (E/G) |

---

## Bucket E — one-line rulings needed (12)

Each is a one-sentence rules fix; recommended answer shown.

| ID | Ruling needed | Recommended answer |
|---|---|---|
| EDGE-06 | Decline → Aftermath responses → containment | Decline skips only the Night; the World still receives responses and may spend them at step 1 |
| EDGE-07 | No-op actions | Legal if printed conditions are met; Reconnoitre additionally needs one available mode |
| EDGE-08 | Stun vs assistant role | Stunned member keeps their place; another party member may take an unassigned role |
| EDGE-11 | Recovery destinations | Must be a live Situation; if none, Plans stay unbound |
| EDGE-12 | Rebound Plan invocation | Counts as prepared at the new Situation; only prep-reward cards ignore it |
| EDGE-13 | Due target overrun/withdrawn | It is World-concluded (capped award) and the overrun/withdraw point stays uncapped; both apply |
| EDGE-14 | Reward then sacrifice | The permanent holding follows the departure to reserve |
| EDGE-15 | Introduce→arrival→sacrifice pump | Allowed but state it explicitly (or add “arrivals from a sacrificed Situation follow departure rules”) |
| EDGE-17 | Reserve for Unique/summon | “In play” includes the reserve for Unique/summon checks |
| EDGE-19 | Repeated summons in one arrival step | Once per arrival step; later claims leave the power where it is (after A2) |
| EDGE-20 | Vacuous supply gate | Reword to a meaningful pre-payment check |
| GAP-21 | Undefined power order | Define by power-token arrival/creation order, or delete the tiebreak in both places |

Also one-line Minor gaps with no decision: GAP-09 (Secure holding exception), GAP-10 (delete “liquidation”), GAP-11 (delete “one-shot”), GAP-12 (“person” definition), GAP-14 (add two holdings to escalation/rewards), GAP-15 (keyword schema), GAP-16 (owner/controller), GAP-17 (delete “copy limits” or define), GAP-19 (replace-holding wording), GAP-22 (setup “opening placements”), GAP-23 (M1 diagram track), GAP-24 (card/holding naming).

---

## Bucket F — terminology batch (14 duplication rows)

DUP-01 Reconnoitre (merge), DUP-02 Rest/Regroup (cross-ref box), DUP-04 intervention pricing (one table), DUP-05 tag/keyword/trait (rename), DUP-06 Bound (rename one sense), DUP-08 Recover/Recovery (rename), DUP-09 scoring ledger verbs (canonical states), DUP-11 removal family (matrix), DUP-15 repeated invariants (consolidate), DUP-16 Fragile/overrun (merge), DUP-20 Manual 2 layer (mark derivative), DUP-22 creature parallelism (type matrix), DUP-23 Hold/holding (term index), DUP-24 M2 term table (mark summary).
Requires A9 approval; mostly find/replace + one table; effort M.

---

## Bucket G — card/data batch (7)

GAP-14 (two orphan holdings), GAP-15 (keyword schema), GAP-16 (owner/controller), GAP-17 (copy limits), GAP-18 (token-only filing), GAP-23 (M1 diagram), GAP-24 (card/holding naming), plus DUP-18 (card templates) and EDGE-16 (once A4 decided). Effort M.

---

## Proposed execution order

1. **A1/A2/A3/A6/A7** decisions, then **Bucket B** (10 edits + mirrors) and **GAP-08** — closes all new issues, GAP-04, EDGE-09, DUP-17, GAP-08.
2. **GAP-05/06/07 + Bucket E rulings** — closes the remaining Majors and 11 edge cases.
3. **Bucket A9 lexicon → Bucket F terminology; Bucket G data; M1 Example 4 + diagram parity** — closes ~20 more.
4. **A11:** normalise CRLF, commit revision + verification + queue, re-baseline `systems-analysis.md`/`chapter-map.md`.
5. Add the acceptance tests (T1–T15) as a written checklist.

Expected end state: ~50–55 of 68 fixed or closed as documented deliberate asymmetries; 0 Major open; every remaining row either fixed, superseded, or explicitly accepted with a written rationale.
