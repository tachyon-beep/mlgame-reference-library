# Central runs and breaches from an admitted board

[Run model](CentralRunsMC.tla) · [TLC configuration](CentralRunsMC.cfg) · [Completed traces](CentralCoverageMC.tla) · [Coverage checker](check_coverage.py)

One model checks HQ, R&D and Archives on ordinary admitted 45-card decks. Its local profile substitutes a synthetic Jinteki root upgrade for defender card 11 and selects operations first in the fixed deal. The upgrade has a rez cost of one and a trash cost of two. All ten two-point agendas remain in the deck. The defender draws the mandatory card, installs the upgrade from HQ in the selected central's root and takes two basic draw actions. The defender discards cards 12 and 13 face down and hands off normally. The attacker then spends a click to run that central. The resulting board has HQ `14, 15, 16, 17, 18`, R&D starting `19, 20`, Archives containing `12, 13`, and the installed root incarnation `111` of physical card 11. Cards in HQ or R&D carry absent orientation.

| Server | Ordinary branch | Modified branch |
|---|---|---|
| HQ | Choose the facedown root slot or the opaque random HQ option. The latter transitions to a chance stage that ranges over all five eligible hand objects. | A supplied +1 access modifier applies before the limit freezes. The second random choice excludes the first object. All 20 ordered pairs and all three placements of the root access occur for either root disposition. |
| R&D | The option for the next deck slot resolves to the actual top card, 19. | A supplied +1 access modifier permits 19 then 20. Starting with the root or accessing it between or after deck cards preserves that order. |
| Archives | The breach turns the two existing discard cards face up at §7.5.2. Each is selectable along with the installed root slot. Paying to trash the root during its access adds faceup incarnation 221 as a new candidate. | The same root choice applies. A fixture-supplied trash instruction moves physical card 14 from live HQ at the first access-return checkpoint. Its fresh Archives incarnation 214 joins the menu face down, stays face down after access, and cannot be chosen first. |

The attacker submits one handle from their observed menu. A root handle resolves to the root slot, a deck handle to the current candidate, and an Archives handle to the card at that public position in the fixture's displayed layout. Archives has no rules-imposed card order. The fixture leaves its layout in place. A random HQ request opens a chance stage with no player selection menu. The defender cannot submit those handles. The coverage check establishes the support of the chance outcomes and of their interleaving with root access. Production randomness and weights remain separate.

Each access binds the actual source object to its breach and run. The attacker can see a deck card during access, and the defender receives no look grant from that access. HQ, root and Archives accesses supply both seats with a look grant. The attacker can identify surviving objects previously accessed while the breach remains active. Existing faceup cards remain public after the breach. The late facedown card's view narrows again when the look grants end.

During root access, the attacker may leave the upgrade installed or pay its two-credit basic trash cost. Payment changes the live pool from five to three and passes through the modeled cost checkpoint before movement. The trash creates incarnation 221 in Archives face up because the attacker can see the installed object at movement. The prior incarnation leaves play and that access ends immediately. In Archives the new object is an eligible candidate for a later access of the same physical card. The public faceup title follows the new incarnation through archive visibility, while knowledge of the old incarnation stays tied to the historical access.

The access returns to its breach, which rechecks the candidates and ends after its menu empties. The breach returns to the successful run. The run then completes and returns to the original basic action, which reaches its next attacker-first paid window. Both score areas stay empty. [Pinned rules §§1.21, 4.4, 5.2, 6.9 and 7.1–7.5](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Bounds and authority.** The three targets are unprotected. The synthetic upgrade has no printed abilities in the fixture. The defender passes priority and leaves it unrezzed. The five HQ cards, two next deck cards and original Archives cards are operations. The modified branches supply an applicable +1 access modifier or an instruction to trash a hand card. The model checks limit timing, actual movement and resulting menus. The printed producers of those effects remain outside the bound. The faceup late arrival comes from the game's basic trash ability. Empty interrupts and reactions are summarized at their boundaries. Agenda steals from central zones, general paired hidden-information worlds, R&D rearrangement and replacement, archives layout changes, root admissions during a breach and timing permutations involving multiple simultaneous effects remain open. The unresolved initial R&D prohibition question has a separate paired model. Progress assumes weak fairness. [Initial R&D eligibility analysis](../DECK-TOP-ELIGIBILITY.md)

## Reproduction and results

Use the scratch setup, source digests and TLC v1.8.0 build `bc1b506` from the [remote receipt](../remote/README.md). Copy this directory's two TLA+ modules, two configurations and Python coverage checker alongside the remote model in the scratch directory. The coverage configuration adds a private report of completed access orders.

~~~sh
set -eu
for module in CentralRunsMC CentralCoverageMC
do
  java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config "$module.cfg" "$module" > "$module.log"
done
python3 check_coverage.py CentralCoverageMC.log
~~~

Both configurations passed all safety and eventual-return checks with one initial state, 4,042 generated, 3,808 distinct, depth 136 and an empty queue. The independent coverage checker matched all 234 completed orders.

| Server | Ordinary retained | Ordinary trashed | Modified retained | Modified trashed |
|---|---:|---:|---:|---:|
| HQ | 10 of 10 | 10 of 10 | 60 of 60 | 60 of 60 |
| R&D | 2 of 2 | 2 of 2 | 3 of 3 | 3 of 3 |
| Archives | 6 of 6 | 12 of 12 | 18 of 18 | 48 of 48 |

**Distinguishing controls.** Apply one change per scratch copy.

- In `ResolveHQChance`, resolve only the numerically smallest candidate in `ActualCandidates.central`. TLC passes safety and progress. The coverage checker exits 1 with 2 of 10 ordinary and 3 of 60 modified HQ orders for each root disposition. The R&D and Archives cases retain complete support.
- In `ActualCandidates`, call `BreachCandidatesDirection7` with `TRUE` as the final argument to read R&D from the bottom. `CentralMenus` fails at state 107 on the first deck choice.
- In `CentralAccessView`, replace `AccessLookGrant7(a,LiveCentralObjects,viewer)` with `StillAccessing7(a,LiveCentralObjects)`. `AccessVisibility` fails at state 109 when the defender receives the R&D front.
- In `ResumeCentralBreach`, if `central.late` is true, add `LateObject` with face `"Up"` to `central.archiveFaces` when returning to the menu. `AccessVisibility` fails at state 112 on the late facedown arrival.
- In `PayBasicRootTrash`, leave the board unchanged and supply `TRUE` for the checked debit fact passed to `UseMidAccess7`. `CentralSavedPosition` fails at state 110 because the basic trash option committed without costing the two credits.
- In `OfferedCentralOptions`, remove the attacker seat guard. `CentralMenus` fails at state 107 because the defender can use an attacker handle.
- In `BoardObjects`, give a card in HQ face `"Down"`. `CentralBoard` fails at state 13 because the zone has no orientation. The six safety controls return TLC exit 12.

| Checked source | SHA-256 |
|---|---|
| CentralRunsMC.tla | `63953c4f1f2e183fcb0972f34148b8dd1ca67f68b0e5aa638d41bd14ef7a79c9` |
| CentralRunsMC.cfg | `10c48f0ca6d8326708bb7273a3bb355c219d93ffcfa1f6d1d62e79442155cc8d` |
| CentralCoverageMC.tla | `77326b2433ac07f16ac75ba0de7934121938acf9d82c6bfe916301ed1a7c3aa2` |
| CentralCoverageMC.cfg | `6210d46842458cb3934ea469dc5730cf5b97a3f60541118be9e884e36633a904` |
| check_coverage.py | `b50fada0abde3758ad1e02ecf006db82688d38d1b43b6f92ff02f48501700274` |
| RemoteVictoryMC.tla | `13277d3a48fedde4667252eb54b2fec12be5cc9a520fe891d0d169f92281b35d` |
