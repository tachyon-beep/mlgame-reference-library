# The setting book for the card game

The Lore Guide manuscript is retired. The world now has one source:
`settings/bellweather-basin/setting-bible.md`. Change the world there.

- `card-game-chapter.md` joins that setting to the card game: who the two players are, what a
  point means, what the cards stand for. It belongs to the game, and it never creates a rule;
  the Comprehensive Rulebook is authoritative for how to play.
- `TOWS-Lore-Guide.pdf` keeps its file name for the publication pipeline. It is now the setting
  bible with the card-game chapter bound in as chapter 8, typeset with the manual's design system.
  `edition/publish.py` copies it into the kit folder as is.

This is the game's companion volume (John, 28 November 2026): the game keeps its full setting,
and there is still only one setting manuscript. To rebuild the PDF, run `tools/bind.py`, then
`tools/prep.py` and `tools/md2book.py` on its output, then the manual's `build_pdf.mjs`. `tools/base.json` is the base book file that `md2book.py` takes as its second argument.

Where the bible and the Rulebook differ on a shared fact, the bible is canon and the Rulebook is
corrected at its next revision. The last Lore Guide manuscript is on `main` and in this branch's history.
