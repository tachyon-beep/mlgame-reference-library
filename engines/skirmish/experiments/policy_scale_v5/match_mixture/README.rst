One-in-four difficulty using a different opponent each game
===========================================================

Choosing a full-strength Veteran before 53.90% of games and the zero-weight Veteran otherwise **met the registered 21–29% outright-win band** against Reference on the fixed demo board. The lottery opponent won 962 of 4,096 games, **23.49%** (95% interval **22.24–24.76%**). This qualifies for the practical difficulty band. The interval places the mean below exactly 25%.

A developer can choose between two experiences. The previously qualified ×0.35 opponent uses intermediate weights throughout every game. The lottery uses an existing endpoint for a complete game. A player facing ×0 got an opponent that won 4.33% of its sampled games; one facing ×1 got an opponent that won 39.98%. The one-in-four description applies across the lottery's fixtures.

.. csv-table::
   :header: "Strategy or selected endpoint","Games","Opponent wins","Draws","Opponent losses","Outright wins"

   Fixed ×0.35,4096,1003,2460,633,24.49%
   Endpoint lottery,4096,962,2362,772,23.49%
   Lottery selected ×0,1895,82,1265,548,4.33%
   Lottery selected ×1,2201,880,1097,224,39.98%

The paired difference in outright wins, lottery minus fixed ×0.35, was −1.00 percentage point (95% interval −2.73 to +0.76). The lottery won 447 of 2,048 games with Reference west and 515 with Reference east. The fixed opponent won 443 and 560, respectively. Only the lottery was being qualified in this study. The earlier fixed ×0.35 qualification used its own independent matches.

How the selection probability was chosen
----------------------------------------

On the presentation board the released endpoint policies had previously won 42 and 439 of 1,024 games against Reference. A target of 25% is 256 wins per 1,024 games. The weight on the full-strength endpoint was fixed at (256−42)/(439−42) = 214/397, or 53.9043%. This interpolation uses the expectation of choosing one endpoint for a whole fixture. Nobody changes policies during a fixture. Each draw was generated before play from a separate random stream. The registered protocol at e7b7706 fixed all draws, seeds, the win band and analysis before outcome collection.

Opening choices
---------------

Both strategies reached an identical state and ordered legal menu at the first nonforced opponent choice in every matched fixture. Normalized choice entropy measures how evenly a policy spreads probability across the legal actions there. It equals one for a uniform menu. The fixed ×0.35 policy averaged 0.9912. The lottery averaged 0.9644: 1.0000 in its ×0 games and 0.9337 in its ×1 games. The paired difference was −0.0268 (descriptive 95% interval −0.0279 to −0.0258). This measures the opening choice; spectator recognition and player experience were not measured.

Play the first named fixtures
-----------------------------

From the extracted standard viewer, create the original ×0.35 weights and run::

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 0.35 --output veteran-0.35.json
    python3 demo.py --lineup scales --add-opponent Calibrated veteran-0.35.json

Choose seed 978260000 with Reference west. Select Calibrated to play the fixed strategy. The lottery drew 354 from 0 through 396, selecting Veteran ×0. Select Veteran ×0 at that same seed to play the lottery fixture. B1 took Aim in the first decision of both games. Both drew at the round limit, after 104 and 97 decisions respectively. The sealed CLI verified the complete replays, model identities, original legal menus and opening probabilities. Each game can be replayed using its ordinary match seed and the recorded opponent name.

Reproduce
---------

The study played 8,192 matches on the fixed v5 presentation board. Each independent match seed supplied two deployments for both strategies. All 20,000 bootstrap resamples retained both deployments, strategies and lottery assignments within each seed block. The inference covers these policies and this board.

From the repository root, with NumPy installed::

    git show f33430c:dist/stand-off-demo.zip > /tmp/match-mixture-release.zip
    python3 experiments/policy_scale_v5/match_mixture/run.py --archive /tmp/match-mixture-release.zip --output /tmp/match-mixture-results
    python3 experiments/policy_scale_v5/match_mixture/audit.py /tmp/match-mixture-results

The compressed fixtures.csv.gz ledger records every integer draw, named opponent, terminal result and opening entropy. summary.json contains full counts, deployment splits, intervals and policy fingerprints. viewer.json contains the two prespecified fixture checks.
