# The One Who Stayed · publication pipeline

This pipeline builds the TOWS Comprehensive Rulebook and the books derived from it, and publishes the document set. The reference A4 master and the white-ground printing are two renderings of the same book. [Current PDFs and play kits](../../print-and-play/README.md).

## Build from a checkout

Use Node 20 or later, Python 3.10 or later, Pandoc, Poppler, XeLaTeX, pdfLaTeX and the DejaVu fonts. On Linux, from this directory:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npx playwright install chromium
npm run release
```

The lockfile pins Playwright 1.63.0. Its Linux install resolved to Chrome Headless Shell 153.0.8010.12 during this build. Chromium needs a working browser runtime and a local loopback listener for the renderer. The release pipeline runs the two grounds sequentially because they share intermediate files.

## Where changes belong

| Change | Edit |
|---|---|
| Game rules, ordinary deals, rulings, card profiles and programme matrices | [Playtest sources](../../playtest/) |
| Opening, endings and manual text | [Edition sources](../), assembled by [build_kit.py](../build_kit.py) |
| Original art, order and attribution | [Asset register](../assets.md), [study catalogue I](../art/bellweather-studies/README.md), [study catalogue II](../art/bellweather-studies-02/README.md) |
| Book-specific plate placement, captions and chapter divisions | [Content adapter](content/build_book.py) |
| Page composition, typography and components | [Assembler](manual/manual.js), [page stylesheet](manual/manual.css), [design system](design-system/README.md) |
| Browser page geometry, running heads and resolved page numbers | [PDF exporter](manual/build_pdf.mjs) |

The source handoff was supplied by Mythos. The project adapted its importer to read the current generated A4 rules proof and its art processor to use the same masters as the folio. Project code uses MIT and the edition’s prose and themed design use CC BY 4.0. Earlier plate dedications and third-party font and React notices travel with their components.

## Publication sequence

1. `npm run inputs` typesets the canonical manuscripts into an intermediate A4 proof, Letter edition and play-kit components, binds the How to Play booklet, renders the card reference, builds the art library, and copies the Card Game Setting Guide into the kit folder. The r10 importer identifies blocks using the source layout. It writes its model under `build/book.json`. A PDF layout change can require an importer update. Edit the owning manuscript for wording changes.
2. `npm run paper` or `npm run white` renders a proof from those intermediates. The page map is recalculated until references converge. `npm run manual` and `npm run manual:print` include step 1 for standalone builds.
3. `npm run release` runs both renderings and both horizontal overflow checks. It checks clipping, 104 pages, outlines, internal destinations, per-page text equality and the embedded JPEG bytes for all 26 registered plates. P22 and its possible endings fit on one page. A deliberate change to the approved pagination needs a newly reviewed expectation in [the release check](check/release.py).
4. The validated paper master goes into the A4 kit as `09-Illustrated-rules.pdf`. Letter retains its native typesetting. The release then writes the document set to the public folder, each file named `tows-card-<serial>-<UTC time>-<part>`: the Rulebook (`-rulebook`, `-rulebook-print` and `-rulebook-Letter`), the two print kits, How to Play, the Card Reference, the Art Library and the Card Game Setting Guide. `npm run release` fixes the time once for the whole build (`TOWS_STAMP`, which you can also set yourself), and the release deletes files of earlier builds from the folder; git keeps them. The release manifest covers the public files. The build intermediates, browser proofs and generated art renditions are ignored by Git.

The browser render is a digital proof. Actual-size print and human readability checks remain separate.
