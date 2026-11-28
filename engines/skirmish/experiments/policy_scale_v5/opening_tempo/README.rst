How often does the opponent shoot in the opening?
================================================

On the fixed presentation board, the full-weight Veteran attempted a shot in
the first twenty decisions in 366 of 512 games (71.5%). The same model with
zeroed weights did so in 119 of 512 (23.2%). Both settings had identical
weapons, movement rules, board geometry and Reference opponent. The count
includes shots that missed and shots taken while pinned.

================  =================  =================
Reference seat    Zero weights       Full weights
================  =================  =================
West              62 / 256           167 / 256
East              57 / 256           199 / 256
================  =================  =================

The paired increase was 48.2 percentage points, with a 95% bootstrap interval
of 43.6 to 53.1 points. In 268 paired openings only the full-weight team shot.
In 21 the zero-weight team was the only one to shoot. These results measure
how soon the opponent takes a visible action that threatens a fighter. They
do not establish why a policy acted or which opening people enjoy more.

Try it in the live viewer
-------------------------

Run ``python3 demo.py --lineup scales`` and keep Reference west. Enter
417082001 and choose Veteran ×1. At decision eight the opponent takes its
first shot. With ×0 the first twenty decisions pass without an opposing shot.
Try 417082004 for the reverse. At ×0 the first opposing shot comes at decision
17. At ×1 the opponent goes the whole opening without firing. Reference may
fire in any of these matches. Each game can continue past decision twenty.

Reproduce the result
--------------------

The registered `protocol <protocol.txt>`_ defines the endpoint, independent
seed range and analysis. Both deployments of both models used each of 256
seeds. The confidence interval resamples seeds, retaining all four openings
together. A decision counts whether it was taken by Reference or the opponent.
The shot must come from the opponent to count as an event.

From the repository root run::

    python3 -m experiments.policy_scale_v5.opening_tempo.run --output /tmp/opening-tempo

The `opening ledger <results/openings.csv>`_ identifies the decision and
action type of each qualifying first shot. Blank means the opponent did not
fire during that opening. The `summary <results/summary.json>`_ includes the
protocol and model digests.

An independent check used the live HTTP match endpoints for every 32nd seed,
starting with 417082000, in all four seat and model combinations. Across
517 decisions the ledger matched all 32 openings, including the first shot's
type and decision number. Nineteen opened with an ordinary opponent shot,
one with blind fire, and twelve had no opponent shot by decision twenty.
