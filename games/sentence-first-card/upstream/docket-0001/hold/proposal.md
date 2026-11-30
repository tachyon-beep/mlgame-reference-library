# Mark a hold token only for a printed hold

**Status.** Proposed against Docket 0001.20261128T1215Z. See the [upstream review instructions](../README.md).

**Conflict.** PR-07 permits a conclusion award of zero. PR-08 permits a problem with no hold, then gives an unconditional instruction to mark one token. The literal instruction cannot be executed on a zero-award problem.

**Proposed wording, PR-08, p. 9.** Replace “put its conclusion award on it as point tokens and mark one of them as its hold token” with “put its conclusion award on it as point tokens. If the problem prints a hold mark, mark one of those tokens as its hold token.” Keep the existing positive-award condition for a problem with a hold.

| Printed conclusion award | Printed hold | Result |
| --- | --- | --- |
| 0 | None | Zero tokens, no marked token, zero hold income. |
| 2 | None | Two tokens, no marked token, no hold payment. Both can be offered when the problem concludes. |
| 2 | At II | Two tokens, one marked. With room under the income cap, the hold pays that token once at II. Later conclusion can offer the remaining token. If payment was deferred, both tokens still exist. |
| 0 | At II | Reject the definition under the existing PR-08 precondition. |

**Coverage on the reviewed TOWS table.** The first three rows have payout fixtures. The capped-payment retry is an additional payout case. The fourth row checks stock validation: in a disposable copy of the official builder input, P01 retained Ratings at III when its Airs award was changed from 2 to 0. The builder accepted the definition and the referee paid one Ratings point. This acceptance criterion remains open. All published Alice and TOWS cards meet the mark/award precondition. [Boundary observations](../consumer-checks/receipt.json) · [Consumer review](../consumer-review.md)
