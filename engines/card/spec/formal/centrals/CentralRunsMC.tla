---------------------------- MODULE CentralRunsMC -----------------------------
EXTENDS RemoteVictoryMC

VARIABLE central
centralVars == <<remoteVars,central>>
RootCard == 11
RootObject == 111
LateCard == 14
LateObject == 214
TrashedRoot == 221
RootCost == CardFaces[RootCard].trashCost
CentralFaces ==
    [c \in 1..101 |-> IF c=RootCard
        THEN [ProfileCard(c) EXCEPT !.kind="Upgrade", !.name="Fixture Root Upgrade"] @@ [trashCost |-> 2, rezCost |-> 1]
        ELSE ProfileCard(c)]
CentralDecks ==
    [p \in SetupPlayers |-> IF p=Corp
        THEN [i \in 1..35 |-> i+10] \o [i \in 1..10 |-> i]
        ELSE [i \in 1..45 |-> i+45]]
CentralInit ==
    /\ RemoteInit
    /\ central=[target |-> "Pending", modified |-> FALSE, stage |-> "Turns",
                 archiveFaces |-> EmptyRemoteMap, late |-> FALSE, hqRequests |-> 0,
                 handles |-> <<>>, trashPayment |-> <<>>, rootTrashed |-> FALSE,
                 memory |-> EmptyRemoteMap, arrived |-> <<>>,
                 saved |-> <<>>, receipts |-> <<>>, returned |-> <<>>]
CentralTarget == central.target
CentralDeck == board.deck[Corp]

ZoneCard(card,zone,face) ==
    [HandAgenda(card) EXCEPT !.zone=zone, !.loc=zone, !.face=face, !.hasTrashCost=card=RootCard]
ArchiveObject(f,card) ==
    CASE card=LateCard /\ card \in SetupRange(f.discard) -> LateObject
      [] card=RootCard /\ card \in SetupRange(f.discard) -> TrashedRoot
      [] OTHER -> card
ArchivePhysical(id) ==
    CASE id=LateObject -> LateCard [] id=TrashedRoot -> RootCard [] OTHER -> id
ArchiveFace(c,id) == IF id \in DOMAIN c.archiveFaces THEN c.archiveFaces[id] ELSE "Down"
BoardObjects(b,f,c,extra) ==
    LET deck == SetupRange(b.deck[Corp])
        hand == SetupRange(b.hand[Corp])
        archive == {ArchiveObject(f,card) : card \in SetupRange(f.discard)}
    IN [id \in deck \cup hand \cup archive \cup DOMAIN extra |->
          CASE id \in DOMAIN extra -> extra[id]
            [] id \in deck -> ZoneCard(id,"CorpDeck","None")
            [] id \in hand -> ZoneCard(id,"CorpHand","None")
            [] OTHER -> ZoneCard(ArchivePhysical(id),"CorpDiscard",ArchiveFace(c,id))]
LiveCentralObjects == BoardObjects(board,flow,central,remote.objects)
RootLocation ==
    [NoInstallDestination8 EXCEPT !.area="Root", !.loc="CentralRoot",
                                  !.server=CentralTarget, !.serverKind="Central"]

SelectCentralFixture ==
    \E target \in CentralServers4 :
      \E modified \in BOOLEAN :
        /\ central'=[central EXCEPT !.target=target, !.modified=modified]
        /\ UNCHANGED remoteVars

PayRootInstall ==
    LET key == BasicActionKey5(Corp,"Install")
        a == NewAction5(loop.starts+1,Corp,key)
    IN /\ RootCard \in SetupRange(board.hand[Corp])
       /\ BasicCardTarget5(Corp,"Install",CardFaces[RootCard].kind,"HQ",FALSE)
       /\ cursor.decision="Action" /\ flow.clicks[Corp]>=1
       /\ ActionStart5(cursor.turn,Corp,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,
                          loop.starts=loop.finishes,a.id,key,a)
       /\ flow'=[flow EXCEPT !.clicks[Corp]=@-1, !.status="CostCheckpoint"]
       /\ loop'=[loop EXCEPT !.starts=@+1, !.frame=a]
       /\ UNCHANGED <<board,cursor,remote,round,central>>

InstallCentralRoot ==
    LET objects == LiveCentralObjects
        caller == <<"Action",cursor.turn.id,loop.frame.id>>
        f == OpenInstall8(1,RootCard,Corp,"Down",caller,"None")
        staged == InstallStagingRow8(objects[RootCard],"Down",TRUE)
        inPlay == ObjectOverlay(RemoveKey(objects,RootCard),RootObject,staged)
        b == [f EXCEPT !.object=RootObject, !.stage="8.5.16b"]
        c == [b EXCEPT !.destination=RootLocation, !.stage="8.5.16c"]
        d == [c EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(staged,"Down",inPlay,RootLocation,0)
        receipt == [id |-> 2, procedureId |-> f.id, object |-> RootObject,
                    basePart |-> base, installCostIgnored |-> FALSE, allPaid |-> TRUE,
                    paidSomething |-> FALSE, checkpointRequired |-> FALSE]
        cost == [d EXCEPT !.stage="CostBarrier", !.transaction=receipt.id]
        e == [cost EXCEPT !.stage="8.5.16e"]
        finalObjects == [inPlay EXCEPT ![RootObject]=[WithCardLocation8(@,RootLocation) EXCEPT !.installed=TRUE]]
        done == [e EXCEPT !.stage="8.5.16f"]
        completed == [done EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
        verified == [completed EXCEPT !.verificationDone=TRUE]
        returned == [verified EXCEPT !.returned=TRUE]
        action == [loop.frame EXCEPT !.status="Complete"]
    IN /\ BeginInstall8(f,b,objects,inPlay,RootObject,DOMAIN objects,TRUE,FALSE,TRUE)
       /\ DeclareInstallDestination8(b,c,inPlay,RootLocation,FALSE,remote.servers,
                                      remote.usedServers,FALSE,TRUE,CentralServers4,{})
       /\ FinishInstallLikeTrash8(c,d,inPlay,{},{},
              [id \in DOMAIN inPlay |-> inPlay[id].kind],[id \in DOMAIN inPlay |-> Corp],LAMBDA ids : 0,TRUE)
       /\ ~base.exists
       /\ PayInstallStep8(d,cost,inPlay,receipt,0,TRUE)
       /\ DrainInstallCostBarrier8(cost,e,receipt.id,0,TRUE)
       /\ InstallAtDestination8(e,done,inPlay,finalObjects,remote.servers,remote.servers,remote.usedServers,{},TRUE)
       /\ FinishInstall8(done,completed,finalObjects,{InstallBeginEvent8(done)})
       /\ VerifyInstalledCard8(completed,verified,FALSE,FALSE,EmptyRemoteMap)
       /\ ReturnInstallToCaller8(verified,returned,TRUE,caller)
       /\ ActionComplete5(loop.frame,action,returned.returned)
       /\ board'=[board EXCEPT !.hand[Corp]=RetainHand(@,{RootCard})]
       /\ remote'=[remote EXCEPT !.objects=ObjectOverlay(@,RootObject,finalObjects[RootObject]), !.install=returned]
       /\ loop'=[loop EXCEPT !.frame=action, !.finishes=@+1]
       /\ flow'=[flow EXCEPT !.status="AfterAction"]
       /\ UNCHANGED <<cursor,round,central>>

PayCentralRun ==
    LET key == BasicActionKey5(Runner,"Run")
        a == NewAction5(1,Runner,key)
    IN /\ cursor.decision="Action" /\ flow.clicks[Runner]>=1
       /\ ServerRunTargetGate4(Runner,remote.servers,CentralTarget,TRUE)
       /\ ActionStart5(cursor.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,a.id,key,a)
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-1, !.status="RunnerCostReactions"]
       /\ round'=[round EXCEPT !.action=a]
       /\ UNCHANGED <<board,cursor,loop,remote,central>>

CentralTurnStep ==
    CASE flow.status="TakeAction" ->
              /\ RemoteActionContext
              /\ IF loop.starts=0 THEN PayRootInstall
                  ELSE ActionStep /\ loop'.frame.key=BasicActionKey5(Corp,"Draw") /\ UNCHANGED <<round,remote,central>>
      [] flow.status="ResolveAction" /\ loop.frame.key=BasicActionKey5(Corp,"Install") ->
              InstallCentralRoot /\ RemoteActionContext
      [] flow.status="RunnerPayAction" -> PayCentralRun /\ RemoteActionContext
      [] flow.status="RunnerEffect" ->
              /\ OpenPaidRun /\ RemoteActionContext
              /\ central'=[central EXCEPT !.stage="Initiation", !.saved= <<board,flow>>]
      [] OTHER ->
              /\ RoundMove
              /\ IF flow.status="DiscardEntry"
                   THEN discardState'.fixture="Standard" /\ discardState'.selected={12,13}
                   ELSE TRUE
              /\ IF flow.status="RunnerEntry" THEN round'.fixture="Standard" ELSE TRUE
              /\ UNCHANGED <<remote,central>>

\* Empty paid windows, except for the optional eligible defender rez. In this
\* fixture the defender always passes their optional opportunity.
CentralPasses(r,serial) ==
    LET site == RunPrioritySite9(cursor.turn,r,OpenApproach6(r),RemoteLayout,[run |-> r, returned |-> FALSE])
        id == 600+serial
        w == NewPriorityWindow9(id,"Paid",site,EmptyRemoteMap,0,NoTimingRef9,EmptyRemoteMap,0)
        opening == [tag |-> "PriorityWindowOpening", windowId |-> id, kind |-> "Paid", site |-> site,
                    members |-> {}, instances |-> EmptyRemoteMap, group |-> 0, beginning |-> NoTimingRef9,
                    instruction |-> EmptyRemoteMap, effectRevision |-> 0]
        first == [w EXCEPT !.stage="Ready", !.checkpoint=id*10+1]
        passed == PassPriorityFrame9(first)
        second == [passed EXCEPT !.stage="Ready", !.checkpoint=id*10+2]
        closed == PassPriorityFrame9(second)
        receipt(f,n) == [tag |-> "NormalPriorityCheckpoint", id |-> id*10+n, windowId |-> id,
                         reception |-> f.reception, player |-> f.priority, complete |-> TRUE, reactionsDrained |-> TRUE]
    IN /\ OpenPriorityWindow9(<<>>,<<w>>,id,"Paid",site,EmptyRemoteMap,opening,{})
       /\ CheckpointPriority9(<<w>>,<<first>>,receipt(w,1))
       /\ PassPriority9(<<first>>,<<passed>>,Runner,EmptyRemoteMap)
       /\ CheckpointPriority9(<<passed>>,<<second>>,receipt(passed,2))
       /\ PassPriority9(<<second>>,<<closed>>,Corp,EmptyRemoteMap)
       /\ ~closed.open

CentralInitiation ==
    LET f == OpenInitiation6(remote.run)
        announced == [f EXCEPT !.run.attacked=CentralTarget, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        start == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [start EXCEPT !.run.formalBegun=TRUE]
        position == RunStep(begun.run,"6.9.1d")
        paid == RunStep(position,"6.9.1e")
        done == RunStep(paid,"6.9.1f")
        movement == RunPhase(done,"6.9.4a",RunId+2)
    IN /\ AnnounceRunServer6(f,announced,CentralTarget,remote.servers,TRUE,TRUE,
                {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> CentralTarget]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(start,begun,{RunBeginEvent6(start.run)})
       /\ SetInitialRunnerPosition6(position,position,RemoteLayout,"6.9.1d")
       /\ CentralPasses(paid,1)
       /\ CompleteInitiationRunView6(done,movement,RemoteLayout,RunId+2,TRUE)
       /\ remote'=[remote EXCEPT !.run=movement]
       /\ central'=[central EXCEPT !.stage="Movement"]

CentralMovement ==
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
       /\ CentralPasses(RunStep(r,"6.9.4b"),2)
       /\ DeclineMovementJackOut6(decision,begun,declined,TRUE)
       /\ AdvanceMovement6(position,position,declined,advanced,RemoteLayout,RemoteLayout)
       /\ CentralPasses(RunStep(r,"6.9.4e"),3)
       /\ ApproachServer6(approach,advanced,approached,
                {[tag |-> "ApproachServer",runId |-> r.id,server |-> r.attacked,phaseId |-> r.phaseId]})
       /\ CompleteMovementRunView6(done,success,approached,RunId+3,TRUE)
       /\ remote'=[remote EXCEPT !.run=success]
       /\ central'=[central EXCEPT !.stage="BeginBreach"]

OpenCentralBreach ==
    LET f == OpenSuccess6(remote.run)
        declared == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        site == [declared EXCEPT !.run.step="6.9.5b"]
        chosen == [site EXCEPT !.breachChosen=TRUE]
        directive == [kind |-> "Breach", choice |-> "Breach", runId |-> f.run.id,
                      server |-> f.run.attacked, origin |-> "RulesRunBreach"]
        b == OpenBreach7(RunId+5,CentralTarget,CentralTarget,directive.runId,directive.origin,
                         <<"RulesBreach",f.run.id>>,{},BreachPolicy7("Normal",0))
        opened == [b EXCEPT !.active=TRUE, !.beginMet=TRUE]
        mem == OpenCandidateMemory7(opened,LiveCentralObjects)
        prepare == [opened EXCEPT !.step="7.5.2"]
    IN /\ DeclareSuccessfulRun6(f,declared,TRUE,
              {[tag |-> "SuccessfulRun",runId |-> f.run.id,server |-> f.run.attacked]})
       /\ ChooseRulesBreach6(site,chosen,"Breach",{"Breach"},TRUE,directive)
       /\ BeginBreachWithCandidates7(b,opened,mem,LiveCentralObjects,
                      0,DOMAIN remote.servers,TRUE,chosen.breachChosen,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(opened,prepare,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.run=chosen.run, !.breach=prepare]
       /\ central'=[central EXCEPT !.memory=mem, !.stage="PrepareBreach"]

PrepareCentral ==
    LET b == remote.breach
        archive == CorpZoneCards7(LiveCentralObjects,"CorpDiscard")
        flipped == [id \in archive |-> "Up"]
        post == IF CentralTarget="Archives" THEN [b EXCEPT !.archivesPrepared=TRUE] ELSE b
        c == IF CentralTarget="Archives" THEN [central EXCEPT !.archiveFaces=flipped] ELSE central
        limit == [post EXCEPT !.step="7.5.3"]
        \* The modified fixture supplies one already applicable additional access.
        extra == central.modified /\ CentralTarget#"Archives"
        amount == IF extra THEN [limit EXCEPT !.randomLimit=@+1] ELSE limit
        frozen == IF CentralTarget="Archives" THEN amount ELSE [amount EXCEPT !.limitSet=TRUE]
        ready == [frozen EXCEPT !.step="7.5.4"]
    IN /\ IF CentralTarget="Archives"
          THEN PrepareArchives7(b,post,LiveCentralObjects,BoardObjects(board,flow,c,remote.objects))
          ELSE TRUE
       /\ AdvanceBreachStep7(post,limit,TRUE,TRUE)
       /\ IF extra THEN AddAdditionalAccesses7(limit,amount,1,TRUE) ELSE TRUE
       /\ IF CentralTarget# "Archives" THEN FreezeBreachLimit7(amount,frozen,TRUE) ELSE TRUE
       /\ AdvanceBreachStep7(frozen,ready,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.breach=ready]
       /\ central'=[c EXCEPT !.stage="Menu"]

ActualCandidates == BreachCandidates7(remote.breach,central.memory,LiveCentralObjects,CentralDeck,{})
InternalCentralMenu == BreachPresentation7(remote.breach,ActualCandidates)
PublicCentralMenu ==
    LET inCentral == ActualCandidates.central
        archives == {<<"ArchivesSlot",i>> : i \in
                    {j \in 1..Len(flow.discard) : ArchiveObject(flow,flow.discard[j]) \in inCentral}}
    IN (IF RootObject \in InternalCentralMenu.specific THEN {<<"Root",CentralTarget,1>>} ELSE {})
       \cup CASE CentralTarget="HQ" -> IF InternalCentralMenu.randomHQOffered THEN {<<"RandomHQ">>} ELSE {}
              [] CentralTarget="R&D" -> IF inCentral#{} THEN {<<"NextDeckCard">>} ELSE {}
              [] OTHER -> archives

OfferedCentralOptions(viewer) == IF central.stage="Menu" /\ viewer=Runner THEN PublicCentralMenu ELSE {}

ChooseCentralCandidate(id,handle) ==
    LET b == remote.breach
        root == id \in ActualCandidates.roots
        source == IF root THEN "Root" ELSE "Central"
        selected == [b EXCEPT !.choices=Append(@,[object |-> id,source |-> source,chooser |-> Runner]),
                                  !.selectionPending=TRUE, !.selectedObject=id, !.selectedSource=source]
        doing == [selected EXCEPT !.step="7.5.5"]
        a == OpenAccess7(RunId+10+Len(b.choices),id,LiveCentralObjects[id],
                          remote.run.id,b.id,BreachAccessCaller7(b),{})
    IN /\ IF CentralTarget="HQ" /\ ~root
          THEN ChooseHQBreachCard7(b,selected,ActualCandidates,id,0,FALSE,id \in ActualCandidates.central)
          ELSE ChooseSpecificBreachCard7(b,selected,id,ActualCandidates)
       /\ AdvanceBreachSelection7(selected,doing,TRUE)
       /\ remote'=[remote EXCEPT !.access=a, !.breach=doing]
       /\ central'=[central EXCEPT !.stage="BeginAccess", !.handles=IF handle= <<>> THEN @ ELSE Append(@,handle)]

RequestRandomHQ ==
    /\ central.stage="Menu" /\ CentralTarget="HQ"
    /\ <<"RandomHQ">> \in OfferedCentralOptions(Runner)
    /\ central'=[central EXCEPT !.stage="HQChance", !.hqRequests=@+1, !.handles=Append(@,<<"RandomHQ">>)]
    /\ UNCHANGED remote

ResolveHQCandidate(id) ==
    /\ central.stage="HQChance" /\ CentralTarget="HQ"
    /\ id \in ActualCandidates.central
    /\ ChooseCentralCandidate(id,<<>>)
ResolveHQChance ==
    \E id \in ActualCandidates.central : ResolveHQCandidate(id)

HandleObject(handle) ==
    CASE Head(handle)="Root" -> RootObject
      [] Head(handle)="NextDeckCard" -> CHOOSE id \in ActualCandidates.central : TRUE
      [] OTHER -> ArchiveObject(flow,flow.discard[handle[2]])
ChooseObservedOption(viewer,handle) ==
    /\ handle \in OfferedCentralOptions(viewer)
    /\ IF Head(handle)="RandomHQ" THEN RequestRandomHQ
       ELSE ChooseCentralCandidate(HandleObject(handle),handle)

ChooseCentralOrEnd ==
    LET b == remote.breach
    IN IF OfferedCentralOptions(Runner)#{} THEN
          \E handle \in OfferedCentralOptions(Runner) : ChooseObservedOption(Runner,handle)
       ELSE LET done == [b EXCEPT !.step="7.5.7"]
            IN /\ SkipBreachSelection7(b,done,central.memory,LiveCentralObjects,CentralDeck,{},FALSE,TRUE)
               /\ remote'=[remote EXCEPT !.breach=done]
               /\ central'=[central EXCEPT !.stage="ReturnBreach"]

CentralAccessView(viewer) ==
    LET a == remote.access
    IN IF AccessLookGrant7(a,LiveCentralObjects,viewer)
       THEN CardFaces[LiveCentralObjects[a.object].card].name ELSE "Hidden"

BeginCentralAccess ==
    LET a == remote.access
        active == [a EXCEPT !.active=TRUE, !.beginMet=TRUE]
        b == remote.breach
        attached == [b EXCEPT !.currentAccessId=a.id, !.usedAccessIds=@ \cup {a.id}]
        entry == [object |-> a.object, runId |-> a.runId, breachId |-> a.breachId,
                  turnId |-> cursor.turn.id, hadTrashCost |-> LiveCentralObjects[a.object].hasTrashCost]
        history == ObjectOverlay(remote.history,a.id,entry)
    IN /\ BeginAccess7(a,active,LiveCentralObjects,TRUE,TRUE,TRUE,{AccessBeginEvent7(a)})
       /\ AttachChosenAccess7(b,attached,active,AccessBeginEvent7(a))
       /\ RecordActualAccess7(remote.history,history,active,cursor.turn.id,entry.hadTrashCost,AccessBeginEvent7(a))
       /\ remote'=[remote EXCEPT !.access=active, !.breach=attached, !.history=history]
       /\ central'=[central EXCEPT !.stage="Access"]

TrashPartFor(o) ==
    [applicable |-> o.hasTrashCost, exists |-> o.hasTrashCost,
     amount |-> IF o.hasTrashCost THEN RootCost ELSE 0]
MidOptions(a) ==
    LET o == LiveCentralObjects[a.object]
        part == TrashPartFor(o)
    IN AccessMidOptions7(o,{},part,board.pool[Runner]>=part.amount,TRUE)
MidMenu(a) ==
    {"Continue"} \cup {o.id : o \in PayableMidOptions7(MidOptions(a))}
AfterAccessStage ==
    IF CentralTarget="Archives" /\ central.modified /\ ~central.late
    THEN "ApplyLateTrash" ELSE "ResumeBreach"

LeaveCentralAccess ==
    LET a == remote.access
        objects == LiveCentralObjects
        mid == [a EXCEPT !.step="7.2.2"]
        options == MidOptions(a)
        midDone == [mid EXCEPT !.midDone=TRUE]
        steal == [midDone EXCEPT !.step="7.2.3"]
        noSteal == [steal EXCEPT !.stealDone=TRUE]
        finish == [noSteal EXCEPT !.step="7.2.4"]
        done == [finish EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [done EXCEPT !.returned=TRUE]
        receipt == [object |-> a.object, face |-> objects[a.object].face,
                     zone |-> a.sourceZone, viewers |-> AccessViewers7(a,objects,{},FALSE)]
    IN /\ AdvanceAccessStep7(a,mid,objects,TRUE,TRUE)
       /\ DeclineMidAccess7(mid,midDone,objects,options,FALSE,FALSE,TRUE)
       /\ AdvanceAccessStep7(midDone,steal,objects,TRUE,TRUE)
       /\ AccessStealDisposition7(objects[a.object],FALSE,FALSE,TRUE,TRUE)="NotAgenda"
       /\ ResolveAccessSteal7(steal,noSteal,objects,FALSE,FALSE,TRUE,TRUE,TRUE,TRUE)
       /\ AdvanceAccessStep7(noSteal,finish,objects,TRUE,TRUE)
       /\ CompleteNormalAccess7(finish,done,objects,TRUE,{AccessEndEvent7(finish)})
       /\ ReturnAccessToCaller7(done,returned,TRUE,BreachAccessCaller7(remote.breach))
       /\ remote'=[remote EXCEPT !.access=returned]
       /\ central'=[central EXCEPT !.receipts=Append(@,receipt),
             !.stage=AfterAccessStage]

PayBasicRootTrash ==
    LET a == remote.access
        mid == [a EXCEPT !.step="7.2.2"]
        paid == [mid EXCEPT !.midUsed=TRUE, !.midResolving=TRUE]
        options == MidOptions(a)
        chosen == CHOOSE o \in PayableMidOptions7(options) : o.id="BasicTrash"
        current == board.pool[Runner]
        receipt == [access |-> a.id, object |-> a.object, amount |-> RootCost,
                    before |-> current, after |-> current-RootCost]
    IN /\ "BasicTrash" \in MidMenu(a) /\ a.object=RootObject
       /\ AdvanceAccessStep7(a,mid,LiveCentralObjects,TRUE,TRUE)
       /\ board'=[board EXCEPT !.pool[Runner]=@-RootCost]
       /\ UseMidAccess7(mid,paid,LiveCentralObjects,chosen,options,FALSE,FALSE,
                         board'.pool[Runner]=current-RootCost,TRUE)
       /\ remote'=[remote EXCEPT !.access=paid]
       /\ central'=[central EXCEPT !.trashPayment=receipt, !.stage="RootTrashCheckpoint"]

DrainBasicTrashCost ==
    /\ central.trashPayment.access=remote.access.id
    /\ central.trashPayment.object=RootObject
    /\ central.trashPayment.amount=RootCost /\ board.pool[Runner]=central.trashPayment.after
    /\ central'=[central EXCEPT !.stage="RootTrashMove"]
    /\ UNCHANGED remote

TrashAccessedRoot ==
    LET a == remote.access
        objects == LiveCentralObjects
        o == objects[RootObject]
        b == remote.breach
        viewers == AccessViewers7(a,objects,{},FALSE)
        face == DiscardArrivalFace4(Corp,"Play","Trash",Runner \in viewers)
        f == [flow EXCEPT !.discard=Append(@,RootCard)]
        extra == RemoveKey(remote.objects,RootObject)
        cv == [central EXCEPT !.rootTrashed=TRUE,
                !.archiveFaces=ObjectOverlay(@,TrashedRoot,face)]
        after == BoardObjects(board,f,cv,extra)
        memory == [central.memory EXCEPT !.admittedRoots=@ \ {RootObject}, !.pendingRoots=@ \ {RootObject}]
        ended == [a EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Moved"]
        drained == [ended EXCEPT !.midResolving=FALSE, !.midDone=TRUE]
        returned == [drained EXCEPT !.returned=TRUE]
        receipt == [object |-> RootObject, face |-> o.face, zone |-> a.sourceZone, viewers |-> viewers]
    IN /\ a.midResolving /\ a.object=RootObject /\ face="Up"
       /\ CardBatchTransfer8(objects,after,{RootObject},[id \in {RootObject} |-> TrashedRoot],
                     DOMAIN objects,"CorpDiscard",face,[id \in {RootObject} |-> "CorpDiscard"])
       /\ ObserveRootEntries7(central.memory,memory,b,after,{})
       /\ AccessMovementOutcome7(a,ended,after,TRUE,{AccessEndEvent7(a)})
       /\ FinishMidAccess7(ended,drained,TRUE)
       /\ ReturnAccessToCaller7(drained,returned,TRUE,BreachAccessCaller7(b))
       /\ flow'=f
       /\ remote'=[remote EXCEPT !.access=returned, !.objects=extra]
       /\ central'=[cv EXCEPT !.memory=memory, !.receipts=Append(@,receipt), !.stage=AfterAccessStage]

ChooseMidAccess ==
    \E choice \in MidMenu(remote.access) :
         IF choice="BasicTrash" THEN PayBasicRootTrash ELSE LeaveCentralAccess /\ UNCHANGED board

\* A fixture-supplied trash instruction at the first access-return checkpoint.
\* The movement below is checked. A printed producer is outside this bound.
ApplyLateArchiveTrash ==
    LET b == remote.breach
        old == LiveCentralObjects
        destFace == DiscardArrivalFace4(Corp,"CorpHand","Trash",FALSE)
        c == [central EXCEPT !.late=TRUE, !.arrived= <<b.id,remote.access.id,LateObject>>,
                              !.stage="ResumeBreach"]
        newBoard == [board EXCEPT !.hand[Corp]=RetainHand(@,{LateCard})]
        newFlow == [flow EXCEPT !.discard=Append(@,LateCard)]
        new == BoardObjects(newBoard,newFlow,c,remote.objects)
    IN /\ b.active /\ b.archivesPrepared /\ remote.access.returned
       /\ LateCard \in SetupRange(board.hand[Corp]) /\ destFace="Down"
       /\ CardBatchTransfer8(old,new,{LateCard},[id \in {LateCard} |-> LateObject],
                     DOMAIN old,"CorpDiscard",destFace,[id \in {LateCard} |-> "CorpDiscard"])
       /\ board'=newBoard /\ flow'=newFlow /\ central'=c /\ UNCHANGED remote

ResumeCentralBreach ==
    LET b == remote.breach
        drained == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0,
                                   !.selectedSource="None", !.currentAccessId=0]
        repeat == [drained EXCEPT !.step="7.5.6"]
        ready == [repeat EXCEPT !.step="7.5.4"]
    IN /\ FinishBreachAccessInstruction7(b,drained,remote.access.returned)
       /\ AdvanceBreachStep7(drained,repeat,TRUE,TRUE)
       /\ AdvanceBreachStep7(repeat,ready,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.breach=ready]
       /\ central'=[central EXCEPT !.stage="Menu"]

ReturnCentralBreach ==
    LET b == remote.breach
        ended == [b EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
        s == [OpenSuccess6(remote.run) EXCEPT !.declarationProcessed=TRUE, !.breachChosen=TRUE]
        confirmed == [s EXCEPT !.breachFinished=TRUE]
        finish == [confirmed EXCEPT !.run.step="6.9.5c"]
        next == [finish EXCEPT !.run=RunPhase(@,"6.9.6a",RunId+4), !.run.ending=TRUE]
    IN /\ CompleteNormalBreach7(b,ended,TRUE,{BreachEndEvent7(b)})
       /\ ReturnBreachToCaller7(ended,returned,TRUE,<<"RulesBreach",remote.run.id>>)
       /\ FinishRulesBreachInstruction6(s,confirmed,returned.returned)
       /\ CompleteSuccessRunView6(finish,next,RunId+4,TRUE)
       /\ remote'=[remote EXCEPT !.run=next.run, !.breach=returned]
       /\ central'=[central EXCEPT !.stage="ReturnRun"]

ReturnCentralRun ==
    LET r == remote.run
        f == OpenRunEnd6([run |-> r,phaseEndedIds |-> {RunId+1,RunId+2,RunId+3}],<<>>)
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        result == [funded EXCEPT !.run.step="6.9.6c"]
        checked == [result EXCEPT !.resultDeclared=TRUE]
        ending == [checked EXCEPT !.run.step="6.9.6d"]
        done == [ending EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        returned == [done EXCEPT !.returned=TRUE]
        action == [round.action EXCEPT !.status="Effects", !.nested="None"]
        actionDone == [action EXCEPT !.status="Complete"]
    IN /\ FinishRunEndWindows6(f,windows)
       /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,checked,remote.servers,{})
       /\ CompleteRun6(ending,done,remote.breach.returned /\ remote.access.returned,
                       {[tag |-> "RunEnds",runId |-> r.id],RunPhaseEndEvent6(r)},{r.id})
       /\ ReturnRunToCaller6(done,returned,TRUE,<<"Action",cursor.turn.id,round.action.id>>)
       /\ ActionNestedReturn5(round.action,action,NestedRunId,returned.returned)
       /\ ActionComplete5(action,actionDone,TRUE)
       /\ remote'=[remote EXCEPT !.run=returned.run, !.stage="Turn"]
       /\ central'=[central EXCEPT !.returned=returned, !.stage="AfterRun"]
       /\ round'=[round EXCEPT !.action=actionDone, !.completed=@+1]
       /\ flow'=[flow EXCEPT !.status="RunnerActionReactions"]
       /\ UNCHANGED <<board,cursor,loop>>

CentralMove ==
    CASE central.target="Pending" -> SelectCentralFixture
      [] central.stage="Turns" -> CentralTurnStep
      [] central.stage="AfterRun" ->
           /\ RoundMove /\ UNCHANGED remote
           /\ IF flow'.status="RoundPaidReady" THEN central'=[central EXCEPT !.stage="Done"] ELSE UNCHANGED central
      [] OTHER ->
           /\ RemoteActionContext
           /\ CASE central.stage="ReturnRun" -> ReturnCentralRun
                [] OTHER ->
                     /\ UNCHANGED <<cursor,loop,round>>
                     /\ CASE central.stage="ApplyLateTrash" -> ApplyLateArchiveTrash
                          [] central.stage="Access" -> ChooseMidAccess /\ UNCHANGED flow
                          [] central.stage="RootTrashMove" -> TrashAccessedRoot /\ UNCHANGED board
                          [] OTHER ->
                           /\ UNCHANGED <<board,flow>>
                           /\ CASE central.stage="Initiation" -> CentralInitiation
                                [] central.stage="Movement" -> CentralMovement
                                [] central.stage="BeginBreach" -> OpenCentralBreach
                                [] central.stage="PrepareBreach" -> PrepareCentral
                                [] central.stage="Menu" -> ChooseCentralOrEnd
                                [] central.stage="HQChance" -> ResolveHQChance
                                [] central.stage="BeginAccess" -> BeginCentralAccess
                                [] central.stage="RootTrashCheckpoint" -> DrainBasicTrashCost
                                [] central.stage="ResumeBreach" -> ResumeCentralBreach
                                [] central.stage="ReturnBreach" -> ReturnCentralBreach
                                [] OTHER -> FALSE

CentralDone == central.stage="Done"
CentralNext == CentralMove \/ (CentralDone /\ UNCHANGED centralVars)
CentralSpec == CentralInit /\ [][CentralNext]_centralVars /\ WF_centralVars(CentralMove)
EventuallyCentralReturns == <>CentralDone

CentralBoard ==
    IF ~board.gameStarted THEN PhysicalInventory ELSE
    LET plays == {remote.objects[id].card : id \in DOMAIN remote.objects}
        rest == board.deck[Corp] \o board.hand[Corp] \o flow.discard \o flow.aside
    IN /\ SetupRange(rest) \cup plays=1..45
       /\ SetupRange(rest) \cap plays={}
       /\ Len(rest)+Cardinality(DOMAIN remote.objects)=45
       /\ SetupRange(board.deck[Runner] \o board.hand[Runner])=46..90
       /\ Len(board.deck[Runner] \o board.hand[Runner])=45
       /\ ServerRegistryAtStart4(remote.servers)
       /\ \A id \in SetupRange(board.hand[Corp] \o board.deck[Corp]) :
                 LiveCentralObjects[id].face="None"
       /\ (central.rootTrashed => RootObject \notin DOMAIN remote.objects
              /\ TrashedRoot \in DOMAIN LiveCentralObjects /\ LiveCentralObjects[TrashedRoot].card=RootCard
              /\ LiveCentralObjects[TrashedRoot].face="Up")
       /\ (remote.install# <<>> => (RootObject \in DOMAIN remote.objects)=~central.rootTrashed)
       /\ IF RootObject \in DOMAIN remote.objects THEN
            LET o == remote.objects[RootObject]
            IN /\ o.card=RootCard /\ o.kind="Upgrade" /\ o.installed /\ ~o.rezzed
               /\ o.zone="Play" /\ o.area="Root" /\ o.server=CentralTarget /\ o.face="Down"
               /\ remote.install.returned
          ELSE TRUE

CentralSavedPosition ==
    IF central.saved= <<>> THEN TRUE ELSE
    LET b == central.saved[1]
        f == central.saved[2]
        cost == IF central.trashPayment= <<>> THEN 0 ELSE RootCost
        hasRootArchive == central.rootTrashed
        arrivals == CASE hasRootArchive /\ central.late ->
                            IF central.receipts[1].object=RootObject THEN <<RootCard,LateCard>> ELSE <<LateCard,RootCard>>
                        [] hasRootArchive -> <<RootCard>>
                        [] central.late -> <<LateCard>>
                        [] OTHER -> <<>>
    IN /\ b.hand[Corp]= <<14,15,16,17,18>> /\ Take(b.deck[Corp],2)= <<19,20>>
       /\ SetupRange(f.discard)={12,13} /\ discardState.archivedDown={12,13}
       /\ board.deck=b.deck /\ board.hand[Runner]=b.hand[Runner]
       /\ board.pool=[b.pool EXCEPT ![Runner]=@-cost]
       /\ (cost>0 => central.trashPayment.before=b.pool[Runner]
                      /\ central.trashPayment.after=board.pool[Runner] /\ central.trashPayment.amount=cost)
       /\ flow.discard=f.discard \o arrivals
       /\ flow.clicks[Runner]=3 /\ flow.clicks[Corp]=0
       /\ IF central.late THEN
             /\ board.hand[Corp]= <<15,16,17,18>>
             /\ central.arrived= <<remote.breach.id,RunId+10,LateObject>>
          ELSE board.hand[Corp]=b.hand[Corp]

OrdinaryQuota == IF central.modified THEN 2 ELSE 1
SelectedObjects == BreachChoiceObjects7(remote.breach)
ExpectedCentral ==
    LET b == remote.breach
        selected == SelectedObjects
        count == BreachCentralChoices7(b)
    IN CASE CentralTarget="HQ" ->
               IF count<OrdinaryQuota THEN {14,15,16,17,18} \ selected ELSE {}
         [] CentralTarget="R&D" ->
               IF count<OrdinaryQuota THEN {19+count} ELSE {}
         [] OTHER ->
               ({12,13} \cup (IF central.late THEN {LateObject} ELSE {})
                      \cup (IF central.rootTrashed THEN {TrashedRoot} ELSE {})) \ selected
ExpectedRoot == {RootObject} \ SelectedObjects
ExpectedMenu ==
    (IF ExpectedRoot#{} THEN {<<"Root",CentralTarget,1>>} ELSE {})
      \cup CASE CentralTarget="HQ" -> IF ExpectedCentral#{} THEN {<<"RandomHQ">>} ELSE {}
             [] CentralTarget="R&D" -> IF ExpectedCentral#{} THEN {<<"NextDeckCard">>} ELSE {}
             [] OTHER ->
                {<<"ArchivesSlot",i>> : i \in
                  {j \in 1..Len(flow.discard) :
                    ArchiveObject(flow,flow.discard[j]) \in ExpectedCentral}}

CentralMenus ==
    IF central.stage \notin {"Menu","HQChance"} THEN TRUE ELSE
    LET b == remote.breach
        v == ActualCandidates
    IN /\ DeriveCandidateView7(b,central.memory,LiveCentralObjects,CentralDeck,{},FALSE,v)
       /\ v.roots=ExpectedRoot /\ v.central=ExpectedCentral
       /\ PublicCentralMenu=ExpectedMenu
       /\ IF central.stage="HQChance" THEN
               /\ CentralTarget="HQ" /\ ExpectedCentral#{}
               /\ central.hqRequests=BreachCentralChoices7(b)+1
               /\ OfferedCentralOptions(Runner)={}
               /\ \A id \in ExpectedCentral : ENABLED ResolveHQCandidate(id)
          ELSE /\ OfferedCentralOptions(Runner)=ExpectedMenu
               /\ OfferedCentralOptions(Corp)={}
               /\ \A handle \in ExpectedMenu :
                      /\ ENABLED ChooseObservedOption(Runner,handle)
                      /\ ~ENABLED ChooseObservedOption(Corp,handle)
       /\ IF CentralTarget="Archives"
           THEN b.archivesPrepared /\ ~b.limitSet
           ELSE b.limitSet /\ b.randomLimit=OrdinaryQuota

DisclosedThroughCurrentBreach(viewer,id) ==
    IF remote.breach= <<>> THEN FALSE
    ELSE viewer=Runner /\ BreachObjectVisible7(remote.breach,remote.history,LiveCentralObjects,id)
ArchiveName(viewer,id) ==
    LET o == LiveCentralObjects[id]
        public == id \in ArchivesVisibleCards4({id},[i \in {id} |-> o.face],viewer,{})
    IN IF public \/ DisclosedThroughCurrentBreach(viewer,id) THEN CardFaces[o.card].name ELSE "Hidden"
RootPresentName(viewer) ==
    LET o == remote.objects[RootObject]
    IN IF PlayCardVisible4(o,viewer,Corp,DisclosedThroughCurrentBreach(viewer,RootObject))
       THEN CardFaces[o.card].name ELSE "Hidden"

AccessVisibility ==
    /\ IF central.stage="BeginAccess"
       THEN \A p \in SetupPlayers : CentralAccessView(p)="Hidden"
       ELSE TRUE
    /\ IF central.stage="Access"
       THEN LET a == remote.access
                title == CardFaces[LiveCentralObjects[a.object].card].name
            IN /\ CentralAccessView(Runner)=title
               /\ CentralAccessView(Corp)=(IF a.sourceZone="CorpDeck" THEN "Hidden" ELSE title)
       ELSE TRUE
    /\ IF central.stage="ResumeBreach"
       THEN LET a == remote.access
            IN /\ a.returned
               /\ BreachObjectVisible7(remote.breach,remote.history,LiveCentralObjects,a.object)
                        =(a.object#RootObject \/ ~central.rootTrashed)
               /\ \A p \in SetupPlayers : CentralAccessView(p)="Hidden"
       ELSE TRUE
    /\ IF central.stage="Menu" /\ ~central.rootTrashed
       THEN /\ RootPresentName(Corp)=CardFaces[RootCard].name
            /\ RootPresentName(Runner)=(IF RootObject \in SelectedObjects THEN CardFaces[RootCard].name ELSE "Hidden")
       ELSE TRUE
    /\ IF central.stage="Access"
       THEN MidMenu(remote.access)=(IF remote.access.object=RootObject THEN {"Continue","BasicTrash"} ELSE {"Continue"})
       ELSE TRUE
    /\ IF central.rootTrashed THEN
          /\ ArchiveName(Runner,TrashedRoot)=CardFaces[RootCard].name
          /\ ArchiveName(Corp,TrashedRoot)=CardFaces[RootCard].name
          /\ ~BreachObjectVisible7(remote.breach,remote.history,LiveCentralObjects,RootObject)
       ELSE TRUE
    /\ IF central.stage="PrepareBreach" /\ CentralTarget="Archives"
       THEN \A id \in {12,13} : LiveCentralObjects[id].face="Down"
       ELSE TRUE
    /\ IF central.saved# <<>> /\ remote.breach# <<>> /\ remote.breach.archivesPrepared
       THEN /\ \A id \in {12,13} :
                   /\ LiveCentralObjects[id].face="Up"
                   /\ ArchiveName(Runner,id)=CardFaces[id].name
            /\ IF central.late THEN
                   /\ LiveCentralObjects[LateObject].face="Down"
                   /\ ArchiveName(Corp,LateObject)=CardFaces[LateCard].name
                   /\ ArchiveName(Runner,LateObject)=
                         IF DisclosedThroughCurrentBreach(Runner,LateObject) THEN CardFaces[LateCard].name ELSE "Hidden"
                 ELSE TRUE
       ELSE TRUE

CentralOutcome ==
    IF ~CentralDone THEN TRUE ELSE
    LET b == remote.breach
        r == remote.run
        n == IF CentralTarget="Archives" THEN 2+(IF central.modified THEN 1 ELSE 0)+(IF central.rootTrashed THEN 1 ELSE 0)
             ELSE OrdinaryQuota
        selected == [i \in 1..Len(b.choices) |-> b.choices[i].object]
        expected == {i \in 1..Len(selected) : selected[i]#RootObject}
        centralOrder == SelectSeq(selected,LAMBDA id : id#RootObject)
    IN /\ r.successful /\ r.complete /\ central.returned.returned
       /\ r.caller= <<"Action",2,1>> /\ b.returned /\ b.caller= <<"RulesBreach",r.id>>
       /\ remote.access.returned /\ remote.access.caller=BreachAccessCaller7(b)
       /\ round.completed=1 /\ round.drained=1 /\ round.action.nested="None"
       /\ flow.status="RoundPaidReady" /\ cursor.step="5.7.1e" /\ flow.priority=Runner
       /\ ~ENABLED CentralMove /\ flow.winner="None" /\ remote.stolen= <<>>
       /\ Len(selected)=n+1 /\ Cardinality(SetupRange(selected))=n+1
       /\ Cardinality(expected)=n /\ RootObject \in SetupRange(selected)
       /\ central.hqRequests=(IF CentralTarget="HQ" THEN n ELSE 0)
       /\ Len(central.handles)=n+1
       /\ \A i \in 1..Len(selected) :
           LET id == selected[i]
               expectedHandle == CASE id=RootObject -> <<"Root",CentralTarget,1>>
                                      [] CentralTarget="HQ" -> <<"RandomHQ">>
                                      [] CentralTarget="R&D" -> <<"NextDeckCard">>
                                      [] OTHER -> <<"ArchivesSlot",
                                                CHOOSE pos \in 1..Len(flow.discard) :
                                                    ArchiveObject(flow,flow.discard[pos])=id>>
           IN central.handles[i]=expectedHandle
       /\ Len(central.receipts)=n+1
       /\ Cardinality(DOMAIN remote.history)=n+1
       /\ \A j \in 1..Len(selected) :
            /\ central.receipts[j].object=selected[j]
            /\ central.receipts[j].viewers=(IF central.receipts[j].zone="CorpDeck" THEN {Runner} ELSE SetupPlayers)
            /\ ~BreachObjectVisible7(b,remote.history,LiveCentralObjects,selected[j])
       /\ IF CentralTarget="R&D" THEN centralOrder=[i \in 1..n |-> 18+i] ELSE TRUE
       /\ IF CentralTarget="Archives" THEN
             /\ central.late=central.modified
             /\ SetupRange(centralOrder)={12,13} \cup (IF central.modified THEN {LateObject} ELSE {})
                                                      \cup (IF central.rootTrashed THEN {TrashedRoot} ELSE {})
             /\ IF central.rootTrashed THEN
                      \A j \in 1..Len(selected) : selected[j]=TrashedRoot =>
                          RootObject \in SetupRange(Take(selected,j-1)) /\ central.receipts[j].face="Up"
                   ELSE TRUE
             /\ IF central.late THEN
                   /\ selected[1]#LateObject
                   /\ \A j \in 1..Len(selected) : selected[j]=LateObject => central.receipts[j].face="Down"
                ELSE TRUE
          ELSE ~central.late
=============================================================================
