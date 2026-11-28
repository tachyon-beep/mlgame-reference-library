# Visibility of a facedown remote root

[Expected observations](EXPECTATIONS.md) · [TLA+ model](VisibilityMC.tla) · [TLC configuration](VisibilityMC.cfg) · [Run receipt](receipt.json)

Both worlds pass the recovered deck and equipment admission predicates on their own card data. The ordinary agenda world uses the existing worked deal. The asset world changes physical card 1 into a synthetic asset and replaces operation 11 with a synthetic two-point agenda, retaining ten two-point agendas and both ordered 45-card decks. Both start with the same identities, ordered physical slots and public resources. The existing remote trajectory supplies the shared setup, first turn and run schedule. The asset companion checks the install target, fresh staging, destination, absence of an inherent install cost, final placement, breach selection and access-begin predicates against its own projected object table.

The model checks the full record of its defined attacker-facing observation at every state before access. This record includes the seats and timing cursor, action and run IDs, resources, hand and deck counts, the attacker’s hand and heap, public server IDs and run targets, public window IDs and pass order, and the visible fields of the root card. The install destination check finds exactly one pair in each world, the root of the new fixture remote. The facedown placement and breach use the same opaque handle `<<"Root","Remote1",1>>`. The underlying physical and object references are omitted from that handle. The defender’s legal install destinations and private rez options are computed separately from the attacker-facing record.

| Run window | Agenda | Asset costing 1 | Asset costing 99 |
|---|---|---|---|
| §6.9.1e, paid and non-ice rez | Pass | Rez offered privately, then pass | Rez unaffordable, then pass |
| §6.9.4b, paid only | Pass | Pass | Pass |
| §6.9.4e, paid and non-ice rez | Pass | Rez offered privately, then pass | Rez unaffordable, then pass |

All three windows use the recovered priority predicates to check a Runner reception/pass followed by a Corp reception/pass. A private rez menu uses the current site, current priority, card type and live defender pool to evaluate the recovered option predicate. The asset remains facedown because the defender passes. The same bound access lets the attacker inspect the correct face in each world. The card stays facedown and the choice handle and prior window history are preserved.

**Bounds.** These are paired observations on a synchronized single trajectory, with two synthetic rez-cost profiles. The asset companion uses projected objects and the agenda trajectory’s dealer, instructions, action balances, window schedule and IDs. Thus equality of those shared fields is conditional on the shared schedule. The paid windows are local operator checks at the three run sites, with supplied empty checkpoint and ability inputs. This runs no rez payment or alternative decision to rez. It supplies rather than compiles the specific card costs and checks the live pool against them. It stops at the first access-begin disclosure, before mid-access menus or possible trash, steal or reaction paths diverge. Other install origins, card effects, observer channels and legal move schedules need separate checks.

## Reproduction

Use a fresh scratch directory. Copy the project and recovered modules listed under `input_sha256` in the [receipt](receipt.json), plus `VisibilityMC.cfg`. The Section modules come from the [unchanged recovery](../../coverage/RECOVERY-ASSESSMENT.md). Check the input digests and use the recorded TLC v1.8.0 JAR and command.

~~~sh
java -XX:+UseParallelGC -Xmx768m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump VisibilityMC-states \
  -config VisibilityMC.cfg VisibilityMC
~~~

The baseline completed across 214 distinct states with an empty queue and both rez-cost profiles reached access. The leak control changes only `LeakPrivateRez` to `TRUE` in a second scratch configuration. It writes the defender’s private legal rez offer into the attacker-facing record even though the defender passed. The leak control returned exit 12 at counterexample state 103. The first mismatch is the affordable asset at §6.9.1e, before choosing or beginning access. See the receipt for exits, graph counts, witness states and log hashes. TLC’s lint messages concern inherited duplicate record-label names.

[Pinned rules v26.03, §§1.21, 4.5, 6.9.1e, 6.9.4b/e, 7.1.3, 7.2.1, 8.1, 8.5 and 9.2](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
