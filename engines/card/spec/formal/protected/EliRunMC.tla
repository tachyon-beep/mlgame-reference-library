------------------------------- MODULE EliRunMC -------------------------------
EXTENDS RemoteVictoryMC

VARIABLE eli
eliVars == <<remoteVars,eli>>
EliCard == 11
EliObject == 111
EliPosition == "Outer"
EliFacts ==
    [rezCost |-> 3, strength |-> 4, subtypes |-> {"Barrier","Bioroid"},
     subroutines |-> <<"EndRun","EndRun">>, clicksPerBreak |-> 1]
ProtectedFaces ==
    [c \in 1..101 |->
      IF c=EliCard THEN
        [ProfileCard(c) EXCEPT !.name="Eli 1.0", !.kind="Ice", !.faction="Haas-Bioroid",
                                !.influence=1, !.subtypes=EliFacts.subtypes]
      ELSE ProfileCard(c)]
ProtectedDecks ==
    [p \in SetupPlayers |->
       IF p=Corp THEN <<1,11,2,3,4,5,6,7,8,9,10>> \o [i \in 1..34 |-> i+11]
       ELSE [i \in 1..45 |-> i+45]]

EliInit ==
    /\ RemoteInit
    /\ eli=[stage |-> "Turns", funding |-> "Unselected", delay |-> 0, advances |-> 0, onAgenda |-> 0,
             layout |-> [orders |-> EmptyRemoteMap, slots |-> EmptyRemoteMap, used |-> {}],
             iceInstall |-> <<>>, icePayment |-> <<>>, advancePaid |-> FALSE, turnReset |-> FALSE,
             window |-> <<>>, rez |-> <<>>, rezCount |-> 0,
             approach |-> <<>>, encounter |-> <<>>, movement |-> <<>>, endControl |-> <<>>,
             breakOrder |-> <<>>, breakPayment |-> <<>>, fullyEvents |-> {}, passEvents |-> {}, stoppedBy |-> 0,
             beforeRun |-> <<>>, afterRun |-> <<>>, returnedRun |-> <<>>]

EliCostClick == <<[kind |-> "SpendClicks"]>>
EliBreakCost == <<[kind |-> "LoseClicks"]>>
EliLocation ==
    [NoInstallDestination8 EXCEPT !.loc="ProtectingIce", !.area="Protecting", !.server=FixtureServer,
                                  !.serverKind="Remote", !.position=EliPosition]
InstalledAgenda ==
    InPlayId \in DOMAIN remote.objects /\ remote.objects[InPlayId].zone="Play" /\ remote.objects[InPlayId].installed
EliIsInstalled == EliObject \in DOMAIN remote.objects /\ remote.objects[EliObject].installed
EliIsRezzed == EliIsInstalled /\ remote.objects[EliObject].rezzed

PaySecondInstall ==
    LET n == BasicAction5(Corp,"Install").clicks
        key == BasicActionKey5(Corp,"Install")
        a == NewAction5(loop.starts+1,Corp,key)
    IN /\ flow.status="TakeAction" /\ loop.starts=1 /\ cursor.decision="Action"
       /\ InstalledAgenda /\ EliCard \in SetupRange(board.hand[Corp])
       /\ BasicCardTarget5(Corp,"Install",CardFaces[EliCard].kind,"HQ",FALSE)
       /\ flow.clicks[Corp]>=n
       /\ ActionStart5(cursor.turn,Corp,TRUE,EliCostClick,TRUE,TRUE,loop.starts=loop.finishes,a.id,key,a)
       /\ flow'=[flow EXCEPT !.clicks[Corp]=@-n, !.status="CostCheckpoint"]
       /\ loop'=[loop EXCEPT !.starts=@+1, !.frame=a]
       /\ eli'=[eli EXCEPT !.stage="IceAction"]
       /\ UNCHANGED <<board,cursor,remote,round>>
StageIce ==
    LET f == OpenInstall8(2,EliCard,Corp,"Down",<<"Action",cursor.turn.id,loop.frame.id>>,"None")
        g == [f EXCEPT !.object=EliObject, !.stage="8.5.16b"]
        staged == InstallStagingRow8(HandAgenda(EliCard),"Down",TRUE)
        after == ObjectOverlay(RemoveKey(WithCorpHand,EliCard),EliObject,staged)
    IN /\ loop.frame.status="Effects"
       /\ BeginInstall8(f,g,WithCorpHand,after,EliObject,DOMAIN WithCorpHand,TRUE,FALSE,TRUE)
       /\ board'=[board EXCEPT !.hand[Corp]=RetainHand(@,{EliCard})]
       /\ remote'=[remote EXCEPT !.objects=ObjectOverlay(@,EliObject,staged)]
       /\ eli'=[eli EXCEPT !.iceInstall=g, !.layout=RemoteLayout, !.stage="DeclareIce"]
       /\ UNCHANGED <<flow,cursor,loop,round>>
DeclareIce ==
    LET f == eli.iceInstall
        g == [f EXCEPT !.destination=EliLocation, !.stage="8.5.16c"]
        layout == [eli.layout EXCEPT !.orders[FixtureServer]= <<EliPosition>>,
                     !.slots=ObjectOverlay(@,EliPosition,
                           [server |-> FixtureServer, ice |-> 0, reservation |-> f.id, retained |-> FALSE]),
                     !.used=@ \cup {EliPosition}]
    IN /\ DeclareInstallDestination8(f,g,remote.objects,EliLocation,FALSE,
                                    remote.servers,remote.usedServers,FALSE,TRUE,{},{})
       /\ DeclareInstallIcePosition8(f,g,eli.layout,layout,0,"Outermost","None",EmptyRemoteMap)
       /\ eli'=[eli EXCEPT !.iceInstall=g, !.layout=layout, !.stage="PayIce"]
PayIce ==
    LET f == eli.iceInstall
        before == [f EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(remote.objects[f.object],f.face,remote.objects,f.destination,0)
        receipt == [id |-> 12, procedureId |-> f.id, object |-> f.object,
                    allPaid |-> board.pool[Corp]>=base.amount,
                    basePart |-> base, installCostIgnored |-> FALSE, paidSomething |-> TRUE,
                    checkpointRequired |-> TRUE]
        barrier == [before EXCEPT !.stage="CostBarrier", !.transaction=receipt.id, !.checkpointRequired=TRUE]
    IN /\ FinishInstallLikeTrash8(f,before,remote.objects,{},{},
                   [id \in DOMAIN remote.objects |-> remote.objects[id].kind],
                   [id \in DOMAIN remote.objects |-> Corp],LAMBDA ids : 0,TRUE)
       /\ base.exists /\ base.amount=0
       /\ PayInstallStep8(before,barrier,remote.objects,receipt,0,TRUE)
       /\ board'=[board EXCEPT !.pool[Corp]=@-base.amount]
       /\ eli'=[eli EXCEPT !.iceInstall=barrier, !.icePayment=receipt, !.stage="IceCostCheckpoint"]
DrainIceCost ==
    LET f == eli.iceInstall
        after == [f EXCEPT !.stage="8.5.16e"]
    IN /\ DrainInstallCostBarrier8(f,after,eli.icePayment.id,13,TRUE)
       /\ eli'=[eli EXCEPT !.iceInstall=after, !.stage="SetIce"]
SetIce ==
    LET f == eli.iceInstall
        placed == [f EXCEPT !.stage="8.5.16f"]
        done == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
        objects == [remote.objects EXCEPT ![EliObject]=
                          [WithCardLocation8(@,f.destination) EXCEPT !.installed=TRUE]]
        layout == [eli.layout EXCEPT !.slots[EliPosition].ice=EliObject,
                                    !.slots[EliPosition].reservation=0]
    IN /\ InstallAtDestination8(f,placed,remote.objects,objects,remote.servers,remote.servers,
                                  remote.usedServers,{},TRUE)
       /\ OccupyInstallIcePosition8(f,placed,eli.layout,layout,TRUE)
       /\ FinishInstall8(placed,done,objects,{InstallBeginEvent8(placed)})
       /\ remote'=[remote EXCEPT !.objects=objects]
       /\ eli'=[eli EXCEPT !.iceInstall=done, !.layout=layout, !.stage="ReturnIce"]
ReturnIce ==
    LET f == eli.iceInstall
        verified == [f EXCEPT !.verificationDone=TRUE]
        returned == [verified EXCEPT !.returned=TRUE]
        a == [loop.frame EXCEPT !.status="Complete"]
    IN /\ VerifyInstalledCard8(f,verified,FALSE,FALSE,EmptyRemoteMap)
       /\ ReturnInstallToCaller8(verified,returned,TRUE,<<"Action",cursor.turn.id,loop.frame.id>>)
       /\ ActionComplete5(loop.frame,a,returned.returned)
       /\ loop'=[loop EXCEPT !.frame=a, !.finishes=@+1]
       /\ flow'=[flow EXCEPT !.status="AfterAction"]
       /\ eli'=[eli EXCEPT !.iceInstall=returned, !.stage="Turns"]

PayAdvancement ==
    LET n == BasicAction5(Corp,"Advance").clicks
        cost == BasicAction5(Corp,"Advance").credits
        key == BasicActionKey5(Corp,"Advance")
        a == NewAction5(loop.starts+1,Corp,key)
    IN /\ flow.status="TakeAction" /\ cursor.decision="Action" /\ InstalledAgenda
       /\ BasicCardTarget5(Corp,"Advance","Agenda","Play",TRUE)
       /\ flow.clicks[Corp]>=n /\ board.pool[Corp]>=cost
       /\ ActionStart5(cursor.turn,Corp,TRUE,EliCostClick,TRUE,TRUE,loop.starts=loop.finishes,a.id,key,a)
       /\ flow'=[flow EXCEPT !.clicks[Corp]=@-n, !.status="CostCheckpoint"]
       /\ board'=[board EXCEPT !.pool[Corp]=@-cost]
       /\ loop'=[loop EXCEPT !.starts=@+1, !.frame=a]
       /\ eli'=[eli EXCEPT !.advancePaid=TRUE]
       /\ UNCHANGED <<cursor,remote,round>>

PlaceAdvancement ==
    LET a == [loop.frame EXCEPT !.status="Complete"]
    IN /\ eli.advancePaid /\ InstalledAgenda /\ ActionComplete5(loop.frame,a,TRUE)
       /\ eli'=[eli EXCEPT !.advances=@+1, !.onAgenda=@+1, !.advancePaid=FALSE]
       /\ loop'=[loop EXCEPT !.frame=a, !.finishes=@+1]
       /\ flow'=[flow EXCEPT !.status="AfterAction"]
       /\ UNCHANGED <<board,cursor,round,remote>>

ResetProtectedTurn ==
    /\ round'=remote.emptyRound /\ discardState'=EmptyDiscardState /\ loop'=InitialLoop
    /\ eli'=[eli EXCEPT !.turnReset=TRUE] /\ UNCHANGED <<board,cursor,flow,remote>>
RunIsDue ==
    cursor.turn.owner=Runner /\ round.completed=eli.delay /\
    cursor.turn.id=IF eli.funding="Ordinary" THEN 2 ELSE 4
PayProtectedRun ==
    LET n == BasicAction5(Runner,"Run").clicks
        key == BasicActionKey5(Runner,"Run")
        a == NewAction5(round.completed+1,Runner,key)
    IN /\ RunIsDue /\ cursor.decision="Action" /\ flow.clicks[Runner]>=n
       /\ FixtureServer \in RunTargetMenu
       /\ ActionStart5(cursor.turn,Runner,TRUE,EliCostClick,TRUE,TRUE,TRUE,a.id,key,a)
       /\ round'=[round EXCEPT !.action=a]
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-n, !.status="RunnerCostReactions"]
       /\ eli'=[eli EXCEPT !.beforeRun= <<board.pool,flow.clicks,round.completed>>]
       /\ UNCHANGED <<board,cursor,remote,loop>>

ProtectedWindow(r,approach,serial) ==
    LET site == RunPrioritySite9(cursor.turn,r,approach,eli.layout,[run |-> r, returned |-> FALSE])
    IN <<NewPriorityWindow9(1000+serial,"Paid",site,EmptyRemoteMap,0,NoTimingRef9,EmptyRemoteMap,0)>>
ReceiveProtectedPriority(before,after) ==
    LET w == WindowTop9(before)
        id == w.id*10+w.reception
        receipt == [tag |-> "NormalPriorityCheckpoint", id |-> id, windowId |-> w.id,
                    reception |-> w.reception, player |-> w.priority, complete |-> TRUE, reactionsDrained |-> TRUE]
    IN /\ after= <<[w EXCEPT !.stage="Ready", !.checkpoint=id]>>
       /\ CheckpointPriority9(before,after,receipt)
OpenProtectedPriority(r,approach,serial,stack) ==
    LET w == WindowTop9(stack)
        receipt == [tag |-> "PriorityWindowOpening", windowId |-> w.id, kind |-> "Paid", site |-> w.site,
                    members |-> {}, instances |-> EmptyRemoteMap, group |-> 0, beginning |-> NoTimingRef9,
                    instruction |-> EmptyRemoteMap, effectRevision |-> 0]
    IN /\ stack=ProtectedWindow(r,approach,serial)
       /\ OpenPriorityWindow9(<<>>,stack,w.id,"Paid",w.site,EmptyRemoteMap,receipt,{})
NoEliRezAt(r, approach, serial) ==
    LET start == ProtectedWindow(r,approach,serial)
        first == [start[1] EXCEPT !.stage="Ready", !.checkpoint=@+start[1].id*10+1]
        passed == PassPriorityFrame9(first)
        second == [passed EXCEPT !.stage="Ready", !.checkpoint=@+passed.id*10+2]
        closed == PassPriorityFrame9(second)
    IN /\ OpenProtectedPriority(r,approach,serial,start)
       /\ ReceiveProtectedPriority(start,<<first>>)
       /\ PassPriority9(<<first>>,<<passed>>,Runner,EmptyRemoteMap)
       /\ ReceiveProtectedPriority(<<passed>>,<<second>>)
       /\ ~RezPermission8(EliObject,remote.objects[EliObject],PaidRezContext9(second))
       /\ PassPriority9(<<second>>,<<closed>>,Corp,EmptyRemoteMap)
       /\ ~closed.open

ProtectedInitiation ==
    LET f == OpenInitiation6(remote.run)
        announced == [f EXCEPT !.run.attacked=FixtureServer, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        start == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [start EXCEPT !.run.formalBegun=TRUE]
        position == RunStep(begun.run,"6.9.1d")
        placed == [position EXCEPT !.position=EliPosition]
        paid == RunStep(placed,"6.9.1e")
        done == RunStep(paid,"6.9.1f")
        approach == RunPhase(done,"6.9.2a",RunId+2)
    IN /\ AnnounceRunServer6(f,announced,FixtureServer,remote.servers,TRUE,TRUE,
                         {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> FixtureServer]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(start,begun,{RunBeginEvent6(start.run)})
       /\ SetInitialRunnerPosition6(position,placed,eli.layout,"6.9.1d")
       /\ NoEliRezAt(paid,OpenApproach6(paid),1)
       /\ CompleteInitiationRunView6(done,approach,eli.layout,RunId+2,TRUE)
       /\ remote'=[remote EXCEPT !.run=approach, !.stage="ProtectedRun"]
       /\ eli'=[eli EXCEPT !.stage="OpenApproach"]
OpenEliApproach ==
    LET r == remote.run
        f == OpenApproach6(r)
        a == [f EXCEPT !.begun=TRUE]
        paid == RunStep(r,"6.9.2b")
        w == ProtectedWindow(paid,a,2)
    IN /\ BeginApproach6(r,f,a,eli.layout,
                       {[tag |-> "ApproachIce",ice |-> EliObject,phaseId |-> r.phaseId,runId |-> r.id]})
       /\ OpenProtectedPriority(paid,a,2,w)
       /\ remote'=[remote EXCEPT !.run=paid]
       /\ eli'=[eli EXCEPT !.approach=a, !.window=w, !.stage="ApproachPaid"]

RezOption ==
    PriorityOption9(21,"Rez",Corp,0,0,ObjectAbilitySource9(EliObject),EliObject,{})
RezCost == EliFacts.rezCost
EliRezMenu(w,pool) ==
    IF pool[Corp]>=RezCost /\ EliIsInstalled /\
       RezPermission8(EliObject,remote.objects[EliObject],PaidRezContext9(w))
    THEN {EliObject} ELSE {}
StartProtectedOption(w,option,tx,stack) ==
    LET l == [tag |-> "PriorityOptionLegality", windowId |-> w.id, reception |-> w.reception,
               option |-> option, legal |-> TRUE, active |-> TRUE, transactionId |-> tx, costsPayable |-> TRUE]
    IN /\ stack= <<StartPriorityOptionFrame9(w,option,tx)>>
       /\ BeginPriorityOption9(<<w>>,stack,option,remote.objects,l,EmptyRemoteMap)
ProtectedOptionPayment(w) ==
    [tag |-> "PriorityOptionPayment", windowId |-> w.id, option |-> w.busy,
     transactionId |-> w.busyTransaction, allTriggerCostsPaid |-> TRUE,
     costCheckpointAndReactionsDrained |-> TRUE]
ReturnProtectedOptionWithPayment(w,stack,payment) ==
    LET receipt == [tag |-> "PriorityOptionReturn", windowId |-> w.id, option |-> w.busy,
                     transactionId |-> w.busyTransaction, triggerPayment |-> payment,
                     allCostsPaid |-> TRUE, optionComplete |-> TRUE, childrenReturned |-> TRUE, reactionsDrained |-> TRUE]
    IN /\ stack= <<CompletePriorityOptionFrame9(w)>>
       /\ CompletePriorityOption9(<<w>>,stack,receipt)
ReturnProtectedOption(w,stack) ==
    ReturnProtectedOptionWithPayment(w,stack,ProtectedOptionPayment(w))
PayEliRez ==
    LET w == WindowTop9(eli.window)
        tx == 22
        f == OpenRez8(21,EliObject,<<"Paid",w.id>>)
        paid == [f EXCEPT !.stage="CostCheckpoint", !.transaction=tx]
        stack == <<StartPriorityOptionFrame9(w,RezOption,tx)>>
    IN /\ EliObject \in EliRezMenu(w,board.pool)
       /\ StartProtectedOption(w,RezOption,tx,stack)
       /\ PayRez8(f,paid,remote.objects,PaidRezContext9(w),board.pool[Corp]>=RezCost,tx)
       /\ board'=[board EXCEPT !.pool[Corp]=@-RezCost]
       /\ eli'=[eli EXCEPT !.window=stack, !.rez=paid, !.stage="RezCheckpoint"]
       /\ UNCHANGED remote
DrainEliRez ==
    LET f == eli.rez
        next == [f EXCEPT !.stage="TurnFaceUp"]
    IN /\ DrainRezCostCheckpoint8(f,next,f.transaction,TRUE)
       /\ eli'=[eli EXCEPT !.rez=next, !.stage="RezFlip"]
FlipEli ==
    LET f == eli.rez
        w == WindowTop9(eli.window)
        objects == [remote.objects EXCEPT ![EliObject].face="Up", ![EliObject].rezzed=TRUE]
        done == [f EXCEPT !.stage="Complete", !.complete=TRUE, !.result="Rezzed"]
        returned == [done EXCEPT !.returned=TRUE]
        stack == <<CompletePriorityOptionFrame9(w)>>
    IN /\ FinishRez8(f,done,remote.objects,objects,TRUE,
                     {[tag |-> "Rez",object |-> EliObject,rezId |-> f.id]})
       /\ ReturnRez8(done,returned,TRUE,<<"Paid",w.id>>)
       /\ ReturnProtectedOption(w,stack)
       /\ remote'=[remote EXCEPT !.objects=objects]
       /\ eli'=[eli EXCEPT !.rez=returned, !.stage="ApproachPaid", !.window=stack, !.rezCount=@+1]

PaidReception ==
    LET w == WindowTop9(eli.window)
        ready == <<[w EXCEPT !.stage="Ready", !.checkpoint=w.id*10+w.reception]>>
    IN /\ ReceiveProtectedPriority(eli.window,ready)
       /\ eli'=[eli EXCEPT !.window=ready]
PaidPass ==
    LET w == WindowTop9(eli.window)
        next == <<PassPriorityFrame9(w)>>
    IN /\ PassPriority9(eli.window,next,w.priority,EmptyRemoteMap)
       /\ eli'=[eli EXCEPT !.window=next]

FinishEliApproach ==
    LET f == RunStep(remote.run,"6.9.2c")
        rezzed == IF EliIsRezzed THEN {EliObject} ELSE {}
        dest == IF EliIsRezzed THEN "6.9.3a" ELSE "6.9.4a"
        r == RunPhase(f,dest,RunId+3)
    IN /\ ~WindowTop9(eli.window).open
       /\ CompleteApproachRunView6(f,r,eli.approach,eli.layout,rezzed,RunId+3,TRUE)
       /\ remote'=[remote EXCEPT !.run=r]
       /\ eli'=[eli EXCEPT !.window= <<>>, !.stage=IF EliIsRezzed THEN "OpenEncounter" ELSE "Movement"]

EliSubs == [i \in 1..Len(EliFacts.subroutines) |-> 100*RunId+i]
OpenEliEncounter ==
    LET r == remote.run
        f == OpenEncounter6(r.phaseId,EliObject,r.id,FALSE,<<"Run",r.id>>,EliSubs)
        begun == [f EXCEPT !.stage="BeginReactions"]
        e == [begun EXCEPT !.stage="Paid", !.paidReached=TRUE]
        paid == RunStep(r,"6.9.3b")
        w == ProtectedWindow(paid,eli.approach,3)
        event == [tag |-> "EncounterIce", encounterId |-> e.id, ice |-> EliObject, runId |-> r.id]
    IN /\ BeginEncounter6(f,begun,EliIsRezzed,{event})
       /\ BeginEncounterPaid6(begun,e,TRUE,{})
       /\ OpenProtectedPriority(paid,eli.approach,3,w)
       /\ remote'=[remote EXCEPT !.run=paid]
       /\ eli'=[eli EXCEPT !.encounter=e, !.window=w, !.stage="EncounterPaid"]

BreakTargets(e) == SubIds6(e.order) \ e.broken
BreakMenu(w,clicks) ==
    IF w.open /\ w.stage="Ready" /\ w.priority=Runner /\ w.site.step="6.9.3b" /\
       EliIsRezzed /\ clicks>=EliFacts.clicksPerBreak
    THEN BreakTargets(eli.encounter) ELSE {}
PayEliBreak ==
    LET w == WindowTop9(eli.window)
        tx == 30+w.reception
        option == PriorityOption9(tx,"RegularPaid",Runner,1,0,ObjectAbilitySource9(EliObject),EliObject,{})
        stack == <<StartPriorityOptionFrame9(w,option,tx)>>
    IN /\ BreakMenu(w,flow.clicks[Runner])#{}
       /\ ~IsAction5(TRUE,EliBreakCost)
       /\ StartProtectedOption(w,option,tx,stack)
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-EliFacts.clicksPerBreak]
       /\ eli'=[eli EXCEPT !.window=stack, !.stage="BreakCheckpoint"]

DrainEliBreakCost ==
    LET w == WindowTop9(eli.window)
        payment == ProtectedOptionPayment(w)
    IN /\ w.stage="Resolving" /\ w.busy.controller=Runner /\ w.busy.target=EliObject
       /\ eli.breakPayment= <<>>
       /\ PriorityPaymentMatches9(w,payment)
       /\ eli'=[eli EXCEPT !.breakPayment=payment, !.stage="BreakResolve"]

ResolveEliBreakTarget(sub) ==
    LET w == WindowTop9(eli.window)
        e == eli.encounter
        after == WithFullyBreak6([e EXCEPT !.broken=@ \cup {sub}, !.brokenBy[sub]=EliObject])
        events == NewFullyBreakEvents6(e,after)
        stack == <<CompletePriorityOptionFrame9(w)>>
        paid == [open |-> TRUE, kind |-> "Paid", step |-> w.site.step, phaseId |-> remote.run.phaseId, priority |-> Runner]
    IN /\ eli.stage="BreakResolve" /\ sub \in BreakTargets(e)
       /\ PaidBreakEncounterSubs6(e,after,paid,{sub},EliObject,
                                 w.busy.controller=Runner /\ w.busy.target=EliObject,
                                 PriorityPaymentMatches9(w,eli.breakPayment),events)
       /\ ReturnProtectedOptionWithPayment(w,stack,eli.breakPayment)
       /\ eli'=[eli EXCEPT !.encounter=after, !.fullyEvents=@ \cup events,
                            !.window=stack, !.breakOrder=Append(@,sub), !.breakPayment= <<>>,
                            !.stage="EncounterPaid"]
ResolveEliBreak == \E sub \in BreakTargets(eli.encounter) : ResolveEliBreakTarget(sub)
FinishEncounterPaid ==
    LET f == eli.encounter
        e == [f EXCEPT !.stage="Subroutines"]
    IN /\ CloseEncounterPaid6(f,e,~WindowTop9(eli.window).open)
       /\ remote'=[remote EXCEPT !.run.step="6.9.3c"]
       /\ eli'=[eli EXCEPT !.window= <<>>, !.encounter=e, !.stage="Subroutines"]

EliControl(r,encounter) ==
    [run |-> r, phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId}, encounter |-> encounter,
     accesses |-> EmptyRemoteMap, breaches |-> EmptyRemoteMap,
     abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
     windowCleanupDue |-> FALSE, onlyWindowCleanup |-> FALSE, phaseStepsSkipped |-> FALSE,
     redirect |-> NoRunRedirect6, redirectStage |-> "None", redirectCheckpointDue |-> FALSE]
ResolveEliSubroutine ==
    LET f == eli.encounter
        sub == NextEncounterSub6(f)
        r == remote.run
        next == r.phaseId
    IN IF sub=0 THEN
          LET e == [f EXCEPT !.stage="Complete"]
              done == RunStep(r,"6.9.3e")
              movement == RunPhase(done,"6.9.4a",RunId+4)
          IN /\ CompleteEncounter6(f,e,TRUE)
             /\ CompleteOrdinaryEncounterRunView6(done,movement,e,RunId+4,TRUE)
             /\ remote'=[remote EXCEPT !.run=movement]
             /\ eli'=[eli EXCEPT !.encounter=e, !.stage="Movement"]
       ELSE
          LET e == [f EXCEPT !.resolved=@ \cup {sub}]
              control == EliControl(r,next)
              ended == EndRunOutcome6(control,RunId+9)
              aborted == [e EXCEPT !.aborted=TRUE, !.stage="Complete"]
          IN /\ EliFacts.subroutines[sub-100*r.id]="EndRun"
             /\ ResolveEncounterSub6(f,e,sub,TRUE)
             /\ EndTheRun6(control,ended,RunId+9,TRUE,EndRunEffectEvents6(control))
             /\ f.id \in ended.abortedEncounters
             /\ remote'=[remote EXCEPT !.run=ended.run]
             /\ eli'=[eli EXCEPT !.encounter=aborted, !.stoppedBy=sub, !.endControl=ended, !.stage="RunEnd"]

BeginEliPass ==
    LET r == remote.run
        from == IF EliIsRezzed THEN "Encounter" ELSE "Approach"
        encounterId == IF EliIsRezzed THEN eli.encounter.id ELSE 0
        f == OpenMovement6(r,from,EliObject,encounterId,TRUE)
        m == [f EXCEPT !.begun=TRUE, !.passedIce=EliObject, !.passedAll=TRUE]
        r2 == RunStep(r,"6.9.4c")
        events == {[tag |-> tag, runId |-> r.id, phaseId |-> r.phaseId, ice |-> EliObject] :
                     tag \in {"PassIce","PassAllIce"}}
    IN /\ BeginMovement6(r,f,m,eli.layout,events)
       /\ NoEliRezAt(RunStep(r,"6.9.4b"),eli.approach,4)
       /\ remote'=[remote EXCEPT !.run=r2]
       /\ eli'=[eli EXCEPT !.movement=m, !.passEvents=events, !.stage="JackChoice"]

JackOutProtected ==
    LET r == remote.run
        control == EliControl(r,0)
        ended == [EndRunOutcome6(control,RunId+9) EXCEPT !.run.jackedOut=TRUE]
    IN /\ MovementJackOut6(control,ended,eli.movement,eli.layout,eli.layout,
                           RunId+9,TRUE,TRUE,TRUE,EndRunEffectEvents6(control))
       /\ remote'=[remote EXCEPT !.run=ended.run]
       /\ eli'=[eli EXCEPT !.endControl=ended, !.stage="RunEnd"]

ContinueProtected ==
    LET r == remote.run
        m == eli.movement
        declined == [m EXCEPT !.declined=TRUE]
        inward == RunStep(r,"6.9.4d")
        moved == [inward EXCEPT !.position="None"]
        m2 == [declined EXCEPT !.advanced=TRUE]
        approached == [m2 EXCEPT !.approachedServer=TRUE]
        done == RunStep(moved,"6.9.4h")
        next == [RunPhase(done,"6.9.5a",RunId+5) EXCEPT !.reachedSuccess=TRUE]
        event == [tag |-> "ApproachServer", runId |-> r.id, phaseId |-> r.phaseId, server |-> r.attacked]
    IN /\ DeclineMovementJackOut6(r,m,declined,TRUE)
       /\ AdvanceMovement6(inward,moved,declined,m2,eli.layout,eli.layout)
       /\ NoEliRezAt(RunStep(moved,"6.9.4e"),eli.approach,5)
       /\ ApproachServer6(RunStep(moved,"6.9.4g"),m2,approached,{event})
       /\ CompleteMovementRunView6(done,next,approached,RunId+5,TRUE)
       /\ remote'=[remote EXCEPT !.run=next, !.stage="Success"]
       /\ eli'=[eli EXCEPT !.movement=approached, !.stage="ProtectedBreach"]

FinishProtectedBreach ==
    LET cp == remote.checkpoint
        h == [cp EXCEPT !.owed=Drop(@,4), !.done=@ \cup {"10.3.1d","10.3.1e","10.3.1f","10.3.1g"},
                        !.point="10.3.1h"]
        i == [h EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1h"}, !.point="10.3.1i"]
        c == [i EXCEPT !.owed= <<>>, !.done=@ \cup SetupRange(i.owed), !.point="10.3.2", !.phase="Completed"]
        a == remote.access
        completeSteal == [a EXCEPT !.stealResolving=FALSE, !.stealDone=TRUE]
        returnedAccess == [completeSteal EXCEPT !.returned=TRUE]
        b == remote.breach
        drained == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0, !.selectedSource="None", !.currentAccessId=0]
        repeat == [drained EXCEPT !.step="7.5.6"]
        recheck == [repeat EXCEPT !.step="7.5.4"]
        done == [recheck EXCEPT !.step="7.5.7"]
        ended == [done EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
        s == [OpenSuccess6(remote.run) EXCEPT !.declarationProcessed=TRUE, !.breachChosen=TRUE]
        confirmed == [s EXCEPT !.breachFinished=TRUE]
        ending == [confirmed EXCEPT !.run.step="6.9.5c"]
        next == [ending EXCEPT !.run=RunPhase(@,"6.9.6a",RunId+9), !.run.ending=TRUE]
        control == EliControl(next.run,0)
    IN /\ CheckpointRemoteCleanup103(h,i,remote.servers,remote.servers,remote.objects,EmptyRemoteMap,cp.snapshotId)
       /\ FixtureServer \in DOMAIN remote.servers
       /\ FinishAccessSteal7(a,completeSteal,c.phase="Completed")
       /\ ReturnAccessToCaller7(completeSteal,returnedAccess,TRUE,BreachAccessCaller7(b))
       /\ FinishBreachAccessInstruction7(b,drained,returnedAccess.returned)
       /\ AdvanceBreachStep7(drained,repeat,TRUE,TRUE)
       /\ AdvanceBreachStep7(repeat,recheck,TRUE,TRUE)
       /\ SkipBreachSelection7(recheck,done,OpenCandidateMemory7(recheck,remote.objects),
                               remote.objects,<<>>,{},FALSE,TRUE)
       /\ CompleteNormalBreach7(done,ended,TRUE,{BreachEndEvent7(done)})
       /\ ReturnBreachToCaller7(ended,returned,TRUE,<<"RulesBreach",remote.run.id>>)
       /\ FinishRulesBreachInstruction6(s,confirmed,returned.returned)
       /\ CompleteSuccessRunView6(ending,next,RunId+9,TRUE)
       /\ remote'=[remote EXCEPT !.run=next.run, !.breach=returned, !.access=returnedAccess,
                                  !.checkpoint=c, !.stage="ProtectedRun"]
       /\ eli'=[eli EXCEPT !.endControl=control, !.stage="RunEnd"]

CloseProtectedRun ==
    LET r == remote.run
        f == OpenRunEnd6(eli.endControl,<<>>)
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        result == [funded EXCEPT !.run.step="6.9.6c"]
        unsuccessful == ~r.reachedSuccess /\ r.attacked \in DOMAIN remote.servers
        declared == [result EXCEPT !.resultDeclared=TRUE, !.run.unsuccessful=unsuccessful]
        end == [declared EXCEPT !.run.step="6.9.6d"]
        done == [end EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        returned == [done EXCEPT !.returned=TRUE]
        action == [round.action EXCEPT !.status="Effects", !.nested="None"]
        actionDone == [action EXCEPT !.status="Complete"]
        bad == IF unsuccessful THEN {[tag |-> "UnsuccessfulRun", runId |-> r.id, server |-> r.attacked]} ELSE {}
    IN /\ FinishRunEndWindows6(f,windows)
       /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,declared,remote.servers,bad)
       /\ CompleteRun6(end,done,IF r.successful THEN remote.breach.returned /\ remote.access.returned ELSE TRUE,
                  {[tag |-> "RunEnds",runId |-> r.id],RunPhaseEndEvent6(r)},{r.id})
       /\ ReturnRunToCaller6(done,returned,TRUE,<<"Action",cursor.turn.id,round.action.id>>)
       /\ ActionNestedReturn5(round.action,action,NestedRunId,returned.returned)
       /\ ActionComplete5(action,actionDone,TRUE)
       /\ remote'=[remote EXCEPT !.run=returned.run, !.stage="Turn"]
       /\ eli'=[eli EXCEPT !.stage="AfterRun", !.returnedRun=returned,
                            !.afterRun= <<board.pool,flow.clicks,round.completed+1>>]
       /\ round'=[round EXCEPT !.action=actionDone, !.completed=@+1]
       /\ flow'=[flow EXCEPT !.status="RunnerActionReactions"]
       /\ UNCHANGED <<board,cursor,loop>>

CarryTurn ==
    /\ RoundMove
    /\ IF flow.status="DiscardEntry" THEN discardState'.fixture="Standard" ELSE TRUE
    /\ IF flow.status="RunnerEntry" THEN round'.fixture="Standard" ELSE TRUE

ChooseEliFunding ==
    \E f \in {"Ordinary","LowCorp"} :
       \E delay \in IF f="Ordinary" THEN {0,2,3} ELSE {0} :
           /\ eli'=[eli EXCEPT !.funding=f, !.delay=delay]
           /\ UNCHANGED remoteVars
AdvanceProtectedTurn ==
    CASE remote.stage#"Turn" -> RemoteMove /\ UNCHANGED eli
      [] flow.status="Action" /\ round.handoff# <<>> ->
                ResetProtectedTurn /\ UNCHANGED <<profile,installed,decisions,mode,allotment>>
      [] flow.status="TakeAction" ->
           /\ RemoteActionContext
           /\ CASE cursor.turn.id=1 /\ loop.starts=0 -> PayInstallClick /\ UNCHANGED <<round,eli>>
                [] cursor.turn.id=1 /\ loop.starts=1 -> PaySecondInstall
                [] eli.funding="LowCorp" /\ eli.advances<3 -> PayAdvancement
                [] OTHER -> ActionStep /\ loop'.frame.key=BasicActionKey5(Corp,"Draw") /\ UNCHANGED <<round,remote,eli>>
      [] flow.status="ResolveAction" /\ loop.frame.key=BasicActionKey5(Corp,"Install") ->
                StartInstallProcedure /\ RemoteActionContext /\ UNCHANGED <<round,eli>>
      [] flow.status="ResolveAction" /\ loop.frame.key=BasicActionKey5(Corp,"Advance") ->
                PlaceAdvancement /\ RemoteActionContext
      [] flow.status="RunnerPayAction" /\ RunIsDue ->
                PayProtectedRun /\ RemoteActionContext
      [] flow.status="RunnerEffect" /\ round.action.key=BasicActionKey5(Runner,"Run") ->
                /\ OpenPaidRun /\ RemoteActionContext
                /\ eli'=[eli EXCEPT !.stage="Initiation"]
      [] OTHER -> CarryTurn /\ UNCHANGED <<remote,eli>>

ChooseApproachPaid ==
    LET w == WindowTop9(eli.window)
    IN CASE ~w.open -> FinishEliApproach /\ UNCHANGED board
         [] w.stage="NeedCheckpoint" -> PaidReception /\ UNCHANGED <<board,remote>>
         [] w.stage="Ready" -> PayEliRez \/ (PaidPass /\ UNCHANGED <<board,remote>>)
         [] OTHER -> FALSE
ChooseEncounterPaid ==
    LET w == WindowTop9(eli.window)
    IN CASE ~w.open -> FinishEncounterPaid /\ UNCHANGED flow
         [] w.stage="NeedCheckpoint" -> PaidReception /\ UNCHANGED <<flow,remote>>
         [] w.stage="Ready" -> (PayEliBreak /\ UNCHANGED remote) \/ (PaidPass /\ UNCHANGED <<flow,remote>>)
         [] OTHER -> FALSE

EliMove ==
    CASE eli.funding="Unselected" -> ChooseEliFunding
      [] eli.stage="Turns" -> AdvanceProtectedTurn
      [] eli.stage="IceAction" ->
           /\ RemoteActionContext
           /\ IF flow.status="ResolveAction" THEN StageIce
              ELSE CarryTurn /\ UNCHANGED <<remote,eli>>
      [] eli.stage="ProtectedBreach" ->
           IF remote.stage="RetireRemote"
           THEN /\ FinishProtectedBreach /\ RemoteActionContext /\ UNCHANGED <<board,cursor,flow,loop,round>>
           ELSE /\ RemoteMove
                /\ IF remote.stage="StealAgenda" THEN eli'=[eli EXCEPT !.onAgenda=0] ELSE UNCHANGED eli
      [] eli.stage="AfterRun" ->
           /\ CarryTurn /\ UNCHANGED remote
           /\ IF flow'.status="RoundPaidReady" THEN eli'=[eli EXCEPT !.stage="Done"] ELSE UNCHANGED eli
      [] OTHER ->
           /\ RemoteActionContext
           /\ CASE eli.stage="RunEnd" -> CloseProtectedRun
                [] eli.stage="EncounterPaid" -> ChooseEncounterPaid /\ UNCHANGED <<board,cursor,loop,round>>
                [] OTHER ->
                     /\ UNCHANGED <<cursor,round>>
                     /\ CASE eli.stage="ReturnIce" -> ReturnIce /\ UNCHANGED <<board,remote>>
                          [] OTHER ->
                               /\ UNCHANGED loop
                               /\ CASE eli.stage="DeclareIce" -> DeclareIce /\ UNCHANGED <<board,flow,remote>>
                                    [] eli.stage="PayIce" -> PayIce /\ UNCHANGED <<flow,remote>>
                                    [] eli.stage="IceCostCheckpoint" -> DrainIceCost /\ UNCHANGED <<board,flow,remote>>
                                    [] eli.stage="SetIce" -> SetIce /\ UNCHANGED <<board,flow>>
                                    [] eli.stage="ApproachPaid" -> ChooseApproachPaid /\ UNCHANGED flow
                                    [] eli.stage="RezCheckpoint" -> DrainEliRez /\ UNCHANGED <<board,flow,remote>>
                                    [] eli.stage="RezFlip" -> FlipEli /\ UNCHANGED <<board,flow>>
                                    [] OTHER ->
                                         /\ UNCHANGED <<board,flow>>
                                         /\ CASE eli.stage="Initiation" -> ProtectedInitiation
                                              [] eli.stage="OpenApproach" -> OpenEliApproach
                                              [] eli.stage="OpenEncounter" -> OpenEliEncounter
                                              [] eli.stage="BreakCheckpoint" -> DrainEliBreakCost /\ UNCHANGED remote
                                              [] eli.stage="BreakResolve" -> ResolveEliBreak /\ UNCHANGED remote
                                              [] eli.stage="Subroutines" -> ResolveEliSubroutine
                                              [] eli.stage="Movement" -> BeginEliPass
                                              [] eli.stage="JackChoice" -> JackOutProtected \/ ContinueProtected
                                              [] OTHER -> FALSE

EliFinished == eli.stage="Done"
EliNext == EliMove \/ (EliFinished /\ UNCHANGED eliVars)
EliSpec == EliInit /\ [][EliNext]_eliVars /\ WF_eliVars(EliMove)
EventuallyReturnFromEli == <>EliFinished

EliInventory ==
    IF ~board.gameStarted THEN PhysicalInventory ELSE
    LET objects == remote.objects
        liveCards == {objects[id].card : id \in DOMAIN objects}
        corp == board.deck[Corp] \o board.hand[Corp] \o flow.aside \o flow.discard
        runner == board.deck[Runner] \o board.hand[Runner]
    IN /\ SetupRange(corp) \cup liveCards=1..45
       /\ Len(corp)+Cardinality(DOMAIN objects)=45
       /\ SetupRange(corp) \cap liveCards={}
       /\ Len(runner)=45 /\ SetupRange(runner)=46..90
       /\ ServerRegistryValid4(remote.servers)
       /\ PositionLayoutValid6(eli.layout,ProtectingIceForPositions6(objects))
       /\ (EliIsInstalled => eli.layout.orders[FixtureServer]= <<EliPosition>>)
       /\ (EliObject \in DOMAIN objects =>
               /\ objects[EliObject].card=EliCard /\ objects[EliObject].kind="Ice"
               /\ objects[EliObject].subtypes=EliFacts.subtypes /\ RezCacheValid8(objects[EliObject]))
       /\ (EliIsRezzed => eli.rezCount=1 /\ eli.rez.returned)
       /\ (eli.iceInstall# <<>> /\ eli.iceInstall.returned =>
                 eli.icePayment.basePart.exists /\ eli.icePayment.basePart.amount=0
                 /\ eli.icePayment.paidSomething /\ eli.icePayment.checkpointRequired)

BreakPending == eli.stage \in {"BreakCheckpoint","BreakResolve"}
EliBreakTiming ==
    /\ IF eli.stage="BreakResolve" THEN
          PriorityPaymentMatches9(WindowTop9(eli.window),eli.breakPayment)
       ELSE eli.breakPayment= <<>>
    /\ IF eli.encounter= <<>> THEN eli.breakOrder= <<>> /\ ~BreakPending
       ELSE
           /\ SetupRange(eli.breakOrder)=eli.encounter.broken
           /\ Len(eli.breakOrder)=Cardinality(eli.encounter.broken)
           /\ IF BreakPending THEN
                 LET w == WindowTop9(eli.window) IN
                 /\ w.stage="Resolving" /\ w.busy.kind="RegularPaid"
                 /\ w.busy.controller=Runner /\ w.busy.target=EliObject
                 /\ w.busyTransaction#0
              ELSE TRUE

EliEconomy ==
    /\ eli.onAgenda \in 0..eli.advances /\ eli.advances \in 0..3
    /\ (board.gameStarted /\ eli.funding#"Unselected" =>
            board.pool[Corp]=5-eli.advances-(IF eli.advancePaid THEN 1 ELSE 0)-(IF eli.rez= <<>> THEN 0 ELSE RezCost))
    /\ IF eli.beforeRun= <<>> THEN TRUE ELSE
          LET before == eli.beforeRun[2][Runner]
              count == Len(eli.breakOrder)+(IF BreakPending THEN 1 ELSE 0)
          IN /\ eli.beforeRun[1][Corp]=IF eli.funding="Ordinary" THEN 5 ELSE 2
             /\ before=4-eli.delay
             /\ flow.clicks[Runner]=before-1-count
             /\ Len(eli.breakOrder)=Cardinality(SetupRange(eli.breakOrder))
             /\ count \in 0..2 /\ flow.clicks[Runner]>=0
             /\ (eli.funding="LowCorp" => ~EliIsRezzed /\ eli.rez= <<>>)
             /\ (eli.stage \in {"RezCheckpoint","RezFlip"} => ~EliIsRezzed /\ remote.objects[EliObject].face="Down")

EliVisibleIce(viewer) ==
    LET o == remote.objects[EliObject]
        visible == PlayCardVisible4(o,viewer,Corp,FALSE)
    IN [position |-> o.position, face |-> o.face,
        title |-> IF visible THEN CardFaces[o.card].name ELSE "Hidden",
        strength |-> IF visible THEN EliFacts.strength ELSE 0,
        subroutines |-> IF visible THEN EliFacts.subroutines ELSE <<>>]

EliObservations ==
    /\ (EliIsInstalled =>
         /\ EliVisibleIce(Corp).title="Eli 1.0"
         /\ EliVisibleIce(Runner)=
                [position |-> EliPosition, face |-> IF EliIsRezzed THEN "Up" ELSE "Down",
                 title |-> IF EliIsRezzed THEN "Eli 1.0" ELSE "Hidden",
                 strength |-> IF EliIsRezzed THEN 4 ELSE 0,
                 subroutines |-> IF EliIsRezzed THEN <<"EndRun","EndRun">> ELSE <<>>])
    /\ RemoteObservations
    /\ IF eli.stage \in {"ApproachPaid","EncounterPaid"} THEN
         LET w == WindowTop9(eli.window) IN
           /\ (w.stage="Ready" /\ eli.stage="ApproachPaid" =>
                    EliRezMenu(w,board.pool)=
                       IF w.priority=Corp /\ ~EliIsRezzed /\ eli.funding="Ordinary" THEN {EliObject} ELSE {})
           /\ (w.stage="Ready" /\ eli.stage="EncounterPaid" =>
                   BreakMenu(w,flow.clicks[Runner])=
                      IF w.priority=Runner /\ flow.clicks[Runner]>0
                      THEN SubIds6(EliSubs) \ eli.encounter.broken ELSE {})
       ELSE TRUE

EliOutcome ==
    IF ~EliFinished THEN TRUE ELSE
    LET r == remote.run
        played == Len(eli.breakOrder)
        points == ScoreAreaPoints4(remote.objects,Runner,EffectiveRemotePoints)
    IN /\ r.complete /\ eli.returnedRun.returned /\ round.action.nested="None"
       /\ flow.status="RoundPaidReady" /\ cursor.step="5.7.1e" /\ flow.priority=Runner
       /\ r.caller= <<"Action",cursor.turn.id,eli.delay+1>>
       /\ round.completed=eli.delay+1 /\ round.drained=round.completed
       /\ EliIsInstalled /\ FixtureServer \in DOMAIN remote.servers
       /\ flow.winner="None" /\ ~ENABLED EliMove
       /\ r.successful # r.unsuccessful
       /\ points=(IF r.successful THEN 2 ELSE 0)
       /\ (r.successful => /\ ~InstalledAgenda /\ eli.onAgenda=0 /\ remote.breach.returned /\ remote.access.returned
                           /\ remote.checkpoint.outcome="Playing" /\ remote.checkpoint.phase="Completed")
       /\ (r.unsuccessful => /\ InstalledAgenda /\ eli.onAgenda=eli.advances
                             /\ remote.breach= <<>> /\ remote.access= <<>>)
       /\ IF eli.stoppedBy#0 THEN
              /\ ~r.successful /\ ~r.jackedOut /\ eli.passEvents={}
              /\ eli.encounter.aborted /\ eli.encounter.resolved={eli.stoppedBy}
              /\ eli.stoppedBy=NextEncounterSub6([eli.encounter EXCEPT !.resolved={}])
          ELSE
              /\ r.successful # r.jackedOut /\ Cardinality(eli.passEvents)=2
              /\ eli.movement.passedIce=EliObject /\ eli.movement.passedAll
              /\ IF EliIsRezzed THEN
                   /\ eli.encounter.fullyBroken /\ eli.encounter.resolved={}
                   /\ PassAfterFullyBreak6(MovementPassEdge6(eli.movement),
                     {[runId |-> r.id, encounterId |-> eli.encounter.id, ice |-> EliObject]})
                 ELSE eli.movement.from="Approach"
       /\ IF EliIsRezzed THEN
              /\ eli.encounter.id#0 /\ (eli.encounter.fullyBroken=(played=2))
              /\ (played=2 => eli.encounter.fullyBy={EliObject} /\ Cardinality(eli.fullyEvents)=1)
              /\ (~eli.encounter.fullyBroken => eli.fullyEvents={})
          ELSE eli.encounter= <<>> /\ played=0 /\ eli.fullyEvents={}
=============================================================================
