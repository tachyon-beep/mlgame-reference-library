# Early and late bypass of Troll

One Runner basic run on HQ reaches a rezzed Troll with no subroutines. The board supplies installed Femme Fatale, Lustig and Cyberdelia, Sunny Lebeau's base link of two, and Femme's installation choice. The choice can bind the encountered Troll or a second physical copy protecting R&D. Only the exact encountered object enables the Femme offer. Troll's mandatory trace is bound to the HQ encounter. [Rules v26.03, §§6.1.3d, 6.5.7–8, 6.9.3, 9.2.8f, 10.8.6](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Pinned card archive](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards)

| Branch | Encounter effects | Results |
| --- | --- | --- |
| Femme at encounter beginning | Runner takes the optional ability, pays one per current subroutine, and finishes its zero-cost checkpoint. The bypass ends the phase and closes the beginning reaction with Troll's trace still pending. | No trace, no paid step, no subroutine step, no full-break event and no Cyberdelia gain. Lustig remains installed. |
| Lustig during the encounter paid step | Runner passes the beginning reaction opportunity. The Corp and Runner each choose zero trace boost in that order, and trace strength two ties Sunny's link two. Entering the paid step records the Runner fully breaking Troll without an object credited for the break. Cyberdelia gains one credit before the Runner is offered the paid ability. Lustig goes to the heap as the cost, the checkpoint drains, and the ability bypasses Troll. | The paid window finishes before the phase checkpoint and move to Movement. No subroutine step. Runner ends the branch with six credits and the new Lustig heap object. |
| Keep Lustig | The same trace fails and the same full-break event awards one credit. Both players pass paid priority. The empty subroutine step begins and finishes normally. | One credit gained, Lustig still installed and no bypass event. |

The same run, server and encountered object survive to Movement in all three paths. Each emits exactly one pass of Troll and one pass-all-ice event. A single encounter phase-end event appears on each path. The model uses the recovered action entry, run initiation and positioning, approach, encounter, full-break and bypass relations, Section 9 paid-option and payment/return records, and the recovered Movement pass. [Model](TrollBypassMC.tla) · [Recovered Section 6](</home/john/netrunner-recovery-2026-11-22/spec/Section6.tla:333>) · [Recovered Section 9](</home/john/netrunner-recovery-2026-11-22/spec/Section9.tla:351>)

The initial board and Femme installation binding are supplied. Both players start with five credits, the Runner has four clicks and there is no prior full break that turn. Both trace boosts are fixed at zero, with separate actor steps and explicit strict-greater-than calculation at the tie. Trace link modifiers, paid boosts and the successful-trace choices are outside this fixture. The local reaction records and quiet checkpoint completions model only the printed effects and the required order. The run reaches step 6.9.4a, the pass of Troll. [Model configuration](TrollBypassMC.cfg)

## Replay

~~~sh
python spec/formal/troll-bypass/replay.py /path/to/recovered/spec /path/to/tla2tools.jar
~~~

The script verifies the original recovery imports and TLC JAR and runs the configurations in its printed scratch directory. The baseline checks 57 distinct states at depth 20 with an empty queue. Three separate endpoint witnesses confirm that each branch reaches the pass. Five controls substitute an early full break, attribution to Lustig, an early trace after bypass, a waived trash move, and a definition-level match to the other Troll. Each trips the named invariant. [Counts, hashes and compressed logs](receipt.json)
