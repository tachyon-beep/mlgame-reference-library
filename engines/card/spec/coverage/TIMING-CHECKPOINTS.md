# Priority windows and checkpoints

Text review of §§9.2 and 10.3 of [v26.03](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf). The [neutral checkpoint procedure](../rules/CHECKPOINTS.md) gives the order of play. Each row gives an implementation or observation consequence to check against a future formal model. Cross-referenced procedures retain their own review status.

| Clause | Review finding |
|---|---|
| 9.2.1 | Turn ownership fixes the active seat even when its opponent is making the current choice. |
| 9.2.2 | Record which prescribed procedures are timing structures; their endpoints govern expiry and reactions. |
| 9.2.2a | Track each turn and its constituent turn phases. |
| 9.2.2b | Track the run and each of its six phases separately. |
| 9.2.2c | A breach has its own lifetime even when an ability initiates it. |
| 9.2.2d | Each individual access has a lifetime inside or outside a breach. |
| 9.2.2e | An ordered procedure such as installation or a trace gains no timing-structure lifetime merely by having steps. |
| 9.2.3 | At most one seat owns priority. Both seats may be waiting. |
| 9.2.4 | Opening a window admits that window’s choices; closing it advances the suspended procedure. |
| 9.2.4a | Only the holder chooses a relevant ability they control. Specific window rules can add choices. |
| 9.2.4b | Passing is available outside action windows subject to the window’s own conditions; dispatch its specific pass rule. |
| 9.2.4c | After resolving a choice, normally return priority to its previous holder. |
| 9.2.4d | Resolve the innermost window first; preserve its parent’s continuation. |
| 9.2.4e | Before offering a choice to a seat receiving priority, run a checkpoint. |
| 9.2.5 | Dispatch among five window types. Legal actions and pass behaviour depend on the type. |
| 9.2.6 | Offer an action window in the active seat’s action phase when it has an unspent click. |
| 9.2.6a | Only the active seat receives this opportunity. |
| 9.2.6b | Require an action; passing cannot consume this opportunity. |
| 9.2.6c | After one action close the window, even if clicks remain. |
| 9.2.6d | Open at Corp step 5.6.2b or Runner step 5.7.1f; additional clicks can produce a later window. |
| 9.2.7 | A paid window’s permissions depend on its timing point. |
| 9.2.7a | Active seat starts. After a pass, transfer priority; an incoming seat passing without intervening use closes the window. |
| 9.2.7b | Permit the holder’s active ordinary paid abilities; actions, interrupts and mid-access options have their own windows. |
| 9.2.7c | The rez permission extends to Corp assets and upgrades at designated windows. |
| 9.2.7d | The scoring permission lets the Corp score an eligible agenda at designated windows. |
| 9.2.7e | At approach step 6.9.2b the Corp can also rez the particular approached ice. |
| 9.2.7f | Allow successive legal uses in the holder’s chosen order while costs can be paid. Finish each before another; the holder may pass immediately. |
| 9.2.7g | Look up permissions in 5.6, 5.7 and 6.9; chapter 11 provides shorthand. |
| 9.2.8 | Pending active conditional abilities yield a reaction window. |
| 9.2.8a | Freeze the window’s batch. Put newly pending instances in a nested window. |
| 9.2.8b | Active seat acts first, then inactive. The inactive seat’s pass closes this window. |
| 9.2.8c | Offer only the holder’s pending instances belonging to this reaction window. |
| 9.2.8d | The holder chooses resolution order, including optional before mandatory; finish one at a time. |
| 9.2.8e | Outstanding mandatory instances prevent passing. On passing, abandon that seat’s remaining optional instances. |
| 9.2.8f | If the structure whose beginning opened this reaction ends during it, close the window and discard even its unresolved mandatory instances. |
| 9.2.9 | Open an interrupt window before an instruction when an available ability could change its imminent effect. |
| 9.2.9a | Bind the window to one instruction and a fixed batch of conditional interrupts. |
| 9.2.9b | Derive expected effects, apply applicable replacements, then mark qualifying conditionals pending before priority. |
| 9.2.9c | Active seat starts. Use alternating passes with closure on an incoming seat’s pass without intervening use. |
| 9.2.9d | Require an interrupt controlled by the holder and relevant to the imminent effect. |
| 9.2.9e | The holder orders eligible interrupts freely across mandatory, optional, paid and conditional choices; resolve each fully. |
| 9.2.9f | Relevant mandatory instances bar passing. Optional instances can survive a pass until priority returns; closing clears outstanding pending instances. |
| 9.2.10 | During access, open one window for the access-specific choice. |
| 9.2.10a | Only the Runner receives priority here. |
| 9.2.10b | Offer pass, an eligible card ability, or the basic trash option when legal. |
| 9.2.10c | Close after one use or pass. No second option on the same access. |
| 9.2.10d | Place this window at 7.2.2, before the steal step. |
| 10.3.1 | Perform the following maintenance steps automatically in letter order; player choices within a step still matter. |
| 10.3.1a | Inspect changes since the start of the preceding checkpoint. Create pending instances for active conditionals whose conditions were met. |
| 10.3.1b | Remove effects whose durations have elapsed. Trigger recognition has already happened in this pass. |
| 10.3.1c | Compare both current agenda totals with seven. One qualifying seat wins, two draw. This can stop play before cleanup below. |
| 10.3.1d | For each duplicate active unique name, keep the most recently activated. For excess installed consoles per controller, keep the one that became active most recently (§10.3.1d). |
| 10.3.1e | Choose a trash set that restores legality and for which retaining any single member would leave an illegal result. The recovered all-proper-subsets test can give a different menu on a nonmonotone legality table. [Comparison](../formal/checkpoint/README.md) If several qualify and one seat controls all objects in those sets, that seat chooses. If both seats control objects in the sets, the active seat chooses. Minimum cardinality would incorrectly exclude legal repairs. |
| 10.3.1f | Trash dependants hosted on an agenda that departed a score area for a non-score zone. |
| 10.3.1g | Trash dependants of an uninstalled host, exempting temporarily set-aside objects under 9.5.5. Repeat this step until it trashes nothing. |
| 10.3.1h | Remove a vacant remote only after checking for installation in progress to its root or protective line. |
| 10.3.1i | Remove vacant ice positions except the Runner’s current position or positions protected by the server-level ice-install-in-progress exception. |
| 10.3.1j | During a breach ask the Runner independently about each new root arrival since the previous checkpoint. Record eligibility for this breach. |
| 10.3.1k | Restore printed characteristics to cards in discard converted into agendas or counters. |
| 10.3.1l | Return counters in discard to the bank after converted cards have reverted. |
| 10.3.2 | A checkpoint that marked instances pending opens a reaction window immediately after completion, even inside another window. Resume the interrupted continuation after closure. |
| 10.3.3 | Checkpoint before a player receives priority to act. |
| 10.3.4 | Checkpoint immediately after a cost payment before continuing the parent effect or procedure. |
| 10.3.5 | Checkpoint after finishing an instruction and before the following instruction becomes imminent. |
| 10.3.6 | For the final step, the ensuing checkpoint and its reactions are outside the finished timing structure. |

## Distinguishing traces

1. **Pass with an optional instance outstanding.** In a reaction window the active seat passes and loses its pending optional instance. In an interrupt window an optional instance can remain pending after a pass. If the opponent acts and passes back, the original seat may use it if still relevant. The same pass action therefore has different observable consequences (§§9.2.8e, 9.2.9f).
2. **Two legal repairs of different sizes.** Suppose three programs consume 2, 1 and 1 memory and the Runner is over capacity by 2. Either remove the 2-unit program or both 1-unit programs. Each choice repairs the violation and removing any member from that choice would fail. A referee that offers only one deletion changes the game (§10.3.1e).
3. **A pending reaction and a winning score.** A score change makes an ability pending at step a and puts one seat at seven at step c. With no overriding card effect, the game ends at c. The reaction window normally created after checkpoint completion never offers a choice (§§1.7.1, 10.3.1a,c, 10.3.2).
4. **The final step of a run.** A reaction to the run ending resolves outside the run. An interrupt restricted to events during the run cannot modify tags from that reaction. The example at §10.3.6 supplies a concrete card pairing.
5. **Publisher-confirmed timing distinction.** Null Signal distinguishes a static blanking effect ending immediately when its source becomes inactive from a lingering effect expiring at checkpoint step b. Only the first restores a trashed-card trigger in time for step a. [Malia ruling](https://nullsignal.games/blog/card-text-updates-v1-2-released/)

These are textual witnesses. No machine verification or proof of all card interactions is claimed.
