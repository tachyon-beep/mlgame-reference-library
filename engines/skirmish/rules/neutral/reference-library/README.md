# ML Game Reference Library

Open [Start here](Start%20here.pdf) for the first-game, team-building, rule-lookup and turn-order routes. The [offline library ZIP](../../../dist/ML%20Game%20-%20Reference%20Library.zip) includes the guide, all three books and the team builder. Extract the folders together before opening the guide.

Authors and reviewers use the [series style guide](STYLE.md). The editable [guide manuscript](start-here.md) uses a volume key and named PDF destination for each route. The bundler resolves those destinations in the proofed books.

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

The publisher checks the reviewed Markdown against a clean build from the corpus, stages the HTML chapters, checks rule IDs and links, and prints the combined volume. Before printing, Chromium checks every table at the A4 text width for overflow and split header words. Two-column lookups use consistent field widths. Crowded matrices repeat the entry identifier across groups of columns so values remain traceable. The publisher checks topic folios for clipping, reads the actual PDF destinations and reprints until their folios agree. It then checks that every rule’s heading, stable identifier and source citation share a page in the finished PDF. A failed check or render stops publication before the staged files replace the previous edition. For an HTML-only preview, run `python build.py` in the same environment.

Each successful build writes [the automated proof record](skirmish/proof.json) beside the PDF. It identifies the exact bytes by SHA-256, records the timestamp and text edition, and reports browser preflight separately from finished-PDF results. The PDF checks include the Contents bookmark, the routes into play and rule lookup, the printed order and folios of related rules, and repeated encounter headers across actual page breaks. For equipment, the proof reads every mode’s ratings and its property row in order, including the linked rule folios. For the worked battle, it checks all ten unit pairs and both objective coordinates on the printed deployment page. Visual reader checks are recorded in the series style guide.

To check a copy after downloading or moving it, keep its `proof.json` beside it and run:

```sh
.venv/bin/python print_book.py --verify-proof "skirmish/ML Game - Skirmish.pdf"
```

The publisher also checks the first-reader route and citation format in *Timing and Commitment*. When the study cites the edition being built, it checks each link, rule ID and printed folio against that PDF. For a study citing an earlier edition, run the strict check with the archived PDF of that edition:

```sh
.venv/bin/python study_proof.py "path/to/cited/ML Game - Skirmish.pdf"
```

Edit the corpus or its editorial discussions for changes to rules. Run `python ../build_rulebook.py` to refresh the reviewed Markdown before publishing. Edit `build.py` and `book.css` for typesetting. The cover and citation page identify the reviewed text by a SHA-256 prefix over the ordered Markdown filenames and bytes. Typography-only rebuilds retain that text identifier. The upstream compilation is identified separately.

The **Skirmish reference edition** GitHub Actions workflow rebuilds on pushes affecting publication inputs and can be run manually. Each successful run attaches the PDF and its companion offline HTML under the workflow commit SHA. For a release, inspect the cover, contents, a dense rule table and the Appendix D board at normal size. Check that captions, headers and folios survive page breaks. The PDF requests tags and bookmarks. Assistive-technology and printer acceptance require separate testing.

On hosts with a managed browser installation, `PLAYWRIGHT_MODULE` and `CHROMIUM_PATH` select an existing Playwright module and Chromium executable. Browser and font changes can alter pagination. Folios are verified on each build.

## Timing and Commitment

[Download the worked study](timing-and-commitment/ML%20Game%20-%20Timing%20and%20Commitment.pdf) · [Read the study source](timing-and-commitment/README.md) · [View the automated proof](timing-and-commitment/proof.json)

Build with the same environment and print renderer used for Skirmish.

```sh
.venv/bin/python print_book.py --volume timing-and-commitment
.venv/bin/python print_book.py --verify-proof "timing-and-commitment/ML Game - Timing and Commitment.pdf"
```

The study requires the exact Skirmish text edition named in its chapter. To supply an archived copy, add `--cited-skirmish "path/to/ML Game - Skirmish.pdf"` to the build command. The publisher verifies the actual companion folios and records the companion PDF fingerprint. The study’s text edition covers its two Markdown sources and board diagram. The proof checks the Contents bookmark, the six-stage reading route, the coordinates and both result tables. The four replay links are checked against the exact heading positions, including the three destinations sharing a page. CI rebuilds Skirmish before the two companions and packages those same proofed PDFs together. Keep the `timing-and-commitment/` and `skirmish/` directories beside one another so PDF viewers that support local links can open the cited page. Each citation also works as a printed locator.

## Sample factions

[Download the faction sheets](sample-factions/ML%20Game%20-%20Sample%20Factions.pdf) · [Editable manuscript](sample-factions/README.md) · [Automated proof](sample-factions/proof.json)

Build with `.venv/bin/python print_book.py --volume sample-factions`. The publisher checks unit ratings, recruitment and equipment costs, primary-skill access, standard item profiles, the 460-credit totals, roster-sheet pagination and links to Skirmish. In CI the three-volume artifact retains the sibling folders for offline use.

### Build a team from data

The [founding catalogue](sample-factions/team-catalogue.json) and [offline team builder](sample-factions/team_builder.py) are distributed beside the faction PDF. The manual includes every founding purchase for ordinary lists A and B. Each faction has 39 offers, of which 25 are exclusive. Book pp. 8–16 cover recruitment, skill access and prices. Pages 17–25 cover the purchased equipment and its included modes. Pages 26–33 give the 48 skills in the two access matrices. Pages 34–39 resolve numbered weapon properties. The two ten-unit rosters on pp. 40–41 each spend 1,250 credits. Their editable inputs are in [full-drafts.json](sample-factions/full-drafts.json).

Run these commands from the extracted `sample-factions` directory using Python 3.11 or later. The builder requires only the standard library.

```sh
python3 team_builder.py --starter faction_1 > issued.json
python3 team_builder.py --starter faction_2 --format full > full-issued.json
python3 team_builder.py --generate faction_2 --format full --seed 17 > draft.json
python3 team_builder.py --check draft.json
```

A model submits `faction`, `members` and an optional `format`. The default `sample` format uses six units and a 460-credit ceiling. The agreed `full` format uses ten and 1,250. Both use the rank’s `eligible_purchases` and `eligible_skills`. Each member supplies `role`, purchased `equipment` IDs, and starting `skills`. The optional `hosts` object maps the zero-based position of each purchased attachment or ammunition entry to its host position in the same equipment array. For example, with `["sidearm_variable_strength", "stronger_sidearm_ammunition"]`, use `"hosts": {"1": 0}`. The checker evaluates the entire list before resolving hosts.

Schema 3 distinguishes equipment-level grants from each included mode’s properties. Read `profiles` for ratings and properties by mode, and `eligible_host_modes` for the modes an optic affects. The catalogue separates founding skill choices from the complete skill-access matrix for advancement. The checker returns credits, ratings, included equipment, assigned hosts and conditional effects. An invalid draft exits with a nonzero status. Existing six-unit drafts retain their original input format.

To render the one-page guide and refresh the offline ZIP, run the following command in the reference-library directory with the same Python, Node and Playwright installation as the PDF publisher. The bundler checks each volume’s proof, both companions’ cited Skirmish fingerprint, the guide’s printed folios and its relative PDF links before packaging.

```sh
.venv/bin/python bundle_library.py "../../../dist/ML Game - Reference Library.zip"
```
