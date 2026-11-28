Can one trained opponent supply several difficulty levels?
==========================================================

Use the released rules-v5 Reference and Veteran from calibrated_lineup.load_lineup.
Multiply every Veteran coefficient by one of 0, 0.25, 0.5, 0.75 and 1. Each team
keeps the same coefficients throughout its game. The ordinary linear softmax,
seat-specific sampler, observation, action mask and simulator stay fixed. At zero
every legal action is equally likely. A positive scale preserves Veteran's
preference ordering within a position and changes how often it picks each action.

For each fixture, play all five scales against Reference with both seatings.
Use 512 fixed-board seeds starting at 913760000. Reuse the 24 Workshop v2
layouts numbered 73421000 through 73421023 from the midpoint study, with 16
fresh seeds per layout beginning at 913761000 plus 16 times the zero-based
layout index. The 8,960 games use the same fixture and seat pairings at every
scale. Run the unmodified live Match path on the first and last seeds of each
arena family to cross-check the evaluation path. Preserve all outcomes.

Score opponent wins as one, draws as one half and losses as zero. Report wins,
draws and losses for every scale on each arena family. For the four adjacent
opponent score differences, bootstrap 10,000 times, resampling paired seeds on
the presentation board and whole layouts on Workshop. Keep both seats and all
scales together in every cluster. Use bootstrap random seed 913762000 for the
fixed board and 913762001 for Workshop. For each family use the 1.25th percentile
with linear interpolation as the one-sided lower bound for each contrast (95%
familywise Bonferroni criterion). Accept a five-step difficulty order for that
arena family only if all four bounds exceed zero. Treat seat and single-layout
differences as descriptive. Publish the result including any reversals or
indistinguishable neighbors. Keep the five existing demo opponents available.
