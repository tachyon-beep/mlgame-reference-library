# TOWS Setting Companion

The Setting Companion is the volume read beside the Comprehensive Rulebook. It is the Bellweather
Basin setting bible in full, with the card-game chapter bound in as chapter 9. It replaced the
Lore Guide on 28 November 2026. The current illustrated edition is serial 0002, dated 1 December 2026. Its [change log](../../../../settings/bellweather-basin/SERIALS.md#changes-in-serial-0002) is shared with the Setting Bible.

The world has one source: `settings/bellweather-basin/setting-bible.md`. Change the world there.

- `card-game-chapter.md` joins that setting to the card game: who the two players are, what a
  point means, what the cards stand for. It belongs to the game, and it never creates a rule;
  the Comprehensive Rulebook is authoritative for how to play.
- `TOWS-Setting-Companion.pdf` is the illustrated edition, typeset with the manual's design
  system. `edition/publish.py` copies it into the kit folder as is.

To rebuild the PDF, run `tools/bind.py`, then `tools/prep.py` and `tools/md2book.py` on its
output, then the manual's `build_pdf.mjs`. `tools/base.json` is the base book file that
`md2book.py` takes as its second argument. To build the standalone bible, run the same pipeline on the setting manuscript, skip the binding step, and pass `"Setting Bible"` as the fourth argument to `md2book.py`.

Where the bible and the Rulebook differ on a shared fact, the bible is canon and the Rulebook is
corrected at its next revision.
