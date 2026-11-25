# F-025 Political Graffiti during Exchange of Information

[Model](GraffitiSwapMC.tla) · [Keep conversion](GraffitiSwap-KeepConversion.cfg) · [Expire conversion](GraffitiSwap-ExpireConversion.cfg) · [Receipt](graffiti-swap-receipt.json)

The fixture begins after Political Graffiti resolved on a printed two-point agenda in the Corp's score area. The Runner is tagged and has an unmodified one-point agenda. A second child on the Corp agenda is an ordinary agenda counter. The Runner owns Political Graffiti, the Corp controls its host and the hosted condition, and the condition reduces the Corp agenda's value to one point. The ordinary counter supplies a separate test that the family transfer preserves hosting. [F-025 source analysis](../chapter-one-audit/control.md) · [Political Graffiti](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/political_graffiti.json) · [Exchange of Information](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/exchange_of_information.json)

Both interpretations use the same recovered Section 1 relocation twice within one transition. Each agenda reaches the other's original slot as a fresh object. The ordinary counter moves to the Runner's score area with its host, retains its kind, and comes under Runner control. The shared relocation projection also moves the Political Graffiti row to its fresh host. That projection is bookkeeping inside the swap, and final score assertions run on the resolved board.

| Assumed conversion lifetime | Physical Political Graffiti after resolution | Incoming agenda | Scores after swap, Corp / Runner |
|---|---|---:|---:|
| The score-area exception preserves the conversion | Fresh, active condition counter hosted on the incoming agenda in the Runner's score area. The Runner owns and controls it. | 1 | 1 / 1 |
| Zone change ends the conversion | Fresh, unhosted Event in the Runner's heap. The Runner owns and controls it. | 2 | 1 / 2 |

The expiration branch uses the recovered Section 10 exit plan, restores the printed Event form, and uses the recovered Section 1 trash movement. The preservation branch assumes the score-area exception applies to conversion lifetime. Both branches are conditional pending a ruling on §§8.8.4c and 10.1.4. The model starts from the specified board and applies the resolved swap with a fixture-local projection of Political Graffiti's effect. Event play, the run and breach replacement, card selection, and a general static-ability evaluator are outside its bound.

## Replay

TLC v1.8.0 build `bc1b506` found two distinct states at depth two in each configuration, with an empty queue and all safety and eventual completion checks passing. The [receipt](graffiti-swap-receipt.json) identifies the original recovered modules, the one parser-only adjustment, the two card records, the checked configurations, and the compressed logs.

Stage the recovered modules and fixture identified in the receipt in a fresh directory. Name the pinned tool `tla2tools.jar`. In the staged `Section1.tla`, apply the receipt's parser compatibility edit. It groups the generalized UNION in `Descendants` before applying set difference. Run both checks in that directory.

```sh
for mode in KeepConversion ExpireConversion; do
  java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump "graffiti-$mode" \
    -config "GraffitiSwap-$mode.cfg" GraffitiSwapMC
done
```
