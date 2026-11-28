--------------------------- MODULE DescendantsProof ---------------------------
EXTENDS FiniteSetTheorems, WellFoundedInduction, TLAPS
CONSTANTS t,id
Children(t, id) == {i \in DOMAIN t.obj : t.obj[i].host = id}
U == DOMAIN t.obj
C(f) == UNION {Children(t, i) : i \in f}
NextF(f,v) == C(f) \ v
NextV(f,v) == v \cup f
Seed == Children(t,id)
Closed(v) == C(v) \subseteq v
Reach == {i \in U : \A s \in SUBSET U : (Seed \subseteq s /\ Closed(s)) => i \in s}
Inv(f,v) == /\ (v \cup f) \subseteq Reach
            /\ Seed \subseteq (v \cup f)
            /\ C(v) \subseteq (v \cup f)
Rank(f,v) == 2*Cardinality(U \ v) + (IF f#{} /\ f \subseteq v THEN 1 ELSE 0)

THEOREM StepClosed ==
 \A f,v : C(f \cup v)=C(f) \cup C(v)
 BY Zenon DEF C

THEOREM LeastClosed ==
 /\ Seed \subseteq Reach /\ Reach \subseteq U /\ Closed(Reach)
<1>1. Seed \subseteq U BY Zenon DEF Seed, Children,U
<1>2. Seed \subseteq Reach BY <1>1, Zenon DEF Reach
<1>3. Reach \subseteq U BY DEF Reach
<1>4. C(Reach) \subseteq U BY Zenon DEF C, Children,U
<1>5. Closed(Reach)
  <2>1. SUFFICES ASSUME NEW i \in C(Reach) PROVE i \in Reach BY Zenon DEF Closed
  <2>2. PICK p \in Reach : i \in Children(t,p) BY <2>1, Zenon DEF C
  <2>3. \A s \in SUBSET U : (Seed \subseteq s /\ Closed(s)) => i \in s
    <3>1. SUFFICES ASSUME NEW s \in SUBSET U, Seed \subseteq s, Closed(s)
                  PROVE i \in s BY Zenon
    <3>2. p \in s BY <2>2, <3>1, Zenon DEF Reach
    <3>3. QED BY <2>2, <3>1, <3>2, Zenon DEF Closed,C
  <2>4. QED BY <2>1, <1>4, <2>3, Zenon DEF Reach
<1>6. QED BY <1>2,<1>3,<1>5

THEOREM Start == Inv(Seed,{})
 BY LeastClosed, Zenon DEF Inv,C

THEOREM StepInvariant ==
 ASSUME NEW f, NEW v, Inv(f,v)
 PROVE Inv(NextF(f,v),NextV(f,v))
<1>1. C(f) \subseteq C(Reach) BY Zenon DEF Inv,C
<1>2. C(f) \subseteq Reach BY <1>1, LeastClosed, Zenon DEF Closed
<1>3. v \cup f \subseteq NextV(f,v) \cup NextF(f,v) BY Zenon DEF NextV
<1>4. C(f) \subseteq NextV(f,v) \cup NextF(f,v) BY Zenon DEF NextF,NextV
<1>5. C(NextV(f,v))=C(v) \cup C(f) BY StepClosed DEF NextV
<1>6. C(NextV(f,v)) \subseteq NextV(f,v) \cup NextF(f,v) BY <1>3,<1>4,<1>5,Zenon DEF Inv
<1>7. QED BY <1>2,<1>3,<1>6,Zenon DEF Inv,NextF,NextV

THEOREM Stop ==
 ASSUME NEW v, Inv({},v)
 PROVE v=Reach
<1>1. v \subseteq Reach /\ Seed \subseteq v /\ Closed(v) BY Zenon DEF Inv,Closed
<1>2. v \subseteq U BY <1>1, LeastClosed, Zenon
<1>3. QED BY <1>1, <1>2, Zenon DEF Reach

THEOREM Descent ==
 ASSUME IsFiniteSet(U), NEW f, NEW v, f \subseteq U, v \subseteq U, f#{}
 PROVE Rank(NextF(f,v),NextV(f,v)) < Rank(f,v) /\ Rank(f,v) \in Nat
<1>1. U \ v \subseteq U BY Zenon
<1>2. IsFiniteSet(U \ v) BY <1>1, FS_Subset, Zenon
<1>3. (U \ NextV(f,v)) \subseteq (U \ v) BY Zenon DEF NextV
<1>4. IsFiniteSet(U \ NextV(f,v)) /\ Cardinality(U \ NextV(f,v)) <= Cardinality(U \ v)
  BY <1>2, <1>3, FS_Subset, Zenon
<1>5. Cardinality(U \ NextV(f,v)) \in Nat /\ Cardinality(U \ v) \in Nat
  BY <1>2, <1>4, FS_CardinalityType, Zenon
<1>6. CASE f \subseteq v
  <2>1. NextV(f,v)=v /\ (NextF(f,v) \cap v)={} BY <1>6, Zenon DEF NextV,NextF
  <2>2. ~(NextF(f,v)#{} /\ NextF(f,v) \subseteq NextV(f,v)) BY <2>1, Zenon
  <2>3. QED BY <1>6, <2>1, <2>2, <1>5, SMT DEF Rank
<1>7. CASE ~(f \subseteq v)
  <2>1. (U \ NextV(f,v)) # (U \ v) BY <1>7, Zenon DEF NextV
  <2>2. Cardinality(U \ NextV(f,v)) # Cardinality(U \ v)
    BY <2>1, <1>2, <1>3, FS_Subset, Zenon
  <2>3. QED BY <2>2, <1>4, <1>5, SMT DEF Rank
<1>8. QED BY <1>6,<1>7, Zenon

SourceBody(recur(_,_),frontier,visited) ==
    IF frontier = {} THEN visited
    ELSE LET next == (UNION {Children(t, i) : i \in frontier}) \ visited
         IN recur(next, visited \cup frontier)

Solution(f,v) == Reach
THEOREM InvariantSolution ==
 \A f,v \in SUBSET U : Inv(f,v) => Solution(f,v)=SourceBody(Solution,f,v)
 BY Stop,Zenon DEF Solution,SourceBody

THEOREM ResultOfEquations ==
 ASSUME IsFiniteSet(U), NEW recur(_,_),
        \A f,v \in SUBSET U : Inv(f,v) => recur(f,v)=SourceBody(recur,f,v)
 PROVE recur(Seed,{})=Reach
<1> DEFINE P(f,v) == recur(f,v)=Reach
<1>20. Reach \subseteq U BY LeastClosed
<1>23. Inv({},Reach) BY LeastClosed,Zenon DEF Inv,Closed
<1>21. P({},Reach) BY <1>20,<1>23,Zenon DEF SourceBody,P
<1>22. \A f,v \in SUBSET U : (f#{} /\ Inv(f,v) /\ P(NextF(f,v),NextV(f,v))) => P(f,v)
 BY Zenon DEF P,NextF,NextV,C,SourceBody
<1> DEFINE Good(n) == \A f,v \in SUBSET U : (Rank(f,v)=n /\ Inv(f,v)) => P(f,v)
<1>1. \A n \in Nat : (\A m \in 0..(n-1) : Good(m)) => Good(n)
  <2>1. SUFFICES ASSUME NEW n \in Nat, \A m \in 0..(n-1) : Good(m),
     NEW f \in SUBSET U, NEW v \in SUBSET U, Rank(f,v)=n, Inv(f,v)
     PROVE P(f,v) BY Zenon DEF Good
  <2>2. CASE f={} 
    <3>1. v=Reach BY <2>1,<2>2,Stop,Zenon
    <3>2. QED BY <1>21,<3>1,<2>2,Zenon
  <2>3. CASE f#{}
    <3>1. NextF(f,v) \subseteq U /\ NextV(f,v) \subseteq U BY Zenon DEF NextF,NextV,C,Children,U
    <3>2. Inv(NextF(f,v),NextV(f,v)) BY <2>1,StepInvariant, Zenon
    <3>3. Rank(NextF(f,v),NextV(f,v)) < Rank(f,v) BY <2>3,Descent,Zenon
    <3>4. (U \ NextV(f,v)) \subseteq U BY Zenon
    <3>5. IsFiniteSet(U \ NextV(f,v)) BY <3>4,FS_Subset,Zenon
    <3>6. Cardinality(U \ NextV(f,v)) \in Nat BY <3>5,FS_CardinalityType,Zenon
    <3>7. Rank(NextF(f,v),NextV(f,v)) \in Nat BY <3>6,SMT DEF Rank
    <3>8. Rank(NextF(f,v),NextV(f,v)) \in 0..(n-1) BY <2>1,<3>3,<3>7, SMT
    <3>11. Good(Rank(NextF(f,v),NextV(f,v))) BY <2>1,<3>8,Zenon
    <3>9. P(NextF(f,v),NextV(f,v)) BY ONLY <3>11,<3>2,<3>1,Zenon DEF Good
    <3>10. QED BY <1>22,<2>1,<2>3,<3>9,Zenon
  <2>4. QED BY <2>2,<2>3,Zenon
<1>2. \A n \in Nat : Good(n)
  <2> DEFINE Bad == {n \in Nat : ~Good(n)}
  <2>1. SUFFICES ASSUME Bad#{} PROVE FALSE BY Zenon DEF Bad
  <2>2. Bad \subseteq Nat BY DEF Bad
  <2>3. PICK m \in Bad : \A k \in Bad : <<k,m>> \notin OpToRel(<,Nat)
    BY <2>1,<2>2,WFMin,NatLessThanWellFounded,Zenon
  <2>4. m \in Nat /\ ~Good(m) BY <2>3,Zenon DEF Bad
  <2>5. \A k \in Bad : ~(k<m) BY <2>3,Zenon DEF OpToRel
  <2>6. \A k \in 0..(m-1) : Good(k)
    <3>1. SUFFICES ASSUME NEW k \in 0..(m-1) PROVE Good(k) BY Zenon
    <3>2. k \in Nat /\ k<m BY <3>1,<2>4,SMT
    <3>3. QED BY <3>2,<2>5,Zenon DEF Bad
  <2>7. QED BY <2>4,<2>6,<1>1,Zenon
<1>3. IsFiniteSet(U \ {}) BY FS_Subset,Zenon
<1>4. Cardinality(U \ {}) \in Nat BY <1>3,FS_CardinalityType,Zenon
<1>5. Rank(Seed,{}) \in Nat BY <1>4,SMT DEF Rank
<1>6. Seed \subseteq U BY LeastClosed,Zenon
<1>7. QED BY <1>2,<1>5,<1>6,Start,Zenon DEF Good,P

===============================================================================
