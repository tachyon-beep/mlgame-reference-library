-------------------------- MODULE ArrangeReturnMC --------------------------
EXTENDS Section8
VARIABLE order
Pool == {1,2,3,4,5}
Suffix == <<6,7>>
Chosen == SubIds6(order)
Orders == UNION {[1..Cardinality(g) -> g] : g \in SUBSET Pool}
ValidOrder(o) == Len(o)=Cardinality(SubIds6(o))
SpecReturn == /\ order \in {o \in Orders : ValidOrder(o)}
              /\ [][UNCHANGED order]_order
\* The earlier effect can remove any subset of the original five-card group.
\* Each departed card has an already-issued successor in HQ. The unrelated
\* set-aside card belongs to another effect and must retain its transit.
OldIds == Chosen \cup {i+10 : i \in Pool \ Chosen} \cup {6,7,8}
Before == [id \in OldIds |->
    LET loc == IF id \in Chosen \cup {8} THEN "SetAside" ELSE id
        zone == CASE id \in Chosen \cup {8} -> "SetAside"
                  [] id \in {6,7} -> "CorpDeck" [] OTHER -> "CorpHand"
    IN [card |-> IF id>10 THEN id-10 ELSE id, form |-> "Card", side |-> "Corp",
        zone |-> zone, kind |-> "Asset", face |-> IF zone="SetAside" THEN "Down" ELSE "None",
        installed |-> FALSE, rezzed |-> FALSE, host |-> 0, marks |-> {}, loc |-> loc]]
Transits == [id \in Chosen \cup {8} |->
              SetAsideTransit4(id,"CorpDeck",id,IF id=8 THEN 99 ELSE 20,7,FALSE,FALSE)]
Start == [OpenDeckArrangement8(20,"Corp","Corp",5,7) EXCEPT
          !.stage="OtherEffects",!.originalIds=Pool,!.originalCount=5]
End == [Start EXCEPT !.stage="Complete", !.complete=TRUE]
Fresh == [id \in Chosen |-> id+20]
Returned == [i \in 1..Len(order) |-> Fresh[order[i]]]
After(face) == [id \in (OldIds \ Chosen) \cup SubIds6(Returned) |->
    IF id \in SubIds6(Returned) THEN
        [Before[id-20] EXCEPT !.zone="CorpDeck", !.face=face,
                !.loc = <<"Deck",20,PositionIndex6(order,id-20)>>]
    ELSE Before[id]]
Agrees(face,deck) == ReturnDeckArrangement8(Start,End,Before,After(face),Suffix,deck,
                         Transits,[i \in {8} |-> Transits[i]],order,Fresh,OldIds \cup Pool,TRUE)
Disposition ==
    /\ Agrees("Down",Returned \o Suffix)
    /\ Agrees("None",Returned \o Suffix) = (Chosen={})
    /\ ~Agrees("Down",Suffix \o Returned) \/ Chosen={}
    /\ \A i \in 1..Len(order) : After("None")[Returned[i]].card = Before[order[i]].card
=============================================================================
