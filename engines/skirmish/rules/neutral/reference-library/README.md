# ML Game Reference Library

## Skirmish

[Read by chapter](skirmish/index.html) · [Download the complete A4 rulebook](skirmish/ML%20Game%20-%20Skirmish.pdf)

For a first game, open [Appendix D, Worked battle](skirmish/appendix-d-example.html). For a ruling during play, follow the relevant chapter or encounter link. The page references beside stable rule IDs point into source revision 7.03. The folios in the PDF contents point into this edition.

### Rebuild the edition

The [reviewed Markdown chapters](../rulebook/README.md) supply the rule text, tables, links, and appendix order. The publication builder adds the series and volume typography and converts Markdown destinations into local links.

Run `python3 build.py` in this directory to regenerate the offline HTML chapters. Python requires `markdown-it-py`. For the complete edition run `python3 print_book.py` with `pypdfium2`, Node, and Playwright Chromium installed as well. Set `PLAYWRIGHT_MODULE` or `CHROMIUM_PATH` when the browser tools are installed outside their standard locations.

The PDF builder prints a first pass, reads the chapter-opening folios, then prints again with those folios in the contents. It checks every chapter and appendix opening against the first pass before publishing.
