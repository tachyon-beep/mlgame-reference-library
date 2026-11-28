# Printed subtype choices

The finite catalogue in §2.16.7 supplies 163 type–subtype associations across ten types, including 106 distinct names. The expected table was transcribed from the pinned PDF and checked against the table in the clean chapter. TLC compared it for exact equality with the recovered Section2 table. For each type and an unrestricted choice, it compared the legality of each of the 106 names and one unknown name. Empty and duplicate-name submissions must also fail. This checks the menu supplied to an instruction. Dispatch from particular card instructions remains a separate obligation. [Clean chapter](../../rules/CARD-PARTS.md) · [Check](PrintedSubtypeMenuMC.tla)

Stage the recovered Section2 module and its transitive inputs as in the recovery audit, alongside the two files here. Run TLC 1.7.4 with the following arguments.

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tlc-1.7.4.jar tlc2.TLC -workers 1 -fp 0 -seed 1 -config PrintedSubtypeMenuMC.cfg PrintedSubtypeMenuMC
~~~

The positive run generated 22 states, 11 distinct, depth one, with an empty queue. In a scratch copy, replacing the identity subtype Unsubstantiated with Virus in the expected table preserved its size. The invariant failed in the initial Identity state. That control distinguishes exact membership from agreement on counts. [Recovery audit](../recovery-audit/README.md)
