---- MODULE ProprionegationMC ----
EXTENDS EliRunMC

CONSTANT CommitBeforeDrain
VARIABLE jump
JumpVars == <<eliVars,jump>>
Archives == "Archives"
ArchivePosition == "ArchiveOuter"
ArchiveIce == 801
AgendaSource == 802
AgendaCounter == 803
NewPhaseId == 71
PrintedAgendaSHA == "c9230355d1d856ce1a6743863ce29b15d743a4abc1dc6e19d2300e7279e628a6"
PrintedIceSHA == "b04d412cb69399a030ca5c4b6295552c34f4bf9aecdc7694dfb180370d6249d3"
ScoredSource == [form |-> "Card",card |-> "proprionegation", sourceSHA |-> PrintedAgendaSHA,
                  kind |-> "Agenda", side |-> Corp, zone |-> "CorpScore",face |-> "Up",
                  installed |-> FALSE, rezzed |-> FALSE, host |-> 0]
HostedCounter == [form |-> "Counter",card |-> "none",kind |-> "Agenda",
                   zone |-> "CorpScore",host |-> AgendaSource,virtual |-> FALSE]
ArchivesIce == [form |-> "Card",card |-> "ice_wall",sourceSHA |-> PrintedIceSHA,kind |-> "Ice",
                  side |-> Corp, zone |-> "Play",face |-> "Up",installed |-> TRUE, rezzed |-> TRUE,
                  server |-> Archives, position |-> ArchivePosition, host |-> 0]
JumpInit ==
 /\ EliInit
 /\ jump=[stage |-> "Prefix", branch |-> "None", occupied |-> FALSE, control |-> EmptyRemoteMap,
           oldRun |-> NoRun6, clicksAtChoice |-> 0, oldWindow |-> 0, oldPass |-> {}, layout |-> EmptyRemoteMap,
           stack |-> <<>>, payment |-> EmptyRemoteMap, phaseEvents |-> <<>>,
           positionEvents |-> {}, checkpoint |-> EmptyRemoteMap, began |-> FALSE]
JumpPrefix ==
 /\ jump.stage="Prefix"
 /\ EliNext
 /\ eli'.funding="Ordinary" /\ eli'.delay=0
 /\ UNCHANGED jump

ArchivesLayout(occupied) ==
 IF ~occupied THEN eli.layout
 ELSE [eli.layout EXCEPT
        !.orders[Archives]= <<ArchivePosition>>,
        !.slots=ObjectOverlay(@,ArchivePosition,
                   [server |-> Archives,ice |-> ArchiveIce,reservation |-> 0,retained |-> FALSE]),
        !.used=@ \cup {ArchivePosition}]
AugmentedObjects(occupied) ==
 LET source == ObjectOverlay(ObjectOverlay(remote.objects,AgendaSource,ScoredSource),AgendaCounter,HostedCounter)
 IN IF occupied THEN ObjectOverlay(source,ArchiveIce,ArchivesIce) ELSE source
BaseControl(r, encounter) == [entry \in DOMAIN EliControl(r,encounter) \cup {"paidOpen"} |->
                                IF entry="paidOpen" THEN TRUE ELSE EliControl(r,encounter)[entry]]
OrdinaryPassReceipt(r) ==
 LET movement == OpenMovement6(r,"Encounter",EliObject,eli.encounter.id,TRUE)
     begun == [movement EXCEPT !.begun=TRUE,!.passedIce=EliObject,!.passedAll=TRUE]
 IN /\ BeginMovement6(r,movement,begun,eli.layout,MovementPassEvents6(r,eli.layout))
    /\ PassAfterEncounter6(MovementPassEdge6(begun))
    /\ PassAfterFullyBreak6(MovementPassEdge6(begun),
         {[runId |-> r.id,encounterId |-> eli.encounter.id,ice |-> EliObject]})

StartEncounterPath ==
 /\ jump.stage="Prefix" /\ eli.stage="EncounterPaid" /\ Len(eli.window)>0
 /\ eli.encounter.broken={}
 /\ LET w == WindowTop9(eli.window)
    IN w.open /\ w.stage="Ready" /\ w.priority=Corp /\ w.busy.id=0
 /\ \E occupied \in BOOLEAN :
    /\ jump'=[jump EXCEPT !.stage="OldPaid",!.branch="Encounter",!.occupied=occupied,
                    !.control=BaseControl(remote.run,eli.encounter.id),!.oldRun=remote.run,
                    !.clicksAtChoice=flow.clicks[Runner],
                    !.oldWindow=WindowTop9(eli.window).id,!.layout=ArchivesLayout(occupied),!.stack=eli.window]
    /\ remote'=[remote EXCEPT !.objects=AugmentedObjects(occupied)]
 /\ UNCHANGED <<roundVars,eli>>

StartMovementPath ==
 /\ jump.stage="Prefix" /\ eli.stage="Movement" /\ EliIsRezzed
 /\ eli.encounter.stage="Complete" /\ eli.encounter.fullyBroken
 /\ LET r == remote.run
        paid == RunStep(r,"6.9.4b")
        stack == ProtectedWindow(paid,eli.approach,4)
    IN /\ OrdinaryPassReceipt(r)
       /\ OpenProtectedPriority(paid,eli.approach,4,stack)
       /\ jump'=[jump EXCEPT !.stage="OldPaid",!.branch="Movement",!.occupied=TRUE,
                      !.control=BaseControl(paid,0),!.oldRun=paid,!.clicksAtChoice=flow.clicks[Runner],!.oldWindow=WindowTop9(stack).id,
                      !.oldPass=MovementPassEvents6(r,eli.layout),!.layout=ArchivesLayout(TRUE),!.stack=stack]
       /\ remote'=[remote EXCEPT !.run=paid,!.objects=AugmentedObjects(TRUE)]
 /\ UNCHANGED <<roundVars,eli>>

AgendaActive ==
 /\ AgendaSource \in DOMAIN remote.objects
 /\ remote.objects[AgendaSource]=ScoredSource
 /\ DuringRun6(remote.run) /\ ~remote.run.ending
CounterPayable ==
 /\ AgendaCounter \in DOMAIN remote.objects
 /\ remote.objects[AgendaCounter]=HostedCounter
JumpOption == PriorityOption9(851,"RegularPaid",Corp,851,0,ObjectAbilitySource9(AgendaSource),AgendaSource,{})
OldReady ==
 LET w == WindowTop9(jump.stack)
 IN w.open /\ w.kind="Paid" /\ w.stage="Ready" /\ w.checkpoint#0 /\ w.busy.id=0
JumpMenu ==
 IF jump.stage \in {"OldPaid","DrainPaid"} /\ OldReady /\ WindowTop9(jump.stack).priority=Corp /\
    AgendaActive /\ CounterPayable
 THEN {JumpOption} ELSE {}
JumpReception ==
 /\ jump.stage \in {"OldPaid","DrainPaid"}
 /\ LET w == WindowTop9(jump.stack)
        ready == <<[w EXCEPT !.stage="Ready",!.checkpoint=w.id*10+w.reception]>>
    IN /\ ReceiveProtectedPriority(jump.stack,ready)
       /\ jump'=[jump EXCEPT !.stack=ready]
 /\ UNCHANGED eliVars
JumpPass ==
 /\ jump.stage \in {"OldPaid","DrainPaid"}
 /\ LET w == WindowTop9(jump.stack)
        next == <<PassPriorityFrame9(w)>>
    IN /\ PassPriority9(jump.stack,next,w.priority,EmptyRemoteMap)
       /\ jump'=[jump EXCEPT !.stack=next,
                             !.stage=IF ~WindowTop9(next).open /\ jump.stage="OldPaid" THEN "Declined" ELSE @]
 /\ UNCHANGED eliVars
PayAgendaCounter ==
 /\ JumpOption \in JumpMenu
 /\ LET w == WindowTop9(jump.stack)
        after == RemoveKey(remote.objects,AgendaCounter)
        stack == <<StartPriorityOptionFrame9(w,JumpOption,852)>>
    IN /\ StartProtectedOption(w,JumpOption,852,stack)
       /\ BankSpendReturn4(remote.objects,after,{AgendaCounter},CounterPayable)
       /\ remote'=[remote EXCEPT !.objects=after]
       /\ jump'=[jump EXCEPT !.stack=stack,!.stage="CostCheckpoint"]
 /\ UNCHANGED <<roundVars,eli>>
FinishAgendaCostCheckpoint ==
 /\ jump.stage="CostCheckpoint" /\ ~CounterPayable
 /\ jump'=[jump EXCEPT !.stage="Directive",!.payment=ProtectedOptionPayment(WindowTop9(jump.stack))]
 /\ UNCHANGED eliVars
RedirectTarget == RunnerMoveToOutermostTarget6(jump.control.run,jump.layout,Archives,NewPhaseId)
ApplyAgendaDirective ==
 /\ jump.stage="Directive"
 /\ AgendaActive /\ ~CounterPayable
 /\ LET before == jump.control
        t == RedirectTarget
        after == [before EXCEPT !.redirect=t,!.phaseStepsSkipped=TRUE,
                    !.run.position=t.position,!.run.attacked=t.attacked,
                    !.run.usedPhaseIds=@ \cup {t.phaseId},!.redirectStage="PaidWindow"]
    IN /\ RunnerOutermostMoveRequest6(before,after,jump.layout,jump.layout,Archives,NewPhaseId,TRUE,{})
       /\ jump'=[jump EXCEPT !.stage="ReturnOption",!.control=after]
       /\ remote'=[remote EXCEPT !.run=after.run]
 /\ UNCHANGED <<roundVars,eli>>
ReturnAgendaAbility ==
 /\ jump.stage="ReturnOption"
 /\ LET w == WindowTop9(jump.stack)
        next == <<CompletePriorityOptionFrame9(w)>>
    IN /\ ReturnProtectedOptionWithPayment(w,next,jump.payment)
       /\ jump'=[jump EXCEPT !.stage="DrainPaid",!.stack=next]
 /\ UNCHANGED eliVars
EndOldPhase ==
 /\ jump.stage="DrainPaid" /\ ~WindowTop9(jump.stack).open
 /\ LET before == jump.control
        after == [before EXCEPT !.paidOpen=FALSE,!.redirectStage="Checkpoint",
                                  !.redirectCheckpointDue=TRUE,!.phaseEndedIds=@ \cup {before.run.phaseId}]
        events == RunPhaseEndEventsOnce6(before)
        checkpoint == NewCheckpoint103(853,<<before.run.id,before.run.phaseId,"Redirect">>,
                                          854,{before.run.id})
    IN /\ FinishRedirectPaidWindow6(before,after,TRUE,events)
       /\ jump'=[jump EXCEPT !.stage="PhaseCheckpoint",!.control=after,
                          !.phaseEvents=Append(@,events),!.checkpoint=checkpoint]
 /\ UNCHANGED eliVars
DrainPhaseCheckpoint ==
 /\ jump.stage="PhaseCheckpoint" /\ jump.checkpoint.phase="Steps"
 /\ LET f == jump.checkpoint
        remaining == Tail(f.owed)
        after == [f EXCEPT !.owed=remaining,!.done=@ \cup {f.point},!.snapshotId=@+1,
                           !.point=IF remaining= <<>> THEN "10.3.2" ELSE Head(remaining),
                           !.phase=IF remaining= <<>> THEN "Completed" ELSE "Steps"]
    IN /\ CheckpointStageAdvance103(f,after,f.point,f.snapshotId+1)
       /\ jump'=[jump EXCEPT !.checkpoint=after]
 /\ UNCHANGED eliVars
CompletePhaseCheckpoint ==
 /\ jump.stage="PhaseCheckpoint" /\ jump.checkpoint.phase="Completed"
 /\ LET after == [jump.control EXCEPT !.redirectStage="Ready",!.redirectCheckpointDue=FALSE]
    IN /\ FinishRedirectCheckpoint6(jump.control,after,jump.checkpoint.done=CheckpointStageSet103)
       /\ jump'=[jump EXCEPT !.stage="Commit",!.control=after]
 /\ UNCHANGED eliVars
Committed(control) ==
 LET t == control.redirect
 IN [control EXCEPT !.run.phase=t.phase,!.run.step=t.step,!.run.phaseId=t.phaseId,
                   !.redirect=NoRunRedirect6,!.redirectStage="None",!.phaseStepsSkipped=FALSE]
EnterArchives ==
 /\ jump.stage="Commit" \/ (CommitBeforeDrain /\ jump.stage="ReturnOption")
 /\ LET before == jump.control
        after == Committed(before)
    IN /\ (jump.stage="Commit" => CommitRunRedirect6(before,after))
       /\ jump'=[jump EXCEPT !.stage="NewPhase",!.control=after]
       /\ remote'=[remote EXCEPT !.run=after.run]
 /\ UNCHANGED <<roundVars,eli>>
BeginArchives ==
 /\ jump.stage="NewPhase"
 /\ LET r == remote.run
        approach == OpenApproach6(r)
        movement == OpenMovement6(r,"Redirect",0,0,FALSE)
        approaching == {[tag |-> "ApproachIce",ice |-> ArchiveIce,phaseId |-> r.phaseId,runId |-> r.id]}
        events == IF jump.occupied THEN approaching ELSE {}
    IN /\ IF jump.occupied THEN
              BeginApproach6(r,approach,[approach EXCEPT !.begun=TRUE],jump.layout,events)
           ELSE BeginMovement6(r,movement,[movement EXCEPT !.begun=TRUE],jump.layout,events)
       /\ jump'=[jump EXCEPT !.stage="Done",!.began=TRUE,!.positionEvents=events]
 /\ UNCHANGED eliVars
DeclineEncounterResume ==
 /\ jump.stage="Declined" /\ jump.branch="Encounter"
 /\ ~WindowTop9(jump.stack).open /\ CounterPayable
 /\ eli'=[eli EXCEPT !.window=jump.stack]
 /\ jump'=[jump EXCEPT !.stage="OrdinaryEncounter"]
 /\ UNCHANGED remoteVars
FinishOrdinaryEncounter ==
 /\ jump.stage="OrdinaryEncounter"
 /\ EliNext
 /\ jump'=[jump EXCEPT !.stage=IF eli'.stage="RunEnd" THEN "DeclinedDone" ELSE @]
DeclineMovementResume ==
 /\ jump.stage="Declined" /\ jump.branch="Movement"
 /\ ~WindowTop9(jump.stack).open /\ CounterPayable
 /\ LET r == RunStep(remote.run,"6.9.4a")
        movement == OpenMovement6(r,"Encounter",EliObject,eli.encounter.id,TRUE)
        begun == [movement EXCEPT !.begun=TRUE,!.passedIce=EliObject,!.passedAll=TRUE]
    IN /\ BeginMovement6(r,movement,begun,eli.layout,jump.oldPass)
       /\ eli'=[eli EXCEPT !.stage="JackChoice",!.movement=begun,!.passEvents=jump.oldPass]
 /\ remote'=[remote EXCEPT !.run.step="6.9.4c"]
 /\ jump'=[jump EXCEPT !.stage="DeclinedDone"]
 /\ UNCHANGED roundVars
JumpNext ==
 \/ JumpPrefix \/ StartEncounterPath \/ StartMovementPath \/ JumpReception \/ JumpPass
 \/ PayAgendaCounter \/ FinishAgendaCostCheckpoint \/ ApplyAgendaDirective \/ ReturnAgendaAbility
 \/ EndOldPhase \/ DrainPhaseCheckpoint \/ CompletePhaseCheckpoint \/ EnterArchives \/ BeginArchives
 \/ DeclineEncounterResume \/ FinishOrdinaryEncounter \/ DeclineMovementResume
 \/ (jump.stage \in {"Done","DeclinedDone"} /\ UNCHANGED JumpVars)
RedirectOrder ==
 jump.stage="Prefix" \/
 /\ flow.clicks[Runner]=jump.clicksAtChoice
 /\ (jump.branch="Encounter" =>
       /\ jump.oldPass={} /\ jump.clicksAtChoice=3
       /\ (jump.stage#"DeclinedDone" => eli.encounter.resolved={}))
 /\ (jump.branch="Movement" =>
       /\ jump.oldPass=MovementPassEvents6(jump.oldRun,eli.layout)
       /\ Cardinality(jump.oldPass)=2 /\ eli.encounter.fullyBroken /\ jump.clicksAtChoice=1)
 /\ remote.run.id=jump.oldRun.id /\ remote.run.caller=jump.oldRun.caller
 /\ WindowTop9(jump.stack).site.step=jump.oldRun.step /\ WindowTop9(jump.stack).id=jump.oldWindow
 /\ (jump.stage \in {"ReturnOption","DrainPaid","PhaseCheckpoint","Commit"} =>
       /\ remote.run.phaseId=jump.oldRun.phaseId /\ remote.run.step=jump.oldRun.step
       /\ remote.run.attacked=Archives /\ jump.control.phaseStepsSkipped
       /\ ~CounterPayable /\ JumpMenu={})
 /\ (jump.stage \in {"NewPhase","Done"} =>
       /\ ~WindowTop9(jump.stack).open /\ ~jump.control.paidOpen
       /\ jump.checkpoint.done=CheckpointStageSet103 /\ jump.checkpoint.owed= <<>>
       /\ jump.phaseEvents= <<{RunPhaseEndEvent6(jump.oldRun)}>>
       /\ remote.run.phaseId=NewPhaseId /\ remote.run.phaseId#jump.oldRun.phaseId
       /\ remote.run.attacked=Archives
       /\ IF jump.occupied THEN remote.run.phase="Approach" /\ remote.run.position=ArchivePosition
          ELSE remote.run.phase="Movement" /\ remote.run.position="None")
 /\ (jump.stage="DeclinedDone" =>
       /\ CounterPayable /\ remote.run.attacked=jump.oldRun.attacked /\ jump.phaseEvents= <<>>
       /\ IF jump.branch="Encounter" THEN remote.run.phase="RunEnds" /\ eli.stoppedBy#0
          ELSE remote.run.step="6.9.4c" /\ eli.stage="JackChoice" /\ eli.passEvents=jump.oldPass)
 /\ (jump.stage="Done" => jump.began /\ Cardinality(jump.positionEvents)=(IF jump.occupied THEN 1 ELSE 0))
====
