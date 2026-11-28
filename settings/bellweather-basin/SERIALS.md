# Bellweather Basin setting bible: serial register

Each tracked version of the [setting bible](setting-bible.md) gets a serial. A game book names the lore serial and the engine serial it was built from, and it is authoritative only for that pairing. A game book is never authoritative by itself.

| Serial | Date | Text | Notes | Status |
|---|---|---|---|---|
| 0001 | 28 November 2026 | `rc2` at bb5aca3, `settings/bellweather-basin/setting-bible.md` (SHA-256 `bb82059934fe409c9c6232bb65b4cc60ac1d74101ec8fa7320684b82f6b522ef`) | First tracked version: the consolidated bible with chapter 8, the open hooks and the formal invariants list. The commit and hash given are the text as first registered; they are replaced with the final ones when the lore capture audit lands and the books are rebuilt | PROVISIONAL |

## Games built on this setting

| Game | Lore serial | Engine serial |
|---|---|---|
| The One Who Stayed card game (RC2) | 0001 | Card engine rules 0001 (see `engines/card/rules/SERIALS.md`, on the `engine-rules` branch until it merges) |

## Issuing a new serial

A change that adds, removes or alters an invariant, or alters a stated fact, gets the next serial (0002, and so on). Added detail that contradicts nothing is collected and takes the next serial when the bible is next published. Wording that changes no fact keeps the serial. A game stays on the serial it was built from until it has been read against the new one.
