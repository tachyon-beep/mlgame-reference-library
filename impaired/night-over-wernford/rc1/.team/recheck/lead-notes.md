# Lead notes — revision delta and provisional re-check (v0.1)

## Revision profile

| | Old (`old/`, git HEAD) | New (working tree) | Delta |
|---|---|---|---|
| manual.md | 2,517 lines | 2,550 lines | +33 lines |
| manual2.md | 2,798 lines | 2,832 lines | +34 lines |
| Semantic line changes (LF-normalised) | — | — | M1 117 changed lines / 73 hunks; M2 146 / 90 hunks |
| Word-level change | — | — | ~+2,366/−973 words in M1 (~8% of old) |
| Line endings | LF | **CRLF** | repo hygiene issue: `git diff` shows whole-file change |
| New section | — | `# Timing and edge cases` → `## Compulsory events within actions` (m1:2312; m2:2594) | +1 section, no chapter renumbering |
| Manual pair | Part One identical | Part One differs by **one line** (m1:868 "…seals and Steered marker go with it" vs m2:1044 "…seals go with it") | M1 stale, M2 fixed |
| Glossary terms | 125 | 123 (removed Creation profile, Source holding, Steered marker; added Grog profile) | consistent with the profile/Steer redesigns |
| Internal links | m1 0 broken; m2 1 broken (`#setup--quick-reference`, pre-existing) | unchanged | not introduced by revision |
| External links | 2 dangling (manual-2.html; advanced-situations.md) | unchanged | GAP-05 remains |

## Design changes in the revision (beyond fixes to the 68 findings)

1. **Steer redesigned:** the lifetime once-per-Situation limit and the Steered marker are removed. Steer is once per Day, repeatable on later Days; it creates no arrival (m1:322, :431; m2 same). Glossary entry updated; Quick Reference updated; Examples updated.
2. **Arrival timing redesigned:** arrivals now repeat **each time** a Situation advances into a position (m1:987-988, :1004; glossary Arrival), instead of first-time-only. The highest-reached marker/convention is removed from Components, Table conventions and Counters. Examples updated ("Steer back, arrive again").
3. **Grog profile model simplified:** `source holding` / `creation profile` / linking are removed. Every grog name is one printed profile; active holdings create an *applicable* profile; highest level per capability; Willing Hand is the only creation-recorded choice (m1:937-949; glossary Grog profile; Holdings table intro). Examples 4 rewritten.
4. **Hidden entry clarified:** "Announce the public parts of entry"; "a public source that names the profile identifies it" (m1:777-781; glossary Face down; M2 table diagram updated).
5. **Break / anchor / Drive sequencing:** break now explicitly ends applied suppression/modifiers/restrictions (m1:739); anchor attempts survive a Drive-break (m1:745-747; ch.5 step 7); new appendix defines event order within Reconnoitre/reveal/Plan invocation/allocation (m1:2312-2322); ch.3 Day/Night and ch.5 steps cross-reference it.
6. **Last-beat endings:** any last-beat ending other than clearing Securing or Withdraw overruns, including Prevent/Negate (m1:504-505; glossary; Quick Reference END; Example 4).
7. **Hold semantics:** Hold income requires the Situation to be still live after step-3 departures (m1:202; glossary Hold; Quick Reference; Setup; examples).
8. **Component wording:** nine named power-token profiles; the five copies use existing card definitions and need no extra reference cards (m1:113).
9. **Quick Reference overhauled:** action legality parameters restored and chapter links added (m1:2509-2535).
10. **"Lucky Stranger" naming** replaces "a grog from *Luck Borrowed at the Fair*" in scoring and examples (m1:206, :1795; ch.11 table).

## Lead provisional status matrix (to reconcile with analysts)

Statuses below are the Lead's first-pass from the change digests; analysts provide line-verified evidence and may adjust (especially PARTIAL vs FIXED).

| ID | Provisional | Basis |
|---|---|---|
| GAP-01 | FIXED | Hold requires "still live after Aftermath step 3" (m1:202), consistent ch.10 step 4/glossary/QR |
| GAP-02 | FIXED | Night window table in ch.4; Reconnoitre/Regroup order specified |
| GAP-03 | FIXED | "printed World-conclusion effect" removed throughout ch.10/ch.1/glossary/examples |
| GAP-04 | FIXED (check setup wording) | New entry-announcement rules + public-source identification (m1:777-781) |
| GAP-05 | NOT FIXED | Both dangling links unchanged; module-dependent content unchanged |
| GAP-06 | NOT FIXED | Glossary 123 terms; action verbs still missing (Reconnoitre/Rest/Distil/Disperse/Deploy/Introduce/Relocate/Demobilise/Recover, Refill, Action, Zone capacity) |
| GAP-07 | NOT FIXED | Part Three unchanged (Transfer Preparations face-up prepared state) |
| GAP-08 | NOT FIXED | Anchor attempt still inherits route-based Reply/allocation wording |
| GAP-09 | NOT FIXED | Ch.10 departure rule still sends permanent World holdings to reserve; no Secure carve-out |
| GAP-10 | NOT FIXED | "liquidation" still at m1:148 |
| GAP-11 | NOT FIXED | "one-shot" still undefined/two senses (7 occurrences) |
| GAP-12 | NOT FIXED | "person" still undefined |
| GAP-13 | PARTIAL | Glossary Obstruction now defined operationally + break cancels applied effects; word retained |
| GAP-14 | NOT FIXED | Two orphan holdings unchanged; no escalation/reward additions |
| GAP-15 | NOT FIXED | Keyword schema / Situation "keyword" field unchanged |
| GAP-16 | NOT FIXED | owner/controller unchanged |
| GAP-17 | NOT FIXED | "copy limits" still at m1:151 |
| GAP-18 | PARTIAL | Nine power-token profiles clarified; token-only profiles still filed under Holdings |
| GAP-19 | NOT FIXED | "Replacing a holding loses its improvements" still no procedure |
| GAP-20 | SUPERSEDED | Source-link system removed; no reachable-state claim remains |
| GAP-21 | NOT FIXED | "then by power" (m1:730) and new "power order" (m1:2314) still undefined; one power per zone unchanged |
| GAP-22 | NOT FIXED | Setup "No later Situation grants new ones" unchanged |
| GAP-23 | NOT FIXED | M1 ch.2 diagram still "track I-II-III-IV" (m1:295) |
| GAP-24 | NOT FIXED | Card/holding shared names unchanged |
| EDGE-01 | FIXED | Last-beat Prevent/Negate overruns explicitly (m1:504-505; glossary; QR) |
| EDGE-02 | PARTIAL | Break now cancels applied modifier/restriction/suppression; **Stun is not in the list**, so the same question remains for Stun applied at step 4 |
| EDGE-03 | FIXED | Drive-break during anchor resolved explicitly (m1:745-747; ch.5 step 7; glossary; Example 4) |
| EDGE-04 | FIXED | New "Compulsory events within actions" + cross-references (Reconnoitre/reveal/invocation/allocation) |
| EDGE-05 | PARTIAL | Ordering before "next printed choice or effect" clarified, but ch.5 still has no normalised step 2b and card wordings are unchanged |
| EDGE-06 | NOT FIXED | Decline → responses → containment unchanged |
| EDGE-07 | NOT FIXED | No-op action policy unchanged |
| EDGE-08 | NOT FIXED | Stun/assistant wording unchanged |
| EDGE-09 | NOT FIXED | Step 4 still marks used then step 5 leaves marker unused |
| EDGE-10 | NOT FIXED | Unpaid-Hold-later-timing unchanged |
| EDGE-11 | NOT FIXED | Recovery destination legality unchanged |
| EDGE-12 | NOT FIXED | Rebound Plan invocation status unchanged |
| EDGE-13 | NOT FIXED | Due target overrun/withdraw conclusion duality unchanged |
| EDGE-14 | NOT FIXED | Reward-then-sacrifice ordering unchanged |
| EDGE-15 | NOT FIXED | Introduce/sacrifice arrival pump unchanged (new arrival rules change its value, not its legality) |
| EDGE-16 | NOT FIXED | Unique token copy vs card-in-hand unchanged |
| EDGE-17 | NOT FIXED | Reserve-as-in-play for Unique/summon unchanged |
| EDGE-18 | NOT FIXED | Ethereal "paid" at 0 Supplies unchanged |
| EDGE-19 | NOT FIXED | Multiple summons one arrival step unchanged (ordering text changed only) |
| EDGE-20 | NOT FIXED | Vacuous supply gate (Part Three unchanged) |
| DUP-01 | NOT FIXED | Day Reconnoitre (ch.3) and Night Reconnoitre (ch.4) still separate implementations |
| DUP-02 | NOT FIXED | Rest/Regroup/Dawn unchanged |
| DUP-03 | PARTIAL | QR now states Contain −2 and Demobilise Strain 0; two containment procedures/rates remain |
| DUP-04 | NOT FIXED | Intervention price formulas still per-source, no shared table |
| DUP-05 | NOT FIXED | Tag/keyword/trait unchanged |
| DUP-06 | NOT FIXED | Bound homonym unchanged |
| DUP-07 | PARTIAL | "Source holding" removed, but "public source" (entry origin) added; source = contributor / Ethereal piece / entry source |
| DUP-08 | NOT FIXED | Recover a Plan vs Dawn Recovery unchanged |
| DUP-09 | NOT FIXED | pending points, gain/pay/award verbs unchanged |
| DUP-10 | PARTIAL | Source-role removed, named-profile model added; muster/reward/temporary/permanent nouns and five creation pipelines remain |
| DUP-11 | NOT FIXED | Removal family unchanged |
| DUP-12 | PARTIAL | Hidden-entry model clarified; Intel windows/reveal channels unchanged |
| DUP-13 | PARTIAL | Break text now enumerates modifier/restriction/suppression; disable vocabulary otherwise unchanged |
| DUP-14 | PARTIAL | Last-beat "ending" clarified; Attempt/Fail/Clear glossary entries still missing, "end/fail/cancel" overload unchanged |
| DUP-15 | PARTIAL | Several repeated restatements removed (Steer marker/lifetime); Unique ×4, World-never-advance, Hold:none repetitions remain |
| DUP-16 | NOT FIXED | Overrun + Fragile redundancy unchanged |
| DUP-17 | FIXED | Quick Reference now states Seal/Demobilise/Contain legality, windows, overrun and links to chapters |
| DUP-18 | NOT FIXED | Card templates unchanged |
| DUP-19 | PARTIAL | M2 diagram updated (highest-reached removed); M1 diagram still stale |
| DUP-20 | PARTIAL | M2 front matter updated to new rules; the fourth specification layer remains |
| DUP-21 | NOT FIXED | Tool Day passive / crew definition / profile-term repetition unchanged |
| DUP-22 | NOT FIXED | Creature-type parallelism unchanged |
| DUP-23 | NOT FIXED | Hold/holding term cluster unchanged |
| DUP-24 | PARTIAL | M2 term table synced to revised Steer/Arrival/Holding; still a fourth copy |

## New issues identified by the Lead (to verify/finalise)

| ID | Sev | Finding | Evidence |
|---|---|---|---|
| NEW-L-01 | Major | **Steer redesign left stale M1 text.** The "How the game works" summary still says each Situation can be Steered only once in its life; the ch.10 departure bullet still mentions a Steered marker. M2 has neither (it removed the departure phrase; it has no equivalent summary). | m1:54 "each Situation can be Steered only once in its life"; m1:868 "Its seals and Steered marker go with it"; contrast m2:1044 "Its seals go with it." |
| NEW-L-02 | Minor | **Break-cancellation list omits Stun.** A power can apply Stun at step 4 and break at step 5; the new break text cancels applied modifiers/restrictions/suppression but says nothing about Stun, so EDGE-02's question survives for one effect type. | m1:739 lists "modifiers, restrictions and suppression"; no Stun |
| NEW-L-03 | Minor | **Undefined "power order" is now formalised.** New appendix says simultaneous Drives use "Situation creation order, then power order", but no rule defines power order, and a zone holds one power. The old "then by power" remains too. | m1:730, m1:2314 |
| NEW-L-04 | Minor | **Profile vocabulary churn.** The revision removes creation/live/source terms but introduces printed/current/applicable/base profile terms across ch.11 and the glossary; the old DUP-21 "current/live profile" finding mutates rather than closes. | m1:937-949, :1770, glossary "Grog profile" |
| NEW-L-05 | Info | **Line endings changed to CRLF.** Whole-file `git diff`, and the two manuals no longer share an identical Part One (one-line departure drift). Normalise to LF before the next commit. | `file manual.md` → CRLF; m1:868 vs m2:1044 |
| NEW-L-06 | Info | **Pre-existing M2 broken anchor** at m2:64 `#setup--quick-reference` (also broken in the old Manual 2; not introduced by the revision). | anchor resolution test |

## Open questions for analysts

- GAP-04: does new setup wording ("publicly places") now read consistently with ch.9, or is it still ambiguous? Status FIXED vs PARTIAL.
- EDGE-02: confirm no rule elsewhere covers Stun cancellation; if none, keep PARTIAL.
- EDGE-04: does the new appendix cover the Plan-invocation "reveal and pay together" case that previously created EDGE-05, and are the three forced-choice cards covered by the "next printed choice or effect" wording?
- GAP-18: whether the new Components sentence fully resolves the finding or only the counting half.
- DUP-17: does the Quick Reference now state every legality condition it previously dropped (Seal/one-per-stage; Demobilise; Contain; Steer no-arrival; Night windows)?
