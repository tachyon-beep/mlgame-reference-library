# Bellweather Basin World Guide · serial register

A serial is a formal release of the [setting bible](setting-bible.md). Serials are cut on purpose, never automatically. Between releases, each update to the bible is tracked as a timestamped version of the current serial, written `<serial>.<UTC time>`.

A game book names the lore version and the engine version it was built from, and it is authoritative only for that pairing. A game book is never authoritative by itself.

## Naming

Built files are named `bellweather-basin-<serial>-<UTC time>-<part>` (John, 4 December 2026); the time stands in for a version. The current World Guide is `bellweather-basin-0002-20261205T0126Z-world-guide.pdf`, built from version 0002.20261205T0126Z. The manuscript keeps its plain name, `setting-bible.md`.

## Serials

| Serial | Released | What it is |
|---|---|---|
| 0001 | 28 November 2026, cut by John. It is version 0001.20261128T1154Z: commit d040230 on `rc2`, SHA-256 `e3bd741f4221b4c26c6a44df3c7c20e1a50008ce3d897acf05a287e0936f9225` | The first official Bellweather Basin setting bible: the setting text, chapter 8 "The Basin in detail", the open hooks and the formal invariants list |
| 0002 | 1 December 2026; open (John, 5 December 2026: promoted into, not closed) | Revised shared lore, now published as the World Guide and the subordinate Card Game Setting Guide |

## Versions of serial 0002

Serial 0002 stays open (John, 5 December 2026: "we aren't closing 0002, just promoting into it"). Each change is a new 0002 version.

| Version | Change | Built files | Used by |
|---|---|---|---|
| 0002.20261130T1456Z | First 0002 printing of the World Guide (manuscript as of `dfe0134`) | [world guide](https://github.com/tachyon-beep/mlgame-reference-library/blob/9e0beacce6484c3565d25211123667549b5958a6/settings/bellweather-basin/bellweather-basin-0002-20261130T1456Z-world-guide.pdf) | TOWS builds up to tows-card-0001-20261205T0119Z |
| 0002.20261205T0126Z | Promoted as the current 0002 version (John, 5 December 2026; commit `38345d6`; manuscript SHA-256 `c9d11276bdec6585876eeca50928b7eb4a2730e27125d68c253d9e23a7a8f5a5`). The manuscript gains this version line; no setting text changes since 0002.20261130T1456Z apart from the writer's note restored on 30 November at 16:09 UTC (`bc3d5cb`), which the World Guide does not print | [bellweather-basin-0002-20261205T0126Z-world-guide.pdf](bellweather-basin-0002-20261205T0126Z-world-guide.pdf) | The One Who Stayed product serial 0002: tows-card-0002-20261205T0126Z on Docket 0002.20261205T0126Z, then tows-card-0002-20261205T0204Z on Docket 0002.20261205T0204Z |

## Changes in serial 0002

Page references in the four editorial entries below refer to the first serial 0002 printings, saved in commit `f4fca80`.

- **Mara and Jo’s letter (pp. 3–4, 8–10, 14–15).** The opening now tells the reader that Mara grew up believing Jo read her letter and chose silence. The station took up a promise Mara asked for. Jo never received the request.
- **Mara’s shift (p. 27).** Mara still lives in Bellweather and opens the bakery in Alder Landing at five. Bellweather’s bakery and its bread round have closed.
- **Sam and Travis (pp. 27–29).** Sam wants to get a hot supper to someone who once fed them. Travis wants to honor her request for privacy. Their kitchen scene leaves the telephone between them.
- **The night driver (pp. 45–46).** The scene ends with the announcer writing another call from the van onto tomorrow’s sheet. The next scene opens on the empty shop window. The stages of the station’s growth remain in the reference tables.

Manuscript SHA-256 for the first printing was `b44909ba2f674ddaa21f43f8dd6f80ac8de70ef67b84ace75850d9656b3179d4`.

### Documentation hierarchy · 1 December 2026

The former Setting Bible is now [Bellweather Basin: World Guide](https://github.com/tachyon-beep/mlgame-reference-library/blob/9e0beacce6484c3565d25211123667549b5958a6/settings/bellweather-basin/bellweather-basin-0002-20261130T1456Z-world-guide.pdf). The former Setting Companion is now [The One Who Stayed: Card Game Setting Guide](https://github.com/tachyon-beep/mlgame-reference-library/blob/9e0beacce6484c3565d25211123667549b5958a6/games/tows-card/print-and-play/tows-card-0001-20261205T0119Z-setting-guide.pdf). The card guide carries the shared premise and crew into the programs, outcomes and design notes for this game. The full histories and possible futures belong to the World Guide. Both guides retain lore serial 0002. The world manuscript for this printing has SHA-256 `c31d9b397384643b97329bcf5f43ed1052fadb2d3733c09455142f2e88ab5bbd`.

### Content retention check · 1 December 2026

The [archived 93-page Setting Companion](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/tows-card/print-and-play/old-versions/TOWS-Setting-Companion.pdf) matches the first serial 0002 printing in Git (`f4fca80`) byte for byte. The comparison used that printing and the two guides published in `dfe0134`. Page numbers below are PDF pages. Some sections share a page.

| Material in the archived Companion | Old pages | Where to find it now |
|---|---|---|
| Introduction, Channel 47, the stakes, the crew, four towns, one possible future, reference and detailed lore | 2–74 | World Guide, pp. 2–74. The Card Game Setting Guide also gives the premise and crew on pp. 2–7. |
| The card game, scores, worked evenings and story-to-rules terminology | 75–84 | Card Game Setting Guide, pp. 8–20 |
| Open setting questions and writer’s design notes | 85–88 | World Guide, pp. 75–78 |
| Tone calibration, program endings, opening nights, desk factions and fixtures | 88–93 | Card Game Setting Guide, pp. 21–25 |
| Credits | 93 | World Guide, p. 78, and Card Game Setting Guide, pp. 25–26 |

The comparison matched the old build’s 24 tables in full, including their headers and all 212 data rows in order. All 12 lists, the standalone quotation and the 17 interior plate captions matched. A separate image comparison found all 18 original illustrations, including the cover, in the new pair. The card guide also includes four illustrations from the existing art library.

Of the old build’s 303 prose paragraphs and 76 headings, 302 paragraphs and 75 headings matched after allowing for the parent book’s new name, quotation typography and heading markup. The remaining heading, “The card game,” and its introductory paragraph became the opening of the standalone card guide. The game chapter and game-specific appendix were also checked against the card guide alone.

A separate check of all 3,663 extracted body-text lines in the old PDF found 18 differences. Six lines came from the rewritten opening paragraph, six from the renamed World Guide, and six from scenario headings printed with literal Markdown marks in the old edition. This count excludes the cover, contents listing and running folios.

The source comparison also caught a shortened writer’s note before “Start here.” Its original wording about settings for any game and the value of knowing “a street, a name or an ordinary Tuesday” has been restored to the editable world manuscript. Both guides’ complete typesetting inputs matched their published versions after that restoration. The restored manuscript’s SHA-256 is `b7435cc5a193b4b843ccd34eff1fe0f506fcfc37a3c6142cd578d9332266c761`.

## Versions of serial 0001

The versions up to 0001.20261128T1154Z led to the release. Any later row is an update made after it, still under serial 0001 until a new serial is cut.

| Version | Commit on `rc2` | SHA-256 of `setting-bible.md` | What changed |
|---|---|---|---|
| 0001.20261128T1120Z | bb5aca3 | `bb82059934fe409c9c6232bb65b4cc60ac1d74101ec8fa7320684b82f6b522ef` | First tracked version |
| 0001.20261128T1138Z | 85c9885 | `0a42d5ca6208f967255ad9f5dea2f5c8f08816250f67bc467606796117510faf` | RC2-18: every standing setting fact the card game prints, captured in chapter 8 (five new sections); conflicts listed in games/tows-card/rc2/lore-audit-2026-11-28.md |
| 0001.20261128T1141Z | d6e23eb | `4f107163ab09612cac9fc037326cff8d8e5f9a0a342d68c6ec2fcacf74fc7836` | RC2-21: rulings on the capture audit (no hands outside its own building, station money, placements corrected to match print, four open hooks, two writer notes). The bible and Setting Companion PDFs await a rebuild from this version |
| 0001.20261128T1144Z | 384c057 | `e537049c16e392993d6f503e47a99656bf3264554b16c902735b61caab28c341` | RC2-21 revised by John: the station runs on favors (new paragraph and invariant); station money is kept for form and its own bills are always paid |
| 0001.20261128T1145Z | 35c3f46 | `6e5d1398f5c44147fecad26fe83fe67b050bf1b75c3d0bc632f03021aa0cd129` | RC2-21: the pledge board tracks obligation (the Ledger); Booking's sheet tracks participation and attendance |
| 0001.20261128T1148Z | 0de8959 | `70332539d09d4cdc269f5e7995b65e3d5c9661491662775e611039501c12d9ca` | RC2-21: the station pays outside suppliers in full and seldom collects what the Basin owes it; accounts run on |
| 0001.20261128T1149Z | 8bbaa7a | `990fa8b1e3569b98e804c4759d60612fd4d6d09941538b73dd819ece7f642664` | RC2-21: what a sponsor brings (goods for a circle, and the on-air credit), and what is lost when one pulls out |
| 0001.20261128T1150Z | 679e68c | `8858e8e4776b8d97c18cf0216e686d5f384b43b86b5d7cb3d5036e59f6491a3f` | Wording pass on the favors and money passages; no facts changed |
| 0001.20261128T1153Z | d26ebb3 | `02ccb724acbb2d30a639a2d9909f8aeda80acd32d5a90c9a894dfd7da6e50b79` | RC2-21: why debts are never called in (the person who owes always answers, and grants the next small ask) |
| 0001.20261128T1154Z | d040230 | `e3bd741f4221b4c26c6a44df3c7c20e1a50008ce3d897acf05a287e0936f9225` | RC2-21: the open account as the pattern of the station's dealings with everybody |

Add a row for each pushed update to the bible: the UTC time of the commit, its short hash, the file's hash and one line on what changed.

## Games built on this setting

| Game | Lore version | Engine serial |
|---|---|---|
| The One Who Stayed card game, product serial 0002 (tows-card-0002-20261205T0415Z) | 0002.20261205T0126Z | Docket 0002.20261205T0415Z (see `engines/card/rules/SERIALS.md`) |
| The One Who Stayed card game, product serial 0001 (typeset edition 0001.20261128T1434Z) | 0001 as released (0001.20261128T1154Z) | Docket 0001.20261128T1215Z |

## Cutting a new serial

A new serial (0002, and so on) is a decision, taken when the setting is formally released again. A game stays on the version it was built from until it has been read against a later one.
