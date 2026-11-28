# The One Who Stayed card game: product serial register

A product is one game: one engine serial paired with one lore serial, and the game book that joins them. A product serial is a formal release, cut by John's decision. The game book is authoritative only for its pairing, and only through its two parents; it is never authoritative on its own.

## Product serials

| Product serial | Cut | Engine parent | Lore parent | Game book |
|---|---|---|---|---|
| **0001** | 28 November 2026 (John) | [Card engine rules](../../engines/card/rules/card-engine-rules.md) serial 0001, version 0001.20261128T1123Z (`card-engine-rules.md` SHA-256 `e44da3ab8681eb154aa8bbdb664b5b457866abb615bed2d02ae01a4db7c0222a`) | [Bellweather Basin setting bible](../../settings/bellweather-basin/setting-bible.md) lore serial 0001, version 0001.20261128T1120Z (`setting-bible.md` SHA-256 `bb82059934fe409c9c6232bb65b4cc60ac1d74101ec8fa7320684b82f6b522ef`) | TOWS RC2 card rules on `rc2` at 5dd1447 (`playtest/rulebook.md` SHA-256 `3bd8665ae6ed39851dabe17f780f2206dc84825c7cf26d662b8009eadd78d6b1`), with `rulings.md`, `lookup.md`, `directory.md`, `decks.md`, `prelude.md` and `programmes.md` |

Product 0001 is the first complete product in the Machine Learning - Game Reference Library: a game whose engine and setting are both released serials. How the TOWS terms map to the engine is in [ENGINE-CONFORMANCE.md](ENGINE-CONFORMANCE.md).

## Known gap

Engine serial 0001 has no formal specification yet. The authority order puts a formal specification above the engine rules; until a TLA+ model of serial 0001 exists, the engine rules are the top authority for this product's mechanics.

## Cutting a new product serial

A new product serial is cut when John decides, usually when the game moves to a new engine or lore serial or the game book is released again. Updates to the game book between releases are tracked as versions of the current product serial, written `0001.<UTC time>`.
