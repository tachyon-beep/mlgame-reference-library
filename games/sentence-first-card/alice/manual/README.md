# Sentence First · Illustrated player’s manual

Manual **0001.20261130T1111Z** pairs the seven new learning pages with the complete Alice stock **0001.20261130T0820Z** on Docket **0001.20261128T1215Z**. The timestamp on the issued reference cover (printed p. 1) identifies the stock. The manual timestamp appears on teaching leaf i. The original game and art credits are on printed p. 67. [Complete manual](../../releases/Sentence-First-Manual-0001.20261130T1111Z.pdf)

The [preceding manual](../../releases/Sentence-First-Manual-0001.20261130T1036Z.pdf) remains available for earlier sessions. This revision uses the named Alice or the verb *leads* in procedures, identifies which other visitor can help, and clarifies where to spend Hints and how Wonderland chooses an Objection. Independent rules review confirmed that the declaration, payment and cancellation windows stay distinct. Printed card text retains its own vocabulary.

Edit the four HTML fragments in reading order: [welcome](welcome.html), [opening and preparation](opening.html), [the night visit](night.html), and [settlement and table rulings](closing.html). The [stylesheet](manual.css) consumes the supplied design system’s print tokens. The build reads the original Tenniel plates from the design-system ZIP and the embedded typefaces from the stock PDF. The 94-page rulebook comes from the candidate pack. The [reading edits](reading_edits.py) expand card names and clarify who acts or pays. The [lookup edits](lookup_edits.py) explain the Door key and put encounter titles beside their codes on the read-aloud page. Card faces, artwork, the session form and all cut sheets retain their issued layout.

From the repository root, with Python 3.12, the [pinned PDF dependencies](../requirements.txt) and an installed Chromium (proofed with 151.0.7922.34), run:

```sh
.venv/bin/python -m alice.manual.build --chromium /path/to/chromium
.venv/bin/python -m alice.manual.verify
```

Use `--guide-only --output /tmp/first-game.pdf` for a standalone proof of the seven new leaves. For a trusted local render on a host that cannot start Chromium's sandbox, `--no-sandbox` must be selected explicitly. Full builds validate both source ZIP digests and the seven-page layout before assembling the teaching section with the original PDF structure, links, bookmarks and form. Original cut sheet dimensions and page labels are retained. A print dialog using physical page indices counts the seven teaching leaves first.

The “EAT ME”, Painting the Roses Red, A Ribbon for the Visit and Sentence positions are worked examples for this playtest stock. The player prompts can be used in a human cold read. Record the move and the cue a player used before offering the worked answer.
