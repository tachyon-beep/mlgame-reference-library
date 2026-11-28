Stairs or ladder after two identical-input walks?
=================================================

**The walk changed which elevated station A1 could reach on the very next
decision. Its average effect on the Gym team's terminal score was unresolved.**
In the first exhibition game, at decision 22, A1 could walk from West gate
to either West stairwell or West quay. Both actions supplied exactly the
same 32 float32 inputs and received 10.35% probability each. The recorded
Gym team chose West stairwell, then took the stairs to West platform.

We replayed that exact position, imposed each walking choice, and let both
original policies play on under 4,096 paired random futures. The Gym team
played west against Veteran ×0 throughout.

.. csv-table::
   :header: "Forced walk", "Gym wins", "Draws", "Gym losses", "Gym score"

   West stairwell,987,2973,136,60.39%
   West quay,953,3031,112,60.27%

Wins counted one point and draws half. The stairwell-minus-quay difference
was **+0.12 percentage points**, with a **95% paired Monte Carlo interval
of −0.67 to +0.93 points**. On 1,012 of the 4,096 paired futures the terminal
W/D/L differed between arms. The estimate averages those differences; an
individual continuation can end differently even with similar mean scores.

In every continuation, the Gym team's next menu was decision 23, with
A1 its only eligible fighter. From the stairwell, A1 could immediately move
to West platform via stairs. From the quay, A1 could immediately move to
West gantry via ladder. The continuation policies could select any legal
action at decision 23. Only decision 22 was forced.

This is one round-four position with the supplied frozen teams and one
fixed opponent setting. The interval describes uncertainty from sampling
future dice and policy draws. It gives no estimate for other teams, other
openings or training changes.

Watch and reproduce
-------------------

From the extracted Gym demo directory, run the original game with NumPy::

    python3 demo.py --lineup exhibition --play scale_0 --seed 216249992380840 --reference-side 0 --output opening.json
    python3 demo.py --verify opening.json

Open the replay in the viewer and inspect decisions 22 and 23. The original
game was a Gym win in 115 decisions. A separately simulated branch imposing
the naturally sampled stairwell move under unchanged native random streams
matched every action, event, full post-state and RNG state through termination;
the Match export matched the archived exhibition replay's SHA-256. The CLI
file includes a trailing newline and verifies the same 115 decisions. The alternative
futures start at a copied decision-22 state with fresh streams, so their IDs
are continuation identifiers, not live opening seeds.

From the repository root, reproduce the registered study with the pinned
Gym archive, NumPy, and an empty results directory::

    git show b8857cd:dist/stand-off-demo-gym.zip > /tmp/west-walk-gym.zip
    STUDY=experiments/external_gym/route_inputs/continuation
    python3 "$STUDY/run.py" --archive /tmp/west-walk-gym.zip --output /tmp/west-walk-study
    python3 "$STUDY/audit.py" /tmp/west-walk-study
    diff -rq "$STUDY/results" /tmp/west-walk-study

The `protocol <protocol.rst>`_ was frozen at b2b3f79. The
`complete paired ledger <results/pairs.csv.gz>`_ records each terminal
outcome and next Gym menu. The `summary <results/summary.json>`_ includes
the paired 3×3 outcome table. The `trace checks <results/checks.json>`_
cover the original game plus both arms of the first two continuation IDs,
compared decision-by-decision to the normal spectator controller.
