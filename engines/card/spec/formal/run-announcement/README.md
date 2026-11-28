# Paying to announce a server

The attacker starts their action with one or two clicks. The defender has one bad publicity and an installed Ruhr Valley in a remote. The three central servers cost nothing extra. The printed surcharge adds one click when the attacker chooses the remote while its upgrade is active. [Printed card](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ruhr_valley.json) · [Rules §§5.2.7f, 6.3.2b–4 and 6.9.1a–c](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Starting clicks | Rezzed Ruhr Valley | Unrezzed Ruhr Valley |
|---|---|---|
| One | Basic Run spends the click. Only the three centrals can be announced. | All four servers can be announced. |
| Two | At announcement the remote spends the remaining click. Choosing a central preserves it. | Choosing any server preserves the remaining click. |

Every affordable announcement precedes the addition of one bad-publicity credit and the formal beginning of that run. At the endpoint, the original action is still suspended and the run identifies it as caller. The source-specific cost calculation reads the server and the upgrade's activity. The recovered click transition performs both debits. The model supplies an ordinary action window, a persistent target server, no pending reactions, and the defender's effective bad publicity. The fund is a quantity. This case covers announcement and formal beginning; subsequent play and cancellation effects have separate obligations.

TLC explored 72 distinct states at depth seven. The baseline state dump contains all 15 affordable combinations of starting clicks, upgrade state and attacked server. Ignoring the surcharge fails the menu check before announcement. Checking affordability but leaving the click in the wallet fails at announcement. [Model](RunAnnouncementMC.tla) · [Inputs and outputs](receipt.json)

For a replay, stage the recovered sources listed in the receipt with the local module and configurations. Apply the parser grouping from [the recovery patch](../nested-branches/recovered-section1-sany.patch) to the staged Section1 module. Use the TLC invocation in the receipt with each configuration.

## Conformance in both directions

A second [rules-side relation](AnnouncementConformanceMC.tla) independently lists the allowed next observations at each step for the four prepared starting boards. An observation records the starting budget and whether the upgrade is active, the destination, the click balance and expenditure, whether a payment checkpoint is due, the bad-publicity fund, and whether the run has formally begun. TLC checks two properties at every reachable position. Every listed successor has an enabled implementation move, and every non-stuttering implementation move has a listed successor. Removing Archives fails the first property. Allowing an unpaid remote announcement fails the second. The endpoint of this comparison is formal run beginning. It covers the stated observations and quiet checkpoints; it does not establish whole-game refinement or validate what either player can see about an unknown card. [Conformance receipts](conformance.json)
