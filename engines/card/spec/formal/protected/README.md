# Eli 1.0 protects a remote

[Independent expectations](../remote/PROTECTED-EXPECTATIONS.md) · [Model](EliRunMC.tla) · [TLC configuration](EliRunMC.cfg) · [Reachability probes](EliWitnesses.tla) · [Run receipt](evidence/receipt.json)

The model starts from deck admission. Local TLC substitutions replace defender operation 11 with one Haas-Bioroid Eli 1.0 at one influence and select the permitted fixed defender shuffle and deal `1, 11, 2, 3, 4`. The defender still has 45 cards and twenty agenda points across ten physical agendas. The attacker still has the existing ordinary deck. The inherited equipment check admits those card sets before play. Physical card 1 then moves from HQ into the new remote as object 101. Card 11 moves from HQ into the outermost protection position as object 111. Both installs spend real action clicks. Eli's install price is a payable zero with its own checkpoint. The ordinary third action draws a physical card. [Eli 1.0 card data](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json)

The attacker spends a click to run the remote. The initial paid window cannot rez Eli. In approach, the attacker receives first priority and can pass to the defender. With three credits or more, the defender can decline or pay three. The dedicated cost checkpoint runs before Eli flips and returns to the same paid window with defender priority. The attacker sees a facedown protecting position before the flip, then Eli's title, strength four and two end-run subroutines. The public view carries the position without exposing the object identifier.

**Break timing.** Paying commits one click and reserves Eli’s paid ability. At the cost-checkpoint state, the break order still contains only resolved breaks. The empty cost checkpoint produces a receipt for the current window and transaction. The next step recomputes the unbroken occurrences from the live encounter and chooses one for resolution. The same paid state supports either first break. The early-selection control reintroduces the timing defect in the historical revision reviewed under §§9.5.7b–c and 1.15.2. [Source review](../CLEAN-CONFORMANCE-REVIEW.md)

A rezzed Eli creates two encounter-local occurrences. Its own printed paid ability costs the attacker one lost click to break one unbroken occurrence. Either order is possible. The ability belongs in the encounter window under §5.2.1a. The defender has no break option. The attacker receives priority again after paying and resolving the option. Breaking both records one full-break event with Eli as the source, then runs the normal pass and pass-all-ice boundary. With an unbroken occurrence, the first one in printed order ends the run and aborts the rest of the encounter. Unrezzed Eli leads directly from approach to the ice-pass boundary without an encounter.

After passing, the attacker can withdraw or continue to the server. Withdrawal leaves the agenda hidden and makes the run unsuccessful. Successful continuation presents the sole root slot, accesses its actual agenda and moves the same card to the public attacker score area as object 201. The score becomes two. The checkpoint retains the remote because Eli still protects it. The access returns to the breach, the breach rechecks its candidates and returns to the run, and the run returns to the paid action. Unsuccessful runs also return normally. Every completed path returns through the action-completion reactions into the next attacker-first paid window, even with zero clicks. [Pinned rules §§5.2, 6.3–6.9, 7.1–7.5, 8.1, 8.5, 9.2 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Evidence

TLC v1.8.0 build `bc1b506` passed safety and eventual return with one initial state, 1,200 generated and 1,164 distinct states, depth 268 and an empty queue.

| Witness | State in trace | Result at the returned paid window |
|---|---:|---|
| UnrezzedJack | 123 | Pass then withdraw, three clicks remain and both cards stay facedown |
| UnrezzedSteal | 130 | Pass then steal, three clicks remain and Eli stays facedown |
| RezzedJack | 144 | Pay for both breaks then withdraw, one click remains and Eli stays rezzed |
| RezzedSteal | 151 | Pay for both breaks then steal, one click remains and the protected remote survives |
| ReverseBreak | 151 | Break the second occurrence before the first, then steal |
| NoBreak | 134 | First occurrence ends the run, three clicks remain and no pass or access occurs |
| SecondStops | 138 | Break the first occurrence, the second ends the run, two clicks remain |
| FirstStops | 138 | Break the second occurrence, the first ends the run, two clicks remain |
| LowCorp | 268 | Three real advancement actions reduce the defender pool from five to two by turn 4. Eli has no legal rez option and the attacker passes and steals |
| OneClick | 158 | Two earlier gain-credit actions leave one click after initiating. The attacker can break one occurrence and reaches the return window with zero clicks when the other ends the run |
| NoClicks | 164 | Three earlier gain-credit actions leave zero clicks after initiating. The first occurrence ends the run without a break |

The BothTargetsAfterCost probe reaches state 127 before the first break resolves. The attacker has two clicks, the payment receipt matches the pending option, the resolved order is empty and either occurrence can be chosen in the next step.

The low-credit fixture advances the installed agenda once on the first defender turn and twice on the second. It still executes the intervening attacker turn and the next mandatory draw. The fixture records the hosted advancements and clears them on a successful steal. The credit and click controls derive balances from completed actions.

The checked scope is one defending ice, one root agenda, ordinary identities, and one run per execution. The installed agenda and ice have persisted object identities, and the root and approach menus refer to those objects. The two printed subroutines are stable. The cost checkpoint and interrupt work are empty in this fixture. A checkpoint reaction that changes eligible occurrences needs a separate executable witness. The model summarizes empty interrupts and reactions at their boundaries. Availability of other paid abilities, nested encounters, bypass, strength-based icebreaker use, bad-publicity spending, other run targets, score reactions, generic advancement objects and paired hidden-information worlds remain separate obligations. Progress assumes weak fairness for the round transition.

## Reproduce

Use the scratch environment and recovered module hashes in the [unprotected remote receipt](../remote/README.md). Add this directory's two TLA+ files and configuration. The profile substitutions are local to the given TLC configurations.

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -config EliRunMC.cfg EliRunMC
~~~

Each reachability probe asks TLC to disprove exclusion of the named position. The first eleven end at the return window, while BothTargetsAfterCost ends during the paid break. A constructive trace ends with the expected `WitnessExcluded` violation and exit 12.

~~~sh
set -eu
for witness in UnrezzedJack UnrezzedSteal RezzedJack RezzedSteal ReverseBreak NoBreak SecondStops FirstStops LowCorp OneClick NoClicks BothTargetsAfterCost
do
  cat > "witness-$witness.cfg" <<EOF_CFG
CONSTANTS
  WorkedExample = TRUE
  CardFaces <- ProtectedFaces
  InitialDecks <- ProtectedDecks
  WitnessCase = "$witness"
INIT EliInit
NEXT EliNext
INVARIANT WitnessExcluded
EOF_CFG
  status=0
  java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -config "witness-$witness.cfg" \
    EliWitnesses > "witness-$witness.log" 2>&1 || status=$?
  test "$status" -eq 12
  grep 'Invariant WitnessExcluded is violated' "witness-$witness.log"
done
~~~

Three distinguishing controls use separate copies and the main configuration.

- At the end of `PayEliRez`, replace `UNCHANGED remote` with `remote'=[remote EXCEPT !.objects[EliObject].face="Up", !.objects[EliObject].rezzed=TRUE]`. `EliInventory` fails at state 116 on a rez that became visible before its payment checkpoint and return.
- In `PayEliBreak`, replace the click expression `@-EliFacts.clicksPerBreak` with `@`. `EliEconomy` fails at state 126 because a break purchase left the balance unchanged.
- In the final record of PayEliBreak, also set the break order to Append of its old value and an occurrence chosen from BreakMenu. EliBreakTiming fails at state 126 because the order has a new entry while the cost checkpoint is still pending and the encounter has no new broken occurrence.

| Checked source | SHA-256 |
|---|---|
| EliRunMC.tla | `2bd37f74939b77646b8b8624ca5af31dd522bd754f600f83530acabe0948e10a` |
| EliRunMC.cfg | `390fee08c593aab83ac002e8e89c5605ece063d3590143ccef2c4d1f1649ecf3` |
| EliWitnesses.tla | `353f71a9c2177be7e93abb776faa5623bbe690e2984ba941925605947236d7fd` |
| RemoteVictoryMC.tla | `13277d3a48fedde4667252eb54b2fec12be5cc9a520fe891d0d169f92281b35d` |
