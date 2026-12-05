# Card engine rules: serial register

A **serial** is a formal release of the [card engine rules](card-engine-rules.md). Serials are cut deliberately, as releases, never automatically on an update. A serial is issued only when the text has been reconciled rule for rule with the game it was formalised from, and contains nothing of that game's setting. A ruleset that has not been reconciled with a tracked version has no serial.

| Serial | Date | Formalised from | Reconciliation | Status |
|---|---|---|---|---|
| 0001 | 28 November 2026 | The One Who Stayed card rules, RC2 (`rc2` at 87344ea, `games/tows-card/playtest/`) | Independent two-way review and a confirmation pass on the fixes, both 28 November 2026: 1:1 with the source, allowing only the differences recorded in FLOW-BACK B and C, and free of the source game's setting | ISSUED |
| 0002 | 5 December 2026 | Docket 0001.20261204T2320Z, promoted into serial 0002 by John ("we aren't closing 0002, just promoting into it") | The 0001 versions after 0001.20261128T1215Z were each reviewed independently before they merged (Gemini audit verdict, Fable reviews of the 4 December changes). No change to play in the promotion | OPEN |

## Naming

Built files are named `docket-<serial>-<UTC time>` (John, 4 December 2026); the time stands in for a version, so the typeset edition of version 0001.20261128T1215Z is `docket-0001-20261128T1215Z.pdf`. The manuscript keeps its plain name, `card-engine-rules.md`, and carries its version in its header line. Only the current typeset edition is in the tree; earlier ones are in git history.

## What each serial means

| Serial | Meaning (John, 28 November 2026) |
|---|---|
| 0001 | The line in the sand: the rules are complete and settled enough to write a formal specification against |
| 0002 | Refined enough, through playtesting and the formal model, to be useful and defensible; later serials build on it |

The formal model is expected to keep finding bugs and inconsistencies for several releases, probably until 0004 or 0005. That is an expectation, not a target: each serial aims to be right, and the count is whatever it turns out to be. Each release cycle runs the model against the current serial, fixes what it finds (errata as versions, mechanic changes as engine changes), and cuts the next serial when John decides.

## Versions

Each published change to the rules text between releases is a version of the current serial, named `<serial>.<UTC time stamp>`. The version the text carries is in its header line.

| Version | Commit | Change |
|---|---|---|
| 0001.20261128T1103Z | 87c52ac | Serial 0001 issued after the reconciliation and confirmation passes |
| 0001.20261128T1121Z | e546a3d | Authority order stated (formal specification, engine rules, game book through its two parents). Wording only |
| 0001.20261128T1122Z | 4d3360b | Section 16 marks fixed engine versus game data, and how the engine changes. Wording only |
| 0001.20261128T1123Z | 8f10caa | Serials become deliberate releases; versions get time stamps; a release may leave a game pinned to an older serial. Wording only |
| 0001.20261128T1132Z | d03c1dd | Errata rule (AU-03): fixes found by testing or formal verification go in as versions of 0001, applied to the rules and the conforming books together. Wording only |
| 0001.20261128T1158Z | bc4d3c9 | Typeset edition published: a PDF of the rules with its build source (see Typeset editions). The header line carries the new version; no other text changes |
| 0001.20261128T1201Z | 36df278 | Erratum, from an outside review checked against the text. Cross-references fixed (PR-08, PR-09, PR-11 cited ST-04/ST-05, which do not exist). Hand privacy states the reclaimed-Plan exception (OB-03, OB-09, PP-06). Work an anchor names only specialists with an anchor (OP-02). Prologue refresh raises effort every round (PL-03). CH-04 drops "cancelled", which no rule allows. The lead figure moves to the Member row and GD-03. GD-03 states the problem pool minimums. GD-04 names a role, not a person. No change to play in any conforming game |
| 0001.20261128T1211Z | 48ffe06 | John's rulings. The two sides are *roles*, not seats (`ROLE_SOLVER`, `ROLE_SETTER`; FLOW-BACK C1). The prologue is core for every game, not an optional module (AU-04, SU-09, section 14, GD-03; FLOW-BACK C4). No change to TOWS play, which already plays its prologue |
| 0001.20261128T1215Z | 9cefae5 | John's rulings. The engine is named Docket. Stand Down works in the reserve, as Contain does (PP-17; FLOW-BACK D3). C10 confirmed with no text change (FLOW-BACK D4). Resolves an ambiguity in TOWS; the TOWS book takes the same wording |
| 0001.20261204T1950Z | db1c49b | Erratum, from Gemini's conformance audit checked against the text (docs/reviews/docket-0001-20261128T1215Z-gemini-audit-verdict.md, N1 and N4). Setup no longer reads as a loop: section 4 states the order SU-01, the prologue, SU-02 to SU-08, SU-09, and PL-04 carries out SU-02 to SU-08 and applies its result at SU-09. The residue sentence names the opening problem before the helper. No change to play: both conforming books already play the prologue first, then setup |
| 0001.20261204T2000Z | 6bb8810 | John's rulings (4 December 2026), engine changes under GD-04 (FLOW-BACK E). Difficulty modes: the core live count is four, with easy (three) and hard (five) as a variant agreed before setup (OB-10, VA-02; SU-02, SU-06, RF-01, PP-14, ST-01 step 6, FN-05, PL-04, GD-02, Appendix A `LIVE_COUNT`). A break's rewind waits until the open attempt closes (PC-08, CH-02, MV-02, RQ-05). TOWS and Sentence First take both in the same change; no card text changes |
| 0001.20261204T2320Z | b115563 | Erratum, from an independent review of the 2000Z change. PC-02 says a break's rewind may wait until the open attempt closes, matching PC-08. Wording only. TOWS and Sentence First take the same clarification and fix other leftovers from the change: TOWS W15 adjudication recalculated under the new timing, rulebook step 7 closes with the waiting retreat, and the learn-to-play position uses the easier three-program board |
| 0002.20261205T0126Z | `38345d6` | Serial 0002 opened (John, 5 December 2026). The text of 0001.20261204T2320Z is promoted with no change to play: only the header line and AU-01's note on formal specifications (now naming both serials) change. Serial 0002 stays open: later changes are new 0002 versions. TOWS (product serial 0002) and Sentence First move their pins here, with lore 0002.20261205T0126Z for TOWS |
| 0002.20261205T0204Z | `28d5c04` | John's rulings (5 December 2026), engine changes under GD-04 (FLOW-BACK F), from the streamlining proposals and the agent test games. Income is uncapped (ST-01 step 5, ST-03, GD-02). A problem's point tokens become one hold flag: a hold pays 1 and flips it, and conclusion pays the printed award less 1 if flipped (PR-08, SU-04, ST-01 steps 3 to 5, OB-09, OB-01, OB-04). Seal stays free and no longer adds to a Secure award (PP-19, ST-01 step 3, ST-03, CH-13). A revealed Plan stays revealed when re-placed; only a card that says so hides it again (HI-04). Three live problems is described as a teaching game (OB-10, VA-02). Salvage +1 Supply is not adopted. TOWS and Sentence First take the changes in the same change; no card text changes |
| 0002.20261205T0415Z | `09a38b2` | John's rulings (5 December 2026: P1 to P8 of the card-data review, accepted as the introduction to Docket 0002). Section 0 opens with four layers: invariants, fixed values, card data and presentation (LY-01). A closed list of invariants no card may override, including that a revealed identity stays revealed (LY-02; HI-04 drops its card exception). A card's exception holds only for that card while its text is applied (LY-05; AU-06). Fixed values (LY-03) and a numbered constants register replacing the GD-02 table (Appendix B). Bounds for game data: two to four openers, at least two members, decks of exactly 40 with a stated copy limit (GD-03, PL-01). Game keywords are shorthand for card text (LY-06). One home for presentation (LY-07). Variants are table options (LY-08, VA-02). Card-data corrections version the game, not the engine (LY-09, AU-03). Every TOWS and Sentence First card was checked against the invariants first: none breaks one, so no card data changes. No change to play. Both books state the layers in their own words in the same change (FLOW-BACK G)
| 0002.20261205T0830Z | `92ea93e` | Errata to the conforming books, from a mechanical conformance review of all three books (two independent reviewers per book, checked against the text). The rules text is unchanged apart from this header line. Sentence First: the First Game guide's Seal example scores 2, not 3 (PP-19); the backstop Trial enters one over the live count, not "six Doors" (FN-05); the guide's Shut step and the attempt-close summaries follow the live count and the waiting retreat (ST-01 step 6, CH-02); the table record names the mode (VA-02); the copy limit is stated (GD-03); the conformance record drops the income cap, award tokens and the immediate retreat. TOWS: worked examples restaged as arranged positions legal under 0002 (the Payday call moves to P29, since P30 is a finale; Last Clean Copy follows the attempt step order, CH-02); the sample opening is named as a five-program game; no mulligan (SU-08) and the copy limit (GD-03) are stated. No change to play and no card data changes |
| 0002.20261205T1900Z | This revision | Erratum after checking Gemini Carbon feedback: PP-12 drops the unreachable face-down-figure sentence; its legal targets are public under HI-02 and PE-10. Sentence First makes prepared Retorts local explicitly (PP-05, CH-04), separates the Overruled effect from the stock card's heart condition, and explains the Guest opening bonus. No gameplay or card-data changes. Both games move their engine pins and rebuild; serial 0002 remains OPEN. |

## Errata

Playtesting and the formal model will turn up places where these rules and a conforming game book disagree because one is misworded: a typo, a dropped condition, a number copied wrong. These are errata, not new releases.

1. Decide which text carries the reconciled meaning. If neither does, or the fix would change how the game plays, it is an engine change (section 16, GD-04) and goes to John.
2. Fix the engine rules and every affected conforming book in the same change, so they never disagree in a published state.
3. Add a version row above (`0001.<UTC time stamp>`, "Erratum" plus the rule IDs), update the version in the rules header, and move each conforming product's pin and hashes to the new version.
4. A model or test that found it cites the rule ID, so the trace table records why.

Errata never need a new serial, and a serial's earlier versions stay in this table unchanged.

## Typeset editions

A typeset edition is a PDF of the rules text at one version, built by [typeset/build.py](typeset/build.py). It is a derived copy and changes no rule: where it and the text differ, the text decides.

| Version | File | Built from |
|---|---|---|
| 0001.20261128T1132Z | [card-engine-rules-0001.20261128T1132Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/engines/card/rules/card-engine-rules-0001.20261128T1132Z.pdf) | `card-engine-rules.md` at d03c1dd, SHA-256 `df5843d7d9aa04ebb481033dc52e36cea38de89bab18428f923d6fc0c2b93770`. The build's word check passed |
| 0001.20261128T1158Z | [card-engine-rules-0001.20261128T1158Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/engines/card/rules/card-engine-rules-0001.20261128T1158Z.pdf) | `card-engine-rules.md` at bc4d3c9, SHA-256 `8859098af1a5f34f2c674312297647a8d28d43ae84284f7bf870a23f4c980346`. The build's word check passed. |
| 0001.20261128T1201Z | [card-engine-rules-0001.20261128T1201Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/engines/card/rules/card-engine-rules-0001.20261128T1201Z.pdf) | `card-engine-rules.md` at 36df278, SHA-256 `8ae836ebf0b962d581c07991a5996f402c6412bfae8752a5ca745d39e40b6911`. The build's word check passed. |
| 0001.20261128T1211Z | [card-engine-rules-0001.20261128T1211Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/engines/card/rules/card-engine-rules-0001.20261128T1211Z.pdf) | `card-engine-rules.md` at 48ffe06, SHA-256 `828e70e052d3b86e208d0fdc8e84f0ab4ec56e5a07acfd0524c7b840de083854`. The build's word check passed. |
| 0001.20261128T1215Z | [docket-0001-20261128T1215Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/bf159b8c1784bc17570b20295870e858a287cc26/engines/card/rules/docket-0001-20261128T1215Z.pdf) | `card-engine-rules.md` at 9cefae5, SHA-256 `184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9`. The build's word check passed. |
| 0001.20261204T2000Z | [docket-0001-20261204T2000Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/4282fef8df7eff247ce04174f28097fdccdda21b/engines/card/rules/docket-0001-20261204T2000Z.pdf) | `card-engine-rules.md` at 6bb8810, SHA-256 `a64d176b3c55943a26dc928b863ee8e73a07b63599669329515fd3432beb0185`. The build's word check passed. |
| 0001.20261204T2320Z | [docket-0001-20261204T2320Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/9e0beacce6484c3565d25211123667549b5958a6/engines/card/rules/docket-0001-20261204T2320Z.pdf) | `card-engine-rules.md` at b115563, SHA-256 `5e4cab49548eed358282f535263127ae133382c50193eff0b3f3776cf76ed57e`. The build's word check passed. |
| 0002.20261205T0126Z | [docket-0002-20261205T0126Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/015a81bc13cf939ddec9dfb6ad262e4e9476d914/engines/card/rules/docket-0002-20261205T0126Z.pdf) | `card-engine-rules.md` at `38345d6`, SHA-256 `56a53a4e99be236ee55aa8e5c81bba97831258bcd00e1987c162a1bba305b48f`. The build's word check passed. |
| 0002.20261205T0204Z | [docket-0002-20261205T0204Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/f55f73dc4198a44fdefb5180d611ea85757758aa/engines/card/rules/docket-0002-20261205T0204Z.pdf) | `card-engine-rules.md` at `28d5c04`, SHA-256 `60ea463b7fa086fb93dc2de23657133e44dd65838ecdfe2d7b55c932997090e6`. The build's word check passed. |
| 0002.20261205T0415Z | [docket-0002-20261205T0415Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/d61b59e/engines/card/rules/docket-0002-20261205T0415Z.pdf) | `card-engine-rules.md` at `09a38b2`, SHA-256 `778d59f907a2f58db9e4ce7f2fcd56a0b24378837f0b3b51233f6273c7bd40d9`. The build's word check passed. |
| 0002.20261205T0830Z | [docket-0002-20261205T0830Z.pdf](https://github.com/tachyon-beep/mlgame-reference-library/blob/62d479f/engines/card/rules/docket-0002-20261205T0830Z.pdf) | `card-engine-rules.md` at `92ea93e`, SHA-256 `07f9018c7176448f9eabf95cb378e0d530d4fbf8b978f5892ab7d41942c33428`. The build's word check passed. |
| 0002.20261205T1900Z | [docket-0002-20261205T1900Z.pdf](docket-0002-20261205T1900Z.pdf) | `card-engine-rules.md` in this revision, SHA-256 `6de7bbaedfb9345d2fdad3a3498b64ea35846c562fb0effec2141d75b61f766f`. Current; build validation recorded in the review. |

## Authority order

1. The formal specification of a serial (TLA+ or similar), where one exists.
2. The engine rules at that serial.
3. A game book, only for its own pairing of one engine serial and one setting serial, and only through those two parents. It is never authoritative on its own.

| Serial | Formal specification |
|---|---|
| 0001 | None yet. `engines/card/constructed-formal/` is reserved for it. The TLA+ in `engines/card/spec/formal/` models base Netrunner only, not this engine, so these rules are 0001's highest authority until a model exists |
| 0002 | None yet. The TLA+ plan targets the current serial; until a model exists these rules are 0002's highest authority |

## Conforming rulesets

| Ruleset | Engine serial | Setting serial | Record |
|---|---|---|---|
| The One Who Stayed card game | 0002, version 0002.20261205T1900Z | Bellweather Basin lore serial 0002, version 0002.20261205T0126Z ([register](../../../settings/bellweather-basin/SERIALS.md)) | [games/tows-card/ENGINE-CONFORMANCE.md](../../../games/tows-card/ENGINE-CONFORMANCE.md); product serial 0002 ([register](../../../games/tows-card/SERIALS.md)). Product serial 0001 was built on 0001.20261128T1215Z and lore 0001 |
| Sentence First (Alice) card game | 0002, version 0002.20261205T1900Z | None: Carroll's 1865 text, no lore serial | [games/sentence-first-card/alice/conformance.md](../../../games/sentence-first-card/alice/conformance.md); build sentence-first-card-0002-20261205T1900Z |

Other rulesets on this engine have no serial until they conform to a tracked version. [FLOW-BACK.md](FLOW-BACK.md) lists what an older ruleset must change to reach serial 0001.

## Issuing a new serial

A new serial is a formal release, cut deliberately (by John's decision), never automatically. Accepted engine changes, including mechanic changes, are made as new versions of the current serial until the next release is cut. Each release records its source and reconciliation here. A conforming ruleset is reconciled again before it moves to the new serial; until then it stays on the old one and names the version it was reconciled against. A release may deliberately leave a game behind: if a change is judged worth losing that game's support, the game stays pinned to its last serial (for example, one game on 0001 while the rest move to 0002). A serial's published versions are never edited, so a pinned game stays playable; errata add a new version instead.
