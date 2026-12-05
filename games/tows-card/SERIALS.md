# The One Who Stayed card game: product serial register

A product is one game: one engine serial paired with one lore serial, and the game book that joins them. A product serial is a formal release, cut by John's decision. The game book is authoritative only for its pairing, and only through its two parents; it is never authoritative on its own.

## Product serials

| Product serial | Cut | Engine parent | Lore parent | Game book |
|---|---|---|---|---|
| **0001** | 28 November 2026 (John) | [Card engine rules](../../engines/card/rules/card-engine-rules.md) serial 0001, version 0001.20261128T1215Z (`card-engine-rules.md` SHA-256 `184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9`) | [Bellweather Basin setting bible](../../settings/bellweather-basin/setting-bible.md) lore serial 0001, version 0001.20261128T1120Z (`setting-bible.md` SHA-256 `bb82059934fe409c9c6232bb65b4cc60ac1d74101ec8fa7320684b82f6b522ef`) | TOWS RC2 card rules on `rc2` at 5dd1447 (`playtest/rulebook.md` SHA-256 `3bd8665ae6ed39851dabe17f780f2206dc84825c7cf26d662b8009eadd78d6b1`), as printed in edition 0001.20261128T1434Z with its inherited engine clarifications, with `rulings.md`, `lookup.md`, `directory.md`, `decks.md`, `prelude.md` and `programmes.md` |
| **0002** | 5 December 2026 (John: promoted, not closed) | [Docket card engine rules](../../engines/card/rules/card-engine-rules.md) serial 0002, version 0002.20261205T1900Z (SHA-256 `6de7bbaedfb9345d2fdad3a3498b64ea35846c562fb0effec2141d75b61f766f`) | [Bellweather Basin World Guide](../../settings/bellweather-basin/setting-bible.md) lore serial 0002, version 0002.20261205T0126Z (manuscript SHA-256 `c9d11276bdec6585876eeca50928b7eb4a2730e27125d68c253d9e23a7a8f5a5`) | The working copy in this folder at version 0002.20261205T1900Z, built as `tows-card-0002-20261205T1900Z` ([print-and-play/](print-and-play/)) |

Product 0001 is the first complete product in the Machine Learning - Game Reference Library: a game whose engine and setting are both released serials. How the TOWS terms map to the engine is in [ENGINE-CONFORMANCE.md](ENGINE-CONFORMANCE.md).

## Naming

Built files are named `tows-card-<serial>-<UTC time>-<part>` (John, 4 December 2026). The time stands in for a version: `tows-card-0001-20261128T1434Z` is product 0001 as issued, and the files in [print-and-play/](print-and-play/) carry the time of their build. Builds made after a cut keep that serial until John cuts the next one, and the current files are `tows-card-0002-20261205T1900Z`. Serial 0002 stays open: later changes are new 0002 versions.

## Versions and errata

Testing and formal verification will find wording mistakes where the game book and the engine rules (serial 0001, and now serial 0002) disagree. Each fix is an erratum under the engine register's [errata procedure](../../engines/card/rules/SERIALS.md#errata): the engine rules and this book are corrected in the same change, and a version row is added here. Errata never need a new product serial.

| Version | Change |
|---|---|
| 0001.20261128T1123Z | Product serial 0001 cut on engine version 0001.20261128T1123Z |
| 0001.20261128T1132Z | Engine pin moved to 0001.20261128T1132Z (the errata rule, wording only). No change to the game book |
| 0001.20261128T1158Z | Engine pin moved to 0001.20261128T1158Z (version stamp for the typeset edition, no rule change). No change to the game book |
| 0001.20261128T1201Z | Engine pin moved to 0001.20261128T1201Z (erratum; no change to TOWS play, since every TOWS specialist has an anchor and TOWS already words CH-04 without "cancelled"). Book alignment of hand privacy and the prelude refresh wording is with the RC2 lane |
| 0001.20261128T1211Z | Engine pin moved to 0001.20261128T1211Z (roles not seats; prologue core). TOWS already plays its prelude, so no change to the game book |
| 0001.20261128T1215Z | Engine pin moved to 0001.20261128T1215Z (engine named Docket; Stand Down works in the reserve). The book's Stand Down wording is with the RC2 lane |
| 0001.20261204T0907Z | Game book pin briefly moved to `rc2` 146cc49. Withdrawn at 0001.20261204T1225Z, below |
| 0001.20261204T1225Z | Game book pin restored to `rc2` 5dd1447, the text John's edition 0001.20261128T1434Z was built from. That edition carries the engine wording itself (its "Inherited engine clarifications" page), so it already matches engine 0001.20261128T1215Z, including the prelude as core. The `rc2` book is the working copy: from e01212f it is written against lore serial 0002, so it belongs to a later product edition or serial, not this one |
| 0002.20261205T0126Z | Product serial 0002 opened by John, promoting the working copy: engine pin Docket 0002.20261205T0126Z, lore pin 0002.20261205T0126Z. The book adds the TOWS monograph errata QA-04 and QA-05 and prints both parent versions in its credits |
| 0002.20261205T0204Z | Engine pin moved to Docket 0002.20261205T0204Z (FLOW-BACK F: no income cap, a Ratings flag in place of point tokens, Seal without its bonus, a revealed Plan stays revealed, three live programs as the teaching game). Lore pin unchanged at 0002.20261205T0126Z. Rulebook, quick reference, rulings, lookup, rules desk, glossary, learn-to-play, first broadcast and web table follow; no card text changes. Built as `tows-card-0002-20261205T0204Z` |
| 0002.20261205T0415Z | Engine pin moved to Docket 0002.20261205T0415Z (FLOW-BACK G: the four layers, the invariants list, card exceptions bounded to the card, the constants register, game-data bounds, variants as table options). No change to play. Every TOWS card was checked against the invariants first and none breaks one, so no card data changes (see ENGINE-CONFORMANCE.md). The Rulebook gains *Cards and the rules* and says the live count is the table's choice. Lore pin unchanged at 0002.20261205T0126Z. Built as `tows-card-0002-20261205T0415Z` |
| 0002.20261205T0830Z | Engine pin moved to Docket 0002.20261205T0830Z, an errata version from the mechanical conformance review (see CHANGES.md). Worked examples restaged as arranged positions legal under 0002; the sample opening is named as a five-program game; no mulligan and the copy limit are stated. No change to play and no card data changes. Lore pin unchanged at 0002.20261205T0126Z. Built as `tows-card-0002-20261205T0830Z` |
| 0002.20261205T1900Z | Engine pin moved to Docket 0002.20261205T1900Z: PP-12 drops an unreachable hidden-target sentence. TOWS Clear Out already states the legal targets. No gameplay or card-data change. Rebuilt with the new parent pin; lore remains 0002.20261205T0126Z. |

## Editions

| Edition | What it is | Parents |
|---|---|---|
| 0001.20261128T1434Z | The authoritative typeset *Comprehensive Rulebook* (106 pages), issued by John. PDF SHA-256 `b098e99f6c96c2fb4c05712178e24d0e5b81ce2845a01b78f1dfcf15fe9a1fb6`; the PDF was never in the repository, and its text extract is in git history (`git show c62cd31:releases/tows-card/0001/TOWS-Comprehensive-Rulebook-0001.20261128T1434Z.text-extract.txt`). Its name under the current rule is `tows-card-0001-20261128T1434Z` | Engine 0001.20261128T1215Z, lore 0001 at version 0001.20261128T1120Z, game text `rc2` 5dd1447 |

Lore serial 0001 was later cut at version 0001.20261128T1154Z. This edition names the earlier version 0001.20261128T1120Z, as printed; the edition is not changed after the fact.

## Known gap

Neither engine serial 0001 nor serial 0002 has a formal specification yet. The authority order puts a formal specification above the engine rules; until a TLA+ model of the product's engine serial exists, the engine rules are the top authority for this product's mechanics.

## Cutting a new product serial

A new product serial is cut when John decides, usually when the game moves to a new engine or lore serial or the game book is released again. Updates to the game book between releases are tracked as versions of the current product serial, written `0001.<UTC time>`.
