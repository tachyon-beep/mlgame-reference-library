Does training change movement toward an injured teammate?
=======================================================

At the same 183 decision menus, three frozen Gym policies assigned an average 21.28% probability to moving a standing fighter into immediate assistance range before training and 24.11% afterward. The change was +2.82 percentage points (95% interval +1.10 to +4.58), below the registered five-point threshold. One of the three policies became less likely to make this move.

==========  ==========  ==========  =============
Replica     Initial     Trained     Change (pp)
==========  ==========  ==========  =============
516101      18.05%      20.92%      +2.86
516103      17.59%      16.06%      -1.53
516107      28.20%      35.34%      +7.13
==========  ==========  ==========  =============

Where the opportunities arose
-----------------------------

Released Reference and Veteran completed 512 fixed-arena games, exchanging deployments for each of 256 seeds. Of 46,854 decisions, 44,781 were ordinary action menus. In 1,776 of these, one teammate was seriously injured and the other stood outside assistance range. Only 376 menus allowed a standing fighter to move into range with a legal alternative available. The first such menu from each game supplied 183 positions across 149 distinct seeds. The other 329 games remain in the ledger.

Reference acted in 147 sampled positions and Veteran in 36. These sampling policies selected a qualifying move 42 times (23.0%). All six Gym checkpoints saw the same first menu, including every legal alternative. The interval resamples complete seed blocks with both deployments and all three checkpoint pairs. All 10,000 draws contained at least one sampled position.

The comparison estimates the change in move probability on positions reached by these two sampling policies on this arena. The actors could also favor a station for attributes such as cover. This measurement leaves motive, later assistance, and match outcomes unresolved.

Watch the first qualifying menu
------------------------------

Open the live tier viewer at ``/?opponent=veteran&reference_side=0&seed=878460001`` and step to decision 33. B2 is injured at East loading bay. B1 starts at East barricade. Of eight legal actions, moving B1 to East quay would place B1 beside B2 at the same height. Veteran shoots A2 instead. Each trained Gym policy assigned this particular move less probability than its initial checkpoint. The example was chosen by seed and deployment order before scoring.

Chromium stepped through the live game and downloaded the decision's observation. The action order, 48-slot mask, float32 feature matrix and six recomputed policy probabilities matched the study record exactly. Across the full schedule the runner independently reconstructed reach from the board edges and heights, checked the helper's legal movement against active-fighter, occupancy and readiness constraints, and compared the assistance feature on 3,385 legal move rows.

Reproduce
---------

From the repository root, with NumPy available, run::

    python experiments/team_support_v5/positioning/study.py --output /tmp/support-study

To repeat the live browser download with Playwright and Chromium available, run::

    python scripts/browser_check.py --quiet-http --rules-version 5 --lineup tiers \
      experiments/team_support_v5/positioning/browser.cjs 878460001 0 33 /tmp/support-obs.json
    python experiments/team_support_v5/positioning/study.py --output /tmp/support-study \
      --verify-download /tmp/support-obs.json

The browser runner accepts PLAYWRIGHT_MODULE and CHROMIUM_PATH for a local installation. Its download and adjacent action JSON supply independent inputs to the verification step. The results directory contains all 512 game denominators, 183 first menus with six probability masses each, the paired summary and the verified browser example. A second full run reproduced both CSVs and the summary byte for byte. The protocol was frozen at fa1e472 before sampling.
