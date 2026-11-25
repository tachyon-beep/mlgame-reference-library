# Which simultaneous effect applies next?

Under §9.12.1d–e a waiting effect takes its dependencies from the current game state. If any waiting effect is independent, choose among the independent effects. Consider the hosting exception only when every waiting effect depends on another. [Pinned rules, pp. 84–85](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The [TLAPS proof](EffectOrderProof.tla) checks the recovered selection operators in Section9.tla, lines 5346–5357. It takes the current raw dependency relation as input. The caller must establish that relation by examining the effects and how they change the current characteristics.

| Claim | What follows |
|---|---|
| IndependentFirst | While any effect is independent, the legal choices are exactly the independent effects in the original relation. Hosting makes no difference at this point. |
| HostedCycleEligibility | With no independent choice, a waiting effect becomes eligible exactly when every remaining prerequisite it has is an effect of its own host, as identified by the model’s hosting test. |
| TwoEffectHostedCycle | In a mutual dependency between two effects with only the child-to-host dependency removable, the child must go first. |
| NonHostedCycleStaysUnresolved | If there is no independent effect and no dependency qualifies for removal, the selector returns no choice. This conditional result does not establish a reachable printed-card position with an unresolved cycle. |

The recovered Hush-on-Magnet example constructs the two edges, rejects the host-first step, and checks that suppressing the host ability prevents its effect from applying. A second example inserts an independent strength modifier into that same position. The modifier goes first, then the hosted effect becomes eligible. The synthetic residual-cycle case cross-sets two objects’ strengths. No printed card producing that case has been identified here. See Section9MC.tla lines 14816, 14866 and 14886. The ordinary Section9MC configuration exercised these assertions in its twelve-block run.

The four theorems quantify over arbitrary waiting sets and raw relations subject to the stated premises. Their 14 TLAPS obligations address eligibility for one step. Deriving dependencies from live card text, applying a chosen effect, and proving agreement on final characteristics across all permitted orders remain separate obligations.
