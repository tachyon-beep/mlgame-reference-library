A local checkpoint trained to win outright
==========================================

This example trains a team against the same frozen Reference it will face in the viewer. On the fixed demo board, the candidate won **67.72%** of held-out games. Veteran won **43.60%** on the same seeds and seats. The candidate also lost more frequently, **19.14% versus 7.67%**. Its training objective rewards an outright win and gives the same zero return to a draw and a loss.

Run it locally from the repository root::

    python3 demo.py --checkpoint experiments/local_checkpoint_v5/results/candidate.json

Choose **Local checkpoint** or **Veteran** and enter seed **3970000002**, with Reference in the west seat. The candidate wins and Veteran draws. On **3970000000** the candidate loses and Veteran wins. These are the first held-out seeds with those respective result pairs in normal presentation seating. The local checkpoint plays alongside the installed tiers whenever this file is supplied.

Held-out results against Reference
----------------------------------

===============  ============  ======  =====  ======  ========  ==========
Board            Opponent        Wins  Draws  Losses     Win %     Score %
===============  ============  ======  =====  ======  ========  ==========
Fixed demo       Veteran          893    998     157     43.60       67.97
Fixed demo       Candidate      1,387    269     392     67.72       74.29
24 Workshop      Veteran          318    390      60     41.41       66.80
24 Workshop      Candidate        462    155     151     60.16       70.25
===============  ============  ======  =====  ======  ========  ==========

Score gives half credit to a draw. The primary fixed-board win-rate improvement was **+24.12 percentage points** (paired 95% interval +21.24 to +27.00), clearing the prespecified five-point threshold and positive lower bound. The candidate won more in both seats. With the candidate west the counts were 736 against 479 baseline wins, and with the candidate east they were 651 against 414, each on 1,024 seeds.

=======================  ===========================  ===========================
Candidate minus Veteran  Fixed board, pp [95% CI]     Workshop, pp [95% CI]
=======================  ===========================  ===========================
Outright win             +24.12 [+21.24, +27.00]      +18.75 [+13.02, +25.26]
Draw                     −35.60 [−38.13, −33.01]      −30.60 [−35.81, −25.65]
Loss                     +11.47 [+9.42, +13.57]       +11.85 [+8.33, +14.84]
Half-draw score           +6.32 [+4.20, +8.47]         +3.45 [−0.59, +7.94]
=======================  ===========================  ===========================

On 24 structurally distinct Workshop boards the gain in outright wins transferred. The candidate had more wins than Veteran on 21 individual maps, tied on one, and had fewer on two. Its Workshop score interval includes zero. These results compare two opponents against a single Reference. Other opponents, human play and other training runs can behave differently.

Training and verification
-------------------------

The three learners began with independent random weights and trained for 6,144 complete demo games each. Both sides used the same 32 action features, legal actions, stochastic sampling and tabletop rules as the release. The candidate trained specifically against Reference on the fixed board with win-only rewards. This comparison does not isolate which training change caused the result. Three candidate checkpoints averaged the replicas at updates 32, 48 and 64. Their win counts on the 512 calibration fixtures were 308, 324 and 346. Update 64 was frozen before either evaluation.

The primary test paired 1,024 fresh match seeds across the two opponents and both seats. The separate Workshop test paired both opponents and both seats on 16 fresh seeds per map. Before evaluating, the audit compared physical geometry and policy-visible tables under arbitrary station renaming. The 24 maps were distinct from one another, from the candidate’s fixed training board and from the nine original tier-fit boards. The paired bootstrap resampled match-seed groups on the fixed board and entire layouts on Workshop. Intervals describe the frozen candidate on these fixture families. The full design and decision thresholds are in `protocol.rst <protocol.rst>`_.

To reproduce the single-entry format-1 pack and both result files::

    python3 -m experiments.local_checkpoint_v5.run fit --workers 2 --output /tmp/underhive-local-candidate
    python3 -m experiments.local_checkpoint_v5.run evaluate --workers 2 --output /tmp/underhive-local-candidate
    diff -rq experiments/local_checkpoint_v5/results /tmp/underhive-local-candidate
    python3 -m experiments.local_checkpoint_v5.verify --output /tmp/underhive-local-candidate

A clean repeat reproduced the fit, candidate and evaluation files byte for byte. The spectator verifier checks both models and seats on the first and last fixed-board seeds and the boundary seeds of the first and last Workshop boards. All 24 matches and their portable replays agreed over 1,917 decisions. The released candidate file’s SHA-256 is ``b9fb1fa9c09dba7042077b210fe7f2cb0538b3fa7bb15a70dba91c0ff25b72a6``.
