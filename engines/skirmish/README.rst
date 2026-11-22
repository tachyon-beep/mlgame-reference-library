Underhive policy arena
======================

Swap the opponent model and watch two gangs play a live, simplified Necromunda Stand-Off. Every tier controls two fighters with the same movement, observation, dice and combat rules. Only the learned policy weights change.

Watch a live opening
--------------------

For the trained Gym player, run ``python3 demo.py --lineup exhibition`` from the repository or extracted Gym ZIP with NumPy installed. Open the printed address and choose **Compare live openings**. This launches one trained team against five settings of the same opponent.

For the standard-library demo, run ``python3 demo.py --lineup scales`` and open the address it prints. Expand **Compare live openings** and pick **Veteran ×0**. B1 walks to East quay and the game pauses. Where would you send B1 next? Open **Available actions** to see the five choices. Select a destination to trace the route on the board. To guess what B1 will do, choose a move, Hold or Aim under **Your prediction**. Press **Step** to compare your pick with the move B1 actually made. Choose **Veteran ×1** in the same picker and try again from the same position. To keep the policy fixed and see another sampled move, choose **Veteran ×1 · different seed** and press **Step** at East quay.

For a second audience question, follow B1 with **Movement trail**. The presenter keeps B1’s last route and decision number on screen while other fighters act. In each seed-11 game, stop after decision nine when A1 climbs the stairs onto West platform. Can B1 shoot A1 from here? Use **Available actions** to check, then press **Step**. At decision ten, return to Match setup and pick the other opening. It starts a new live game at East quay. To play an unfamiliar match afterward, clear the seed and start a new fight.

In a fresh game, pause and open **Available actions → Predict next action**. Choose a fighter and action, then press **Step**. The viewer compares your prediction with the sampled move. The picker appears at the latest unplayed choice when the team has at least two legal actions.

For a first audience rehearsal, let a spectator pick a side and name the fighter they are following. Pause at East quay and ask where they expect B1 to go. After both openings, give them the controls for a fresh game and ask them to pause at a moment they would show someone else. Record the seed, decision and their reason in their own words. A surprising roll, a route choice and losing track of a fighter point to different improvements.

Why this project exists
-----------------------

This non-commercial tech demo asks a practical question for game developers. Can training produce distinct difficulty levels that are interesting to play against and watch? One policy makes decisions for each team. A fixed spectator arena makes differences easy to spot across live matches. A fighter can take the stairs, climb the ladder or hold position. Seeded games let a presenter revisit the same opening, while held-out arenas test how well a policy plays beyond the show board.

The second aim is a reusable library of game mechanics for machine-learning experiments. The neutral corpus describes terms, relationships and rules in plain language, with page links into the supplied rulebook so a reviewer can check an interpretation. The longer-term question is whether researchers can use the same mechanics to compare algorithms across games. The live gym implements a selected battle scenario. The corpus also covers rules outside that scenario. Keep this repository private because it contains the source PDF.

The separate `Neutral Rules Wiki <https://chatgpt.com/space/page_7fb17566524c81919bfd14a29a80f046>`_ is the human reader’s introduction. Its counter exercises cover taking turns, moving, shooting, injury and recovery. The `offline reader guide <rules/wiki/reader.md>`_ contains the same worked examples. For a specific procedure, open the `searchable offline library <rules/neutral/wiki/index.html>`_ in a browser. Its subject and decision filters cover all 2,386 registered mechanics. The private corpus keeps the source links for engineering review.

Handoff for a new session
-------------------------

John resumed the demo sprint on 23 November. The current session details are at the top of the overnight handoff. Start with the `overnight sprint handoff <sprint-overnight.rst>`_ for the current presenter, sprint window and verified examples. The `previous sprint <sprint.rst>`_ records earlier releases and endurance runs. The `corpus handoff <rules/neutral/STATUS.md>`_ lists outstanding mechanics and source ambiguities. The `requirements register <requirements.csv>`_ links engineering requirements to evidence, and the `scope register <scope.csv>`_ records decisions about what to build and what to defer.

For a new session that should wait for the program owner, paste this prompt::

    Open the private tachyon-beep/necro checkout. Read README.rst, sprint-overnight.rst and
    rules/neutral/STATUS.md. Summarize the last verified demo and corpus checkpoints,
    any active jobs, and the next open decision. Stay read-only and wait for my "go"
    before starting agents, training, edits or jobs.

Run a battle
------------

From the project directory, run ``python3 demo.py`` and open the local address it prints. The default is http://127.0.0.1:8000. If that port is busy, the launcher selects a free port. Python 3.10 or newer is required. The shipped checkpoints and browser assets run locally with the standard library. Use ``--port 8765`` to choose another port.

For a second laptop, extract ``dist/stand-off-demo.zip`` and follow ``START-HERE.txt`` inside its folder. Its start guide walks through the three opening choices above. The Gym edition is ``dist/stand-off-demo-gym.zip``. It includes the initial and trained networks for use with NumPy. Rebuild either archive with ``python3 scripts/bundle_demo.py --output demo.zip`` and optionally ``--include-gym``.

Select an opponent and click **Fight**. Leave the seed blank for a fresh match, enter a number for a repeatable opening, or click **Use last** before swapping the opponent. The presentation board has fixed deployment positions. The seed reproduces the dice and policy draws. Once two models choose different actions, their battles can consume different dice.

To switch sides yourself, use **Reference deployment for next fight** in Match setup. After a fresh game, click **Use last**, change West to East and start the next fight to reuse its seed. The fighters in the current match keep their assignments until you start the new one.

During the final round, watch whether each gang can keep one fighter on the board to earn a draw. A finished round-limit draw keeps this rule beside the survivor counts, so a viewer can see why two fighters against one still drew. After a draw, Presenter can take you back to the last removal that left a team with one fighter. After a win, it can take you back to the losing team’s final removal if play continued afterward. Choose **Return to result** to resume from the finish. Pause or single-step to see each fighter's stance. After a fighter takes aim, the caption tells you who they can shoot with the remaining action. It also tells you when there is no legal shot or the activation has ended. When a fighter holds, the caption names the other actions that fighter could take, or tells you that Hold was its only legal option. Click a previous decision in the action feed to see the policy's action probabilities before it acted, with its sampled choice marked. **Save replay** exports the match so far. The file includes the rules version, model weights, legal choices, probabilities, rolls and resulting states. Verify it with ``python3 demo.py --verify path/to/replay.json``. Historical matches retain the observation schema and rules that produced them. The server retains the 32 most recently used matches in memory.

To revisit a turning point, pause a live game on the presentation arena and open **Link to this decision** in a fresh tab. Play to the indicated decision to reproduce it with the same lineup and seed. Your original match stays where you left it. A localhost link works on the machine serving that address. To take a game to another machine, use **Save replay**.

To compare targets before the policy acts, run the scales lineup with Reference west and Veteran ×1. On seed **2170883519**, pause just after A2 reloads at decision 47. In **Available actions**, select each shot to trace it on the board. From East platform, A2 has a 66.7% chance to hit B1 and a 33.3% chance to hit B2. Press **Step**, then check **Inspect decision** for the separate probabilities that the policy assigned to those actions.

For a linear policy, open **Inspect decision → How the actions scored** to compare the sampled action with its most likely alternative. On seed 11, Veteran ×1’s move to East barricade gains 2.222 score units for cover and 0.497 for getting closer. The East gantry move gains 0.513 for elevation. The net gap of 2.205 makes the barricade about nine times as likely to be sampled. Use decision two to reproduce it.

**Match series** opens a comparison on the same board. Each seed runs four complete games. The same player faces each of two selected opponent policies from both deployment sides. Each opponent’s card reports its W/D/L record and how many completed opening seeds yielded a win in either deployment. In the default lineup the comparison starts with Rookie and Veteran. In the recorded fixed-board sample, Veteran won more games in 357 of 381 four-seed windows, tied in 17 and won fewer in seven. See the `short-series analysis <experiments/live_routes_v5/README.rst#how-many-games-to-show>`_. Regular can take either opponent slot.

For a blind audience pick, choose **Predict the first different decision** under a seed and open a policy for the deployment you want. Its live match pauses before the two policies diverge. Choose a legal action and press **Step**.

Expand **First different decisions** under a seed to see both sampled actions and their outcomes from the same game state for each deployment. For example, recovering alone and asking a teammate for help can produce the same injury outcome. Linear policies and Gym actors use different random samplers, so identical action probabilities can still yield different choices. Follow **Inspect decision N**, then click **Play to decision N** to run the match live and pause on that exact choice. Pause between fixtures or open a result to play that exact seed, opponent and side live. Refreshing the same tab restores completed four-game fixtures when the installed rules and checkpoints match. Click **Resume** to continue at the first unfinished seed.

If you entered Match series from a live fight, choose **Live arena** or use the browser’s Back button to return to the decision you left. You can pick up a fighter’s trail or reveal your pending prediction by stepping the fight.

**Paired outcomes** counts how often each opponent finished better with the same seed and Reference deployment. Each example highlights the two matching fixture links. Try the scales lineup, ×0.25 against ×1, with eight seeds starting at **943721000**. Of 16 pairs, ×1 finished better in six, ×0.25 in one and the results matched in nine. In the ×0.25 example, Reference deploys east. At decision six A2 aims under ×0.25 and walks to West quay under ×1. The games end in a ×0.25 win and a ×1 draw.

Once a seed finishes, **Download results** saves the completed four-game fixtures, the planned seed range, the selected checkpoints and the standings. A partial download records how many planned seeds finished. To replay and check an export with the shipped lineup::

    python3 demo.py --verify-series path/to/results.json

To run the same comparison from a terminal and open it later in the spectator::

    python3 demo.py --lineup midpoints --series regular upper_midpoint --seed 876430005 --seeds 2 --output results.json
    python3 demo.py --lineup midpoints

Open **Match series** and select **Open results**. The server replays the saved games against the installed policies before showing their standings and live links. A partial series opens paused and can resume at its next seed. Without ``--output``, the command prints portable JSON to standard output.

To compare two of your own checkpoints against one Reference, repeat ``--add-opponent NAME PATH [KEY]``. The following example needs NumPy and plays four live games per seed::

    python3 demo.py --add-opponent linear-half experiments/policy_scale_v5/results/policies.json 0.5 --add-opponent gym-half experiments/gym_scale_v5/results/checkpoints/gym-scale-0.5.json --series linear-half gym-half --seed 1024 --seeds 2 --output mixed-series.json

Use the same two checkpoint options without the series arguments to launch the viewer. Open **Match series → Open results** and select decision one for seed 1024 with Reference west. B1 walks to East quay under linear-half and holds under gym-half. In **Inspect decision**, compare the other checkpoint. Either model’s first random draw, held fixed, reproduces that difference. On seed 11 the models take different routes in live play but agree when given the same draw. The `mixed opening audit <experiments/policy_scale_v5/mixed_opening/README.rst>`_ checks both decisions. Verification checks the recorded opponents’ model and source-file fingerprints even if the display names are unchanged.

For a custom team or opponent, supply the same checkpoint options you used to launch the series. Each completed game is played again on verification. The export contains model fingerprints. Keep the original checkpoint files with it when moving the experiment to another machine. If only unused models differ between installations, add ``--participants-only`` to check the Reference and both selected opponents against their recorded weights and source-pack hashes. This mode still replays every completed game and requires provenance for all three participants.

On 64 fresh generated arenas, the same Reference played 3,072 games per opponent with both starting sides represented. Rookie won 6.5%, Regular 24.9% and Veteran 40.7%. Counting draws as half a point, their scores were 38.0%, 54.8% and 67.4%. The stronger tier did not always lead on an individual map. The `generated-arena study <experiments/workshop_v2_tiers/README.rst>`_ includes the paired results and uncertainty.

Five difficulties from one trained opponent
-------------------------------------------

Run ``python3 demo.py --lineup scales`` and choose a Veteran setting. Each setting multiplies the same 32 learned weights by a constant. At zero the opponent picks uniformly among legal actions. Increasing the multiplier concentrates its choices on actions the trained model already prefers. The board, Reference, game rules and sampling code stay the same.

For a two-decision live comparison, expand **Compare live openings** and choose ×0 or ×1. Both links use seed **11** with Reference west. Both teams first move B1 to East quay. Press **Step** from East quay. Facing the same five legal choices, ×0 holds while ×1 moves B1 to East barricade. Open **Inspect decision** to see the difference. That move had 20.0% probability under ×0 and 81.4% under ×1.

On the fixed board the five settings won 4.1%, 17.4%, 30.0%, 39.8% and 42.9% of their games against Reference (1,024 games each, both deployments). All four adjacent increases in score, counting a draw as half a win, passed the registered criterion. Across 24 Workshop layouts the first three increases passed. The last increase, from ×0.75 to ×1, was too uncertain to establish a fifth level there. The `confidence-scale study <experiments/policy_scale_v5/README.rst>`_ includes all 8,960 outcomes and the loadable policy pack.

A developer can also start from a target outcome. We aimed for Veteran to win one game in four against Reference, averaging both deployments. The first setting, ×0.40, missed the registered criterion. A single recalibration to ×0.35 won 1,019 of 4,096 fresh games (24.88%, paired 95% interval 23.56–26.17%). To use it from the repository or extracted standard archive::

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 0.35 --output veteran-035.json
    python3 demo.py --add-opponent Calibrated veteran-035.json

Select **Calibrated** in Match setup. With Reference west, Veteran won 21.92% of the benchmark games; with Reference east it won 27.83%. Keep both deployments when quoting the pooled result. The `recalibration report <experiments/policy_scale_v5/target_win_rate/recalibration/README.rst>`_ gives the selection rule, acceptance test and held-out outcomes.

To test a candidate against a chosen range of outright win rates in either portable archive, keep the weights fixed and choose a fresh seed range and sample size before looking at outcomes::

    python3 demo.py --add-opponent Calibrated veteran-035.json --calibrate Calibrated --seed 890361000 --seeds 2048 --target-band 0.21 0.29 --output calibration.json

The report gives wins, draws and losses for each deployment and both combined. A conservative 95% Hoeffding interval treats both games at a seed as one block and assumes independent seed blocks. A band result of ``inside`` means the entire interval fits, ``outside`` means it is disjoint, and ``inconclusive`` means they partially overlap. On these seeds the opponent won 996 of 4,096 games (24.32%, interval 21.32–27.32%). Start the same viewer lineup and append ``example.viewer_path`` from the report to its address to watch the first measured game.

On this board against Reference, scaling Veteran to ×0.35 can also substitute for the earlier Regular training checkpoint if your target is the frequency of wins, draws and losses. All three paired intervals fit inside the prespecified five-point margin. The closest was draws, with a difference of +1.42 percentage points (simultaneous interval −2.05 to +4.88). Their choices can still diverge. At decision 18 of seed 3409217000 with Reference west, Regular fires and scaled Veteran aims. See the `paired substitution study <experiments/policy_scale_v5/regular_substitution/README.rst>`_.

There is also a way to target one win in four with just the two existing endpoints. Choose Veteran ×1 before a game with probability 214/397 (53.90%) and ×0 otherwise. This produced 23.49% outright wins against Reference on 4,096 fresh fixtures (95% interval 22.24–24.76%). Each fight has a visibly named endpoint opponent. Use ×0.35 when you want intermediate weights in every game. The `match-selection study <experiments/policy_scale_v5/match_mixture/README.rst>`_ reports both approaches on the same seeds and deployments.

The same ×0.35 opponent won 34.7% against Rookie, 24.9% against Reference, 21.3% against Regular and 11.8% against Veteran on a fresh set of 512 seeds in both deployments. The differences for Rookie and Veteran were distinguishable from Reference in the paired analysis. The interval for Regular included zero. The `player transfer study <experiments/policy_scale_v5/player_transfer/README.rst>`_ includes the commands to swap the player model. A separate `one-pass calibration for two players <experiments/policy_scale_v5/player_targets/README.rst>`_ tested whether choosing an opponent setting for each player would achieve that same target. It moved each observed win rate toward 25%, but neither setting qualified.

With the player fixed at Reference, the same ×0.35 opponent won 24.87% across 64 held-out Workshop layouts (95% interval 23.01–26.69%). Individual layout estimates ranged from 10.42% to 41.67% in 48 games apiece. The `board transfer study <experiments/policy_scale_v5/board_transfer/README.rst>`_ includes a matched replay pair you can open in the viewer.

How much of the difficulty setting is visible in a short opening? An observer with access to all five policies and the legal-action probabilities identified the exact setting after four opponent decisions in 34.04% of games (20% chance). With just ×0 and ×1 to choose from it reached 82.03% (50% chance). The `opening identification study <experiments/policy_scale_v5/observer/README.rst>`_ includes the confusion matrices. For a brief audience demonstration, the endpoints offer the clearest measured contrast. Human recognition remains unmeasured.

The policy also changes what a spectator sees early in a fight. With the same weapons and arena, ×1 attempted a shot within twenty decisions in 366 of 512 games (71.5%), compared with 119 of 512 (23.2%) at ×0. The `opening study <experiments/policy_scale_v5/opening_tempo/README.rst>`_ gives examples in both directions.

For a game that already samples legal actions from softmax scores, there is a smaller implementation. Keep one checkpoint, multiply its legal-action scores by the chosen setting immediately before softmax, and sample as usual. A multiplier of 0 makes all legal actions equally likely. A positive multiplier is an inverse temperature: ×0.5 is temperature 2. Positive scaling preserves the ordering, so a game that always selects its highest-scoring action would keep making the same choice. The exported checkpoint files here give each setting a stable identity for matches, replays and studies.

This equivalence also holds for the demo’s neural actor because its final output layer is linear. Across 733 positions from eight live-engine games, all five exported settings of each model reproduced the score-scaling distribution within 3 × 10⁻¹⁶ absolute probability. Whether a setting makes a better opponent still depends on measured match outcomes against the chosen Reference.

To try a checkpoint of your own, select its entry and write a scaled copy. For the bundled single-entry candidate::

    python3 scale_checkpoint.py experiments/local_checkpoint_v5/results/candidate.json --scale 0.5 --output half-candidate.json
    python3 demo.py --checkpoint half-candidate.json

This uses the same file format as the original model. For a multi-entry pack, pass ``--policy-key``. The utility accepts factors from zero to one and records the source file, model fingerprints and multiplier. For a supported Gym network it scales only the final output coefficients, preserving its learned features. In a separate `8,960-game network test <experiments/gym_scale_v5/README.rst>`_, the five observed scores rose with scale, but the adjacent gaps did not establish five distinct levels on either arena family. Measure the matchup before using those labels for a new model.

Two more difficulties without retraining
----------------------------------------

Run ``python3 demo.py --lineup midpoints`` to play with five opponents on the same fixed arena. Lower midpoint uses the average of Rookie’s and Regular’s weights. Upper midpoint averages Regular and Veteran. Each team uses one set of weights throughout its battle. **Match series** lets you compare any two of the five against Reference from both seats. For a two-decision example, use seed **876430005** with Reference west. Regular takes the stairs and Upper midpoint walks to the barricade after the same first move.

Across 1,024 fixed-board games per opponent, Rookie won 6.0%, Lower midpoint 16.1%, Regular 24.3%, Upper midpoint 36.3% and Veteran 44.4%. Counting draws as half a point, all four adjacent improvements met the registered confidence criterion on the fixed board and on the pooled Workshop layouts. Nine of 24 individual Workshop layouts had at least one reversal in the observed score order. The `midpoint study <experiments/midpoint_v5/README.rst>`_ includes the frozen protocol, checkpoints and complete outcomes.

Three live examples to present
------------------------------

Use the default rules v5 and leave Reference on its usual west side. A link ending in ``/?opponent=veteran&seed=269000061`` prefills the battle. Click **Fight** for autoplay. From the opening screen, **Start & step** plays exactly one decision and pauses. Click **Step** to show the second decision on cue.

* **Same model, three choices.** In the standard viewer, expand **Try Veteran’s openings** and choose an example. The link selects Veteran with Reference west. B1 starts at the East gate with the same legal choices and action probabilities in all three openings. On **641000031** B1 takes the stairs on its second action. On **641000084** it takes the ladder on its second action. On **641000035** it holds position immediately. Use **Start & step** and **Step** to show the choices live. In **Inspect decision**, Veteran gave the sampled stair move 13.9% on its turn, the ladder move 9.0% on its turn, and the opening Hold 6.7%. Each percentage describes a particular action from that position. Select **Movement trail** and B1 to follow its path. On a fresh random opening, **Find a moment** can advance to the next stair traversal, ladder traversal, or Hold by a fighter who could still move.
* **Same opening, different models.** Use seed **269000028** for both Rookie and Veteran. On decision one both move B2 to the east quay. On decision two Rookie takes the ladder and Veteran walks to the East barricade. Compare the models in **Inspect decision** while the board and legal choices still agree.
* **A learned combat choice.** Play Veteran seed **241000002**. At decision **37**, B1 successfully reloads its empty rifle. At **38**, B1 uses the remaining action to shoot and seriously injures A1. **Find a moment** advances live to the next matching event. Choose **Shot attempt** to include misses and blind fire, or **Injury from a shot** to stop at the next injury roll. The alternative probabilities under **Inspect decision** come from scoring that same pre-action state.

To demonstrate Regular against each neighboring tier, use seed **641000021** for Rookie and Regular. At decision two Rookie B1 aims while Regular B1 takes the stairs. On **641000020**, Regular B2 aims while Veteran B2 takes the ladder. The opening action and random draw match within each pair. The `paired-seat study <experiments/live_routes_v5/README.rst>`_ gives the probabilities and win rates from 2,304 fixed-arena matches.

To play and export the third example from the terminal, use ``python3 demo.py --play veteran --seed 241000002 --output example.json``. The command writes a new file. Omit the output argument to print the feed. Refresh an in-progress browser battle to restore it paused at the latest confirmed decision. The server can resume a battle while it is among its 32 retained matches.

For a projected talk, choose **Presenter view** after starting. It keeps the board, round, team counts, caption and playback controls on one screen. Pinned and seriously injured fighters count as on board until they go out. When a teammate helps with recovery, you can see both dice before the team chooses. Escape returns to the same battle. At full time, choose **Save replay** to keep the finished game. The projector names the next opponent. Click **New live fight** to stay on the projector and play a fresh seed from the same deployment. After the last opponent, the lineup starts again at the first.

The previous injury example remains available under ``python3 demo.py --rules-version 4``. Use Veteran seed 71000001 and seek an assisted recovery. On decision 38 B2 helps B1 roll a 6 and a 1. At decision 39 Veteran keeps the 1 and B1 survives with a flesh wound.

Saved matches and training layouts
----------------------------------

If a paused live game expires, **Recreate decision** opens its original seed, deployment and lineup in a new tab. Choose **Play to decision** to rebuild the visible position and continue. Normal refresh can recover this link when the tab has browser storage and displayed at least one decision.

Use **Open replay** in the viewer to inspect a saved file. The replay panel identifies the two recorded models by fingerprint when the file contains their weights. Older action-only recordings show that model identity is unavailable. The local server verifies each decision before displaying it. The scrubber accepts arrow keys, Home and End. A **Partial replay** opens at its saved history. When the server has the same rules and both exact checkpoints, **Continue live** starts a new paused match at the end of that history. It can continue through a server restart from the saved file, including both original policy sampling streams. **New live fight** starts a fresh match. An imported format 2 or newer replay carries the original policy probabilities. On a server running the same rules version, the inspector can compare those probabilities with an installed model at the selected decision.

The presentation arena stays fixed. For training and local experiments, ``workshop-v1-N`` generates a two-level arena with mirrored terrain, multiple routes, stairs, ladders, cover and sight blockers. Choose a map seed N from 0 to 4294967295. The match seed controls deployment, dice and sampled policy decisions independently. For example, ``python3 demo.py --play rookie --arena workshop-v1-27 --seed 17 --output workshop.json`` plays a battle on layout 27. Open the export in the viewer or pass that same arena name to ``GangEnv``.

For new training with rules v4 or v5, ``workshop-v2-N`` uses the same terrain design as version 1 for a given N and resolves near-tangent sight lines precisely. On map 512056, two nominally mirrored lanes graze their pillars. Version 1 let a fighter shoot down one side while its mirror was blocked. Version 2 treats both contacts as blocked. Existing v1 IDs retain the original behaviour for saved games and published experiments. The fixed presentation arena retains its authored cover placement, which is why the matched series tests both deployments.

What the difficulty experiment shows
------------------------------------

Rookie, Regular and Veteran are weights from updates 1, 11 and 64 of the same training run. Each update averages three independently trained replicas. All three use the same observation, legal moves, dice and linear model. Reference uses update 8. Selecting a different opponent changes only the weights.

=================  =============  =====  ===============  =================
Opponent           Opponent wins  Draws  Reference wins   Opponent win rate
=================  =============  =====  ===============  =================
Rookie             220            1906   946              7.2%
Regular            807            1768   497              26.3%
Veteran            1267           1617   188              41.2%
=================  =============  =====  ===============  =================

Each row covers 3,072 matches against the same Reference on 48 held-out layouts, with both deployments used on each of 32 match seeds per layout. The adjacent win-rate differences were 19.1 and 15.0 percentage points. Their simultaneous one-sided 95% lower bounds were 16.2 and 11.1 points. On the actual show board, the same tiers won 50, 151 and 311 of 768 battles each from the normal east seat. Regular drew 464 of those and lost 153. See ``experiments/middle_v5/README.rst`` for the checkpoint selection, score estimates and reproduction commands.

A separate 18,432-game study checked the difficulty order against three externally trained player policies and their three untouched initializations. On both the fixed board and the pooled unseen layouts, all six players preserved the order in outright wins and draw-adjusted score. On individual layouts the win order occasionally tied or reversed. These players share an architecture and training recipe. See ``experiments/crossplay_v5/README.rst``.

The original v5 evaluation remains available with ``--lineup legacy``. Rookie and Veteran won 7.0% and 41.6% of 1,536 games each on 24 other held-out layouts. Their weights and the original Reference are identical in both releases. That original release also tested how the fighters used ammunition.

Veteran chose Reload 3,495 times when other legal actions were available. Of its successful reloads, 343 left that fighter with an immediate legal shot. It fired on 332 of those occasions. See ``experiments/ammo-v5-results.rst`` for the full reload audit.

For the earlier sight-line release, use ``--rules-version 4``. On four held-out layouts the frozen v3 weights won 10.8% as Rookie and 45.7% as Veteran under v4 rules. The low tank blocks the lane between bridge and sump pit in both v4 and v5. The paired v3 and v4 study is in ``artifacts/sightline-v4.json``.

A separate v3 experiment compared training on three small workshop maps with training on 96, holding the number of games constant. Across six training pairs and 48 fresh test maps, the three-map learners scored 67.47% and the 96-map learners scored 64.97%, counting a draw as half a win. The difference fell below the prespecified three-point threshold. We use a small bank at this training budget. The study did not test sections of a single large arena. See ``experiments/arena-variety-results.rst``.

Turning the whole arena has a simpler answer for this policy. It sees graph routes, cover, height, distance and line of sight. Turning the stations, deployment and pillars together preserves those relationships. We rebuilt 16 maps under seven rotations and reflections. All 19,614 decisions across 224 matched game pairs retained their legal actions, features and outcomes. Run ``python3 -m experiments.arena_rotation`` to reproduce the check. Moving a stair connection or a cover position can change the choices the model sees.

Watch your team against different difficulties
---------------------------------------------

To keep a particular team model in the Reference seat and vary its opponent, start the offline viewer with that team's checkpoint::

    python3 demo.py --reference-checkpoint experiments/local_checkpoint_v5/results/candidate.json

Select Rookie, Regular or Veteran and click **Fight**. **Match series** measures two opponents from both seats using the same seeds. During live play, the Reference scoreboard shows the fixed team's checkpoint key. Match setup gives its file and model fingerprint. Held-out win rates are specific to the original Reference, so the custom setup shows measured series results as you run games. Both archive editions include the candidate used above.

With NumPy installed, a Gym network can also take the Reference seat. Set ``--reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516103:trained`` to use a trained replica. Add ``--checkpoint`` and ``--policy-key`` to make an additional local opponent available in the selector.

Watch your own linear checkpoint
--------------------------------

To compare the candidate with Veteran from a fresh checkout, run these commands from the repository root with Python 3.10 or newer::

    python3 scripts/requirements_check.py
    python3 demo.py --checkpoint experiments/local_checkpoint_v5/results/candidate.json

Open the address printed by the launcher, leave Reference in the west, enter seed **3970000002** and click **Fight**. The local candidate wins that opening and Veteran draws. On **3970000000**, Veteran wins and the candidate loses. The `paired evaluation <experiments/local_checkpoint_v5/README.rst>`_ gives the aggregate results and reproduction commands.

Load a saved training pack alongside the installed lineup. This example opens the actual v5 pack from the middle-checkpoint study and selects its Regular weights::

    python3 demo.py --checkpoint experiments/middle_v5/results/policies.json --policy-key regular

At http://127.0.0.1:8000, **Local checkpoint** starts selected. Click **Fight** to watch it play the installed Reference on the fixed arena. The setup shows the filename, selected key and model fingerprint. Its held-out win rate stays blank. **Match series** measures the games you run and reports their wins, draws and losses. The installed tiers retain their published evaluation figures.

For a seeded game with Reference in the east, save a replay to a new file and verify it independently::

    python3 demo.py --checkpoint experiments/middle_v5/results/policies.json --policy-key regular --play local --seed 42 --reference-side 1 --output local-fight.json
    python3 demo.py --verify local-fight.json

To produce a new compatible pack, run ``python3 -m experiments.ammo_v5 fit --workers 2 --output /tmp/necro-v5-fit`` and point ``--checkpoint`` at its ``policies.json`` with ``--policy-key veteran``. The v3 trainer ``python3 train.py --workers 2 --output /tmp/necro-v3-fit`` also writes ``policies.json``; use ``--rules-version 3`` to play that pack. A single-entry pack selects its only policy automatically, for example::

    python3 demo.py --rules-version 3 --checkpoint experiments/challenger-results/challenger.json

The loader reads format-1 JSON containing ``rules_version``, the engine’s ordered ``features`` list and ``policies``, an object that maps each key to an object with a numeric ``weights`` array. Each selected model needs one weight per feature, representable as a finite Python float. The maximum pack size is 2 MiB. If a pack has multiple keys, starting without ``--policy-key`` lists the choices. The server reads the pack once at startup. A saved replay embeds its weights and can be reopened without the pack. Continuing a partial match requires the matching installed models and rules.

Watch an external learner
-------------------------

To play a specific checkpoint from the external Gym trainer against the installed Reference, select its replica and training stage::

    python3 demo.py --checkpoint experiments/external_gym/results/actors.json --policy-key 516103:trained

This adds **Local Gym actor** to the ordinary lineup. The setup shows the file, replica and stage, and leaves the held-out figures blank. Use ``516103:initial`` to watch the same replica before training. For a terminal game append ``--play local --seed 42 --output actor-fight.json``. Replay verification needs NumPy and the saved replay file. Continuing a partial match also requires the original actor pack and selected entry.

To inspect a decision made by the trained neural player, launch the Gym archive with NumPy installed::

    python3 demo.py --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained

Choose Veteran ×0, Reference west and seed **131736972230440**. At decision two, A1 takes West barricade (29.1%). The most likely alternative was the ladder to West gantry (21.9%). Under **Inspect decision → How the actions scored**, compare the two actual input rows. Cover contributes +0.442 to the barricade’s score advantage, elevation contributes −0.270 and closing distance contributes +0.112. At decision eight the sampled move had lower odds than Aim. These contributions describe the difference in neural scores for the specified pair. Sampling still decides which action plays.

The inspector starts with the most likely unplayed action. If the recorded menu has other choices, select the fighter and action you want to compare. For example, keep the same Gym player, switch to Veteran ×0.25 and open seed **198205152417100**. At decision 42 A1 reloaded (34.9%). The default comparison is A2 crawling to West platform (16.6%). Select **A1 · Aim** (11.1%) to compare two actions by the same fighter. The empty rifle is common to both rows. A shot opportunity after reloading accounts for +0.532 of the +1.150 score difference.

Does the trained player use height? In the Gym archive, add the comparison copy with the direct height input set to zero::

    python3 demo.py --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained --add-opponent NoHeight experiments/external_gym/height_input/results/ablated.json 516101:trained

Choose Veteran ×0, Reference east and seed **974830023**. At decision four B1 takes the stairs. Under **Inspect decision → Compare policies here**, choose **NoHeight**. With the same random draw B1 would walk to East barricade. Expand **How the draw picked a move**. The two number lines use the game’s legal action order and mark the shared draw at 0.594284. Across 128 seeds in both seats, the original team made 0.85 more moves to elevated destinations per game than the modified team (paired 95% interval 0.43–1.27). The `height-input study <experiments/external_gym/height_input/README.rst>`_ includes the per-seat counts and model fingerprints.

Would taking the stairs help B1’s team win? From that exact position we forced each route once, then let the same original policies finish the game. Over 4,096 matched futures, taking the stairs scored 60.02% and walking to the barricade scored 59.34%, counting draws as half. The paired interval for the difference was −0.29 to +1.66 percentage points, leaving the better move unresolved. See the `route comparison <experiments/external_gym/height_input/route_continuation/README.rst>`_.

The neural comparison uses straight-line integrated gradients between the two inputs to allocate their score difference. The calculation interpolates feature values, including binary flags, and is specific to the selected pair and interpolation path. The `original integrated-gradients paper <https://proceedings.mlr.press/v70/sundararajan17a.html>`_ describes the method.

The optional Gym archive includes the Gymnasium adapter and trainer. Its ``START-HERE.txt`` walks through a one-game installation check, a full fit into a new directory, held-out evaluation, and loading the resulting weights in the viewer.

To train a distinct team, choose a replica seed and an empty output directory in the extracted Gym archive. This fits one network for 3,072 games. Evaluate its initial and trained stages on held-out layouts, then use it as the fixed player against all five Veteran settings::

    python3 -m experiments.external_gym.run fit --replica-seed 730101 --workers 2 --output my-team
    python3 -m experiments.external_gym.run evaluate --workers 2 --output my-team
    python3 demo.py --lineup scales --reference-checkpoint my-team/actors.json --reference-key 730101:trained

The trainer command ``python3 -m experiments.external_gym.run fit --workers 2 --output /tmp/necro-gym-fit`` writes a directly loadable ``actors.json``. Training requires Gymnasium and NumPy. Spectating a saved network needs only NumPy in addition to Python. Format 1 identifies the registered v5 Gym environment, 32 input features and 16 hidden units. The loader checks that environment’s fixed feature order and validates the selected network’s parameter shapes and values. A pack containing several entries lists its ``replica:stage`` options if you omit ``--policy-key``.

With NumPy installed, run ``python3 demo.py --lineup gym``. This uses a separate network trained through the public Gymnasium interface. Select **Initial weights** or **Trained weights** and keep the match seed to compare them against the same v5 Reference. The external learner's architecture and the game rules stay fixed.

For three opponent difficulties from one training run, use the optional `halfway checkpoint walkthrough <experiments/external_gym/training_stages/README.rst>`_ in the Gym edition. Against the fixed trained Gym player, the initial, halfway and final opponents won 1.86%, 9.25% and 14.92% outright on the same 2,048 seeds in both deployments.

Expand **Compare before and after training** and choose **Before training** or **After 3,072 games**. Each starts a live match and pauses on the first decision. You can switch stages at that position. The example uses seed **269000061** with Reference west. Initial weights make B2 hold position. Trained weights send the same fighter to the East quay. Both runs begin with identical deployment, priority and legal choices. Inspect either decision to compare the full action distributions.

The displayed network trained for 3,072 games. On 384 held-out battles against Reference it went from 11 to 69 wins, and from 35.7% to 49.6% score including half points for draws. This is one of three independently trained replicas, chosen by its seed ID. The three-replica study estimated a 15.8-point average gain in score on unseen layouts. Network replays embed the parameters of both models. NumPy enables live network games and verification of these files. See ``experiments/external_gym/README.rst`` for reproduction commands.

For the exhibition matchup, launch the Gym player with ``python3 demo.py --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained``. The five Veteran settings won 3.56%, 14.75%, 27.69%, 36.87% and 38.67% of games against that player on the fixed arena. The first three increases cleared the simultaneous uncertainty threshold. The last increase was +1.81 percentage points with an interval of −1.76 to +5.37. Each setting played the same 1,024 seeds in both deployments. The setup panel uses the measured counts when the installed model parameters match. See the `exhibition difficulty study <experiments/external_gym/exhibition_difficulty/README.rst>`_.

Saving a policy input
---------------------

To compare a new model against an earlier one, open the earlier replay and pause at a decision. Under **Inspect decision**, choose an installed policy in **Compare policies here**. Both columns score the legal actions from the same position. **Played** marks the recorded action. When the sampling draw can be reproduced, **Would play** marks the alternative policy’s choice using that same draw. The recorded choice stays visible, so a presenter can point out where the new model would assign a different probability. This requires embedded model weights and a viewer using the recording’s rules version. The model hashes distinguish checkpoints even when both are called Reference.

In a live battle or a verified replay, pause at a decision, expand **Inspect decision** and choose **Save observation**. To inspect a saved match, use **Open replay** first. The viewer can recover the input even when the recorded models are absent from the current lineup. The JSON contains the acting gang's feature rows and action mask immediately before that decision, plus the corresponding fighter/action pairs. To export the same input from a verified saved match, use ``python3 demo.py --verify example.json --observation 37 --output decision.json``. The feature rows use the precision seen by Gymnasium. With NumPy installed, run ``python3 -m experiments.external_gym.rollout --observation decision.json --show-actions`` in the checkout or optional Gym archive. The table pairs each legal action with the selected checkpoint’s probability and marks a fresh sample. Use the replay to see what the original team actually did.

Gym and training
----------------

``engine.Game(arena, seed)`` starts a turn-based environment. Read ``turn`` to identify the acting gang, ``legal_actions()`` for currently permitted fighter/action pairs, and ``features(action)`` for the policy inputs. Pass one legal action to ``step(action)`` to advance the match and obtain the event. ``snapshot()`` gives the spectator state. At ``done``, ``winner`` gives the winning side or ``None`` for a draw. The terminal reason distinguishes elimination from the round limit.

On a Ryzen 9 7900X3D with one CPU thread, the released 32-input, 16-hidden-unit network sampled an action from an already prepared Gym observation in 15.8 microseconds of CPU time at the median (19.0 at the 95th percentile). Selecting the same action from the spectator’s game state, including feature extraction and mapping probabilities back to legal actions, took 40.6 microseconds at the median (63.0 at the 95th percentile). The `inference timing report <experiments/external_gym/inference_timing/README.rst>`_ gives the actual game inputs, warm-up and run-to-run spread. Rendering and HTTP are outside both measurements.

A measured reproduction of the original v5 pack used two CPU workers on the test host. Fitting 23,040 training games and calibrating on 2,304 further games took 27.6 seconds. The reserved evaluation and fixed-board audit added 4.1 seconds. All four output files reproduced byte for byte. This timing covers this small headless simulation and its linear policies. The follow-up that reconstructed intermediate checkpoints and qualified Regular added 45.8 seconds. Both runs together took 77.5 seconds and reproduced all seven release files. See ``experiments/performance.rst`` for the hardware and timing breakdown.

For a small neural learner, training against a mix of Veteran ×0 and ×1 produced nearly the same held-out score as always training against ×0.5. At 1,536 games per learner and 12 matched training starts, the difference was −0.38 percentage points (95% interval −2.39 to +1.72). This comparison used unseen layouts and the two unseen opponents ×0.25 and ×0.75. The `opponent-variety study <experiments/external_gym/opponent_variety/README.rst>`_ includes both sets of trained weights and two reproducible games.

The original v3 trainer uses terminal returns of +1 for a win, 0 for a draw and −1 for a loss. It searches policy weights by evaluating opposite parameter perturbations against previous checkpoints on paired seeds and swapped sides. Three authored training layouts vary route connections, cover, sight blockers and deployment. Calibration selects the opponent checkpoints using fresh seeds on those same training layouts. The two evaluation layouts and the live arena are reserved from model selection.

* Run ``python3 -m experiments.ammo_v5 run --workers 3 --output /tmp/underhive-ammo`` to reproduce the original v5 ammo pack and its reserved evaluation. Select a fresh output directory for independent work.
* Run ``python3 -m unittest discover -v`` for regression tests.
* Run ``python3 train.py --workers 1 --output /tmp/underhive-run`` for a fresh training and evaluation run. Increase the worker count for parallel rollouts.
* Run ``python3 train.py --evaluate-only`` for the original v3 evaluation or ``python3 -m experiments.sightline_eval --workers 4`` to reproduce the v4 evaluation and fixed-arena comparison.
* Run ``python3 -m experiments.middle_v5.run fit --output /tmp/underhive-middle`` and then ``python3 -m experiments.middle_v5.run evaluate --output /tmp/underhive-middle`` to reconstruct Regular and its three-tier evaluation.
* Inspect ``artifacts/training.json`` for generation history and calibration. Inspect ``artifacts/evaluation.json`` for match outcomes by seed, side and layout.

Training your own policy
------------------------

``gym_env.GangEnv`` lets an agent control one gang against a frozen opponent. Its standard-library interface supplies 48 padded candidate-action rows, a mask for legal slots, and terminal rewards from the learner's perspective. Row indices belong to the current decision. ``info["actions"]`` provides their fighter, action and target. The environment runs opponent decisions on a separate random stream until the learner can act again.

To vary training layouts across episodes, pass a bank of names, for example ``arena=("foundry", "conduit", "workshop-v1-27")``. On reset the environment selects one member using a separate random stream. The returned ``info["arena"]`` identifies it. Setting ``env.reset(seed=17, layout_seed=4)`` holds the map draw independent of the match seed. With Gymnasium, use ``env.reset(seed=17, options={"layout_seed": 4})``. Selecting a single arena retains fixed-board behaviour.

The following baseline plays a complete episode choosing uniformly among legal actions::

    from random import Random
    from gym_env import GangEnv

    rng = Random(123)
    env = GangEnv(opponent="rookie", side=1, arena="foundry")
    obs, info = env.reset(seed=17)
    while True:
        slots = [i for i, allowed in enumerate(obs["action_mask"]) if allowed]
        slot = rng.choice(slots)
        obs, reward, terminated, truncated, info = env.step(slot)
        if terminated or truncated:
            print(info["winner"], info["reason"], reward)
            break

Elimination and the scored 18-round draw both terminate a match. For an external training cutoff, construct the environment with ``max_decisions=N``. That cutoff truncates the episode with a real next observation and legal-action mask for bootstrapping. Zero reward is returned at intermediate steps, with +1 for a win and −1 for a loss. Read ``env.feature_names`` for the column order. The original training environment defaults to v3. Pass ``rules_version=5`` to use the current presentation rules. A learner can score the rows and sample only legal slots. ``GangEnv`` and the native two-gang ``Game`` use the same rules and action features.

Gymnasium integration
---------------------

Install ``gymnasium==1.4.0`` in your training environment to use Gymnasium wrappers, vector training and NumPy tensors. Run Python from this directory and create the environment by its registered name::

    import gymnasium as gym

    with gym.make("gymnasium_env:Underhive/StandOff-v0", rules_version=5) as env:
        obs, info = env.reset(seed=17)
        while True:
            action = env.action_space.sample(mask=obs["action_mask"])
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                print(info["reason"], reward)
                break

To face a shipped Veteran scale in rules v5, use its viewer ID as the Gym opponent. For example, pass ``opponent="scale_25"`` to the environment, or run the external learner directly::

    python3 -m experiments.external_gym.rollout --replica 516101 --stage trained --seed 28088854854744 --side 0 --opponent scale_25

This reproduces the exhibited draw in 60 player decisions. The other available IDs are scale_0, scale_50, scale_75 and scale_100.

To train a new learner against the exact opponent you watched, pass its saved pack to the same environment. For example, this uses replica 516103 of the external Gym trainer as the opposing team::

    with gym.make("gymnasium_env:Underhive/StandOff-v0", rules_version=5, side=1,
                  opponent_checkpoint="experiments/external_gym/results/actors.json",
                  opponent_key="516103:trained") as env:
        observation, info = env.reset(seed=42)
        print(info["checkpoint"]["model_sha256"])
        observation, reward, terminated, truncated, info = env.step(env.action_space.sample())

For the single-entry linear candidate, set ``opponent_checkpoint="experiments/local_checkpoint_v5/results/candidate.json"`` and omit ``opponent_key``. Both options also work in ``GangEnv``. The environment loads the weights at construction. Its opponent identity matches the spectator, and reusing the match seed, seat and learner actions reproduces the same opposing decisions and dice.

Each observation contains a ``float32`` candidate matrix and an ``int8`` legal-action mask. Batch policies should apply each board's mask before sampling. An individual environment's ``action_space.sample()`` also samples uniformly from its legal slots. Gymnasium vector infos expose a winner on lanes that have one. Both seats and vector environments with different episode lengths are tested. The server and native environment continue to run using the Python standard library.

For a vector reset, pass a Python ``int`` to seed every lane consecutively or pass a list/array of integer seeds to set lanes individually. Gymnasium 1.4.0 dispatches a single scalar before calling the environment, so use ``int(seed)`` if that scalar came from NumPy. A shared ``options={"layout_seed": n}`` selects a repeatable map from each lane's arena pool. Individual resets and per-lane seed arrays accept NumPy integers.

After a training cutoff, bootstrap from the final observation's legal actions. With Gymnasium's default ``NEXT_STEP`` autoreset, the step that ends an episode returns its final observation; the next vector tick resets just those lanes. Exclude their reset-only tick from training. With ``SAME_STEP``, find the ending lane's final observation at ``infos["final_obs"][i]`` when ``infos["_final_obs"][i]`` is true. The ordinary observation already belongs to its next episode. With ``DISABLED``, keep the ending step's observation before calling ``vector.reset(options={"reset_mask": terminated | truncated})`` when at least one lane ended. A natural termination, including the scored round-limit draw, has an empty final mask and zero bootstrap value. The vector audit includes a Gymnasium 1.4.0 caveat for explicit resets with pipe-based asynchronous observations. See ``experiments/vector-audit.rst``.

Rules and scope
---------------

The private corpus covers 2,208 mechanics, 149 terms and 63 relationships across the 490-page PDF. Each mechanic has a callable procedure. The 324 qualified mechanical reviews explain cases where extra conditions, source conflicts or an agreed table ruling matter. Run ``python3 -m rules.neutral.executable check`` to replay 10,712 fixture cases and check 217 tactical-card rows.

For a source-linked, theme-neutral reading of the rules, open ``rules/neutral/review.html``. Each entry links to the original PDF page. The machine-readable source links are in ``rules/neutral/source-index.csv``, and the coverage ledger records which interpretations needed qualifications.

Run ``python3 -m experiments.corpus_conformance`` to compare live demo decisions with the executable neutral rules. Use ``python3 -m experiments.corpus_conformance --workshop`` for the same movement, action, combat and ending checks on three held-out layouts. Across 144 games, all 32,274 movement offers and 4,982 movements agreed with the public board. One graph edge costs one action even when two short edges would fit a single tabletop movement allowance.

On the fixed presentation board, across 17,352 ordinary decisions, the verifier rebuilt every available move and crawl from the displayed board edges, occupied stations, action budget and movement allowance. It checked the start, landing and route of 499 ladder moves, 519 stair moves, 5,539 walks and 523 crawls. Across 32 seeds, three opponent tiers and both deployment sides (192 games), all 3,831 shots matched on hit threshold and outcome. The 3,028 round starts matched on priority and readiness, including opening rerolls and 493 transfers on tied later rounds. The comparisons also matched suppression, 802 wounding hits and 685 resolved recovery choices. The independent supply procedure agreed on all 587 supply alerts, including 313 shots that emptied the rifle, and on all 422 reload attempts. At game end, 87 battles met the printed elimination condition. The other 105 reached the demo’s round-18 cap with both sides still present. The audit takes the demo rifle and board geometry as inputs and checks the shared combat procedures.


The supplied 490-page *Necromunda Comprehensive Rulebook*, revision 7.03 (p. 2), is the source. The printed page numbers used in the register match the 1-based PDF pages. The source file is ``rules/necromunda_Official-Rules.pdf``, SHA-256 ``2a2a744a87c8b13fec9d359664574fb602bcbfc8c818016d5d916b8692f94d78``.

``requirements.csv`` contains testable rules and demo decisions with acceptance examples. ``rules/coverage.csv`` maps the whole book to this milestone. ``scope.csv`` records product decisions and future work.

Each PDF-derived requirement lists its stable IDs in the ``Neutral mechanics`` column. The six explicitly source-based demo adaptations also name their related mechanics. Each adaptation’s requirement text records the simulator-specific choice, such as spending one action per graph edge. Looking up a requirement prints a direct link to each cited PDF page alongside links to its neutral entries. The ``Verification`` column names runnable Python tests, browser checks or published evidence for each requirement. Run ``python3 scripts/requirements_check.py R26 R27 --run`` to see the ammunition rules and exercise their acceptance tests. Use ``python3 scripts/requirements_check.py --page 44 --run`` to find and exercise both the source-derived ammunition rule and the demo adaptation for that page. From a neutral rule, use ``python3 scripts/requirements_check.py --mechanic m.prone_crawl --run`` to find and run the engineering acceptance test that cites it. A valid corpus rule without an explicit engineering link returns its review URL. Running the command without a filter validates the entire register. For example, ``python3 -m unittest test_ammo.AmmunitionTests.test_depletion_keeps_hit_wound_and_injury`` exercises the attack that empties a rifle.

Stand-Off (p. 337) supplies the round-end victory condition. The live version uses fixed crews, deployment and battlefield. Points for casualties, campaign rewards and cards have no effect. The gym adds a draw at the end of round 18 if both gangs still have fighters.

The combat subset uses two actions per ordinary activation, graph movement, one Strength 3 rifle, and unarmoured fighters starting with one Wound and Toughness 3. Cover belongs to the target's node and pillars block low sight lines. Prone targets in cover are hidden. Standing fighters can Aim. Ranged hits pin active fighters before resolving damage. Pinned fighters can hold, stand, crawl, or blind fire. Seriously injured fighters may crawl or spend their activation in place.

A damaging shot at zero Wounds rolls for injury. Flesh wounds reduce Toughness, serious injuries leave the fighter prone, and out-of-action results remove it. In the End phase the controlling policy resolves each patient's recovery. A standing ally on a connected same-level station can assist once and offer a choice between injury dice. For equivalent outcomes the engine keeps the first die automatically. The graph approximates half a Move with a connected destination within two board units. Recovery resolves before the Stand-Off victory check. Facing, target priority, Take Cover, melee, edge falls, group activations, ammunition, morale and campaign injuries remain outside this rules version.

V5 rolls a Firepower die on every shot. The ammo symbol triggers a 4+ check for the demo rifle, and a failed check leaves it empty after the triggering attack. Reload is a Simple action available to a standing or pinned fighter. Four additional action features expose rifle status and reload opportunities to both gangs.
