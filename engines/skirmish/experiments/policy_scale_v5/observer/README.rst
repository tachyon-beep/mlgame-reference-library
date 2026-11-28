How early can an observer identify the opponent?
================================================

After four opponent decisions, an observer that knew all five Veteran checkpoints identified the exact setting in **34.04%** of 5,120 games (simultaneous 95% interval 33.11–34.98%). When its only possibilities were ×0 and ×1, it identified the correct endpoint in **82.03%** of 2,048 games (80.27–83.74%). Uniform guessing would score 20% and 50%, respectively. Four decisions gave much more information about which endpoint was playing than about the exact intermediate setting.

.. csv-table::
   :header: "Opponent decisions","Five-way accuracy","Interval","Endpoint accuracy","Interval"

   1,24.39%,23.91–24.90%,60.99%,59.77–62.26%
   2,29.63%,28.95–30.31%,73.68%,72.07–75.29%
   4,34.04%,33.11–34.98%,82.03%,80.27–83.74%
   8,42.44%,41.33–43.55%,93.31%,92.19–94.38%

The four-decision intervals cover both primary accuracies simultaneously using a Bonferroni adjustment. The remaining intervals are pointwise 95%. Each of 20,000 bootstrap draws resampled complete seed blocks, preserving the shared opening, samplers, deployments and all policy settings within each block.

Which settings look alike?
--------------------------

Each row contains 1,024 games at the named true setting. Columns show the most likely setting after four opponent choices.

.. csv-table::
   :header: "True scale","Guessed ×0","×0.25","×0.50","×0.75","×1"

   ×0,694,70,121,60,79
   ×0.25,513,78,163,97,173
   ×0.50,319,77,177,121,330
   ×0.75,177,48,175,127,497
   ×1,86,21,123,127,667

At ×0.25 the observer guessed ×0 in half the games (513), and correctly guessed ×0.25 in 78. At ×0.50 it guessed either endpoint in 649 games. Restricting the observer to the two endpoints gave 810 correct and 214 incorrect calls for ×0, and 870 correct and 154 incorrect for ×1.

Each candidate supplied a probability for the exact fighter, action and target selected at the same decision. The classifier added those log probabilities, starting every candidate equally. Rolls and Reference actions affected the state at which candidates scored the next opponent choice. The classifier received no score for those events, match outcomes or knowing the seed. Accuracy applies to this model-aware observer on the fixed board. Human recognition and audience enjoyment remain unmeasured.

There were 190 forced menus across all four-decision prefixes. Each counted as an observed decision and provided zero distinguishing information. One game ended before the eighth opponent decision and retained its last likelihoods. No horizon had a tied top prediction or an unsupported observation. The summary includes confusion matrices, forced counts and retained short prefixes separately at each horizon for both candidate sets.

Watch a confident wrong call
----------------------------

Launch the released viewer with the following command. Choose Veteran ×0.50, keep Reference west and enter seed 923690000::

    python3 demo.py --lineup scales

At match decision three, B1 walked to East quay. Every candidate could make that move. Its probability ranged from 14.3% at ×0 to 22.5% at ×1, giving ×1 a narrow lead with 24.4% of the posterior probability from an equal prior. At decision four, B1 walked to East barricade, which was more likely at the higher scales. At match decision 18, the eighth opponent choice, B1 fired at A1. The observer gave ×1 a 58.5% posterior probability and the true ×0.50 a 9.9% probability. The classifier scored the decision to fire; the shot's miss added no evidence. This prespecified example shows how an increasingly confident guess can still be wrong.

The sealed release verified all 109 decisions in the replay. An independent calculation from the raw feature rows and released weights reproduced the generating policy's probabilities for every legal action at the eight observed menus and all four cumulative readouts for every candidate.

Reproduce
---------

The protocol was frozen at c2c330a. Results cover 512 fresh seeds, 923690000 through 923690511, both deployments and all five true scales. The study uses NumPy for bootstrap intervals; the extracted standard-library distribution supplies the policies, samplers and viewer. Run from the repository root::

    git show cfb44b4:dist/stand-off-demo.zip > /tmp/observer-release.zip
    python3 -m experiments.policy_scale_v5.observer.run --archive /tmp/observer-release.zip --output /tmp/observer-results
    python3 -m unittest experiments.policy_scale_v5.observer.test_observer

The compressed ledger in results/prefixes.csv.gz contains the five cumulative log likelihoods and predicted set at each horizon for every game. The two-candidate predicted set is empty for games played by the three intermediate settings. results/summary.json records the uncertainty estimates and model digests. results/fixture.json lists the reported match's individual choices and probabilities.
