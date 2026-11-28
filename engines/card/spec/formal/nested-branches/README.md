# Conditional instructions and nested costs

The fixture checks the branch rules in §§1.16.11c–d against five printed cards. It starts immediately before each ability resolves. Each row uses a prepared board and trigger history. [Costs audit](../chapter-one-audit/costs.md#printed-controls-for-conditional-wording) · [Comprehensive Rules v26.03, p. 18](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=18)

| Position | Checked resolution |
| --- | --- |
| **Pan-Weave**, first successful HQ run this turn | The Corp loses its one credit and the Runner gains one. At zero Corp credits, the Runner gains nothing. Both histories have no offer and no nested payment. [Card text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/pan_weave.json) |
| **Chrysopoeian Skimming**, one agenda in HQ | If the Corp reveals the agenda, both players see it, it stays in HQ, and the Runner gains a click and draws one card. On decline, the Runner looks privately at the three cards in R&D in order, with no click or draw. [Card text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/chrysopoeian_skimming.json) |
| **Standoff**, below the Corp win threshold | If the Runner declines, the Corp draws one, gains five credits and receives no repeat offer. If the Runner trashes their installed card, the Corp receives a separate offer to trash its own card to repeat. When the Corp declines, its card remains installed and the draw and credit gain do not occur. [Card text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/standoff.json) |
| **Grifter**, turn end | A prior successful run gives the Runner one credit and leaves Grifter installed. Without a successful run, Grifter goes to the heap. Both histories have no offer and no nested payment. [Card text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/grifter.json) |
| **Tollbooth**, encounter | With three credits, the Runner spends all three in one compulsory payment and the encounter continues. With two, the Runner keeps both and the run ends. Both positions lack a nested pay-or-decline offer. [Card text](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tollbooth.json) · [Verified rulings](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/tollbooth.json) |

The normalized directives are transcribed from the pinned English texts. The module maps those forms to the recovered branch operator and checks the nested instruction return with Section 9. Each successful nested payment shares an instruction-end boundary with its payment transaction. Decline has an instruction-end boundary and no payment transaction. The fixture executes Section 1 credit, reveal, trash and movement operators and checks disclosure while the ability is still resolving. Tollbooth uses the credit-spend action and records the encounter outcome and compulsory payment separately.

The eight starting snapshots yield ten terminal histories. The fixture covers one legal agenda and one installed card per side. It follows Standoff through at most one repeat offer, with the Corp declining that offer. Free-form text parsing, trigger discovery, other reactions and later encounter steps are outside its bounds.

## Reproduction

Copy the recovered modules listed in the [receipt](receipt.json) to a scratch directory. In that directory apply the syntax-only compatibility patch with `patch -p0 < /path/to/recovered-section1-sany.patch`. The patch parenthesizes a set union before set difference in the recovered `Section1.tla`. Copy the local model and configurations to the same scratch directory and run the receipt command with the pinned TLC JAR. The positive run checks all 41 reachable states and the termination property. Each mutation exits with an invariant counterexample.

| Configuration | Expected result |
| --- | --- |
| NestedBranchesMC | Pass |
| LossAsPayment | Reject treating Pan-Weave’s mandatory loss as a nested payment |
| ReversePositiveOtherwise | Reject executing Skimming’s wrong continuation |
| ReverseNegativeOtherwise | Reject reversing Standoff’s first continuation |
| RepeatDeclineFallsThrough | Reject giving the Corp the outer decline consequence after declining the repeat offer |
| ReversePlainOtherwise | Reject reversing Grifter’s ordinary condition |
| DeclineRequiredPayment | Reject ending the Tollbooth encounter via an affordable refusal |
| PublicLook | Reject exposing Skimming’s R&D look to the Corp |
| DropPaidBoundary | Reject a paid nested instruction boundary missing the payment cause |
