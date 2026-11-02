# Fix pass 2 — applied fixes and remaining decisions

**Date:** 3 November 2026 · **Baseline for comparison:** the revised rulebooks as delivered by the user (safe copies remain in `old/` for the *original* edition; the revised pre-fix lines are documented in `.team/recheck/changes-m1.md` / `changes-m2.md` and the status matrix in `.team/recheck/status-merged.csv`).
**Scope:** every finding classified as having an unambiguous fix. Design decisions and rulings were deliberately **not** applied; they are in §5 ("the rest").

---

## 1. What was applied

19 consolidated findings closed and 9 of the 10 revision-created defects fixed, across both manuals (shared text edited once and mirrored; Manual 1/Manual 2 parity verified afterwards).

| Area | Rows closed | What the text now says |
|---|---|---|
| Manual 1 stale Steer text + manual drift | NEW-02 | M1:54 lifetime limit removed; departure bullet no longer refers to a Steered marker; both manuals agree. |
| Ch.13 break summary | NEW-03 | Now removes “ongoing modifiers, restrictions and suppression … including effects already applied at step 4”. |
| M1 Example 4 sync | NEW-04 | Added the last-beat overrun warning, the post-Reconnoitre Drive ordering, and the contingency overrun sentence. |
| Profile vocabulary | NEW-05 | Section renamed **Grog profiles**; all links updated; four Plan cards use “current grog profile”; Holdings intro uses “printed grog profile”. |
| Hold marking order | NEW-06, EDGE-09 | Step 4 records provisionally; step 5 marks paid Holds; glossary/procedure now agree. |
| Quick Reference residuals | NEW-07, DUP-17 | “if its Hold was paid”; “keep seals/Strain/broken state”; seven-step Setup pointer added. |
| Appendix intro | NEW-08 | Now mentions compulsory-event ordering. |
| Undefined “power order” | NEW-09, GAP-21 | Tiebreak deleted in both ch.7 and the appendix. |
| Line endings | NEW-10 | Both manuals normalised to LF (they were CRLF). |
| Anchor attempts as routes | GAP-08 | One sentence: read the anchor's printed requirements as the declared route. |
| Secure vs departure holdings | GAP-09 | Departure rule now adds “After a Secure, every World holding in the zone is destroyed instead (step 3).” |
| Undefined terms | GAP-10 (liquidation), GAP-11 (one-shot), GAP-12 (person), GAP-16 (owner/controller), GAP-17 (copy limits) | “liquidation” and “copy limits” deleted; “one-shot” replaced by precise wording; **Person** added to the glossary; owner/controller defined in ch.13. |
| Keywords / Situation fields | GAP-15 | *The Thing Beneath the Weir* now prints “keyword: Potent 2”; the Situation reference says “its domain and detail”. |
| Token-only powers | GAP-18 | New **“### Token-only World powers”** subheading inside the Holdings chapter. |
| Holding replacement wording | GAP-19 | “Discarding a holding to make room for another loses its improvements.” |
| Setup placements | GAP-22 | “No later Situation grants opening placements.” |
| Table diagrams | GAP-23, DUP-19 (staleness) | Both diagrams now say “track I to its final position”. (Two diagrams still exist; DUP-19 remains PARTIAL for the duplication itself.) |
| Card/holding names | GAP-24 | Clarifying sentence distinguishes “the named card” (Plan) from “the named holding” (token). |
| Glossary coverage | GAP-06 | 17 entries added (nine action verbs plus Action, Deck, Discard pile, Hand, Person, Refill, Resolved pile, Zone capacity); glossary 123 → 140 terms, alphabetically ordered, no duplicates. |
| GAP-13 obstruction | closed with NEW-03 | Ch.13 no longer carries the old two-type break summary; the operational definition in the Glossary stands. |
| QR legality/parameters | DUP-17 | The Quick Reference's cited drifts are fixed; it remains a summary layer with chapter pointers. |

**Explicitly not touched (the rest):** hidden-entry policy (NEW-01/GAP-04), *Transfer Preparations* (GAP-07), the optional module (GAP-05), the two orphan holdings (GAP-14), the unique token-copy collision (EDGE-16), the canonical-lexicon batch, and the eleven one-line edge rulings.

## 2. Verification of this pass

| Check | Result |
|---|---|
| Stale-string sweep (one-shot, copy limits, liquidation, track I-II, base/live profile, #live-grog-profiles, if Held, Steered marker, then by power, once in its life, keywords: Infernal, its keyword, “No later Situation grants new ones”, “Replacing a holding loses”) | **0 in both manuals** (except the two external links, which belong to GAP-05) |
| Manual 1 ↔ Manual 2 blocks | Part One, Part Three, back matter, Glossary and Quick Reference are now **identical**; only Part Two/Manual 2 front matter differ by design |
| Internal links | Manual 1: 55 links, 0 broken; Manual 2: 71 links, 0 broken |
| Table integrity | 54/62 table blocks, 0 inconsistent |
| Card/dataset audit | 165 cards; decks 40/40 (29 and 31 rules names), 30 Situations, 19 minors/11 majors, 16 specialists, 28 holdings, 4 attached permanents; unchanged |
| Glossary | 140 terms, alphabetical, no duplicates |
| Line endings | LF in both manuals |

## 3. Updated register status

| Status | All 68 | Major (13) |
|---|---|---|
| **Fixed** | **27** | **10** |
| Partially fixed | 10 | 1 (GAP-04) |
| Not fixed | 29 | 2 (GAP-05, GAP-07) |
| Superseded | 1 | 0 |
| Regressed | 1 (EDGE-16) | 0 |

**New issues:** 9 of 10 closed (NEW-02 … NEW-10). **One open: NEW-01 (Major)**, the hidden-entry contradiction — it is part of the decision in §5.

## 4. Deterministic diff summary

- `manual.md`: 2,572 lines; `manual2.md`: 2,854 lines (difference is Manual 2's teaching front matter + expanded examples).
- Changes are textual only; no card data, deck totals, Situation tracks or examples were altered beyond the three example-4 additions in Manual 1.
- The two manuals' shared blocks are back in lockstep, so future edits can be made once and mirrored mechanically.

## 5. The rest — decisions needed

### D1. Hidden-entry policy (NEW-01 + GAP-04) — **Major, blocking**
The new rule says a public source naming the profile forces face-up entry (`manual.md:781`), but four passages still allow face-down entry for escalation arrivals and Hire (`manual.md:777`, `:995–996`, Hidden tag `:1040`, Glossary `:2428`). Choose:
- **A (recommended):** face up when the entry source is public and names the profile; face down only for opening placement, Recruit and hand deployment. Update the four passages; GAP-04 closes.
- B: keep escalation arrivals hideable as an explicit exception; rewrite the new rule's scope instead.
- C: remove hidden entry from escalation/Hire entirely; keep Hidden only for opening/Recruit/Deploy.

### D2. Unique token copy vs deck card (EDGE-16) — **regressed, needs a rule**
A token copy of a deck power in play blocks the matching card in hand; repeat arrivals can recreate the copy after Demobilise. Options:
- **A (recommended):** card and token copy are interchangeable — playing the card is legal and replaces/consumes the copy.
- B: remove the “cannot deploy while another copy is in play” clause.
- C: keep as-is with an errata note.

### D3. Optional Advanced Situations module (GAP-05)
Both links dangle; *Practical Deputy*'s Engineering branch is unreachable; Magus/Arcane/Engineering glossary entries depend on absent material. Choose:
- **A (recommended):** mark module clauses module-only, remove module definitions from the base glossary, fix `manual-2.html`; base game self-contained.
- B: ship/integrate the module.
- C: cut all module clauses from base cards and glossary.

### D4. *Transfer Preparations* (GAP-07)
The card creates a “prepared + face up” Plan state that the rules forbid. Options:
- **A (recommended):** change the card to “bind it face down; its identity stays known”.
- B: define a face-up prepared state (larger change: Intel/reveal interactions).

### D5. Canonical lexicon batch (DUP-01, -02, -03, -04, -05, -06, -07, -08, -09, -10, -11, -12, -13, -14, -15, -16, -18, -19, -20, -21, -22, -23, -24)
This is the remaining vocabulary layer: Reconnoitre merge, Rest/Regroup box, tag/keyword/trait rename, Source/Bound/Recover homonyms, recorded/pending, holding role nouns, reveal-channel table, card templates, manual-2 teaching layer. The proposed canonical terms are in `systems-analysis.md` §9.2. Approve all, approve only a subset, or leave as documented deliberate asymmetry.

### D6. Eleven one-line rulings
Recommended answers are in `INVESTIGATION-QUEUE.md` §Bucket E: EDGE-06 (decline containment), EDGE-07 (no-op actions), EDGE-08 (Stun/assistant), EDGE-11 (recovery destinations), EDGE-12 (rebound Plans), EDGE-13 (due-target overrun/withdraw), EDGE-14 (reward then sacrifice), EDGE-15 (Introduce pump), EDGE-17 (reserve/Unique), EDGE-19 (double summon), EDGE-20 (supply gate).
If you approve the recommendations wholesale, they are one-sentence edits each.

### D7. Forced-choice step (EDGE-05)
Add a normalised “step 2b” to the Challenge summary/steps and align the three affected card wordings. This is structural but already half-present in the appendix; confirm and I will apply it.

### D8. Two orphan holdings (GAP-14)
*The Counting House* and *The Commission's Hall* are named by no escalation line or reward. Choose destinations (e.g. “its muster point” entries on two Failing Market / Commission Situations, or World-concluded rewards). This is a content/balance choice, not an editorial one.

### D9. Confirm redesigned intent
- Repeatable Steer + repeating arrivals: currently implemented and cleaned; confirm this is intended balance.
- Named-profile grog model (“a holding boosts every same-named grog its controller controls”): implemented and cleaned; confirm.
- Manual 2 as teaching layer: should it remain a fourth copy, or be generated/marked as derivative? (Current: synced, but still independent text.)

### D10. Repository
Pass-2 work is committed in two commits (rules; analysis artefacts). `old/` remains an untracked baseline copy; LF normalisation is done. If you want, I can tag the analysed baseline (`baseline-2026-11-02`) and the post-fix state.

---

## 6. Reproduce / inspect

- Rules diff: `git show` the two rule commits (`git log --oneline -3`).
- Machine-readable status: `.team/recheck/status-pass2.csv`.
- Fix scripts: `.team/apply_fixes.py`, `.team/repair_glossary.py`.
- Prior verification: `FIX-VERIFICATION.md`; queue: `INVESTIGATION-QUEUE.md`.
