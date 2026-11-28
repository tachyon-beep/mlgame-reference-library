--------------------------- MODULE ZoneMoveProof ---------------------------
EXTENDS TLAPS

(* Z parameterizes Section4!ZoneInstances4. Partition, Image and Move
   transcribe Section4.tla lines 31-34 and 38-45; specializing Z to that
   module's twelve zones recovers its relation. No cardinality bound. *)
Partition(Z, I, B) ==
    /\ DOMAIN B = Z
    /\ UNION {B[z] : z \in Z} = I
    /\ \A a,b \in Z : a # b => B[a] \intersect B[b] = {}

Image(Z,B,x,s,d) ==
    [z \in Z |-> IF z = s THEN B[z] \ {x}
                ELSE IF z = d THEN B[z] \cup {x} ELSE B[z]]

Move(Z,I,B,A,x,s,d,auth,req,seen) ==
    /\ s \in Z /\ d \in Z /\ s # d
    /\ Partition(Z,I,B) /\ x \in B[s]
    /\ auth /\ (req => seen)
    /\ A = Image(Z,B,x,s,d)
    /\ Partition(Z,I,A)

THEOREM TransferFrame ==
    ASSUME NEW Z, NEW I, NEW B, NEW x, NEW s \in Z, NEW d \in Z,
           s # d, Partition(Z,I,B), x \in B[s]
    PROVE \A z \in Z : \A y :
      (y \in Image(Z,B,x,s,d)[z]) <=> (IF y = x THEN z = d ELSE y \in B[z])
<1>1. \A z \in Z : z # s => x \notin B[z]
  BY Zenon DEF Partition
<1>2. QED BY <1>1, Zenon DEF Image

THEOREM PartitionPreserved ==
    ASSUME NEW Z, NEW I, NEW B, NEW x, NEW s \in Z, NEW d \in Z,
           s # d, Partition(Z,I,B), x \in B[s]
    PROVE Partition(Z,I,Image(Z,B,x,s,d))
<1> DEFINE A == Image(Z,B,x,s,d)
<1>1. \A z \in Z : \A y :
       (y \in A[z]) <=> (IF y = x THEN z = d ELSE y \in B[z])
  BY TransferFrame
<1>2. \A y : (y \in I) <=> (\E z \in Z : y \in B[z])
  BY Zenon DEF Partition
<1>3. \A y : (y \in I) <=> (\E z \in Z : y \in A[z])
  BY <1>1, <1>2, Zenon
<1>4. UNION {A[z] : z \in Z} = I
  BY <1>3, Zenon
<1>5. \A a,b \in Z : a # b => A[a] \intersect A[b] = {}
  <2>1. SUFFICES ASSUME NEW a \in Z, NEW b \in Z, a # b,
                        NEW y, y \in A[a], y \in A[b]
                 PROVE FALSE
    BY Zenon
  <2>2. B[a] \intersect B[b] = {} BY <2>1, Zenon DEF Partition
  <2>3. CASE y = x
    BY <1>1, <2>1, <2>3, Zenon
  <2>4. CASE y # x
    BY <1>1, <2>1, <2>2, <2>4, Zenon
  <2>5. QED BY <2>3, <2>4
<1>6. DOMAIN A = Z BY Zenon DEF Image
<1>7. QED BY <1>4, <1>5, <1>6 DEF Partition

THEOREM UniqueAuthorizedTransfer ==
    ASSUME NEW Z, NEW I, NEW B, NEW x, NEW s \in Z, NEW d \in Z,
           NEW auth, NEW req, NEW seen,
           s # d, Partition(Z,I,B), x \in B[s], auth, req => seen
    PROVE \A A : Move(Z,I,B,A,x,s,d,auth,req,seen) <=> A = Image(Z,B,x,s,d)
<1>1. Partition(Z,I,Image(Z,B,x,s,d)) BY PartitionPreserved
<1>2. QED BY <1>1 DEF Move

(* Byte-for-byte excerpts of recovered Section4.tla at the hash in
   ZONE-MOVE-ARGUMENT.md: lines 12-15, 31-34, 38-45. *)
PrivateZoneInstances4 == {"CorpDeck","RunnerDeck","CorpHand","RunnerHand",
                          "CorpDiscard","RunnerDiscard","CorpScore","RunnerScore"}
SharedZoneInstances4 == {"Play","Bank","SetAside","Removed"}
ZoneInstances4 == PrivateZoneInstances4 \cup SharedZoneInstances4

ZonePartition4(inGameIds, occupants) ==
    /\ DOMAIN occupants = ZoneInstances4
    /\ UNION {occupants[z] : z \in ZoneInstances4} = inGameIds
    /\ \A a,b \in ZoneInstances4 : a # b => occupants[a] \intersect occupants[b] = {}

AtomicZoneMove4(inGameIds, before, after, id, source, destination,
                movementAuthorized, revealRequired, revealedBeforeMove) ==
    /\ source \in ZoneInstances4 /\ destination \in ZoneInstances4 /\ source # destination
    /\ ZonePartition4(inGameIds,before) /\ id \in before[source]
    /\ movementAuthorized /\ (revealRequired => revealedBeforeMove)
    /\ after = [z \in ZoneInstances4 |-> IF z = source THEN before[z] \ {id}
                       ELSE IF z = destination THEN before[z] \cup {id} ELSE before[z]]
    /\ ZonePartition4(inGameIds,after)

THEOREM RecoveredMoveEquivalence ==
    ASSUME NEW I, NEW B, NEW A, NEW x, NEW s, NEW d,
           NEW auth, NEW req, NEW seen
    PROVE AtomicZoneMove4(I,B,A,x,s,d,auth,req,seen)
          <=> Move(ZoneInstances4,I,B,A,x,s,d,auth,req,seen)
    BY DEF AtomicZoneMove4, Move, Partition, Image, ZonePartition4
=============================================================================
