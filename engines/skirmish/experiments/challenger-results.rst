Workshop challenger result
==========================

Keep the shipped Veteran as the benchmark. The challenger won its direct comparison with Veteran. Its gain against Reference fell below the five-point threshold specified before training.

Three runs started from the shipped Veteran and learned from game outcomes over 36,864 training games. Calibration selected the average of the three update-64 weight vectors. Each replica scored above 50% against Veteran in calibration. The frozen average used exactly the same 28 features, legal actions and stochastic sampler as Veteran.

Reserved match results
----------------------

Each row covers 1,536 games across 24 fresh workshop layouts and 32 match seeds per layout. Every model pair played each fixture from both sides. The table gives results from the first model's perspective, with half credit for a draw.

=======================  ====  =====  ======  ======
Matchup                  Wins  Draws  Losses  Score
=======================  ====  =====  ======  ======
Challenger vs Reference   811    599     126   72.3%
Veteran vs Reference      788    545     203   69.0%
Challenger vs Veteran     412    900     224   56.1%
=======================  ====  =====  ======  ======

Against Reference, the score increased by 3.26 percentage points (paired 95% interval +0.42 to +6.18). The direct score margin over 50% was 6.12 points (+3.65 to +8.85). The registered threshold requires both point estimates to reach five points and both lower bounds to exceed zero. Challenger improved on Veteran's Reference score on 18 of the 24 layouts. It led Veteran head-to-head on 21 layouts, tied on one and trailed on two. The intervals account for sampled layouts and matched side-swapped seeds within each layout.

Behaviour on the same Reference fixtures
----------------------------------------

* An aimed shot followed 2,551 of 21,183 Challenger Aim actions (12.0%) and 251 of 14,627 Veteran Aim actions (1.7%). Both policies usually fired when Aim left them an immediate legal shot. Aim with no follow-up available rose from 23.5 per 100 Veteran decisions to 27.3 per 100 Challenger decisions.
* After a move that left an immediate legal shot, Challenger fired in 2,374 of 2,837 cases (83.7%) and Veteran fired in 2,793 of 3,146 (88.8%).
* When exactly one recovery die left the fighter in play, Challenger selected survival in 42 of 55 decisions (76.4%) and Veteran in 27 of 56 (48.2%). Each policy reached its own sequence of states.

Inspect decision 41 of map 31004 and match seed 101004008. With B2 at Toughness 2, the recovery dice were 6 and 2. The challenger selected the surviving flesh wound, which it assigned 93.8% probability. On this exact state Veteran assigned the same choice 53.1%.

Reproduction
------------

Run these commands from the project directory. Inspection recalculates the battle from its seed.

::

   python3 -m experiments.challenger inspect --layout 31004 --seed 101004008 --side 1 --decision 41
   python3 -m experiments.challenger fit --output /tmp/underhive-challenger --workers 4
   python3 -m experiments.challenger evaluate --output /tmp/underhive-challenger --workers 4

The protocol is in experiments/challenger-protocol.rst. The challenger-results directory contains the frozen checkpoint, replica traces and calibration results, and the reserved evaluation report. The report includes counts by layout, paired uncertainty, behavioural denominators and a compact outcome code for each game.
