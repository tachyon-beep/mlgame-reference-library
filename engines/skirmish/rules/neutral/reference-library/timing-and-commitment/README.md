# ML Game Reference Library · Timing and Commitment

A guide to experimenting with the order in which players act, the opportunities a decision gives an opponent, and the cost of waiting.

## Where to begin

Start with *Which container moves first?* Use the same position for each replay. Make both predictions before reading the baseline. For a repeat session, the comparison on the last step gives the counts and the activation traces.

1. [Set the position](01-which-container-moves-first.md#position) with two carriers and one defender.
2. [Make a prediction](01-which-container-moves-first.md#prediction) for each opening move.
3. [Play the baseline](01-which-container-moves-first.md#baseline) north first, then south first.
4. [Change the defender’s policy](01-which-container-moves-first.md#policy) and keep ordinary alternation.
5. [Change the activation handoff](01-which-container-moves-first.md#handoff) and restore the original defender policy.
6. [Compare the claims](01-which-container-moves-first.md#observation) across all six runs.
