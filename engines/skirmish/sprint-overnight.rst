Overnight developer demo sprint
===============================

Saturday 21 November 2026, 10:23:38 pm to Sunday 22 November, 10:23:38 am in Sydney (AEDT). The private baseline is ``f03c4b0``. The earlier sprint and its final pacing ledger are in `sprint.rst <sprint.rst>`_.

Paused again at John's request — Monday 23 November, 12:28 am AEDT
-----------------------------------------------------------------

Wait for John's explicit go. The resumed sprint stopped with about 7h30
left before its scheduled cutoff. The audience presenter was stopped and
ports 8000–8006 checked clear. Before shutdown, the live game matched
the committed one-decision audience recording; the next choice remains
unrevealed. Use the recovery instructions under “Unanswered audience
question and next decision” below when resuming.

The last verified demo checkpoint is 06b02bb. Its portable Gym includes
the training-stage launcher, chronological menus, tracked fighter posture,
and Gym rollout opponent and timeline reporting. The full suite passed 203
tests at the last runtime change. The later opening study measured a median
first different action at decision 9 for Initial vs Trained on 128 matched
openings. The separate wiki has its own editing process.

An **unverified draft** of spoiler-free Match series prediction links is on
the private branch codex/paused-series-prediction-20261123 at 10a63cb.
Both shipped ZIPs remain at their verified versions. To resume the draft,
inspect its six-file diff against 06b02bb, then bring just that diff to a
new working branch. Keep later handoff edits when integrating. Before
shipping, check a fresh link for decision 1 and a later decision, stale
catalog rejection, refresh with an unanswered pick, refresh after revealing
and continuing, and a round trip through Match series. Rebuild both ZIPs
and run the browser regression plus existing prediction and series checks.

Resumed on Monday 23 November
-----------------------------

The private wiki and workflow checkpoint is ``56ff32a``. The resumed demo
uses the roughly 7h50 remaining at the pause, through 7:58 am AEDT on
23 November or until John pauses it. A single loopback presenter runs the
verified Gym archive with the NoHeight lineup on port 8005, under the
user unit ``necro-resumed-audience-56ff32a``. The saved audience game was
restored and checked at decision 1. A2 has walked to West quay. Obtain the
human prediction before advancing. The private archive and reconstruction
commands below remain the recovery path after the unit exits.

For the current three-checkpoint demo run ``python3 demo.py --lineup training-stages``
in the extracted Gym ZIP. A launcher in another directory can pass the absolute
path to demo.py; the preset locates both checkpoints beside the script.
The explicit command and preset produced byte-identical matched-series data.
The arena and Match series menus list measured stages in training order.
For a short sample, compare Initial and Halfway at seed 529603781. Each
opponent drew both deployments, despite their different held-out win rates.
Across 512 disjoint four-seed series in the registered ledger, Halfway
finished ahead of Initial on outright wins in 253, tied in 219 and finished
behind in 40. See the training-stage study for reproduction and other pairs.
The publishing workflow for wiki checkpoint 04312a3 also completed successfully.

To see what a fighter is doing between moves, choose Halfway, set the seed
to 115205811371518 and deploy Reference west. Follow A2 with Movement
trail. At decision 39 A2 is pinned at West barricade. By decision 41 the
caption describes A1 holding position; the trail still names A2's current
posture beside the last route. Rewind before the hit to see the status change.

The public Gym rollout now accepts an opponent checkpoint and key. For
fresh seed 191961521175616 the trained player east faced Halfway west and
won in 31 learner decisions (66 total). The rollout JSON includes both
counts, the final round and the ending reason for comparison with the viewer. Use the training-stage study's
rollout command with that seed and side 1 to reproduce the result.

Earlier pause at John's request — 22 November, about 2:33 am Sydney
-------------------------------------------------------------

The original sprint stopped early. The following records the state at that pause.
All seven sprint presenter services were stopped and ports 8000–8006
were checked clear. Training, qualification and endurance runs finished.
The localhost links further down are historical presenter addresses.
The release archives and evidence in this private checkout are the
durable handoff; temporary browser sessions are unnecessary.

Restart from the repository root
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* Standard-library live demo: ``python3 demo.py --lineup scales``.
* Trained Gym player versus five Veteran settings: with NumPy installed,
  run ``python3 demo.py --lineup exhibition``.
* Three opponents from the same training run: use the command below.
  Open the printed localhost address and choose **Compare training stages**.
  Select a checkpoint, pick one of the ten legal actions at decision 21,
  then press **Step**. Each checkpoint runs the first 21 decisions live.
  For an unfamiliar fight, clear the seed and choose **Fight**.

::

    python3 demo.py --lineup training-stages

The same commands work from the extracted stand-off-demo directory of the
appropriate ZIP. Both archives are in dist/. Python 3.10+ runs the standard
edition. The Gym player needs NumPy; fitting a new player also needs Gymnasium.
See START-HERE.txt in the archive for the tested dependency versions.

What was established
~~~~~~~~~~~~~~~~~~~~

* One fixed board, one team policy per side. Three saved stages won 1.86%,
  9.25% and 14.92% outright against the fixed Gym player. The
  `stage study <experiments/external_gym/training_stages/README.rst>`_
  includes seeds, both seats, confidence intervals, exact model identities,
  training and evaluation commands, and the per-game ledger. This finding
  covers one training run. The separately `measured Veteran settings
  <experiments/external_gym/exhibition_difficulty/README.rst>`_ offer
  a second way to vary difficulty. The two strongest Veteran settings
  were not clearly distinguishable on outright wins.
* A developer changed a learning rate, trained through the public Gym,
  loaded the resulting model in the viewer and verified a downloaded decision.
  See the `developer guide <experiments/external_gym/README.rst>`_.
  The `one-versus-four training arena comparison
  <experiments/external_gym/training_layouts/README.rst>`_ left the
  default training layout recipe in place.
* The 34-game endurance run finished, including cache eviction and offline
  recovery of the oldest exported match. The sections below record
  the archive, viewer and study checks. No load job needs restarting.

Release verification
~~~~~~~~~~~~~~~~~~~~

The full Python suite passed 201 tests. Chromium exercised the existing
opening and live prediction flows and the three-stage stop at decision 21.
The stage checks covered both screen sizes, refresh and rejection of a link
from a different lineup. From the repository root, run ``python3 -m unittest discover -q`` with the Gym dependencies installed.
The release ZIP SHA-256 values are::

    standard  d17de8143cb3f39e044ab3e461bc76e87fc5127e6924fc720fc9a57d7c960caf
    Gym       02dfd0a95867667cde595984e61241d57c55885aac97545d441f90b353bc1599

Unanswered audience question and next decision
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

No human prediction or enjoyment rating was recorded. The pending prompt
asks what A2 will do from West quay against Veteran ×0.5. The private
one-decision save is ``testdata/paused-audience-6352757339287.json.gz``.
To recover exactly where the audience left off after John says go::

    gzip -dc testdata/paused-audience-6352757339287.json.gz > /tmp/audience-6352757339287.json
    python3 demo.py --lineup exhibition --add-opponent NoHeight experiments/external_gym/height_input/results/ablated.json 516101:trained

Open the JSON with **Open replay**, choose **Continue live**, and leave the
match paused at decision 1. Obtain the spectator's choice before stepping.
Record their own reason and whether they could follow the outcome. Use that
observation to choose the next improvement. If nobody is present, a new
session can report the current state and wait. Automated choices in the
rehearsals below are not audience feedback.

Keep the ladder event, new combat systems, ragdolls, extra demo arenas and
individual communicating fighters deferred. The neutral corpus and human wiki
have separate ownership; start from ``rules/neutral/STATUS.md`` for that work.
Keep the repository private.

A short live demo for developers
--------------------------------

1. Open the `Gym exhibition presenter <http://127.0.0.1:8006/>`_. Under **Compare live openings**, choose **Veteran ×0**. When B1 reaches East quay, let the audience pick its next action and press **Step**. Repeat from **Compare live openings** with **Veteran ×1**. B1 aims under ×0 and climbs the ladder under ×1. Both games use the same seed, board, Gym player and rules. Match setup shows how often each opponent won against this player across 2,048 games.
2. Open the `height walkthrough <http://127.0.0.1:8005/?opponent=scale_0&seed=974830023&reference_side=1&series_identity=62d877ad8e12e0bbc39cce967b17eac873df178a93c4e4996f6292ec05dda0c6&decision=4&choice=%5B2%2C%22move%22%2C%22perch%22%5D>`_. Choose **Play to decision 4**. B1 takes the stairs. The decision inspector opens automatically. In **Compare policies here**, select **NoHeight**. B1 would walk to the barricade with the identical draw when the trained network's direct height input is switched off. The counterfactual changes one input, and the two policies still obey the same rules.
3. For an unfamiliar game, choose a Veteran setting, clear the seed and start a fight. The latest portable viewer lets a spectator pause and pick **Available actions → Predict next action** before pressing Step. Let the audience choose when to pause.

The first two links replay their starting positions by running the policies live on this host. For another laptop, extract the Gym ZIP and run ``python3 demo.py --lineup exhibition`` with NumPy installed. Its START-HERE.txt also gives the height walkthrough command. The standard ZIP offers its own opening comparison with the stock Reference player.

More presenter examples
-----------------------

For a developer walkthrough, open the `neural route comparison <http://127.0.0.1:8004/?opponent=scale_0&seed=131736972230440&reference_side=0&decision=2&choice=%5B0%2C%22move%22%2C%22west%22%5D&series_identity=080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a>`_ and choose **Play to decision 2**. Expand **Inspect decision → How the actions scored** to see the contribution of cover, height and closing distance. The `recovery and reload example <http://127.0.0.1:8004/?opponent=scale_25&seed=198205152417100&reference_side=0&decision=41&choice=%5B1%2C%22recover%22%2Cnull%5D&series_identity=080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a>`_ starts one decision before the team chooses among seven actions. Play to decision 41, consider the next move, then press **Step** and compare with **A1 · Aim**. Both links build the position live on this host. The loopback service ``necro-sprint2-neural-presenter.service`` pins the Gym archive from ``278155a`` (SHA-256 ``24cdb96227b888e44868b12634c7ccd4cb107374c0225fdb5e2c6bb473f83a64``) until the sprint deadline. Outside that window, launch the Gym archive with the command in the README and use the same opponent, seed and deployment.

Open the `prediction presenter <http://127.0.0.1:8003/>`_ for the current audience exercise. In **Compare live openings**, pick a game and wait for B1 to reach East quay. Under **Your prediction**, choose one of B1’s five legal actions and press **Step**. The game compares the pick with the sampled action. Exploring a route on the board leaves the selection untouched. The pick stays in the tab’s history and survives refresh. A spectator who rewinds after seeing the outcome can review their original choice. The service ``necro-sprint2-predictions.service`` serves archive SHA-256 ``03dc52454b1302ec1c3670a3ef17f54ebffee415022a04ba14290288b1a77ec1`` on loopback until the deadline. Packaged Chromium checks exercised all three opening choices at phone and desktop sizes, including a correct Hold prediction, an incorrect Aim prediction, a correct ladder prediction, and skipping the question. The full suite passed 173 tests. Audience reactions still require a human session.

The earlier `three-opening presenter <http://127.0.0.1:8002/>`_ also runs on this host. Launch either portable archive locally with ``python3 demo.py --lineup scales``. Expand **Compare live openings**. The first two choices vary the weights using seed 11. The last two keep Veteran ×1 fixed and change the seed. All three games pause at East quay for a prediction. The service ``necro-sprint2-openings.service`` serves the verified standard archive (SHA-256 e47f8ab4e28da7fa98ce0f672b70eaed9ec20663aeed0dd1dc75e0261af62602) on loopback until the deadline. The earlier presenter on port 8000 serves f03c4b0.

First spectator observations
----------------------------

In seed 10195216629727, choose Veteran ×0.75 with Reference east. At decision three B1 arrives at East stairwell. Ask a spectator to pick the next route before pressing Step. B1 walks to East barricade at four. The complete 56-decision match verified from its replay.

A second fresh game, seed 126993041228380, put Reference west against Veteran ×1. All 90 decisions ran in the ordinary viewer. At decision 78 the last Reference fighter blind-fired and seriously injured B2. The caption showed the hit and wound rolls. The replay also recorded the injury die, a 5. The current archives show the recorded injury die after the hit and wound rolls in the presenter and the decision inspector. Decision 17 shows a flesh wound on a 1, and decision 77 shows the separate compulsory recovery roll. Older replays without a recorded shot injury keep the hit and wound caption. These observations come from automated walkthroughs. First-time human reactions remain unmeasured.

Reproducing a spectator decision in Gym
---------------------------------------

Open the same seed at decision 78 in the `injury-die presenter <http://127.0.0.1:8001/>`_ (release 477d352). Save the observation under Inspect decision. In the optional Gym archive, run ``python3 -m experiments.external_gym.rollout --observation decision-126993041228380-78.json --show-actions``. The trained 516101 checkpoint gave A1 12.374% to hold, 13.840% to stand and 73.786% to blind-fire at B2. All three underlying probabilities exactly matched the same checkpoint in the viewer’s comparison. The acting Reference policy had assigned 71.1% to the shot. The external sample uses its own seed. To inspect an unfamiliar movement decision, use an observation from the current archives to see the destination labels for that particular board.

Bounded projector rehearsal
---------------------------

One fresh headed game on f03c4b0 at 1× used seed 238239089369786, Reference west against Veteran ×0. The presenter ran for 121 seconds and issued 76 step requests. Reference won. The exported replay independently verified all 76 decisions (SHA-256 97cd42db63b374776b8fe0957c5aeef4aff927ee9f3ee7c9bd87fedc67361a18). The isolated service reported a 389.7 MiB memory peak, zero swap use and successful exit. Host available memory exceeded 36 GiB at both endpoints. The earlier projector failure occurred during a host-wide out-of-memory event. This rehearsal establishes single-match operation under the observed load.

A live ladder prediction
------------------------

Open either the `Veteran ×0 opening <http://127.0.0.1:8001/?opponent=scale_0&seed=238239089369786&reference_side=0&decision=3&choice=%5B2%2C%22move%22%2C%22dock%22%5D&series_identity=48e66c0b48c826ee496ca639aa1e0df965bafa43188e8d853d574c69969867d9>`_ or the `Veteran ×1 opening <http://127.0.0.1:8001/?opponent=scale_100&seed=238239089369786&reference_side=0&decision=3&choice=%5B2%2C%22move%22%2C%22dock%22%5D&series_identity=48e66c0b48c826ee496ca639aa1e0df965bafa43188e8d853d574c69969867d9>`_ and play to decision three. B1 is at East quay. Invite someone to choose between the ladder to East gantry and the flat route to East barricade. Step once. At ×0 B1 climbs, and at ×1 B1 takes the flat route. This seed came from the normal-speed projector rehearsal. Both live matches reproduced the same three preceding states, the same input to the policy at decision four, and the same random draw (0.628332). At ×0 all five actions have 20% probability. At ×1 the barricade has 81.4% and the ladder has 9.0%. This explains how the sampled route can differ. For the frequency of ladder use across games, see the `paired ladder study <experiments/policy_scale_v5/ladder/README.rst>`_.

Immediately after either move, neither side has an in-range unobstructed opponent. Reference’s A2 acts next and can hold, aim or walk to West quay in either position. The route changes position before it changes the shooting menu. To inspect the fork in the current archives, compare the two policies at decision four. Their probability columns mark **Played** and **Would play** for the common draw.

For an audience asking whether one model repeats the same move, keep Veteran ×1 and Reference west. Use seed 834120007 and then 834120128. B1 reaches East quay in both, then takes the barricade in the first and the ladder in the second. The `fixed-policy opening study <experiments/policy_scale_v5/opening_variety/README.rst>`_ counted all five choices in 465 matching positions.

Reading the climb on the board
------------------------------

In the different-seed ×1 opening, B1 climbs the eastern ladder at decision two. On a phone, the board highlighted the climb in orange while the LADDER sign pointed across the board to the unused western ladder. The current archives place the sign on the active climb. Following a particular fighter's trail gives that fighter's connector priority. With neither an active climb nor a trail for that connector type, the board uses its ordinary reference sign.

Following the last fighter
--------------------------

In the three-game rehearsal, seed 223232959553753 put Reference west against Veteran ×0. At decision 65 B1 was the last Veteran fighter. A flesh wound took B1 from two Toughness to one. In the current viewer the caption explains that a further flesh wound would remove B1. Step again. A2 hits but fails to wound, and at decision 68 B1 blind-fires and seriously injures A1. The Veteran policy gave that attack one chance in five. The shot then needed a 5+ to hit. B1 survived until the round-limit draw.

Why a fighter can act twice across rounds
-----------------------------------------

In the same match A2 fired at decision 65 to end round 10. Reference won priority for round 11 by 5–1 and chose A2 again at 66. The viewer now shows the new round, priority winner and rolled values alongside the next actor. For a tied roll use seed 64205230040840, ×0.25 against Reference west. B1 climbs at decision 15. On a 4–4 tie the rules pass priority from Reference to Veteran, so B1 can act again at 16. Of 478 round transitions in the previous sprint’s 32 verified projector matches, 254 had consecutive decisions from the same side and 116 from the same fighter. These counts include end-phase recoveries. The cue matched all 478 transitions, including 84 ties.

A target difficulty for developers
----------------------------------

The registered one-in-four test used older results to select ×0.40 before playing 6,144 fresh games at three strengths. The candidate won 579 of 2,048 matches (28.27%). Its 95% seed-paired interval of 26.32–30.27% crossed the upper 29% acceptance limit. Veteran won 24.12% with Reference west and 32.42% with Reference east. Use the `target study <experiments/policy_scale_v5/target_win_rate/README.rst>`_ to demonstrate calibration and its limits. In a clean standard archive the public scaler regenerated the candidate byte for byte. Seed 845130512 reproduced a win in 53 decisions with Reference west and a draw in 122 with Reference east.

Three successive fresh games
-----------------------------

In one normal-speed Chromium tab on release 21d4f56, the next-fight control kept Reference west while changing the opponent from ×0 to ×0.25 and then ×0.5. The fresh seeds were 223232959553753, 15256443958928 and 271109431921298. All three games drew at the round limit. The presenter issued 109, 111 and 100 step requests, and independent replay verification reproduced all 320 decisions. After 8 minutes 32 seconds the rehearsal exited successfully with zero browser errors, a 390.6 MiB service memory peak and zero service swap. These two handoffs establish that a presenter can continue a series in one tab. They also leave a spectator question open: what moment would a viewer remember after three draws?

Revisiting a drawn game
-----------------------

At the end of the three normal-speed games, the last removal that left one team with a sole fighter had happened at decision 39 of 109, 63 of 111, and 42 of 100. The presenter now offers to revisit that recorded removal from a round-limit draw, then return directly to the result. Across the previous sprint's 19 projector draws, 16 had an eligible earlier removal. The earliest of those review points was 83 decisions before the finish. This gives a presenter a concrete moment to discuss without assigning a winner or claiming it decided the match.

The one registered recalibration used the failed candidate's data to select ×0.35. It won 1,019 of 4,096 independent fixed-board matches (24.88%); the paired 95% interval of 23.56–26.17% fell inside the 21–29% acceptance band. The full comparison played 8,192 games with both seats and both settings. In the portable demo, use the two commands in the main README to create and play this checkpoint. With seed 856240000 and Reference west, both settings take the same first eight actions. At decision nine ×0.35 goes to Sump, while ×0.40 goes to East stairwell. The `confirmation report <experiments/policy_scale_v5/target_win_rate/recalibration/README.rst>`_ includes both trials' distinct roles.

For offline onboarding, the calibrated checkpoint recipe and its held-out result are now in START-HERE in both archives. From a fresh standard extraction, Python with site packages disabled derived the ×0.35 checkpoint and loaded it under Calibrated in the browser. B1 moved to Sump at decision nine. The game ended at 69, and the packaged replay verifier reproduced every decision.

Changing the player used to measure difficulty
---------------------------------------------

Keep the calibrated ×0.35 opponent fixed and switch the player model. On 512 new seeds with both deployments, the target won 355 games against Rookie, 255 against Reference, 218 against Regular and 121 against Veteran, out of 1,024 games per pairing. After accounting for all three comparisons, the Regular–Reference difference remained uncertain. For a live example, put the player west and use seed 867350000. The target wins against Rookie and loses against Veteran. See the `player transfer report <experiments/policy_scale_v5/player_transfer/README.rst>`_.

A teammate moves into reach
---------------------------

In the normal-speed Reference-east rehearsal, seed 32452160275897, Reference's B1 seriously injured Veteran ×0.25 fighter A1 at decision 45. Open the scales lineup, select Reference east and this opponent and seed. At 47, A2 walks from West quay to West barricade. In the current archives the caption identifies the new opportunity to help A1 recover. At 50, Available actions includes both a solo roll and recovery with A2. The team takes help at 51 (51.88%) and keeps die 3 at 52 (45.58%), leaving A1 seriously injured. The other die, 1, offered a flesh wound. The link to decision 46 on the pinned prediction presenter reproduces the same game with the earlier movement caption. The viewer cue describes the change in reach during the move. Later moves and dice still determine whether a recovery takes place.

Both rebuilt archives passed the full 173-test suite. On the standard archive, a Chromium review of all 3,002 frames from the prior 32 normal-speed games agreed with the engine's assistance map at every decision. Seven moves in seven games brought a standing fighter into range of an already seriously injured teammate. This historical cohort used Reference west. Live checks also exercised the Reference-east example, both sides' fighters, phone layout, and incomplete legacy frames.

In a separate registered `positioning study <experiments/team_support_v5/positioning/report.rst>`_, 512 complete games supplied 183 positions where the standing teammate could enter assistance range or take another action. Scored on the identical team menus, three external Gym replicas assigned an average 21.28% probability to those moves before training and 24.11% afterward. The paired change of +2.82 percentage points (95% interval +1.10 to +4.58) fell below the registered five-point threshold. Two replicas increased and one decreased. This measures immediate move probabilities on these positions. It leaves open whether moving into range led to actual assistance or improved play.

One full opponent rotation with Reference east
---------------------------------------------

A headed Chromium presenter on the archived standard ZIP from ``7146ec2`` ran six fresh live games at 1×. Five presses of **New live fight** advanced through Veterans ×0, ×0.25, ×0.5, ×0.75, ×1 and back to ×0. All six seeds differed. Reference stayed east, with B1 and B2. The presenter preserved its tab across all five handoffs and displayed the surviving fighters and result recorded by each exported replay. The packaged verifier reproduced 491 decisions, matching the 491 live step requests. Elapsed time was 13 minutes 6 seconds. The isolated service exited successfully, hit a 422.6 MiB memory peak and used up to 18.3 MiB of swap. The browser logged zero errors. These six fresh matches exercise the controls and seat labels. The difficulty comparisons use separately paired seeds and both deployments.

In the last game, seed 262332591155509, Reference still had B1 and B2 against Veteran's lone A2 at the round limit. The presenter correctly called a draw. The `six-game ledger <experiments/projector_pacing/east-cycle.csv>`_ lists the other fixtures and their exact replay digests. To reproduce this one, run ``python3 demo.py --lineup scales --play scale_0 --seed 262332591155509 --reference-side 1 --output east-wrap.json``, then ``python3 demo.py --verify east-wrap.json``.

Measuring a developer's own difficulty target
---------------------------------------------

The portable Match series already generated honest paired fixtures on both deployments and could replay any measured game. A sealed-archive trial exposed a different need. Comparing Calibrated to Veteran for two fresh seeds gave the scaled opponent zero outright wins, two draws and two losses. The viewer correctly showed 0% wins. Interactive series accepts up to 24 seeds per run and the result alone cannot answer whether one candidate reliably lands in a particular win-rate band.

Both archives now offer ``demo.py --calibrate`` with existing installed or local checkpoint options. The README and archive start guide give a complete example. On seeds 890361000 through 890363047 against the standard Reference, ×0.35 won 446, drew 1,209 and lost 393 with Reference west. With Reference east it won 550, drew 1,226 and lost 272. The pooled rate was 24.32% (996/4,096). The 95% Hoeffding interval, treating each pair as one independent bounded seed block, was 21.32–27.32%, inside the prespecified 21–29% band. The release also reports intervals outside or overlapping a target, handles constant small samples and permits omitting the target. This calculation is conditional on a fixed tested policy and range. The previously published bootstrap measurements remain separate.

Both ZIPs reproduced the independent seat totals using Python with site packages disabled. At the first seed, the report's viewer link opened a fresh Reference-west match. Chromium played all 100 decisions to the 18-round draw. Every recorded decision matched the command-line fixture. The full test run passed 178 tests.

Opening a calibration link on another lineup
------------------------------------------

A report for the locally named Calibrated opponent was opened on the stock scales viewer. Its previous error directed the developer to Match series, which could not supply that checkpoint. The released viewer now points to the original lineup and checkpoint launch options. Both Start and Step stay disabled for the mismatched fixture. A packaged Chromium run reproduced the error and the corrected guidance; linked decisions from matching setups still reproduce on both deployments. All 178 tests passed.

Choosing an opponent separately for two player models
----------------------------------------------------

The registered one-pass selection used the released calibration CLI from ``19eafab`` to tune against Rookie and Veteran players, then assessed the chosen opponent and the original ×0.35 setting on fresh seeds with both deployments. The budget was 3,072 tuning games plus 16,384 qualification games. The prescribed choices were ×0.21 against Rookie and ×1 against Veteran. Compared with ×0.35 on the same qualification seeds, opponent wins moved from 32.89% to 20.68% against Rookie and from 10.23% to 19.19% against Veteran. The simultaneous intervals, 17.41–23.95% and 15.92–22.46%, each crossed the lower edge of the 21–29% target band. The common-target test did not pass. Against Veteran all three tested grid points fell short of 25% in tuning, so the protocol selected the closest endpoint. The first qualification fixture at that endpoint saw two full-strength Veteran policies draw after 103 decisions. An independent run with two workers from the pinned archive reproduced every result file byte for byte. This result concerns simulated players, the chosen grid and this board.

Identifying the player during a live game
----------------------------------------

With Reference west against Veteran ×0.5, seed 15166056097032 opened with A1 aiming under both the Rookie and Veteran player checkpoints. The two models assigned that choice 13.4% and 9.5% respectively, but the old Presenter looked identical. Custom live player games now show the checkpoint key under Reference on the scoreboard. The setup still holds the full fingerprint. An imported replay omits the local key; it must be established again if the game continues live. The checks covered both deployments, phone and desktop, long keys, refresh and stale continuation metadata. To reproduce the comparison, run the scales lineup with ``--reference-checkpoint experiments/middle_v5/results/policies.json --reference-key rookie``, then with ``--reference-key veteran``.

What the trained Gym player scored
----------------------------------

The 30-minute Gym rehearsal began on release ``a6c5e24`` with seed 131736972230440. Reference west used Gym actor ``516101:trained`` and Veteran ×0 played east. The full 116-decision first game drew at the round limit, and its live export matched an independent headless replay exactly. Its earlier inspector showed the selected and alternative probabilities. The current archives add the two input values and their straight-line integrated-gradients contributions when the recorded network and numerical precision support them.

At decision two, A1 chose West barricade over the West gantry alternative (29.07% vs 21.88%). Cover (+0.442) and closing (+0.112) favoured the sampled route. Elevation (−0.270) favoured the alternative. Their sum is +0.284 log-score units. At eight, A1 went to West stairwell (9.09%) while Aim had 17.87%; the table sums to −0.675. The signs and units describe how the two scores compare under this particular feature interpolation. The stochastic action uses the whole legal menu.

An independent 48-node quadrature in a cleanly extracted Gym archive reproduced the feature contributions for all 68 eligible Reference decisions in the actual live export (largest absolute term difference below 3.34e−16). Two of those comparisons had identical rows, and two further decisions had only one legal action. Chromium exercised #2 and #8 from live play and replay import at 390px; 179 tests passed. The README gives the exact live launch command.

Choosing the comparison action
------------------------------

In the second fresh Gym rehearsal game, seed 198205152417100, A1's rifle ran empty at 29. A1 failed to reload at 39, succeeded at 42, and fired at 43. At decision 42 the team gave Reload 34.91%, A2's crawl 16.63% and A1's Aim 11.06%. The original scorer always compared Reload with the crawl. To ask about two choices by A1, open **How the actions scored** and change **Compare action scores with** to **A1 · Aim**. The same fighter has an empty rifle in both input rows. The difference in shot opportunity after reloading contributes +0.532, the reload flag +0.462 and the aim flag +0.156 to the +1.150 contrast. The separate 4+ reload check also succeeded.

The selector uses recorded legal actions and starts with the most probable unplayed choice. It works for both supported policy types and for verified replay imports. In the second match's 43 eligible Gym team decisions, an independent 32-node numerical integration checked all 186 possible comparisons. The archive reported contributions for 185; the largest per-feature error was below 2.23e−16. At #8 two moves had identical input rows and their recorded probabilities differed by roughly 3e−17. The numeric-limit result withheld a misleading score ordering. Packaged Chromium verified keyboard selection, live and imported requests, and stale-response handling on a phone viewport.


Same Gym player, same opponent, two routes
-----------------------------------------

Open the `first West quay arrival <http://127.0.0.1:8004/?opponent=scale_0&seed=131736972230440&reference_side=0&decision=1&choice=%5B0%2C%22move%22%2C%22quay%22%5D&series_identity=080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a>`_ and the `second West quay arrival <http://127.0.0.1:8004/?opponent=scale_0&seed=58728128733119&reference_side=0&decision=3&choice=%5B0%2C%22move%22%2C%22quay%22%5D&series_identity=080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a>`_. Choose **Play to decision** in each window. Both pause just after A1 walks onto West quay. Predict the route and press **Step** once in each. Both games use Reference west with the same trained Gym actor against the same ×0 Veteran. A1 takes the flat route to West barricade in the first and climbs the ladder to West gantry in the second. The five legal actions, action mask, feature rows and every recorded action probability were identical. Barricade had 29.07% and the ladder had 21.88% in both. The scenes were found during exhibition games one and three; the third originally used ×0.5, so we explicitly replayed it against ×0 before publishing the pair. The evidence concerns the model's inputs at these two decisions, not identical match histories or route frequencies.

Half-hour exhibition with a trained Gym player
---------------------------------------------

One headed Chromium tab ran the released Gym archive from ``a6c5e24`` with Reference west, player ``516101:trained`` and the five linear Veteran scales. At normal speed it completed 12 fresh games in 31 minutes 50 seconds. The final game was the first to finish after the 30-minute boundary. Eleven Next presses produced 11 new games, including two wraps from ×1 back to ×0. Opponent IDs, visible player key, seat, model fingerprints, survivor labels and winners matched all 12 exports. The verifier reproduced every one of the 1,192 live steps. Eight games drew, the Gym player won once and the opponents won three times. This single-deployment series demonstrates the spectator flow; the paired difficulty studies measure comparative strength.

The isolated service finished cleanly, used 242 seconds of CPU, peaked at 485.5 MiB of memory, and used zero swap. The minimum host available memory in the guard samples was 29.76 GiB. There were no browser errors. Twelve games fit inside the server's 32-match retention limit. See the `fixture ledger <experiments/projector_pacing/gym-exhibition.csv>`_ for every seed and replay digest. To reproduce the 53-decision Gym victory, use seed 101169622537677, Veteran ×0.25 and player west: A2 aims at 51, seriously injures B2 at 52, and B2 is removed on its recovery roll at 53. The separate audience presenters on ports 8003 and 8004 remain available until the sprint deadline.

Recreating a paused game after eviction
---------------------------------------

The live server retains the 32 most recently used matches. A successful lookup renewed an old match after 31 others had started. After 32 further creations without touching it, its replay and step endpoints both returned 404. The old viewer still held its four frames and could rebuild them from a manually copied decision link, but Step advised retrying the expired ID, and a normal refresh lost that link.

The current archives offer **Recreate decision** on confirmed expiry, including in Presenter view. A normal reload can recover the visible decision from a small tab-local record when browser storage is available. The link carries the original seed, deployment, checkpoint identity and expected action. It opens the matching setup and waits for **Play to decision**. A changed lineup blocks playback. A temporary service failure keeps the ordinary retry path.

In an independent packaged run, a fresh seed 109597750929607 against Veteran ×0.75 with Reference east expired at four decisions. After a normal refresh, the link opened a new match ID. Its initial state, both models and all four decision records matched the original, then Step played decision five. The 32-match cap stayed in place. Browser checks covered paused review, actual eviction, transient failure, disabled storage, and missing or mismatched recovery details. All 179 tests passed.

Reading the ladder movement on the board
----------------------------------------

A mid-climb frame on the released board showed A1 sliding along the highlighted ladder in the same upright pose used on a flat route. Both portable viewers now draw alternating hand and foot contacts along the projected ladder while the fighter is moving. On the two-route Gym walkthrough, compare the flat move on seed 131736972230440 at #2 with the ascent on seed 58728128733119 at #4. In the latter match A2 descends the west ladder at #20 and B2 descends the east ladder at #48. Browser checks verified the animated limb positions at 390×844 and 1280×720, the upright fighter IDs, and immediate settled positions for reduced motion. The pinned presenter on port 8004 runs the earlier board; extract the current ZIP for the climbing animation. All 179 tests passed.

How early the five opponents can be identified
---------------------------------------------

The `opening identification study <experiments/policy_scale_v5/observer/README.rst>`_ used all five settings, 512 fresh seeds and both deployments. A model-aware observer saw the probability that each candidate assigned to each actual opponent action given the current position. After four opponent decisions it identified the correct setting in 34.04% of 5,120 openings (simultaneous 95% interval 33.11–34.98%, chance 20%). When told only the two endpoints were possible it identified the correct one in 82.03% of endpoint openings (80.27–83.74%, chance 50%). Intermediate settings were often mistaken for endpoints. These measurements do not establish that a human can recognize difficulty in four moves.

For a revealing counterexample, run the scales lineup on seed 923690000 against ×0.5 with Reference west. B1 moves to East quay at decision 3 and East barricade at 4. By the eighth opponent choice, at decision 18, the observer has favoured ×1 after each choice. The live browser reproduced the eight events. Its comparison endpoints independently confirmed all 40 candidate probabilities, including the original ×0.5. The compressed ledger and summary reproduced byte for byte from the standard archive.

Checking the standard release on Python 3.10
--------------------------------------------

The standard ZIP from ``cfb44b4`` ran on Linux CPython 3.10.22 with site packages disabled. Both Python 3.10.22 and 3.14.4 played the observer fixture (seed 923690000, Veteran ×0.5, Reference west). Each interpreter verified both replay files. All 109 actions, events, resulting states and legal menus agreed. The largest absolute difference between their recorded action probabilities was 2.23e−16 or less.

The packaged scaler and calibration command on 3.10 reproduced the newer interpreter's full ×0.35 test on seeds 890361000–890363047: 996 wins, 2,435 draws and 665 losses, with the interval inside the 21–29% band. A Chromium session served by the extracted 3.10 runtime exercised live and imported linear score comparisons and recovered a paused match after actual cache eviction. The optional Gym network uses separate NumPy dependencies.

Testing the calibrated opponent on fresh layouts
-----------------------------------------------

The one-in-four setting qualified for the average of 64 held-out Workshop layouts against Reference (764 wins in 3,072 games, 24.87%, whole-layout 95% interval 23.01–26.69%). On the fixed board it won 775 of the 3,072 matched games. A second run reproduced the ledger. The `study <experiments/policy_scale_v5/board_transfer/README.rst>`_ records the frozen protocol and commands for both saved games.

Open the two files for seed 934800000 and scrub to decision three. On the fixed board A2 had no legal shot and walked to West quay. On Workshop layout 3685360911 the player policy gave its shot at B1 a 43.22% chance of selection. A2 took it and seriously injured B1. The extracted viewer displayed the expected arenas, actions and opposite winners. That pair illustrates how terrain changes the choices available with both checkpoints fixed. It cannot isolate which action determined the winner.

Finding where the lower scale did better
----------------------------------------

An eight-seed series beginning at 943721000 returned three wins for Veteran ×0.25 and eight wins for ×1. The standalone Match series page now counts the 16 matched seed-and-deployment pairs. The lower scale finished better once, both settings achieved the same terminal result nine times, and the higher scale finished better six times. Each nonempty count has a link to its first example that highlights the two games sharing that deployment.

The mobile-sized viewer verified all 32 exported games, reopened the paired summary and navigated both live first-difference links. With Reference east on seed 943721000, A2 aimed at decision six under ×0.25 and walked to West quay under ×1. The former game ended in an opponent win and the latter a draw. These counts describe the series the audience played.

Counting repeated ladder crossings in Presenter view
---------------------------------------------------

On seed 262445509669853, Gym player 516101:trained west against Veteran ×0, A2 crossed the same west ladder at decisions 59, 67, 86 and 87. All four movements occupy one edge on the finished map. Presenter view now shows the selected fighter’s existing traversal counts with its last move. After the 121-decision draw, A2 shows 11 flat movements and four ladder crossings at projector and phone widths. While the trail is selected, the result moves into the summary below the board so it leaves the stair and ladder signs visible. The released viewer verified the draw and a second game ending by elimination at both sizes.

Training a distinct player from the Gym download
------------------------------------------------

A fresh run of the released instructions regenerated the six shipped initial/trained entries byte for byte. A developer can now supply one initialization seed with --replica-seed and load the resulting team as the player. Evaluation reads the actual trained replica ID. Its 95% interval covers held-out layouts and seeds for that particular initial/trained pair. The default three-replica experiment keeps its registered evaluation.

In the extracted Gym archive, replica 730101 trained for 3,072 games and gained 11.85 percentage points in half-draw score against Reference across 16 held-out layouts (95% interval +5.34 to +18.49). With ×0.5, seed 944720000 and player west, the initial and trained policies took the same first eleven actions. At decision twelve initial A2 aimed and trained A2 shot B1. The probability of choosing the shot rose from 21.4% to 67.1%. The verifier reproduced the 109-decision draw and 41-decision player win, and the browser identified the newly trained player on both deployments. Commands are in the Gym download's START-HERE.txt.

Both rebuilt archives passed byte-parity checks and the full 185-test suite. A packaged browser reproduced the live decision-twelve inspector probabilities for the two custom stages.

Playing the exhibited opponent through the public Gym
-----------------------------------------------------

The viewer exported scale_25 as the second game's opponent ID. Passing that ID to the packaged Gym rollout originally failed with “Unknown opponent”. Rules v5 Gym now loads each of the five named settings through the same checked policy pack as the viewer. The Gym archive's START-HERE.txt includes a one-command replay of the second game's 60 player decisions and draw.

From a freshly extracted Gym archive, all five saved exhibition games with the player west and their five corresponding east-deployment CLI games reproduced through Gymnasium. All 958 events matched, including dice and injuries. The selected actions and full legal probability vectors agreed at all 492 player decisions. This checks reproduction across interfaces using the same policy weights. The five opponents had different match seeds, so their outcomes in this check cannot measure relative strength.

A first-time developer rehearses the full Gym download
-----------------------------------------------------

An agent used the extracted release and its bundled instructions with a prepared Python environment. It trained a distinct replica (682741), watched it finish all five Veteran games on seed 76384925 with the player west, and verified all 523 recorded decisions. It needed CLI help to discover how to point the Gym rollout at its own pack. The viewer displayed the selected network fingerprint while the rollout only reported the enclosing file fingerprint.

The Gym download now gives the complete custom-team rollout command. Its output distinguishes model_sha256 (the selected network) and checkpoint_sha256 (the pack). Both identify the same bytes loaded for inference or observation scoring. With the current ZIP both fingerprints matched each of the five browser replays, including the 126-decision draw against ×0.5 with 57 player decisions. The initial rehearsal took 2 minutes 33 seconds in this prepared environment. Human onboarding time remains unmeasured.

Training against two difficulty settings or one
----------------------------------------------

The registered comparison trained 12 matched pairs for 1,536 games per learner. One arm always faced Veteran ×0.5, the other split training games evenly between ×0 and ×1. Held-out half-draw score against ×0.25 and ×0.75 on 16 unseen layouts was 42.44% for midpoint training and 42.06% for endpoint training. The paired difference of −0.38 percentage points (95% interval −2.39 to +1.72) stayed within the prespecified three-point margin. This supports starting with a single setting for this learner, budget and training board bank. Each score includes 6,144 evaluation games.

The packaged browser opened the first registered fixture from each arm on Workshop 3714415780, seed 956040000, against ×0.25 with the learner west. In the same third-decision position, the fixed-arm team sampled A2 holding (10.3%) and the varied-arm team sampled A1 aiming (11.3%). The shared sampling draw was 0.213848. Both games ended in draws. Different sampled openings can coexist with similar aggregate scores.

A live route choice that depends on the height input
---------------------------------------------------

The Gym archive includes a copy of trained player 516101 with its direct height input zeroed. In the `route comparison <http://127.0.0.1:8005/?opponent=scale_0&seed=974830023&reference_side=1&series_identity=62d877ad8e12e0bbc39cce967b17eac873df178a93c4e4996f6292ec05dda0c6&decision=4&choice=%5B2%2C%22move%22%2C%22perch%22%5D>`_, select Play to decision 4 and choose NoHeight under Compare policies here. On seed 974830023 with Reference east, B1 takes the stairs to East platform. With the same sampling draw (0.594284), the modified player would walk to East barricade. The browser measured platform-move probabilities of 24.0% and 19.4%. The link uses the local presenter on port 8005 through the sprint cutoff. The Gym archive includes its launch command.

In the 512 preregistered matches, preserving height produced 0.85 additional moves to elevated destinations per game (95% paired interval 0.43–1.27). Moves along an elevated platform count, as do climbs. Both actors still observed cover, shot opportunities and other terrain-related features. The `study <experiments/external_gym/height_input/README.rst>`_ contains the move counts, full intervention and per-seat results.

In a different exhibition game (seed 216249992380840, player west against ×0), two A1 movement candidates at decision 33 differed only in height among their 32 input values. The trained model assigned 7.42% to West gantry versus 5.67% to West stairwell. With the height input zeroed the two probabilities were equal. To see the physical routes before the choice, pause at 32 and select Available actions → Locate. The canvas and its accessible description now identify the gantry and Skybridge as staying elevated, and the stairwell as descending. Both portable archives and 186 tests verified.

Predicting an action in an unfamiliar live game
-----------------------------------------------

The guided East quay exercise accepted a spectator prediction, while a fresh game with five legal actions at the same point only offered Locate. In both current releases, pause an ordinary live match and open Available actions → Predict next action. Choose a fighter and action and press Step. A correct guess confirms the match; an incorrect guess names both the prediction and the actual action. The choice stays in this page's memory and has no effect on the policy or dice. Forced moves, old frames and imported replays do not accept guesses.

The browser rehearsed a correct and an incorrect prediction with a custom player across both deployments, checked phone and projector sizes, and made a prediction in a fresh randomly seeded game. The separate guided opening, route preview, scrub, import and new-match checks passed. These are automated interaction checks.

Comparing the two moves from East stairwell
------------------------------------------

For decision four on seed 974830023, the height walkthrough demonstrated a change in choice. We also tested the narrower question of whether either move improves the east team's expected score from that position. The same original Gym player and ×0 opponent finished all continuations. Each of 4,096 pairs shared initial future dice and policy streams. Forcing the stairs yielded 1,006 wins, 2,905 draws and 185 losses. Walking to the barricade yielded 920 wins, 3,021 draws and 155 losses. The stairs' half-draw score advantage was +0.68 points (paired 95% interval −0.29 to +1.66). The comparison leaves the better move unresolved.

The original live seed still draws after 89 decisions. Replaying its natural choice without changing future random streams matched every native event, state and RNG through termination. The separate paired continuations sample possible futures and the results ledger uses continuation IDs. Full protocol and reproduction commands are in experiments/external_gym/height_input/route_continuation/README.rst.

CPU time for a neural player decision
-------------------------------------

The first complete five-game exhibition cycle supplied 231 player decisions and 463 total game decisions. Across seven measured runs on one Ryzen 9 7900X3D CPU thread, median and 95th-percentile thread times were 15.83/19.03 microseconds for sampling an action from ready Gym tensors, 40.65/63.03 for the spectator to build features and return an action with its complete probability menu, and 95.13/160.80 for sampling an action and completing one public Gym step. The last operation includes any intervening opponent decisions and constructing the next observation. These are warm CPU measurements specific to the shipped network, inputs and host. The report verifies the choices, probabilities and trajectories and provides the reproduction command.

An offline handoff on the minimum Python version
------------------------------------------------

The standard ZIP from f537175 ran on CPython 3.10.22 with site packages disabled, bytecode writes disabled, and the terminal in a different directory from the extracted viewer. Both the extraction and export paths contained spaces and a Unicode character. A fresh blank-seed fight (249405746799214) ended after 82 decisions with Veteran ×0.75 winning from the east seat. Chromium saved the replay outside the extracted tree. The packaged CLI verified it, and a fresh browser tab reopened the file and reached decision 82. All 96 browser HTTP requests stayed on the isolated loopback server; all 39 extracted files retained their original hashes. Training and neural inference have additional dependencies in the Gym ZIP.

Seeing where the random draw landed
-----------------------------------

The inspector ranked actions by probability, while the sampler used their legal menu order. In an optional disclosure, the two comparison columns now show where the same random number lands in each model's distribution. On the height example the trained player's platform interval is approximately 0.578246–0.817908, while NoHeight's barricade interval is 0.313067–0.613094. A shared tick at 0.594284 falls inside both. The diagram uses the unrounded action probabilities and the choices returned by the native samplers. Forced, unsupported and numerically ambiguous comparisons omit the diagram. Use the current ZIP to see it; the presenter on port 8005 retains its earlier build for ongoing games.

An alternative way to set difficulty across a series
---------------------------------------------------

A fixed selection probability, computed from previous endpoint win counts, determined the opponent once before each game. Full-strength Veteran was selected with probability 214/397 and ×0 otherwise. Against the original Reference on the fixed board the lottery earned 962 wins, 2,362 draws and 772 losses across 4,096 fresh games. Its 23.49% outright-win rate qualified for the 21–29% band (95% interval 22.24–24.76%). The previously qualified ×0.35 policy won 24.49% on the paired fixtures. The lottery-minus-fixed interval was −2.73 to +0.76 percentage points.

The selection ledger retains the actual endpoint for each game. On the first fixture both opponents sampled B1 aiming. The extracted browser displayed Calibrated with a 12.8% chance for Aim and Veteran ×0 with a 14.3% chance. The endpoints had 4.33% and 39.98% observed outright wins in their selected matches. This method controls a series-wide average while retaining a distinct difficulty in each battle. The private report and reproduction commands are in experiments/policy_scale_v5/match_mixture/README.rst.

Finding the start of an exchange
--------------------------------

In the first natural exhibition game, A2 fired at decision 17 and pinned B1 without a wound. B1 blind-fired and missed at 24. Find a moment previously offered the first shot injury, which occurred at 72. The new Shot attempt option stops at 17, then 24, and leaves the original injury search available. Both searches played the fixture live; importing the saved prefix and finding the two shots again used no live step requests.

Recovering an exported game after the live cache fills
------------------------------------------------------

One presenter tab completed 34 fresh games in 81 minutes 8 seconds at normal speed on the fixed arena. Gym checkpoint 516101:trained played west while the opponent cycled through the five Veteran settings. The pinned Gym archive from ``cfb44b4`` served all 33 handoffs and 3,039 decisions. The service exited successfully, peaked at 555 MiB and used zero swap. The current Gym archive independently verified all 34 exports. The `match ledger <experiments/projector_pacing/gym-retention.csv>`_ contains the seeds, outcomes and SHA-256 hashes of the exported JSON.

The first live ID was still present at game 32. On creating game 33 it returned HTTP 404. Its saved export reopened at decision zero in a fresh packaged browser, where pressing End on the decision slider reached the original Reference win at 115/115 without requesting a live step. For a game you want to revisit after a long exhibition, save the replay while the game is open. To play this example live, use seed 216249992380840, the Gym player above and Veteran ×0.

Saving a finished fight from Presenter
--------------------------------------

The exhibition exposed a gap in the handoff between games. Presenter offered the next opponent but hid the replay download. A completed live result now shows **Save replay** beside the new-fight control. This uses the existing replay export. On a phone, tapping it kept the result open and downloaded the exact 80 decisions in the independently fetched record. Reviewing a removal and starting the next game both hid the link again.

A separate fresh Gym game illustrates an uneven draw. With Reference west, Veteran ×0 and seed 108602403621635, the final-round cue appeared at decision 104. At decision 108 two Reference fighters and one opponent remained. The result explained why reaching round 18 with both teams present meant a draw. The explanation and both counts were readable at 390×844 and 1280×720. The original phone result covered the ladder sign with movement trails off. Both portable releases now show the result below the board. Packaged browser tests covered this draw, an elimination and rewind, with trails on and off.

For a midgame view, watch exhibition seed 5272822966730 against Veteran ×0.75. At decision 49 both teams still have two fighters. The scoreboard reads **Round 08 of 18**, so a spectator can see the limit before the final-round cue appears. Elimination can end the fight earlier.

Replacing an earlier training checkpoint with a scaled one
----------------------------------------------------------

In 4,096 fresh games of the `paired substitution study <experiments/policy_scale_v5/regular_substitution/README.rst>`_, Veteran ×0.35 and the update-11 Regular checkpoint met the registered five-percentage-point equivalence margin for all three outcome frequencies against Reference. Draws were the closest to the boundary (scaled minus Regular +1.42 percentage points, simultaneous interval −2.05 to +4.88). The portable viewer played both policies from seed 3409217000 with Reference west. Their first 17 actions matched; at decision 18, B1 shot at A1 under Regular and aimed under scaled Veteran. The calibration example in START-HERE.txt launches this comparison.

Which probability did the model control?
---------------------------------------

Open **Inspect decision** on Regular's shot at decision 18 of seed 3409217000, Reference west. The team policy had a 34.2% chance of selecting that shot. Once fired, the shot had a 50% chance to hit. B1 rolled a 3 and needed 4 or higher. The inspector reads the hit chance from the legal shooting option recorded before the roll. At decision 75 of seed 1 in the same lineup, Regular selected blind fire with 18.3% probability. The two-stage roll gave the shot an 8.3% chance to hit. The updated standard viewer reproduced both examples and the ordinary shot from an imported replay.

Measured opponent difficulty for the Gym exhibition player
----------------------------------------------------------

The original Gym exhibition scorecard had no held-out outcomes for its player. The two portable viewers now recognize the measured model parameters. Against 516101:trained, linear Veteran's outright wins increased from 73/2,048 at ×0 to 792/2,048 at ×1. The first three adjacent increases cleared the simultaneous interval criterion. The last increase, ×0.75 to ×1, remained uncertain. Different player parameters keep the unmeasured display. See the `paired exhibition study <experiments/external_gym/exhibition_difficulty/README.rst>`_.

For a short live example use the Gym archive's five-scale player command, seed 3417164000 and Reference west. Both endpoint opponents sent B1 to East quay. At decision two, ×0 aimed and ×1 climbed the ladder to East gantry. The rebuilt viewer reproduced both openings. Separately, 80 episodes through the extracted public Gymnasium adapter matched the study ledger on winner, reason and total decisions.


Guided exhibition opening
-------------------------

The `Gym exhibition presenter <http://127.0.0.1:8006/>`_ serves the packaged Gym viewer on this host until the sprint cutoff. Its archive SHA-256 is ``6d4f2731fabf3d4a46f038a49a7a314f5f792702879e9e612bfaf20204c9e272``. **Compare live openings** starts a new live match and pauses when B1 arrives at East quay. At ×1 the policy gave East barricade 81.4% and the East gantry ladder 9.0%. On this seed it took the ladder. In the current portable release, choose **Veteran ×1 · different seed** to watch the same two teams from seed 3417164165. B1 reaches exactly the same East quay state, including the same priority rolls. This time it walks to East barricade. A packaged browser compared the entire five-action probability menu and verified it was identical in both ×1 games. The mobile browser check verified the first position, each sampled action and prediction retention after refresh on the running presenter.

When a teammate helps and the policy still loses the fighter
----------------------------------------------------------

One live exhibition game offers a short audience prediction about teamwork. Open the `assisted recovery <http://127.0.0.1:8006/?opponent=scale_75&seed=16597418144678&reference_side=0&series_identity=080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a&decision=66&choice=%5B2%2C%22recover%22%2C3%5D>`_ and select **Play to decision 66**. B2 helps B1. Both dice are visible. Under **Available actions**, predict which die Veteran ×0.75 will keep, then press **Step**.

In this game, keeping the 2 leaves B1 on the board with one Toughness. Keeping the 6 removes B1. The opponent assigned 73.1% to keeping the 2 and 26.9% to keeping the 6. It sampled the 6. Both immediate outcomes were verified by applying the two legal choices to copies of the same pre-choice engine state. The live phone viewer reproduced the actual removal and recorded the spectator's prediction.

The `independent recovery study <experiments/team_support_v5/recovery_choice/README.rst>`_ tested the original Gym team on 140 menus where exactly one die kept the patient on the board. Training raised the probability given to that die from 44.30% to 54.87%. In the first study fixture the portable scorer identified both the roll and its immediate consequence for each option. All 140 menus were checked against verified replays. The result concerns this checkpoint pair's preference on those menus.

Following adjacent fighters on a phone
--------------------------------------

In a fresh match at seed 260614797891687, Reference west against Veteran ×0.5, pause at decision seven. B2 holds on the eastern side. On the opposite side, A2’s name sat across A1’s figure even though the teammates occupied different stations. The phone viewer now shifts a crowded name to the side and draws a short line to its fighter. The same position at projector width keeps the ordinary name placement.

Choosing the training arenas in the portable Gym
------------------------------------------------

The trainer accepts repeatable ``--training-layout`` arguments. One ID fixes the training board, and several IDs form an ordered bank. A fresh portable run trained replica 687319 for 3,072 games on Workshop-v1 layouts 27 and 19. Its earned checkpoint loaded into the fixed spectator arena and reproduced a 92-decision game. The separate full default fit and evaluation reproduced all three shipped result files byte for byte. See the `training commands <experiments/external_gym/README.rst>`_.

One training arena or four for the Gym player?
---------------------------------------------

The `matched training study <experiments/external_gym/training_layouts/README.rst>`_ kept the 16-unit Gym network, optimizer, opponents and 3,072-game training budget fixed for each of 12 paired starts. Four boards instead of one changed the half-draw score on the fixed demo by +0.59 percentage points (95% interval −2.25 to +3.45). The upper bound exceeds the registered three-point margin. Keep the existing training recipe; the evidence leaves the choice between one and four unsettled. On 16 unseen Workshop boards the separate estimate was +0.16 points (−2.56 to +2.88).

To watch how the two learned teams can differ, load the study's one.json and four.json successively in the portable Gym viewer as player 162810001:trained. With Veteran ×0.75, Reference west and seed 3628400000, their first ten actions match. On decision 11 the one-board team sends A1 to West stairwell and the four-board team sends A1 to West quay. The spectator replays ended at 39 and 109 decisions respectively. Both trained checkpoints reproduced the turn in clean browser sessions.

Historical recordings in the current viewer
------------------------------------------

The standard archive at ``578e0fc`` opened three historical games in Chromium. Rules v1 seed 42 ended at decision 41, v2 seed 79 at 33, and v4 seed 82769134 at 75. The browser and CLI agreed on nine observation exports taken near the beginning, middle and end of each recording. All had 48 action slots, with 11, 16 and 28 features respectively for the three rules versions. The v4 fixture came from the exporter at ``bf12744``. Each recording could be stepped through in review mode.

For a developer asking about training cost, the `timed two-board example <experiments/external_gym/README.rst>`_ took about 19 seconds of fit and launch time to show the newly trained team's first action on this prepared desktop. Three single-worker runs produced identical models. The optional evaluation added a median 7.62 seconds.

When two routes look the same to the policy
------------------------------------------

At decision 22 of Gym exhibition seed 216249992380840, Reference west against Veteran ×0, A1 moves to West stairwell. Open **Inspect decision → How the actions scored** and select West quay as the alternative. The board shows distinct destinations. The model received exactly the same 32 input values for those two actions and assigned each 10.4% probability. The inspector now states that directly. A separate `route input audit <experiments/external_gym/route_inputs/README.rst>`_ checks the original 34-game exhibition.


For the audience question “Did choosing the stairwell help?”, the `paired continuation study <experiments/external_gym/route_inputs/continuation/README.rst>`_ forces each first walk, then resumes the same two team policies. A1 can immediately take the stairs from the stairwell or the ladder from the quay. In 4,096 paired random futures the routes produced different final results 1,012 times. Their average west-team scores were 60.39% and 60.27%, counting draws as half a point. The difference was +0.12 percentage points (paired 95% interval −0.67 to +0.93) at this one decision.

Returning to a live fight after measuring difficulty
---------------------------------------------------

In a fresh exhibition game, pause, pick a next move and select a fighter’s trail. Open **Match series**, compare two opponents, then choose **Live arena** or use browser Back. The fight returns to the decision you left. If you were reviewing an earlier frame, move the slider back to the latest decision to reveal your pending prediction. Opening a named series fixture still sets up that specific game.

To see why the results cards count winning seeds, compare Veteran ×0.25 and ×0.5 for four seeds starting at 984630000. Against the exhibition Gym player, each opponent won 2 of 8 games. Both won twice on seed 984630003 and earned zero wins on the other three openings. Against the standard Reference player, ×0.25 won 0 of 8 and ×0.5 won 4 of 8 across three seeds. These are outcomes of those four openings; the larger held-out exhibition benchmark measures difficulty against the Gym player.

Three opponent difficulties from one training run
------------------------------------------------

The `training-stage study <experiments/external_gym/training_stages/README.rst>`_ tested saving a halfway opponent as an alternative to scaling weights. With the shipped Gym player fixed, initial, halfway and final checkpoints won 1.86%, 9.25% and 14.92% outright over 2,048 matched seeds in both seats. Both increases cleared the prespecified three-point margin at simultaneous 95% confidence. The Gym ZIP includes the halfway weights and its START-HERE command. In Match setup select **Halfway** to see its 1,536-game training age and its record against the fixed player: 379 wins, 2,937 draws and 780 losses across both deployments. For a blind prediction, choose **Compare training stages → Halfway**. The viewer plays seed 3678500000 live and stops after decision 21, with ten actions still available across B1 and B2. Pick one before pressing **Step**. Repeat with Initial or Trained from the same menu.
