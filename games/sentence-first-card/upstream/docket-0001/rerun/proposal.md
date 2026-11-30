# Return a Rerun Plan only when it has room

John endorsed the full-capacity decision on 1 December 2026 (Sydney). When a hand-played Rerun resolves while its owner has three other prepared Plans, including unbound Plans, finish its effect and discard it. Invocation, payment and events stand. PP-05 counts prepared Plans and excludes the resolving Plan. PK-07 directs the first successful resolution to return the card. The proposed sentence states the destination when both rules apply. This is an owner-endorsed mechanical boundary under GD-04. The frozen text gives no destination that satisfies both the return instruction and the capacity limit. Review this change independently of the four AU-03 wording corrections. [Exact edit](edits.json) · [Consumer evidence](../consumer-review.md)

## TOWS companion change for W10, Dead Carrier

Frozen AU-06 gives conflicting card text precedence for that card. Issued W10 (TOWS p. 49) explicitly returns to its program after resolving. Its new text must state the capacity condition when TOWS adopts the amended PK-07. Both copies use the same W10 stock row. Replace the Rerun sentences with the following text.

> Rerun: After this Plan first resolves, discard it if you already have three other prepared Plans, including unbound ones. Otherwise return it face up and sideways at its program as a prepared Plan. It can't be Reclaimed. Discard it when it next resolves or its program departs.

The printed price is 2. The Broadcast, Signal requirement and transmission effect precede this paragraph in the stock row. The checked patch targets the TOWS product source at `5dd1447`. From the root of the upstream reference library, run `git apply --check /path/to/tows-w10.patch` to check applicability. When adopting, apply the patch, regenerate and proof both physical copies and the digital card entry, verify the referee cases below, then update the product and Docket conformance pins together. The fixture on the existing table still discards at every tested capacity. [Companion stock patch](tows-w10.patch) · [Issued deck row](https://github.com/tachyon-beep/mlgame-reference-library/blob/5dd1447329654fdf21b4b431075672312ea6ad68/games/tows-card/playtest/decks.md#L52)

In the review build, the patch applied to the pinned deck and reversed to the original bytes. Rebuilding with the TOWS stock generator changed only the W10 rules text. World still had two copies at printed cost 2. Physical layout proof and the referee repair remain open.

## Resolution cases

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
