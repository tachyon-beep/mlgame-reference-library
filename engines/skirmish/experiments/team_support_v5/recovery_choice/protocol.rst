Which recovery die gets the Gym team's probability?
===================================================

Compare replica 516101 before and after training on exactly the same public
decision menus. The motivating exhibition at seed 16597418144678 is excluded.
Earlier assistance work examined whether to call a teammate; this question
starts after help was used and two injury dice are awaiting a choice.

Draw menus independently of either Gym checkpoint. Play the released linear
Reference against stock linear Veteran ×0.75 on the fixed v5 presentation
board for every seed from 3568180000 through 3568181023 inclusive. Play both
Reference deployments (2,048 games); both sides can supply menus. Use native
game and policy samplers. Continue every game to termination. No artificial
states, training, test-data selection or stopping upon reaching an event count.

Registered SHA-256 model identities::

    Reference          0a665b8e27de626409afaae1614ad1076aa0ee24b844354131842dcb820c7ae6
    Veteran ×0.75      dcbe26b2e5f03a3a55ac4a57a6fbc1d53287ffa7b7448ca46415c0a1c55d4d28
    516101 initial     b45f381a2393ef62e8c3c35b2bd6ab99fbe585c3ef9afbe4ce9ed1fbdef45453
    516101 trained     4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3
    actors.json        80be75cf56ae02228a9ce4bd754591deebf498073f9132fcf0f8064899a8f2ef

Eligibility is evaluated before the sampled action. Require two legal
choose_injury actions for the same patient, one per rolled die, with exactly
one keeping the patient on the board immediately after the choice. A roll of
3–5 leaves the patient seriously injured; 6 removes the patient. A 1–2
reduces toughness by one, removing the patient at toughness 1 and leaving
them alive and pinned otherwise. A surviving patient may still be injured.
Validate the classification against the resolved status in both possible
one-step branches, independent of the public survival feature.

Record the first qualifying state per game, independent of acting side, slot,
subsequent choice or game result. Score the identical ordered legal actions
and masked team observation with both frozen Gym actors using their normal
non-sampling distribution. Neither policy influences its sampling game.
Count all games, recovery-start menus, two-die choice menus, qualifying
menus, distinct qualifying games and distinct qualifying seed clusters. Report
sampled placement of the surviving die by slot and the surviving branch by
status. Each sampled game has equal weight; games with no qualifying state
supply no probability measurements.

Primary estimates: mean probability allocated to the immediately surviving
option by each checkpoint and the paired trained-minus-initial difference in
percentage points. Resample 1,024 whole seed blocks (both deployments,
including empty blocks) in each of 10,000 draws with NumPy PCG64(3568182024).
For each draw divide the sum of probability differences by the number of
sampled eligible games; omit and count any empty resamples. Report the
two-sided 95% linear-percentile interval of the paired change. If there
are no qualifying games, report the empty sample. No materiality gate,
inference across training replicas, tactical intent or win-rate claim.

Use the first eligible game in seed/deployment order (west first) as the
viewer example regardless of side or outcome. Independently replay-verify
the sampling game and recover its public observation and two branch outcomes.
Report the probabilities assigned by both networks, the sampler's action
and the immediate outcome. Keep a complete counts ledger and sampled cases.
