Veteran challenger protocol
===========================

Prospectively fixed before training or evaluation on workshop-v1. The subject is a weight update for the v3 gang policy. The frozen production policy file has SHA-256 c3e58429c69c1e9247017ceb6c917b729251d3cbd9cac94f054ca1571c2fae1b. Every checkpoint uses the production legal actions, 28 features, linear softmax and stochastic sampler.

Training and selection
----------------------

* Three independent runs start at the shipped Veteran weights. Each uses 96 updates of 128 full games (36,864 training games total). Each samples workshop-v1 layout seeds 11000 through 11127. Independent training RNG seeds are 813391, 813393 and 813397. Match seeds come from three separate million-seed bands beginning at 81, 82 and 83 million.
* Train against the frozen Reference, frozen Veteran, and previous challenger checkpoints. Opponent categories rotate and the learner alternates sides. Return is +1 for victory, 0 for a draw and -1 for defeat. A Monte Carlo policy gradient uses an opponent-and-side baseline estimated from earlier batches. Adam updates the existing weights. Aim, movement, injury choices and survival provide no additional rewards.
* At updates 32, 64 and 96, average the three replicas' corresponding weights componentwise. Calibrate these three mixtures against Reference and Veteran on 12 workshop layouts 21000–21011, 12 seeds per layout, twice per seed with sides swapped. Calibration match seeds start at 91 million. Select the epoch maximizing the smaller of the score gain versus Veteran's own Reference matchup and the direct score margin over 50% versus Veteran. Break ties in favour of the earlier epoch. Report all replicas' calibration results at the chosen epoch. Freeze one averaged checkpoint before starting evaluation.

Reserved experiment
-------------------

* Use 24 untouched workshop layouts 31000–31023, 32 match seeds per layout starting at 101 million, playing both starting sides. Evaluate challenger versus Reference, Veteran versus Reference, and challenger versus Veteran on matched fixtures. These give 1,536 games per matchup. A win earns one point, a draw half a point, and a loss zero.
* The two primary effects are the difference between challenger's and Veteran's scores versus the same Reference, and challenger's direct score against Veteran minus 50%. Require a gain of at least five percentage points on each endpoint with both paired 95% lower bounds above zero. Resample layouts and then matched seed pairs within each selected layout, retaining both sides and all matchups together. The threshold concerns this experiment under this workshop generator.
* Report all wins, draws and losses, layout-level variation, and aggregate secondary observations against the common Reference. Count Aim with no immediate shot available per 100 decisions, aim/move follow-through among legal same-activation follow-ups, aimed shots among all Aim actions, and selected survivals when one recovery die removes the patient and the other leaves them in play. Report numerator and denominator. These measures describe behaviour and do not control checkpoint selection.
* Report an observed seed and decision after freezing the checkpoint. An illustration is independent of selecting the model. Preserve shipped production weights and reports throughout.

Implementation constants
------------------------

Adam uses beta1 0.9, beta2 0.99 and epsilon 1e-8. The learning rate decreases linearly from 0.09 to 0.035. Clip the norm of the mean terminal-return gradient at 2. Update the baseline as 90% previous and 10% last-batch mean. There is no entropy bonus, value network, action-specific target or model-side search. Run the fit and evaluation in separate commands if a checkpoint freeze is required between stages.
