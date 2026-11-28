# When zero subroutines count as fully broken

Reaching the encounter paid window on ice with zero subroutines awards the attacker one full break. No object receives credit. Bypassing an encounter preserves whether that window was reached and who already fully broke the ice. A bypass does not publish another full-break event. On a nonempty ice the first full break credits an object only if the supplied source for every occurrence is the same nonzero identifier. An accepted change to the subroutine list after a full break retains the attribution and emits no second event.

The [five theorems](FullBreakProof.tla) use the recovered transition definitions, with encounter records containing the fields the transitions update. They quantify over orders and valid step results. They assume the actual reaction drain, bypass authority and sources for individual breaks. The [card-level comparison](../ENCOUNTER-COVERAGE-REVIEW.md) derives where these inputs come from for a particular sentry.
