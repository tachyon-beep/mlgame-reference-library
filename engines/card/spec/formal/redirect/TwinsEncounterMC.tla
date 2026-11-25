---- MODULE TwinsEncounterMC ----
EXTENDS ProprionegationMC

CONSTANTS InheritParentBreaks, UnboundChildMove
VARIABLE tw
TwinsVars == <<JumpVars,tw>>
ChildId == 72
AbortPhaseId == 73
TwinsObject == 810
DuplicateObject == 811
DiscardCopy == 812
OtherHQObject == 813
DuplicateCard == 9001
OtherHQCard == 9002
TwinsSHA == "490e5b2a1e588c01cd2b829bd20546633dd6a1ed941ef1888971ca5b2c1c2cdd"
JoshuaSHA == "7605af4884aebe5f7e65faa25cb80abfab770bb5930802657fc0cede0694e61f"
JoshuaSource ==
 [printed |-> "joshua_b",sourceSHA |-> JoshuaSHA,controller |-> Runner,installed |-> TRUE]
TwinsRow ==
 [form |-> "Card",card |-> "the_twins", sourceSHA |-> TwinsSHA,kind |-> "Upgrade",
  side |-> Corp,zone |-> "Play",face |-> "Up",installed |-> TRUE,rezzed |-> TRUE,
  server |-> FixtureServer,loc |-> "Root",host |-> 0,marks |-> {}]
TwinsObjects ==
 ObjectOverlay(ObjectOverlay(ObjectOverlay(AugmentedObjects(TRUE),TwinsObject,TwinsRow),
     DuplicateObject,[HandAgenda(EliCard) EXCEPT !.card=DuplicateCard]),
     OtherHQObject,[HandAgenda(EliCard) EXCEPT !.card=OtherHQCard,!.kind="Asset"])

TwinsInit ==
 /\ JumpInit
 /\ \E extra \in BOOLEAN:
    tw=[stage |-> "Prefix",extra |-> extra,joshua |-> JoshuaSource,choiceMade |-> FALSE,tagOwed |-> FALSE,
        original |-> NoRun6,control |-> EmptyRemoteMap,layout |-> EmptyRemoteMap,
        passEvents |-> {},reveal |-> EmptyRemoteMap,child |-> <<>>,window |-> <<>>,
        finished |-> {},aborted |-> {},endEvents |-> {},payment |-> EmptyRemoteMap,
        moved |-> FALSE,childAtMove |-> <<>>,steps |-> <<>>,atPush |-> 0,
        checkpoint |-> EmptyRemoteMap]
JoshuaReady ==
 /\ tw.stage="Prefix" /\ ~tw.choiceMade
 /\ tw.joshua=JoshuaSource /\ cursor.turn.owner=tw.joshua.controller
 /\ flow.status="RunnerBeginReactions"
 /\ TurnBeginEvent5(cursor.turn) \in round.begun
JoshuaChoice ==
 /\ JoshuaReady
 /\ flow'=[flow EXCEPT !.clicks[Runner]=@+(IF tw.extra THEN 1 ELSE 0)]
 /\ tw'=[tw EXCEPT !.choiceMade=TRUE,!.tagOwed=tw.extra]
 /\ UNCHANGED <<board,cursor,loop,round,profile,installed,decisions,mode,allotment,discardState,remote,eli,jump>>
TwinsPrefix ==
 /\ tw.stage="Prefix" /\ ~JoshuaReady
 /\ JumpPrefix
 /\ UNCHANGED tw

AtFirstPass ==
 /\ tw.stage="Prefix" /\ eli.stage="Movement" /\ EliIsRezzed
 /\ eli.encounter.stage="Complete" /\ eli.encounter.fullyBroken
 /\ OrdinaryPassReceipt(remote.run)
PublishPass ==
 /\ AtFirstPass
 /\ LET r == remote.run
    IN /\ tw'=[tw EXCEPT !.stage="TwinsOffer",!.original=r,!.control=BaseControl(r,0),
                         !.layout=ArchivesLayout(TRUE),!.passEvents=MovementPassEvents6(r,eli.layout)]
       /\ remote'=[remote EXCEPT !.objects=TwinsObjects]
 /\ UNCHANGED <<roundVars,eli,jump>>
FixturePrintedIce(physical) ==
 IF physical \in {DuplicateCard,EliCard} THEN "eli_1_0" ELSE "None"
MatchingHQ ==
 {o \in DOMAIN remote.objects : remote.objects[o].zone="CorpHand" /\
      remote.objects[o].card#remote.objects[EliObject].card /\
      FixturePrintedIce(remote.objects[o].card)=FixturePrintedIce(remote.objects[EliObject].card)}
CopyMatches == DuplicateObject \in MatchingHQ
PublicHQDisclosures ==
 IF tw.reveal=EmptyRemoteMap THEN {} ELSE {tw.reveal.object}

TwinsActive ==
 /\ remote.objects[TwinsObject].rezzed /\ remote.objects[TwinsObject].installed
 /\ remote.objects[TwinsObject].server=tw.original.attacked
 /\ remote.objects[EliObject].rezzed
 /\ [tag |-> "PassIce",runId |-> tw.original.id,phaseId |-> tw.original.phaseId,ice |-> EliObject] \in tw.passEvents
TwinsMenu == IF tw.stage="TwinsOffer" /\ TwinsActive /\ CopyMatches THEN {"Decline","RevealTrash"} ELSE {}
ChildCaller == <<"Twins",TwinsObject,tw.original.id,tw.original.phaseId,EliObject>>
ChildOrder == <<7201,7202>>
TakeTwins ==
 /\ "RevealTrash" \in TwinsMenu
 /\ LET before == remote.objects
        old == before[DuplicateObject]
        copy == [old EXCEPT !.zone="CorpDiscard",!.loc="discard",!.face="Up"]
        after == ObjectOverlay(RemoveKey(before,DuplicateObject),DiscardCopy,copy)
        e == OpenEncounter6(ChildId,EliObject,remote.run.id,TRUE,ChildCaller,ChildOrder)
        new == IF InheritParentBreaks THEN
                  WithFullyBreak6([e EXCEPT !.broken=SubIds6(ChildOrder),!.brokenBy=[i \in SubIds6(ChildOrder) |-> EliObject]])
               ELSE e
        observation == [source |-> TwinsObject, object |-> DuplicateObject,card |-> old.card,printed |-> FixturePrintedIce(old.card),
                        successor |-> DiscardCopy]
    IN /\ CardBatchTransfer8(before,after,{DuplicateObject},[i \in {DuplicateObject} |-> DiscardCopy],
                              DOMAIN before,"CorpDiscard","Up",[i \in {DuplicateObject} |-> "discard"])
       /\ PushForcedEncounter6(<<>>,<<new>>,remote.run,remote.run,new,remote.run.usedPhaseIds,TwinsActive)
       /\ tw'=[tw EXCEPT !.stage="ChildBegin",!.child= <<new>>,!.reveal=observation,!.atPush=flow.clicks[Runner],
                          !.control.encounter=ChildId,!.steps= <<"6.9.3a">>]
       /\ remote'=[remote EXCEPT !.objects=after]
 /\ UNCHANGED <<roundVars,eli,jump>>
DeclineTwins ==
 /\ "Decline" \in TwinsMenu
 /\ tw'=[tw EXCEPT !.stage="Resume"]
 /\ UNCHANGED JumpVars
Child == tw.child[1]
ChildRunWindowView ==
 [RunPhase(remote.run,"6.9.3b",ChildId) EXCEPT !.usedPhaseIds=@ \cup {ChildId}]
OpenChild ==
 /\ tw.stage="ChildBegin"
 /\ LET e == Child
        started == [e EXCEPT !.stage="BeginReactions"]
        paid == WithFullyBreak6([started EXCEPT !.stage="Paid",!.paidReached=TRUE])
        stack == ProtectedWindow(ChildRunWindowView,eli.approach,72)
        events == {[tag |-> "EncounterIce", encounterId |-> e.id,ice |-> e.ice,runId |-> e.runId]}
    IN /\ BeginEncounter6(e,started,remote.objects[e.ice].rezzed,events)
       /\ BeginEncounterPaid6(started,paid,TRUE,NewFullyBreakEvents6(started,paid))
       /\ ForcedEncounterStep6("6.9.3a","6.9.3b",started,started,0,TRUE,TRUE)
       /\ OpenProtectedPriority(ChildRunWindowView,eli.approach,72,stack)
       /\ tw'=[tw EXCEPT !.stage="ChildPaid",!.child= <<paid>>,!.window=stack,!.steps=Append(@,"6.9.3b")]
 /\ UNCHANGED JumpVars
ChildReception ==
 /\ tw.stage="ChildPaid"
 /\ LET w == WindowTop9(tw.window)
        next == <<[w EXCEPT !.stage="Ready",!.checkpoint=w.id*10+w.reception]>>
    IN /\ ReceiveProtectedPriority(tw.window,next)
       /\ tw'=[tw EXCEPT !.window=next]
 /\ UNCHANGED JumpVars
ChildPass ==
 /\ tw.stage="ChildPaid"
 /\ LET w == WindowTop9(tw.window)
        next == <<PassPriorityFrame9(w)>>
    IN /\ PassPriority9(tw.window,next,w.priority,EmptyRemoteMap)
       /\ tw'=[tw EXCEPT !.window=next]
 /\ UNCHANGED JumpVars
ChildPayBreak ==
 /\ tw.stage="ChildPaid" /\ flow.clicks[Runner]>0
 /\ SubIds6(Child.order)\Child.broken#{}
 /\ LET w == WindowTop9(tw.window)
        option == PriorityOption9(860,"RegularPaid",Runner,860,0,ObjectAbilitySource9(EliObject),EliObject,{})
        stack == <<StartPriorityOptionFrame9(w,option,861)>>
    IN /\ w.priority=Runner /\ EliIsRezzed /\ StartProtectedOption(w,option,861,stack)
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-EliFacts.clicksPerBreak]
       /\ tw'=[tw EXCEPT !.window=stack,!.stage="ChildBreakCost"]
 /\ UNCHANGED <<board,cursor,loop,round,profile,installed,decisions,mode,allotment,discardState,remote,eli,jump>>
ChildCostReturn(stage,newStage) ==
 /\ tw.stage=stage
 /\ tw'=[tw EXCEPT !.stage=newStage,!.payment=ProtectedOptionPayment(WindowTop9(tw.window))]
 /\ UNCHANGED JumpVars
ResolveChildBreak ==
 /\ tw.stage="ChildBreakResolve"
 /\ \E sub \in SubIds6(Child.order)\Child.broken:
    LET e == Child
        next == WithFullyBreak6([e EXCEPT !.broken=@ \cup {sub},!.brokenBy[sub]=EliObject])
        w == WindowTop9(tw.window)
        stack == <<CompletePriorityOptionFrame9(w)>>
    IN /\ BreakEncounterSubs6(e,next,{sub},EliObject,TRUE,tw.payment.allTriggerCostsPaid,NewFullyBreakEvents6(e,next))
       /\ ReturnProtectedOptionWithPayment(w,stack,tw.payment)
       /\ tw'=[tw EXCEPT !.stage="ChildPaid",!.child= <<next>>,!.window=stack]
 /\ UNCHANGED JumpVars

PayChildRedirect ==
 /\ tw.stage="ChildPaid" /\ ~tw.moved /\ AgendaActive /\ CounterPayable
 /\ LET w == WindowTop9(tw.window)
        stack == <<StartPriorityOptionFrame9(w,JumpOption,852)>>
        objects == RemoveKey(remote.objects,AgendaCounter)
    IN /\ w.priority=Corp /\ StartProtectedOption(w,JumpOption,852,stack)
       /\ BankSpendReturn4(remote.objects,objects,{AgendaCounter},CounterPayable)
       /\ remote'=[remote EXCEPT !.objects=objects]
       /\ tw'=[tw EXCEPT !.window=stack,!.stage="ChildRedirectCost"]
 /\ UNCHANGED <<roundVars,eli,jump>>
ResolveChildRedirect ==
 /\ tw.stage="ChildRedirectResolve" /\ ~CounterPayable /\ AgendaActive
 /\ LET before == tw.control
        t == RunnerMoveToOutermostTarget6(before.run,tw.layout,Archives,NewPhaseId)
        correct == [before EXCEPT !.redirect=t,!.phaseStepsSkipped=TRUE,
                    !.run.position=t.position,!.run.attacked=t.attacked,
                    !.run.usedPhaseIds=@ \cup {t.phaseId},!.redirectStage="PaidWindow"]
        after == IF UnboundChildMove THEN [correct EXCEPT !.run.position=before.run.position] ELSE correct
        w == WindowTop9(tw.window)
        stack == <<CompletePriorityOptionFrame9(w)>>
        movement == RunnerOutermostMoveRequest6(before,after,tw.layout,tw.layout,Archives,NewPhaseId,AgendaActive,{})
    IN /\ MoveRunDuringForcedEncounter6(tw.child,tw.child,before.run,after.run,UnboundChildMove \/ movement)
       /\ ReturnProtectedOptionWithPayment(w,stack,tw.payment)
       /\ tw'=[tw EXCEPT !.stage="ChildPaid",!.control=after,!.moved=TRUE,!.childAtMove=tw.child,!.window=stack]
       /\ remote'=[remote EXCEPT !.run=after.run]
 /\ UNCHANGED <<roundVars,eli,jump>>
CloseChildWindow ==
 /\ tw.stage="ChildPaid" /\ ~WindowTop9(tw.window).open
 /\ LET next == [Child EXCEPT !.stage="Subroutines"]
    IN /\ CloseEncounterPaid6(Child,next,TRUE)
       /\ ForcedEncounterStep6("6.9.3b","6.9.3c",next,next,0,TRUE,TRUE)
       /\ tw'=[tw EXCEPT !.stage="ChildSub",!.child= <<next>>,!.steps=Append(@,"6.9.3c")]
 /\ UNCHANGED JumpVars
AbortChild ==
 /\ tw.stage="ChildSub"
 /\ LET e == Child
        sub == NextEncounterSub6(e)
        resolved == [e EXCEPT !.resolved=@ \cup {sub}]
        after == ForcedEndOutcome6(tw.control,<<resolved>>,AbortPhaseId)
        stopped == <<[resolved EXCEPT !.stage="Complete",!.aborted=TRUE]>>
        events == ForcedEndEvents6(tw.control,<<resolved>>)
    IN /\ sub#0 /\ sub \in SubIds6(ChildOrder)
       /\ ResolveEncounterSub6(e,resolved,sub,TRUE)
       /\ EndRunDuringForced6(tw.control,after,<<resolved>>,stopped,{},{ChildId},AbortPhaseId,events)
       /\ tw'=[tw EXCEPT !.stage="Aborted",!.child=stopped,!.aborted={ChildId},!.control=after,!.endEvents=events]
       /\ remote'=[remote EXCEPT !.run=after.run]
 /\ UNCHANGED <<roundVars,eli,jump>>
FinishChild ==
 /\ tw.stage="ChildSub"
 /\ LET done == [Child EXCEPT !.stage="Complete"]
    IN /\ CompleteEncounter6(Child,done,TRUE)
       /\ ForcedEncounterStep6("6.9.3c","6.9.3e",Child,Child,0,TRUE,TRUE)
       /\ ForcedEncounterStep6("6.9.3e","ReturnCaller",done,done,0,TRUE,TRUE)
       /\ tw'=[tw EXCEPT !.stage="ChildReturn",!.child= <<done>>,!.steps=Append(@,"6.9.3e")]
 /\ UNCHANGED JumpVars
ReturnChild ==
 /\ tw.stage="ChildReturn"
 /\ ReturnForcedEncounter6(tw.child,<<>>,remote.run,remote.run,ChildCaller,tw.finished,{ChildId})
 /\ ForcedInstructionFinished6(ChildId,{ChildId})
 /\ tw'=[tw EXCEPT !.stage=IF tw.moved THEN "EndMovedPhase" ELSE "Resume",!.child= <<>>,!.finished={ChildId}]
 /\ UNCHANGED JumpVars
ResumeMovement ==
 /\ tw.stage="Resume" /\ ~tw.moved
 /\ LET r == RunStep(remote.run,"6.9.4b")
        stack == ProtectedWindow(r,eli.approach,4)
    IN /\ OpenProtectedPriority(r,eli.approach,4,stack)
       /\ remote'=[remote EXCEPT !.run=r]
       /\ tw'=[tw EXCEPT !.stage="Resumed",!.window=stack]
 /\ UNCHANGED <<roundVars,eli,jump>>
EndMovedPhase ==
 /\ tw.stage="EndMovedPhase" /\ tw.finished={ChildId} /\ ~WindowTop9(tw.window).open
 /\ LET before == tw.control
        events == RunPhaseEndEventsOnce6(before)
        after == [before EXCEPT !.paidOpen=FALSE,!.redirectStage="Checkpoint",
                                  !.redirectCheckpointDue=TRUE,!.phaseEndedIds=@ \cup {before.run.phaseId}]
    IN /\ FinishRedirectPaidWindow6(before,after,TRUE,events)
       /\ tw'=[tw EXCEPT !.stage="MovedCheckpoint",!.control=after,!.endEvents=events,
                       !.checkpoint=NewCheckpoint103(870,ChildCaller,871,{remote.run.id})]
 /\ UNCHANGED JumpVars
StepMovedCheckpoint ==
 /\ tw.stage="MovedCheckpoint" /\ tw.checkpoint.phase="Steps"
 /\ LET f == tw.checkpoint
        remaining == Tail(f.owed)
        after == [f EXCEPT !.owed=remaining,!.done=@ \cup {f.point},!.snapshotId=@+1,
                          !.point=IF remaining= <<>> THEN "10.3.2" ELSE Head(remaining),
                          !.phase=IF remaining= <<>> THEN "Completed" ELSE "Steps"]
    IN /\ CheckpointStageAdvance103(f,after,f.point,f.snapshotId+1)
       /\ tw'=[tw EXCEPT !.checkpoint=after]
 /\ UNCHANGED JumpVars
CommitMovedPhase ==
 /\ tw.stage="MovedCheckpoint" /\ tw.checkpoint.phase="Completed"
 /\ LET ready == [tw.control EXCEPT !.redirectStage="Ready",!.redirectCheckpointDue=FALSE]
        after == Committed(ready)
    IN /\ FinishRedirectCheckpoint6(tw.control,ready,tw.checkpoint.done=CheckpointStageSet103)
       /\ CommitRunRedirect6(ready,after)
       /\ tw'=[tw EXCEPT !.stage="MovedCommitted",!.control=after]
       /\ remote'=[remote EXCEPT !.run=after.run]
 /\ UNCHANGED <<roundVars,eli,jump>>
TwinsNext ==
 \/ TwinsPrefix \/ JoshuaChoice \/ PublishPass \/ TakeTwins \/ DeclineTwins \/ OpenChild
 \/ ChildReception \/ ChildPass \/ ChildPayBreak \/ ChildCostReturn("ChildBreakCost","ChildBreakResolve")
 \/ ResolveChildBreak \/ PayChildRedirect \/ ChildCostReturn("ChildRedirectCost","ChildRedirectResolve")
 \/ ResolveChildRedirect \/ CloseChildWindow \/ AbortChild \/ FinishChild \/ ReturnChild \/ ResumeMovement
 \/ EndMovedPhase \/ StepMovedCheckpoint \/ CommitMovedPhase
 \/ (tw.stage \in {"Aborted","Resumed","MovedCommitted"} /\ UNCHANGED TwinsVars)

TwinsSafety ==
 tw.stage="Prefix" \/
 /\ remote.run.id=tw.original.id /\ remote.run.caller=tw.original.caller
 /\ tw.choiceMade /\ tw.tagOwed=tw.extra /\ Cardinality(tw.passEvents)=2
 /\ OtherHQObject \in DOMAIN remote.objects /\ remote.objects[OtherHQObject].face="Down"
 /\ PublicHQDisclosures \subseteq {DuplicateObject}
 /\ (tw.stage="TwinsOffer" => MatchingHQ={DuplicateObject} /\ PublicHQDisclosures={})
 /\ (tw.reveal=EmptyRemoteMap => DuplicateObject \in DOMAIN remote.objects /\ tw.child= <<>>)
 /\ (tw.reveal#EmptyRemoteMap =>
       /\ tw.reveal.printed="eli_1_0" /\ PublicHQDisclosures={DuplicateObject}
       /\ tw.reveal.object=DuplicateObject /\ tw.reveal.card=DuplicateCard /\ tw.reveal.successor=DiscardCopy
       /\ DuplicateObject \notin DOMAIN remote.objects /\ remote.objects[DiscardCopy].card=DuplicateCard
       /\ remote.objects[DiscardCopy].face="Up" /\ tw.atPush=(IF tw.extra THEN 2 ELSE 1))
 /\ (tw.stage="ChildBegin" => Child.broken={} /\ Child.resolved={} /\ Child.id#eli.encounter.id)
 /\ (Len(tw.child)>0 =>
       /\ Child.ice=EliObject /\ Child.caller=ChildCaller /\ Child.forced
       /\ Cardinality(Child.broken)<=tw.atPush
       /\ Child.broken \cap SubIds6(eli.encounter.order)={})
 /\ (Len(tw.child)>0 /\ tw.stage#"Aborted" =>
       /\ remote.run.step=tw.original.step /\ remote.run.phaseId=tw.original.phaseId
       /\ (~tw.moved => remote.run.attacked=tw.original.attacked /\ remote.run.position=tw.original.position))
 /\ (tw.moved /\ Len(tw.child)>0 /\ tw.stage#"Aborted" =>
       /\ remote.run.attacked=Archives /\ remote.run.position=ArchivePosition
       /\ remote.run.step=tw.original.step /\ remote.run.phaseId=tw.original.phaseId
       /\ tw.control.redirectStage="PaidWindow" /\ tw.childAtMove[1].id=Child.id)
 /\ (tw.stage="Aborted" =>
       /\ tw.finished={} /\ tw.aborted={ChildId} /\ Child.aborted
       /\ remote.run.phase="RunEnds" /\ remote.run.position="None"
       /\ tw.control.redirect=NoRunRedirect6 /\ Cardinality(tw.endEvents)=2
       /\ remote.run.attacked=(IF tw.moved THEN Archives ELSE tw.original.attacked))
 /\ (tw.finished#{} => tw.extra /\ flow.clicks[Runner]=0 /\ Len(tw.child)=0)
 /\ (tw.stage="Resumed" =>
       /\ remote.run.attacked=tw.original.attacked /\ remote.run.position=tw.original.position
       /\ remote.run.phaseId=tw.original.phaseId /\ remote.run.step="6.9.4b")
 /\ (tw.stage="MovedCommitted" =>
       /\ tw.finished={ChildId} /\ remote.run.phase="Approach" /\ remote.run.phaseId=NewPhaseId
       /\ remote.run.attacked=Archives /\ tw.checkpoint.done=CheckpointStageSet103
       /\ tw.endEvents={RunPhaseEndEvent6(tw.original)})
====
