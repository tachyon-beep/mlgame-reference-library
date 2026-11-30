# Describe early endings and optional responses consistently

**Status.** Proposed against Docket 0001.20261128T1215Z. See the [upstream review instructions](../README.md).

**Conflict.** CH-01 requires exactly one allocation per attempt. PC-01 says each attempt has one intervention, Reply, allocation and check. CH-02 makes both response choices optional. A surviving Prevent ends the attempt before allocation and a surviving Negate ends it before the check. GD-02 repeats the unconditional count in the fixed-engine table. An implementation copying a summary could charge effort, create an event or demand a player action that the detailed procedure excludes.

**Proposed wording**

| Rule | Edit |
| --- | --- |
| CH-01, p. 15 | Replace the allocation sentence with “Each attempt that reaches step 5 has one allocation of sources, frozen at that step.” |
| PC-01, p. 17 | Replace the intervention-through-check sentence with “Each attempt allows at most one intervention and at most one Reply. Allocate once if the attempt reaches step 5 and check once if it reaches step 7 (CH-02).” Retain both existing no-stack sentences around it. |
| GD-02, operation row, p. 23 | Replace “one intervention and one Reply per attempt” with “at most one intervention and at most one Reply per attempt”. The three responses per operation still limit the Setter. |

| Fixture | Expected public sequence |
| --- | --- |
| Both players pass in their response windows | Zero intervention and Reply invocations, one allocation, one check. On a fresh legal challenge with no mandatory side effect, only the normal attempt costs apply. |
| Setter passes, Solver invokes a matching contribution Reply | Reply still resolves. It reserves the external slot. Allocation and check each occur once. |
| A surviving Prevent at step 4 | Keep the tick, payment and use of the intervention. Release the leader’s reserved effort. Zero allocations, allocation-key events and checks. Run close-of-attempt cleanup. |
| A surviving Negate at step 5 | Allocate and pay once. Keep payment events. Zero allocation-key events at step 6 and zero checks. Run cleanup. This can use a synthetic producer in a setting that stocks none. |
| A legal cancellation stops an intervention that would Prevent | Keep both invocations and earlier payment and use events. The external slot remains free. Reach a single allocation and check unless another explicit effect ends the attempt. |
