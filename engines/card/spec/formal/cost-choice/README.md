# Cayambe Grid’s calculated nested payment

Cayambe Grid’s turn-beginning effect places one advancement counter on ice protecting its server. The fixture starts with two advanced ice at that server, including one with multiple counters, and one advanced ice protecting another server. The placement either advances the third ice or adds a counter to ice that already qualifies. The Runner later approaches Cayambe Grid’s server with three, four, or six credits. The four-credit pool can pay only in the two-ice branch. An affordable payment can also be declined. [Cayambe Grid](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/cayambe_grid.json) · [Comprehensive Rules v26.03, §§1.16.2b and 6.9.4g](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

`LiveCost` checks the amount and menu against the two- or three-ice outcome at payment time. `AggregatePayment` checks that paying spends four or six physical pool credits in one native transaction, opens one cost checkpoint, recognizes one instance of GameNET, gains one Corp credit, and leaves the run in Movement. Declining spends zero credits, supplies zero GameNET instances, and executes End the Run. [GameNET](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/gamenet_where_dreams_are_real.json)

The fixture supplies the installed objects, server assignments, turn-beginning target, and intervening run history. It calls the recovered approach and end-run relations and Section 1’s native counter, spend, gain, and checkpoint operators. The cost checkpoint is opened with the actual debit event as its source. GameNET’s printed trigger and continuation are fixture adapters, and the checkpoint executes the Section 1 projection with empty unrelated reaction work. The count and wallet remain stable between the offer and debit. The bound covers one Cayambe Grid approach and terminates at the resulting Movement or Run Ends frame. Simultaneous additional costs and the rest of the run lie outside this check.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| CayambePaymentMC | 0 | 54 | 45 | 0 | 8 |
| StaleCount | 12 | 14 | 14 | 5 | 3 |
| SplitDebit | 12 | 58 | 52 | 2 | 11 |

The baseline reached nine terminal cases and satisfied its termination property. `StaleCount` records four credits when placement made the third ice advanced. TLC rejects the amount at the choice. `SplitDebit` reduces the same four-credit pool to zero in two two-credit debits. Both debits trigger GameNET and the Corp gains two credits. TLC rejects the terminal result.

To reproduce, copy the modules named in the [receipt](receipt.json) from the recovery, plus this fixture’s TLA+ module and configurations, into a scratch directory. In the scratch `Section1.tla` only, make the parser-compatible grouping below. Run the receipt’s command once per configuration, substituting the jar path and configuration name. The receipt records original and prepared module hashes, terminal cases and full log hashes.

```diff
-    ELSE LET next == UNION {Children(t, i) : i \in frontier} \ visited
+    ELSE LET next == (UNION {Children(t, i) : i \in frontier}) \ visited
```

This grouping preserves TLC 1.7.4’s interpretation for TLC 1.8.0. [Version comparison](../hosting/DESCENDANTS-SCOPE.md)
