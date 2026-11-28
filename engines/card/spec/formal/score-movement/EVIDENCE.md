# Independent shared-steal replay

The forward and backward TLC checks passed from the same admitted deal. Forward checks every joined step against the historical relation over the game variables. Backward drives the historical relation, records the grants it observed, and checks every resulting step against the joined relation over the extended variables. Both retain their eventual-completion checks. The forward run, backward run and original coverage configuration produced the same seven endpoints as the historical oracle, with an empty endpoint diff for each. [Composition review](../COMPOSITION-REVIEW.md) · [Endpoint oracle](../central-steal/expected-endpoints.txt)

The checked routes each end the active access with reason Moved and an event matching its former incarnation and fresh faceup score object. The independent route assertion checks the source is Play for the first three moves and the actual Corp hand or deck for the fourth. On the paid Bellona route the existing cost-order and outcome invariants verify the unchanged six points during the five-credit payment, a single fourth transfer and nine points at the terminal score checkpoint. The R&D route removes only the actual top card and preserves the suffix order. The decline and non-agenda branches return normally at six points. The existing remote and Eli regressions cover retirement of an empty remote and preservation of one protected by ice. [Joined implementation](JoinedStealMC.tla) · [Original final-board invariants](../central-steal/CentralStealMC.tla) · [Protected Eli](../protected/EliRunMC.tla)

| Check | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joined forward | 0 | 1,181 | 1,168 | 0 | 572 |
| Historical backward | 0 | 1,181 | 1,168 | 0 | 572 |
| Original central steal | 0 | 1,181 | 1,168 | 0 | 572 |
| Original central coverage | 0 | 1,181 | 1,168 | 0 | 572 |
| Original remote-only | 0 | 570 | 566 | 0 | 566 |
| Original protected Eli | 0 | 1,200 | 1,164 | 0 | 268 |
| Joined with independent route and guard assertions | 0 | 1,181 | 1,168 | 0 | 572 |
| Joined with the first retired incarnation relabeled | 0 | 1,181 | 1,168 | 0 | 572 |

## Scratch controls

| Controlled defect | First failed assertion | State | Generated | Distinct | Queued |
| --- | --- | ---: | ---: | ---: | ---: |
| Accept the first remote decision for the live fourth access | AuditStale | 563 | 1,143 | 1,137 | 5 |
| Accept the exact paid Bellona decision after its access has closed | AuditConsumed | 566 | 1,159 | 1,153 | 6 |
| Ignore retired steal IDs when admitting the fourth score successor | AuditRetired | 563 | 1,143 | 1,137 | 5 |
| Publish the R&D score object while retaining physical card 10 at the deck head | AuditRetained | 564 | 1,150 | 1,144 | 6 |

Each scratch control returned TLC exit 12. The retired-ID control relabels the first installed incarnation from 101 to 1101, since the printed-card domain independently reserves 101. The relabeled baseline passes and its audit checks that 1101 is absent from the live table and the printed domain. The last control deliberately bypasses the two ordinary movement guards for this route so the faulty board is reachable. Its independent audit checks both the exact deck suffix and the physical-card count after the faceup score row appears. The stale and consumed controls test admission of the old decision at the guard boundary. They stop on that failed assertion before applying a second move.

## Reproduce

Run with Python 3.9 or later and Java on PATH. The runner verifies the recovered source and TLC JAR against the pinned hashes, stages the current local modules, and performs all checks in separate scratch directories. The historical endpoint-report addition and all controls modify scratch files only.

~~~sh
python3 spec/formal/score-movement/check_shared_steal.py \
  /path/to/recovered/spec /path/to/tla2tools.jar --output /tmp/shared-steal-check
~~~

The successful replay used TLC 1.8.0 build bc1b506, one TLC worker per run, a 1 GiB heap and an 8 MiB thread stack. The output directory contains replay.json, the staged sources, logs, observed endpoints, and the hash of every input and log. Running without an output argument creates a fresh temporary directory and prints its path.

| Checked input | SHA-256 |
| --- | --- |
| JoinedStealMC.tla | f174e6217bba20793af7e9e20169fd19db6261411a923245f53879fa6002b4c4 |
| JoinedStealMC.cfg | 24f1055cc04e25be97341276e1de4af00c4fa04c38f5f4c0ba1df31a39714e82 |
| Reference.cfg before scratch instrumentation | 73748a19e6c5993fdf97faa82245147fd5f72dd1a68c7107b09ad5e6d36e27d5 |
| expected-endpoints.txt | 9f7c9d57f6053efe408846502b1994f3f0d290ece1264c7d0029629bd3319094 |

This is a finite comparison on the existing deal. The freshness domain covers the current object view, admitted labels, and earlier steal events on those paths. Histories of IDs retired by other operations, general cost transactions, other agenda permissions, and competing checkpoint work need additional coverage.
