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

### C. Superseded / regressed

| ID | Sev | Status | New location | Explanation |
|---|---|---|---|---|
| GAP-20 | Minor | SUPERSEDED | manual.md:941, :921; Glossary (Source holding entry deleted; it was old glossary :2440) | Source-holding/link/creation-profile system removed: no "source holding", "source link", "linked"/"unlinked" or "creation profile" string remains in either manual (grep = 0). Replacement is complete and specified: an active holding's… |
| EDGE-16 | Minor | REGRESSED | manual.md:1000; manual.md:1004 | Core collision unchanged: no rule makes the deck card and its token copy interchangeable, so the matching card in hand is still unplayable while the copy is in play (release only by Demobilise, `manual.md:435`). The revision's… |

### D. Not fixed (43)

| Register | IDs |
|---|---|
| GAP | GAP-05, GAP-06, GAP-07, GAP-08, GAP-09, GAP-10, GAP-11, GAP-12, GAP-14, GAP-15, GAP-16, GAP-17, GAP-19, GAP-21, GAP-22, GAP-23, GAP-24 |
| EDGE | EDGE-06, EDGE-07, EDGE-08, EDGE-11, EDGE-12, EDGE-13, EDGE-14, EDGE-15, EDGE-17, EDGE-19, EDGE-20 |
| DUP | DUP-01, DUP-02, DUP-04, DUP-05, DUP-06, DUP-08, DUP-09, DUP-11, DUP-15, DUP-16, DUP-18, DUP-20, DUP-22, DUP-23, DUP-24 |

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
