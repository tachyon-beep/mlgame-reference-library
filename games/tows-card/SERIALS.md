# The One Who Stayed card game: product serial register

A product is one game: one engine serial paired with one lore serial, and the game book that joins them. A product serial is a formal release, cut by John's decision. The game book is authoritative only for its pairing, and only through its two parents; it is never authoritative on its own.

## Product serials

| Product serial | Cut | Engine parent | Lore parent | Game book |
|---|---|---|---|---|
| **0001** | 28 November 2026 (John) | [Card engine rules](../../engines/card/rules/card-engine-rules.md) serial 0001, version 0001.20261128T1215Z (`card-engine-rules.md` SHA-256 `184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9`) | [Bellweather Basin setting bible](../../settings/bellweather-basin/setting-bible.md) lore serial 0001, version 0001.20261128T1120Z (`setting-bible.md` SHA-256 `bb82059934fe409c9c6232bb65b4cc60ac1d74101ec8fa7320684b82f6b522ef`) | TOWS RC2 card rules on `rc2` at 146cc49 (`playtest/rulebook.md` SHA-256 `692fb2575ba4622916bcd217009ad07faa3b540b7bfb5abe3169eed63a846317`), with `rulings.md`, `lookup.md`, `directory.md`, `decks.md`, `prelude.md` and `programmes.md` |

Product 0001 is the first complete product in the Machine Learning - Game Reference Library: a game whose engine and setting are both released serials. How the TOWS terms map to the engine is in [ENGINE-CONFORMANCE.md](ENGINE-CONFORMANCE.md).

## Versions and errata

Testing and formal verification will find wording mistakes where the game book and engine 0001 disagree. Each fix is an erratum under the engine register's [errata procedure](../../engines/card/rules/SERIALS.md#errata): the engine rules and this book are corrected in the same change, and a version row is added here. Errata never need a new product serial.

| Version | Change |
|---|---|
| 0001.20261128T1123Z | Product serial 0001 cut on engine version 0001.20261128T1123Z |
| 0001.20261128T1132Z | Engine pin moved to 0001.20261128T1132Z (the errata rule, wording only). No change to the game book |
| 0001.20261128T1158Z | Engine pin moved to 0001.20261128T1158Z (version stamp for the typeset edition, no rule change). No change to the game book |
| 0001.20261128T1201Z | Engine pin moved to 0001.20261128T1201Z (erratum; no change to TOWS play, since every TOWS specialist has an anchor and TOWS already words CH-04 without "cancelled"). Book alignment of hand privacy and the prelude refresh wording is with the RC2 lane |
| 0001.20261128T1211Z | Engine pin moved to 0001.20261128T1211Z (roles not seats; prologue core). TOWS already plays its prelude, so no change to the game book |
| 0001.20261128T1215Z | Engine pin moved to 0001.20261128T1215Z (engine named Docket; Stand Down works in the reserve). The book's Stand Down wording is with the RC2 lane |
| 0001.20261204T0907Z | Game book pin moved to `rc2` 146cc49 (RC2-23): the book takes the engine errata (Stand Down on standby; prelude Dawn raises effort every Night). The book now matches engine 0001.20261128T1215Z |

## Known gap

Engine serial 0001 has no formal specification yet. The authority order puts a formal specification above the engine rules; until a TLA+ model of serial 0001 exists, the engine rules are the top authority for this product's mechanics.

## Cutting a new product serial

A new product serial is cut when John decides, usually when the game moves to a new engine or lore serial or the game book is released again. Updates to the game book between releases are tracked as versions of the current product serial, written `0001.<UTC time>`.
