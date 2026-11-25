# Defender installation destinations

At the destination declaration step, which choices can the defender actually take? The [model](InstallMenuMC.tla) calls the recovered declaration relation and compares its enabled transitions against a separately expressed list of legal choices. The comparison checks every offered choice in both directions. [Clean installation rules](../../rules/INSTALLATION.md)

Each initial position contains the three centrals and one remote. The test tries their roots and protective areas, both areas on a fresh remote, and both areas using a retired internal server identifier. Four incoming card types (asset, agenda, upgrade and ice), two limits on new remotes and two upgrade restrictions give 16 profiles and 192 proposed declarations. Only upgrades use the upgrade restriction. When it applies, only the hand central is permitted. The active cap permits keeping the existing remote and prevents creating a second one. A retired internal identifier represents a prior server instance; a player can reuse a physical spot on the table.

On 24 November 2026 the [configuration](InstallMenuMC.cfg) passed with 98 states generated, 57 distinct, 41 legal successors, depth two and an empty queue. Replacing the used-server set in the call to the recovered relation with just the live registry makes a retired identifier available for reuse. The menu invariant failed in an uncapped agenda position (TLC exit 12). This checks a supplied staged card and registry. Admission, payment, actual placement, hosted installs, moves, swaps, hidden observations and the creation of the registry are outside this configuration.

Stage the recovered top-level specification modules, this module and its configuration in one directory. With TLC 2.19 from [the pinned 1.7.4 JAR](../recovery-audit/README.md), run:

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -fp 0 -seed 1 -config InstallMenuMC.cfg InstallMenuMC
~~~

## Install and rez each card before choosing the next

The [two-pair model](InstallRezPairMC.tla) begins each card at completed installation under an effect instructing install and rez. A separate rez frame consumes the current install ID and object. The successful route pays, completes the cost checkpoint and turns the card faceup. The other route cancels the rez and requires an after-install reveal. Both routes return the child to its own install and the install to the batch. Only then can the index advance. A wrong parent is rejected, and skipping the required reveal fails verification. The first pair and the second can take their routes independently.

TLC v1.7.4 ran the [configuration](InstallRezPairMC.cfg) on 24 November 2026. It checked safety and progress under weak fairness of the fixture moves, generating 38 states with 34 distinct, depth 17 and zero queued. In a scratch copy, changing the destination after verification from ReturnParent to Advance failed PairOrder at state 6 on the cancelled-rez route. Use the command above with InstallRezPairMC as the configuration and module. The fixture supplies the two legal installs, rez authorization, ability to pay or reason to cancel, transaction and reaction completion. It checks nesting and what is disclosed for these cases. It omits the deck, earlier placement, a live credit ledger and a complete pair history after advancing.

## Verifying an installed facedown card

[Model](InstallVerificationMC.tla) · [Configuration](InstallVerificationMC.cfg) · [Run receipt](install-verification-receipt.json)

The rulebook protects the installed front when only card type or a server limitation needs verification. The recovered Section8MC checks at lines 479–482 cover ordinary concealment and an ability requirement that needs verification. The underlying VerifyInstalledCard8 predicate also accepts a reveal receipt when its guard finds no reason to reveal. The new fixture tests that permissive result directly and checks the actual attacker-facing facts separately.

| Case | Installation and first authorized observation |
|---|---|
| Type only | A basic install spends one click and puts Manegarm Skunkworks beside facedown Offworld Office. The resulting asset-or-agenda and upgrade composition is legal. The attacker sees the new root placement with no front-face fact. |
| Server limit | Manegarm enters a root with rezzed Crisium Grid. The same paid basic action produces a second root placement with no front-face fact. A local second-region control fails the required-removal check if the existing region remains. |
| Hidden text prerequisite | A local instruction applies Ob’s exact printed-rez-cost requirement without a rez child, isolating §8.5.13c. The already trashed cost-five Hakarl establishes the required cost of four. Archer starts hidden in R&D and joins the empty HQ protection order. The attacker first receives its face in the after-install verification window. |
| Text prerequisite already observed | The same isolated printed-cost check selects a faceup Archer from Archives. The observer reads its identity from the recovered public-zone fact before staging. The fixture carries that observation to verification for the same selected physical card. Archer installs facedown without a second reveal. |
| Ob and declined rez | Ob’s conditional instruction installs Archer from R&D while ignoring credit costs. One scored agenda is available, and the defender declines the additional forfeiture. The rez returns cancelled. The check must reveal the installed Archer under the printed-cost condition and the independent failed install-and-rez rule. |

The fixture checks live observations with CardIdentityFact102, PlayerInformationView102 and ObserveCurrentInformation102. The public fact handle names the position, while the temporary reveal grant binds the new object and its current location. A reveal shows the front and records the authorized observation without making the installed card faceup. On return the grant ends and the historical record remains available. The mutation forces a verification reveal on the two root cases. At state 10 in the type-only trace, the attacker’s root-slot fact first contains Manegarm Skunkworks even though no verification required it. The before-install and payment observations still agree.

**Bounds.** The five profiles supply local incoming boards and ability authorizations. The model executes the basic click costs, placement, installation cost barrier and caller return. Normal ice installation into an empty position pays zero and crosses its payment checkpoint. A root installation has no inherent install cost. Ob waives credit costs and leaves the agenda in its score area when the additional rez cost is declined. The model supplies empty checkpoint and reaction work, the earlier Hakarl trash, and the selected source card. It does not execute the search, alternative choices or a full information history. The two isolated text cases are synthetic instructions rather than separate printed abilities. The Ob companion exercises both real reveal grounds.

Copy the hashed TLA+ modules and configuration from the receipt into a clean directory. With TLC v1.8.0 build bc1b506, run:

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump InstallVerificationMC-states \
  -config InstallVerificationMC.cfg InstallVerificationMC
~~~

All five profiles reached their caller returns. TLC generated 60 states, found 55 distinct, and drained the queue at depth 12. Change only RevealWithoutNeed to TRUE in a separate configuration for the disclosure control. It returns exit 12 at VerificationObservation.

[Comprehensive Rules v26.03, §§1.21.3, 4.1.2a and 8.5.13](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=59) · [Ob Superheavy Logistics](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ob_superheavy_logistics_extract_export_excel.json) · [Archer](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/archer.json)
