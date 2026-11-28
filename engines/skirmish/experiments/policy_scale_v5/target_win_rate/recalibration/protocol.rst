One recalibration of the target win rate
=======================================

The first candidate, ×0.40, missed the earlier registered acceptance test for a 25% outright Veteran win rate against Reference on the fixed v5 demo board. Retain that result. Make one new candidate from the earlier 2,048-game tallies. Scale 0.25 gave 362 wins and scale 0.40 gave 579. Interpolate to 512 wins as 0.25 + 0.15 × (512 − 362)/(579 − 362), rounded to the nearest hundredth, giving ×0.35. Fix this candidate before scoring the new cohort. Evaluate no other candidate.

Use the public checkpoint scaler on the same released Veteran weights. On every seed from 856240000 through 856242047 inclusive, play ×0.35 and the earlier ×0.40 against the same released Reference, once with Reference west and once with Reference east. Record all 8,192 terminal results and decision counts.

The primary endpoint is the outright Veteran win fraction for ×0.35, equally weighting both deployments. Record draws separately. Use Python random.Random(856244096) and randrange(2048) to resample 2,048 whole seed blocks with replacement 20,000 times, preserving both policies and both seats within each block. Compute the percentile interval by linear interpolation at the 2.5th and 97.5th percentiles. Accept ×0.35 if its entire two-sided interval is contained in [0.21, 0.29]. Report the result either way. The ×0.40 comparator and both seat breakdowns are descriptive.

Launch the distributed standard viewer from its extracted archive, with the two scaled checkpoints installed through its normal attachment option. Verify the first and last new seed for both policies in both seats by making ordinary HTTP requests, comparing all eight end states' winners and decision counts against the ledger, and checking each saved replay through the extracted release CLI. Report the package digest used in the check. A positive test would apply to this fixed arena, Reference policy, and balanced deployment schedule.
