# F-012 · When no program set can fit

[Upstream question and card sources](../../coverage/UPSTREAM-FEEDBACK.md#f-012--a-memory-reduction-can-leave-no-set-of-programs-that-restores-legality) · [Executable comparison](MemoryShortfallMC.tla)

A tagged attacker has a four-unit memory limit. Each resolved Bad Times reduces it by two for the turn. At the checkpoint, enumerate every subset of the installed programs and calculate the memory demand left after removing that subset. The fixture supplies zero through three resolved copies and every subset of Consume (zero demand) and Corroder (one). It compares the recovered Section3 arithmetic with the inclusion-minimal legalizing sets from Section10.

| Position | What the comparison establishes |
|---|---|
| Two copies resolved, both programs installed | At limit zero, removing Corroder alone suffices. Removing both is excessive. |
| Three copies resolved, Consume alone | With limit −2, either keeping or removing Consume leaves demand zero. No numeric repair exists. The recovered checkpoint classifies this state as unsupported. |
| Same shortage under a proposed floor of zero | The empty removal set becomes legal and Consume stays installed. Physically removing every program instead would put Consume in discard, while its removal would still fail the signed numeric test. |

The first disagreement is visible even before moving a card: the permissible removal menu differs. Its consequences include which cards stay installed, the reported limit and whether the checkpoint can return. TLC confirms the conditional arithmetic. A ruling is still needed to select the game continuation.

Use the unchanged recovered top-level modules from the [verified snapshot](../../coverage/RECOVERY-ASSESSMENT.md) in a scratch directory with this module and configuration. The v1.7.4 tool JAR has SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`.

~~~sh
java -XX:+UseParallelGC -XX:ActiveProcessorCount=2 -Xmx768m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config MemoryShortfallMC.cfg MemoryShortfallMC
~~~

The run passed CommonFacts and FirstDifference for all 16 input positions (32 generated, 16 distinct, depth one, empty queue). Bad Times payments and installation occur before the tested boundary. No interpretation of the disputed case is installed as an official rule.

## F-018 · Which server does the paid move exclude?

[Question and pinned cards](../../coverage/UPSTREAM-FEEDBACK.md#f-018--which-server-does-lotus-haze-exclude-when-moving-an-upgrade) · [Model](UpgradeDestinationMC.tla)

The source is in the defender’s score area. A rezzed upgrade is in the hand server’s root. No other region occupies the proposed roots. The recovered association and reference operators compute no server for the scored source and the hand server for the upgrade. The paid ability has no linked earlier server choice. With three central servers available, the test compares destinations for an actual change of root.

| Currently attacked | Use the upgrade’s origin | Use the listed source, linked choice and run cases |
|---|---|---|
| Hand server | Deck or discard server | Deck or discard server |
| Deck server | Deck or discard server | Discard server |
| Outside a run | Deck or discard server | No reference resolves; no destination offered by that operator |

The first differing observable is the move menu in the paid window. No run outcome or inferred tournament ruling is needed to exhibit the discrepancy. With the same JAR and options as the memory probe, run `-config UpgradeDestinationMC.cfg UpgradeDestinationMC`. All three contexts passed (six generated states, three distinct, depth one). The comparison assumes availability, legal payment and otherwise eligible roots. It leaves the intended referent open.

## F-003, F-006 and F-008 · Timing alternatives

[Executable comparisons](TimingAlternativesMC.tla) use two control positions per check. With the same recovered modules, JAR and flags as the memory probe, run `-config TimingAlternativesMC.cfg TimingAlternativesMC`. All three assertions passed on both inputs (four generated, two distinct, depth one). Each is a local projection at the disputed boundary. The upstream register supplies the preceding playable positions and card provenance.

| Finding and common pre-state | First difference and control |
|---|---|
| F-003, one tagged attacker, one paid selection and one completed HQ access with no trash or steal | The recovered Counter Surveillance policy exhausts the one-card cap. The ordinary §7.5.7 relation demands a breach-end event. If the substitute access procedure inherits that boundary, the qualifying Aumakua gets one counter. Suppressing it gives zero. The normal breach control always emits the event. The replacement event premise is supplied; this check establishes neither a preferred premise nor the behavior of a generic trigger dispatcher. |
| F-006, one unbroken, unresolved Ice Wall subroutine after Tracker prevents it | The recovered §6 selector still finds the subroutine. The §9 handled-entry set can exclude it while its broken and resolved flags both remain clear. In the absence of prevention both selectors offer it. Under the fresh-selection interpretation the one-use prevention has already been consumed; under the handled-entry interpretation the encounter can finish. Section9MC's SubroutinePreventionChecks98 separately checks this difference with an actual interrupt fixture. |
| F-008, the declared install has resolved and the run-ending entry is outstanding | Without the gain, only the outstanding run-ending entry is accepted. If a second install entry appears physically before it, the recovered §9 order check accepts either interleaving of the outstanding and new entries, and rejects a replay of the completed install. One interleaving offers another install before ending the run. No rule selecting the merge order is asserted. |

[Upstream examples and exact questions](../../coverage/UPSTREAM-FEEDBACK.md)

## F-025 · Conversion lifetime in a score-area swap

The [two Political Graffiti configurations](GRAFFITI-SWAP.md) share the same host transfer. One keeps the conversion active. The other restores the physical event and trashes it. Both preserve the ordinary hosted counter.
