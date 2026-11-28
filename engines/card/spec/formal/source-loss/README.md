# Compile and Mayfly at the end of a run

[Source expectations](../objects/ABILITY-SOURCE-EXPECTATIONS.md) · [Model](CompileMayflyMC.tla) · [Configuration](CompileMayflyMC.cfg) · [Receipt](receipt.json)

This fixture follows the published §9.1.4 example on a small board. It starts with a paid Compile resolving as the attacker reaches its first encounter, against an already rezzed Ice Wall protecting HQ. The program search offers Mayfly and Corroder. Sure Gamble remains in the stack and cannot satisfy the program restriction. The expected trace chooses Mayfly. Compile's install, using its own authority to ignore costs, gives physical Mayfly a fresh play object. The two memory units fit the supplied unrestricted capacity of four. Compile's linked run-end instruction remembers that installed incarnation rather than the old stack object.

In the encounter, Mayfly and Ice Wall both have strength one. Mayfly’s interface menu offers the one unbroken subroutine. Paying one credit detaches the paid ability, with the subroutine still unbroken. The next transition resolves the break from the live menu and establishes Mayfly's delayed instruction for this run. The attacker passes the ice and jacks out from the Movement step. The actual RunEnds event opens the attacker’s two-member reaction group. Both still-pending delayed instructions are legal menu choices. Each selected instruction becomes imminent before it applies its reference, and the same window receives the returned child before another choice.

| Reaction order | First movement | Second instruction |
|---|---|---|
| Compile, then Mayfly | Compile refers to the object its own install created. That object is still installed, so the same physical Mayfly goes facedown to the bottom of the stack as a fresh object. | Mayfly's delayed ability still resolves. Its captured play object is gone. The new stack incarnation does not enter its legal reference set and stays in the stack. |
| Mayfly, then Compile | Mayfly's detached delayed ability has its original play object available and trashes it, creating a fresh faceup heap object. | Compile's later instruction still resolves. Its linked object is no longer installed. It cannot retrieve the heap incarnation or substitute Corroder. |

Both traces leave two credits, preserve the other cards and return to the original Compile play. No new targets are announced by the run-end instructions. The model records their fixed reference separately from the eligible object and any resulting move.

**Bounds.** This is an encounter-entry fixture. It supplies the played Compile, its earlier two-credit payment, the first-encounter context, the installed Ice Wall and the initial card inventory. It checks the searched program's eligibility and executes the install but supplies the choice of Mayfly and one permissible order of the remaining stack. Cost-paid reactions, interrupts and the Movement paid window have no effects in the fixture. It checks the published interaction through the return from the run. Compile's eventual discard, other searched programs, replacement effects and independent trash followed by reinstallation remain outside this trace.

## Reproduction

Put the module and configuration in a fresh directory with the hashed recovered Section modules named in the [receipt](receipt.json). Use TLC v1.8.0 build bc1b506.

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump CompileMayflyMC-states \
  -config CompileMayflyMC.cfg CompileMayflyMC
~~~

TLC found both returned outcomes and completed with 42 states generated, 36 distinct, zero queued and depth 24. In a separate scratch configuration, set FollowPhysicalAfterExternalMove to TRUE. The control makes Mayfly’s second instruction follow the physical card into the stack. TimingAndMenus fails at state 18, before any illicit second movement, because the fresh stack incarnation enters the reference set. TLC exits 12.

[Comprehensive Rules v26.03, §§1.12.2a, 1.15.4, 6.9.6, 9.1.4 and 9.6](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Compile](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/compile.json) · [Mayfly](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/mayfly.json)
