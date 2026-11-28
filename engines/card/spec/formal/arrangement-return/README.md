# Comparing deck arrangement returns with the recovery

Start after a five-card prefix has been set aside. An earlier effect could have removed any subset of the prefix to hand. A separate effect has its own card set aside. The two-card deck suffix is still in order. Across all 326 ordered selections of the remaining physical cards, [the comparison](ArrangeReturnMC.tla) checks the actual recovered return relation on two otherwise identical post-states. It preserves the unrelated transit, the hand objects and the suffix, including when every arranged card has left.

For any nonempty returning group, Section8 accepts the proposed deck with the orientation field set to Down and rejects the same physical result with orientation absent. With no returning cards the two proposed states coincide. Section8 hardcodes Down on its batch transfer at line 245. Under §1.21.1a a deck card has no orientation. The clean rulebook and the [Precognition model](../private-look/README.md) apply that rule. This is a representation difference in the recovery. Setting aside a card facedown and returning it to an unoriented deck must remain distinguishable. Using raw Section8 deck rows directly with the §1.21.2a permission for controllers of facedown cards could grant inspection on the wrong basis.

The fixture supplies the intermediate state and survivor set. It checks the return for every order of those survivors, not the preceding effect that removed them. The two-card suffix also distinguishes prepending from appending on every nonempty return. TLC build bc1b506 completed 326 distinct initial states at depth one, with an empty queue. To replay, copy the unchanged recovered Section modules from the [pinned manifest](../recovery-audit/source.sha256), ArrangeReturnMC.tla and ArrangeReturnMC.cfg to a fresh directory. Run:

~~~sh
java -XX:+UseParallelGC -Xmx512m -cp tla2tools.jar tlc2.TLC -workers 1 -fp 0 -seed 1 -config ArrangeReturnMC.cfg ArrangeReturnMC
~~~
