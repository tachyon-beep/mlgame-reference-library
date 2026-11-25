------------------------ MODULE TimingAlternativesMC -------------------------
EXTENDS Section9
VARIABLE alternate
(* F-003, after the single chosen HQ operation access has returned. Test
   normal §7.5.7 and expose the disputed event-inheritance premise. *)
BreachEvents ==
    LET policy == BreachPolicy7("CounterSurveillance",1)
        before == [OpenBreach7(5,"HQ","HQ",2,"Ability",9,{},policy)
                   EXCEPT !.step="7.5.7", !.active=TRUE, !.beginMet=TRUE,
                          !.choices= <<[object |-> 1,source |-> "Central"]>>]
        complete == [before EXCEPT !.step="Complete",!.active=FALSE,!.complete=TRUE,
                                    !.completionReason="Normal"]
        endEvents == {BreachEndEvent7(before)}
        replacementEvents == IF alternate THEN endEvents ELSE {}
    IN /\ BreachCentralChoices7(before)=1 /\ ~RandomLimitApplies7(before)
       /\ ~SelectionWithinPolicy7(policy,1) /\ BreachPolicyComplete7(policy,1,FALSE)
       /\ CompleteNormalBreach7(before,complete,TRUE,endEvents)
       /\ ~CompleteNormalBreach7(before,complete,TRUE,{})
       /\ Cardinality(replacementEvents)=(IF alternate THEN 1 ELSE 0)
(* F-006, one unbroken subroutine. Compare a fresh eligibility calculation
   to the persistent record of an already consumed prevention. *)
PreventedSelection ==
    LET e == [OpenEncounter6(5,9,2,FALSE,0,<<1>>) EXCEPT !.stage="Subroutines"]
        l == NewSubroutineLoop98(e,0,<<1>>,0)
        result == IF alternate THEN [l EXCEPT !.handled={1},!.prevented={1}] ELSE l
    IN /\ SubroutineLoopMatches98(result,e) /\ NextEncounterSub6(e)=1
       /\ RemainingSubroutines98(result,e)=(IF alternate THEN {} ELSE {1})
       /\ e.broken={} /\ e.resolved={}
(* F-008. The initial installation has resolved. A newly granted install
   subroutine lies physically before the older end-the-run subroutine. *)
NewEntry ==
    LET initial == OpenEncounter6(5,9,2,FALSE,0,<<1,2>>)
        physical == IF alternate THEN <<1,3,2>> ELSE <<1,2>>
        e == [initial EXCEPT !.order=physical,!.resolved={1}]
        l == [NewSubroutineLoop98(initial,0,<<1,2>>,1) EXCEPT !.handled={1},!.resolved={1}]
        receipt(order) == [tag |-> "CurrentSubroutineResolutionOrder",encounter |-> e.id,
            ice |-> e.ice, physicalOrder |-> e.order, broken |-> {}, handled |-> {1},
            initialOrder |-> l.initialOrder, street |-> l.street, order |-> order]
    IN /\ SubroutineLoopMatches98(l,e)
       /\ ResolutionOrderBound98(l,e,receipt(<<2>>))=~alternate
       /\ ResolutionOrderBound98(l,e,receipt(<<3,2>>))=alternate
       /\ ResolutionOrderBound98(l,e,receipt(<<2,3>>))=alternate
       /\ ~ResolutionOrderBound98(l,e,receipt(<<1,2>>))
TimingSpec == alternate \in BOOLEAN /\ [][UNCHANGED alternate]_alternate
=============================================================================
