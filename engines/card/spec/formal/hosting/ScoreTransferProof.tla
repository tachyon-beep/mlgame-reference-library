------------------------ MODULE ScoreTransferProof ------------------------
EXTENDS FiniteSetTheorems, Sequences, TLAPS
CONSTANTS t, id, zone, loc, NoHost, Desc(_,_), RelocatedFace(_,_)

Transfer ==
    LET
        family == {id} \cup Desc(t, id)
        successors == [i \in family |->
                        t.next + Cardinality({j \in family : j < i})]
        scoreRows == [i \in family |->
            [t.obj[i] EXCEPT !.zone = zone,
              !.face = RelocatedFace(t.obj[i], zone),
              !.loc = IF i = id THEN loc ELSE successors[t.obj[i].host],
              !.host = IF i = id THEN NoHost ELSE successors[t.obj[i].host],
              !.installed = FALSE, !.rezzed = FALSE, !.marks = {}]]
        scoreIds == {successors[i] : i \in family}
        scoreObjects == [n \in scoreIds |->
            scoreRows[CHOOSE i \in family : successors[i] = n]]
    IN [ids |-> successors, objects |-> scoreObjects, rows |-> scoreRows, range |-> scoreIds]
Family == {id} \cup Desc(t,id)
Lower(i) == {j \in Family : j<i}
New(i) == Transfer.ids[i]
Host(i) == Transfer.objects[New(i)].host
Rank(i) == t.next + Cardinality(Lower(i))

THEOREM SourceRank == \A i \in Family : New(i)=Rank(i)
 BY SMT DEF Transfer, Family, Lower, Rank, New

THEOREM StrictRanks ==
 ASSUME IsFiniteSet(Family), Family \subseteq Nat, t.next \in Nat,
        NEW a \in Family, NEW b \in Family, a<b
 PROVE New(a)<New(b)
<1>1. Lower(b) \subseteq Family BY DEF Lower
<1>2. IsFiniteSet(Lower(b)) BY <1>1, FS_Subset, Zenon
<1>3. Lower(a) \subseteq Lower(b) /\ a \in Lower(b) /\ a \notin Lower(a)
  <2>1. a \in Nat /\ b \in Nat BY Zenon
  <2>2. \A j \in Family : j<a => j<b
    <3>1. SUFFICES ASSUME NEW j \in Family, j<a PROVE j<b BY Zenon
    <3>2. j \in Nat BY Zenon
    <3>3. QED BY <3>1, <2>1, <3>2, SMT
  <2>3. a \notin Lower(a) BY <2>1, SMT DEF Lower
  <2>4. QED BY <2>2, <2>3, Zenon DEF Lower
<1>4. Lower(a)#Lower(b) BY <1>3, Zenon
<1>5. IsFiniteSet(Lower(a)) /\ Cardinality(Lower(a)) <= Cardinality(Lower(b)) /\ Cardinality(Lower(a))#Cardinality(Lower(b))
   BY <1>2, <1>3, <1>4, FS_Subset, Zenon
<1>6. Cardinality(Lower(a)) \in Nat /\ Cardinality(Lower(b)) \in Nat
   BY <1>2, <1>5, FS_CardinalityType, Zenon
<1>7. QED BY <1>5, <1>6, SourceRank, SMT DEF Rank

THEOREM Injective ==
 ASSUME IsFiniteSet(Family), Family \subseteq Nat, t.next \in Nat
 PROVE \A a,b \in Family : New(a)=New(b) => a=b
<1>1. SUFFICES ASSUME NEW a \in Family, NEW b \in Family, New(a)=New(b) PROVE a=b BY Zenon
<1>2. a \in Nat /\ b \in Nat BY Zenon
<1>3. a<b => New(a)<New(b) BY StrictRanks, Zenon
<1>4. b<a => New(b)<New(a) BY StrictRanks, Zenon
<1>5. a<b \/ b<a \/ a=b BY <1>2, SMT
<1>6. Lower(a) \subseteq Family BY DEF Lower
<1>7. IsFiniteSet(Lower(a)) BY <1>6, FS_Subset, Zenon
<1>8. Cardinality(Lower(a)) \in Nat BY <1>7, FS_CardinalityType, Zenon
<1>9. New(a) \in Nat BY <1>8, SourceRank, SMT DEF Rank
<1>10. ~(New(a)<New(a)) BY <1>9, SMT
<1>11. QED BY <1>1, <1>3, <1>4, <1>5, <1>10, Zenon

THEOREM Fresh ==
 ASSUME IsFiniteSet(Family), t.next \in Nat,
        NEW a \in Family, NEW old \in Nat, old<t.next
 PROVE old<New(a)
<1>1. Lower(a) \subseteq Family BY DEF Lower
<1>2. IsFiniteSet(Lower(a)) BY <1>1, FS_Subset, Zenon
<1>3. Cardinality(Lower(a)) \in Nat BY <1>2, FS_CardinalityType, Zenon
<1>4. QED BY <1>3, SourceRank, SMT DEF Rank

THEOREM Rebound ==
 ASSUME IsFiniteSet(Family), Family \subseteq Nat, t.next \in Nat, NEW a \in Family, "host" \in DOMAIN t.obj[a]
 PROVE Host(a) = IF a=id THEN NoHost ELSE New(t.obj[a].host)
<1>1. \A i,j \in Family : New(i)=New(j) => i=j BY Injective
<1>2. (CHOOSE i \in Family : New(i)=New(a))=a BY <1>1, Zenon
<1>3. New(a) \in {New(i): i \in Family} BY Zenon
<1>4. Transfer.objects[New(a)] = Transfer.rows[CHOOSE i \in Family : New(i)=New(a)]
 BY <1>3, Isa DEF Transfer, New, Family
<1>5. Transfer.rows[a].host = IF a=id THEN NoHost ELSE New(t.obj[a].host)
 BY Isa DEF Transfer, Family, New
<1>6. QED BY <1>2, <1>4, <1>5, Zenon DEF Host

THEOREM EdgeEquivalence ==
 ASSUME IsFiniteSet(Family), Family \subseteq Nat, t.next \in Nat,
        NEW a \in Family, NEW b \in Family, a#id, "host" \in DOMAIN t.obj[a], t.obj[a].host \in Family
 PROVE (Host(a)=New(b)) <=> (t.obj[a].host=b)
 BY Rebound, Injective, Zenon
(* p lists a candidate chain child first. k edges may have any finite length. *)
THEOREM PathEquivalence ==
 ASSUME IsFiniteSet(Family), Family \subseteq Nat, t.next \in Nat,
        NEW k \in Nat, NEW p \in [0..k -> Family],
        \A n \in 1..k : /\ p[n-1]#id
                         /\ "host" \in DOMAIN t.obj[p[n-1]]
                         /\ t.obj[p[n-1]].host \in Family
 PROVE (\A n \in 1..k : Host(p[n-1])=New(p[n])) <=>
       (\A n \in 1..k : t.obj[p[n-1]].host=p[n])
<1>1. \A n \in 1..k : (Host(p[n-1])=New(p[n])) <=> (t.obj[p[n-1]].host=p[n])
  <2>1. SUFFICES ASSUME NEW n \in 1..k
                 PROVE (Host(p[n-1])=New(p[n])) <=> (t.obj[p[n-1]].host=p[n]) BY Zenon
  <2>2. n \in 0..k /\ n-1 \in 0..k BY SMT
  <2>3. p[n-1] \in Family /\ p[n] \in Family BY <2>2, Zenon
  <2>4. QED BY <2>3, EdgeEquivalence, Zenon
<1>2. QED BY <1>1, Zenon
=============================================================================
