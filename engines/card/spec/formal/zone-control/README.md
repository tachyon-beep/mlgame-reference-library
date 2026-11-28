# Control outside play and in credit pools

[Model](ZoneControlMC.tla) · [Configuration](ZoneControlMC.cfg) · [Replay receipt](receipt.json)

The fixture starts with a Runner-owned program in grip. The Corp places it into play through the recovered Section 1 Move command. The new object has the Runner as owner and the Corp as controller. The recovered Trash command then moves that physical card to the Runner's heap as a fresh object. The row retains the Corp as placer, and the Runner becomes its controller under §1.14.2c.

The recovered Mint command places one ordinary credit in the Corp pool with the Runner as actor, then one in the Runner pool with the Corp as actor. Each credit is unhosted and has no owner. Under §1.14.2d, each controller follows the credit's pool. Assigning opposite actors makes the two branches of the pool rule independently testable.

The fixture bounds the board to one program and two credit objects. It scripts authorized commands, and the recovered `Next` relation executes each transition. The card and credit assertions read the recovered `Owner` and `Controller` projections from that state. Effects that would authorize the scripted commands are outside this fixture.

## TLC evidence

TLC v1.8.0 build `bc1b506` checked the baseline to depth 5 with six generated states, five distinct states, an empty queue, and eventual completion under weak fairness of the scripted progress.

| Control in isolated recovered source | Violated invariant | Earliest counterexample |
|---|---|---|
| Use the stale placer for the card outside play | `OutOfPlayControl` | State 3 after trash. The Corp would still control the Runner card in the heap. |
| Use the placer for a Corp-pool credit | `CreditPoolControl` | State 4 after mint. The Runner would control the credit in the Corp pool. |
| Use the placer for a Runner-pool credit | `CreditPoolControl` | State 5 after mint. The Corp would control the credit in the Runner pool. |

Each control exited with code 12. TLC reports a precedence conflict in the pinned `Section1.tla` expression that combines generalized UNION and set difference. The replay explicitly groups UNION before the difference in its staged copy for all four runs. This follows the existing [descendant source projection](../hosting/DESCENDANTS-SCOPE.md). The receipt records the original and executed module digests and each one-site semantic mutation.

```sh
python3 spec/formal/zone-control/replay.py /path/to/recovered/spec /path/to/tla2tools.jar /tmp/zone-control-evidence
```
