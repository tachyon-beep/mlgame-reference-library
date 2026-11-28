----------------------------- MODULE JoinedStealMC ---------------------------
EXTENDS CentralStealCoverageMC

VARIABLE grant
joinedVars == <<finaleVars,grant>>

RemoteCommitDue == remote.cycle<4 /\ remote.stage="StealAgenda"
CentralCommitDue == remote.cycle=4 /\ central.stage="MoveScore"
EarlierObjectIds(events) ==
    UNION {{events[i].object,events[i].formerObject,events[i].card} : i \in 1..Len(events)}
DecisionToken(a,turn,price,tx) ==
    [turn |-> turn, run |-> a.runId, breach |-> a.breachId, access |-> a.id, incarnation |-> a.object,
     zone |-> a.sourceZone, price |-> price, tx |-> tx]
HasStealPayment(a,price) ==
    IF price=0 THEN TRUE
    ELSE LET tx == finale.payment
             cp == finale.costCheckpoint
         IN /\ finale.answer="Paid" /\ tx.access=a.id /\ tx.object=a.object /\ tx.player=Runner
            /\ tx.price=price /\ tx.before-price=tx.after /\ tx.after=board.pool[Runner]
            /\ cp.phase="Completed" /\ cp.caller=[kind |-> "StealAdditionalCost",access |-> a.id,object |-> a.object,player |-> Runner]

PhysicalCount(card,b,extras) ==
    LET seq == b.hand[Corp] \o b.deck[Corp] \o flow.discard \o flow.aside
    IN Cardinality({i \in 1..Len(seq) : seq[i]=card})
       + Cardinality({i \in DOMAIN extras : extras[i].card=card})
Allocated == DOMAIN LiveCentralObjects \cup EarlierObjectIds(remote.stealEvents) \cup DOMAIN CardFaces
CurrentDecision(a,price) ==
    DecisionToken(a,cursor.turn.id,price,IF price=0 THEN 0 ELSE finale.payment.id)
AllowsCommit(a,price,decision,successor) ==
    IF ~a.active \/ ~a.stealResolving \/ a.step#"7.2.3" THEN FALSE
    ELSE /\ StillAccessing7(a,LiveCentralObjects) /\ a.sourceZone=LiveCentralObjects[a.object].zone
         /\ LiveCentralObjects[a.object].kind="Agenda" /\ PhysicalCount(LiveCentralObjects[a.object].card,board,remote.objects)=1
         /\ decision=CurrentDecision(a,price) /\ HasStealPayment(a,price)
         /\ successor \in (Nat \ {0}) \ Allocated

CommitSteal ==
    LET a == remote.access
        objects == LiveCentralObjects
        o == objects[a.object]
        price == CurrentStealCost(a)
        successor == 200+o.card
        scored == [o EXCEPT !.zone="RunnerScore",!.loc="RunnerScore",!.face="Up",!.installed=FALSE,
                           !.rezzed=FALSE,!.host=0,!.marks={},!.area="None",!.server="None",!.serverKind="None"]
        extras == ObjectOverlay(RemoveKey(remote.objects,a.object),successor,scored)
        updatedBoard == CASE o.zone="CorpHand" -> [board EXCEPT !.hand[Corp]=RetainHand(@,{o.card})]
                          [] o.zone="CorpDeck" -> [board EXCEPT !.deck[Corp]=RetainHand(@,{o.card})]
                          [] OTHER -> board
        after == BoardObjects(updatedBoard,flow,central,extras)
        ended == [a EXCEPT !.active=FALSE,!.complete=TRUE,!.step="Complete",!.completionReason="Moved"]
        event == [tag |-> "AgendaStolen",actor |-> Runner,formerObject |-> a.object,object |-> successor,
                  card |-> o.card,accessId |-> a.id,turnId |-> cursor.turn.id]
        cp == NewCheckpoint103(IF RemoteCommitDue THEN RunId+7 ELSE 8105,<<"Steal",a.id>>,
                  IF RemoteCommitDue THEN successor ELSE 8106,{a.runId,a.breachId})
        authorized == AllowsCommit(a,price,grant,successor)
        moved == a.object \notin DOMAIN after /\ successor \in DOMAIN after /\ after[successor].card=o.card
                 /\ PhysicalCount(o.card,updatedBoard,extras)=1
        accepted == [remote EXCEPT !.access=ended,!.objects=extras,!.stolen=Append(@,o.card),
                                   !.stealEvents=Append(@,event),!.checkpoint=cp]
    IN /\ a.active /\ a.stealResolving /\ a.step="7.2.3" /\ a.object \in DOMAIN objects
       /\ a.sourceZone=o.zone /\ o.kind="Agenda" /\ authorized
       /\ CardBatchTransfer8(objects,after,{a.object},[id \in {a.object} |-> successor],
                Allocated,
                "RunnerScore","Up",[id \in {a.object} |-> "RunnerScore"])
       /\ NormalScoreStealPost4(scored,Runner,"Stolen",authorized)
       /\ AccessMovementOutcome7(a,ended,after,moved,{AccessEndEvent7(a)})
       /\ board'=updatedBoard /\ UNCHANGED <<flow,cursor,loop,round,profile,installed,decisions,mode,allotment,discardState>>
       /\ IF RemoteCommitDue THEN
              /\ remote'=[accepted EXCEPT !.stage="StealVictory"] /\ UNCHANGED <<central,finale>>
          ELSE /\ remote'=accepted /\ central'=[central EXCEPT !.stage="VictoryCheckpoint"]
               /\ finale'=[finale EXCEPT !.movement=event]

Due == RemoteCommitDue \/ CentralCommitDue
TrackDecision ==
    IF Due THEN grant'="None"
    ELSE IF Due' THEN
        LET a == remote'.access
            price == CurrentStealCost(a)
        IN grant'=DecisionToken(a,cursor.turn.id,price,IF price=0 THEN 0 ELSE finale.payment.id)
    ELSE UNCHANGED grant
ValidEntry ==
    IF ~Due /\ Due' THEN
       LET a==remote'.access
           price==CurrentStealCost(a)
       IN /\ grant="None" /\ a.runId=remote.run.id /\ a.breachId=remote.breach.id
          /\ IF RemoteCommitDue' THEN remote.stage="AccessChoices" /\ price=0
             ELSE IF price=0 THEN central.stage="DecideSteal" /\ StealOffer(Runner)={"Steal"} /\ finale'.answer="Compulsory"
                  ELSE central.stage="StealCostCheckpoint" /\ finale.answer="Paid"
    ELSE TRUE
JoinedInit == FinaleInit /\ grant="None"
SharedStep == IF Due THEN CommitSteal ELSE FinaleMove
JoinedMove == SharedStep /\ TrackDecision /\ ValidEntry
HistoricalMove == FinaleMove /\ TrackDecision
JoinedNext == JoinedMove \/ (FinaleDone /\ UNCHANGED joinedVars)
HistoricalNext == HistoricalMove \/ (FinaleDone /\ UNCHANGED joinedVars)
JoinedSpec == JoinedInit /\ [][JoinedNext]_joinedVars /\ WF_joinedVars(JoinedMove)
HistoricalSpec == JoinedInit /\ [][HistoricalNext]_joinedVars /\ WF_joinedVars(HistoricalMove)
CommitControls ==
    /\ IF Due THEN
          LET a==remote.access
              price==CurrentStealCost(a)
              id==200+LiveCentralObjects[a.object].card
          IN /\ AllowsCommit(a,price,grant,id)
             /\ ~AllowsCommit(a,price,[grant EXCEPT !.access=0],id)
             /\ ~AllowsCommit(a,price,[grant EXCEPT !.turn=0],id)
             /\ \A i \in 1..Len(remote.stealEvents) :
                    ~AllowsCommit(a,price,grant,remote.stealEvents[i].formerObject)
             /\ IF a.sourceZone="CorpDeck" THEN
                   PhysicalCount(LiveCentralObjects[a.object].card,board,ObjectOverlay(remote.objects,id,LiveCentralObjects[a.object]))=2
                 ELSE TRUE
       ELSE TRUE
    /\ IF central.stage="VictoryCheckpoint" \/ remote.stage="StealVictory" THEN
          LET a==remote.access
              ev==remote.stealEvents[Len(remote.stealEvents)]
              previous==DecisionToken(a,cursor.turn.id,0,0)
          IN /\ grant="None" /\ ~AllowsCommit(a,0,previous,ev.object+1000)
       ELSE TRUE
AgreesForward == [][FinaleMove]_finaleVars
AgreesBackward == [][JoinedMove]_joinedVars
=============================================================================
