----------------------------- MODULE VisibilityMC ----------------------------
EXTENDS RemoteVictoryMC

VARIABLE rezCost, observations
CONSTANT LeakPrivateRez
visibilityVars == <<remoteVars,rezCost,observations>>
Worlds == {"Agenda","Asset"}
AssetFace == [CardFaces[11] EXCEPT !.kind="Asset", !.name="Fixture Asset"]
ReplacementAgenda == [CardFaces[1] EXCEPT !.name="Replacement Agenda"]
AssetFaces == [CardFaces EXCEPT ![1]=AssetFace, ![11]=ReplacementAgenda]
FacesFor(world) == IF world="Agenda" THEN CardFaces ELSE AssetFaces

AdmissionFor(world) ==
    ReadyForSetup(InitialIds("Ordinary"),InitialDecks,InitialExtras("Ordinary"),
                  FacesFor(world),IdentityProfiles,[seat \in SetupPlayers |-> TRUE],
                  IdentityPolicy,FormatPolicy,ExtrasPolicy)

VisibilityInit ==
    /\ RemoteInit
    /\ \A world \in Worlds :
          /\ AdmissionFor(world)
          /\ board=SetupStart(InitialIds("Ordinary"),InitialDecks,InitialExtras("Ordinary"))
    /\ rezCost \in {1,99}
    /\ observations= <<>>

ObjectsFor(world,objects) ==
    IF world="Agenda" THEN objects
    ELSE [id \in DOMAIN objects |->
          IF objects[id].card=1
          THEN [objects[id] EXCEPT !.kind=AssetFace.kind, !.subtypes=AssetFace.subtypes,
                                   !.hasTrashCost=TRUE]
          ELSE objects[id]]

AssetInstallCompanion ==
    LET now == ObjectsFor("Asset",remote.objects)
        later == ObjectsFor("Asset",remote'.objects)
        f == remote.install
        g == remote'.install
        fresh == g # <<>> /\ f = <<>>
    IN CASE fresh ->
              LET hand == ObjectsFor("Asset",WithCorpHand)
                  before == OpenInstall8(cursor.turn.id,FixtureCard,Corp,"Down",g.caller,"None")
                  staged == ObjectOverlay(RemoveKey(hand,FixtureCard),g.object,later[g.object])
              IN /\ BasicCardTarget5(Corp,"Install",hand[FixtureCard].kind,"HQ",FALSE)
                 /\ BeginInstall8(before,g,hand,staged,g.object,DOMAIN hand,TRUE,FALSE,TRUE)
          [] remote.stage="InstallDestination" ->
                 DeclareInstallDestination8(f,g,now,RootDestination,TRUE,remote.servers,
                                            remote.usedServers,FALSE,TRUE,{},{})
          [] remote.stage="InstallCosts" ->
                 ~InstallInherentPart8(now[f.object],f.face,now,f.destination,0).exists
          [] remote.stage="InstallCard" ->
              LET placed == [f EXCEPT !.stage="8.5.16f"]
              IN /\ ServerRootLimits4(later,EmptyRemoteMap,FixtureServer)
                 /\ InstallAtDestination8(f,placed,now,later,remote.servers,remote'.servers,
                                           remote.usedServers,{},TRUE)
                 /\ FinishInstall8(placed,g,later,{InstallBeginEvent8(placed)})
          [] OTHER -> TRUE

InstallDestinationMenu(world) ==
    LET objects == ObjectsFor(world,remote.objects)
        staged == remote.install.object
        servers == DOMAIN remote.servers \cup {FixtureServer}
        allowed(server,area) ==
            LET new == server \notin DOMAIN remote.servers
                destination == [RootDestination EXCEPT !.server=server, !.area=area,
                     !.serverKind=IF new THEN "Remote" ELSE remote.servers[server].kind]
            IN InstallDestinationAllowed8(objects[staged],Corp,"Down",destination,new,
                      remote.servers,remote.usedServers,objects,FALSE,TRUE,{},{})
    IN {pair \in servers \X {"Root","Protecting"} : allowed(pair[1],pair[2])}

Slot(id,objects) == <<"Root",objects[id].server,1>>
RunnerRoot(objects,faces,id) ==
    LET o == objects[id]
        look == IF remote.access= <<>> THEN FALSE
                ELSE remote.access.object=id /\ AccessLookGrant7(remote.access,objects,Runner)
        visible == PlayCardVisible4(o,Runner,Corp,look)
    IN [handle |-> Slot(id,objects), installed |-> o.installed, face |-> o.face,
        rezzed |-> o.rezzed, title |-> IF visible THEN faces[o.card].name ELSE "Hidden",
        type |-> IF visible THEN o.kind ELSE "Hidden"]

BreachMenuFor(objects) ==
    IF remote.stage#"ChooseAccess" THEN {}
    ELSE LET b == remote.breach
             m == OpenCandidateMemory7(b,objects)
             view == BreachPresentation7(b,BreachCandidates7(b,m,objects,<<>>,{}))
         IN {Slot(id,objects) : id \in view.specific}

PartnerAccessCompanion ==
    LET assets == ObjectsFor("Asset",remote.objects)
        b == remote.breach
    IN CASE remote.stage="ChooseAccess" ->
            LET id == remote'.access.object
                selected == [remote'.breach EXCEPT !.step="7.5.4"]
                view == BreachCandidates7(b,OpenCandidateMemory7(b,assets),assets,<<>>,{})
            IN /\ ChooseSpecificBreachCard7(b,selected,id,view)
               /\ AdvanceBreachSelection7(selected,remote'.breach,TRUE)
          [] remote.stage="BeginAccess" ->
            LET a == remote.access
                active == remote'.access
            IN /\ BeginAccess7(a,active,assets,TRUE,TRUE,TRUE,{AccessBeginEvent7(a)})
               /\ AttachChosenAccess7(b,remote'.breach,active,AccessBeginEvent7(a))
          [] OTHER -> TRUE

PaidObservation(world,r,step,serial) ==
    LET paid == RunStep(r,step)
        id == 1000+10*paid.id+serial
        site == RunPrioritySite9(cursor.turn,paid,OpenApproach6(paid),RemoteLayout,
                                [run |-> paid, returned |-> FALSE])
        opening == [tag |-> "PriorityWindowOpening",windowId |-> id,kind |-> "Paid",site |-> site,
                    members |-> {},instances |-> EmptyRemoteMap,group |-> 0,
                    beginning |-> NoTimingRef9,instruction |-> EmptyRemoteMap,effectRevision |-> 0]
        opened == NewPriorityWindow9(id,"Paid",site,EmptyRemoteMap,0,NoTimingRef9,EmptyRemoteMap,0)
        receipt(w,n) == [tag |-> "NormalPriorityCheckpoint",id |-> id*10+n,windowId |-> id,
                         reception |-> w.reception,player |-> w.priority,complete |-> TRUE,
                         reactionsDrained |-> TRUE]
        first == [opened EXCEPT !.stage="Ready", !.checkpoint=id*10+1]
        secondPending == PassPriorityFrame9(first)
        second == [secondPending EXCEPT !.stage="Ready", !.checkpoint=id*10+2]
        closed == PassPriorityFrame9(second)
        objects == ObjectsFor(world,remote.objects)
        option == PriorityOption9(21,"Rez",Corp,0,0,ObjectAbilitySource9(InPlayId),InPlayId,{})
        allowed == PriorityOptionAllowed9(second,option,objects,EmptyRemoteMap)
        legality == [tag |-> "PriorityOptionLegality", windowId |-> id,
                     reception |-> second.reception, option |-> option,
                     legal |-> allowed, active |-> allowed, transactionId |-> 21,
                     costsPayable |-> board.pool[Corp]>=rezCost]
        potential == PriorityChoiceValid9(<<second>>,option,objects,legality,EmptyRemoteMap)
        actual == /\ OpenPriorityWindow9(<<>>,<<opened>>,id,"Paid",site,EmptyRemoteMap,opening,{})
                  /\ CheckpointPriority9(<<opened>>,<<first>>,receipt(opened,1))
                  /\ PassPriority9(<<first>>,<<secondPending>>,Runner,EmptyRemoteMap)
                  /\ CheckpointPriority9(<<secondPending>>,<<second>>,receipt(secondPending,2))
                  /\ PassPriority9(<<second>>,<<closed>>,Corp,EmptyRemoteMap)
                  /\ ~closed.open
    IN [legalPasses |-> actual, step |-> step, scopeAllowsRez |-> PaidWindowOptions9(site).nonIceRez,
        window |-> id, receptions |-> <<first.priority,second.priority>>,
        publicMenu |-> [runner |-> {"Pass"},
                        corpOnPublicChannel |-> IF LeakPrivateRez /\ potential THEN {"Pass","Rez"} ELSE {"Pass"}],
        rezAllowed |-> allowed, privateOffer |-> potential, credits |-> board.pool[Corp]]

PairAt(r,step,serial) == [w \in Worlds |-> PaidObservation(w,r,step,serial)]
NextPaidObservations ==
    CASE remote.stage="Initiation" ->
        Append(observations,PairAt(RunPhase(remote.run,"6.9.1e",remote.run.phaseId),"6.9.1e",1))
      [] remote.stage="Movement" ->
        observations \o <<PairAt(remote.run,"6.9.4b",2),PairAt(remote.run,"6.9.4e",3)>>
      [] OTHER -> observations

RunnerObservationFor(world) ==
    LET objects == ObjectsFor(world,remote.objects)
        roots == {id \in DOMAIN objects : objects[id].installed /\ objects[id].area="Root"}
    IN [table |-> {RunnerRoot(objects,FacesFor(world),id) : id \in roots},
        turn |-> cursor.turn.id, seat |-> cursor.turn.owner, step |-> cursor.step, decision |-> cursor.decision,
        status |-> flow.status, installStep |-> remote.stage, clicks |-> flow.clicks, credits |-> board.pool,
        deckCounts |-> [p \in SetupPlayers |-> Len(board.deck[p])],
        handCounts |-> [p \in SetupPlayers |-> Len(board.hand[p])], runnerHand |-> board.hand[Runner],
        publicHeap |-> round.heap, corpDiscardCount |-> Len(flow.discard),
        runPaidSiteHistory |-> remote.paidSites, turnWindowHistory |-> round.windows,
        actionIds |-> <<loop.frame.id,round.action.id>>,
        identities |-> board.identity, redraws |-> decisions, servers |-> DOMAIN remote.servers,
        runTargets |-> IF flow.status="RunnerPayAction" THEN RunTargetMenu ELSE {},
        run |-> [id |-> remote.run.id, step |-> remote.run.step, attacked |-> remote.run.attacked],
        breach |-> IF remote.breach= <<>> THEN 0 ELSE remote.breach.id,
        access |-> IF remote.access= <<>> THEN 0 ELSE remote.access.id,
        breachMenu |-> BreachMenuFor(objects),
        paid |-> [i \in 1..Len(observations) |->
            LET w == observations[i][world]
            IN [id |-> w.window, step |-> w.step, priority |-> w.receptions,
                supportsNonIceRez |-> w.scopeAllowsRez, shown |-> w.publicMenu]]]

AtAccess == remote.stage="AccessChoices"
VisibilityAdvance ==
    /\ ~AtAccess
    /\ RemoteMove
    /\ AssetInstallCompanion /\ PartnerAccessCompanion
    /\ observations'=NextPaidObservations
    /\ UNCHANGED rezCost
VisibilityNext == VisibilityAdvance \/ (AtAccess /\ UNCHANGED visibilityVars)
VisibilitySpec == VisibilityInit /\ [][VisibilityNext]_visibilityVars /\ WF_visibilityVars(VisibilityAdvance)
AccessReached == <>AtAccess

PublicAgreement ==
    /\ AtAccess \/ RunnerObservationFor("Agenda")=RunnerObservationFor("Asset")
    /\ IF remote.stage="InstallDestination" THEN
          \A world \in Worlds : InstallDestinationMenu(world)={<<FixtureServer,"Root">>}
       ELSE TRUE
    /\ IF remote.stage="ChooseAccess" THEN
          \A world \in Worlds :
              RunnerObservationFor(world).breachMenu={<<"Root",FixtureServer,1>>}
       ELSE TRUE
CorrectDisclosure ==
    IF AtAccess THEN
       /\ [RunnerObservationFor("Agenda") EXCEPT !.table={}]
          = [RunnerObservationFor("Asset") EXCEPT !.table={}]
       /\ \A world \in Worlds :
            \E root \in RunnerObservationFor(world).table :
                 /\ root.handle= <<"Root",FixtureServer,1>> /\ root.face="Down" /\ ~root.rezzed
                 /\ root.title=FacesFor(world)[FixtureCard].name /\ root.type=world
    ELSE \A world \in Worlds : \A root \in RunnerObservationFor(world).table :
             root.face="Down" /\ ~root.rezzed /\ root.type="Hidden" /\ root.title="Hidden"

RezOfferCoverage ==
    /\ IF AtAccess THEN Len(observations)=3 ELSE TRUE
    /\ \A i \in 1..Len(observations) :
          LET agenda == observations[i]["Agenda"]
              asset == observations[i]["Asset"]
              allows == i \in {1,3}
          IN /\ agenda.legalPasses /\ asset.legalPasses
             /\ agenda.receptions= <<Runner,Corp>> /\ asset.receptions= <<Runner,Corp>>
             /\ agenda.scopeAllowsRez=allows /\ asset.scopeAllowsRez=allows
             /\ ~agenda.rezAllowed /\ ~agenda.privateOffer
             /\ asset.rezAllowed=allows
             /\ (asset.credits>=rezCost)=(rezCost=1)
             /\ asset.privateOffer=(allows /\ rezCost=1)
=============================================================================
