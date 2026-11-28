-------------------------- MODULE PlacementMenuMC --------------------------
EXTENDS Section6
CONSTANT Mutation
VARIABLE size
Sizes == 0..4
BeforeOrder == SubSeq(<<"a","b","c","d">>,1,size)
Positions == SetupRange(BeforeOrder)
ObjectRow(kind,host,area) ==
    [form |-> "Card",kind |-> kind,installed |-> TRUE,host |-> host,
     zone |-> "Play",area |-> area]
Objects ==
    [id \in (1..size) \cup {10,11} |->
       CASE id=10 -> ObjectRow("Asset",0,"Root")
         [] id=11 -> ObjectRow("Ice",10,"Host")
         [] OTHER -> ObjectRow("Ice",0,"Protecting")]
Layout ==
    [slots |-> [p \in Positions |-> [server |-> "HQ",ice |-> PositionIndex6(BeforeOrder,p),reservation |-> 0,retained |-> FALSE]],
     orders |-> [HQ |-> BeforeOrder],used |-> Positions]
Allowed(gap) ==
    PositionGapAllowed6(BeforeOrder,"Any","None",gap,0)
    /\ ~(Mutation="OmitInterior" /\ gap>0 /\ gap<size)
Menu == {gap \in (-1)..(size+1) : Allowed(gap)}
Prepared(gap) ==
    [Layout EXCEPT !.orders["HQ"]=InsertPositionSequence6(@,"fresh",gap),
       !.slots=[p \in DOMAIN @ \cup {"fresh"} |-> IF p="fresh"
               THEN [server |-> "HQ",ice |-> 0,reservation |-> 30,retained |-> FALSE]
               ELSE @[p]], !.used=@ \cup {"fresh"}]
CardSet == IF Mutation="CountHosted" THEN (1..size) \cup {11}
           ELSE ProtectingIceForPositions6(Objects)
HostedIceHasNoPosition ==
    CardSet = 1..size /\ PositionLayoutValid6(Layout,CardSet)
AllGaps ==
    /\ Menu=0..size
    /\ \A gap \in Menu :
       LET after == Prepared(gap)
           row == after.orders["HQ"]
       IN /\ DeclareIcePosition6(Layout,after,"fresh","HQ",gap,"Any","None",
                                 [gap |-> 0,server |-> "HQ"],30,"8.5.16b")
          /\ Len(row)=size+1 /\ row[gap+1]="fresh"
          /\ \A i \in 1..size: row[IF i<=gap THEN i ELSE i+1]=BeforeOrder[i]
Spec == size \in Sizes /\ [][UNCHANGED size]_size
=============================================================================
