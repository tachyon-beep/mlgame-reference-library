# Victory at the checkpoint

[Neutral rules](../../rules/VICTORY.md) · [Fixture](ScoreBoundaryMC.tla) · [Configuration](ScoreBoundaryMC.cfg)

The fixture supplies six objects and a point-value function to the recovered Section10 evaluator. Two agendas per seat contribute a total independently selected from −1, 0, 6, 7 and 8. An agenda outside either score area and an ordinary upgrade with no agenda status are distractors. The invariant compares the counted sums, the outcome and the checkpoint transition to the expected values. It rejects the same transition at the wrong step or on the wrong snapshot.

TLC 2.19 (release 1.7.4, revision 5a47802) passed with 50 states generated, 25 distinct, depth 1, queue empty, 24 November 2026. To reproduce, stage the recovered specification modules and the two files linked above in one directory and run `java -cp tla2tools.jar tlc2.TLC -workers 1 -fp 0 -seed 1 -config ScoreBoundaryMC.cfg ScoreBoundaryMC`. The fixture enumerates inputs and checks a relation directly. It does not execute the parent checkpoint.

For the decision once the two totals are known, classify each total by whether it reaches seven. Those two yes/no answers exhaust the inputs to the decision and give four outcomes (continue, defender wins, attacker wins, draw). The test reaches all four classes. Deriving the totals for arbitrary boards, card-type changes and modifiers, reaching the step from each legal caller, and proving absorption in the assembled game are separate obligations. The simultaneous-win example covers simultaneous score victories.
