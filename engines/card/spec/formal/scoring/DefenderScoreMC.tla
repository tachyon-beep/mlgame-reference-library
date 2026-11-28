---------------------------- MODULE DefenderScoreMC ----------------------------
EXTENDS RemoteVictoryMC

VARIABLE scoring
CONSTANT IgnoreAdvancement
scoringVars == <<remoteVars,scoring>>
AdvancementMarkers == {501,502}
Requirement == 2
AdvanceKey == BasicActionKey5(Corp,"Advance")
CorpScoreId == 301
ScoringInit ==
    /\ RemoteInit
    /\ scoring=[stage |-> "Turn", choice |-> "Undecided", bank |-> AdvancementMarkers,
                 hosted |-> {}, payments |-> <<>>, advances |-> <<>>, window |-> <<>>,
                 returnedWindow |-> <<>>, event |-> <<>>, observations |-> {}]

LiveAgenda ==
    IF InPlayId \notin DOMAIN remote.objects THEN FALSE
    ELSE LET o == remote.objects[InPlayId]
         IN o.kind="Agenda" /\ o.form="Card" /\ o.side=Corp /\ o.zone="Play" /\ o.installed

CurrentTurnSite ==
    TurnPrioritySite9(cursor.turn,cursor.step,cursor.turn.id,flow.clicks[Corp],cursor)
ReadyWindow ==
    LET id == 100*cursor.turn.id+loop.windows
        opened == NewPriorityWindow9(id,"Paid",CurrentTurnSite,EmptyRemoteMap,0,
                                       NoTimingRef9,EmptyRemoteMap,0)
    IN [opened EXCEPT !.priority=flow.priority, !.stage="Ready", !.checkpoint=10*id+flow.checkpoints,
                      !.reception=flow.checkpoints, !.previousPass=flow.passSeen]
ScoreOption ==
    PriorityOption9(901,"Score",Corp,0,0,ObjectAbilitySource9(InPlayId),InPlayId,{})
ScoreLegality(w) ==
    [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,option |-> ScoreOption,
     legal |-> LiveAgenda /\ (IgnoreAdvancement \/ Cardinality(scoring.hosted)>=Requirement),
     active |-> TRUE,transactionId |-> 902,costsPayable |-> TRUE]
AtPaidReady == scoring.stage="Turn" /\ flow.status \in {"PaidReady","RoundPaidReady"}
ScoreMenu ==
    IF AtPaidReady THEN
       IF WindowSiteAllowed9("Paid",ReadyWindow.site)
          /\ PriorityChoiceValid9(<<ReadyWindow>>,ScoreOption,remote.objects,
                                ScoreLegality(ReadyWindow),EmptyRemoteMap)
       THEN {InPlayId} ELSE {}
    ELSE {}

PayAdvanceAction ==
    LET cost == BasicAction5(Corp,"Advance")
        action == NewAction5(loop.starts+1,Corp,AdvanceKey)
        receipt == [turn |-> cursor.turn.id, action |-> action.id, target |-> InPlayId,
                    clicks |-> cost.clicks, credits |-> cost.credits,
                    creditsBefore |-> board.pool[Corp]]
    IN /\ cursor.step="5.6.2b" /\ cursor.decision="Action"
       /\ LiveAgenda /\ BasicCardTarget5(Corp,"Advance","Agenda","Play",TRUE)
       /\ flow.clicks[Corp]>=cost.clicks /\ board.pool[Corp]>=cost.credits
       /\ ActionStart5(cursor.turn,Corp,TRUE,<<[kind |-> "SpendClicks"],[kind |-> "SpendCredits"]>>,
                        TRUE,TRUE,loop.starts=loop.finishes,action.id,AdvanceKey,action)
       /\ flow'=[flow EXCEPT !.clicks[Corp]=@-cost.clicks, !.status="CostCheckpoint"]
       /\ board'=[board EXCEPT !.pool[Corp]=@-cost.credits]
       /\ loop'=[loop EXCEPT !.starts=@+1, !.frame=action]
       /\ scoring'=[scoring EXCEPT !.payments=Append(@,receipt)]
       /\ UNCHANGED <<cursor,remote,round>>

PlaceAdvancement ==
    LET payment == scoring.payments[Len(scoring.payments)]
        marker == CHOOSE id \in scoring.bank : \A other \in scoring.bank : id<=other
        completed == [loop.frame EXCEPT !.status="Complete"]
        event == [tag |-> "Advanced",turn |-> payment.turn, action |-> payment.action,
                  target |-> payment.target, marker |-> marker]
    IN /\ LiveAgenda /\ scoring.bank#{}
       /\ Len(scoring.payments)=Len(scoring.advances)+1
       /\ payment.turn=cursor.turn.id /\ payment.action=loop.frame.id /\ payment.target=InPlayId
       /\ board.pool[Corp]=payment.creditsBefore-payment.credits
       /\ ActionComplete5(loop.frame,completed,TRUE)
       /\ loop'=[loop EXCEPT !.frame=completed, !.finishes=@+1]
       /\ flow'=[flow EXCEPT !.status="AfterAction"]
       /\ scoring'=[scoring EXCEPT !.bank=@ \ {marker}, !.hosted=@ \cup {marker},
                                     !.advances=Append(@,event)]
       /\ UNCHANGED <<board,cursor,remote,round>>

FinalOffer == AtPaidReady /\ cursor.step="5.6.2a" /\ flow.priority=Corp /\ flow.clicks[Corp]=0
BeginScoring ==
    LET w == ReadyWindow
        busy == StartPriorityOptionFrame9(w,ScoreOption,902)
    IN /\ FinalOffer /\ InPlayId \in ScoreMenu
       /\ BeginPriorityOption9(<<w>>,<<busy>>,ScoreOption,remote.objects,ScoreLegality(w),EmptyRemoteMap)
       /\ scoring'=[scoring EXCEPT !.stage="ScoreTransfer", !.choice="Score", !.window=busy,
                         !.observations=@ \cup {"FinalAction"}]
       /\ UNCHANGED remoteVars

TransferScore ==
    LET old == InPlayId
        o == remote.objects[old]
        faceup == [o EXCEPT !.zone="CorpScore", !.loc="CorpScore", !.face="Up",
                            !.installed=FALSE, !.rezzed=FALSE, !.host=0, !.marks={},
                            !.area="None", !.server="None", !.serverKind="None"]
        after == ObjectOverlay(RemoveKey(remote.objects,old),CorpScoreId,faceup)
        event == [tag |-> "AgendaScored",actor |-> Corp,card |-> o.card, formerObject |-> old,
                  object |-> CorpScoreId, turn |-> cursor.turn.id,
                  window |-> scoring.window.id, advancement |-> Cardinality(scoring.hosted)]
        cp == NewCheckpoint103(903,<<"Score",scoring.window.id,CorpScoreId>>,CorpScoreId,{scoring.window.id})
    IN /\ LiveAgenda /\ scoring.window.busy.target=old
       /\ CardBatchTransfer8(remote.objects,after,{old},[id \in {old} |-> CorpScoreId],
                              DOMAIN remote.objects \cup SetupRange(board.hand[Corp]),
                              "CorpScore","Up",[id \in {old} |-> "CorpScore"])
       /\ NormalScoreStealPost4(faceup,Corp,"Scored",TRUE)
       /\ remote'=[remote EXCEPT !.objects=after, !.checkpoint=cp]
       /\ scoring'=[scoring EXCEPT !.stage="ScoreCheckpoint", !.event=event,
                                     !.bank=@ \cup scoring.hosted, !.hosted={}]
       /\ UNCHANGED roundVars

CheckpointAfter(cp,stage) ==
    LET rest == Tail(cp.owed)
    IN [cp EXCEPT !.owed=rest, !.point=IF Len(rest)=0 THEN "10.3.2" ELSE rest[1],
                  !.done=@ \cup {stage}, !.phase=IF Len(rest)=0 THEN "Completed" ELSE "Steps"]
ScoreCheckpoint ==
    LET a == remote.checkpoint
        b == CheckpointAfter(a,"10.3.1a")
        c == CheckpointAfter(b,"10.3.1b")
        d == CheckpointAfter(c,"10.3.1c")
    IN /\ CheckpointStageAdvance103(a,b,"10.3.1a",a.snapshotId)
       /\ CheckpointStageAdvance103(b,c,"10.3.1b",b.snapshotId)
       /\ CheckpointVictory103(c,d,remote.objects,EffectiveRemotePoints,c.snapshotId)
       /\ remote'=[remote EXCEPT !.checkpoint=d]
       /\ scoring'=[scoring EXCEPT !.stage="ScoreCleanup"]
       /\ UNCHANGED roundVars

ScoreCleanup ==
    LET d == remote.checkpoint
        h == [d EXCEPT !.owed=Drop(@,4), !.done=@ \cup {"10.3.1d","10.3.1e","10.3.1f","10.3.1g"},
                      !.point="10.3.1h"]
        i == CheckpointAfter(h,"10.3.1h")
        j == CheckpointAfter(i,"10.3.1i")
        k == CheckpointAfter(j,"10.3.1j")
        l == CheckpointAfter(k,"10.3.1k")
        done == CheckpointAfter(l,"10.3.1l")
        servers == RemoveKey(remote.servers,FixtureServer)
    IN /\ CheckpointRemoteCleanup103(h,i,remote.servers,servers,remote.objects,EmptyRemoteMap,h.snapshotId)
       /\ CheckpointPositionCleanup103(i,j,RemoteLayout,RemoteLayout,0,EmptyRemoteMap,i.snapshotId)
       /\ CheckpointStageAdvance103(j,k,"10.3.1j",j.snapshotId)
       /\ CheckpointRestoreDiscard103(k,l,remote.objects,remote.objects,EmptyRemoteMap,EmptyRemoteMap,CardFaces,k.snapshotId)
       /\ CheckpointReturnDiscardCounters103(l,done,remote.objects,remote.objects,l.snapshotId)
       /\ remote'=[remote EXCEPT !.servers=servers, !.checkpoint=done]
       /\ scoring'=[scoring EXCEPT !.stage="ScoreReturn"]
       /\ UNCHANGED roundVars

ReturnScoring ==
    LET w == scoring.window
        resumed == CompletePriorityOptionFrame9(w)
        payment == [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
                    transactionId |-> w.busyTransaction,allTriggerCostsPaid |-> TRUE,
                    costCheckpointAndReactionsDrained |-> TRUE]
        finished == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
                     transactionId |-> w.busyTransaction,triggerPayment |-> payment,
                     allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,
                     reactionsDrained |-> TRUE]
    IN /\ remote.checkpoint.phase="Completed"
       /\ remote.checkpoint.caller= <<"Score",w.id,CorpScoreId>>
       /\ CompletePriorityOption9(<<w>>,<<resumed>>,finished)
       /\ flow'=[flow EXCEPT !.priority=resumed.priority, !.passSeen=resumed.previousPass,
                              !.status="PaidCheckpoint",
                              !.history=Append(@,[seat |-> Corp,choice |-> "Score"])]
       /\ scoring'=[scoring EXCEPT !.stage="Turn", !.returnedWindow=resumed]
       /\ RemoteActionContext /\ UNCHANGED <<board,cursor,loop,round,remote>>

AtRunnerControl ==
    cursor.step="5.7.1b" /\ flow.status="RoundPaidReady" /\ flow.priority=Corp
DoneScoring == AtRunnerControl
SeenHere ==
    IF AtPaidReady /\ flow.priority=Corp /\ LiveAgenda THEN
       CASE cursor.step="5.6.2a" ->
               CASE Cardinality(scoring.hosted)=0 -> {"Zero"}
                 [] Cardinality(scoring.hosted)=1 -> {"One"}
                 [] OTHER -> {"FinalAction"}
         [] cursor.step="5.6.3b" -> {"Discard"}
         [] OTHER -> {}
    ELSE IF FinalOffer /\ scoring.returnedWindow # <<>> THEN
         IF ReadyWindow.id=scoring.returnedWindow.id /\ ReadyWindow.reception=scoring.returnedWindow.reception
         THEN {"Resumed"} ELSE {}
    ELSE {}

UseRemoteTurn ==
    /\ RemoteMove
    /\ scoring'=[scoring EXCEPT !.observations=@ \cup SeenHere,
                              !.choice=IF FinalOffer /\ @="Undecided" THEN "Defer" ELSE @]
    /\ IF FinalOffer THEN scoring.choice#"Undecided" \/ ScoreMenu#{}
       ELSE TRUE

PlayScoringTurn ==
    CASE remote.stage="Turn" /\ flow.status="TakeAction" /\ loop.starts>0 ->
            PayAdvanceAction /\ RemoteActionContext
      [] remote.stage="Turn" /\ flow.status="ResolveAction" /\ loop.frame.key=AdvanceKey ->
            PlaceAdvancement /\ RemoteActionContext
      [] OTHER -> UseRemoteTurn \/ (scoring.choice="Undecided" /\ BeginScoring)

ScoringAdvance ==
    /\ ~DoneScoring
    /\ CASE scoring.stage="Turn" -> PlayScoringTurn
         [] scoring.stage="ScoreTransfer" -> TransferScore
         [] scoring.stage="ScoreCheckpoint" -> ScoreCheckpoint
         [] scoring.stage="ScoreCleanup" -> ScoreCleanup
         [] scoring.stage="ScoreReturn" -> ReturnScoring
ScoringNext == ScoringAdvance \/ (DoneScoring /\ UNCHANGED scoringVars)
ScoringSpec == ScoringInit /\ [][ScoringNext]_scoringVars /\ WF_scoringVars(ScoringAdvance)
ScoringFinished == <>DoneScoring

ScoreEligibility ==
    IF AtPaidReady THEN
       LET expected == cursor.turn.owner=Corp /\ flow.priority=Corp
              /\ cursor.step \in {"5.6.1b","5.6.2a"}
              /\ LiveAgenda /\ Cardinality(scoring.hosted)>=2
       IN ScoreMenu=(IF expected THEN {InPlayId} ELSE {})
    ELSE TRUE

AdvancementLedger ==
    /\ scoring.bank \cup scoring.hosted=AdvancementMarkers /\ scoring.bank \cap scoring.hosted={}
    /\ scoring.hosted#{} => LiveAgenda
    /\ Len(scoring.advances)<=Len(scoring.payments) /\ Len(scoring.payments)<=2
    /\ \A i \in 1..Len(scoring.payments) :
          LET p == scoring.payments[i] IN
          /\ p.turn=1 /\ p.action=i+1 /\ p.target=InPlayId /\ p.clicks=1 /\ p.credits=1
          /\ p.creditsBefore=6-i
    /\ \A i \in 1..Len(scoring.advances) :
          LET a == scoring.advances[i] IN
          /\ a.turn=1 /\ a.action=i+1 /\ a.target=InPlayId /\ a.marker=500+i
    /\ IF scoring.event= <<>> THEN Cardinality(scoring.hosted)=Len(scoring.advances) ELSE scoring.hosted={}

ScoreProvenance ==
    LET points == ScoreAreaPoints4(remote.objects,Corp,EffectiveRemotePoints)
    IN /\ IF scoring.event= <<>> THEN points=0
          ELSE
              /\ points=2 /\ InPlayId \notin DOMAIN remote.objects
              /\ remote.objects[CorpScoreId].card=FixtureCard
              /\ NormalScoreStealPost4(remote.objects[CorpScoreId],Corp,"Scored",TRUE)
              /\ scoring.event.formerObject=InPlayId /\ scoring.event.advancement=2
              /\ scoring.event.object=CorpScoreId /\ scoring.event.card=FixtureCard
              /\ scoring.bank=AdvancementMarkers
       /\ IF DoneScoring THEN
             /\ Len(scoring.advances)=2 /\ board.pool[Corp]=3 /\ flow.clicks[Corp]=0
             /\ loop.starts=3 /\ loop.finishes=3 /\ loop.drained=3
             /\ {"Zero","One","FinalAction"} \subseteq scoring.observations
             /\ ScoreMenu={} /\ flow.winner="None"
             /\ IF scoring.choice="Score" THEN
                   /\ points=2 /\ FixtureServer \notin DOMAIN remote.servers
                   /\ scoring.returnedWindow.id=scoring.event.window
                   /\ scoring.returnedWindow.priority=Corp
                   /\ scoring.returnedWindow.stage="NeedCheckpoint"
                   /\ scoring.returnedWindow.site.step="5.6.2a"
                   /\ "Resumed" \in scoring.observations
                 ELSE
                   /\ scoring.choice="Defer" /\ points=0 /\ scoring.event= <<>>
                   /\ LiveAgenda /\ scoring.hosted=AdvancementMarkers
                   /\ FixtureServer \in DOMAIN remote.servers /\ "Discard" \in scoring.observations
          ELSE TRUE
=============================================================================
