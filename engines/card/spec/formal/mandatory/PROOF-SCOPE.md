# Mandatory choices and the decision checkpoint

For a choice between effects under §9.12.3c, calculate which alternatives can fully resolve at the moment of choice. Every such alternative can be chosen. An empty menu produces no effect. Refusing an additional cost on a single requirement follows a different rule. Once the player commits to an effect, normal interrupts can change its result. [Pinned rules §§9.11.4g and 9.12.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The [proof](MandatoryChoiceProof.tla) checks both directions for the canonical decision record. Given a valid source, a matching decision request and an accepted feasibility profile, the recovered decision operator accepts exactly a feasible choice or the no-effect disposition when there is no feasible choice. The player cannot use an additional-cost refusal to escape a choice. The second theorem excludes methods other than one explicitly required. The third proves an accepted return for a choice preserves the original option and decision record and cannot report a declined original additional cost. It assumes the resolving record has the stated fields.

The feasible set comes from declared methods, ordinary legality, legal complete targets and affordable payment allocations. The caller supplies the alternatives and failures. A missing legal target or payment path can therefore still produce an incorrect menu in play. The proof does not claim to generate these profiles or execute the chosen effect.

The recovered Section9MC assertions at lines 15636–15664 contrast two trash methods on access with a requirement to pay the trash cost. Lines 15677–15696 compare the same two options on successive Fairchild subroutines. With three credits and no installed card, the first choice is forced payment; the second has neither payment nor a trash target. These recovered examples supply their decision snapshots separately. Lines 15712–15721 and 15765–15776 compare the False Echo multiple-choice case with the singular additional cost from Service Outage. Lines 15924 onward exercise a chosen tag that is subsequently avoided by Decoy.

TLAPS 1.5.0 discharged six obligations across three named theorems. The reproduction runner compares the operators against recovered Section9.tla lines 5632–5634, 5698–5702, 5706–5726 and 5748–5758 before proving them.

## Two consecutive mandatory choices

[FairchildPairMC](FairchildPairMC.tla) carries the same credit balance, installed program IDs and discard pile through the first two unbroken Fairchild 2.0 subroutines. The recovered decision operator validates the menu each time. With three credits and no programs, the first subroutine takes two credits, leaving one. The second then has no feasible effect. If a program was available, trashing it on the first subroutine removes that particular target from the second menu and preserves the credits. The attacker chooses the target if both programs are available.

The model starts from a prepared encounter immediately before the first decision, with zero to four credits and any subset of two installed programs. Payment and trash update a local physical inventory. The matching recovered decision snapshot projects the installed cards and resources; the discarded cards remain in the inventory. The fixture assumes quiet checkpoints and no interrupts. It stops before the third subroutine. Eligibility, resolution of interrupts and the general payment and trash procedures have separate evidence.

Using the recovered Section9MC modules with TLC 1.8.0, the [configuration](FairchildPairMC.cfg) reached 172 distinct states from 20 starting positions, at depth five. Safety and eventual completion passed with weak fairness for the move step. As a control, replacing the current cash in the Site operator with the starting cash violated MenuAndInventory at depth three, when the next menu still offered an unaffordable payment. To reproduce, stage the recovered modules and the pair's TLA+ and configuration files together and run:

~~~sh
java -Xmx1g -cp /path/to/tla2tools.jar tlc2.TLC -workers 1 -config FairchildPairMC.cfg FairchildPairMC
~~~
