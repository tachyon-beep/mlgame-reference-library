# Blackstone payment and Nasir’s credit loss

This fixture runs the admitted Eli prefix through the Runner’s refill, run initiation, and Eli 1.0’s approach rez. A supplemental rig supplies the printed Runner identity Nasir Meidan and installed Blackstone, Cyberfeeder, Lockpick, and optionally Cloak. The recurring credits refill as physical hosted counters at the real pre-turn step. At Eli’s encounter beginning, Nasir loses the current pool and gains three credits, matching Eli’s printed rez cost. The original hosted credit objects survive the loss, which produces a loss event. [Nasir Meidan](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/nasir_meidan_cyber_explorer.json) · [Eli 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json) · [Comprehensive Rules v26.03, §§1.10, 1.16 and 5.7.1c](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

Blackstone’s paid boost costs three credits, including at least one from a stealth card. Read the following table as source combinations for this boost. Different pool-credit objects produce three physical allocations in each legal row. [Blackstone](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/blackstone.json) · [Cloak](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/cloak.json) · [Cyberfeeder](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/cyberfeeder.json) · [Lockpick](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/lockpick.json)

| Sources | Expected allocation |
| --- | --- |
| Cloak and two pool credits | Legal. Cloak supplies the stealth credit. |
| Cloak, Cyberfeeder, and one pool credit | Legal. Cyberfeeder can pay for this icebreaker and Cloak supplies the stealth credit. |
| Three pool credits, or Cyberfeeder and two pool credits | No stealth credit. |
| Lockpick in any allocation | Lockpick’s credit is limited to decoders. Blackstone is a fracter. |
| Cloak absent | No boost payment is offered even though the pool has three credits. |
| Affordable ability declined | The Runner passes without spending or gaining strength. |

The model enumerates allocations from current credit objects, active hosts, printed permissions, and the current paid option, then independently checks the resulting sets against those expectations. Selecting the option reserves the paid procedure. Payment consumes the selected counters together, debits the corresponding pool total, records the ability use and emits a spend event. Strength increases from three to seven only after the payment checkpoint, with the current run as its duration. The paid procedure returns through the instruction checkpoint. A scoped receipt probe reuses the same local transaction number and checks that the old debit cannot authorize a different priority reception or turn. [Shared contracts](../SHARED-CONTRACTS.md) · [Comprehensive Rules v26.03, §§1.16 and 9.5](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Bounds and reproduction

The prefix supplies the base protected deck and live actions. The supplemental rig and identity histories are supplied, including each installed card’s current incarnation. The fixture executes one refill, one Nasir loss-and-gain sequence, and at most one Blackstone purchase. Cost and instruction checkpoints supply empty reaction chains. The strength duration is recorded at return. Later run-end expiry and the rest of the encounter are outside this model. The replay probe tests receipt matching on altered scope and does not run a second purchase or a second turn.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| BlackstonePaymentMC | 0 | 380 | 337 | 0 | 136 |
| IgnoreRestriction | 12 | 295 | 291 | 3 | 129 |
| LossIsSpend | 12 | 283 | 279 | 3 | 126 |
| LocalIdOnly | 12 | 369 | 332 | 5 | 136 |

Copy the modules listed in the [receipt](receipt.json) and the desired configuration into a clean scratch directory. Run the command from the receipt. It includes five witness classes, all six successful allocations, the three first violations, pinned card records and run hashes.
