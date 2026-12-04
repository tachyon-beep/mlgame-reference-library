# Releases

This folder lists the authoritative edition of each released engine and game, as John designated them on 4 December 2026. Working copies live in the engine and game folders and on their lane branches; when a working copy and an edition listed here differ, the edition listed here is the one in force until John designates a newer one.

Authority order is unchanged (ADR-0001): a formal specification, when one exists, outranks the clean engine rules, which outrank a game book. A game book counts only for its own pairing, through its two parent serials.

| Release | Authoritative edition | Where the files are | SHA-256 |
|---|---|---|---|
| **Docket** card engine, serial 0001 | Version 0001.20261128T1215Z | [docket/0001/](docket/0001/): typeset PDF, rules manuscript, serial register | PDF `f78ec954a575d44198443d2819e9dfd415cd026c7f5645b1b96c78428b1f76f6` · manuscript `184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9` · register `c62b4733cf1eca76cbc3411d77ad1fff16ceaa422cfe82b5949767e883f07ac3` |
| ***The One Who Stayed*** card game, product 0001 | Typeset edition 0001.20261128T1434Z (Docket 0001.20261128T1215Z + Bellweather Basin lore 0001.20261128T1120Z + RC2 game text at `rc2` 5dd1447) | [tows-card/0001/](tows-card/0001/README.md): text of the book as supplied. **The PDF itself is still to be added** | Supplied PDF (not yet in the repository) `b098e99f6c96c2fb4c05712178e24d0e5b81ce2845a01b78f1dfcf15fe9a1fb6` |
| ***Sentence First*** (Alice) card game, 0001 | Player's manuscript 0001.20261204T1545Z: manuscript 0001.20261202T1739Z with its ten AI-generated plates removed, Tenniel engravings only (Alice stock 0001.20261202T1153Z + Docket 0001.20261128T1215Z) | [Manual PDF](../games/sentence-first-card/releases/Sentence-First-Manual-0001.20261204T1545Z.pdf), [cards and tracker PDF](../games/sentence-first-card/releases/Sentence-First-Cards-0001.20261204T1545Z.pdf), [manuscript](../games/sentence-first-card/alice/manual/Sentence-First-Manual-0001.20261204T1545Z.md) | Manual `8a5182f7e38df7d80ceed075711906527f14dfc1877ca78007eedc38d2af36f2` · cards `f35068b7f5018e1bc22faa6c061bf7538598b3dcc011f5247f4360ca5101fb1b` |

The checksums of every file in this folder and of the Sentence First release files are in [SHA256SUMS](SHA256SUMS). Run `sha256sum -c releases/SHA256SUMS` from the repository root.

## Settings

The Bellweather Basin setting bible is released on its own serial line; its register is `settings/bellweather-basin/SERIALS.md` on the `rc2` branch (lore serial 0001 cut 28 November 2026; serial 0002 merged to `rc2` on 1 December 2026). Sentence First draws directly on Carroll's 1865 text and Tenniel's illustrations; it has no separate setting bible yet.

## Outside reviews of these editions

Two independent investigations audit the editions above. They are reviews, not authorities. They are filed with the other outside reviews in [docs/reviews/](../docs/reviews/README.md).
