# Sentence First playtest table

Two people can play the base game from Down the Rabbit-Hole through the Trial and Prize-Giving. The referee uses Alice **0001.20261130T0444Z** and Docket **0001.20261128T1215Z**. A table made at the HEARTS edition (Alice stock 0001.20261202T1153Z) after Docket 0002.20261205T0204Z records `docket_rules` 0002 and plays its income and invented-rule changes, as the current manuscript prints; the Room tab shows which rules a table plays. It deals from the current pack, enforces seat-specific choices and handles the score. The paper rules and large-type reference are available from the table.

## Start a table

From the repository root, run the following with Python 3.11 or later. The server uses the standard library, including SQLite.

```sh
python3 -m webgame.server
```

Open [the local table](http://127.0.0.1:8765). On a trusted LAN, pass `--host` with the host’s private IPv4 address and open that same address on both devices. For an internet-facing study, put the service behind an HTTPS reverse proxy that preserves the original Host header and start it with `--secure-cookie`. The two PCs must be able to reach the same host.

For the three stock experiments, start a second process. Its default port is 8766. It keeps its own accounts, cookie and SQLite database at `var/sentence-first-0001.20261130T0820Z.sqlite3`. Players use the same candidate address to join each other. A stock experiment label identifies the edition throughout play. Select the same edition when replaying a candidate export.

New candidate tables use [referee 0001.20261130T1007Z](referee-1007Z.md). A saved game or pending invitation keeps the referee selected at creation. The Room tab identifies it. To play with all Personages entering face up, select **Open placement** when creating the candidate table. The other seat must agree when joining. Standard hidden placement is the default. Candidate tables also choose the number of live Doors when they are made: four in the ordinary game, three for an easier game for Alice, five for a harder one (Docket OB-10, VA-02). Tables made before the choice, and the control table, play five. The Room tab shows the choice, and analysis exports record it as `live_doors` when it is not five.

```sh
SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m webgame.server
SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m webgame.replay match-analysis.zip
```

For the revised printed cards and manual, select `SENTENCE_FIRST_EDITION=0001.20261130T1200Z` for both the server and replay tool. This edition has its own default port (8767), cookie and database. The web table serves the proofed 1249Z manual. Printed-card links account for its seven First Game leaves. The catalogue exposes the manual and stock identifiers separately. [Playtest notes](../alice/experiments/playtest-notes.md)

For the **Beat** edition, set `SENTENCE_FIRST_EDITION=0001.20261130T2250Z` when running the server or replay tool. It uses port 8768 and a separate cookie and database. The visit counter is called a Beat throughout play. In SQL and exported event data, `minute` continues to record its ordinal, from 1 to 6, so earlier analyses work across editions.

For the revised manuscript and corrected D26/D27 hearts, start the December 2 edition on [port 8769](http://127.0.0.1:8769). It opens its own SQLite file and uses its own session cookie. Existing tables and invitations resume on the address and stock where they were created. Select the same edition for the replay tool.

```sh
SENTENCE_FIRST_EDITION=0001.20261202T1153Z python3 -m webgame.server
SENTENCE_FIRST_EDITION=0001.20261202T1153Z python3 -m webgame.replay match-analysis.zip
```

1. Register separate pseudonymous accounts. One player creates a table, picks a seat and shares the invitation. The other signs in and accepts it. Both explicitly agree to the play record, including its release to both seats after the game.
2. Use **Your choice** to play. Select **Inspect** beside a Door to read its current row, occupants and marks without spending a Turn or committing to the Door. Escape or **Return to choice** takes you back. The current row labels each route Open or Closed and shows whether its heart is active. Face-up local Personages give Pet Peeve hints beside relevant choices. Open the Try record to follow a payment, tantrum and row reread in order. The first two Hall Doors stay visible above the remaining queue. Hidden hands, unknown pieces and unconfirmed simultaneous selections have separate seat views.
3. Either player can leave the page or sign out. Sign back in and select the table to resume the pending decision. **Wake Up Early** concedes the entire match to the opponent.
4. Use **Room → Match exports** for public or personal records during play. After the ending, **Download complete analysis** beside the result includes both seats’ hidden information. Write a prediction in the Record tab before committing. At the ending, each seat also gets an optional question about its sleeved card, a conceded requirement or a decision that needed explanation. The analysis manifest’s `playtest_answers` links each response to its seat, question ID and event revision. Your saved notes appear in your own Record. If a reply is lost, use **Retry same choice** or **Retry same note**. Reloading the same browser tab preserves the pending receipt when tab storage is available. A prediction drafted at an earlier revision requires explicit review before it can be submitted against the new position.

## Storage and hosting

The default database is `var/sentence-first.sqlite3`. Select another persistent local path with `--db`. One Python process serves the table. SQLite stores accounts, salted scrypt password hashes, hashed sessions, pseudonymous study codes, seat assignments, accepted commands, ordered effects and notes in relational tables. Each match has one JSON-encoded rules snapshot **inside SQLite** for fast resume. A command has a unique receipt and expected revision. One write transaction updates the receipt, effects, snapshot and match status together.

The database uses WAL mode. Use a local disk and back up with SQLite’s online backup facility, or stop the service cleanly before copying the database. Retain the exact app checkout with each study cohort. Source hashes and rules pins travel with each match. The server selects the referee from each stored build. The replay tool uses the build in the export manifest. The database contains hidden play history and account credentials. Only seated participants can download the exports.

Idle tabs poll for a revision and fetch a new seat view when play changes. The process admits 128 concurrent requests, with separate limits of four password checks and two export downloads. A busy request gets a retry interval. A single host is the intended starting point for fewer than ten simultaneous users. In a loopback burst test, 100 signed-in clients polled 50 games, 50 rooms each committed a legal move concurrently, and all 100 clients read the updated revision. Repeat measurements on the intended host and network before expanding a cohort.

## Read or verify an export

| File | What it contains |
|---|---|
| `manifest.json` | Match ID, scope, exact game and referee versions, stock digest, result and revision. Full analysis includes opaque participant codes for repeat and seat-swapped play. |
| `events.jsonl` | Ordered visible effects. Sequence, revision, Chapter, phase, kind, UTC receipt time and structured data link a choice to its effects. Chapter 0 is the prologue. |
| `chapters.csv`, `attempts.csv`, `income.csv` | Chapter totals, the declaration/payment/check sequence, and each Door’s offered, paid, lost or deferred income in pre-departure age order. Timestamps include idle time. |
| `position.json`, `observations.jsonl` | The final or current view. Public and personal archives also include ordered changes to that view. |
| `my-decisions.csv`, `notes.jsonl` | A seat’s choices and optional notes. Full analysis includes both seats’ notes, with seat labels. |
| `cooperation.csv` | Full analysis only. For each main-game stage Try, compare the lead and second’s paid, credited or ignored contributions. The fixed-allocation check holds the actual route and other sources constant. |
| `visit-baselines.csv` | Full analysis only. One row per main-game commitment or decline. For the chosen party and printed row, compare bare and funded-*Begin* minimum Composure, stages requiring a second and the obstacle *Begin* can overcome. Actual starting resources, prepared copies, stage payments, card use and visit result accompany the modeled values. |
| `decisions.csv`, `replay.json` | Full analysis only. Ordered actions, setup seed and per-revision state hashes allow an independent replay. |

```sh
python3 -m webgame.replay /path/to/Sentence-First-MATCH-analysis.zip
python3 -m webgame.replay /path/to/Sentence-First-MATCH-analysis.zip --view alice
python3 -m unittest discover -s tests
```

The verifier reruns the referee, checks command context, event sequence and state hashes, and compares the final public position, winner and scores. It regenerates the decision, Chapter, attempt, income, cooperation and visit-baseline CSVs for the current study export. It also accepts earlier `sentence-first.study.1` analysis archives. Server receipt times and player-authored notes are observational data. For a disposable browser test, use `python3 tests/browser_smoke.py --origin http://127.0.0.1:8765 --chromium /path/to/chromium` against a separate test database. It makes two accounts and downloads both seats’ exports.

The second replay command prints Alice’s observation after every revision. Use `wonderland` or `public` to examine another perspective. Notes are optional self-report. A choice log by itself does not explain why a player avoided a Door.

## Source and study status

The [Docket enforcement inventory](rule-enforcement.md) maps every numbered rule to the referee or its limits. The [Alice stock audit](stock-enforcement.md) follows individual deck copies and public profiles through legal play. Before comparing games involving *Consider, My Dear*, check the referee in the manifest. Historical games remove the maximum Temper automatically. Corrected games record Wonderland’s choice after the Retort.

The checked-in catalogue carries 80 deck copies, the public profiles, 27 ordinary Doors, three Trials and three openers. `webgame/build_stock.py` regenerates it from the versioned paper pack using PyMuPDF in `alice/requirements.txt`. All 711 cut-sheet stage-route vectors were compared with the investigation’s independent table. Stock rules, prose and illustrations are credited in the [paper edition](../alice/CHANGES.md). The title illustration is John Tenniel’s public-domain *Alice and the Cards* engraving from the supplied Sentence First design system.

The web referee is a playtest build. Scored automated games, browser sessions and replay checks establish implementation behaviour. Human teachability and balance remain open. The [TOWS comparison](TOWS-comparison.md) gives stock-level hypotheses and the observations that would justify testing one change.

The [1249Z study record](study/independent-reader-games/README.md) includes the two independent paper readings, four ordinary synthetic games at current card prices, their SQL exports, and the observer questions they exposed. The [screenshot gallery](study/screenshots/index.html) links full-size seat views to exact replay revisions. The [literary review](../alice/manual/literary-review-1249Z.md) compares the proof to Carroll and proposes seven lines to audition at a table.

On a running table, open `/screenshots/` to view the 63 frames from 22 synthetic games. Game 03, revision 278 shows Terra choosing among five Doors, including The Lobster Quadrille. All seven natural row-I offers across the 16 Sol/Terra games led to a different Door. Both models used the second Alice for Lessons in a separately prepared candidate position. Keep D23 experimental. The complete exports, matched-deal report and printable rung live on `codex/card-power-pilot` at `webgame/study/d23-results/` and `releases/`. Docket consumer results and John's full-slot Rerun decision live on `codex/docket-consumer-review` at `upstream/docket-0001/consumer-review.md`.
