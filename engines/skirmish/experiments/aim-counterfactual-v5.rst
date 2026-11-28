Removing unusable Aim choices changed play and left Veteran's score similar
============================================================================

Keep the released Veteran. In 1,536 paired seat-games on 24 unseen Workshop
layouts, removing Aim whenever the fighter could not follow it with Shoot moved
Veteran's score from 68.20% to 68.13%. The paired 95% interval for the change
was −2.96 to +2.86 percentage points. The experiment rules out the five-point
Workshop gain we set as the threshold for further testing under this protocol.

================  =====  ==================  ==================  ========================  ========================
Arena             Pairs  Released W/D/L      Filtered W/D/L      Score change, pp [95%]    Draw change, pp [95%]
================  =====  ==================  ==================  ========================  ========================
Fixed demo          512  223 / 244 / 45      232 / 242 / 38      +1.56 [−2.05, +5.08]      −0.39 [−5.86, +4.88]
Unseen Workshop   1,536  664 / 767 / 105     668 / 757 / 111     −0.07 [−2.96, +2.86]      −0.65 [−5.08, +3.65]
================  =====  ==================  ==================  ========================  ========================

Seat 0 and seat 1 score changes were +2.34 and +0.78 points on the demo,
and −0.85 and +0.72 points on Workshop. Both arms played frozen Reference
with the same initial dice and per-seat sampler seeds. Both seats stayed
together in resampling and Workshop layouts were the outer sampling unit.
The fixed-board lower bound also missed the prespecified −2-point guard.

What replaced Aim
-----------------

* On the demo, 3,442 of the released Veteran's 3,467 Aims had no possible
  follow-up shot. In the filtered arm, 14,392 of 22,248 Veteran decisions
  contained positive probability on such Aims. Using the same random draw
  against the original distribution at each filtered state identified 3,381
  direct replacements (15.2% of decisions, across 509/512 games). These
  became 2,482 Moves, 821 Holds and 78 other actions. The replacement picked
  a different fighter 71 times.
* On Workshop, 10,050 of 10,145 released Aims had no possible follow-up shot.
  The filtered sampler removed mass in 41,926 of 66,072 decisions. It directly
  replaced 9,759 Aims (14.8% of decisions, across 1,508/1,536 games) with
  6,842 Moves, 2,725 Holds and 192 other actions. The replacement picked a
  different fighter 192 times. Three replacements were usable Aims by another
  fighter.
* In affected decisions the sampler removed an average 23.7% of original
  probability on demo and 23.3% on Workshop. Renormalizing the retained
  actions also mapped the same uniform draw from one permitted action to
  another 1,599 and 4,631 times, respectively. These are separate from
  the direct replacements. Twenty-eight demo Aims and 77 Workshop Aims
  remained in the filtered games, all offering a follow-up shot.

This intervention changes one model's choice probabilities. Taking Aim can
also defer movement or spend a fighter's remaining action. Removing that
option trades away those behaviours along with the unusable bonus. Once the
two arms choose different actions, later opportunities and combat rolls can
differ. The score intervals apply to these policies, arenas and seed design.
They give no reason to advance this filter as a difficulty or draw-rate fix.

Reproduce from the project root with
``python3 -m experiments.aim_counterfactual``.
Run ``python3 -m unittest experiments.test_aim_counterfactual`` for
baseline versus live action, event and RNG parity, actor-specific action
eligibility checked by advancing isolated copies, and RNG counts.
The sampling plan is in ``aim-counterfactual-v5-protocol.rst``. Exact outcome
transitions, seat results, replacement kinds and sampler counts are in
``aim-counterfactual-v5.json``.
