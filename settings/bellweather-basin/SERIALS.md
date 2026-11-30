# Bellweather Basin World Guide · serial register

A serial is a formal release of the [setting bible](setting-bible.md). Serials are cut on purpose, never automatically. Between releases, each update to the bible is tracked as a timestamped version of the current serial, written `0001.<UTC time>`.

A game book names the lore version and the engine version it was built from, and it is authoritative only for that pairing. A game book is never authoritative by itself.

## Serials

| Serial | Released | What it is |
|---|---|---|
| 0001 | 28 November 2026, cut by John. It is version 0001.20261128T1154Z: commit d040230 on `rc2`, SHA-256 `e3bd741f4221b4c26c6a44df3c7c20e1a50008ce3d897acf05a287e0936f9225` | The first official Bellweather Basin setting bible: the setting text, chapter 8 "The Basin in detail", the open hooks and the formal invariants list |
| 0002 | 1 December 2026 | Revised shared lore, now published as the World Guide and the subordinate Card Game Setting Guide |

## Changes in serial 0002

Page references in the four editorial entries below refer to the first serial 0002 printings, saved in commit `f4fca80`.

- **Mara and Jo’s letter (pp. 3–4, 8–10, 14–15).** The opening now tells the reader that Mara grew up believing Jo read her letter and chose silence. The station took up a promise Mara asked for. Jo never received the request.
- **Mara’s shift (p. 27).** Mara still lives in Bellweather and opens the bakery in Alder Landing at five. Bellweather’s bakery and its bread round have closed.
- **Sam and Travis (pp. 27–29).** Sam wants to get a hot supper to someone who once fed them. Travis wants to honor her request for privacy. Their kitchen scene leaves the telephone between them.
- **The night driver (pp. 45–46).** The scene ends with the announcer writing another call from the van onto tomorrow’s sheet. The next scene opens on the empty shop window. The stages of the station’s growth remain in the reference tables.

Manuscript SHA-256 for the first printing was `b44909ba2f674ddaa21f43f8dd6f80ac8de70ef67b84ace75850d9656b3179d4`.

### Documentation hierarchy · 1 December 2026

The former Setting Bible is now [Bellweather Basin: World Guide](Bellweather-Basin-World-Guide.pdf). The former Setting Companion is now [The One Who Stayed: Card Game Setting Guide](../../games/tows-card/edition/setting-companion/TOWS-Card-Game-Setting-Guide.pdf). The card guide carries the shared premise and crew into the programs, outcomes and design notes for this game. The full histories and possible futures belong to the World Guide. Both guides retain lore serial 0002. The world manuscript for this printing has SHA-256 `c31d9b397384643b97329bcf5f43ed1052fadb2d3733c09455142f2e88ab5bbd`.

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
| The One Who Stayed card game (RC2) | 0001 as released (0001.20261128T1154Z); books rebuilt from it | Card engine rules 0001 (see `engines/card/rules/SERIALS.md`, on the `engine-rules` branch until it merges) |

## Cutting a new serial

A new serial (0002, and so on) is a decision, taken when the setting is formally released again. A game stays on the version it was built from until it has been read against a later one.
