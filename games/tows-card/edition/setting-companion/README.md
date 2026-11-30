# The One Who Stayed: Card Game Setting Guide

The [Card Game Setting Guide](TOWS-Card-Game-Setting-Guide.pdf) is for players and writers working on *The One Who Stayed*. It introduces the Basin and the six friends, then follows the Crew and World through broadcasts, scores and endings. Its parent is the [Bellweather Basin: World Guide](../../../../settings/bellweather-basin/Bellweather-Basin-World-Guide.pdf), the authority for setting facts across games. The [Comprehensive Rulebook](../../print-and-play/TOWS-Comprehensive-Rulebook-RC2.pdf) governs how to play.

## Keeping the books in step

Change shared lore in the [World Guide manuscript](../../../../settings/bellweather-basin/setting-bible.md). Change the interpretation of cards and outcomes in the [card game manuscript](card-game-chapter.md). The binder takes the premise, crew and credits directly from the world manuscript each time it builds the game guide.

For the game guide, run `tools/bind.py OUT.md`, then `tools/prep.py OUT.md PREPARED.md`. Run `tools/md2book.py PREPARED.md tools/base.json BOOK.json` and render the resulting book with the master manual’s `build_pdf.mjs`. For the World Guide, give the world manuscript directly to the preparation step and pass `"World Guide"` as the fourth argument to `md2book.py`. Both editions carry lore serial 0002. [Shared change log](../../../../settings/bellweather-basin/SERIALS.md#changes-in-serial-0002)
