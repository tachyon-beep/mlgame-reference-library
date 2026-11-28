--------------------------- MODULE IdentityAccessMC ----------------------------
EXTENDS RemoteVictoryMC

VARIABLE identity
CONSTANTS RebindStaleAccess, RevealFromPhysicalHistory
identityVars == <<remoteVars,identity>>
RemoteActionContextVars == <<profile,installed,decisions,mode,allotment,discardState>>
HandIncarnation == 301
NewRoot == 401
IdentityInit ==
    /\ RemoteInit
    /\ identity=[stage |-> "Live", original |-> <<>>, history |-> EmptyRemoteMap,
                  memory |-> <<>>, learned |-> "None", endEvents |-> {}]

MoveToHQ ==
    LET a == remote.access
        card == remote.objects[a.object].card
        after == RemoveKey(remote.objects,a.object)
        toHand == ObjectOverlay(after,HandIncarnation,HandAgenda(card))
        ended == [a EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete",
                           !.completionReason="Moved"]
        beforeMemory == OpenCandidateMemory7(remote.breach,remote.objects)
        memory == [beforeMemory EXCEPT !.admittedRoots={}]
        events == {AccessEndEvent7(a)}
    IN /\ CardBatchTransfer8(remote.objects,toHand,{a.object},[id \in {a.object} |-> HandIncarnation],
                              DOMAIN remote.objects,"CorpHand","Down",[id \in {a.object} |-> "HQ"])
       /\ AccessMovementOutcome7(a,ended,toHand,TRUE,events)
       /\ ObserveRootEntries7(beforeMemory,memory,remote.breach,toHand,{})
       /\ board'=[board EXCEPT !.hand[Corp]=Append(@,card)]
       /\ remote'=[remote EXCEPT !.objects=after, !.access=ended]
       /\ identity'=[identity EXCEPT !.stage="InHQ", !.original=a, !.history=remote.history,
                         !.memory=memory, !.learned=RootName(Runner,a.object), !.endEvents=events]
       /\ UNCHANGED <<cursor,flow,loop,round>>

StageReentry ==
    LET card == FixtureCard
        hand == ObjectOverlay(remote.objects,HandIncarnation,HandAgenda(card))
        f == OpenInstall8(30,HandIncarnation,Corp,"Down",<<"SuppliedInstall",30>>,"None")
        staged == [f EXCEPT !.object=NewRoot, !.stage="8.5.16b"]
        costs == [staged EXCEPT !.destination=RootDestination, !.stage="8.5.16c"]
        after == ObjectOverlay(remote.objects,NewRoot,InstallStagingRow8(hand[HandIncarnation],"Down",TRUE))
    IN /\ card \in SetupRange(board.hand[Corp])
       /\ BeginInstall8(f,staged,hand,after,NewRoot,DOMAIN hand \cup {InPlayId},TRUE,FALSE,TRUE)
       /\ DeclareInstallDestination8(staged,costs,after,RootDestination,FALSE,
                                     remote.servers,remote.usedServers,FALSE,TRUE,{},{})
       /\ board'=[board EXCEPT !.hand[Corp]=RetainHand(@,{card})]
       /\ remote'=[remote EXCEPT !.install=costs, !.objects=after, !.stage="InstallCosts"]
       /\ identity'=[identity EXCEPT !.stage="Staged"]
       /\ UNCHANGED <<cursor,flow,loop,round>>

PayReentry ==
    /\ InstallCosts
    /\ identity'=[identity EXCEPT !.stage="Paid"]
    /\ UNCHANGED round

PlaceReentry ==
    LET pending == [identity.memory EXCEPT !.pendingRoots={NewRoot}]
    IN /\ InstallRoot
       /\ ObserveRootEntries7(identity.memory,pending,remote.breach,remote'.objects,{NewRoot})
       /\ identity'=[identity EXCEPT !.stage="Pending", !.memory=pending]
       /\ UNCHANGED round

AdmitReentry ==
    LET a == remote.access
        returned == [a EXCEPT !.returned=TRUE]
        b == remote.breach
        completed == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0,
                               !.selectedSource="None", !.currentAccessId=0]
        repeat == [completed EXCEPT !.step="7.5.6"]
        ready == [repeat EXCEPT !.step="7.5.4"]
        admitted == [identity.memory EXCEPT !.admittedRoots={NewRoot}, !.pendingRoots={}]
    IN /\ ReturnAccessToCaller7(a,returned,TRUE,BreachAccessCaller7(b))
       /\ FinishBreachAccessInstruction7(b,completed,returned.returned)
       /\ AdvanceBreachStep7(completed,repeat,TRUE,TRUE)
       /\ DecideRootAdmissions7(identity.memory,admitted,repeat,remote.objects,{NewRoot},"10.3.1j",TRUE)
       /\ AdvanceBreachStep7(repeat,ready,TRUE,TRUE)
       /\ remote'=[remote EXCEPT !.access=returned, !.breach=ready]
       /\ identity'=[identity EXCEPT !.stage="Admitted", !.memory=admitted]
       /\ UNCHANGED roundVars

ReentryView == BreachCandidates7(remote.breach,identity.memory,remote.objects,<<>>,{})

SelectReentry ==
    LET b == remote.breach
        selected == [b EXCEPT !.choices=Append(@,[object |-> NewRoot,source |-> "Root",chooser |-> Runner]),
                               !.selectionPending=TRUE, !.selectedObject=NewRoot, !.selectedSource="Root"]
        doing == [selected EXCEPT !.step="7.5.5"]
        a == OpenAccess7(26,NewRoot,remote.objects[NewRoot],remote.run.id,b.id,BreachAccessCaller7(b),{})
    IN /\ ChooseSpecificBreachCard7(b,selected,NewRoot,ReentryView)
       /\ AdvanceBreachSelection7(selected,doing,TRUE)
       /\ remote'=[remote EXCEPT !.access=a, !.breach=doing]
       /\ identity'=[identity EXCEPT !.stage="Selected"]
       /\ UNCHANGED roundVars

FinishIdentityAccess ==
    /\ BeginChosenAccess
    /\ identity'=[identity EXCEPT !.stage="FreshAccess"]
    /\ UNCHANGED roundVars

IdentityMove ==
    /\ UNCHANGED RemoteActionContextVars
    /\ CASE identity.stage="InHQ" -> StageReentry
         [] identity.stage="Staged" -> PayReentry
         [] identity.stage="Paid" -> PlaceReentry
         [] identity.stage="Pending" -> AdmitReentry
         [] identity.stage="Admitted" -> SelectReentry
         [] identity.stage="Selected" -> FinishIdentityAccess

IdentityDone == remote.stage="StealVictory" \/ identity.stage="FreshAccess"
IdentityAdvance ==
    IF IdentityDone THEN FALSE
    ELSE IF identity.stage="Live" THEN
       \/ RemoteMove /\ UNCHANGED identity
       \/ remote.stage="AccessChoices" /\ MoveToHQ /\ UNCHANGED RemoteActionContextVars
    ELSE IdentityMove
IdentityNext == IdentityAdvance \/ (IdentityDone /\ UNCHANGED identityVars)
IdentitySpec == IdentityInit /\ [][IdentityNext]_identityVars /\ WF_identityVars(IdentityAdvance)
IdentityCompleted == <>IdentityDone

LiveObservations == IF identity.stage="Live" THEN RemoteObservations ELSE TRUE

IncarnationIntegrity ==
    /\ IF identity.stage="InHQ" THEN
          /\ FixtureCard \in SetupRange(board.hand[Corp]) /\ InPlayId \notin DOMAIN remote.objects
          /\ identity.endEvents={AccessEndEvent7(identity.original)}
          /\ remote.access.object=InPlayId /\ ~remote.access.active /\ remote.access.complete
          /\ remote.access.completionReason="Moved"
       ELSE TRUE
    /\ IF identity.stage \in {"Staged","Paid","Pending","Admitted","Selected","FreshAccess"} THEN
          /\ NewRoot \in DOMAIN remote.objects
          /\ InPlayId \notin DOMAIN remote.objects /\ HandIncarnation \notin DOMAIN remote.objects
          /\ remote.objects[NewRoot].card=FixtureCard
          /\ FixtureCard \notin SetupRange(board.hand[Corp])
       ELSE TRUE
    /\ IF remote.stage="StealVictory" THEN
          /\ InPlayId \notin DOMAIN remote.objects
          /\ remote.objects[ScoreId].card=FixtureCard /\ remote.objects[ScoreId].face="Up"
          /\ remote.access.object=InPlayId /\ remote.access.completionReason="Moved"
          /\ remote.history[remote.access.id].object=InPlayId
       ELSE TRUE

RunnerSeesReentry ==
    (RevealFromPhysicalHistory /\ identity.learned=CardFaces[FixtureCard].name)
    \/ BreachObjectVisible7(remote.breach,remote.history,remote.objects,NewRoot)
    \/ RootName(Runner,NewRoot)=CardFaces[FixtureCard].name
HistoricalVisibility ==
    /\ IF identity.stage#"Live" THEN
          /\ identity.learned=CardFaces[FixtureCard].name
          /\ remote.history[identity.original.id]=identity.history[identity.original.id]
          /\ remote.history[identity.original.id].object=InPlayId
          /\ ~BreachObjectVisible7(remote.breach,remote.history,remote.objects,InPlayId)
       ELSE TRUE
    /\ IF identity.stage \in {"Pending","Admitted","Selected","FreshAccess"}
       THEN RunnerSeesReentry=(identity.stage="FreshAccess")
       ELSE TRUE

StaleRequestAccepted ==
    LET saved == identity.original
        targets == IF RebindStaleAccess THEN NewRoot ELSE saved.object
        request == [saved EXCEPT !.object=targets, !.active=FALSE, !.beginMet=FALSE]
        active == [request EXCEPT !.active=TRUE, !.beginMet=TRUE]
    IN BeginAccess7(request,active,remote.objects,TRUE,TRUE,TRUE,{AccessBeginEvent7(request)})
BoundAccess ==
    /\ IF identity.stage#"Live" THEN ~StillAccessing7(identity.original,remote.objects) ELSE TRUE
    /\ IF identity.stage \in {"Pending","Admitted","Selected","FreshAccess"} THEN
          /\ ~StaleRequestAccepted
          /\ ReentryView.roots=(IF identity.stage="Admitted" THEN {NewRoot} ELSE {})
       ELSE TRUE
    /\ IF identity.stage="FreshAccess" THEN
          /\ remote.access.active /\ remote.access.object=NewRoot
          /\ remote.access.id # identity.original.id
          /\ remote.breach.currentAccessId=remote.access.id
          /\ remote.access.caller=BreachAccessCaller7(remote.breach)
          /\ remote.access.runId=identity.original.runId
          /\ remote.access.breachId=identity.original.breachId
          /\ remote.history[remote.access.id].object=NewRoot
          /\ DOMAIN remote.history={identity.original.id,remote.access.id}
       ELSE TRUE
=============================================================================
