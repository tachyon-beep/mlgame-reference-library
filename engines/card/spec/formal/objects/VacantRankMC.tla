---------------------------- MODULE VacantRankMC ----------------------------
EXTENDS Section6

(* Compare CR 4.6.9c and 6.2.3 on the same position ledger. *)
VARIABLES layout, stage, occupiedByRunner
vars == <<layout, stage, occupiedByRunner>>
StartLayout ==
    [orders |-> [HQ |-> <<"inner","outer">>, Archives |-> <<"other">>],
     slots |-> [p \in {"inner","outer","other"} |->
        [server |-> IF p="other" THEN "Archives" ELSE "HQ",
         ice |-> CASE p="inner" -> 1 [] p="outer" -> 2 [] OTHER -> 3,
         retained |-> FALSE, reservation |-> 0]],
     used |-> {"inner","outer","other"}]

Init == layout=StartLayout /\ stage="Before" /\ occupiedByRunner \in BOOLEAN
WithoutInner(l) ==
    [l EXCEPT !.orders["HQ"] = <<"outer">>,
              !.slots=[p \in DOMAIN l.slots \ {"inner"} |-> l.slots[p]]]

Depart ==
    /\ stage="Before"
    /\ layout'=[layout EXCEPT !.slots["inner"].ice=0]
    /\ VacatePosition6(layout,layout',"inner",TRUE)
    /\ stage'="Departed" /\ UNCHANGED occupiedByRunner
Cleanup ==
    /\ stage="Departed"
    /\ layout'=IF occupiedByRunner THEN [layout EXCEPT !.slots["inner"].retained=TRUE]
                                    ELSE WithoutInner(layout)
    /\ PositionCleanup6(layout,layout',IF occupiedByRunner THEN "inner" ELSE "None","10.3.1i")
    /\ stage'="AfterCleanup" /\ UNCHANGED occupiedByRunner
Leave ==
    /\ stage="AfterCleanup" /\ occupiedByRunner
    /\ layout'=WithoutInner(layout)
    /\ ReleaseDepartedRunnerPosition6(layout,layout',"inner","None")
    /\ stage'="Left" /\ UNCHANGED occupiedByRunner
Done == stage="Left" \/ (stage="AfterCleanup" /\ ~occupiedByRunner)
Move == Depart \/ Cleanup \/ Leave
Next == Move \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)
IceOrder(server) ==
    LET occupied == SelectSeq(layout.orders[server], LAMBDA p: layout.slots[p].ice # 0)
    IN [i \in 1..Len(occupied) |-> layout.slots[occupied[i]].ice]
ByIce == SameIcePosition4(IceOrder("HQ"),2,IceOrder("Archives"),3)
ByPosition == SamePosition6(layout,"outer","other")
Ranks ==
    /\ PositionLayoutValid6(layout,IF stage="Before" THEN {1,2,3} ELSE {2,3})
    /\ ByIce = (stage # "Before")
    /\ ByPosition = Done
    /\ (ByIce # ByPosition) = (stage="Departed" \/ (stage="AfterCleanup" /\ occupiedByRunner))
Terminates == <>Done
=============================================================================
