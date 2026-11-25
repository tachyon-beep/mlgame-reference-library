---------------------------- MODULE ScoreHostMC ----------------------------
EXTENDS Section1RuntimeMC

VARIABLES tree, origin, destination
scoreVars == <<s, caseNo, pc, tree, origin, destination>>
OriginalIds == 1..5
Layouts == {p \in [OriginalIds -> 0..4] : \A i \in OriginalIds : p[i]<i}
AgendaIds == <<"A","B","C","D","E">>
ScoreCardData == [id \in DOMAIN Data \cup {AgendaIds[i] : i \in OriginalIds} |->
    IF id \in DOMAIN Data THEN Data[id] ELSE Data["agenda"]]
Board(p,z) == WithObjects([i \in OriginalIds |->
    IF p[i]=0 THEN [Card("agenda",z,FALSE,"Up",0) EXCEPT !.card=AgendaIds[i]]
    ELSE Token("Condition",z,p[i],"Corp",FALSE)])
Parent(i) == IF i=0 THEN 0 ELSE tree[i]
Branch == {i \in OriginalIds : 1 \in {i,Parent(i),Parent(Parent(i)),
                  Parent(Parent(Parent(i))),Parent(Parent(Parent(Parent(i))))}}
New(i) == 6 + Cardinality({j \in Branch : j<i})
BeginScore ==
    /\ caseNo=10 /\ pc=0 /\ origin \in ScoreZones /\ tree \in Layouts
    /\ destination \in (ScoreZones \ {origin}) \cup {"CorpHand"}
    /\ s=Board(tree,origin)
MoveHost ==
    /\ pc=0 /\ s'=Relocate(s,1,destination,"destination",FALSE,"Corp").state
    /\ pc'=1 /\ UNCHANGED <<caseNo,tree,origin,destination>>
ScoreNext == MoveHost \/ (pc=1 /\ UNCHANGED scoreVars)
TransferIntegrity ==
    pc=1 =>
    /\ \A i \in OriginalIds \ Branch : s.obj[i]=Board(tree,origin).obj[i]
    /\ IF destination \in ScoreZones
       THEN /\ DOMAIN s.obj=(OriginalIds \ Branch) \cup {New(i) : i \in Branch}
            /\ s.pendingTrash={} /\ DOMAIN s.past=Branch
            /\ \A i \in Branch :
                 /\ s.obj[New(i)].zone=destination
                 /\ s.obj[New(i)].host=IF i=1 THEN 0 ELSE New(tree[i])
                 /\ s.obj[New(i)].card=Board(tree,origin).obj[i].card
                 /\ s.obj[New(i)].kind=Board(tree,origin).obj[i].kind
       ELSE /\ DOMAIN s.obj=(OriginalIds \ {1}) \cup {6}
            /\ s.obj[6].zone=destination /\ s.pendingTrash=Branch \ {1}
            /\ \A i \in Branch \ {1} : s.obj[i]=Board(tree,origin).obj[i]
=============================================================================
