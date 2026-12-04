# Night Over Wernford releases

Read [../../README.md](../../README.md) first. Release bundles that carried Wernford material, kept as published.

## 2026-11-26

The release collection from the separate `ml-card-game-release` repository (one commit, `3c9170d`), imported with its history in S6 and split by licence:

| Path in `2026-11-26/` | Kind | Where the file really is |
|---|---|---|
| `README.md`, `LICENSING.md`, `SHA256SUMS` | Original release text, unchanged. They name Wernford, so they live here | here |
| `wernford/Night-Over-Wernford-r6-Letter.zip`, `wernford/CREDITS.txt` | The r6 US Letter print kit (CC BY-SA 4.0) and its Ars Magica Open License credits | here |
| `research/v26.03.csv`, `research/card-source-sha256.json` | ML-clean files of the same release | **symlinks** to the byte-identical copies in `engines/card/spec/` (the library's `archive/` was removed on 4 December 2026) |
| `bellweather/The-One-Who-Stayed-Bellweather-Art-Library.pdf` | ML-clean file of the same release | removed with the library's `archive/` on 4 December 2026; in git history at `c62cd31:archive/releases/2026-11-26/bellweather/` |

The symlinks point outward only (from the wall to the clean side, never the other way), so the original README's links resolve and the full checksum file can be checked in place:

```
cd impaired/night-over-wernford/releases/2026-11-26 && sha256sum -c --ignore-missing SHA256SUMS   # 6 OK (the art library is in git history)
```

The nine PDFs inside the kit zip are byte-identical to those in `../ml_card_game/constructed-games/print-and-play/Night-Over-Wernford-2026-11-25-r6-Letter.zip`; the release zip adds `CREDITS.txt` and three font notices.
