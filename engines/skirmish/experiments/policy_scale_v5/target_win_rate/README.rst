Testing a target of one Veteran win in four
==========================================

The proposed ×0.40 Veteran won 579 of 2,048 games against Reference on the fixed board, an outright win rate of **28.27%**. The paired 95% interval ran from **26.32% to 30.27%**. The registered acceptance band was 21% to 29%. The upper bound exceeded 29%, so **the candidate missed the release criterion**.

A developer picked the setting from the earlier scale study before playing these games. The two calibration points were 178 wins at ×0.25 and 307 at ×0.50, each from 1,024 games. Linear interpolation toward 256 wins gave ×0.40116, rounded to ×0.40. All three evaluation settings came from the public checkpoint scaler applied to the same Veteran. Reference, the rules, board, and rosters stayed fixed. The 1,024 new seeds each ran with both deployments at every setting.

.. csv-table::
   :header: "Veteran scale","Wins","Draws","Losses","Pooled win rate","Win rate, Reference west","Win rate, Reference east"

   0.25,362,1279,407,17.68%,14.55%,20.80%
   0.40,579,1164,305,28.27%,24.12%,32.42%
   0.50,674,1137,237,32.91%,30.27%,35.55%

The pooled percentages weight each deployment equally. Each seat column covers 1,024 games. This benchmark treats a draw as a separate result. The observed win rate rose across the three settings, and the deployment difference matters for a presenter who leaves Reference on one side. These are results for the specified opponent and board. Any candidate chosen using this ledger would need a fresh confirmation cohort.

Try the candidate
-----------------

From the repository root, launch the viewer with the candidate checkpoint::

    python3 demo.py --add-opponent Target experiments/policy_scale_v5/target_win_rate/results/veteran-0.40.json

Choose **Target**, enter seed 845130000 and leave Reference west. B2 opens by holding. The candidate wins after 81 decisions. Replay that same seed with Reference east to see a 114-decision draw.

Reproduce the study
-------------------

The `registered protocol <protocol.rst>`_ fixed the candidate, seed schedule, two-sided acceptance test and viewer checks at commit ``0f9003e``. The `per-game ledger <results/games.csv>`_ contains all 6,144 results and 583,634 decisions. W, D and L are from the scaled Veteran's perspective. The `summary <results/summary.json>`_ includes the seat-specific tallies, checkpoint identities and source hashes. The `viewer check <results/viewer-check.json>`_ replayed the first and last seed at every setting and seat over a real loopback HTTP server. All twelve terminal results and decision counts agreed, and the exported replays verified all 1,200 decisions.

With the standard Python interpreter, run these commands from the repository root::

    python3 -m experiments.policy_scale_v5.target_win_rate.run --output /tmp/necro-target-25 --check-live
    diff -r experiments/policy_scale_v5/target_win_rate/results /tmp/necro-target-25

The interval uses 20,000 bootstrap samples of 1,024 paired seed blocks. Every block retains both deployments and all three strengths. The interval for the candidate uses its two Veteran win indicators from each selected block.
