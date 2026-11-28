--------------------------- MODULE FullBreakProof ---------------------------
EXTENDS Integers,Sequences,FiniteSets,TLAPS

SubIds6(order) == {order[i] : i \in 1..Len(order)}
OpenEncounter6(id,ice,runId,forced,caller,order) ==
 [id |-> id,ice |-> ice,runId |-> runId,forced |-> forced,caller |-> caller,
  stage |-> "Begin",order |-> order,usedSubIds |-> SubIds6(order),
  brokenBy |-> [s \in SubIds6(order) |-> 0],broken |-> {},resolved |-> {},
  paidReached |-> FALSE,fullyBroken |-> FALSE,fullyBy |-> {},bypassed |-> FALSE,aborted |-> FALSE]
AllCurrentSubsBroken6(e) ==
    SubIds6(e.order) \subseteq e.broken /\ (Len(e.order) > 0 \/ e.paidReached)
WithFullyBreak6(e) ==
    IF ~e.fullyBroken /\ AllCurrentSubsBroken6(e)
    THEN [e EXCEPT !.fullyBroken = TRUE,
          !.fullyBy = IF Len(e.order) = 0 THEN {}
              ELSE LET sources == {e.brokenBy[s] : s \in SubIds6(e.order)}
                   IN IF Cardinality(sources) = 1 /\ 0 \notin sources THEN sources ELSE {}]
    ELSE e
NewFullyBreakEvents6(before,after) ==
    IF ~before.fullyBroken /\ after.fullyBroken
    THEN {[tag |-> "FullyBreak",encounterId |-> before.id,ice |-> before.ice,
           runId |-> before.runId,objects |-> after.fullyBy]}
    ELSE {}
BeginEncounterPaid6(before,after,beginReactionsAndCheckpointDrained,events) ==
    /\ before.stage = "BeginReactions" /\ ~before.aborted /\ beginReactionsAndCheckpointDrained
    /\ after = WithFullyBreak6([before EXCEPT !.stage = "Paid",!.paidReached = TRUE])
    /\ events = NewFullyBreakEvents6(before,after)
BypassEncounter6(before,after,actualAuthorizedBypass,events) ==
    /\ actualAuthorizedBypass /\ before.stage \in {"BeginReactions","Paid","Subroutines"} /\ ~before.aborted
    /\ after = [before EXCEPT !.stage = "Complete",!.bypassed = TRUE,!.aborted = TRUE]
    /\ events = {[tag |-> "Bypass",encounterId |-> before.id,ice |-> before.ice,runId |-> before.runId]}

UpdateEncounterSubs6(before,after,newOrder,actualSubroutineChange,events) ==
    LET ids == SubIds6(newOrder)
        gained == ids \ SubIds6(before.order)
        fresh == gained \ before.usedSubIds
        b == [s \in before.usedSubIds \cup fresh |->
                    IF s \in fresh THEN 0 ELSE before.brokenBy[s]]
    IN /\ actualSubroutineChange /\ before.stage \notin {"Begin","Complete"} /\ ~before.aborted
       /\ Cardinality(ids) = Len(newOrder) /\ gained = fresh
       /\ after = WithFullyBreak6([before EXCEPT !.order = newOrder,
              !.usedSubIds = @ \cup fresh,!.brokenBy = b])
       /\ events = NewFullyBreakEvents6(before,after)

EncounterFields(e) ==
    {"stage","paidReached","fullyBroken","fullyBy","aborted","bypassed","order","broken",
     "brokenBy","id","ice","runId"} \subseteq DOMAIN e

THEOREM EmptyIceAtWindow ==
    ASSUME NEW e, NEW out, NEW events, EncounterFields(e), e.order= <<>>,
           ~e.fullyBroken, BeginEncounterPaid6(e,out,TRUE,events)
    PROVE /\ out.paidReached /\ out.fullyBroken /\ out.fullyBy={}
          /\ events = {[tag |-> "FullyBreak",encounterId |-> e.id,ice |-> e.ice,
                        runId |-> e.runId,objects |-> {}]}
    BY SMT DEF EncounterFields,BeginEncounterPaid6,NewFullyBreakEvents6,
               WithFullyBreak6,AllCurrentSubsBroken6,SubIds6

THEOREM BypassPreservesEarlierBreak ==
    ASSUME NEW e, NEW out, NEW events, EncounterFields(e), BypassEncounter6(e,out,TRUE,events)
    PROVE /\ out.paidReached=e.paidReached /\ out.fullyBroken=e.fullyBroken
          /\ out.fullyBy=e.fullyBy /\ out.aborted /\ out.stage="Complete"
          /\ events = {[tag |-> "Bypass",encounterId |-> e.id,ice |-> e.ice,runId |-> e.runId]}
    BY SMT DEF EncounterFields,BypassEncounter6

THEOREM NoSecondFullBreak ==
    ASSUME NEW e, NEW out, e.fullyBroken
    PROVE /\ WithFullyBreak6(e)=e /\ NewFullyBreakEvents6(e,out)={}
    BY SMT DEF WithFullyBreak6,NewFullyBreakEvents6

THEOREM AddingSubsPreservesMilestone ==
    ASSUME NEW e, NEW out, NEW seq, NEW events, EncounterFields(e), "usedSubIds" \in DOMAIN e, e.fullyBroken,
           UpdateEncounterSubs6(e,out,seq,TRUE,events)
    PROVE out.fullyBroken /\ out.fullyBy=e.fullyBy /\ events={}
<1> DEFINE ids == SubIds6(seq)
           fresh == (ids \ SubIds6(e.order)) \ e.usedSubIds
           by == [s \in e.usedSubIds \cup fresh |-> IF s \in fresh THEN 0 ELSE e.brokenBy[s]]
           staged == [e EXCEPT !.order=seq, !.usedSubIds=@ \cup fresh, !.brokenBy=by]
<1>1. out=WithFullyBreak6(staged) /\ events=NewFullyBreakEvents6(e,out)
    BY DEF UpdateEncounterSubs6,staged,by,fresh,ids
<1>2. staged.fullyBroken /\ staged.fullyBy=e.fullyBy BY SMT DEF staged,EncounterFields
<1>3. WithFullyBreak6(staged)=staged BY <1>2 DEF WithFullyBreak6
<1>4. QED BY <1>1,<1>2,<1>3 DEF NewFullyBreakEvents6

THEOREM AttributeFirstBreak ==
    ASSUME NEW e, EncounterFields(e), ~e.fullyBroken, AllCurrentSubsBroken6(e), Len(e.order)>0
    PROVE LET sources == {e.brokenBy[s] : s \in SubIds6(e.order)}
              next == WithFullyBreak6(e)
          IN /\ next.fullyBroken
             /\ next.fullyBy = IF Cardinality(sources)=1 /\ 0 \notin sources THEN sources ELSE {}
    BY SMT DEF EncounterFields,WithFullyBreak6
=============================================================================
