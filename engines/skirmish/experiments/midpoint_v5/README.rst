Two intermediate difficulties from existing team policies
=========================================================

Averaging two neighboring checkpoints' weights produced an intermediate opponent
against the released v5 Reference in both tests. On the fixed presentation board,
the lower midpoint won 16.1% of its games, between Rookie at 6.0% and Regular at
24.3%. The upper midpoint won 36.3%, between Regular and Veteran at 44.4%.
No further training was needed. Each midpoint uses its one fixed set of 32
weights for every fighter decision throughout the game.

The primary endpoint gave an opponent one point for a win and half for a draw.
All four adjacent score differences cleared the prespecified simultaneous
lower bounds in each arena family. The sample contains 512 paired seeds on
the demo board and 16 per board on 24 Workshop v2 layouts. Every opponent
played both seats with the same match seeds. These rates describe play against
one frozen Reference using the ordinary stochastic sampler.

.. csv-table::
   :header: "Opponent", "Demo wins %", "Draws %", "Score %", "Workshop wins %", "Draws %", "Score %"

   Rookie,5.96,66.21,39.06,8.07,65.10,40.62
   Lower midpoint,16.11,63.28,47.75,17.19,61.72,48.05
   Regular,24.32,58.79,53.71,24.74,59.77,54.62
   Upper midpoint,36.33,52.93,62.79,34.51,56.51,62.76
   Veteran,44.43,46.68,67.77,39.58,54.69,66.93

Each demo cell contains 1,024 games and each Workshop cell contains 768.
Percentages are rounded. Exact W/D/L counts appear in results/summary.json.

How reliable was the ordering?
------------------------------

The table gives each stronger-minus-weaker score difference and its one-sided
simultaneous 95% lower bound, both in percentage points. Each family used its
own 10,000 paired bootstrap resamples. The resampling units were whole seeds
on the demo board and whole layouts on Workshop. Both seats and all five
opponents remained together. The bounds use the linearly interpolated 1.25th
percentile per contrast.

.. csv-table::
   :header: "Adjacent comparison", "Demo gap", "Demo lower", "Workshop gap", "Workshop lower"

   Lower midpoint over Rookie,8.69,6.01,7.42,4.69
   Regular over lower midpoint,5.96,3.17,6.58,3.71
   Upper midpoint over Regular,9.08,6.10,8.14,4.69
   Veteran over upper midpoint,4.98,2.00,4.17,1.04

The score order also held descriptively with Reference on each side. Rows
below list opponent scores in increasing policy order.

.. csv-table::
   :header: "Arena and Reference seat", "Rookie", "Lower midpoint", "Regular", "Upper midpoint", "Veteran"

   Demo west,39.16%,46.39%,52.25%,59.86%,65.04%
   Demo east,38.96%,49.12%,55.18%,65.72%,70.51%
   Workshop west,40.76%,47.66%,55.08%,62.24%,67.45%
   Workshop east,40.49%,48.44%,54.17%,63.28%,66.41%

Each individual Workshop board had 32 games per policy. For score, 11 boards
preserved the strict five-way order, four had ties without a reversal, and nine
had at least one reversal. For outright wins the corresponding counts were
five, eight and eleven. A specific board or a short live series can therefore
show a different order.

What if we choose a parent at random before each game?
-----------------------------------------------------

Giving each parent an equal chance before a game gives the arithmetic mean
of their expected scores. Using the observed parent scores, these mixture
benchmarks were 46.39% and 60.74% on the demo board. The weight midpoints
scored 1.37 and 2.05 points above those values. On Workshop the benchmarks
were 47.62% and 60.77%, with midpoints 0.42 and 1.99 points higher. The mixture
comparison is descriptive. Neither exact linearity of difficulty nor transfer
to unrelated policy families was tested.

Reproduce or play a midpoint
----------------------------

From the repository root, use standard Python. The output contains all 8,960
opponent-perspective outcomes in matches.csv. Columns marked ref0 or ref1
identify Reference's seat. The reconciliation file records 40 terminal-state
hashes after full snapshot comparisons with the live spectator on the first
and last fixture in each arena family. The study also exports its two policies
in the existing format-1 schema.

::

    python3 -m experiments.midpoint_v5.run --workers 1 --output /tmp/midpoint-reproduction
    diff -rq experiments/midpoint_v5/results /tmp/midpoint-reproduction
    python3 demo.py --checkpoint experiments/midpoint_v5/results/midpoints.json --policy-key lower_midpoint --play local --seed 876430000

The optional second worker changes execution speed only. Choose
upper_midpoint for the other policy. The protocol SHA-256 and source pack
SHA-256 are recorded in the summary alongside the outcome and midpoint hashes.
