# Structural eligibility for hosted counter placement

[Clean hosting rules](../../rules/HOSTING.md) · [Placement adapter](HostedMint.tla) · [TLC configuration](HostedMintMC.cfg)

For §§1.13.1a and 1.13.14, the recovered DoMint accepts any live object as a host and takes the target zone from its caller. The [historical counterexample](../../coverage/recovery-ch1/MintHost.tla) starts with a program hosting a power counter. In a fresh run, minting another power counter onto the first violated HostIntegrity at depth two (two generated, two distinct). The new PlaceMint checks the supplied destination and actual host before executing that same recovered transition.

The test considers six target IDs and three proposed zones. They include a live program, ordinary counter, scored objective, hosted condition counter, card in a private deck and nonexistent target. Exactly three choices are enabled: the program in play, the objective in its score area and the condition in that score area. TLC checked all 18 enablement comparisons, the three real successor boards, preservation of existing objects, TypeOK, PhysicalUniqueness and HostIntegrity. Seven states generated, four distinct, queue empty, depth two. The fixture does not exercise unhosted placement, authorization, capacity, zone changes or the full referee. The next integration obligation is to pass a resolved placement instruction into this guard on the connected board.

Reproduce in a scratch directory with the unchanged recovered Section1, Section1Setup, Section1Static and Section1RuntimeMC modules and the [v1.7.4 tool digest](../setup/README.md). Copy this directory's two modules and configuration plus the two MintHost probe files from the historical counterexample directory. For both runs use:

~~~sh
java -XX:+UseParallelGC -XX:ActiveProcessorCount=2 -Xmx256m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config HostedMintMC.cfg HostedMintMC
java -XX:+UseParallelGC -XX:ActiveProcessorCount=2 -Xmx256m -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config MintHost.cfg MintHost
~~~

The second command is expected to report a HostIntegrity violation. The recovered code stays available as an independent regression.

The caller still owns the placement authority under §1.13.6, its card-specific capacity, its current object incarnation and any pending instructions. The present turn models use physical card IDs and counts for recurring sources. They do not yet produce a general resolved placement command.

## Comparing ranks with a vacant protecting position

[VacantRankMC](VacantRankMC.tla) applies both recovered comparison operators to the same board. HQ has inner ice 1 and outer ice 2. Archives has only ice 3. Remove ice 1, leaving its position vacant. The following entries compare ice 2 with ice 3.

| Timing point | Same number of ice inward (§4.6.9c) | Same number of positions inward (§6.2.3) |
|---|---|---|
| Before departure | No | No |
| After departure, before checkpoint cleanup | Yes | No |
| After cleanup, attacker occupies the vacant position | Yes | No |
| After cleanup without the attacker there, or after leaving the retained position | Yes | Yes |

The model derives the occupied ice order from the slots and exercises the recovered departure, checkpoint cleanup and release relations. An authorized departure and the attacker's occupancy are supplied inputs. The comparison establishes the observable difference in the two definitions. It does not show that a player can invoke a particular printed ability at every state in the table.

Copy the [configuration](VacantRankMC.cfg), module and recovered Section1Static, Section1Setup, Section2 through Section6 modules into an empty directory. Use the same TLC 1.8.0 JAR as the [remote receipt](../remote/README.md).

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -noGenerateSpecTE \
  -workers 1 -seed 1 -fp 0 -config VacantRankMC.cfg VacantRankMC
~~~

TLC checked both starting positions, seven distinct states, depth four, empty queue. Asserting that both comparisons always agree fails at the first departure, before cleanup. The no-vacancy control agrees both before departure and after the vacancy is released.
