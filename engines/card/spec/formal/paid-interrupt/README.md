# Ronin and Net Shield

This bounded comparison exercises §9.5.7e using Ronin’s printed paid ability. A rezzed Ronin has exactly four hosted advancement counters. The Corp has one click in its action window at §5.6.2b. The Runner has four cards in grip, an installed Net Shield, and one credit. This is the first time the Runner would suffer net damage on this turn. [Ronin](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ronin.json) · [Net Shield](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/net_shield.json) · [Comprehensive Rules v26.03, §§1.13.13, 5.6.2b, 9.2.6, 9.2.9, 9.5.7, 9.9.4–5, and 10.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

Both branches spend the Corp click, trash Ronin into a fresh Archives object, and return the hosted counters to the bank at the cost-paid checkpoint. Ronin’s instruction then becomes imminent with expected net damage of three. Net Shield is a pending optional conditional interrupt. Corp priority comes first in the interrupt window.

| Runner choice after the Corp passes | Interrupt closure | Net damage | Grip on action return |
| --- | --- | ---: | --- |
| Pass | Corp pass followed by Runner pass | 3 | 1 card, all four singletons reachable |
| Pay 1 credit to use Net Shield | Runner receives priority again, then Runner and Corp pass | 2 | 2 cards, all six unordered pairs reachable |

There are two returns to check. Closing interrupt window 21 clears the instruction to resolve while action window 20 still holds the original paid option. Neither player can take another action there during damage resolution. After damage and its checkpoint, completing the paid ability must match the window, site, option and transaction saved at reservation. Substituting a different action window fails even if the damage and remaining hand are correct.

The modified branch revises the imminent instruction from revision 0 to 1 while the same interrupt window remains open. All four cards remain in grip through priority, prevention, and the random selection. The Corp then trashes the selected cards simultaneously into fresh heap objects. After the instruction checkpoint, both branches complete Ronin’s original action in its original window. That window closes under §9.2.6c.

## Bounds and model interfaces

The driver exercises the recovered action and paid procedure, priority reception and passes, host-departure recording and hosted cleanup, first-would accounting, expected-amount prevention, the paid interrupt clearance, the net-damage batch and the action return. It supplies a source-specific projection of Net Shield as the only optional conditional instance, selects and returns its typed priority option, and derives affordability from the live Runner pool. Paying for Net Shield selects a physical pool credit through `BaseRunnerPoolIds106` and returns it to the bank through `BankSpendReturn4` before prevention. The driver supplies the payment authorization for this one-credit cost. The pass branch keeps the original credit. It projects the current expected-effect map and instruction reference into the §10.4 packet interface. Other reactions and replacement sources are outside the prepared board. Checkpoints use complete and drained receipts for the bounded empty reaction sets, with the hosted-counter cleanup explicitly checked at the cost checkpoint. The trace ends when the original action window closes, before later turn steps. The model enumerates the possible random selections without modeling probability or seeded RNG.

The original-amount control feeds three damage to the packet interface after prevention, with the correct revision 1 still attached. It fails on the returned board. The stale-clearance control supplies revision 0 to the real paid interrupt return after prevention. That return rejects it before any damage packet is created. The wrong-caller control substitutes window 99 for the reserved action window 20 at the paid return. The typed completion rejects it. The skipped-payment control advances to the prevention stage with the pool credit still on the board. The payment invariant detects the unspent credit before prevention.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 84 | 63 | 0 | 24 |
| OriginalAmount | 12 | 67 | 52 | 3 | 24 |
| StaleClearance | 12 | 53 | 38 | 0 | 19 |
| WrongCaller | 12 | 44 | 33 | 4 | 18 |

## Replay

Copy the recovered modules listed in the [receipt](receipt.json), the local TLA+ module and desired configuration into a clean directory. Use the pinned TLC command from the receipt. To verify all ten endpoints from the full state dump, run `python check_witnesses.py None-states.dump`. The checker also reads the archived baseline dump directly. Its result records physical grip object IDs, with the resulting grip checked against the live board by the terminal invariant.
