A fixed target opponent against four player policies
==================================================

Freeze the ×0.35 Veteran checkpoint from the independent one-in-four recalibration. It previously met the target of 25% outright wins with a practical band of 21%–29% against Reference. Measure its performance against the unchanged v5 Rookie, calibrated Regular, full-strength Veteran and original Reference from the same released player pack. Keep the fixed presentation arena and all rules. No training, retuning, policy selection or further candidate testing.

For each of 512 new match seeds from 867350000 through 867350511 inclusive, play the target against each of the four players with the player west and east. Keep the player in the viewer's Reference role. Record all 4,096 terminal results and decision counts. Report target wins, draws and losses by player and seat plus the balanced-seat pooled outright win rates. Draws contribute zero to outright wins. Reference is the contemporaneous control.

Estimate the paired change in pooled outright win rate for each of Rookie, Regular and Veteran versus Reference. Use Python random.Random(867351024) and randrange(512) to resample 512 whole seed blocks with replacement for 20,000 bootstrap replicates. Each block contains all four player pairings on both sides. For each contrast use linearly interpolated lower and upper percentiles at 0.05/6 and 1 − 0.05/6 to provide simultaneous two-sided 95% Bonferroni intervals. Seat splits are descriptive. This is an estimation study with no acceptance test.

For the first seed, verify a complete public viewer game for each player in both seats. Launch via --reference-checkpoint and --reference-key, attach the frozen target with --add-opponent, confirm both model fingerprints, compare all eight terminal results and decision counts to the ledger, and verify their exports through the release CLI. Conclusions apply to the named checkpoints and board.
