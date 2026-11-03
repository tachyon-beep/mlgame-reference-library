# Night Over Wernford — RC1.0 changelog

**Version:** RC1.0 (replaces the K3 working label; the rules text is otherwise the same edition plus the fixes below)
**Date:** 3 November 2026
**Scope:** final decision pass on the 68-finding systems review. Decisions 1–9 were approved and applied, including decision 8 (the two orphan holdings, now attached as muster points — see row 8 and manual ch. 11); decision 10 set the product name to RC1.0.

## 1. Approved decisions applied

| # | Decision | What changed |
|---|---|---|
| 1 | **Hidden-entry policy** | A **named public entry** (an escalation arrival naming a power or specialist, or Hire from a public holding with a known profile) enters **face up**. Opening placement, Recruit and a hand-Deployed power may be hidden, with the profile/card chosen privately. The general rule, arrival entries, setup placement, Hire, Hidden tag and Glossary were all updated; the previous contradiction is gone. |
| 2 | **Unique card/token identity** | A card and a token copy with the same rules name are **the same power**. The deck card may be Deployed onto its token copy: replace the copy with the card in the same slot, keeping Strain, broken state, used/Drive markers, attachments and face. Summoning also works from the reserve. This closes the collision and the repeat-arrival regression. |
| 3 | **Optional module** | Both file links removed. The Advanced Situations module is marked **not included in this release**; Engineering is module-only, Arcane remains in the base pool; Magus/Practical Deputy/glossary text aligned. The base game is self-contained. |
| 4 | **Transfer Preparations** | The card now moves the Plan to the destination **face down with its identity known**, matching the prepared-Plan rules; no undefined face-up prepared state. |
| 5 | **Canonical lexicon** | Applied across both manuals: `keyword` is canonical (tag is an alias, traits replaced); Plan states are **placed at a Situation / unbound** (Bound is the lifetime tag only); Ethereal **piece**; **Reclaim a Plan** replaces Recover-the-action; **recorded points** (pending removed); **public entry** wording; holding roles defined; removal matrix, reveal channels, disable vocabulary and ending hierarchy added; creature-type matrix added; Unique/World-never-forward repetitions consolidated; card-template wording normalised; Manual 2 marked as a teaching derivative. |
| 6 | **Eleven one-line rulings** | Decline still gives responses for containment; no-op actions resolve; Stun does not block an unassigned assistant; recovery destinations must be live; the overrun/withdraw due target also pays its conclusion; reward holdings follow a sacrificed Situation to reserve; Introduce/sacrifice arrivals follow departure rules; summoning includes the reserve; repeated summons in one arrival step resolve once; the supply gate checks before payment; new attempt/endeavour/departure hierarchy stated. (EDGE-12 rebound Plans covered by the lexicon edit.) |
| 7 | **Forced-choice step 2b** | Added to the Challenge summary and step list: after the intervention's Drives and breaks, resolve any forced public choice before the Reply. The affected card's wording was aligned. |
| 9 | **Design intent confirmed** | Repeatable Steer and repeating arrivals are confirmed as intended; the named-profile grog model is confirmed. Their text is consistent in both manuals. |
| 10 | **Product name** | Both manuals are retitled **Night Over Wernford — RC1.0**; Manual 2 identifies itself as the RC1.0 teaching companion; README and repository description updated. |
| 8 | **Orphan holdings attached** | *The Counting House* now arrives as the Failing Market's muster point at *The Wool Price Falls* (I), and *The Commission's Hall* as the Commission's muster point at *The Saint's Bones Go Missing* (I). Each replaces the I-position free grog, so the printed-entry budgets stay valid; both are temporary holdings and follow the ordinary arrival/capacity rules. Chapter 11 now also states the invariant: each faction's muster point appears on at least one of its Situations. |

## 2. Status after this pass (closed)

| Status | Count |
|---|---|
| **Fixed** | **67 / 68** |
| Superseded (GAP-20, source-link system removed) | 1 |
| **Open findings** | **0** |
| Revision-created issues open | 0 (NEW-01 closed by decision 1) |

Machine-readable: `.team/recheck/status-rc1.csv`. Reachability audit: **28/28 holdings**, **8/8 factions with a muster arrival**, 59 arrival entries within budget, 13 rewards all resolving, decks 40/40 (`python3 .team/audit_reachability.py`).

**Accepted residuals** (documented, not defects): card definitions still repeat template wording by design (DUP-18); Manual 2 remains a teaching copy of the rules with a derivative-not-normative note (DUP-20); the two table diagrams remain, with the Manual 2 one labelled simplified (DUP-19). These are the deliberate asymmetries the lexicon pass left in place.

## 3. Verification

- Part One, Part Three, back matter, Glossary and Quick Reference are **identical** between the two manuals; Part Two/Manual 2 front matter differ by design.
- **0 broken internal links** in both manuals; **0 external links** remain (the two dangling references are gone).
- **0** stale terms from the approved renames (`K3`, pending points, Ethereal source, public source, Recover a Plan, bound Plans, trait, liquidation, copy limits, one-shot, live-grog-profile, Steered marker).
- Table integrity: 55/63 blocks, **0 inconsistent**.
- Card/dataset audit unchanged: decks 40/40 (29 and 31 rules names), 30 Situations, 19 minors/11 majors, 16 specialists, 28 holdings, 4 attached permanents; glossary now **144 terms**.
- Line endings: LF.

## 4. Files and commits

- `manual.md`, `manual2.md` — RC1.0 text.
- `README.md` — RC1.0 repository guide.
- `.team/recheck/status-rc1.csv` — final finding status.
- Fix scripts: `.team/apply_rc1_decisions.py`, `.team/apply_rc1_lexicon.py`, `.team/finish_rc1.py`.
- Prior verification and pass logs remain in `FIX-VERIFICATION.md`, `FIX-PASS-2.md`, `INVESTIGATION-QUEUE.md`.
- Commit message for the rules: `RC1.0: hidden entry, unique copies, module, lexicon and rulings`.

## 4b. Post-freeze editorial cleanup (no rule change)

Three leftover “bound Plan” phrasings from the lexicon pass were corrected in both manuals to “placed at a Situation” (`manual.md` ch.9 Intel wording, ch.11 *Transfer Preparations*, *Transfer Preparations* card text; Manual 2's teaching term table likewise). No behaviour, counts or card data changed. Any spec text still calling a Plan “bound” is documentation drift; the canonical state word is **placed at a Situation**.

## 5. Remaining work and extension check

**None.** Every finding is fixed or superseded; the register is closed.

The reachability audit answers the 'should we extend this?' question: no other content is orphaned. All 28 holdings (13 World, 15 Troupe) have an entry route; all eight factions have at least one muster-point arrival; all 13 printed rewards resolve to existing holdings; all 30 Situations are in the pool; 16 specialists, 13 power profiles (9 deck/seed + 4 token-only), 4 attached permanents and the 40/40 decks are all playable. The new invariant sentence in chapter 11 plus `.team/audit_reachability.py` will catch future orphans.

Extending muster points to additional Situations would require displacing an existing arrival on every candidate card (all faction Situation lines are already at the printed-entry budget), would remove grogs/specialists/powers from those scenarios, and would flatten the deliberate 'some come out swinging, some grind, some build' variation. Recommendation: keep muster coverage at ≥1 per faction and let each Situation keep its own arrival identity.
