Does the difficulty order survive a deployment swap?
====================================================

Against the frozen v5 Reference, the five opponents stayed in order on the
fixed presentation arena with either deployment. Veteran won 213 of 512 games
when it started east and 242 of 512 when it started west. A presenter can use
either side to show the difficulty order. Quote a deployment when reporting its
win rate, or average both deployments as the original study did.

Outcomes by starting side
-------------------------

Each cell gives opponent wins, draws and losses, then its score counting a win
as one point and a draw as half a point. ``Ref west`` puts the opponent east.
Each fixed-board cell contains 512 games. Each Workshop cell pools 384 games
from 24 layouts with 16 seeds per layout.

.. csv-table::
   :header: "Opponent W/D/L (score)", "Fixed Ref west", "Fixed Ref east", "Workshop Ref west", "Workshop Ref east"

   "Rookie", "28/345/139 (39.16%)", "33/333/146 (38.96%)", "28/257/99 (40.76%)", "34/243/107 (40.49%)"
   "Lower midpoint", "72/331/109 (46.39%)", "93/317/102 (49.12%)", "66/234/84 (47.66%)", "66/240/78 (48.44%)"
   "Regular", "111/313/88 (52.25%)", "138/289/85 (55.18%)", "103/217/64 (55.08%)", "87/242/55 (54.17%)"
   "Upper midpoint", "163/287/62 (59.86%)", "209/255/48 (65.72%)", "131/216/37 (62.24%)", "134/218/32 (63.28%)"
   "Veteran", "213/240/59 (65.04%)", "242/238/32 (70.51%)", "154/210/20 (67.45%)", "150/210/24 (66.41%)"

How much separates adjacent policies?
-------------------------------------

Each difference compares both policies on the same match seeds with the same
Reference seat. Values are percentage points of opponent score, followed by a
pointwise two-sided 95% bootstrap interval. All eight fixed-board intervals
lie above zero. The Workshop point estimates also increase on both sides. Its
Veteran advantage over the upper midpoint with Reference east has an interval
that includes zero. Pooled Workshop rates describe the sampled layouts as a
group. Individual layouts and short live series can reverse the ordering.

.. csv-table::
   :header: "Adjacent score gap (pp)", "Fixed Ref west", "Fixed Ref east", "Workshop Ref west", "Workshop Ref east"

   "Lower midpoint over Rookie", "+7.23 [3.91, 10.45]", "+10.16 [6.84, 13.38]", "+6.90 [3.12, 10.55]", "+7.94 [4.43, 11.46]"
   "Regular over Lower midpoint", "+5.86 [2.54, 9.18]", "+6.05 [2.44, 9.67]", "+7.42 [2.99, 11.72]", "+5.73 [2.60, 9.11]"
   "Upper midpoint over Regular", "+7.62 [3.91, 11.23]", "+10.55 [6.93, 14.16]", "+7.16 [2.86, 11.20]", "+9.11 [4.95, 13.54]"
   "Veteran over Upper midpoint", "+5.18 [1.46, 8.79]", "+4.79 [1.27, 8.30]", "+5.21 [2.34, 8.07]", "+3.12 [-1.17, 7.29]"

What changes when the ranked opponent starts west?
--------------------------------------------------

Each row pairs the same opponent and match seed across deployments. The upper
midpoint and Veteran scored higher from the west on the fixed arena. These
games cannot distinguish a terrain effect from a change in the seat-specific
policy RNG streams or other aspects of deploying on that side.

.. csv-table::
   :header: "Opponent west minus east (pp)", "Fixed", "Workshop"

   "Rookie", "-0.20 [-3.52, 3.22]", "-0.26 [-4.04, 3.52]"
   "Lower midpoint", "+2.73 [-0.98, 6.64]", "+0.78 [-3.52, 5.08]"
   "Regular", "+2.93 [-1.17, 7.03]", "-0.91 [-6.12, 3.52]"
   "Upper midpoint", "+5.86 [1.95, 9.67]", "+1.04 [-2.73, 4.95]"
   "Veteran", "+5.47 [1.66, 9.38]", "-1.04 [-3.91, 1.95]"

Method and reproduction
-----------------------

This descriptive follow-up uses the 8,960 original outcomes in
``results/matches.csv``. The registered primary comparison combined both
seats in each arena family. The intervals here were calculated afterward with
individual 95% coverage targets and no multiple-comparison adjustment. The two seat estimates share the same seeds.

The 10,000 bootstrap draws resample whole matched seeds on the fixed board
and whole layouts on Workshop, with replacement. Every draw retains all five
policies and both seats. The bootstrap uses the original study's random seeds
73421293 and 73421294 respectively, with linear interpolation at the 2.5th
and 97.5th percentiles. From the repository root, regenerate the tables or
check them against this report with standard Python::

    python3 -m experiments.midpoint_v5.deployment
    python3 -m experiments.midpoint_v5.deployment --check
