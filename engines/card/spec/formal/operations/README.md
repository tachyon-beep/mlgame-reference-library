# Fully Operational fixes the repeat count

The Corp starts at a prepared action decision with Fully Operational in HQ, three clicks, five credits, and six cards in R&D. The checker spends one click and one credit, stages the operation faceup, drains the cost barrier, and opens its printed play ability. The Corp then chooses independently in every payout pass between gaining two credits and drawing two cards. With no qualifying remotes, the first payout still occurs. The operation moves faceup to Archives and returns to its action caller after the last payout. [Fully Operational](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/fully_operational.json) · [Comprehensive Rules v26.03, §§8.6 and 9.12.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The repeat count comes from the actual installed layout at the repeat directive. A server qualifies only if it is a remote with an installed root card and protecting ice. A root-only remote, an ice-only remote and a central with both provide exclusion cases. On the first draw, active Political Dealings can reveal the actual drawn Project Atlas and install it facedown in the ice-only remote. The install returns inside the draw reaction before the remaining cards leave set-aside for HQ. If this happens in the first payout, the capture includes the newly qualified remote. If the Corp gains credits first and installs Atlas during a repeat, the later board change leaves the captured repetition count fixed. [Political Dealings](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/political_dealings.json) · [Project Atlas](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/project_atlas.json) · [Comprehensive Rules v26.03, §§8.4 and 8.5](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The checker binds the count receipt to the physical operation’s play-area incarnation, pinned definition, repeat directive, and the completion snapshot. It uses the recovered fixed-count continuation for pass scheduling and checks that each completed payout has its own checkpoint before another choice or play cleanup. The adapter captures at directive completion before the following pass checkpoint. The rule requires capture before the first repeat and leaves the relative placement of capture and this checkpoint open. The discriminator changes the layout inside a draw reaction, away from that boundary. [Occurrence proof](../occurrences/OccurrenceProof.tla)

| Path | Checked outcome |
| --- | --- |
| No qualifying remotes, either first choice | One payout and zero repeats |
| First payout fills an ice-only remote | The captured number includes that remote |
| With two qualifying remotes, draw then gain then draw | Three payouts, each with its own choice and checkpoint |
| First payout gains credits, second payout fills another remote | One fixed repeat and no third payout |
| Repeat-count mutation on that same path | A forbidden third payout violates RepeatIntegrity |

## Bounds and reproduction

The two prepared positions supply admission, installed board history, and the current action entry. The draw store executes six ordered deck cards at most, with a maximum of three payouts and one Political Dealings install. This fixture exercises decline or install in the named ice-only remote. Other legal destinations, unrelated reactions, and the wider occurrence interpreter are outside its scope. The checkpoint cursor visits all twelve stages after each payout. The model supplies empty other reaction work and uses the recovered draw, install, play, count-capture and continuation relations at their respective boundaries.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| FullyOperationalMC | 0 | 390 | 377 | 0 | 73 |
| RecountAfterPass | 12 | 291 | 285 | 6 | 45 |

Copy the modules listed in the [receipt](receipt.json) into a clean directory and use the receipt command with the desired configuration. The receipt records six witnesses, the mutant’s third payout, the exact printed source records and the TLC input and output hashes.
