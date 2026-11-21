Will the same Veteran always take the barricade?
===========================  =====  ========  ============  ============
B1 at East quay              Count  Observed  Model chance  Example seed
===========================  =====  ========  ============  ============
Walk to East barricade         388     83.4%         81.4%     834120007
Climb ladder to East gantry     32      6.9%          9.0%     834120128
Aim                             17      3.7%          3.7%     834120303
Walk back to East gate          15      3.2%          3.3%     834120023
Hold                            13      2.8%          2.6%     834121519
===========================  =====  ========  ============  ============

B1 walked to East barricade in 388 of the 465 openings where it reached East quay on decision one. In the remaining games it took the ladder, walked back, aimed or held. Each game used the same trained Veteran ×1 checkpoint against Reference on the fixed presentation board, with Reference west. We screened 4,096 consecutive seeds. The complete legal menu, policy features and action probabilities matched seed 11 in every qualifying position. The priority dice that led to that position varied.

==========================  =====  ==========  ============  ===========
B1 at East quay             Count  Observed    Model chance  Example seed
==========================  =====  ==========  ============  ===========
Walk to East barricade        388       83.4%         81.4%     834120007
Climb ladder to East gantry    32        6.9%          9.0%     834120128
Aim                            17        3.7%          3.7%     834120303
Walk back to East gate         15        3.2%          3.3%     834120023
Hold                           13        2.8%          2.6%     834121519
==========================  =====  ==========  ============  ===========

For a live audience, run ``python3 demo.py --lineup scales``. Select Veteran ×1, leave Reference west, and enter the barricade seed. Click **Start & step** to reach the quay. Invite a prediction, then press Step. Repeat with the ladder seed, keeping both models and the setup. This time B1 climbs. The scales picker also pairs the original seed-11 **Veteran ×1** opening with **Veteran ×1 · different seed**. Both pause at the quay for a prediction. The table examples are the first qualifying seeds for their respective actions. Chromium reproduced all five examples, including their recorded action probabilities.

The `protocol <protocol.rst>`_ was committed before the cohort run. The `seed ledger <results/openings.csv>`_ contains every qualifying seed and the zero-based slot of B1's chosen action. The `summary <results/summary.json>`_ gives the action in each slot. Reproduce from the repository root with the standard Python interpreter::

    python3 -m experiments.policy_scale_v5.opening_variety.run --output /tmp/necro-opening-variety
    diff -r experiments/policy_scale_v5/opening_variety/results /tmp/necro-opening-variety

These frequencies describe a single opening and one team deployment. The `paired ladder study <../ladder/README.rst>`_ measures how often opponents used ladders over whole games at different policy strengths and in both seats.
