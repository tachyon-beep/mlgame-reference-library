21 November platform sprint
===========================

Sprint window: 10:17 am to 10:17 pm AEDT on Saturday 21 November 2026 in Sydney (12 hours, ending at 11:17 UTC). The fixed presentation arena, reproducible live matches and common policy interface are the release baseline.

Current handoff
---------------

The sprint resumed after the afternoon pause. For the current developer demo, run ``python3 demo.py --lineup scales``, open the printed address, expand **Compare two live openings**, and pick **Veteran ×0** or **Veteran ×1**. Both pause when B1 reaches East quay. Invite a prediction, then press **Step**. You can switch policies at either of the first two decisions to try again. For a fresh match, clear the seed and click **Fight**. The same command works inside ``dist/stand-off-demo.zip``. Each running server retains the code and models it started with.

In the scales lineup, seed 147782336070936 with Reference west gives two different reasons to watch Aim. At decision 1, A2 can only hold or move after aiming. At decision 78, A1 can shoot B1 with the remaining action. Aim raised the hit chance from 50% to 66.7%. The policy assigned 55.1% to taking that shot. Step once to see B1 pinned without a wound. The caption uses the legal menu available at the time.

The active priority is entertainment value. Make the next change from an observed live decision, then replay it in the normal viewer. Use matched seeds and both deployments for claims about difficulty. A human rehearsal is still needed to judge enjoyment.

At handoff, check the running jobs before starting replacements. The headed projector and watchdog are described below. Standard-library, Gym and browser endurance runs have their own release pins and logs. At 11:05 UTC reconcile terminal records, elapsed gaps and partial matches, then verify the current private commit and rebuild both archives before the 11:17 UTC sprint cutoff.

The original headed Chromium projector played build ``23a20f9`` at 1× from 07:38:07 UTC. It completed 17 verified matches before its browser closed during game 18 at 08:20:57. The cause of closure is unknown. Its append-only evidence is in ``/tmp/necro-native-projector-0SNhbW/sustained/``. After confirming the launcher, server and browser process group had terminated, a fresh packaged run began at 08:25:11 on ``f40c288``. That run’s evidence is in ``/tmp/necro-native-resumed-Xn1MZR/sustained/``. Its first verified game finished at 08:28:26 UTC with a 122-decision round-limit draw. Treat the 253-second interval and the partial match as a break between runs. The same cutoff applies to both: stop starting fights at 11:00 UTC and close by 11:05 UTC. The watchdog log is ``/tmp/necro-native-resumed-Xn1MZR/supervision/supervisor.jsonl``. It checks process identity before restarting and preserves each run’s evidence directory. At most three replacements are permitted before the cutoff. A missing heartbeat alone does not trigger one.

Human rules wiki
----------------

The `Neutral Rules Wiki <https://chatgpt.com/space/page_7fb17566524c81919bfd14a29a80f046>`_ is a separate private reader Page. It opens with turn order, action costs, ending an activation and dice thresholds. New sessions should read the saved Page and this handoff before expanding it. The first entries were checked against the neutral procedures for readiness, alternating activations, action budgets and characteristic checks. The movement and facing entries use an example with a four-inch allowance and a five-inch bent route. The neutral movement procedure returned three inches on the first leg and one on the second. Facing is explained through the ordinary forward targeting arc and a separate sight requirement. The next three entries follow a square counter through a wound, incapacitation and assisted recovery. Its injury dice of 2 and 4 leave it down with two resistance. Keeping a 1 from a recovery pool of 6 and 1 returns it to suppression with one resistance. Reviewed against the neutral damage, injury and recovery procedures. A three-trial ranged example covers missing, suppressing without wounding, and a wound cancelled by protection. The two-side round entry now resolves a first-round tie and a later tie, then shows where readiness, flight, recovery and rally fall. The next entry lets the reader try the same four-inch route twice, first suppressed and then incapacitated. The target-selection entry works a half-covered example on two board types and explains when the nearer target has priority. A morale example distinguishes immediate panic, end-phase collective morale and flight in a later round. The two-player board-presence example explains why physical presence at round end can give the lower-scoring side a win. All 59 saved blocks are mirrored in rules/wiki/reader.md and passed the local overlap screen.

The `private editorial register <rules/wiki/README.rst>`_ maps each committed mechanic to a reader question and distinguishes published examples from queued work. Check it before expanding the Page, then reconcile the saved headings and the register at the same checkpoint.

The `searchable offline rule library <rules/neutral/wiki/index.html>`_ now incorporates the reviewed wording projection alongside its subject navigation and experiment infoboxes. It retains all 2,386 article IDs, 1,135 tables, 344 qualifications and internal links. The original table-heading and short-locator findings were corrected in 221 prose fields and four table cells. The generated article data exactly matched the independently audited candidate. The full HTML digest with the current layout is ``5df77b77e440522d3baa7a976e2d382a707d6e659288c0f065ad26e204d2e889``. Rebuild using ``python3 rules/neutral/wiki/build.py`` and verify with ``--check``. Chromium opened the rule directory, the experiment infobox, and all three corrected market tables without external requests. The historical `projection patch <rules/wiki/offline-reference.patch>`_ identifies the edits against the earlier layout. They are included in the live generator.

Use only abstract conditions, values and outcomes from reviewed neutral records. Compose each explanation and example independently. Keep traceability in the private engineering materials. Exclude extracts, illustrations, setting names, source links, review labels, file attachments and embedded assets from the reader Page. There is no automatic corpus import. Before adding an entry, check its mechanics and review the proposed wording and examples. Run the offline checker on the exact reader draft before writing. From the project root, use a Python environment with pypdfium2 and run ``python scripts/wiki_check.py draft.txt``. On this host the interpreter is ``/home/john/elspeth/.venv/bin/python``. It checks the PDF digest and page count, and flags configured identifiers, four confirmed short item headings, source locators, links, assets, paths and eight-word overlaps with extractable source text, reporting locations without excerpts. Resolve findings or incomplete extraction before adding text. It supplements the separate editorial check for distinctive phrasing and names. After writing, read the Page back and compare all changed blocks with the reviewed draft.

Live examples for presenters
----------------------------

To rehearse a late turning point, launch the default lineup, choose Veteran, and set seed 230765559408366 with Reference west. At decision 56, A1 has just fired at B2. Step through B2’s reply, then watch A1’s recovery rolls at 58, 61 and 65. In Presenter view the solo recovery die now appears beside the outcome. The sprint host serves this lineup on port 8801. Use **Link to this decision** from any paused live presentation-arena match to revisit a spontaneous moment in a second tab. The anchor uses the displayed cursor even when the original game has advanced farther. In a fresh game on the scales lineup, it reproduced all eight decisions through A1’s stair move without advancing the original game.

For an opening that feels different under a policy swap, enter 417082001 with Reference west in the scales lineup. At ×1 the opponent shoots at decision eight. At ×0 it does not shoot in the first twenty. Seed 417082004 goes the other way. The predeclared opening study used 256 separate seed blocks and both seats. Its full-minus-zero difference in the frequency of an early shot was 48.2 percentage points (95% interval 43.6 to 53.1).

In Presenter view each policy name shows its surviving fighters. To check a side swap, use Veteran with seed 26884122844852 and Reference east. After decision 89 the scoreboard reads “Reference · 1 on board · B1” and “Veteran · 2 on board · A1, A2”. The accessible board description includes each survivor’s team, position and condition. Both portable archives now introduce the same scales opening as the README.

At decision 47 on scales seed 2170883519, Reference west, A2 has just reloaded. **Available actions** lets a spectator compare shots to B1 and B2 with a line to each target and the chance to hit. The engine gave those shots 66.7% and 33.3% to hit. On the following decision the acting policy assigned them selection probabilities of 52.6% and 27.3%. It chose B2 and missed. Across versions 3, 4 and 5, all 18 replay digests in a separate 1,487-decision comparison matched the previous release.

To show what a fighter can do while down, launch the default lineup and use Regular with seed 207238711049233 and Reference west. A1’s decision 23 is a recovery roll. Open **Available actions** immediately afterward. A1 may hold or crawl, and crawling consumes its activation. At decision 24 it crawls east. The menu prepares its current choices before opening so a recovery action from the previous position cannot flash in their place.

The setup selector for Reference deployment applies to the next fight. **Use last** plus the other seat repeats the seed with exchanged teams. A finished elimination can now point back to the final losing fighter if that removal occurred before the result. In default Veteran, seed 84598063490963 with Reference east, decision 80 offers **Review B1’s removal · #78**. **Return to result** preserves the finished game. Of the 826 eliminations in the 2,048 endpoint games from the five-setting study, 383 ended one to three decisions after the last removal. The other 1,222 matches reached the round limit with fighters still on both sides. Of those draws, 763 ended two fighters against one. A direct link to Veteran seed 26884122844852 with Reference east at decision 112 shows that unequal count. The finished result now says both sides still had a fighter on the board. Reproduce the counts with ``python3 -m experiments.policy_scale_v5.elimination_timing``.

For the mixed-model comparison, use the named-checkpoint launch in README.rst, seed 1024 and Reference west. After the first move, **Compare policies here** reuses the acting model’s draw for the comparison checkpoint. Linear-half moves B1 to East quay and gym-half holds under either model’s first draw. In 12 complete games, the inspector reconstructed 1,156 draws exactly and identified 50 forced decisions that consumed no draw.

For the training demonstration, use the Gym archive with NumPy and run ``python3 demo.py --lineup gym``. Open **Compare before and after training** and switch between the two stages. Seed 269000061 gives B2 the same seven opening choices. Initially B2 holds. The trained network moves B2 to East quay.

Reproduction notes
------------------

The five-setting server at http://127.0.0.1:8797 runs release ``9ac7771``, including score explanations, possible routes and the projector’s next-fight control. For the Rookie example, launch the default lineup with ``python3 demo.py``. With Reference west and seed 198795132036905, B1 went out at decision 68 while A1 was pinned. The latest checkout shows the 2–1 on-board count immediately in Presenter view. Return to ``--lineup scales`` for the ×1 examples. In seed 29733646757638, decision 49 shows that A1 lost its last point of Toughness. In ×1 seed 6, stop at decision 34 to see the two recovery dice that B1’s assistance offers B2 before its team chooses.

On seed 11 with Reference west, pause Veteran ×1 after decision two and choose **Inspect decision → How the actions scored**. Three feature differences explain the 81.4% barricade choice versus the 9.0% ladder choice. A separate check across 16 complete games compared 1,203 linear score gaps with the log ratios of the recorded probabilities. It also encountered 34 forced actions and 180 neural-network decisions where two-action linear contributions did not apply.

The projector stays in presentation mode between battles. After a completed live game, the button names the next opponent and requests a fresh server-generated seed. In one five-game rehearsal from Reference east, the policies cycled from ×0 through ×1 and back to ×0. All five finished games had distinct seeds and match IDs across 380 played decisions. The transition requires a click at the result.

To rehearse a route prediction, use the scales lineup, ×0.5 with Reference west, and seed 49837377325882. After **Start & step**, open **Available actions**. Select B1’s East stairwell move to locate it, then open the menu again and locate East quay. B1 stays at East gate until **Step**. It then moves to East quay. The dashed line shows the possible route selected by the spectator.

The live five-setting rehearsal at http://127.0.0.1:8796 includes **Available actions**. The `paired ladder study <experiments/policy_scale_v5/ladder/README.rst>`_ counted a visible route difference on the fixed board. The opponent used a ladder in 775 of 1,024 games at ×0 and 512 of 1,024 at ×1. For a two-decision example enter 913760245 with Reference west. B2 takes the ladder at ×0 and the flat approach at ×1. On 913760267 the ×1 fighter takes the ladder.

A paused spectator can open **Available actions** and predict the next move. In the five-setting lineup with Reference west on seed 11, pause at decision nine. At ×1 both B fighters can shoot A1. At ×0 neither can. Opening the menu runs no game actions. The current release reproduced the previous 20 complete replay digests across both seats and three rule versions. All 1,814 live menus and 1,794 old-cursor retries matched the engine. Both offline archives include the control.

To see whose move comes next, select Regular with Reference west and use seed 216985041207786. At decision four B1 moves and still has an action. At five it holds and Reference's A1 gets the turn. The cue names a fighter only when the state determines who can act. The browser also checks pending recovery and an assisted recovery die choice. The cue matched the engine's legal fighter sets over all 1,325 snapshots in 20 complete matches across rules v1–v5 and both seats.

In the Veteran game below, A1 takes aim at decisions four and nine. The fourth decision spends its final action and the bonus expires immediately. On the ninth it keeps the bonus. The caption now distinguishes the two outcomes from the recorded state. The earlier paired study of filtering unusable Aim choices is in ``experiments/aim-counterfactual-v5.rst``.

In fresh game 162407559848276, B1 was the last fighter on its side. Its final recovery roll cost it the game at decision 110. During round 18 the viewer now explains what survival is worth. If both gangs still have a fighter on the board at round end, they draw. To watch the same stakes in a standard live game, run ``python3 demo.py``, select Veteran with Reference west, and enter seed 122887074044867. Both gangs survive in that game.

In fresh game 36175994386224, A1 held on the first decision despite having Move and Aim available. The board caption now shows the alternatives that fighter actually had when it held. To see both an optional and a forced Hold, open http://127.0.0.1:8794, leave linear-half selected, enter seed 11, and step to decisions two and five. The explanation comes directly from the pre-action menu.

A developer can load two named checkpoints against the same Reference with repeatable ``--add-opponent NAME PATH [KEY]``. Both the old single-checkpoint CLI and the named comparison reproduced all 799 decisions from the eight-game mixed-model rehearsal on seeds 11 and 12. From Reference west on seed 11, the half-strength linear model first sends B1 to East quay. The half-strength Gym network instead sends B1 to East stairwell. On seed 11 both distributions choose the quay with the linear model’s draw and the stairwell with the Gym model’s draw. For a model-dependent example from the same initial state, use seed 1024.

The single-model difficulty study played 8,960 fresh games with Veteran’s learned weights multiplied by 0, 0.25, 0.5, 0.75 or 1. All four adjacent score increases passed the registered test on the fixed board. Across the 24 Workshop layouts the last increase was uncertain. Open http://127.0.0.1:8793 on the sprint host and select **Compare two live openings**. To run it from another checkout, launch ``python3 demo.py --lineup scales``, use seed 11 with Reference west, and inspect decision two. ×0 holds at East quay. ×1 walks to East barricade from the same position. The `study report <experiments/policy_scale_v5/README.rst>`_ includes all outcomes, checkpoints and the reproduction command.

The same test on the released Gym network raised the opponent’s fixed-board win rate from 46/1,024 at scale zero to 200/1,024 at scale one. The registered test did not distinguish all five levels on either board family. Both offline archives now include ``scale_checkpoint.py``, so a developer can derive a linear or Gym checkpoint from their own model and measure the pairing. The `Gym transfer report <experiments/gym_scale_v5/README.rst>`_ includes the study boundaries and exact reproduction command.

For the five-difficulty rehearsal with replay imports, observation downloads and archived checkpoint comparison, use http://127.0.0.1:8792 on the sprint host (portable release ``ff7763a``) or launch ``python3 demo.py --lineup midpoints`` locally. The registered 8,960-game comparison placed both new policies between their neighbors on opponent score against Reference, on the fixed board and across 24 Workshop layouts. Averaging the weights needed no training. The upper midpoint and Regular take visibly different routes at decision two of seed 876430005. The `study and reproduction <experiments/midpoint_v5/README.rst>`_ include the matching live links.

The current offline archives also support preparing a comparison from a terminal with ``--series`` and loading it into **Match series → Open results**. The viewer verifies every saved game, preserves an open comparison if an import fails, and can resume an unfinished series at the next seed. The route search can stop on a Hold only when that fighter could still move.

Private main includes the complete joint corpus at ``f114396``, including all terrain, combat, roster and equipment procedures. A fresh checkout ran all 2,208 English mechanics and passed 10,712 fixtures and 217 tactical-card rows. The 490-page inventory has no pending mechanical audits. The 324 qualified reviews retain their source exceptions and unresolved table choices. The review page and source index rebuilt byte-for-byte. See the `rules handoff <rules/neutral/STATUS.md>`_ for the source checks and the worked battle.

The fixed-board route audit checked 17,352 ordinary decisions in 192 games. It rebuilt the legal landings independently from the displayed board and checked each move's origin, route and destination. The graph limits each action to one edge. On a held-out Workshop layout, two connected floor segments totaled 3.42 board units, within the movement allowance of four, and the demo required two actions for that route.

Replay inspection compares an installed checkpoint with the model that took a recorded action. A clean browser rehearsal reproduced CLI observation downloads for all five rules revisions (11, 16, 28, 28 and 32 feature columns). A local rehearsal of release ``ff7763a`` timed 308 HTTP requests from connection setup through the final response byte. Median live steps ranged from 0.32 to 0.62 ms. Opening a complete 131-decision Gym replay took a median 15.16 ms. The slowest request across the four recordings took 23.03 ms. Browser painting was outside that measurement.

For the remaining observation window, the sprint host records one completed game per line in the following files. The standard run uses ``/tmp/necro-soak-resumed-20261121.jsonl``, the first Gym segment uses ``/tmp/necro-gym-soak-resumed-20261121.jsonl``, and the browser uses ``/tmp/necro-browser-endurance-resumed-20261121.jsonl``. The Gym continuation uses ``/tmp/necro-gym-soak-resumed2-20261121.jsonl``. A separate five-setting browser run at release ``86d6272`` cycles through all five opponents with Reference east in ``/tmp/necro-scales-browser-east-20261121.jsonl``. The scheduled end of monitoring is 11:05 UTC, leaving 12 minutes to verify logs, portable archives and the private remote before handoff.

Resumed at 3:32 pm AEDT
-----------------------

John resumed the sprint with the original 10:17 pm Sydney finish. The afternoon work picks up spectator checkpoint loading, offline presentation, source-linked terrain procedures and the interrupted endurance runs. The earlier halt below records the end of the first observation period.

The restarted endurance runs use separate logs and fresh seed ranges for the default lineup, Gym lineup and Chromium. The live spectator on port 8786 includes the optional outright-win candidate. The rebuilt core and Gym archives contain the candidate and instructions for comparing it with Veteran. The offline quick-start examples reproduced all four stated outcomes from a clean extraction.

The spectator also accepts a Gym trainer actor pack with a replica and stage selector. Series fixtures now identify the first different decision for each seat. A clean-environment test run passed 94 tests. Chromium verified the series view and the Gym import. The short-series study reproduced each of its 12 counts from 4,608 newly simulated games against the public fixture API.

The platform workstream owns the live gym and terrain procedures, including doors and measurement. The rules workstream owns combat, rosters, skills and equipment. Both use the same source ledger and executable registry.

The paired decision view now displays the action and its target even if the outcome text is identical. This distinguishes choosing a helper from recovering alone when both result in the same injury. The complete environment passed 96 tests. In the `team-support study <experiments/team_support_v5/report.rst>`_, 137 of 512 games offered both actions. Training changed the average chance of choosing a helper from 52.10% to 51.35% for the three frozen actors. Routes and difficulty remain the presentation examples.

The fixed team can now be a local linear or Gym model. On the viewer at http://127.0.0.1:8789, Gym replica 516103 after training plays as Reference. Its per-opponent win counts come from the live series. On seed 641000021 Rookie drew and lost from the two Reference seats, while Veteran won both. Its series links can run either match up to the first different decision and open the inspector there.

Both the native training API and Gymnasium can load the same opponent checkpoint. Four complete games across both seats and both model formats reproduced the spectator's events and rewards. An external learner made 1,730 decisions over 32 training games against a custom Gym network. The full environment passed 104 tests. Replay inspection now identifies both recorded seats and series links check the expected checkpoints again on live match creation. Both portable archives played and verified matches with custom focal teams from both seats in clean extractions.

Port 8790 serves the original Reference with three clickable Veteran openings and series downloads. The same B1 action menu produced the stairs, ladder and hold openings from a clean portable archive; the full replays verified across 328 decisions. A real browser series export with a Gym Reference and linear opponent reproduced all four games from the Gym archive. A changed decision count identified the affected seed, opponent and seat. The maximum 24-seed download, ending on seed 9007199254740991, reproduced all 96 games with the two Gym opponents. All 112 platform tests passed. The engineering requirement lookup now links the original PDF pages directly; all 35 references matched the physical page numbers.

The portable viewer now fits its transport controls on a 1280×720 projector. The three Veteran opening choices are visible before scrolling at 390×844. Repeated keyboard steps keep focus, and a setup opened before a model replacement prompts the spectator to reload. If the default port is occupied, the launcher prints a free loopback address. Three neutral terrain entries were rechecked against physical pages 34, 37 and 38. The released policy sampler also handles extreme finite checkpoint coefficients in Gym, live play and replay verification.

The live inspector now names the sampled action and its chance. The Veteran stairs example took a 13.9% action, ladder 9.0%, and Hold 6.7%. The first two percentages apply to the second decision after the approach. The terrain objective procedures for page 36 passed 34 cases in a clean checkout. A Gym endurance process restarted at 4:15 pm AEDT on its next unused seed after an external termination. Its completion gap was 134 seconds. Standard and browser monitoring continued through that interruption.

Halt checkpoint, 1:34 pm AEDT
-----------------------------

The platform sprint paused early at John's request on 21 November. The local demo servers and the three endurance runs stopped. The historical port listings and planned finish times below describe the sprint before the halt.

The default simulation recorded 334 completed matches, the Gym lineup recorded 70, and Chromium recorded 47. The planned evening endurance check remains incomplete. The two offline bundles passed clean-extraction playback and replay verification, the full test environment passed 90 tests, and the requirements register checked 48 entries.

The viewer accepts local linear policy packs. To reproduce the presentation from this checkout::

    python3 demo.py --checkpoint experiments/local_checkpoint_v5/results/candidate.json

Against the same Reference on the fixed demo board, the optional candidate won 1,387 of 2,048 games and Veteran won 893. Candidate losses increased from 157 to 392. The signed-off protocol, weights, paired intervals, held-out maps, and two contrasting example seeds are in experiments/local_checkpoint_v5/. A clean training and evaluation rerun reproduced all three result files byte for byte. The spectator and replay verifier agreed on 1,917 decisions across 24 sampled games.

The arena audit counted 288 distinct physical layouts and 172 distinct movement graphs across the audited datasets. The fixed demo arena and published difficulty tiers remain available in the normal launcher. The independent corpus handoff lives under rules/neutral/.

Verified releases
-----------------

* At 10:22 am AEDT, the injury and recovery release was live on port 8770. The engine resolves Injury dice and Toughness changes, allows crawling, and gives gangs choices over assisted recovery. Historical-state policy comparison was verified in a real browser on desktop and mobile.
* Seed 71000001 with Veteran demonstrates a teammate supplying a second recovery die, with one roll that would remove the fighter and another that saves it. The terminal runner can reproduce and export the match. Versions 1, 2 and 3 of the rules retain replay verification.
* Frozen v3 models faced 384 held-out games per tier on the new Cistern and Hoist layouts. Rookie won 47 games, Veteran won 163. A separate 96-game-per-tier fixed-arena audit found 995 Veteran Aim actions with only six subsequent shots.

* Added versioned workshop layouts for training. The arena and match each have a separate seed. The generated layouts have two levels and mirrored stairs, ladders, cover and low obstacles. Existing fixed maps retain their fingerprints. The single-gang training environment provides padded action features and masks; an external training cutoff preserves the next observation for bootstrapping.
* A replay viewer can reopen complete or partial exports from all three rules versions. The local server verifies the inputs, dice, actions and resulting states first. Desktop and phone browser tests covered an invalid import, a second live fight and late comparison responses.
* Completed a separately trained challenger on generated workshop layouts. It gained 6.12 percentage points above an even score in direct games against Veteran. Its gain against the common Reference was 3.26 points and missed the prespecified five-point criterion. Veteran stays in the live tier list. Protocol and outcome data are under ``experiments/``.

Verified platform changes
-------------------------

* Port 8773 added presentation moment search. Chromium followed the ordinary live path to decision 39 and verified the full 97-decision replay. A separate 40-wave concurrent retry check also reproduced its ordinary match exactly.
* Port 8774 runs v4, with corrected low-pillar sight lines and a four-game comparison for each seed. Each result opens a new live battle with the same opponent, seed and seat. Both sides, failure recovery and phone layout passed Chromium checks. In 768 reserved games per tier, the original weights won 10.8% as Rookie and 45.7% as Veteran.
* Three training maps scored 67.47% on unseen layouts versus 64.97% for 96 maps at the same training budget. Six training pairs and 48 held-out maps supported keeping a small bank. The difference fell below the three-point practical criterion. See experiments/arena-variety-results.rst.
* Across 1,024 v4 live games, every gang moved at least once. With Rookie east, B1 climbs the stairs at decision two on seed 258000122 and climbs the ladder at decision two on 258000175. At seed 258000162 the two opponent models choose different routes from their first decision. See experiments/route-diversity-v4.rst.
* The optional Gymnasium 1.4 interface passes the official environment checker. Single-gang matches reproduce the native engine from both seats. Vector environments handle staggered natural endings and training cutoffs.
* Rules v5 introduce the Firepower die, empty rifles and Reload. A separately trained pack passed its preregistered difficulty and reload-behaviour gates. Independent spectator runs reproduced all 3,072 held-out results and 256 fixed-board results. The v5 browser verified live ammo changes, a failed Reload, an imported match and a historical v2 replay. See experiments/ammo-v5-results.rst.

Work in progress
----------------

* A Chromium session cycles all three difficulties on a separate private server every three minutes through 10:00 pm Sydney. It checks terminal results, selected refreshes and replay imports, and samples memory and DOM counts. Per-battle records are in /tmp/necro-browser-endurance-20261121.jsonl, with status in /tmp/necro-browser-endurance-20261121.run.log.
* A separate v5 loopback server plays a fresh game every 30 seconds through 10:05 pm Sydney. It checks cursor retries, restored state, pending match eviction, and regularly reopens its full replay. The per-match log is /tmp/necro-soak-20261121.jsonl. Review this run before the 10:17 pm handover.
* The v5 presentation is running on port 8775. Browser checks confirmed that refreshing after a step committed but before its response arrived restores it exactly once. The latest primary viewer on port 8000 adds optional fighter movement trails, including stair and ladder use through the selected point in a replay. This NumPy-enabled server can also reopen external learner replays.
* The separate external Gymnasium network lineup is live on port 8776. Initial and trained stages are snapshots of the same network. Its 768 held-out trajectories, per-action probabilities and dice reproduced the original Gymnasium run. The 384 games per stage for the displayed replica produced 11 wins before training and 69 after training. Format 3 embeds both models and reopened in Chromium on both kinds of NumPy-enabled server.
* Turning or reflecting a complete arena preserved the policy inputs, legal actions and outcomes across 16 maps, 224 game pairs and 19,614 decisions. Changing the route connections or cover positions is the relevant augmentation for this feature set.
* A 768-match v5 draw diagnosis found that 201 of 218 drawn fixed-arena matches still had shots in the final three rounds. A prospective counterfactual study is measuring the score consequences of wasteful Aim choices.

Additional verified findings
----------------------------

* Core runtime checks passed on Linux CPython 3.10, 3.11, 3.12, 3.13 and 3.14. An isolated NumPy/Gymnasium runtime covers the optional network path.
* A matched 18,432-game external cross-play audit preserved the three-tier order against all six frozen players in aggregate. The study includes both the three trained actors and their initializations. Individual layouts had occasional ties and reversals.
* The original v5 release and Regular follow-up reproduced all seven artifacts in 77.5 seconds wall time using two CPU workers on this host. On a matched 256-game throughput benchmark, four interfaces agreed on all 24,344 events.
* Two real server-restart checks continued a saved partial match after decision 33. Both complete replay files matched uninterrupted play, including all 130 Regular and 107 external network decisions.
* A registered from-scratch training study improved held-out Reference score from 36.9% for the initial policies to 63.1% under self-play; equal-game practice against a frozen beginner reached 69.9%. See experiments/selfplay_v5/README.rst for all six pairs and compute differences.
* The native and Gymnasium interfaces can choose a map from a supplied training bank on reset. A separate layout seed controls the choice while the match seed still controls deployment and dice.

* A new middle checkpoint, Regular, qualified on fresh evidence. The release held Reference and both existing opponents fixed. On 3,072 games per tier, Rookie, Regular and Veteran won 7.2%, 26.3% and 41.2%. On the demonstration board they won 6.5%, 19.7% and 40.5% of 768 games per tier. The spectator reproduced all 11,520 reserved outcomes.
* The matched Aim experiment replaced unfollowable Aim choices in almost every game. On unseen workshop maps, the measured score change was −0.07 points with a paired 95% interval from −2.96 to +2.86. The live policy keeps its learned action distribution.
* A presenter mode fits the board, large latest action, policy names and controls on a 1280×720 projector. Browser tests also exercised a narrow phone. The decision inspector exports a Gymnasium-compatible pre-action matrix for independent inference.

The current v5 arena comparison covered six paired training replicas. Whole-board rotations and reflections preserved the policy observations and navigation. Four distinct training layouts changed the held-out score by +0.56 percentage points against one layout (paired 95% interval −2.20 to +3.13). The fixed demonstration board can stay in place. See experiments/layout_count_v5/README.rst for outcomes and reproduction.

Second line of effort
---------------------

The neutral mechanics corpus is maintained under rules/neutral. Current priority is original, theme-neutral rule statements with direct links to the supplied PDF at each cited page. The offline review document is rules/neutral/review.html. Its source collections and coverage ledger distinguish extracted material from pending work. Benchmark profiles and alternative-design guidance are future work.

Earlier implementation and rehearsal notes
------------------------------------------

The cross-play and CPU studies are recorded above. Each viewer release is checked from a clean extraction. The middle tier and the suspected cost of wasteful Aim now have reserved results. Independent fighter policies, additional combat systems and the spectator ladder remain future work. The generated-arena fairness check exposed a reflected tangent on map 512056. Workshop v2 fixes it, and all 722,604 tested directed in-range pairs on 4,096 generated layouts matched the exact geometry oracle. V1 and named maps keep their historical outcomes.

The morning projector and Gymnasium rehearsals used ports 8780 and 8776. The offline archives in dist/ include the projector, calibrated tiers, observation export and corrected Workshop v2 compiler. The extracted core archive played and verified a 115-decision Regular match on Python 3.10. The Gym edition verified a 117-decision network match on the same layout. Previous clean-extraction Chromium checks used only loopback requests. The rule register now links 48 requirements to tests, browser checks or calibration evidence.

The morning spectator rehearsal at http://127.0.0.1:8783 verified that Match series retains completed four-game fixtures across refreshes in the same tab. Resuming checks the installed rules and policy weights. Chromium exercised interrupted, resumed and completed series on this address.

The final handover will identify running entry points, changes delivered, reproducible results, known limitations, and work that remains.
