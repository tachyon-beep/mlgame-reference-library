# Return a Rerun Plan only when it has room

John endorsed the full-capacity decision on 1 December 2026 (Sydney). When a hand-played Rerun resolves while its owner has three other prepared Plans, including unbound Plans, finish its effect and discard it. Invocation, payment and events stand. PP-05 counts prepared Plans and excludes the resolving Plan. PK-07 directs the first successful resolution to return the card. The proposed sentence states the destination when both rules apply. This is an owner decision with a proposed textual implementation. An upstream edition and downstream release approvals are still outstanding. [Exact edit](edits.json) · [Consumer evidence](../consumer-review.md)

| Sequence | Observable result |
| --- | --- |
| From hand with zero, one or two other prepared Plans | Pay the legal hand price. After first resolution the Plan is face up, sideways, identity known, at its location. |
| From hand with three others, including unbound ones | Resolve the bought effect, then put that card in its owner's discard. The other three keep their identities, markers and locations. Preparing a fourth normally remains illegal. |
| Invoke one of three prepared Plans | Only the other two count while this one resolves. It returns to its location, known and sideways, with the same marker and prepayment. |
| First invocation is cancelled | The effect never resolves. Discard normally. The payment, event and spent response stand. |
| Invoke the sideways Plan again | Its prepayment applies. Discard after the second resolution. Reclaim is unavailable while it is sideways. |
| Its location departs while the sideways Plan is there | Discard the Plan on departure. Other prepared Plans follow their own recovery rule. |

Alice's shared referee covers cancellation, return, paid/free reuse, non-reclaim, its original marker, departure, public identity and three unbound others with a synthetic card. Its printed and saved stocks contain no Rerun card. The TOWS W10 fixture in the Alice test suite checks W10 timing under Alice's referee. The separate program here runs an actual hand-played W10 on the upstream TOWS referee. Its output concerns only the return zone. On the reviewed code it deliberately exits 1 because the first two destination checks fail. [Alice checks](../../../tests/test_docket_plans.py) · [TOWS probe](tows-probe.mjs)

Run the upstream table's own `node tools/build-data.mjs` from its web-table directory. Then run the following command from this review checkout, supplying that built directory.

```sh
node upstream/docket-0001/rerun/tows-probe.mjs /path/to/games/tows-card/web-table
```
