------------------------ MODULE DiscountSplitProof ------------------------
EXTENDS Integers, Sequences, TLAPS
CONSTANT TailSum(_,_)
SumMap(f) ==
    LET Add(S) == IF S = {} THEN 0
                  ELSE LET x == CHOOSE y \in S : TRUE
                       IN f[x] + (IF S \ {x} = {} THEN 0 ELSE TailSum(f,S \ {x}))
    IN Add(DOMAIN f)

SeqSum(s) == SumMap([i \in 1..Len(s) |-> s[i]])
MaxOf(a, b) == IF a >= b THEN a ELSE b
ModifiedCost(base, increases, reductions) ==
    MaxOf(0, base + SeqSum(increases) - SeqSum(reductions))
TotalDiscountSplit(total, installReduction, rezReduction) ==
    /\ total \in Nat
    /\ installReduction \in Nat
    /\ rezReduction \in Nat
    /\ installReduction + rezReduction = total

THEOREM EmptySum == SeqSum(<<>>) = 0
<1>1. Len(<<>>) = 0 BY Zenon
<1>2. 1..Len(<<>>) = {} BY SMT, <1>1
<1> QED BY <1>2 DEF SeqSum, SumMap

THEOREM OneSum ==
    ASSUME NEW n \in Nat
    PROVE SeqSum(<<n>>) = n
<1> DEFINE f == [i \in 1..Len(<<n>>) |-> <<n>>[i]]
<1>1. Len(<<n>>) = 1 /\ <<n>>[1] = n BY Zenon
<1>2. 1..Len(<<n>>) = {1} BY SMT, <1>1
<1>3. DOMAIN f = {1} /\ f[1] = n BY <1>1,<1>2 DEF f
<1>4. (CHOOSE y \in DOMAIN f : TRUE) = 1 BY <1>3
<1>5. DOMAIN f \ {1} = {} BY <1>3
<1> QED BY SMT, <1>3,<1>4,<1>5 DEF SeqSum, SumMap, f

Charge(base, share) == ModifiedCost(base, <<>>, <<share>>)
Unused(base, share) == MaxOf(0, share - base)

THEOREM ChargeEquation ==
    ASSUME NEW b \in Nat, NEW s \in Nat
    PROVE Charge(b,s) = MaxOf(0, b-s)
BY EmptySum, OneSum DEF Charge, ModifiedCost

THEOREM SplitBalance ==
    ASSUME NEW i \in Nat, NEW r \in Nat, NEW d, NEW x, NEW y,
           TotalDiscountSplit(d,x,y)
    PROVE Charge(i,x) + Charge(r,y) =
          i + r - d + Unused(i,x) + Unused(r,y)
<1>1. x \in Nat /\ y \in Nat /\ d=x+y BY DEF TotalDiscountSplit
<1>2. Charge(i,x)=MaxOf(0,i-x) /\ Charge(r,y)=MaxOf(0,r-y)
    BY <1>1, ChargeEquation
<1> QED BY SMT, <1>1,<1>2 DEF Unused, MaxOf

THEOREM NoDoubleDiscount ==
    ASSUME NEW i \in Nat, NEW r \in Nat, NEW d, NEW x, NEW y,
           TotalDiscountSplit(d,x,y)
    PROVE Charge(i,x) + Charge(r,y) >= MaxOf(0, i + r - d)
BY SMT, ChargeEquation DEF TotalDiscountSplit, MaxOf

THEOREM CheapestAllocation ==
    ASSUME NEW i \in Nat, NEW r \in Nat, NEW d \in Nat
    PROVE \E x,y \in Nat : TotalDiscountSplit(d,x,y)
          /\ Charge(i,x) + Charge(r,y) = MaxOf(0, i + r - d)
<1> DEFINE x == IF d <= i THEN d ELSE i
<1>1. x \in Nat /\ d-x \in Nat /\ TotalDiscountSplit(d,x,d-x)
    BY SMT DEF x, TotalDiscountSplit
<1>2. Charge(i,x) + Charge(r,d-x) = MaxOf(0,i+r-d)
    BY SMT, <1>1, ChargeEquation DEF x, MaxOf
<1> QED BY <1>1, <1>2
=============================================================================
