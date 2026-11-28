Can a developer target one win in four?
======================================

Target an outright Veteran win in 25% of games against the released v5 Reference on the fixed demo board, pooling equal numbers of games on each side. A draw counts as zero wins and is reported separately. The practical acceptance band is 21% to 29%, inclusive.

Choose the setting using only the earlier fixed-board results. At scale 0.25 Veteran won 178 of 1,024 games and at 0.50 it won 307 of 1,024. Linear interpolation at 256 wins gives 0.25 + 0.25 × (256 − 178)/(307 − 178), rounded to the nearest hundredth, or 0.40. Freeze that choice before examining any new outcomes.

Use the public checkpoint scaler on the released full-strength Veteran for all three settings (0.25, 0.40 and 0.50). Play every seed from 845130000 through 845131023 inclusive with Reference west and east at all three settings. Keep all 6,144 terminal outcomes and decision counts. Use the demo’s rules, arena, team policies and ordinary sampler. Verify the first and last seed in both seats at all three settings through the live viewer API against the ledger.

For the primary analysis, resample 1,024 whole seed blocks with replacement 20,000 times using Python random.Random(845132048) and randrange(1024). Each sampled block retains both seats and all three settings. Compute the scale-0.40 outright win fraction each time and report the 2.5th and 97.5th percentiles using linear interpolation between adjacent sorted values. Accept the target only if the entire interval lies inside the prescribed band. Report the decision even if the interval crosses a boundary. The point rate, counts of wins/draws/losses and seat split for all three settings are descriptive. This tests one advance choice against one fixed benchmark.
