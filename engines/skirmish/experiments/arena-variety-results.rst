Do more training arenas improve transfer?
========================================

Three training arenas remain a reasonable starting point for the demo. At the same 6,144-game budget per policy, the three-map learners scored 67.47% against the fixed Reference on fresh layouts. The 96-map learners scored 64.97%.

The estimated broad-minus-narrow difference was −2.50 percentage points (paired 95% interval −4.90 to −0.34). All six training pairs favoured three maps. The registered practical margin was three percentage points. The estimate falls short of that margin and its interval spans the margin, so the practical verdict is inconclusive. This run provides no evidence that increasing the pool to 96 improved performance on new layouts.

What was compared
-----------------

Each of six paired runs used a distinct 96-map workshop-v1 bank. Three maps from that bank formed the narrow pool. Each learner started from zero weights and played the same 6,144-game schedule against the frozen Rookie, Reference and Veteran. The broad arm saw each map 64 times; the narrow arm saw each of its three maps 2,048 times. Every policy was frozen at update 64.

The main evaluation used the same 48 fresh layouts, 16 fresh match seeds per layout, and both starting sides for all 12 policies. A win earns one point and a draw half. The confidence interval resamples training pairs and held-out layouts independently, and matched side-swapped seed pairs within layouts.

=============================  =========  =========  ===================
Test                           Three maps  96 maps    Games per arm
=============================  =========  =========  ===================
Fresh workshop layouts            67.47%     64.97%                9,216
Three shared familiar layouts     67.80%     63.80%                1,152
Fixed presentation arena          60.61%     59.64%                  768
=============================  =========  =========  ===================

Broad-minus-narrow differences ranged from −6.74 to −0.81 points across the six training pairs. Across the 48 test maps, the broad arm led on 9, tied on 3 and trailed on 36. The familiar-layout comparison measures performance where the narrow learners had more practice. The live-board result uses the normal deployment with the trained opponent on side 1. Neither diagnostic selected any models.

The experiment answers a budget-specific question about this generator, architecture, opponent and rules version. It leaves open whether extra training would change the ranking, and whether rotating sections of one large authored map would behave like these generated small maps.

Reproduction
------------

Run from the project directory into a separate output folder.

::

   python3 -m experiments.arena_variety fit --workers 4 --output /tmp/necro-variety
   python3 -m experiments.arena_variety evaluate --workers 4 --output /tmp/necro-variety

The prospectively fixed design is in experiments/arena-variety-protocol.rst. The arena-variety-results directory records the training banks, all 12 checkpoints, per-replica outcomes and the complete coded fixture results. Both fitting and evaluation used rules version 3. The evaluation source also contained the newly introduced opt-in version 4.

An independent four-worker run with the exact pre-v4 engine reproduced every checkpoint and training trace byte for byte. Both engine revisions produced identical coded outcomes for every evaluation fixture and identical interval estimates.
