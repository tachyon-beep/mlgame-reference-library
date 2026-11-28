# Vacant positions during an ice installation

Suppose the defender declares an outermost ice installation at HQ, then trashes one of the ice already protecting HQ to make room. At the position-cleanup step of a checkpoint during the install, the newly vacated inner slot and the reserved outer slot both survive. An unattended vacancy at another server can be removed at that same step. Once the installation finishes, a later checkpoint can remove the inner vacancy, unless the attacker occupies it or another install protects the server.

The [four theorems](PositionVacancyProof.tla) characterize the slot keys in an arbitrary layout after the recovered chapter 10 checkpoint transition. A surviving slot must have existed before cleanup and must satisfy at least one condition: it contains ice, the attacker occupies it, or its server is the destination of a protecting ice installation. The source of the third condition is the installation register. An installation in a root, an incoming non-ice card, or an installation at a different server does not qualify. Both vacancies at the same protected server survive regardless of their individual reservations. The departure theorem gives the exact slot removed by the recovered chapter 6 departure operation when the attacker leaves a previously retained, vacant, unreserved position.

The chapter 6 helper named PositionCleanup6 inspects the reservation on each individual slot. It lacks the live installation register. Using that helper alone for global checkpoint cleanup could remove an unreserved vacancy at HQ while the HQ installation is still underway. The chapter 10 transition implements the publisher's server-wide exception. The recovered assertions at Section10MC lines 295–303 and 338–340 already distinguish preservation of two vacancies at the destination from removal at a different server. This is a boundary between recovered operators; the pinned text supplies the rule. [Source comparison](../CLEAN-CONFORMANCE-REVIEW.md) · [Clean run procedure](../../rules/RUNS.md)

The runner matches the source definitions in Section10 lines 441–451 and Section6 lines 194–200 to the pinned modules. The theorems assume an actual permitted checkpoint transition and a supplied current installation register. They establish membership in the slot store. Correct synchronization of slot order, player position and the installation register across a full game still requires the callers to supply the same live board. [Proof reproduction](../LOCAL-PROOFS.md)

## Choosing the gap for installation

The [placement model](PlacementMenuMC.tla) evaluates each protective row length from zero through four. The same board has an installed ice hosted on an asset. The recovered position projection excludes that ice from the protective row. For the ice being installed, an instruction granting “any position” offers exactly the gaps from zero through the row length, inclusive. Every offered gap is passed to the declaration relation. The comparison checks the fresh reservation and the order of all previously present positions. It starts with the permission supplied and ends at reservation; payment and filling the new position occur later.

TLC 1.8.0 (build bc1b506) explored all five starting boards, generated ten states including stuttering, and emptied the queue. Omitting any internal gap failed AllGaps on the two-position board. Counting hosted ice as protecting failed HostedIceHasNoPosition even on an empty protective row. The logs record each observation. [Baseline](placement-None.log.gz) · [Omitted gap](placement-OmitInterior.log.gz) · [Hosted ice](placement-CountHosted.log.gz)

From an empty scratch directory, set the following paths to the local fixture, pinned recovery and pinned TLC JAR.

~~~sh
cp "$fixture/PlacementMenuMC.tla" "$fixture/PlacementMenuMC.cfg" .
for name in Section1Static Section1Setup Section2 Section3 Section4 Section5 Section6; do
    cp "$recovery/$name.tla" .
done
java -XX:+UseParallelGC -Xmx512m -cp "$jar" tlc2.TLC -workers 1 -seed 1 -fp 0 -config PlacementMenuMC.cfg PlacementMenuMC
~~~

For the two control runs set Mutation in a scratch configuration to "OmitInterior" or "CountHosted". Each exits with status 12. The recovery hashes are in the [manifest](../recovery-audit/source.sha256). The SHA-256 values of the baseline module and configuration are `00089a5f62cb3f17d32b8601faf585a32b25452d26d421be423b6d26d65375c5` and `bed10f2781e3befa72ee50acc924bba658afb4e3ae5b2ec86095cea2751399a8`.
