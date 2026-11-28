Does varying opponent difficulty help a new team learn?
=======================================================

Training against Veteran ×0 and ×1 in equal proportions gave a mean held-out learner score of **42.06%**, versus **42.44%** for training exclusively against ×0.50. The difference was **−0.38 percentage points** (paired 95% interval **−2.39 to +1.72**). The interval crosses zero and lies entirely inside the preregistered ±3-point margin. With this learner, arena bank and training budget, the endpoint mixture showed no material advantage on the two unseen opponent settings.

A win earned one point, a draw half a point and a loss zero. Both training arms used the original terminal rewards (+1, 0, −1). Each evaluation cell below contains 3,072 games.

.. csv-table::
   :header: "Training opponent(s)","Held-out opponent","Learner wins","Draws","Losses","Learner score"

   ×0.50,×0.25,373,2294,405,49.48%
   ×0 and ×1,×0.25,403,2240,429,49.58%
   ×0.50,×0.75,149,1877,1046,35.40%
   ×0 and ×1,×0.75,161,1800,1111,34.54%

The descriptive differences at the two settings were +0.10 and −0.86 points. The registered test averaged the settings equally. Its conclusion concerns the half-draw score across these pairings. The midpoint between the two weight scales imposes no corresponding midpoint on action probabilities or game difficulty.

What stayed matched
-------------------

The protocol was frozen at 4ae1be1. Twelve independent initialization seeds each supplied a matched pair. Both learners in each pair received identical initial tensors, shuffled layout and deployment assignments, match seeds and optimizer schedule. Each played 1,536 training games. To keep the return baseline comparable, both arms maintained separate estimates for each assigned opponent slot and learner side. The fixed arm used ×0.50 in both slots; the varied arm used ×0 in one and ×1 in the other. A schedule regression checks that each sampled reward and baseline uses its assigned slot.

The 24 teams used only the public Gymnasium observations, masks and terminal rewards. The fixed arm took 807,501 learner decisions during training, the varied arm 860,739. Equal game budgets can produce different numbers of decisions. All 24 final models were frozen before evaluation, including pairs with weak results.

Evaluation used two opponent settings absent from training and 16 unseen Workshop-v1 layouts, with the same eight match seeds per layout and both learner deployments. The interval resamples paired training starts and layouts, then paired match seeds within each selected layout. It retains both seats and both opponent settings per sampled cell. Twelve trained pairs, rather than 12,288 nominal games, supply the evidence about training variability. The full study completed 36,864 training games and 12,288 evaluation games with zero invalid actions and zero external truncations, in 128 seconds on the tested host using two CPU workers.

Inspect the first held-out pair
------------------------------

The two checkpoint packs in results/fixed.json and results/varied.json each contain all twelve final teams, keyed by initialization seed. From the project root, run the following command using NumPy to load the first varied-arm team as the player::

    python3 demo.py --lineup scales --reference-checkpoint experiments/external_gym/opponent_variety/results/varied.json --reference-key 149930001:trained --play scale_25 --arena workshop-v1-3714415780 --seed 956040000 --reference-side 0 --output varied-replay.json
    python3 demo.py --verify varied-replay.json

Repeat with fixed.json and a fresh output filename to see the fixed-arm team on the same board. In both matches B2 takes aim first. Both drew at the round limit; the sealed viewer independently verified 115 decisions in the fixed-arm recording and 121 in the varied-arm recording. The outcomes and model identities match the retained evaluation.

Reproduce the evidence
----------------------

Use Gymnasium and NumPy in the Python environment. From the repository root::

    git show 90fe16e:dist/stand-off-demo-gym.zip > /tmp/variety-gym.zip
    python3 -m unittest experiments.external_gym.opponent_variety.test_schedule
    python3 experiments/external_gym/opponent_variety/run.py --archive /tmp/variety-gym.zip --workers 2 --output /tmp/variety-run
    python3 experiments/external_gym/opponent_variety/audit.py /tmp/variety-run > /tmp/variety-run/audit.json

The runner uses the pinned release for the Gym, registered learner, actors and replay verifier. It collects every W/D/L result in evaluation.json in layout, match-seed and seat order. A separate audit counts integer half-points from that ledger and reproduces the 20,000-draw interval using resampling multiplicities. It also checks all 24 parameter digests, both fixture identities, game counts and interaction counters.

A clean second fit and held-out evaluation from the archive reproduced every retained result byte for byte, including the 24 final networks, coded outcomes, interval and replay checks.
