------------------------- MODULE DeckSelectionProof -------------------------
EXTENDS Integers, Sequences, FiniteSets, WellFoundedInduction, TLAPS

(* Verbatim definitions from recovered Section7.tla:
   lines 189-191, 286-290, 322-336. *)
BreachChoiceObjects7(b) == {b.choices[i].object : i \in 1..Len(b.choices)}
BreachCentralChoices7(b) == Cardinality({i \in 1..Len(b.choices) : b.choices[i].source = "Central"})
RandomLimitApplies7(b) == b.kind \in {"HQ","R&D"} /\ b.policy.randomLimitEnabled

CorpZoneCards7(objects,zone) ==
    {id \in DOMAIN objects : objects[id].form = "Card" /\ objects[id].side = "Corp" /\ objects[id].zone = zone}
BreachRootCards7(b,objects) ==
    {id \in CorpZoneCards7(objects,"Play") :
       objects[id].area = "Root" /\ objects[id].server = b.server /\ objects[id].host = 0}

CentralQuotaAvailable7(b) == ~RandomLimitApplies7(b) \/ BreachCentralChoices7(b) < b.randomLimit
DeckCandidate7(deck,excluded,showingOff) ==
    LET eligible == {i \in 1..Len(deck) : deck[i] \notin excluded}
    IN IF eligible = {} THEN {}
       ELSE {deck[CHOOSE i \in eligible : \A j \in eligible : IF showingOff THEN i >= j ELSE i <= j]}
BreachCandidatesDirection7(b,m,objects,deck,prohibited,showingOff) ==
    LET excluded == prohibited \cup BreachChoiceObjects7(b) \cup m.deniedRoots
        roots == (BreachRootCards7(b,objects) \cap m.admittedRoots) \ (excluded \cup m.deniedRoots \cup m.pendingRoots)
        central == IF ~CentralQuotaAvailable7(b) THEN {}
                   ELSE CASE b.kind = "HQ" -> CorpZoneCards7(objects,"CorpHand") \ excluded
                          [] b.kind = "Archives" -> CorpZoneCards7(objects,"CorpDiscard") \ excluded
                          [] b.kind = "R&D" -> DeckCandidate7(deck,excluded,showingOff)
                          [] OTHER -> {}
    IN IF b.active /\ ~b.complete THEN [roots |-> roots,central |-> central]
       ELSE [roots |-> {},central |-> {}]

AtMostOne(S) == \A x,y \in S : x = y

THEOREM DeckCandidateBound ==
    ASSUME NEW deck, NEW excluded, NEW showingOff
    PROVE AtMostOne(DeckCandidate7(deck,excluded,showingOff))
    BY Zenon DEF DeckCandidate7, AtMostOne

THEOREM RDCentralBound ==
    ASSUME NEW b, NEW m, NEW objects, NEW deck, NEW prohibited, NEW showingOff,
           b.kind = "R&D"
    PROVE AtMostOne(BreachCandidatesDirection7(b,m,objects,deck,prohibited,showingOff).central)
<1> DEFINE blocked == prohibited \cup BreachChoiceObjects7(b) \cup m.deniedRoots
<1>1. AtMostOne(DeckCandidate7(deck,blocked,showingOff)) BY DeckCandidateBound
<1>2. AtMostOne({}) BY Zenon DEF AtMostOne
<1>3. QED BY <1>1, <1>2, Zenon DEF BreachCandidatesDirection7

THEOREM LeastMember ==
    ASSUME NEW S, S \subseteq Nat, S # {}
    PROVE \E m \in S : \A k \in S : m <= k
<1>1. PICK m \in S : \A k \in S : <<k,m>> \notin OpToRel(<,Nat)
  BY WFMin, NatLessThanWellFounded, Zenon
<1>2. \A k \in S : ~(k < m)
  BY <1>1, Zenon DEF OpToRel
<1>3. \A k \in S : m <= k
  <2>1. SUFFICES ASSUME NEW k \in S PROVE m <= k BY Zenon
  <2>2. k \in Nat /\ m \in Nat /\ ~(k < m) BY <2>1, <1>1, <1>2, Zenon
  <2>3. QED BY ONLY <2>2, SMT
<1>4. QED BY <1>1, <1>3, Zenon

THEOREM EligibleExtrema ==
    ASSUME NEW n \in Nat, NEW positions, positions \subseteq 1..n, positions # {},
           NEW reverse \in BOOLEAN
    PROVE \E i \in positions : \A j \in positions : IF reverse THEN i >= j ELSE i <= j
<1>1. PICK x \in positions : TRUE BY Zenon
<1>2. CASE ~reverse
  <2> DEFINE P(k) == k \in positions
  <2>1. x \in Nat /\ P(x) BY <1>1, SMT DEF P
  <2>2. PICK m \in Nat : P(m) /\ \A k \in 0..(m-1) : ~P(k)
    <3> DEFINE candidates == {k \in Nat : P(k)}
    <3>1. candidates \subseteq Nat /\ candidates # {}
      BY <2>1, Zenon DEF candidates
    <3>2. PICK t \in candidates : \A k \in candidates : t <= k
      BY <3>1, LeastMember, Zenon
    <3>3. \A k \in 0..(t-1) : ~P(k)
      BY <3>2, SMT DEF candidates
    <3>4. QED BY <3>2, <3>3, Zenon DEF candidates
  <2>3. \A j \in positions : m <= j BY <2>2, SMT DEF P
  <2>4. QED BY <1>2, <2>2, <2>3, Zenon DEF P
<1>3. CASE reverse
  <2> DEFINE P(k) == n-k \in positions
  <2>1. n-x \in Nat /\ P(n-x) BY <1>1, SMT DEF P
  <2>2. PICK m \in Nat : P(m) /\ \A k \in 0..(m-1) : ~P(k)
    <3> DEFINE candidates == {k \in Nat : P(k)}
    <3>1. candidates \subseteq Nat /\ candidates # {}
      BY <2>1, Zenon DEF candidates
    <3>2. PICK t \in candidates : \A k \in candidates : t <= k
      BY <3>1, LeastMember, Zenon
    <3>3. \A k \in 0..(t-1) : ~P(k)
      BY <3>2, SMT DEF candidates
    <3>4. QED BY <3>2, <3>3, Zenon DEF candidates
  <2>3. \A j \in positions : n-m >= j
    <3>1. SUFFICES ASSUME NEW j \in positions, ~(n-m >= j) PROVE FALSE BY Zenon
    <3>2. n-j \in 0..(m-1) /\ P(n-j) BY <3>1, <2>2, SMT DEF P
    <3>3. QED BY <2>2, <3>2, Zenon
  <2>4. QED BY <1>3, <2>2, <2>3, Zenon DEF P
<1>4. QED BY <1>2, <1>3, Zenon

THEOREM DeckCandidatePosition ==
    ASSUME NEW deck, Len(deck) \in Nat, NEW excluded, NEW reverse \in BOOLEAN
    PROVE LET positions == {i \in 1..Len(deck) : deck[i] \notin excluded}
          IN IF positions = {} THEN DeckCandidate7(deck,excluded,reverse) = {}
             ELSE \E i \in positions :
                     /\ DeckCandidate7(deck,excluded,reverse) = {deck[i]}
                     /\ \A j \in positions : IF reverse THEN i >= j ELSE i <= j
<1> DEFINE pos == {i \in 1..Len(deck) : deck[i] \notin excluded}
           extreme(i) == \A j \in pos : IF reverse THEN i >= j ELSE i <= j
           chosen == CHOOSE i \in pos : extreme(i)
<1>1. CASE pos = {}
  BY <1>1, Zenon DEF pos, DeckCandidate7
<1>2. CASE pos # {}
  <2>1. pos \subseteq 1..Len(deck) BY Zenon DEF pos
  <2>2. \E i \in pos : extreme(i) BY <1>2, <2>1, EligibleExtrema, Zenon DEF extreme
  <2>3. chosen \in pos /\ extreme(chosen) BY <2>2, Zenon DEF chosen
  <2>4. DeckCandidate7(deck,excluded,reverse) = {deck[chosen]}
    BY <1>2, Zenon DEF pos, chosen, extreme, DeckCandidate7
  <2>5. QED BY <1>2, <2>3, <2>4, Zenon DEF pos, extreme
<1>3. QED BY <1>1, <1>2, Zenon
=============================================================================
