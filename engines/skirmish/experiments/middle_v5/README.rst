A third learned difficulty on the v5 live board
==============================================

Update 11 qualifies as Regular. With the same Reference on the fixed live board, Rookie won 6.5% of games, Regular won 19.7% and Veteran won 40.5%. Regular was close to even with Reference once draws were counted, with a score of 49.9%. All three opponents use the same 32 inputs, action set and stochastic linear policy. Only the learned weights change.

Results against Reference
-------------------------

Every row uses the opponent's perspective. A draw scores half a point. Each workshop matchup used 48 fresh generated layouts, 32 matched seeds per layout and both starting sides. Each fixed-board matchup used 768 fresh matched seeds with the normal live seating.

=============  ========  ====  =====  ======  =====  =======
Arena          Opponent  Wins  Draws  Losses  Win %  Score %
=============  ========  ====  =====  ======  =====  =======
Held-out maps  Rookie    220   1906   946     7.16   38.18
Held-out maps  Regular   807   1768   497     26.27  55.05
Held-out maps  Veteran   1267  1617   188     41.24  67.56
Live board     Rookie    50    487    231     6.51   38.22
Live board     Regular   151   464    153     19.66  49.87
Live board     Veteran   311   372    85      40.49  64.71
=============  ========  ====  =====  ======  =====  =======

Both reserved tests passed. Figures below are percentage-point differences. Parentheses give approximate one-sided 95% lower bounds adjusted for the four comparisons within each arena family. Bootstrap groups retain all opponents and both seats for the same seed and resample whole layouts on the workshop test.

=============  =====================  =======================  ==========================
Arena          Opponents compared     Outright-win difference  Half-draw score difference
=============  =====================  =======================  ==========================
Held-out maps  Regular minus Rookie   +19.11 (+16.18)          +16.86 (+14.45)
Held-out maps  Veteran minus Regular  +14.97 (+11.13)          +12.52 (+10.06)
Live board     Regular minus Rookie   +13.15 (+9.24)           +11.65 (+8.14)
Live board     Veteran minus Regular  +20.83 (+15.76)          +14.84 (+11.26)
=============  =====================  =======================  ==========================

On the 48 individual reserved layouts Regular won more games than Rookie on all 48. Veteran won more than Regular on 46, tying on two. With draws worth half a point, all 48 had both adjacent score gaps in the expected direction. These outcomes measure difficulty against one fixed Reference and one family of generated terrain. Draws remain the most frequent single outcome for Regular. Live seed 361000006 illustrates the overlap between tiers. Regular beat Reference and Veteran lost to it on that seed.

The 48 confirmation boards have 48 different physical layouts and policy-visible tables. They span 45 movement graphs, two of which recur from tier training. See the `layout identity audit <../layout_identity/README.rst>`_.

How Regular was selected
------------------------

The original v5 experiment tested eight updates for difficulty. Its criteria yielded Rookie and Veteran. This separate follow-up regenerated the exact 23,040 training games and verified all three training traces, all 27 previously exported replica checkpoints and all three shipped averaged policies. The five new candidates use updates 6, 7, 9, 10 and 11 from those same trajectories. Each averages the three replica weights at one actual update. Reference remains the original update 8.

On 24 fresh calibration layouts with 1,536 games per candidate, the smallest adjacent gap across the two metrics was 8.07, 9.44, 13.09, 12.92 and 13.35 points respectively. Update 11 won the registered selection and cleared the ten-point calibration requirement. The checkpoint was frozen before the 11,520 reserved games. All weights and results are in this experiment's own directory.

Reproduce
---------

Run the following from the project root with Python 3 and an empty output directory. The study uses the standard library.

::

    python3 -m experiments.middle_v5.run fit --output /tmp/necro-middle-reproduction
    python3 -m experiments.middle_v5.run evaluate --output /tmp/necro-middle-reproduction
    diff -rq experiments/middle_v5/results /tmp/necro-middle-reproduction
    python3 -m experiments.middle_v5.verify --output /tmp/necro-middle-reproduction

The fit stage writes the complete calibration and, only if a candidate qualifies, a compatible v5 policy pack. The evaluation stage uses those frozen files. The independent verifier regenerates every result through the spectator Match entry point and verifies portable replays for the first win, draw and loss of each tier on the fixed board. The outcome ledger uses W, D and L from the opponent perspective. Within each workshop layout, characters run in seed order, alternating Reference seats zero and one. The fixed-board ledger has one character per seed.

A clean second fit and evaluation reproduced all three result files byte for byte. The independent spectator check reproduced all 11,520 reserved games across 1,066,090 live decisions, including nine end-to-end example replays.

The locked design is in protocol.rst. Complete candidate checkpoint vectors and all calibration outcomes are in results/calibration.json. The frozen pack is results/policies.json (SHA-256 5e4b96ba18637a527fd8dc58c03489122198f5642aa05717e9b3bd69ad84441c). Results, per-map counts, seed outcomes and first example seeds are in results/evaluation.json.
