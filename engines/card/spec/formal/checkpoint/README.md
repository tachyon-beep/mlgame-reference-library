# Choosing what to trash at checkpoint step e

The [reference procedure](../../rules/CHECKPOINTS.md) tests whether keeping any one object in a proposed trash set would break legality. The recovered AppropriateTrashSets103 tests every proper subset. The [comparison](RepairMenuMC.tla) exercises both definitions on all 256 possible legality tables for three eligible objects, each with all eight controller assignments and either active seat. It independently constructs sets disqualified under the source wording by adding one object to each legal repair. It also checks the recovered chooser separately on each resulting menu.

For example, suppose the only legal trash results are {A} and {A,B,C}. Keeping any single object out of the latter leaves an illegal two-object result. The [one-object predicate](RepairMenu.tla) offers both repairs. The recovered predicate rejects the three-object choice because {A} alone works. If A belongs to the defender and B and C to the attacker, this distinction also changes whether the active seat gets a choice. This is a synthetic legality table. A printed-card position producing such a table has yet to be established.

The two predicates agree whenever further removals preserve legality: any legal proper subset then extends to a legal one-object reduction. An exhaustive enumeration finds seven different menus among the 128 three-object tables with an initially illegal position. The source example with fixed memory costs has the preservation property. [Pinned rules, §10.3.1e, printed p. 90](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

In the two-unit shortfall example, the two one-unit programs together are as valid a repair as removing the single two-unit program. A minimum-*cardinality* algorithm would wrongly suppress the larger choice. An impossible predicate gives no available repair. The empty set of available choices differs from the singleton choice to trash nothing. [Unresolved negative-capacity case](../rulings/README.md)

TLC 2.19 (pinned 1.7.4 JAR) checked the [configuration](RepairMenuMC.cfg) on 24 November 2026, with 8,192 generated states, 4,096 distinct, depth one and an empty queue. With the original recovered Section modules and the three fixture files in an empty directory, run:

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -fp 0 -seed 1 -config RepairMenuMC.cfg RepairMenuMC
~~~

The legality table is supplied. This check covers the menu and the chooser for any such table on three objects, including nonmonotone tables. Computing the table from the current card abilities, performing simultaneous trashing and settling its reactions on the live board remain separate obligations.

## Chisel hosted on newly rezzed Tithonium

[Board fixture](HostedRepairMC.tla) · [Configuration](HostedRepairMC.cfg) · [Receipt](hosted-repair-receipt.json)

The rulebook’s §10.3.1e example begins with the Runner’s active Chisel hosted on facedown Tithonium, protecting HQ. Chisel’s printed destination is a piece of ice. Tithonium’s restriction on hosting cards becomes active when the ice rezzes. The test uses the pinned card records, including Tithonium’s nine-credit rez cost, and includes an unrelated Ice Wall protecting R&D.

The fixture begins at the supplied §6.9.2b approach window with ten Corp credits. The recovered rez operations debit nine, drain the supplied empty cost checkpoint, and turn the same ice object faceup. The model then derives candidate objects from the current hosting relationships and protecting positions. Both checkpoint predicates calculate the same repair menu.

| Position at step e | Eligible objects | Only repair |
|---|---|---|
| Rulebook position | Chisel | Trash Chisel. The same rezzed Tithonium and unrelated Ice Wall remain installed. |
| Independent ice-position defect | Tithonium and Chisel | Trash both. The control introduces a mismatch between Tithonium and its protecting slot at the post-rez boundary. Trashing only Chisel leaves the independent defect. Trashing only Tithonium leaves an installed Chisel without a live host. |

The recovered trash operation advances step e to f. Chisel moves to a fresh faceup heap object and loses its host reference. In the control, Tithonium moves to a fresh faceup Archives object. The invariant checks physical card conservation and the unrelated Ice Wall's survival in both branches. There is no player choice because each branch has one repair.

This is a bounded approach-to-cleanup trace. It supplies the prior installation, the approach and priority state, and empty intervening checkpoint work. The control's slot defect is synthetic. It isolates why the host can be a valid trash candidate when it independently breaks a restriction. The trace stops after step e and does not exercise an encounter, the remaining checkpoint steps, hosted virus counters, or the forfeit alternative.

Follow the module and digest list in the receipt. With the verified snapshot, a clean scratch directory and TLC v1.8.0 build bc1b506, run:

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump HostedRepairMC-states \
  -config HostedRepairMC.cfg HostedRepairMC
~~~

TLC completed both branches across 10 distinct states with an empty queue, at depth five. In a separate scratch configuration, set only the constant IncludeHostByAssociation to TRUE. TLC returns exit 12 at state four because the legal host enters the candidate set solely through the illegal hosted card.

[Pinned rulebook, §10.3.1e](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=90) · [Tithonium](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tithonium.json) · [Chisel](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/chisel.json) · [Ice Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ice_wall.json)

The [general menu proof](RepairMenuProof.tla) establishes containment for every supplied legality table and equality whenever further eligible removals preserve legality. TLAPS verifies both the exact recovered predicate and the reference one-object procedure. A caller must establish that preservation premise for its own board.

The same proof gives an exact criterion even on nonmonotone boards. For each legal trash set that has a legal proper subset, at least one single-card omission must also leave a legal result. When this holds throughout the table, the menus coincide. [Printed position and eight counterfactual outcomes](../TRASH-MINIMALITY.md)

The [Hush fixture](HushRepairMC.tla) puts three installed programs under the Bad Times reduction and computes each proposed outcome from surviving program count and Hush's presence on rezzed Tithonium. It explores both legal repairs, trashing Torch or Chisel. Treating the host as always able to host instead permits removing Hush alone and fails the invariant at state two. The model starts with the tag, operation and board prerequisites supplied. It explores four distinct states at depth three. To repeat it, copy HushRepairMC.tla, HushRepairMC.cfg and RepairMenu.tla to a fresh directory and run TLC there with the v1.8.0 JAR.

~~~sh
java -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config HushRepairMC.cfg HushRepairMC
~~~
