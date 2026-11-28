# Release of 26 November 2026 (clean part)

This folder holds the ML-clean files of the release collection published on 26 November 2026 in the separate `ml-card-game-release` repository (one commit, `3c9170d`). That repository is not changed; this is a copy with its history, imported in S6.

The original release shipped clean research data and art in the same bundle as a print kit for the walled game. The library splits them by licence:

- **Here:** the research indexes and the art library, with a checksum file that covers only them.
- **In `impaired/`:** the walled print kit, its credits, and the release's original README, LICENSING and full SHA256SUMS, all of which name the walled game. Read `impaired/README.md` before you go there. That folder also holds links back to the files here, so the original release can be checked in place.

## Files

| File | What it is | Terms (from the release's own licence table) |
|---|---|---|
| [research/v26.03.csv](research/v26.03.csv) | Index of the 1,420 numbered clauses of the Netrunner Comprehensive Rules v26.03: clause, one-based PDF page, review status and analysis identifiers | The project's contribution is CC0 1.0. The publisher keeps its rights to the rules wording |
| [research/card-source-sha256.json](research/card-source-sha256.json) | SHA-256 digests of the source JSON for 97 card identifiers at a pinned revision of the public card data, so researchers can check their own copy | CC0 1.0, as above |
| [bellweather/The-One-Who-Stayed-Bellweather-Art-Library.pdf](bellweather/The-One-Who-Stayed-Bellweather-Art-Library.pdf) | The One Who Stayed art library: 26 captioned paintings from the Channel 47 setting (the release's wording), made with AI-assisted illustration; each plate carries its credit and licence | Plates 1–3 CC0 1.0. The folio layout and the project's contributions to plates 4–26 CC BY 4.0. Credit The One Who Stayed project |
| [SHA256SUMS](SHA256SUMS) | The three lines of the release's checksum file that cover the files above, unchanged | — |

Check them from this folder with `sha256sum -c SHA256SUMS`.

## Where the live copies are

These are frozen release copies. Nothing should read them.

- The two research files are byte-identical to `engines/card/spec/coverage/v26.03.csv` and `engines/card/spec/formal/admission/card-source-sha256.json`, which are the live copies.
- The art library is byte-identical to an earlier build of `games/tows-card/print-and-play/The-One-Who-Stayed-Bellweather-Art-Library.pdf` (added 26 November, since renamed `TOWS-Art-Library.pdf` and rebuilt). The current build is in `games/tows-card/print-and-play/`.
