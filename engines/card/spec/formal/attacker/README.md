# Attacker turn and round-trip verification

[Attacker rules](../../rules/ATTACKER-TURN.md) · [Round model](AttackerRoundMC.tla) · [TLC configuration](AttackerRoundMC.cfg) · [Reachability probes](AttackerRoundWitnesses.tla) · [Clause proof map](../clause-proof-map.csv)

The round runs on the same ordinary admitted decks from equipment selection through the first defender turn, the attacker turn, and the next defender draw. It carries the live board, deck order, hand order, identity, counters, prior paid choices and defender discard through both handoffs. The first defender discard and its other admission profiles have a separate configuration with broader profile coverage. [Defender discard verification](../discard/README.md)

| Timing | Executed witness and invariant |
|---|---|
| §§5.7.1a–d | Add four clicks, run the attacker-first pre-begin paid window, refill the active attacker source in the effects fixture, and emit and drain the formal turn-begin event. The attacker deck and hand stay as dealt through this sequence. |
| §§5.7.1e–i | Open a fresh paid window before each click decision, plus one after the fourth action. The loop latches the click decision before payment, separates cost and completion reactions, then returns through §5.7.1g. Both seats receive priority with a checkpoint before an opportunity. An option retains priority and clears the previous pass. Two consecutive passes close the window. Recovered site and rez checks allow eligible non-ice defender rez and exclude ordinary scoring in all three attacker paid sites. |
| §5.7.2a | At an ordinary maximum of five the hand remains as dealt. At three the attacker chooses any two of five physical cards for one simultaneous faceup discard. At zero all five move. At minus one the defender wins before movement. Skipping the step preserves the five cards at limits three and minus one and leaves the hand check unperformed. The public heap projection exposes the physical IDs and card names to both seats. |
| §§5.7.2b–e | Run the final paid window and click-loss step, emit both formal end events in one set, and drain their reactions while the attacker still owns the turn. In the late-return fixture a reaction moves the first of the two discarded cards back to hand. The attacker hands off with four cards at a limit of three and the other card remains in the public heap. |
| §§5.1.4 and 5.6.1 | Start the second defender turn at §5.6.1a on the resulting position, increment the defender begun count at §5.6.1d, and use the actual top card in the existing draw procedure. A successful draw reaches §5.6.2a on turn 3 with begun counts of two defender and one attacker. The last-card opening fixture later reaches a second mandatory draw from the empty defender deck and awards the attacker the game. An earlier terminal draw and the hand-limit flatline also absorb further round moves. |

**Bound.** The fixed deal uses the Ordinary profile in Plain, Effects, Last and Empty opening modes. All attacker actions use the one-click gain-credit basic action. The hand-limit adjustments, skip and late return model synthetic effects. The Effects fixture also supplies the bounded once-per-game paid ability inherited from the opening and one attacker turn-begin credit. The next defender turn uses an unmodified single-card draw. The existing opening shortage effects belong to the opening turn. Priority is checked at the bounded paid sites. Cost reactions, end reactions, interrupts and checkpoints with no fixture effect are summarized at the named boundaries. Runs, attacker actions with other effects, forced attacker phase endings, installed defender targets, nonordinary admission profiles, arbitrary reaction queues, and repeated rounds remain outside this execution. Progress assumes weak fairness for the continuously enabled round transition.

## Reproduction

Use the recovered dependencies, OpenJDK and TLC build in the [defender discard receipt](../discard/README.md). Copy this directory's two TLA+ modules and configuration into the same scratch directory as the defender discard model and its dependencies.

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC \
  -workers 2 -seed 1 -fp 0 -config AttackerRoundMC.cfg AttackerRoundMC
~~~

The reachability probes ask TLC to disprove exclusion of each completed witness. Each expected violation of `WitnessExcluded` has exit code 12 and supplies a trace. Run them in the scratch directory with Bash.

~~~sh
set -eu
for witness in Standard Excess Zero Negative SkipNegative SkipExcess LateReturn SecondDeckOut OpeningDeckOut
do
  cat > "witness-$witness.cfg" <<EOF_CFG
CONSTANT WorkedExample = TRUE
CONSTANT WitnessCase = "$witness"
INIT WitnessInit
NEXT RoundNext
INVARIANT WitnessExcluded
EOF_CFG
  status=0
  java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config "witness-$witness.cfg" \
    AttackerRoundWitnesses > "witness-$witness.log" 2>&1 || status=$?
  test "$status" -eq 12
  grep 'Invariant WitnessExcluded is violated' "witness-$witness.log"
done
~~~

For the premature-handoff control, work in another scratch copy. In `RoundMove`, replace the `RunnerEndReactions` branch's `DrainRunnerEnd` with `AdvanceRunnerTo("RunnerHandoff")`. Re-run `AttackerRoundMC.cfg`. The mutant advances the handoff cursor as if both end reactions had drained and leaves the reaction flag unset.

## Results

TLC v1.8.0 build `bc1b506` checked 5 initial states, generated 612,654 states, and finished with 596,435 distinct states at depth 184 and an empty queue. Safety and eventual second defender Action or a terminal result both passed.

| Reachability probe | Last state in witness trace | Final result |
|---|---:|---|
| Standard | 164 | Second defender Action, five cards retained |
| Excess | 162 | Second defender Action, two public discards |
| Zero | 162 | Second defender Action, all five cards discarded |
| Negative | 140 | Defender wins at §5.7.2a with no movement |
| SkipNegative | 162 | Second defender Action, five cards retained |
| SkipExcess | 162 | Second defender Action, five cards retained |
| LateReturn | 162 | Second defender Action, four cards in hand and one in heap |
| SecondDeckOut | 162 | Attacker wins at the second mandatory draw |
| OpeningDeckOut | 23 | Attacker wins at the opening mandatory draw |

The premature-handoff mutant produced a `RunnerOrder` counterexample at state 120, when the defender was active with the attacker's end reaction still undrained.

| Checked source | SHA-256 |
|---|---|
| AttackerRoundMC.tla | `353368b406e8b2910de8fbf4da53cfcb663f7e0e51f6855778527e6fe9cf6ca2` |
| AttackerRoundWitnesses.tla | `42635e955275cca7b4c75a425fa76a70d5e49806054801d3141eccd9975c0f06` |
| DefenderDiscardMC.tla | `1af3692fe1ecdd8ad8f7f881481e9ba90409371a2448915d14151a7fc058a562` |
