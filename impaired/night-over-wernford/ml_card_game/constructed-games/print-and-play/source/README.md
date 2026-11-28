# Building the Wernford print kit

From the constructed-games directory, run the commands below. The builder reads the dated November 24 Markdown manual and quick reference in `variants/`. Python 3, Pandoc 3.6.4, Node.js, Playwright with Chromium, and fonts Lato and Charis SIL are used. The PDF renderer uses local files and blocks network requests.

```sh
python3 print-and-play/source/build.py /tmp/wern-kit-layout
node print-and-play/source/render.cjs /tmp/wern-kit-layout /tmp/wern-kit-pdfs
```

Use an empty output directory for each build. If Playwright is installed outside Node’s module search path, set PLAYWRIGHT_MODULE to its module directory. PRINT_CHROMIUM may identify an installed Chromium executable. Package the PDFs in each paper-size directory together. The independent print layouts and condensed descriptions are adaptations of the supplied rulebook under CC BY-SA 4.0. The original credits and licence are included in each kit's rulebook.

## Comprehensive A4 rules

The editable manuscript is `variants/night-over-wernford-playtest-2026-11-24.md`. In addition to the print-kit dependencies, the A4 reference build uses Beautiful Soup 4 and Poppler's pdfinfo. It renders twice to resolve printed contents and Situation-index page numbers. Use the same Playwright and Chromium environment variables as above.

```sh
python3 print-and-play/source/comprehensive.py /tmp/wernford-a4.html
node print-and-play/source/comprehensive.cjs /tmp/wernford-a4.html /tmp/wernford-a4-text-proof.pdf
```

This builds the numbered text proof. The released illustrated A4 PDF adds six plates supplied in a finished PDF. For packaging and revision history see [the release record](../README.md). The US Letter kit uses its standard Letter rulebook. Production used Pandoc 3.6.4, Beautiful Soup 4.12.3, Chromium 156 (Playwright browser build 1248), Lato and Charis SIL.

The comprehensive renderer also requires pypdf 5.4.0 on the python3 import path. After pagination it repairs duplicate Chromium bookmark labels against the source headings while retaining their original destinations.

## Reproducing the r6 release

Run `python3 print-and-play/source/release_r6.py /tmp/wernford-r6-proof` from the constructed-games directory. The release builder uses Pandoc, Beautiful Soup, WeasyPrint 70, PyMuPDF and pypdf. It reads the current manuscripts and the archived 24 November print masters. The A4 edition retains the six illustrated plates and chapter tabs. The guide uses the revised printed folios. Both kits retain the original unaffected card faces. The five files to publish are written together in the proof directory’s `release` folder.
