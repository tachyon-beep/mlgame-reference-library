# The One Who Stayed — online playtest table

A shared table for two remote players. Each player opens the same link in a browser. Cards, programs and tokens move live for both seats, hands and face-down pieces stay private, and every move is written to a playtest log.

With rule checks on (the default) the table runs each phase step by step and refuses moves that break a rule, with the reason; **Do it anyway** forces one through and the log marks it. With rule checks off it is a free table: players drag pieces between zones (or click a piece, then click a zone), change dials and counters, and narrate. Undo reverses your own last change.

## Rules and card data

`tools/build-data.mjs` reads `../playtest/decks.md`, `directory.md`, `programmes.md`, `prelude.md` and `profile-fiction.md` and writes `public/data/cards.json`. Those sources are the RC1 cards (main a2900e0) that the Comprehensive Rulebook prints, with the RC1 vocabulary (Listings, Take, Ratings, Sign-Off, Airs, Talked Over, Clear Out, Fixture, Called Away, Cut Off, Insistent, Once Only, Ask, Call In, Stand Down). Each piece shows one label, as printed: its desk beside the faction code ("Desk: Booking · F6"); programs name their own desk, and Home still keys on the faction. Programs carry their "Familiar from" position, and the table marks a program FAMILIAR at and after it. Run `npm run build` after changing the playtest sources. A few old names survive inside the code (phase `Aftermath`, kind `power`, counter `stun`); players never see them.

The builder also copies the capability, mark, phase and seat glyphs from `../edition/master-manual/design-system/assets` into `cards.json` (recolored to `currentColor`; the eye mark is published as `notes`). The table follows that design system's After midnight theme: color says whose and when, shape says what, and every state carries a word.

## Rule checks

New games start with rule checks on (untick it at setup, or switch it in Bookkeeping, for a free table). `server/rules.mjs` then:

- runs each phase as steps: Dawn (advance, refill from the first two in the listings, arrivals in creation order, upkeep), Day (alternating turns, every Day action with its price, caps and room limits, Steer once per Day, two passes in a row end the Day), Dusk (discard to seven together, commit 1–3 friends with effort and up to 2 carried items, or decline), Night (cues; attempts run declare → World intervention → Reply → allocate and pay → check, with the one-assistant and one-external-source limits, boosts, talking over, Prevent and Cut Off, concessions and Salvaging; Look In, Withdraw, overrun) and Sign-Off (Secure with seals, Salvage, airings less a paid Ratings, Ratings, the combined cap of 4, Bump past the live count, points awarded together, victory at 10 or after cycle 10, holding rewards);
- checks free moves too: turn order in the Day, the other seat's cards, room at programs and at home, Supply and signal caps, Notes cap, and skipping phase steps.

A refused move comes back with the reason. **Do it anyway** sends it again as an override: it goes through and the log line ends with `[override: …]` (and `extra.override` in the JSONL), so the playtest data shows where the rules and play disagreed. Card effects are pre-filled from the printed text (`public/effects.js`): when the World picks a source in the intervention dialog, or the crew picks a Reply, the form fills in what the card does (additions and raises with Insistent, a helper's raise, Prevent, Cut Off, talking over a named friend, item or every Signal contribution, blocking the assistant, a Reply's contribution, cancellation or named friend) and says what it chose. Players check it and confirm, and the server still decides what is legal. Effects with a choice for the crew, Supply losses, Call Away, replacements and exchanges are flagged as manual and entered as before. Prices can be entered by hand where Cheap or Costly applies.

## Difficulty

The setup box **Difficulty** sets the live count before the deal: four live programs in the standard game, three for an easier game for the crew, five for a harder one. The opening deal uses I, II, III, I, II cut to that count, and the Dawn refill, the finale's entry and the Sign-Off Bump all work to it. The prelude keeps the chosen count when it deals the match.

## Prelude: Before the Schedule

With rule checks on, the setup box **Open with the prelude** (ticked by default) starts the game with the rulebook's prelude instead of the opening deal. The three openers sit at row I with their faction helpers, the World places two more, and both sides start at the prelude resources (World 3 Supplies; crew 0 Supplies, signal 2, friends at 0 effort). There are no decks, queue, fixtures, Day, Plans, Replies, Look In or anchors; Dusk commits exactly two friends, and the World can intervene only with an unused local helper for 1 Supply. No points are recorded. The guide reads the Sign-On, the Left behind and World conclusion text and the closing. When an opener is Secured or Salvaged, or after Night 2, **End the prelude and deal the match** sets up cycle 1 as normal and applies the Head start (O1 signal 3, O2 one extra card, O3 7 Supplies) or the World's residue helper, which the World places at its first Dawn. The prelude numbers follow `../playtest/prelude.md` and are provisional.

## Reading the table

- The phase strip sets the phase. Under it, a short guide says what happens now and offers the bookkeeping button that fits (Advance all, Dawn upkeep). Hide it once you know the game.
- The line under the guide repeats the other player's last action, and the pieces it touched carry a “just now” tag until the next action.
- Your hand is docked at the bottom of the screen; fold it away from its header.
- Routes are set as capability chips (glyph, code, level), with the star for the hard route and the dagger for the route that closes while tight. The dial strip on each program shows the current position, tight positions (heavy top edge) and the Ratings mark (underlined).
- “Party brings” under a program's visitors adds up the capabilities there. It ignores effort and the leader, assistant and external-source limits: it is a reading aid, not a ruling.
- **Next** moves to the next phase (from Sign-Off, to the next cycle's Dawn). At Dusk and Night a **Tonight** panel shows the chosen job, cues and World responses as pips, the stage being faced, and a one-click Depart once Securing is cleared. Departure points are suggested from the panel (Secure points, +1 for a seal; World points, −1 for a paid Ratings) and can be edited.
- With rule checks on, the top bar says **Your move** (or who the table is waiting for), the browser tab title starts with "● Your move", and a short chime plays when the table turns to you. **Chime on/off** in the top bar mutes it for you.
- When a program departs Secured, Salvaged or aired, its ending from `../edition/programme-endings.md` appears above the board for both players until each presses **Done reading**. A Salvage with several printed endings shows each, labeled by what was conceded. The ending stays in the program's detail panel afterward.
- Empty places on a program shrink to their label, finished phase steps sit on one line, and the hand is one scrolling row, so even five live programs (the harder setting) and their stages fit on a laptop screen with the hand open. The phase guide starts folded when rule checks are on.
- Hovering over a piece or a listed program shows the whole card.
- The log can be filtered to notes only or to the other player's moves.

## Run it locally

```sh
npm ci
npm run build
npm start            # http://localhost:8047
npm test             # two simulated players against a real server
```

Environment variables: `PORT` (default 8047), `HOST` (default all interfaces), `DATA_DIR` (default `./data`), `ADMIN_KEY` (enables `/admin?key=…`).

## Host it

**Your own server:** see [deploy/RUNBOOK.md](deploy/RUNBOOK.md). It covers Docker Compose (`docker compose up -d --build` from this folder), a systemd unit, Cloudflare Tunnel or a proxied reverse proxy, updates and backups. Set `HOST=127.0.0.1` to listen only locally behind a proxy.

**Render:** `render.yaml` is a Blueprint for the free web-service tier (New › Blueprint, pick this repository). The free tier sleeps after 15 minutes and wipes its disk on restart, so download logs after each session or add a paid disk and set `DATA_DIR` to its mount path.

## Playtest data

- Each game writes `DATA_DIR/logs/<game-id>.jsonl`: one JSON object per action with time, cycle, phase, seat, player name, the action, a full description (including hidden cards) and the public description the opponent saw. Departures record the program, position and outcome. Notes typed by players carry a tag (rules question, confusing, fun moment, table bug). Full state snapshots are written at setup, each Dawn, game end and every 25 actions.
- **End game** records the winner, scores, cycle and reason, then offers each player a short survey and a link to download the full log.
- After **End game**, **After the final score · Years later** opens the rulebook's closing prompts and the Years later reading from `../edition/programme-endings.md`, dealt from the match: the line for each program that aired, in the order it aired, then the win section (the World's glimpses at 10 or more, or what 47 kept for each program the Crew Secured, and the Handover). Codas are offered in place of their line, and any line can be skipped. Nothing is scored or counted.
- `/admin?key=ADMIN_KEY` lists every game log and downloads them one at a time or as one file.

## Licences

Code: MIT. The One Who Stayed card and program text in `public/data/cards.json`: CC BY 4.0, The One Who Stayed project, produced with AI assistance. Fonts in `public/fonts`: SIL Open Font License 1.1 (see `public/fonts/LICENSE.txt`).
