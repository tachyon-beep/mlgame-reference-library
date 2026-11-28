--------------------------- MODULE RemoteVictoryMC ----------------------------
EXTENDS AttackerRoundMC, Section10

VARIABLE remote
remoteVars == <<roundVars,remote>>
EmptyRemoteMap == [id \in {} |-> id]
CentralRegistry == [server \in CentralServers4 |-> [kind |-> "Central"]]
RemoteInit ==
    /\ RoundInit /\ mode="Plain"
    /\ remote=[emptyRound |-> round, cycle |-> 1, stage |-> "Turn",
                objects |-> EmptyRemoteMap, servers |-> CentralRegistry, usedServers |-> {},
                install |-> <<>>, run |-> NoRun6, breach |-> <<>>, access |-> <<>>,
                history |-> EmptyRemoteMap, stolen |-> <<>>, completedRuns |-> <<>>,
                paidSites |-> <<>>, stealEvents |-> <<>>, checkpoint |-> <<>>]

FixtureCard == remote.cycle
FixtureServer == "Remote" \o ToString(remote.cycle)
InPlayId == 100+FixtureCard
ScoreId == 200+FixtureCard
RunId == 10*remote.cycle
NestedRunId == "Run" \o ToString(RunId)
RootDestination ==
    [NoInstallDestination8 EXCEPT !.loc="RemoteRoot", !.area="Root",
                                  !.server=FixtureServer, !.serverKind="Remote"]
HandAgenda(c) ==
    [form |-> "Card", card |-> c, side |-> Corp, kind |-> CardFaces[c].kind,
     zone |-> "CorpHand", loc |-> "HQ", area |-> "None", server |-> "None", serverKind |-> "None",
     position |-> "None", host |-> 0, installed |-> FALSE, rezzed |-> FALSE, face |-> "Down",
     marks |-> {}, subtypes |-> CardFaces[c].subtypes, installX |-> FALSE, installCost |-> 0,
     hasTrashCost |-> FALSE]
ObjectOverlay(m,k,v) == [id \in DOMAIN m \cup {k} |-> IF id=k THEN v ELSE m[id]]
RemoveKey(m,k) == [id \in DOMAIN m \ {k} |-> m[id]]
WithCorpHand == [id \in DOMAIN remote.objects \cup SetupRange(board.hand[Corp]) |->
                 IF id \in DOMAIN remote.objects THEN remote.objects[id] ELSE HandAgenda(id)]

PayInstallClick ==
    LET n == BasicAction5(Corp,"Install").clicks
        key == BasicActionKey5(Corp,"Install")
        a == NewAction5(loop.starts+1,Corp,key)
    IN /\ flow.status="TakeAction" /\ loop.starts=0 /\ cursor.decision="Action"
       /\ FixtureCard \in SetupRange(board.hand[Corp])
       /\ BasicCardTarget5(Corp,"Install",CardFaces[FixtureCard].kind,"HQ",FALSE)
       /\ flow.clicks[Corp]>=n
       /\ ActionStart5(cursor.turn,Corp,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,
                          loop.starts=loop.finishes,a.id,key,a)
       /\ flow'=[flow EXCEPT !.clicks[Corp]=@-n, !.status="CostCheckpoint"]
       /\ loop'=[loop EXCEPT !.starts=@+1, !.frame=a]
       /\ UNCHANGED <<board,cursor,remote>>
StartInstallProcedure ==
    LET f == OpenInstall8(cursor.turn.id,FixtureCard,Corp,"Down",<<"Action",cursor.turn.id,loop.frame.id>>,"None")
        g == [f EXCEPT !.object=InPlayId, !.stage="8.5.16b"]
        staged == InstallStagingRow8(HandAgenda(FixtureCard),"Down",TRUE)
        after == ObjectOverlay(RemoveKey(WithCorpHand,FixtureCard),InPlayId,staged)
    IN /\ loop.frame.status="Effects"
       /\ BeginInstall8(f,g,WithCorpHand,after,InPlayId,
                        DOMAIN WithCorpHand \cup {100+i : i \in 1..(FixtureCard-1)},TRUE,FALSE,TRUE)
       /\ board'=[board EXCEPT !.hand[Corp]=RetainHand(@,{FixtureCard})]
       /\ remote'=[remote EXCEPT !.install=g, !.objects=ObjectOverlay(@,InPlayId,staged), !.stage="InstallDestination"]
       /\ UNCHANGED <<cursor,flow,loop>>
DeclareDestination ==
    LET f == remote.install
        g == [f EXCEPT !.destination=RootDestination, !.newRemote=TRUE, !.stage="8.5.16c"]
    IN /\ DeclareInstallDestination8(f,g,remote.objects,RootDestination,TRUE,
                                     remote.servers,remote.usedServers,FALSE,TRUE,{},{})
       /\ remote'=[remote EXCEPT !.install=g, !.stage="InstallCosts"]
       /\ UNCHANGED <<board,cursor,flow,loop>>
InstallCosts ==
    LET f == remote.install
        o == remote.objects[f.object]
        empty == FinishInstallLikeTrash8(f,[f EXCEPT !.stage="8.5.16d"],remote.objects,{},{},
                     [id \in DOMAIN remote.objects |-> remote.objects[id].kind],
                     [id \in DOMAIN remote.objects |-> Corp],LAMBDA ids : 0,TRUE)
        payable == [f EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(o,f.face,remote.objects,f.destination,0)
        receipt == [id |-> f.id, procedureId |-> f.id, object |-> f.object, allPaid |-> TRUE,
                    basePart |-> base, installCostIgnored |-> FALSE, paidSomething |-> FALSE,
                    checkpointRequired |-> FALSE]
        barrier == [payable EXCEPT !.stage="CostBarrier", !.transaction=receipt.id]
        proceed == [barrier EXCEPT !.stage="8.5.16e"]
    IN /\ empty /\ ~base.exists
       /\ PayInstallStep8(payable,barrier,remote.objects,receipt,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,proceed,receipt.id,0,TRUE)
       /\ remote'=[remote EXCEPT !.install=proceed, !.stage="InstallCard"]
       /\ UNCHANGED <<board,cursor,flow,loop>>
InstallRoot ==
    LET f == remote.install
        servers == ObjectOverlay(remote.servers,FixtureServer,[kind |-> "Remote"])
        objects == [remote.objects EXCEPT ![f.object]=
                      [WithCardLocation8(@,f.destination) EXCEPT !.installed=TRUE]]
        placed == [f EXCEPT !.stage="8.5.16f"]
        done == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
    IN /\ ServerRootLimits4(objects,EmptyRemoteMap,FixtureServer)
       /\ InstallAtDestination8(f,placed,remote.objects,objects,remote.servers,servers,remote.usedServers,{},TRUE)
       /\ FinishInstall8(placed,done,objects,{InstallBeginEvent8(placed)})
       /\ remote'=[remote EXCEPT !.install=done, !.objects=objects, !.servers=servers,
                                  !.usedServers=@ \cup {FixtureServer}, !.stage="InstallReturn"]
       /\ UNCHANGED <<board,cursor,flow,loop>>
ReturnInstall ==
    LET f == remote.install
        verified == [f EXCEPT !.verificationDone=TRUE]
        returned == [verified EXCEPT !.returned=TRUE]
        a == [loop.frame EXCEPT !.status="Complete"]
    IN /\ VerifyInstalledCard8(f,verified,FALSE,FALSE,EmptyRemoteMap)
       /\ ReturnInstallToCaller8(verified,returned,TRUE,<<"Action",cursor.turn.id,loop.frame.id>>)
       /\ ActionComplete5(loop.frame,a,returned.returned)
       /\ loop'=[loop EXCEPT !.frame=a, !.finishes=@+1]
       /\ flow'=[flow EXCEPT !.status="AfterAction"]
       /\ remote'=[remote EXCEPT !.install=returned, !.stage="Turn"]
       /\ UNCHANGED <<board,cursor>>

RunTargetMenu ==
    {server \in DOMAIN remote.servers : ServerRunTargetGate4(Runner,remote.servers,server,TRUE)}
PayRunClick ==
    LET n == BasicAction5(Runner,"Run").clicks
        key == BasicActionKey5(Runner,"Run")
        a == NewAction5(round.completed+1,Runner,key)
    IN /\ flow.status="RunnerPayAction" /\ round.completed=0 /\ cursor.decision="Action"
       /\ flow.clicks[Runner]>=n
       /\ FixtureServer \in RunTargetMenu
       /\ ActionStart5(cursor.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,a.id,key,a)
       /\ round'=[round EXCEPT !.action=a]
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-n, !.status="RunnerCostReactions"]
       /\ UNCHANGED <<board,cursor,remote>>
OpenPaidRun ==
    LET a == round.action
        run == OpenRun6(RunId,RunId+1,<<"Action",cursor.turn.id,a.id>>)
        nested == [a EXCEPT !.status="Nested", !.nested=NestedRunId]
    IN /\ ActionNestedBegin5(a,nested,NestedRunId)
       /\ round'=[round EXCEPT !.action=nested]
       /\ remote'=[remote EXCEPT !.run=run, !.stage="Initiation"]
       /\ UNCHANGED <<board,cursor,flow,loop>>

RemoteLayout == [orders |-> [server \in DOMAIN remote.servers |-> <<>>], slots |-> EmptyRemoteMap, used |-> {}]
RunStep(r,step) == [r EXCEPT !.step=step]
RunPhase(r,step,id) ==
    [r EXCEPT !.step=step, !.phase=RunStepInfo6(step).phase, !.phaseId=id, !.usedPhaseIds=@ \cup {id}]
\* No active paid abilities or eligible rezzable cards in this fixture.
EmptyPaidPasses(r, nonIce, serial) ==
    LET id == 1000+10*r.id+serial
        options == RunWindowOptions6(r.step)
        site == RunPrioritySite9(cursor.turn,r,OpenApproach6(r),RemoteLayout,[run |-> r, returned |-> FALSE])
        empty == EmptyRemoteMap
        receipt == [tag |-> "PriorityWindowOpening", windowId |-> id, kind |-> "Paid", site |-> site,
                    members |-> {}, instances |-> empty, group |-> 0, beginning |-> NoTimingRef9,
                    instruction |-> empty, effectRevision |-> 0]
        opened == NewPriorityWindow9(id,"Paid",site,empty,0,NoTimingRef9,empty,0)
        checkpoint(w,n) == [tag |-> "NormalPriorityCheckpoint", id |-> id*10+n,
                             windowId |-> w.id, reception |-> w.reception, player |-> w.priority,
                             complete |-> TRUE, reactionsDrained |-> TRUE]
        first == [opened EXCEPT !.stage="Ready", !.checkpoint=id*10+1]
        passed == PassPriorityFrame9(first)
        second == [passed EXCEPT !.stage="Ready", !.checkpoint=id*10+2]
        closed == PassPriorityFrame9(second)
    IN /\ options.paid /\ options.nonIceRez=nonIce /\ ~options.score
       /\ \A object \in DOMAIN remote.objects : ~Rezzable8(remote.objects[object])
       /\ OpenPriorityWindow9(<<>>,<<opened>>,id,"Paid",site,empty,receipt,{})
       /\ CheckpointPriority9(<<opened>>,<<first>>,checkpoint(opened,1))
       /\ PassPriority9(<<first>>,<<passed>>,Runner,empty)
       /\ CheckpointPriority9(<<passed>>,<<second>>,checkpoint(passed,2))
       /\ PassPriority9(<<second>>,<<closed>>,Corp,empty)
       /\ ~closed.open
RunInitiation ==
    LET f == OpenInitiation6(remote.run)
        announced == [f EXCEPT !.run.attacked=FixtureServer, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        start == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [start EXCEPT !.run.formalBegun=TRUE]
        position == RunStep(begun.run,"6.9.1d")
        paid == RunStep(position,"6.9.1e")
        done == RunStep(paid,"6.9.1f")
        movement == RunPhase(done,"6.9.4a",RunId+2)
    IN /\ AnnounceRunServer6(f,announced,FixtureServer,remote.servers,TRUE,TRUE,
                         {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> FixtureServer]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(start,begun,{RunBeginEvent6(start.run)})
       /\ SetInitialRunnerPosition6(position,position,RemoteLayout,"6.9.1d")
       /\ EmptyPaidPasses(paid,TRUE,1)
       /\ CompleteInitiationRunView6(done,movement,RemoteLayout,RunId+2,TRUE)
       /\ remote'=[remote EXCEPT !.run=movement, !.stage="Movement",
                                  !.paidSites=Append(@,<<"6.9.1e",Runner,Corp>>)]

RunMovement ==
    LET r == remote.run
        f == OpenMovement6(r,"Initiation",0,0,TRUE)
        begun == [f EXCEPT !.begun=TRUE]
        decision == RunStep(r,"6.9.4c")
        declined == [begun EXCEPT !.declined=TRUE]
        position == RunStep(r,"6.9.4d")
        advanced == [declined EXCEPT !.advanced=TRUE]
        approach == RunStep(r,"6.9.4g")
        approached == [advanced EXCEPT !.approachedServer=TRUE]
        done == RunStep(r,"6.9.4h")
        success == [RunPhase(done,"6.9.5a",RunId+3) EXCEPT !.reachedSuccess=TRUE]
    IN /\ BeginMovement6(r,f,begun,RemoteLayout,{})
       /\ EmptyPaidPasses(RunStep(r,"6.9.4b"),FALSE,2)
       /\ DeclineMovementJackOut6(decision,begun,declined,TRUE)
       /\ AdvanceMovement6(position,position,declined,advanced,RemoteLayout,RemoteLayout)
       /\ EmptyPaidPasses(RunStep(r,"6.9.4e"),TRUE,3)
       /\ ApproachServer6(approach,advanced,approached,
                {[tag |-> "ApproachServer",runId |-> r.id,server |-> r.attacked,phaseId |-> r.phaseId]})
       /\ CompleteMovementRunView6(done,success,approached,RunId+3,TRUE)
       /\ remote'=[remote EXCEPT !.run=success, !.stage="Success",
                       !.paidSites=@ \o <<<<"6.9.4b",Runner,Corp>>,<<"6.9.4e",Runner,Corp>>>>]

StartBreach ==
    LET f == OpenSuccess6(remote.run)
        declared == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        bSite == [declared EXCEPT !.run.step="6.9.5b"]
        chosen == [bSite EXCEPT !.breachChosen=TRUE]
        directive == [kind |-> "Breach", choice |-> "Breach", runId |-> f.run.id,
                      server |-> f.run.attacked, origin |-> "RulesRunBreach"]
        b == OpenBreach7(RunId+5,directive.server,"Remote",directive.runId,directive.origin,
                         <<"RulesBreach",f.run.id>>,{},BreachPolicy7("Normal",0))
        opened == [b EXCEPT !.active=TRUE, !.beginMet=TRUE]
        memory == OpenCandidateMemory7(opened,remote.objects)
        archives == [opened EXCEPT !.step="7.5.2"]
        limit == [archives EXCEPT !.step="7.5.3"]
        ready == [limit EXCEPT !.step="7.5.4"]
    IN /\ DeclareSuccessfulRun6(f,declared,TRUE,
              {[tag |-> "SuccessfulRun",runId |-> f.run.id,server |-> f.run.attacked]})
       /\ ChooseRulesBreach6(bSite,chosen,"Breach",{"Breach"},TRUE,directive)
       /\ BeginBreachWithCandidates7(b,opened,memory,remote.objects,0,DOMAIN remote.servers,
                                    TRUE,chosen.breachChosen,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(opened,archives,TRUE,TRUE)
       /\ AdvanceBreachStep7(archives,limit,TRUE,TRUE)
       /\ AdvanceBreachStep7(limit,ready,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.run=chosen.run, !.breach=ready, !.stage="ChooseAccess"]

AccessMenu ==
    LET b == remote.breach
        view == BreachCandidates7(b,OpenCandidateMemory7(b,remote.objects),remote.objects,<<>>,{})
    IN BreachPresentation7(b,view)
ChooseAccess ==
    LET b == remote.breach
        objects == remote.objects
        view == BreachCandidates7(b,OpenCandidateMemory7(b,objects),objects,<<>>,{})
    IN \E id \in AccessMenu.specific :
        LET selected == [b EXCEPT !.choices=Append(@,[object |-> id,source |-> "Root",chooser |-> Runner]),
                                  !.selectionPending=TRUE, !.selectedObject=id, !.selectedSource="Root"]
            doing == [selected EXCEPT !.step="7.5.5"]
            a == OpenAccess7(RunId+6,id,objects[id],remote.run.id,b.id,BreachAccessCaller7(b),{})
        IN /\ ChooseSpecificBreachCard7(b,selected,id,view)
           /\ AdvanceBreachSelection7(selected,doing,TRUE)
           /\ remote'=[remote EXCEPT !.access=a, !.breach=doing, !.stage="BeginAccess"]

BeginChosenAccess ==
    LET a == remote.access
        active == [a EXCEPT !.active=TRUE, !.beginMet=TRUE]
        b == remote.breach
        attached == [b EXCEPT !.currentAccessId=a.id, !.usedAccessIds=@ \cup {a.id}]
        entry == [object |-> a.object, runId |-> a.runId, breachId |-> a.breachId,
                  turnId |-> cursor.turn.id, hadTrashCost |-> FALSE]
        history == ObjectOverlay(remote.history,a.id,entry)
    IN /\ BeginAccess7(a,active,remote.objects,TRUE,TRUE,TRUE,{AccessBeginEvent7(a)})
       /\ AttachChosenAccess7(b,attached,active,AccessBeginEvent7(a))
       /\ RecordActualAccess7(remote.history,history,active,cursor.turn.id,FALSE,AccessBeginEvent7(a))
       /\ remote'=[remote EXCEPT !.access=active, !.breach=attached, !.history=history, !.stage="AccessChoices"]

AccessChoices ==
    LET a == remote.access
        objects == remote.objects
        mid == [a EXCEPT !.step="7.2.2"]
        trashPart == [applicable |-> FALSE, exists |-> FALSE, amount |-> 0]
        options == AccessMidOptions7(objects[a.object],{},trashPart,FALSE,TRUE)
        midDone == [mid EXCEPT !.midDone=TRUE]
        steal == [midDone EXCEPT !.step="7.2.3"]
        stealing == [steal EXCEPT !.stealResolving=TRUE]
    IN /\ AdvanceAccessStep7(a,mid,objects,TRUE,TRUE)
       /\ PayableMidOptions7(options)={}
       /\ DeclineMidAccess7(mid,midDone,objects,options,FALSE,FALSE,TRUE)
       /\ AdvanceAccessStep7(midDone,steal,objects,TRUE,TRUE)
       /\ ResolveAccessSteal7(steal,stealing,objects,FALSE,FALSE,TRUE,TRUE,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.access=stealing, !.stage="StealAgenda"]

StealAgenda ==
    LET a == remote.access
        objects == remote.objects
        old == a.object
        o == objects[old]
        score == [o EXCEPT !.zone="RunnerScore", !.loc="RunnerScore", !.face="Up",
                           !.installed=FALSE, !.rezzed=FALSE, !.host=0, !.marks={},
                           !.area="None", !.server="None", !.serverKind="None"]
        after == ObjectOverlay(RemoveKey(objects,old),ScoreId,score)
        ended == [a EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Moved"]
        cp == NewCheckpoint103(RunId+7,<<"Steal",a.id>>,ScoreId,{remote.run.id,a.breachId})
        event == [tag |-> "AgendaStolen", actor |-> Runner, formerObject |-> old,
                  object |-> ScoreId, card |-> o.card, accessId |-> a.id, turnId |-> cursor.turn.id]
    IN /\ a.stealResolving
       /\ CardBatchTransfer8(objects,after,{old},[id \in {old} |-> ScoreId],
                            DOMAIN objects \cup SetupRange(board.hand[Corp]) \cup {100+i : i \in 1..FixtureCard},
                            "RunnerScore","Up",[id \in {old} |-> "RunnerScore"])
       /\ NormalScoreStealPost4(score,Runner,"Stolen",TRUE)
       /\ AccessMovementOutcome7(a,ended,after,TRUE,{AccessEndEvent7(a)})
       /\ remote'=[remote EXCEPT !.access=ended, !.objects=after, !.stolen=Append(@,o.card),
                                  !.checkpoint=cp, !.stealEvents=Append(@,event), !.stage="StealVictory"]

EffectiveRemotePoints == [id \in DOMAIN remote.objects |-> CardFaces[remote.objects[id].card].agendaPoints]
CheckStealVictory ==
    LET cp == remote.checkpoint
        recognized == [cp EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1a"}, !.point="10.3.1b"]
        c == [recognized EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1b"}, !.point="10.3.1c"]
        result == CheckpointAgendaOutcome103(remote.objects,EffectiveRemotePoints)
        n == IF result="Playing"
              THEN [c EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1c"}, !.point="10.3.1d"]
              ELSE [c EXCEPT !.outcome=result, !.phase="Terminal", !.point="GameEnded"]
    IN /\ flow'=IF result="Playing" THEN flow ELSE [flow EXCEPT !.winner=result, !.status="GameOver"]
       /\ CheckpointStageAdvance103(cp,recognized,"10.3.1a",cp.snapshotId)
       /\ CheckpointStageAdvance103(recognized,c,"10.3.1b",cp.snapshotId)
       /\ CheckpointVictory103(c,n,remote.objects,EffectiveRemotePoints,cp.snapshotId)
       /\ remote'=[remote EXCEPT !.checkpoint=n, !.stage=IF result="Playing" THEN "RetireRemote" ELSE "Victory"]

RetireEmptyRemote ==
    LET cp == remote.checkpoint
        h == [cp EXCEPT !.owed=Drop(@,4), !.done=@ \cup {"10.3.1d","10.3.1e","10.3.1f","10.3.1g"},
                        !.point="10.3.1h"]
        i == [h EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1h"}, !.point="10.3.1i"]
        c == [i EXCEPT !.owed= <<>>, !.done=@ \cup SetupRange(i.owed), !.point="10.3.2", !.phase="Completed"]
        without == RemoveKey(remote.servers,FixtureServer)
        r == remote.run
        b == remote.breach
        ended == [b EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="EndRun"]
        control == [run |-> r, phaseEndedIds |-> {RunId+1,RunId+2}, encounter |-> 0,
                    accesses |-> EmptyRemoteMap, breaches |-> [id \in {b.id} |-> b],
                    abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
                    windowCleanupDue |-> FALSE, onlyWindowCleanup |-> FALSE, phaseStepsSkipped |-> FALSE,
                    redirect |-> NoRunRedirect6, redirectStage |-> "None", redirectCheckpointDue |-> FALSE]
        endRun == EndRunOutcome6(control,RunId+4)
    IN /\ r.attacked=FixtureServer /\ r.successful /\ remote.access.completionReason="Moved"
       /\ CheckpointRemoteCleanup103(h,i,remote.servers,without,remote.objects,EmptyRemoteMap,cp.snapshotId)
       /\ EndTheRun6(control,endRun,RunId+4,FixtureServer \notin DOMAIN without,EndRunEffectEvents6(control))
       /\ ApplyBreachAborts7(b,ended,endRun.abortedBreaches,{BreachEndEvent7(b)})
       /\ remote'=[remote EXCEPT !.servers=without, !.checkpoint=c, !.run=endRun.run,
                                  !.breach=ended, !.stage="RunEnds"]

CloseRun ==
    LET r == remote.run
        b == remote.breach
        a == remote.access
        finishedSteal == [a EXCEPT !.stealResolving=FALSE, !.stealDone=TRUE]
        returnedAccess == [finishedSteal EXCEPT !.returned=TRUE]
        drainedBreach == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0,
                                   !.selectedSource="None", !.currentAccessId=0]
        returnedBreach == [drainedBreach EXCEPT !.returned=TRUE]
        f == OpenRunEnd6([run |-> r, phaseEndedIds |-> {RunId+1,RunId+2,RunId+3}],<<>>)
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        result == [funded EXCEPT !.run.step="6.9.6c"]
        declared == [result EXCEPT !.resultDeclared=TRUE]
        end == [declared EXCEPT !.run.step="6.9.6d"]
        done == [end EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        returned == [done EXCEPT !.returned=TRUE]
        action == [round.action EXCEPT !.status="Effects", !.nested="None"]
        actionDone == [action EXCEPT !.status="Complete"]
    IN /\ FinishAccessSteal7(a,finishedSteal,remote.checkpoint.phase="Completed")
       /\ ReturnAccessToCaller7(finishedSteal,returnedAccess,TRUE,BreachAccessCaller7(b))
       /\ DrainEndedBreachInstruction7(b,drainedBreach,returnedAccess.returned)
       /\ ReturnBreachToCaller7(drainedBreach,returnedBreach,TRUE,<<"RulesBreach",r.id>>)
       /\ FinishRunEndWindows6(f,windows)
       /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,declared,remote.servers,{})
       /\ CompleteRun6(end,done,returnedBreach.returned,
                {[tag |-> "RunEnds",runId |-> r.id],RunPhaseEndEvent6(r)},{r.id})
       /\ ReturnRunToCaller6(done,returned,TRUE,<<"Action",cursor.turn.id,round.action.id>>)
       /\ ActionNestedReturn5(round.action,action,NestedRunId,returned.returned)
       /\ ActionComplete5(action,actionDone,TRUE)
       /\ remote'=[remote EXCEPT !.run=returned.run, !.breach=returnedBreach, !.access=returnedAccess,
                                  !.stage="Turn", !.completedRuns=Append(@,r.id)]
       /\ round'=[round EXCEPT !.action=actionDone, !.completed=@+1]
       /\ flow'=[flow EXCEPT !.status="RunnerActionReactions"]
       /\ UNCHANGED <<board,cursor,loop>>

RestartRound ==
    /\ flow.status="Action" /\ round.handoff# <<>> /\ remote.cycle<4
    /\ round'=remote.emptyRound /\ discardState'=EmptyDiscardState /\ loop'=InitialLoop
    /\ remote'=[remote EXCEPT !.cycle=@+1, !.run=NoRun6, !.install= <<>>, !.breach= <<>>,
                               !.access= <<>>, !.checkpoint= <<>>]
    /\ UNCHANGED <<board,cursor,flow>>

ChooseDefenderGain ==
    /\ ActionStep
    /\ loop'.frame.key=BasicActionKey5(Corp,"GainCredit")
RemoteActionContext == UNCHANGED <<profile,installed,decisions,mode,allotment,discardState>>
RemoteTurn ==
    CASE flow.status="TakeAction" ->
              /\ RemoteActionContext /\ UNCHANGED round
              /\ IF loop.starts=0 THEN PayInstallClick
                  ELSE ChooseDefenderGain /\ UNCHANGED remote
      [] flow.status="ResolveAction" /\ loop.frame.key=BasicActionKey5(Corp,"Install") -> StartInstallProcedure /\ RemoteActionContext /\ UNCHANGED round
      [] flow.status="RunnerPayAction" /\ round.completed=0 -> PayRunClick /\ RemoteActionContext /\ UNCHANGED loop
      [] flow.status="RunnerEffect" /\ round.action.key=BasicActionKey5(Runner,"Run") -> OpenPaidRun /\ RemoteActionContext
      [] OTHER ->
           /\ RoundMove
           /\ IF flow.status="DiscardEntry" THEN discardState'.fixture="Standard" ELSE TRUE
           /\ IF flow.status="RunnerEntry" THEN round'.fixture="Standard" ELSE TRUE
           /\ UNCHANGED remote

RemoteMove ==
    /\ remote.stage#"Victory"
    /\ IF remote.stage="Turn" /\ flow.status="Action" /\ round.handoff# <<>>
       THEN RestartRound /\ UNCHANGED <<profile,installed,decisions,mode,allotment>>
       ELSE IF remote.stage="Turn" THEN RemoteTurn
       ELSE
          /\ UNCHANGED <<profile,installed,decisions,mode,allotment,discardState>>
          /\ CASE remote.stage="InstallDestination" -> DeclareDestination /\ UNCHANGED round
               [] remote.stage="InstallCosts" -> InstallCosts /\ UNCHANGED round
               [] remote.stage="InstallCard" -> InstallRoot /\ UNCHANGED round
               [] remote.stage="InstallReturn" -> ReturnInstall /\ UNCHANGED round
               [] remote.stage="RunEnds" -> CloseRun
               [] remote.stage="StealVictory" -> CheckStealVictory /\ UNCHANGED <<board,cursor,loop,round>>
               [] OTHER ->
                    /\ UNCHANGED <<board,flow,cursor,loop,round>>
                    /\ CASE remote.stage="Initiation" -> RunInitiation
                         [] remote.stage="Movement" -> RunMovement
                         [] remote.stage="Success" -> StartBreach
                         [] remote.stage="ChooseAccess" -> ChooseAccess
                         [] remote.stage="BeginAccess" -> BeginChosenAccess
                         [] remote.stage="AccessChoices" -> AccessChoices
                         [] remote.stage="StealAgenda" -> StealAgenda
                         [] remote.stage="RetireRemote" -> RetireEmptyRemote
                         [] OTHER -> FALSE

RemoteNext == RemoteMove \/ (remote.stage="Victory" /\ UNCHANGED remoteVars)
RemoteSpec == RemoteInit /\ [][RemoteNext]_remoteVars /\ WF_remoteVars(RemoteMove)
EventualRunnerVictory == <>(remote.stage="Victory")

RemoteInventory ==
    IF ~board.gameStarted THEN PhysicalInventory ELSE
    LET liveCards == {remote.objects[id].card : id \in DOMAIN remote.objects}
        corpElsewhere == board.deck[Corp] \o board.hand[Corp] \o flow.aside \o flow.discard
        runnerEverywhere == board.deck[Runner] \o board.hand[Runner] \o round.heap
    IN /\ ServerRegistryValid4(remote.servers)
       /\ SetupRange(corpElsewhere) \cup liveCards=1..45
       /\ Len(corpElsewhere)+Cardinality(DOMAIN remote.objects)=45
       /\ SetupRange(corpElsewhere) \cap liveCards={}
       /\ SetupRange(runnerEverywhere)=46..90 /\ Len(runnerEverywhere)=45
       /\ board.identity=InitialIds("Ordinary") /\ board.extras=InitialExtras("Ordinary")
       /\ \A id \in DOMAIN remote.objects :
              LET o == remote.objects[id] IN
              /\ o.kind="Agenda" /\ o.card \in 1..4
              /\ (o.installed => o.face="Down" /\ ~o.rezzed /\ o.server \in DOMAIN remote.servers)
              /\ (o.zone="RunnerScore" => NormalScoreStealPost4(o,Runner,"Stolen",TRUE))

RootName(viewer,id) ==
    LET o == remote.objects[id]
        look == IF remote.access= <<>> THEN FALSE
                ELSE remote.access.object=id /\ AccessLookGrant7(remote.access,remote.objects,viewer)
    IN IF PlayCardVisible4(o,viewer,Corp,look) THEN CardFaces[o.card].name ELSE "Hidden"

PublicRemoteMenu ==
    [slots |-> {<<"Root",FixtureServer,1>> : id \in AccessMenu.specific},
     randomHQOffered |-> AccessMenu.randomHQOffered]

PublicRunnerScore ==
    {CardFaces[remote.objects[id].card].name : id \in ScoreAreaOpenAgendas4(remote.objects,Runner)}

RemoteObservations ==
    /\ PublicRunnerScore={CardFaces[card].name : card \in SetupRange(remote.stolen)}
    /\ (flow.status="RunnerPayAction" /\ round.completed=0 =>
          /\ RunTargetMenu={"HQ","R&D","Archives",FixtureServer}
          /\ RootName(Runner,InPlayId)="Hidden")
    /\ (remote.stage="ChooseAccess" =>
            /\ AccessMenu=[specific |-> {InPlayId}, randomHQOffered |-> FALSE]
            /\ PublicRemoteMenu=[slots |-> {<<"Root",FixtureServer,1>>}, randomHQOffered |-> FALSE]
            /\ RootName(Runner,InPlayId)="Hidden"
            /\ RootName(Corp,InPlayId)=CardFaces[FixtureCard].name)
    /\ IF remote.stage \in {"AccessChoices","StealAgenda"} THEN
         /\ remote.access.object=InPlayId
         /\ AccessViewers7(remote.access,remote.objects,{},FALSE)=SetupPlayers
         /\ \A viewer \in SetupPlayers : RootName(viewer,InPlayId)=CardFaces[FixtureCard].name
         /\ remote.objects[InPlayId].face="Down"
         /\ remote.history[remote.access.id].turnId=cursor.turn.id
       ELSE TRUE

RemoteTimeline ==
    LET completed == Len(remote.completedRuns)
        stolen == Len(remote.stolen)
        paid == Len(remote.paidSites)
        points == ScoreAreaPoints4(remote.objects,Runner,EffectiveRemotePoints)
    IN /\ completed \in 0..3 /\ stolen \in completed..(completed+1)
       /\ points=2*stolen /\ ScoreAreaPoints4(remote.objects,Corp,EffectiveRemotePoints)=0
       /\ remote.stolen=[i \in 1..stolen |-> i]
       /\ remote.completedRuns=[i \in 1..completed |-> 10*i]
       /\ remote.stealEvents=[i \in 1..stolen |->
              [tag |-> "AgendaStolen", actor |-> Runner, formerObject |-> 100+i,
               object |-> 200+i, card |-> i, accessId |-> 10*i+6, turnId |-> 2*i]]
       /\ paid \in (3*completed)..(3*completed+3)
       /\ \A i \in 1..paid :
             remote.paidSites[i]= <<CASE i % 3=1 -> "6.9.1e" [] i % 3=2 -> "6.9.4b" [] OTHER -> "6.9.4e",
                                   Runner,Corp>>
       /\ (remote.stage="InstallDestination" =>
             /\ flow.clicks[Corp]=2 /\ flow.clicks[Runner]=0
             /\ ~remote.objects[InPlayId].installed
             /\ FixtureServer \notin DOMAIN remote.servers)
       /\ (remote.stage="Initiation" =>
             /\ flow.clicks[Runner]=3 /\ round.action.status="Nested"
             /\ round.action.nested=NestedRunId)
       /\ (remote.stage="RunEnds" => /\ remote.run.successful /\ ~remote.run.unsuccessful
                                      /\ FixtureServer \notin DOMAIN remote.servers
                                      /\ remote.breach.completionReason="EndRun")
       /\ (remote.run.complete /\ remote.run.id#0 =>
             /\ remote.breach.returned /\ remote.breach.caller= <<"RulesBreach",remote.run.id>>
             /\ remote.access.returned /\ remote.access.caller=BreachAccessCaller7(remote.breach))
       /\ (remote.stage="Victory" =>
             /\ cursor.turn.id=8 /\ cursor.turn.owner=Runner /\ cursor.step="5.7.1f"
             /\ flow.status="GameOver" /\ flow.winner=Runner
             /\ flow.clicks=[Corp |-> 0, Runner |-> 3]
             /\ board.pool=[Corp |-> 13, Runner |-> 14]
             /\ points=8 /\ remote.checkpoint.outcome=Runner /\ remote.checkpoint.phase="Terminal"
             /\ remote.checkpoint.done={"10.3.1a","10.3.1b"}
             /\ remote.run.successful /\ ~remote.run.complete /\ remote.breach.active
             /\ round.action.status="Nested" /\ FixtureServer \in DOMAIN remote.servers
             /\ remote.access.complete /\ remote.access.completionReason="Moved"
             /\ ~ENABLED RemoteMove)

=============================================================================
