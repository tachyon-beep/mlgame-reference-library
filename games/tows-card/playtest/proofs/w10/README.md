# Dead Carrier · World deck sheet 2

Print the [A4 sheet](W10-World-sheet-2-A4.pdf) or the [US Letter sheet](W10-World-sheet-2-Letter.pdf) at actual size. Each single-page PDF replaces page 2 of the corresponding RC2 kit’s `03-World-deck.pdf`. Both copies of W10 are in the top row, at the left and centre. This is a candidate proof for the full-slot Rerun ruling. [Companion Docket draft](https://github.com/tachyon-beep/sentence-first/pull/1)

The proof used the production kit’s `cards.deck_pages()` and `cut_pdf` with XeLaTeX (TeX Live 2022) and DejaVu Sans. To regenerate the complete World sheets, run the following from `games/tows-card/edition` with the edition’s Python and TeX dependencies installed. Page 2 of each output is the proof.

```sh
python3 - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import build_kit as kit

world = kit.cards.deck_pages()[1]
with TemporaryDirectory() as work:
    for paper in ("a4", "letter"):
        kit.cut_pdf(world, Path.cwd() / f"World-{paper}.pdf", paper, Path(work))
PY
```

Both output sizes were rendered and visually inspected. Each W10 contains the complete stock text, the 2-Supply price and the flavour line. The rules text measures 9.93 pt. The closest text bounding box sits 1.98 mm inside the cut line. The seven neighbouring card interiors and the other four World deck pages matched renders from RC2. XeLaTeX reported no overfull boxes, missing glyphs or font substitutions. Physical printer alignment remains untested.

The source game and Bellweather Basin setting are by the Machine Learning – Game Reference Library project. This proof modifies the W10 Rerun text. The source deck supplies the existing names, rules and flavour. [Source deck](../../decks.md) · [Project licensing](../../../../../LICENSING.md) · [Embedded DejaVu font notices](Font-notices.txt)
