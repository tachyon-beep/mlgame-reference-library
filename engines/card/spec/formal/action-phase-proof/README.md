# Ending an action phase while work is pending

Suppose a terminal operation ends the defender's action phase while its parent operation is still resolving. Two clicks remain. What happens to the parent, to the player holding priority, and to an ability pending in a different window?

The [seven theorems](ForceEndProof.tla) apply the recovered Section5 transitions to any frame with the specified fields and a window owner for each pending instance. They cover either seat and arbitrary sets of open windows and resolving actions and abilities.

| Rule | What follows from a permitted transition |
|---|---|
| §5.4.3a | The current step changes to the phase-end checkpoint. The ordinary step list is empty. No remaining click count can enable another action decision. |
| §5.4.3b | All previously open windows close and priority clears. A previously pending instance survives this update exactly when its associated window was outside the set being closed. |
| §5.4.3c | Both completion sets gain every previously resolving member and retain every previous completion. Both resolving sets become empty. |
| §5.4.3d | The action-phase-end event belongs to this turn and player. The turn stays in its action phase through the checkpoint and ending reactions. Even a ready decision step with clicks available cannot authorize an action during those reactions. |
| §5.4.3e | The drain transition cannot run in the just-forced frame. After the actual-checkpoint and reactions-drained premises hold in order, the owner reaches discard with the same completion sets. |
| §5.4.4 | The recovered outside-phase relation leaves the whole frame unchanged and emits no event. |

The proof runner checks the SHA-256 of recovered Section5.tla and the exact projected definitions at lines 55–56 and 150–178. Turn-frame validity is an opaque predicate in this proof. The caller establishes validity, printed authorization, correct window ownership and completion of the actual checkpoint and its reactions. These are conditional safety results. Progress requires the timing engine to do the pending work. The [two IPO play orders](../subcontract-terminal/README.md) exercise a printed cause and show where an incorrect continuation becomes observable. [Reproduction](../LOCAL-PROOFS.md)
