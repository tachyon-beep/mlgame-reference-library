# Sentence First · Illustrated player’s manual

The [read-aloud manuscript](Sentence-First-Manual-0001.20261202T1739Z.md) applies the [editorial review](read-aloud-review-2250Z.md) to the December 2 rules. The [illustrated manual](../../releases/Sentence-First-Manual-0001.20261202T1739Z.pdf) includes the same 27 sheets as the [standalone printable cards and tracker](../../releases/Sentence-First-Cards-0001.20261202T1739Z.pdf). Print single-sided on A4 at actual size. This manuscript uses Alice stock **0001.20261202T1153Z**.

With the print dependencies and Chromium installed as described below, rebuild both PDFs with `python -m alice.manual.read_aloud_print`. The build compares the shared card wording to the rulebook, checks the cut grids and verifies each standalone sheet against its bound copy.

The [revised manuscript](Sentence-First-Manual-0001.20261202T1153Z.md), [issued manual](../../releases/Sentence-First-Manual-0001.20261202T1153Z.pdf) and [playtest pack](../../releases/Sentence-First-Playtest-Pack-0001.20261202T1153Z.zip) use Alice **0001.20261202T1153Z** and Docket **0001.20261128T1215Z**. Both Court Doors D26 and D27 carry a printed heart. Their heart affects card play from row III and counts for Trial booking on a clean or muddled finish on any row.

To rebuild from the repository root, install the [print dependencies](../requirements.txt) and Chromium headless shell (`python -m playwright install chromium --only-shell`). Run `python -m webgame.build_1153_stock`, then `python -m alice.manual.manuscript_release`. To choose an installed browser, set `CHROMIUM` to its headless-shell executable. The release checks all 27 standalone sheets against the bound PDF and records the manuscript, web stock and pack member hashes in `MANIFEST.json`.

The [Beat manual](../../releases/Sentence-First-Manual-0001.20261130T2250Z.pdf) and [matching pack](../../releases/Sentence-First-Playtest-Pack-0001.20261130T2250Z.zip) introduce the visit counter on leaf ii. The issued 1249Z pack is the comparison source. Rebuild with `.venv/bin/python -m alice.manual.beats --chromium /path/to/chromium`. The builder checks printed text, links, forms, unchanged page renders and the 27 standalone sheets against their bound copies.

The [proof candidate manual](../../releases/Sentence-First-Manual-0001-20261130T1249Z.pdf) and [matching pack](../../releases/Sentence-First-Playtest-Pack-0001-20261130T1249Z.zip) are **0001-20261130T1249Z**, paired with Alice stock **0001.20261130T1200Z**. Printed p. 7 explicitly says both players lose unused Turns. On p. 25 the entire last line is visible after removing a white rectangle. Build the candidate from the issued 1200Z pack with `.venv/bin/python -m alice.manual.proof_candidate --chromium /path/to/chromium`. The builder checks the restored ink and compares the render of every page with the issued PDF.

The [preceding playtest manual](../../releases/Sentence-First-Manual-0001.20261130T1200Z.pdf) and Alice stock share edition **0001.20261130T1200Z** on Docket **0001.20261128T1215Z**. The [playtest pack](../../releases/Sentence-First-Playtest-Pack-0001.20261130T1200Z.zip) includes the same manual as `Sentence-First-Illustrated.pdf`, the replacement cut sheets, the printable Prize-Giving ledger and the other table aids. Leaf vii lists the print ranges and ledger filename. The original game and art credits are on printed p. 67.

The [preceding manual](../../releases/Sentence-First-Manual-0001.20261130T1111Z.pdf) pairs with the [0820Z stock](../../releases/Sentence-First-Playtest-Pack-0001.20261130T0820Z.zip) for earlier sessions. This revision puts the heart check for *Overruled!* on its card, in the worked example and at Step 5 of the play sequence. The Officers of the Court identify the visiting Alices their restriction affects. The trimming example names the Ribbon’s host, and D09 shows Wonderland’s Sentence reward beside its Arrival.

The teaching guide has four editable source files in reading order: [welcome](welcome.html), [opening and preparation](opening.html), [the night visit](night.html), and [settlement and table rulings](closing.html). Together they make seven leaves. The [stylesheet](manual.css) consumes the supplied design system’s print tokens. The build reads the original Tenniel plates from the design-system ZIP and the embedded typefaces from the illustrated reference. [Reading edits](reading_edits.py) name the cards and identify who acts or pays. [Lookup edits](lookup_edits.py) explain the Door key and pair encounter titles with their codes. The [court rulings](court_edits.py) teach the same timing and eligibility as the revised cards.

From the repository root, use Python 3.12, the [pinned PDF dependencies](../requirements.txt) and an installed Chromium (proofed with 151.0.7922.34):

```sh
.venv/bin/python -m alice.experiments.editorial --chromium /path/to/chromium
.venv/bin/python -m alice.manual.verify
.venv/bin/python -m alice.experiments.verify_editorial
```

The release builder issues the manual and ZIP together so the copies match byte for byte. For a separate proof, run `.venv/bin/python -m alice.manual.build --chromium /path/to/chromium --output /tmp/sf-manual.pdf`. Add `--guide-only` to proof the seven teaching leaves alone. The manual build and verifier derive the 94-page reference from the pinned preceding stock. Each accepts `--reference path/to/reference.pdf` to reuse the intermediate. For a trusted local render on a host without a Chromium sandbox, select `--no-sandbox` explicitly. Full builds check the seven-leaf layout before assembling the teaching section with the original PDF structure, links, bookmarks and form. The verifier compares every numbered page to the reference, including the 27 cut sheets. A print dialog using physical page indices counts the seven teaching leaves first.

The “EAT ME”, Painting the Roses Red, A Ribbon for the Visit and Sentence positions are worked examples for this playtest stock. Use the decision prompts with a first-time player. Record the move and the cue they used before showing the worked answer.
