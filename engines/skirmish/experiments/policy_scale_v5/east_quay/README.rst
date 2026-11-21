What changes if B1 holds at East quay?
======================================

==========================  ===================  ======================
Veteran after decision two  Hold at East quay    Move to East barricade
==========================  ===================  ======================
B1 fires by decision 10     127 / 2,048 (6.20%)  228 / 2,048 (11.13%)
Veteran wins                748 (36.52%)         823 (40.19%)
Draws                       1,092                1,015
Reference wins              208                  210
==========================  ===================  ======================

That is **4.93 percentage points more early shots** after advancing (paired 95% Monte Carlo interval +3.67 to +6.19). In 140 pairs only the barricade branch produced an early B1 shot. In 39 pairs only the Hold branch did. The Veteran win rate was 3.66 points higher after advancing (interval +1.01 to +6.32). The intervals describe simulated futures conditional on this exact state, seating, policy pair and forced choice.

A live example for a presenter
------------------------------

Run ``python3 demo.py --lineup scales``, open **Compare two live openings**, and choose **Veteran ×1**. The first move brings B1 to East quay. From there Veteran assigns 81.42% to moving to the barricade and 2.61% to holding. Step once to see the sampled move. In this native seed-11 match, B1 fires at A1 on decision 10. The match eventually draws after 100 decisions.

Ask what would happen if the *same* Veteran held once. With only that second action changed and the native random streams retained, B1 reaches the barricade later, on decision 10, and Veteran wins after 73 decisions. That alternative comes from the offline intervention. Choosing ×0 in the viewer would change the policy for the rest of the game. The single seed also shows why seeing an earlier shot does not settle who will win.

What was paired
---------------

Both public presets reach the same post-decision-one snapshot and legal menu on seed 11. The study consumes the genuine ×1 draw for decision two, then substitutes one legal action. Each registered continuation gives both arms the same initial game-dice stream and the same two policy sampling streams. Divergent legal actions can consume these streams at different rates. Both arms run to completion. A shot counts only when B1 actually attempts a ranged attack during decisions 3–10. Seeing a shot in the menu or watching B2 fire does not count.

The native seed-11 illustration is separate from the 2,048 registered pairs. Read ``protocol.rst`` for the fixed seed schedule, endpoint and uncertainty calculation. ``results/pairs.csv`` includes the first qualifying shot decision (zero means none), Veteran outcome and decision count in each branch. ``results/summary.json`` includes the paired terminal-outcome table, model and opening fingerprints, both illustrative traces through decision 10, and full-trace digests for the first eight checked pairs.

Reproduce
---------

From the repository root, choose a clean output directory::

    python3 -m experiments.policy_scale_v5.east_quay.run --output /tmp/east-quay
    cmp /tmp/east-quay/pairs.csv experiments/policy_scale_v5/east_quay/results/pairs.csv
    cmp /tmp/east-quay/summary.json experiments/policy_scale_v5/east_quay/results/summary.json

The runner checks both arms of the first eight pairs against the spectator Match controller, comparing every action, event and resulting state. It also checks the authentic seed-11 run using the replay verifier. To exercise the actual local HTTP service and compare its unmodified 100-decision replay to those results::

    python3 -m experiments.policy_scale_v5.east_quay.run --output /tmp/east-quay --check-live
