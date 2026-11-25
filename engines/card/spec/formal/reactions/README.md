# Connected checkpoint reactions

[Model](ConnectedReactionsMC.tla) · [TLC configuration](ConnectedReactionsMC.cfg) · [Completed traces](ReactionCoverageMC.tla) · [Shared contracts](../SHARED-CONTRACTS.md)

The ordinary deal runs through equipment admission, setup, mandatory draw and the first defender action window. The defender pays one click for the basic gain-credit action. Its actual completion raises the defender pool from five to six and supplies occurrence 1 for checkpoint 1. The checkpoint reads the current identities and the operation in the defender deck on that same board.

| Checkpoint | Qualifying synthetic text | Live effect |
|---|---|---|
| Outer action completion | Active-seat defender identity, mandatory, definition 11 | Gain one defender credit and supply the nested occurrence |
| Outer action completion | Other-seat attacker identity, optional, definition 12 | Gain two attacker credits on execution |
| Outer action completion | Defender operation 20 in R&D, definition 13 | Its normalized trigger matches occurrence 1, and the inactive source makes it ineligible |
| Nested instruction completion | Defender identity, optional, definition 21 | Gain three defender credits on execution |
| Nested instruction completion | Attacker identity, mandatory, definition 22 | Gain four attacker credits |

Section 10 opens each checkpoint at its instruction or priority receipt, captures the Section 9 ledger's recognized instances, and publishes one window per nonempty recognition. At both windows the defender starts as the active seat. The scheduler checks each reception through its own drained checkpoint. A player can select only their own pending instance. An outstanding mandatory instance blocks that player's pass. Passing removes their unresolved optional instances and records them as lost. An optional use record is written only by actual execution.

The mandatory outer effect gains its credit and creates occurrence 2 on the resulting board. Checkpoint 3 publishes both nested instances. While they resolve, the outer window remains suspended on instance 111 with instance 112 still pending. On child return the entire saved outer frame matches, including its busy option, current reception and remaining candidates. The original instruction checkpoint drains before the parent ability returns. The restored defender reception then precedes the attacker's outer option. Once the outer checkpoint returns, the existing action loop opens the next defender-first paid window.

The replay control tries the actual old occurrence at the upcoming nested checkpoint with fresh allocation and caller fields. The recovered recognition relation rejects its already processed event ID. Giving the old event a fresh ID satisfies that relation's local requirements. The connected producer check rejects the reminted payload because this caller emitted occurrence 2 from the credit instruction. The ledger keeps completed or lost instances and their historical recognition records.

**Bound.** The five definitions and normalized lexical receipts are synthetic test text attached to the ordinary fixture sources. Their only executable effects are fixed credit gains on the stated events. Trigger stipulations have no additional predicates in this fixture. The identity and operation positions, action click debit, card inventory, credit updates, checkpoint and window IDs, actual instruction callers and nested continuation are derived from the connected state. Recovered constructors supply the standard typed forms. Applicable cleanup is empty except for condition recognition and the checked victory projection. Empty interrupt and cleanup operations are summarized. General card-text normalization, changes to activation while an instruction resolves, persistent or delayed sources, simultaneous modifications of shared objects, and unbounded nesting remain separate obligations. Progress assumes weak fairness. [Pinned rules §§5.2, 9.2, 9.6, 9.11 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Reproduction and results

From the repository root, the following command stages every parsed module and both configurations from the [input manifest](inputs.sha256), verifies their digests and the tool digest, runs TLC twice and compares the four completed orders. The two arguments are the recovered source directory and the TLC v1.8.0 JAR.

~~~sh
python3 spec/formal/reactions/check_reactions.py /path/to/recovered/spec /path/to/tla2tools.jar
~~~

Use the recovered dependencies, OpenJDK and TLC v1.8.0 build `bc1b506` identified in the [remote receipt](../remote/README.md). Add the two recovered modules below and the two model/configuration pairs from this directory. The larger Java thread stack accommodates evaluation of the recovered constructor module.

~~~sh
set -eu
for module in ConnectedReactionsMC ReactionCoverageMC
do
  java -XX:+UseParallelGC -Xmx1g -Xss16m -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config "$module.cfg" "$module" > "$module.log"
done
grep '^"REACTIONS ' ReactionCoverageMC.log | sort -u
~~~

Both runs checked one initial state, generated 1,088 states and finished with 369 distinct states at depth 243 and an empty queue. All safety and eventual-return checks passed. The trace markers list actual instruction effects in execution order.

| Nested defender option | Outer attacker option | Effect order | Final defender and attacker pools |
|---|---|---|---|
| Pass | Pass | 11, 22 | 7, 9 |
| Pass | Execute | 11, 22, 12 | 7, 11 |
| Execute | Pass | 11, 21, 22 | 10, 9 |
| Execute | Execute | 11, 21, 22, 12 | 10, 11 |

**Distinguishing controls.** Apply one change at a time in separate scratch copies, using `ConnectedReactionsMC.cfg`.

- At checkpoint 3 in `RecognizeLiveCheckpoint`, pass a singleton containing `reactions.events[1]` with ID 99 to `CheckpointInput`, and bypass the `AuthorizedOccurrences` equality for that checkpoint. `RecognitionIntegrity` fails at state 66 because recognition processed an event with no live producer.
- Replace the `PassConditionalPriority96` call in `PassReaction` with `TRUE`, leaving the computed outcomes there unchanged. `RecognitionIntegrity` fails at state 62 because the defender can pass with a mandatory instance pending.
- When popping the nested reaction in `PopReturnedReaction`, additionally replace the surviving frame's `pending` set with `{}`. `RecognitionIntegrity` fails at state 143 because the surviving ledger still owns the pending outer optional instance. Each control returns TLC exit 12.

| Source | SHA-256 |
|---|---|
| Recovered Section9MC.tla | `4da5396af285ce76620056a1f0593b7de1ba2211390d30c7fef666759783f92b` |
| Recovered Section9Cards.tla | `3bafa945090cac779d798f7da8f65d92bf15a5961180a2fa4513b4880e9ca0d4` |
| ConnectedReactionsMC.tla | `58d3e53b04fc13bacfb3adaee5d5e76b18143df5bea0aa319e5e991b45e1db49` |
| ConnectedReactionsMC.cfg | `08ecbc3bb0e10fe0b628ba9a2c099fc8ab8aa053e5e3a567451d68463d55b8a2` |
| ReactionCoverageMC.tla | `7378fdd8303ee162cc42eb3f6009a15ba55ebb8efabbd803f79e66800ba0fb7e` |
| ReactionCoverageMC.cfg | `ed95c5bf06c2a61fde7dfade35be552eddc9b1950a537a806c4e5829505d6498` |
