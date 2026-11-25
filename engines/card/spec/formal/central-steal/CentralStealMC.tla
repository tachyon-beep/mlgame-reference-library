---------------------------- MODULE CentralStealMC -----------------------------
EXTENDS CentralRunsMC, Section9Cards

VARIABLE finale
finaleVars == <<centralVars,finale>>
BellonaCard == 4
RemasteredCopies == {5,10}
BellonaPrice == 5
FinalHQ == {4,5,7,8,12}
FinalTop == 10
StealFaces ==
    [id \in 1..101 |->
        LET base == ProfileCard(id)
            faction == IF id \in 1..10 \cup {OrdinaryCorpId} THEN "NBN" ELSE base.faction
            card == [base EXCEPT !.faction=faction]
        IN CASE id=BellonaCard ->
                   [card EXCEPT !.name="Bellona", !.agendaPoints=3, !.subtypes={"Expansion"}]
                     @@ [advancementRequirement |-> 5, additionalStealCredits |-> BellonaPrice]
             [] id \in RemasteredCopies ->
                   [card EXCEPT !.name="Remastered Edition", !.subtypes={"Expansion"}]
                     @@ [advancementRequirement |-> 4, additionalStealCredits |-> 0]
             [] OTHER -> card]
StealIdentities ==
    [c \in 91..96 |->
      [side |-> CardFaces[c].side, faction |-> CardFaces[c].faction,
       minDeckSize |-> 45, influenceLimit |-> IF c=AdamId THEN 25 ELSE 15, fullRulesLegal |-> TRUE]]
StealDecks ==
    [p \in SetupPlayers |->
      IF p=Corp THEN [i \in 1..45 |-> CASE i=6 -> 12 [] i=12 -> 6 [] OTHER -> i]
      ELSE [i \in 1..45 |-> i+45]]

FinaleInit ==
    /\ CentralInit
    /\ finale=[source |-> <<>>, chosen |-> 0, answer |-> "None", payment |-> <<>>,
                costCheckpoint |-> <<>>, movement |-> <<>>, costMenu |-> {},
                place |-> <<>>, checkpoint |-> <<>>]

SelectFinalTarget ==
    \E target \in {"HQ","R&D"} :
      /\ central'=[central EXCEPT !.target=target]
      /\ UNCHANGED <<remoteVars,finale>>

FinalTurn ==
    CASE flow.status="TakeAction" ->
              ChooseDefenderGain /\ UNCHANGED <<discardState,allotment,round,remote,central,finale>>
      [] flow.status="RunnerPayAction" ->
              PayCentralRun /\ RemoteActionContext /\ UNCHANGED finale
      [] flow.status="RunnerEffect" ->
              /\ OpenPaidRun /\ RemoteActionContext
              /\ central'=[central EXCEPT !.stage="Initiation"]
              /\ finale'=[finale EXCEPT !.source= <<board,flow,remote.objects,remote.stolen>>,
                                        !.place=cursor]
      [] OTHER ->
              /\ RoundMove
              /\ IF flow.status="DiscardEntry"
                   THEN discardState'.fixture="Standard" /\ discardState'.selected={9}
                   ELSE TRUE
              /\ IF flow.status="RunnerEntry" THEN round'.fixture="Standard" ELSE TRUE
              /\ UNCHANGED <<remote,central,finale>>

BellonaSourceActive(id) ==
    LET objects == LiveCentralObjects
        key == ObjectAbilitySource9(id)
        rule == [AbilityDefinition9(520,"Static",key,"Printed") EXCEPT !.ownStealAdditionalCost=TRUE]
    IN /\ id=BellonaCard /\ id \in DOMAIN objects
       /\ objects[id].card=BellonaCard /\ CardFacts9["bellona"].kind=objects[id].kind
       /\ AbilityActive9(rule,objects,{520},FALSE,ActivityContext9)
CurrentStealCost(a) == IF BellonaSourceActive(a.object) THEN CardFaces[BellonaCard].additionalStealCredits ELSE 0
ActualLookers == AccessViewers7(remote.access,LiveCentralObjects,{},FALSE)
FinalAccessName(viewer) == CentralAccessView(viewer)

StealOffer(viewer) ==
    IF viewer#Runner \/ central.stage#"DecideSteal" THEN {} ELSE
       LET a == remote.access
           cost == CurrentStealCost(a)
       IN IF ~StillAccessing7(a,LiveCentralObjects) THEN {}
          ELSE IF cost=0 THEN {"Steal"}
          ELSE {"Decline"} \cup (IF board.pool[Runner]>=cost THEN {"Pay"} ELSE {})

RecognizeFinalAccess ==
    LET a == remote.access
        card == LiveCentralObjects[a.object].card
        objects == LiveCentralObjects
        mid == [a EXCEPT !.step="7.2.2"]
        options == MidOptions(a)
        unused == [mid EXCEPT !.midDone=TRUE]
        step == [unused EXCEPT !.step="7.2.3"]
    IN /\ finale'=[finale EXCEPT !.chosen=card]
       /\ IF objects[a.object].kind="Agenda" THEN
              /\ AdvanceAccessStep7(a,mid,objects,TRUE,TRUE)
              /\ PayableMidOptions7(options)={}
              /\ DeclineMidAccess7(mid,unused,objects,options,FALSE,FALSE,TRUE)
              /\ AdvanceAccessStep7(unused,step,objects,TRUE,TRUE)
              /\ remote'=[remote EXCEPT !.access=step]
              /\ central'=[central EXCEPT !.stage="DecideSteal"]
          ELSE LeaveCentralAccess

DeclineBellona ==
    LET a == remote.access
        done == [a EXCEPT !.stealDone=TRUE]
    IN /\ "Decline" \in StealOffer(Runner)
       /\ AccessStealDisposition7(LiveCentralObjects[a.object],TRUE,FALSE,board.pool[Runner]>=BellonaPrice,TRUE)
              ="DeclineAdditional"
       /\ ResolveAccessSteal7(a,done,LiveCentralObjects,TRUE,FALSE,board.pool[Runner]>=BellonaPrice,TRUE,FALSE,FALSE)
       /\ remote'=[remote EXCEPT !.access=done]
       /\ central'=[central EXCEPT !.stage="FinishDecline"]
       /\ finale'=[finale EXCEPT !.answer="Declined", !.costMenu=StealOffer(Runner)]

StealCompulsoryAgenda ==
    LET a == remote.access
        taking == [a EXCEPT !.stealResolving=TRUE]
    IN /\ StealOffer(Runner)={"Steal"}
       /\ ResolveAccessSteal7(a,taking,LiveCentralObjects,FALSE,FALSE,TRUE,TRUE,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.access=taking]
       /\ central'=[central EXCEPT !.stage="MoveScore"]
       /\ finale'=[finale EXCEPT !.answer="Compulsory", !.costMenu=StealOffer(Runner)]

PayBellona ==
    LET a == remote.access
        cost == CurrentStealCost(a)
        after == [board EXCEPT !.pool[Runner]=@-cost]
        transaction == [id |-> 8101, access |-> a.id, object |-> a.object, player |-> Runner,
                        before |-> board.pool[Runner], after |-> after.pool[Runner], price |-> cost]
    IN /\ "Pay" \in StealOffer(Runner) /\ cost=BellonaPrice
       /\ board'=after
       /\ central'=[central EXCEPT !.stage="StealCostCheckpoint"]
       /\ finale'=[finale EXCEPT !.answer="Paid", !.payment=transaction, !.costMenu=StealOffer(Runner)]
       /\ UNCHANGED remote

ClearBellonaCostCheckpoint ==
    LET a == remote.access
        tx == finale.payment
        caller == [kind |-> "StealAdditionalCost", access |-> a.id, object |-> a.object, player |-> Runner]
        event == [tag |-> "CostPaid", id |-> 8102, caller |-> caller, complete |-> TRUE, transactionId |-> tx.id]
        inside == {TimingRef9("Run",a.runId),TimingRef9("Breach",a.breachId),TimingRef9("Access",a.id)}
        site == [kind |-> "Cost",snapshotId |-> 8103,caller |-> caller,eventId |-> event.id,inside |-> inside]
        frame == NewCheckpoint103(8104,caller,site.snapshotId,inside)
        aDone == [frame EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1a"}, !.point="10.3.1b"]
        bDone == [aDone EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1b"}, !.point="10.3.1c"]
        cDone == [bDone EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1c"}, !.point="10.3.1d"]
        checked == [cDone EXCEPT !.owed= <<>>, !.done=CheckpointStageSet103,
                                  !.point="10.3.2", !.phase="Completed"]
        taking == [a EXCEPT !.stealResolving=TRUE]
    IN /\ tx.access=a.id /\ tx.object=a.object /\ tx.player=Runner /\ tx.price=CurrentStealCost(a)
       /\ tx.after=board.pool[Runner] /\ tx.before-tx.after=tx.price
       /\ OpenCheckpointAtSite103(frame,frame.id,site,event,inside,{})
       /\ CheckpointStageAdvance103(frame,aDone,"10.3.1a",frame.snapshotId)
       /\ CheckpointStageAdvance103(aDone,bDone,"10.3.1b",frame.snapshotId)
       /\ CheckpointVictory103(bDone,cDone,remote.objects,EffectiveRemotePoints,frame.snapshotId)
       /\ ResolveAccessSteal7(a,taking,LiveCentralObjects,TRUE,TRUE,TRUE,TRUE,TRUE,checked.phase="Completed")
       /\ remote'=[remote EXCEPT !.access=taking]
       /\ central'=[central EXCEPT !.stage="MoveScore"]
       /\ finale'=[finale EXCEPT !.costCheckpoint=checked]

ChooseSteal ==
    \E choice \in StealOffer(Runner) :
      CASE choice="Pay" -> PayBellona
        [] choice="Decline" -> DeclineBellona /\ UNCHANGED board
        [] OTHER -> StealCompulsoryAgenda /\ UNCHANGED board

FinishDeclinedAccess ==
    LET a == remote.access
        last == [a EXCEPT !.step="7.2.4"]
        ended == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
        receipt == [object |-> a.object,face |-> LiveCentralObjects[a.object].face,
                     zone |-> a.sourceZone,viewers |-> ActualLookers]
    IN /\ AdvanceAccessStep7(a,last,LiveCentralObjects,TRUE,TRUE)
       /\ CompleteNormalAccess7(last,ended,LiveCentralObjects,TRUE,{AccessEndEvent7(last)})
       /\ ReturnAccessToCaller7(ended,returned,TRUE,BreachAccessCaller7(remote.breach))
       /\ remote'=[remote EXCEPT !.access=returned]
       /\ central'=[central EXCEPT !.stage="ResumeBreach", !.receipts=Append(@,receipt)]
       /\ UNCHANGED finale

MoveCentralAgenda ==
    LET a == remote.access
        objects == LiveCentralObjects
        o == objects[a.object]
        nextId == 200+o.card
        score == [o EXCEPT !.zone="RunnerScore", !.loc="RunnerScore", !.face="Up"]
        gained == ObjectOverlay(remote.objects,nextId,score)
        afterBoard == IF a.sourceZone="CorpHand" THEN [board EXCEPT !.hand[Corp]=RetainHand(@,{o.card})]
                      ELSE [board EXCEPT !.deck[Corp]=RetainHand(@,{o.card})]
        after == BoardObjects(afterBoard,flow,central,gained)
        ended == [a EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Moved"]
        cp == NewCheckpoint103(8105,<<"Steal",a.id>>,8106,{a.runId,a.breachId})
        event == [tag |-> "AgendaStolen",actor |-> Runner,formerObject |-> a.object,
                  object |-> nextId,card |-> o.card,accessId |-> a.id,turnId |-> cursor.turn.id]
    IN /\ a.stealResolving /\ a.sourceZone \in {"CorpHand","CorpDeck"}
       /\ CardBatchTransfer8(objects,after,{a.object},[id \in {a.object} |-> nextId],
              DOMAIN objects \cup {101,102,103},"RunnerScore","Up",[id \in {a.object} |-> "RunnerScore"])
       /\ NormalScoreStealPost4(score,Runner,"Stolen",TRUE)
       /\ AccessMovementOutcome7(a,ended,after,TRUE,{AccessEndEvent7(a)})
       /\ board'=afterBoard
       /\ remote'=[remote EXCEPT !.objects=gained, !.stolen=Append(@,o.card),
                     !.stealEvents=Append(@,event), !.access=ended, !.checkpoint=cp]
       /\ central'=[central EXCEPT !.stage="VictoryCheckpoint"]
       /\ finale'=[finale EXCEPT !.movement=event]

FinalizeCentralVictory ==
    /\ CheckStealVictory
    /\ central'=[central EXCEPT !.stage="Victory"]
    /\ finale'=[finale EXCEPT !.checkpoint=remote'.checkpoint]

FinaleDone == central.stage \in {"Done","Victory"}
FinaleMove ==
    /\ ~FinaleDone
    /\ IF CentralTarget="Pending" THEN SelectFinalTarget
       ELSE IF remote.cycle<4 THEN RemoteMove /\ UNCHANGED <<central,finale>>
       ELSE CASE central.stage="Turns" -> FinalTurn
             [] central.stage="Access" ->
                   RecognizeFinalAccess /\ RemoteActionContext /\ UNCHANGED <<board,flow,cursor,loop,round>>
             [] central.stage \in {"DecideSteal","StealCostCheckpoint","FinishDecline","MoveScore","VictoryCheckpoint"} ->
                   /\ RemoteActionContext /\ UNCHANGED <<cursor,loop,round>>
                   /\ CASE central.stage="DecideSteal" -> ChooseSteal /\ UNCHANGED flow
                        [] central.stage="StealCostCheckpoint" -> ClearBellonaCostCheckpoint /\ UNCHANGED <<board,flow>>
                        [] central.stage="FinishDecline" -> FinishDeclinedAccess /\ UNCHANGED <<board,flow>>
                        [] central.stage="MoveScore" -> MoveCentralAgenda /\ UNCHANGED flow
                        [] OTHER -> FinalizeCentralVictory /\ UNCHANGED board
             [] OTHER -> CentralMove /\ UNCHANGED finale

FinaleNext == FinaleMove \/ (FinaleDone /\ UNCHANGED finaleVars)
FinaleSpec == FinaleInit /\ [][FinaleNext]_finaleVars /\ WF_finaleVars(FinaleMove)
FinaleFinishes == <>FinaleDone

RunnerAgendaTotal == ScoreAreaPoints4(remote.objects,Runner,EffectiveRemotePoints)
PublicFinalScore ==
    [id \in ScoreAreaOpenAgendas4(remote.objects,Runner) |-> CardFaces[remote.objects[id].card].name]
FinalPrefix ==
    IF remote.cycle<4 THEN RemoteInventory /\ RemoteTimeline /\ RemoteObservations ELSE
    LET b == board.deck[Corp] \o board.hand[Corp] \o flow.discard \o flow.aside
        held == {remote.objects[id].card : id \in DOMAIN remote.objects}
    IN /\ SetupRange(b) \cup held=1..45 /\ SetupRange(b) \cap held={}
       /\ Len(b)+Cardinality(DOMAIN remote.objects)=45
       /\ SetupRange(board.deck[Runner] \o board.hand[Runner])=46..90
       /\ Len(board.deck[Runner] \o board.hand[Runner])=45
       /\ ServerRegistryAtStart4(remote.servers)
       /\ remote.completedRuns= <<10,20,30>>
       /\ SubSeq(remote.stolen,1,3)= <<1,2,3>>
       /\ \A card \in 1..3 :
               /\ remote.objects[200+card].card=card
               /\ NormalScoreStealPost4(remote.objects[200+card],Runner,"Stolen",TRUE)
               /\ remote.stealEvents[card].card=card /\ remote.stealEvents[card].turnId=2*card

ActualFinalBoard ==
    IF finale.source= <<>> THEN TRUE ELSE
    LET old == finale.source[1]
        atRun == finale.source[2]
        oldScore == finale.source[3]
        picked == finale.chosen
        moved == finale.movement# <<>>
        newId == 200+picked
        spend == IF finale.answer="Paid" THEN 5 ELSE 0
    IN /\ SetupRange(old.hand[Corp])=FinalHQ /\ Head(old.deck[Corp])=FinalTop
       /\ old.pool=[p \in SetupPlayers |-> 14]
       /\ atRun.clicks[Runner]=3 /\ atRun.clicks[Corp]=0
       /\ finale.place.turn.id=8 /\ finale.place.step="5.7.1f"
       /\ finale.place.turn.owner=Runner
       /\ finale.source[4]= <<1,2,3>>
       /\ DOMAIN oldScore={201,202,203}
       /\ flow.discard= <<9>>
       /\ flow.clicks=atRun.clicks
       /\ board.pool=[old.pool EXCEPT ![Runner]=@-spend]
       /\ board.hand[Runner]=old.hand[Runner] /\ board.deck[Runner]=old.deck[Runner]
       /\ IF moved THEN
             /\ board.hand[Corp]=(IF CentralTarget="HQ" THEN RetainHand(old.hand[Corp],{picked}) ELSE old.hand[Corp])
             /\ board.deck[Corp]=(IF CentralTarget="R&D" THEN Tail(old.deck[Corp]) ELSE old.deck[Corp])
             /\ remote.stolen= <<1,2,3,picked>>
             /\ DOMAIN remote.objects=DOMAIN oldScore \cup {newId}
             /\ remote.objects[newId].card=picked /\ remote.objects[newId].face="Up"
             /\ NormalScoreStealPost4(remote.objects[newId],Runner,"Stolen",TRUE)
             /\ PublicFinalScore[newId]=CardFaces[picked].name
             /\ picked \notin DOMAIN LiveCentralObjects
             /\ finale.movement=remote.stealEvents[4]
             /\ \A id \in DOMAIN oldScore : remote.objects[id]=oldScore[id]
          ELSE /\ board.hand[Corp]=old.hand[Corp] /\ board.deck[Corp]=old.deck[Corp]
               /\ remote.objects=oldScore /\ remote.stolen= <<1,2,3>>

NoHiddenOptions ==
    /\ StealOffer(Corp)={}
    /\ IF central.stage \in {"Menu","HQChance"} THEN
          /\ OfferedCentralOptions(Corp)={} /\ StealOffer(Runner)={}
          /\ IF central.stage="HQChance" THEN
                   /\ CentralTarget="HQ" /\ OfferedCentralOptions(Runner)={}
                   /\ ActualCandidates.central=FinalHQ
                   /\ \A id \in FinalHQ : ENABLED ResolveHQCandidate(id)
               ELSE LET expected == IF Len(remote.breach.choices)#0 THEN {} ELSE
                          IF CentralTarget="HQ" THEN {<<"RandomHQ">>} ELSE {<<"NextDeckCard">>}
                    IN /\ OfferedCentralOptions(Runner)=expected
                       /\ \A handle \in expected :
                               (ENABLED ChooseObservedOption(Runner,handle)) /\ ~ENABLED ChooseObservedOption(Corp,handle)
       ELSE TRUE
    /\ IF central.stage="BeginAccess" THEN
          /\ \A seat \in SetupPlayers : FinalAccessName(seat)="Hidden"
          /\ remote.access.object \in (IF CentralTarget="HQ" THEN FinalHQ ELSE {FinalTop})
          /\ StealOffer(Runner)={}
       ELSE TRUE
    /\ IF central.stage \in {"Access","DecideSteal","StealCostCheckpoint","MoveScore","FinishDecline"} THEN
          LET a == remote.access
              card == LiveCentralObjects[a.object].card
              title == CardFaces[card].name
              visible == IF CentralTarget="R&D" THEN {Runner} ELSE SetupPlayers
          IN /\ ActualLookers=visible
             /\ FinalAccessName(Runner)=title
             /\ FinalAccessName(Corp)=(IF Corp \in visible THEN title ELSE "Hidden")
             /\ LiveCentralObjects[a.object].face="None"
             /\ IF central.stage="DecideSteal" THEN
                     StealOffer(Runner)=(IF card=BellonaCard THEN {"Pay","Decline"} ELSE {"Steal"})
                  ELSE StealOffer(Runner)={}
       ELSE TRUE

PaymentOrder ==
    /\ IF finale.answer="Paid" THEN
          /\ finale.chosen=BellonaCard
          /\ finale.payment# <<>> /\ finale.payment.price=5
          /\ finale.payment.before=14 /\ finale.payment.after=9
          /\ finale.payment.access=remote.access.id /\ finale.payment.object=remote.access.object
          /\ finale.costMenu={"Pay","Decline"}
          /\ IF central.stage="StealCostCheckpoint" THEN
                 /\ finale.costCheckpoint= <<>> /\ finale.movement= <<>>
                 /\ ~remote.access.stealResolving /\ RunnerAgendaTotal=6
              ELSE finale.costCheckpoint.phase="Completed" /\ finale.costCheckpoint.outcome="Playing"
                   /\ finale.costCheckpoint.done=CheckpointStageSet103
       ELSE /\ finale.payment= <<>> /\ finale.costCheckpoint= <<>>
            /\ (finale.answer="Declined" => finale.chosen=BellonaCard /\ finale.costMenu={"Pay","Decline"})
            /\ (finale.answer="Compulsory" => finale.chosen#BellonaCard /\ finale.costMenu={"Steal"})
    /\ IF central.stage="VictoryCheckpoint" THEN
            /\ RunnerAgendaTotal>=7 /\ flow.winner="None" /\ ~FinaleDone
            /\ remote.checkpoint.point="10.3.1a" /\ finale.checkpoint= <<>>
       ELSE TRUE

FinaleOutcome ==
    IF ~FinaleDone THEN TRUE ELSE
    LET a == remote.access
        b == remote.breach
        cost == IF finale.answer="Paid" THEN 5 ELSE 0
        object == 200+finale.chosen
    IN /\ ~ENABLED FinaleMove
       /\ remote.run.successful /\ ~remote.run.unsuccessful
       /\ remote.run.caller= <<"Action",8,1>>
       /\ Len(b.choices)=1 /\ BreachCentralChoices7(b)=1
       /\ central.handles= <<IF CentralTarget="HQ" THEN <<"RandomHQ">> ELSE <<"NextDeckCard">>>>
       /\ a.object=finale.chosen /\ a.runId=remote.run.id /\ a.breachId=b.id
       /\ board.pool[Runner]=14-cost
       /\ CASE central.stage="Victory" ->
              /\ finale.answer \in {"Paid","Compulsory"}
              /\ RunnerAgendaTotal=(IF finale.chosen=BellonaCard THEN 9 ELSE 8)
              /\ flow.status="GameOver" /\ flow.winner=Runner
              /\ finale.checkpoint=remote.checkpoint /\ finale.checkpoint.phase="Terminal"
              /\ finale.checkpoint.point="GameEnded" /\ finale.checkpoint.outcome=Runner
              /\ finale.checkpoint.done={"10.3.1a","10.3.1b"}
              /\ finale.checkpoint.caller= <<"Steal",a.id>>
              /\ finale.movement.object=object /\ finale.movement.formerObject=a.object
              /\ a.complete /\ a.completionReason="Moved" /\ ~a.returned
              /\ ~remote.run.complete /\ b.active /\ ~b.returned
              /\ round.action.status="Nested" /\ cursor=finale.place
            [] OTHER ->
              /\ (finale.answer="Declined" /\ finale.chosen=BellonaCard)
                    \/ (finale.answer="None" /\ finale.chosen=12)
              /\ finale.movement= <<>> /\ RunnerAgendaTotal=6 /\ flow.winner="None"
              /\ a.returned /\ b.returned /\ remote.run.complete /\ central.returned.returned
              /\ round.action.status="Complete" /\ round.completed=1 /\ round.drained=1
              /\ flow.status="RoundPaidReady" /\ flow.priority=Runner
=============================================================================
