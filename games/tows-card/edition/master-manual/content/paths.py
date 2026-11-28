from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
KIT = BUILD / "kit"
ITEMS = BUILD / "items.json"
BLOCKS = BUILD / "blocks.json"
BOOK = BUILD / "book.json"
PLATE_ORIGINALS = ROOT / "manual/plates"
ART_TXT = BUILD / "art.txt"
VOCAB = [*sorted((ROOT.parent.parent / 'playtest').glob('*.md')),
         *sorted(ROOT.parent.glob('*.md')), ROOT.parent / 'setting-companion' / 'card-game-chapter.md',
         ROOT.parents[3] / 'settings' / 'bellweather-basin' / 'setting-bible.md']


def rules_pdf():
    pdf, = KIT.glob('TOWS-Comprehensive-Rulebook-*-A4.pdf')
    return str(pdf)
