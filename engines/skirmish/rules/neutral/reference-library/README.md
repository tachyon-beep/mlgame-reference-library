# ML Game Reference Library

Authors and reviewers use the [series style guide](STYLE.md) for genre references and conceptual textbooks.

## Skirmish

[Read by chapter](skirmish/index.html) · [Download the complete A4 rulebook](skirmish/ML%20Game%20-%20Skirmish.pdf)

For a first game, open [Appendix D, Worked battle](skirmish/appendix-d-example.html). For a ruling during play, follow the relevant chapter or encounter link. The page references beside stable rule IDs point into source revision 7.03. The folios in the PDF contents point into this edition.

### Rebuild the edition

Run these commands in this directory on a new Linux build host with Python 3.12+ and Node 24. The Python requirements and npm lockfile select the rendering libraries. Playwright installs its matching Chromium. The stylesheet uses local serif, sans-serif and monospace fonts with Liberation fallbacks.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
npx --no-install playwright install --with-deps chromium
```

For each subsequent edition run:

```sh
.venv/bin/python print_book.py
```

The publisher checks the reviewed Markdown against a clean build from the corpus, stages the HTML chapters, checks rule IDs and links, and prints the combined volume. Before printing, Chromium checks every table at the A4 text width for overflow and split header words. Two-column lookups use consistent field widths. Crowded matrices repeat the entry identifier across groups of columns so values remain traceable. The publisher reads the actual PDF destinations and reprints until the chapter, appendix and topic folios agree. A failed check or render stops publication before the staged files replace the previous edition. For an HTML-only preview, run `python build.py` in the same environment.

Edit the corpus or its editorial discussions for changes to rules. Run `python ../build_rulebook.py` to refresh the reviewed Markdown before publishing. Edit `build.py` and `book.css` for typesetting. The cover and citation page identify the reviewed text by a SHA-256 prefix over the ordered Markdown filenames and bytes. Typography-only rebuilds retain that text identifier. The upstream compilation is identified separately.

The **Skirmish reference edition** GitHub Actions workflow rebuilds on pushes affecting publication inputs and can be run manually. Each successful run attaches the PDF and its companion offline HTML under the workflow commit SHA. For a release, inspect the cover, contents, a dense rule table and the Appendix D board at normal size. Check that captions, headers and folios survive page breaks. The PDF requests tags and bookmarks. Assistive-technology and printer acceptance require separate testing.

On hosts with a managed browser installation, `PLAYWRIGHT_MODULE` and `CHROMIUM_PATH` select an existing Playwright module and Chromium executable. Browser and font changes can alter pagination. Folios are verified on each build.
