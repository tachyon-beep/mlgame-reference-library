# The One Who Stayed — online playtest table

A shared table for two remote players. Each player opens the same link in a browser. Cards, programs and tokens move live for both seats, hands and face-down pieces stay private, and every move is written to a playtest log.

The table does not enforce the rules. Players drag pieces between zones (or click a piece, then click a zone), change dials and counters, and narrate. A few buttons do the routine bookkeeping from the rules (opening deal, Dawn upkeep, advancing programs with their arrivals, departures), and Undo reverses your own last change.

## Rules and card data

`tools/build-data.mjs` reads `../playtest/decks.md`, `directory.md`, `programmes.md` and `profile-fiction.md` and writes `public/data/cards.json`. Those sources hold r10 values. The r12 reading proof keeps r10 card values, timing and scoring and uses the r11 vocabulary, so the builder applies the renames: Intel → Notes, Reconnoitre → Look In, reserve (the World area) → standby, Relocate → Reroute, Disperse → Call Off, Sacrifice → Bump, and drops the Tuner and Off-book tags. Run `npm run build` after changing the playtest sources.

The builder also copies the capability, mark, phase and seat glyphs from `../edition/master-manual/design-system/assets` into `cards.json` (recolored to `currentColor`; the eye mark is published as `notes`). The table follows that design system's After midnight theme: color says whose and when, shape says what, and every state carries a word.

## Rule checks

New games start with rule checks on (untick it at setup, or switch it in Bookkeeping, for a free table). `server/rules.mjs` then:

- runs each phase as steps: Dawn (advance, refill from the first two queued, arrivals in creation order, upkeep), Day (alternating turns, every Day action with its price, caps and room limits, Steer once per Day, two passes in a row end the Day), Dusk (discard to seven together, commit 1–3 friends with effort and up to 2 carried items, or decline), Night (cues; attempts run declare → World intervention → Reply → allocate and pay → check, with the one-assistant and one-external-source limits, boosts, suppression, Prevent and Negate, concessions and Salvaging; Regroup, Look In, Withdraw, overrun) and Aftermath (Secure with seals, Salvage, conclusions less a paid Hold, Holds, the combined cap of 4, Bump past five, points awarded together, victory at 10 or after cycle 10, holding rewards);
- checks free moves too: turn order in the Day, the other seat's cards, room at programs and at home, Supply and signal caps, Notes cap, and skipping phase steps.

A refused move comes back with the reason. **Do it anyway** sends it again as an override: it goes through and the log line ends with `[override: …]` (and `extra.override` in the JSONL), so the playtest data shows where the rules and play disagreed. Card effects written as text stay with the players: the World enters what an intervention adds, raises, suppresses or prevents, and the crew enters what a Reply does. Prices can be entered by hand where Cheap or Costly applies.

## Prelude: Before the Schedule

With rule checks on, the setup box **Open with the prelude** (ticked by default) starts the game with the rulebook's prelude instead of the opening deal. The three openers sit at row I with their faction helpers, the World places two more, and both sides start at the prelude resources (World 3 Supplies; crew 0 Supplies, signal 2, friends at 0 effort). There are no decks, queue, powers, Day, Plans, Replies, Look In or anchors; Dusk commits exactly two friends, and the World can intervene only with an unused local helper for 1 Supply. No points are recorded. The guide reads the Sign-On, the Left behind and World conclusion text and the closing. When an opener is Secured or Salvaged, or after Night 2, **End the prelude and deal the match** sets up cycle 1 as normal and applies the Head start (O1 signal 3, O2 one extra card, O3 7 Supplies) or the World's residue helper, which the World places at its first Dawn. The prelude numbers follow `../playtest/prelude.md` and are provisional.

## Reading the table

- The phase strip sets the phase. Under it, a short guide says what happens now and offers the bookkeeping button that fits (Advance all, Dawn upkeep, Clear old Fatigue). Hide it once you know the game.
- The line under the guide repeats the other player's last action, and the pieces it touched carry a “just now” tag until the next action.
- Your hand is docked at the bottom of the screen; fold it away from its header.
- Routes are set as capability chips (glyph, code, level), with the star for the hard route and the dagger for the route that closes while tight. The dial strip on each program shows the current position, tight positions (heavy top edge) and the Hold (underlined).
- “Party brings” under a program's visitors adds up the capabilities there. It ignores effort and the leader, assistant and external-source limits: it is a reading aid, not a ruling.
- **Next** moves to the next phase (from Aftermath, to the next cycle's Dawn). At Dusk and Night a **Tonight** panel shows the chosen job, cues and World responses as pips, the stage being faced, and a one-click Depart once Securing is cleared. Departure points are suggested from the panel (Secure points, +1 for a seal; World points, −1 for a paid Hold) and can be edited.
- Hovering over a piece or a queued program shows the whole card.
- The log can be filtered to notes only or to the other player's moves.

## Run it locally

```sh
npm ci
npm run build
npm start            # http://localhost:8047
npm test             # two simulated players against a real server
```

Environment variables: `PORT` (default 8047), `DATA_DIR` (default `./data`), `ADMIN_KEY` (enables `/admin?key=…`).

## Host it

`render.yaml` is a Render Blueprint for the free web-service tier: in Render choose **New › Blueprint** and pick this repository. Render generates `ADMIN_KEY`; read it in the service's Environment tab.

The free tier sleeps after 15 minutes without traffic and its disk is wiped on restart. A game in progress survives as long as someone is connected. Logs on the server do not survive a restart, so either download them after each session (below) or add a persistent disk on a paid plan and set `DATA_DIR` to its mount path. Any host that runs Node 20+ with WebSockets works the same way.

## Playtest data

- Each game writes `DATA_DIR/logs/<game-id>.jsonl`: one JSON object per action with time, cycle, phase, seat, player name, the action, a full description (including hidden cards) and the public description the opponent saw. Departures record the program, position and outcome. Notes typed by players carry a tag (rules question, confusing, fun moment, table bug). Full state snapshots are written at setup, each Dawn, game end and every 25 actions.
- **End game** records the winner, scores, cycle and reason, then offers each player a short survey and a link to download the full log.
- `/admin?key=ADMIN_KEY` lists every game log and downloads them one at a time or as one file.

## Licences

Code: MIT. The One Who Stayed card and program text in `public/data/cards.json`: CC BY 4.0, The One Who Stayed project, produced with AI assistance. Fonts in `public/fonts`: SIL Open Font License 1.1 (see `public/fonts/LICENSE.txt`).
