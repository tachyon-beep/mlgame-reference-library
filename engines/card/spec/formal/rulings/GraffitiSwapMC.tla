--------------------------- MODULE GraffitiSwapMC --------------------------
EXTENDS Section1RuntimeMC

CONSTANT Interpretation
VARIABLE moved
swapVars == <<mcvars,moved>>
Rule10 == INSTANCE Section10

Graffiti == "political_graffiti"
CorpAgenda == 1
RunnerAgenda == 2
Conversion == 3
OrdinaryCounter == 4
RunnerTag == 5
Incoming == 6
MovedConversion == 7
MovedOrdinaryCounter == 8
Outgoing == 9
RestoredEvent == 10
GraffitiCardData == [card \in DOMAIN Data \cup {Graffiti} |->
    IF card = Graffiti
    THEN [owner |-> "Runner", side |-> "Runner", kind |-> "Event",
          name |-> "Political Graffiti", recurring |-> 0]
    ELSE Data[card]]
Board == WithObjects([id \in 1..5 |->
    CASE id = CorpAgenda ->
           [Card("agenda","CorpScore",FALSE,"Up",NoHost)
            EXCEPT !.agendaPoints = 2, !.loc = "CorpSlot"]
      [] id = RunnerAgenda ->
           [Card("agenda2","RunnerScore",FALSE,"Up",NoHost)
            EXCEPT !.agendaPoints = 1, !.loc = "RunnerSlot"]
      [] id = Conversion ->
           [Token("Condition","CorpScore",CorpAgenda,"Runner",FALSE) EXCEPT !.card = Graffiti]
      [] id = OrdinaryCounter -> Token("Agenda","CorpScore",CorpAgenda,"Corp",FALSE)
      [] OTHER -> Token("Tag","RunnerTags",NoHost,"Runner",FALSE)])

GraffitiRows(board) == {id \in DOMAIN board.obj : board.obj[id].card = Graffiti}
GraffitiActiveOn(board,host) ==
    \E id \in GraffitiRows(board) :
        /\ board.obj[id].kind = "Condition" /\ board.obj[id].host = host
        /\ Active(board,id)
Score(board,player) ==
    LET scores == CardsIn(board,ScoreArea(player))
    IN Points(board,player) - Cardinality({id \in scores : GraffitiActiveOn(board,id)})

SwapFamilies(board) ==
    LET a == board.obj[CorpAgenda]
        b == board.obj[RunnerAgenda]
        first == Relocate(board,CorpAgenda,b.zone,b.loc,FALSE,"Corp").state
    IN Relocate(first,RunnerAgenda,a.zone,a.loc,FALSE,"Corp").state

ConversionRecord == [mode |-> "Counter", card |-> Graffiti, createdBy |-> 1,
                      owner |-> "Runner", gained |-> [kind |-> "Condition"]]
Printed == [kind |-> "Event"]
ExitPlan(before,after) ==
    Rule10!ConversionExitPlan101(ConversionRecord,Printed,before.obj[Conversion].zone,
                                 after.obj[MovedConversion].zone,"Swap")
ResolveLifetime(before,after) ==
    IF Interpretation = "KeepConversion" THEN after
    ELSE LET plan == ExitPlan(before,after)
             restored == [after EXCEPT !.obj[MovedConversion].form = "Card",
                                       !.obj[MovedConversion].kind = plan.properties.kind]
         IN TrashOne(restored,MovedConversion)

SwapInit ==
    /\ Interpretation \in {"KeepConversion","ExpireConversion"}
    /\ pc = 0 /\ caseNo = 0 /\ s = Board /\ moved = Board
ApplySwap ==
    /\ pc = 0
    /\ moved' = SwapFamilies(s) /\ s' = ResolveLifetime(s,moved')
    /\ pc' = 1 /\ UNCHANGED caseNo
SwapNext == ApplySwap \/ (pc = 1 /\ UNCHANGED swapVars)
SwapSpec == SwapInit /\ [][SwapNext]_swapVars /\ WF_swapVars(ApplySwap)
SwapComplete == <>(pc = 1)

SourceFacts ==
    pc = 0 =>
        /\ PlayerCounters(s,"Runner","Tag") = 1
        /\ GraffitiRows(s) = {Conversion}
        /\ Owner(s,Conversion) = "Runner" /\ Controller(s,Conversion) = "Corp"
        /\ Controller(s,CorpAgenda) = "Corp" /\ GraffitiActiveOn(s,CorpAgenda)
        /\ Points(s,"Corp") = 2 /\ Score(s,"Corp") = 1 /\ Score(s,"Runner") = 1

FamilyMovement ==
    pc = 1 =>
        /\ DOMAIN moved.obj = {RunnerTag,Incoming,MovedConversion,MovedOrdinaryCounter,Outgoing}
        /\ moved.pendingTrash = {} /\ DOMAIN moved.past = 1..4
        /\ moved.obj[Incoming].card = Board.obj[CorpAgenda].card
        /\ moved.obj[Outgoing].card = Board.obj[RunnerAgenda].card
        /\ moved.obj[Incoming].zone = "RunnerScore" /\ moved.obj[Incoming].loc = "RunnerSlot"
        /\ moved.obj[Outgoing].zone = "CorpScore" /\ moved.obj[Outgoing].loc = "CorpSlot"
        /\ GraffitiRows(moved) = {MovedConversion}
        /\ \A id \in {MovedConversion,MovedOrdinaryCounter} :
             /\ moved.obj[id].zone = "RunnerScore" /\ moved.obj[id].host = Incoming
        /\ moved.obj[MovedOrdinaryCounter].kind = "Agenda"
        /\ \A id \in {Incoming,Outgoing,MovedOrdinaryCounter,RunnerTag} : s.obj[id] = moved.obj[id]
        /\ s.pendingTrash = {}
        /\ Controller(s,Incoming) = "Runner" /\ Controller(s,Outgoing) = "Corp"
        /\ Controller(s,MovedOrdinaryCounter) = "Runner"

PhysicalOutcome ==
    pc = 1 =>
      IF Interpretation = "KeepConversion" THEN
           /\ GraffitiRows(s) = {MovedConversion} /\ s.obj[MovedConversion].form = "Counter"
           /\ s.obj[MovedConversion].kind = "Condition" /\ GraffitiActiveOn(s,Incoming)
           /\ Owner(s,MovedConversion) = "Runner" /\ Controller(s,MovedConversion) = "Runner"
           /\ s.obj[MovedConversion].zone = "RunnerScore"
      ELSE /\ ~ExitPlan(Board,moved).converted /\ ExitPlan(Board,moved).trashImmediately
           /\ ~Live(s,MovedConversion) /\ GraffitiRows(s) = {RestoredEvent}
           /\ s.obj[RestoredEvent].form = "Card" /\ s.obj[RestoredEvent].kind = "Event"
           /\ s.obj[RestoredEvent].zone = "RunnerDiscard" /\ s.obj[RestoredEvent].host = NoHost
           /\ Owner(s,RestoredEvent) = "Runner" /\ Controller(s,RestoredEvent) = "Runner"
           /\ ~GraffitiActiveOn(s,Incoming)

ScoreOutcome ==
    pc = 1 =>
        /\ Points(s,"Runner") = 2 /\ Score(s,"Corp") = 1
        /\ Score(s,"Runner") = IF Interpretation = "KeepConversion" THEN 1 ELSE 2
=============================================================================
