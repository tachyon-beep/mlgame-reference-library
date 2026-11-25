# The One Who Stayed — master manual source

Everything that makes the 91-page r10 master manual, and the design system it is set in. Unpacked and installed, the two commands below reproduce the two delivered PDFs: rebuilt from a clean copy of this package, all 91 pages came out with the same text, the same pagination and no differing pixel.

```
npm run manual          ->  manual/out/The-One-Who-Stayed-r10-Master-Manual.pdf         (paper ground)
npm run manual:print    ->  manual/out/The-One-Who-Stayed-r10-Master-Manual-print.pdf   (white ground)
```

## Setup

Node 20 or later, Python 3.10 or later.

```
npm install
npx playwright install chromium
pip install -r requirements.txt
```

`playwright` is pinned to 1.63.0 on purpose. It brings Chromium 158, and the pagination was fitted against that engine. A different Chromium may move a line across a page boundary; the build still works, but check the result (see Checks).

On Windows the build calls `python`; elsewhere `python3`. Set `PYTHON` to override.

The two text checks also need Poppler (`pdftotext`, `pdftoppm`) on the path. The build itself does not.

## The entry point

The manual is one web page printed by Chromium.

| File | What it is |
|---|---|
| `manual/book.json` | The content: every chapter, card, slip, programme, plate and index entry. No layout. |
| `manual/manual.js` | The assembler. Renders `book.json` with the design system's components (`window.TOWS`): cover, contents, chapters, card grids, programme pages, the three diagrams. |
| `manual/manual.css` | Page-level layout only: cover, columns, grids, programme page, page breaks. Type, colour and spacing all come from the design system. |
| `manual/build_pdf.mjs` | The export. Writes `manual/manual.html`, prints it, resolves page numbers, prints again. Holds the `@page` rules (size, margins, running heads and feet). |
| `manual/plates/` | The 25 plates at 1280px, as printed. |
| `design-system/` | The design system exactly as published: `tokens.json`, fonts, `components/` (sources in `src/`, built `bundle.js`, hand-written `bundle.css`), assets. |
| `build/tokens.css` | Generated from `design-system/tokens.json` by `tools/tokens.mjs`. `npm run manual` makes it. |

`manual/manual.html` is generated and can be opened straight from disk in Chrome to inspect the page with dev tools (set print media emulation).

### How the export works

Page numbers in the contents, the indexes and every “p. 12” in the text cannot be known before layout. So the build runs in passes: each pass prints a PDF with a hidden probe page that links to every anchor, `manual/pagemap.py` reads back which page each link lands on, and the numbers go into the next pass. It stops when nothing moves (two passes here) and prints once more without the probe. The final PDF has a bookmark outline and 330 working internal links.

`--white` swaps the paper ground for white and changes nothing else.

To iterate on one chapter without the full build (after `npm run manual` or `npm run tokens` has made `build/tokens.css`; page numbers come from the last full build):

```
ONLY=bellweather node manual/build_pdf.mjs      ->  manual/out/debug.pdf  (one pass; chapter ids are in book.json)
CSS='.prog { gap: 4px }' ONLY=programme-reference node manual/build_pdf.mjs
```

(PowerShell: `$env:ONLY='bellweather'; node manual/build_pdf.mjs`.)

## Where the content comes from

`book.json` was imported from the r10 illustrated rules PDF in three stages. The PDF is in `content/source/`.

```
python content/extract.py       rules PDF            ->  content/items.json    every line, box, table and figure, in reading order
python content/structure.py     items.json           ->  content/blocks.json   paragraphs, lists, tables, cards, programmes
python content/build_book.py    blocks.json          ->  manual/book.json      chapters, anchors, page references, plates placed
python content/make_plates.py   art originals        ->  manual/plates/        1280px JPEGs
```

Run from a clean copy, these reproduce the shipped `items.json`, `blocks.json`, `book.json` and plates byte for byte.

Supporting text: `content/art.txt` is `pdftotext -layout` of the art library (title, source and licence per plate). `content/bible.txt` and `content/vocab-r10-lore-review.txt` are `pdftotext -layout` of the concept bible and the earlier lore-review rules; they are only used as vocabulary when rejoining words hyphenated at line ends.

Editorial decisions are all in `content/build_book.py` and are easy to find:

- `EXTRA_LORE`, `EXTRA_PROG`: where the 11 plates the rules did not place now go.
- `BIBLE_CAPS`: the three captions taken from the concept bible.
- the `fresh` list: which sections open a new page.
- `p['spread']`: which programmes take two pages (P05, P15, P24).
- the credits additions: the Plates table and the colophon paragraph.

## Carrying new edits in

There are three routes. Which one fits depends on where your latest edits live.

**1. Edits to wording only.** Edit `manual/book.json` and run `npm run manual`. Text fields are plain strings or small HTML (`<strong>`, `<em>`, page-reference links). Do not then re-run `content/build_book.py`: it regenerates `book.json` and would overwrite hand edits.

**2. A new export of the illustrated rules PDF from the same generator.** Put it in `content/source/` in place of the r10 file (or set `TOWS_RULES_PDF`) and run the three stages. This works as long as the PDF keeps the r10 typesetting. The importer is keyed to it in these places, and it fails with an assertion rather than guessing when something no longer matches:

- `classify()` in `extract.py` recognises headings, card boxes, programme tables and captions by font, size and colour (DejaVu Serif, Sans and Sans Mono at the sizes the r10 PDF uses; the constants are in that function).
- Tables are found from horizontal rules of 0.8pt and 0.5pt.
- `build_book.py` uses source page numbers in three places (`pg == 53`, `pg == 16`, `pg == 22`) and expects the card type lines to read “Tool.”, “Day.”, “Power.”, “Broadcast.”.
- Page-reference linking (`REF`) knows the phrases the rules use (“Night, p. 11”, “RD-5, p. 23”, and so on). A new phrase is reported under `refs missed` and left as plain text.
- `structure.py` prints any hyphenated line end it could not resolve. For r10 there are three, all joined correctly.

After an import, run `python check/verify2.py`. It compares the words in `book.json` with the words in the PDF, chapter by chapter.

**3. Emit `book.json` directly from whatever generates the rules.** This is the durable route if the rules have a structured source. The importer only exists because the PDF was the only form of the text available here. The shape to produce is below.

## book.json

```
meta        { title, subtitle, date, rev }
chapters[]  { id, title, running, layout: 'lore' | 'rules' | 'reference' | 'programmes', blocks[] }
cards       { crew[], world[] }
programmes[]
plates      { n: { n, title, source, by, licence, file } }
index[]     { label, code, a }            a = the anchor id the entry points at
```

Blocks, by `t`:

| `t` | Fields |
|---|---|
| `h2` | `id`, `text`, optional `code` (“RP-1”), `major` (heavier rule), `fresh` (opens a page) |
| `h3` | `id`, `text`, optional `kicker` |
| `p`, `quote` | `html`, optional `id` |
| `ul`, `ol` | `items[] { html, id?, n? }` |
| `table` | `head[]`, `rows[][]` (cells are HTML), optional `wide`, `figures` |
| `plate` | `plate { n, title, caption, size: 'wide' | 'side' | 'tall', file }` |
| `diagram` | `which: 'card-and-panel' | 'table-plan' | 'cue-sheet'`, plus the diagram's text |
| `cards` | `items[]` of cards |
| `friends`, `powers`, `specialists`, `holdings` | `items[]` of pieces |
| `programme` | one programme (also listed in `programmes[]`) |
| `proglist`, `index` | no fields: the programme list and the name index, built from `programmes[]` and `index[]` |

A card: `seat`, `id`, `title`, `cost`, `type`, `copies`, `revision`, `flavour`, then by type `gives` (“Wi2”), `text`, `rows[] { label, text | clauses }`, `keywords`.

A piece: `kind`, `id`, `name`, `faction`, `flavour`, `anchor` (“Si2 + Me1”), `anchor_id`, then by kind `intervention` and `drive`; `move`, `pay` and `effect`; `hire` and `helper`; or for a friend `capabilities` and `line`.

A programme: `id`, `title`, `tier`, `faction`, `final`, `hold`, `tightFrom`, `secure`, `conclusion`, `arrivals`, `reward`, `rows[] { approach[], undertaking[], securing[] }` in route notation (“★ A: Vo1 + Me1”, “B†: Ha1”), `effects { position: text }`, `intro[]`, `meta`, `faction_text`, `arrivals_text`, `endings[] { kind: 'secure' | 'salvage' | 'conclusion', label, text }`, `notes[]`, `plates[]`, `spread`.

A page reference inside any HTML is written `<a class="pref" href="#ANCHOR">p.&nbsp;<span class="pn" data-a="ANCHOR">00</span></a>`. The build fills the number. Any element `id` is a valid anchor.

Fields named `src`, `source_text`, `caps_text`, `anchor_text` and `full` record the source page or wording. Only `check/verify2.py` reads them.

## Changing the layout

| To change | Edit |
|---|---|
| Page size, margins, running heads and feet | `pageCss` in `manual/build_pdf.mjs` |
| Cover, columns, grids, programme page, page breaks | `manual/manual.css` |
| What a chapter, card grid or programme page is made of | `manual/manual.js` |
| A component (card, slip, panel, plate, endings, index) | `design-system/components/src/*.jsx`, then `npm run bundle`; its styles are in `design-system/components/bundle.css` |
| A colour, type style or size | `design-system/tokens.json` (`npm run manual` recompiles it) |

A rebuilt `bundle.js` differs from the published one only in the path comments esbuild leaves in it.

`npm run previews` rewrites each component's `preview.html` from `tools/previews.mjs`. `npm run check:previews` renders every preview in both themes and audits contrast. The previews refer to uploaded plates as `/_blob/<id>`; `tools/blobs.json` maps those ids to the local files.

## Checks

Run these after any change to content or layout.

```
node check/overflow.mjs                 must print "n": 0
python check/verify2.py                 words in book.json against the source PDF, chapter by chapter
python check/verify.py                  words in the finished PDF against the source PDF
bash check/sheets.sh manual/out/The-One-Who-Stayed-r10-Master-Manual.pdf 58 4 2 sheet     contact sheets, 8 pages each
```

`sheets.sh` is a bash script (Git Bash or WSL on Windows) and needs `pdftoppm` and Pillow.

The build itself reports `clipped:` (any card or panel whose text does not fit; must be `none`) and `taller than life size:` (slips that grew to hold their text).

For r10, `verify2.py` reports 36,011 source words and 70 discrepancies. All 70 are accounted for: table headers the source repeats on continuation pages, single digits its filter takes for folios, three hyphenation tokens, and the credits paragraph and Plates table added here.

## Things that will bite

- **Anything wider than the page shrinks the whole book.** Chromium scales the entire document down to fit, so one overflowing element makes every card a few percent small and re-flows every page. `check/overflow.mjs` is the test. A sudden drop in page count is the symptom.
- **Cards, slips and panels are life size and are never shrunk.** Cards print at 90% and slips at 95% in the reference grids; the panel on a programme page is at 100%. Text that does not fit makes a slip taller (`grow`).
- **A programme page holds 964px (255mm).** `check/measure.mjs` prints the height of each. P05, P15 and P24 exceed it and are flagged `spread`, which starts their endings on a second page.
- **A flex column counts trailing margins.** `.prog` is a flex column, so a bottom margin on its last child can push an empty page. Keep the last child's margin at zero.
- **Two glyphs fall back to a system font.** The arrow → (five times) and one † are not covered by the project's fonts at the weight used. A machine with a different fallback font could set those lines a little differently.
- **`manual/manual.html` reflects the last run**, including an `ONLY=` run. Rebuild before running `check/overflow.mjs`.

## Licences

Fonts: Newsreader, Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono, SIL Open Font License 1.1 (`design-system/fonts/LICENSE.txt`). React 18.3.1, MIT (`design-system/components/lib/`). Plates, rules text and lore: The One Who Stayed project, under the licences stated in the manual's credits.
