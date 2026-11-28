Does the confidence result transfer to the released Gym network?
==============================================================

Use the already selected demo actor, replica 516101 at its trained checkpoint
in experiments/external_gym/results/actors.json. Against the released v5
linear Reference, test the same five confidence settings used for Veteran:
0, 0.25, 0.5, 0.75 and 1. Multiply only the 16 final output coefficients.
The input matrix and hidden bias, feature precision, engine, action mask and
NumPy policy sampler remain identical across settings. Do no training or model
selection. Verify the ×1 parameters against the installed trained model and
verify uniform probability on all legal actions at ×0.

Use each setting from both seats on each seed. The fixed arena uses 512 seeds
starting at 914370000. Use the same 24 Workshop layouts 73421000–73421023 as
the linear study with 16 fresh seeds per layout starting at 914371000 plus
16 times the zero-based layout index. This yields 8,960 games. Cross-check
the first and last seed in each arena family, for both seats and all settings,
with the live spectator Match API. Retain the raw outcomes.

Reuse the registered linear-study score and four-adjacent-comparison decision
rule. Give each opponent win one point, each draw half, and each loss zero.
For each of 10,000 bootstrap draws resample matched seeds on the fixed board,
or matched layouts on Workshop, keeping all five settings and both seats
together. Use bootstrap seeds 914372000 and 914372001 respectively and linear
interpolation for the one-sided 1.25th-percentile lower bounds (95% familywise
Bonferroni criterion within each arena family). Require all four lower bounds
above zero to conclude five distinguishable score levels on that arena family.
Report every outcome including ties or reversals and uncertainty. The test
concerns this trained Gym actor against this Reference and does not establish
a general property of neural policies. Use the standard local checkpoint
interface to demonstrate it and retain the existing presentation lineups.
