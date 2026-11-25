---------------------------- MODULE PrintedDrawMC --------------------------
EXTENDS DrawFrameStore

VARIABLES tail, position
printedVars == <<tail,position>>
PCorp == "Corp"
PRunner == "Runner"
Tip == 1
Beale == 2
HedgeA == 3
Beanstalk == 4
HedgeB == 5
Political == 6
Hub == 7
ProtectingIce == 8
RunnerID == 9
PrintedCards == 1..9
PrintedNames == << "Anonymous Tip","Project Beale","Hedge Fund","Beanstalk Royalties",
                   "Hedge Fund","Political Dealings","Near-Earth Hub","Wraparound","Runner identity" >>
PrintedData == [c \in PrintedCards |-> [name |-> PrintedNames[c], owner |-> IF c=RunnerID THEN PRunner ELSE PCorp]]
ExistingRemote == "RemoteB"
PoliticalRemote == "RemoteA"
NewRemote == "RemoteC"
InitialServers ==
    [s \in CentralServers4 \cup {ExistingRemote,PoliticalRemote} |->
          [kind |-> IF s \in CentralServers4 THEN "Central" ELSE "Remote"]]
PrintedRoot(server) ==
    [NoInstallDestination8 EXCEPT !.loc="RemoteRoot", !.area="Root",
        !.server=server, !.serverKind="Remote"]
InitialPrintedObject(c,deck) ==
    LET p == PrintedData[c].owner
        kind == CASE c \in {Tip,HedgeA,Beanstalk,HedgeB} -> "Operation" [] c=Beale -> "Agenda"
                  [] c=Political -> "Asset" [] c=ProtectingIce -> "Ice" [] OTHER -> "Identity"
        zone == CASE c=Tip -> "CorpHand" [] c \in {Hub,RunnerID} -> p \o "Identity"
                  [] c \in {Political,ProtectingIce} -> "Play" [] c \in SetupRange(deck) -> "CorpDeck"
                  [] OTHER -> "CorpDiscard"
        o == [card |-> c, form |-> "Card", side |-> p, kind |-> kind, zone |-> zone, loc |-> zone,
              face |-> CASE c \in {Political,Hub,RunnerID} -> "Up" [] c=ProtectingIce -> "Down"
                          [] zone="CorpDiscard" -> "Down" [] OTHER -> "None",
              host |-> 0, installed |-> c \in {Political,ProtectingIce}, rezzed |-> c=Political,
              marks |-> {}, area |-> "None", server |-> "None", serverKind |-> "None", position |-> "None",
              playCost |-> 0, playX |-> FALSE, subtypes |-> IF c=Beale THEN {"Research"} ELSE {},
              installCost |-> 0, installX |-> FALSE]
    IN CASE c=Political -> WithCardLocation8(o,PrintedRoot(PoliticalRemote))
         [] c=ProtectingIce -> WithCardLocation8(o,[PrintedRoot(ExistingRemote) EXCEPT
                      !.area="Protecting", !.loc="Protecting", !.position="Outer"])
         [] OTHER -> o
PrintedDeck(short,paired) ==
    IF short THEN <<Beale,HedgeA,Beanstalk>>
    ELSE IF paired THEN <<Beale,HedgeA,HedgeB,Beanstalk>> ELSE <<Beale,HedgeA,Beanstalk,HedgeB>>
PrintedInit ==
    \E short, paired, alreadyCreated \in BOOLEAN :
      LET deck == PrintedDeck(short,paired)
          objects == [c \in PrintedCards |-> InitialPrintedObject(c,deck)]
      IN /\ ~(short /\ paired)
         /\ position=OpenDrawStore(objects,
            [p \in SetupPlayers |-> IF p=PCorp THEN deck ELSE <<>>],
            [p \in SetupPlayers |-> IF p=PCorp THEN <<Tip>> ELSE <<>>],
            [p \in SetupPlayers |-> IF p=PCorp /\ short THEN <<HedgeB>> ELSE <<>>])
         /\ tail=[stage |-> "Action", short |-> short, paired |-> paired, alreadyCreated |-> alreadyCreated, choice |-> "None",
                  turn |-> [id |-> 3,owner |-> PCorp,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE, begunCounts |-> [p \in SetupPlayers |-> IF p=PCorp THEN 2 ELSE 1]],
                  clicks |-> 3, credits |-> 5, action |-> <<>>, play |-> <<>>, install |-> <<>>,
                  servers |-> InitialServers, firstThisTurn |-> IF alreadyCreated THEN ExistingRemote ELSE "None", newServerEvent |-> <<>>,
                  known |-> EmptyDrawMap, reveal |-> {}, held |-> {},
                  eligibleRemote |-> "None", installedEvent |-> {}, hostedChild |-> FALSE]

TipActionKey == BasicActionKey5(PCorp,"Play")
TipActionCaller == [kind |-> "Action", id |-> 1, turn |-> 3]
TipDrawCaller == [kind |-> "PlayAbility", play |-> 10, source |-> Tip]
DealingsCaller == [kind |-> "DrawReaction", batch |-> 1, reaction |-> 2001, source |-> Political]
HubCaller == [kind |-> "InstallReaction", install |-> 20, source |-> Hub, server |-> NewRemote]

TakePlayAction ==
    LET cost == BasicAction5(PCorp,"Play").clicks
        a == NewAction5(1,PCorp,TipActionKey)
    IN /\ tail.clicks>=cost
       /\ Tip \in SetupRange(position.hands[PCorp])
       /\ BasicCardTarget5(PCorp,"Play",position.objects[Tip].kind,"HQ",FALSE)
       /\ ActionStart5(tail.turn,PCorp,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,a.id,TipActionKey,a)
       /\ tail'=[tail EXCEPT !.stage="Play", !.clicks=@-cost, !.action=a]
       /\ UNCHANGED position

PlayTip ==
    LET p == position
        a == [tail.action EXCEPT !.status="Effects"]
        f == OpenPlay8(10,Tip,PCorp,TipActionCaller)
        id == NextIncarnation(p.used)
        objects == DrawInsert(DrawRemove(p.objects,{Tip}),id,PlayedPlacementRow8(p.objects[Tip],TRUE))
        started == [f EXCEPT !.object=id, !.stage="8.6.7b", !.kind="Operation"]
        tx == [id |-> 10, procedureId |-> 10, object |-> id, allPaid |-> TRUE,
               basePart |-> PlayInherentPart8(objects[id],0),playCostIgnored |-> FALSE,
               paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [started EXCEPT !.stage="CostBarrier", !.transaction=10, !.checkpointRequired=TRUE]
        afterCost == [paid EXCEPT !.stage="8.6.7c"]
        active == [afterCost EXCEPT !.stage="8.6.7d", !.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        s == [p EXCEPT !.hands[PCorp]= <<>>, !.objects=objects, !.used=@ \cup {id}]
    IN /\ ActionEffectsBegin5(tail.action,a,TRUE)
       /\ BeginPlay8(f,started,p.objects,objects,id,p.used,TRUE)
       /\ tx.basePart.exists /\ tx.basePart.amount=0
       /\ PayPlayStep8(started,paid,objects,tx,FALSE,0,TRUE)
       /\ DrainPlayCostBarrier8(paid,afterCost,10,100,TRUE)
       /\ ActivatePlayedCard8(afterCost,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ tail'=[tail EXCEPT !.stage="Tip", !.action=a, !.play=met]
       /\ position'=s

TipDraw ==
    LET p == tail.play
        active == [p EXCEPT !.stage="8.6.7f"]
    IN /\ OpenPlayAbilities8(p,active,101,TRUE)
       /\ PlayEffectiveCardActivity8(active,active.object,position.objects[active.object],FALSE)
       /\ PushDraw(position,position',1,{PCorp},[x \in {PCorp} |-> 3],FALSE,PCorp,10,TipDrawCaller)
       /\ tail'=[tail EXCEPT !.stage="OuterDraw", !.play=active]

DealingsEligible(s) ==
    LET b == s.frames[1].batch
        asset == s.objects[Political]
        drawn == DrawnIds8(b,s.objects,s.transits,PCorp)
        eventCards == UNION {e.objects : e \in s.events[1]}
    IN IF ~asset.installed \/ ~asset.rezzed \/ asset.face#"Up" THEN {}
       ELSE {id \in drawn \cap eventCards :
               s.objects[id].kind="Agenda" /\
               DrawSpecificAbilitySees8(b,s.objects,s.transits,id,[triggerRefersDrawn |-> TRUE,batchId |-> 1,player |-> PCorp])}
DealingsTargets ==
    {server \in RemoteServerIds4(tail.servers) :
         AgendaAssetRootOccupants(position.objects,server)={}} \cup {NewRemote}
DecideDealings ==
    LET eligible == DealingsEligible(position)
    IN \/ /\ eligible #{}
          /\ tail'=[tail EXCEPT !.stage="OuterReturn", !.choice="Decline"]
          /\ UNCHANGED position
       \/ \E server \in DealingsTargets :
          \E id \in eligible :
            LET f == OpenInstall8(20,id,PCorp,"Down",DealingsCaller,"None")
                fresh == NextIncarnation(position.used)
                objects == DrawInsert(DrawRemove(position.objects,{id}),fresh,InstallStagingRow8(position.objects[id],"Down",TRUE))
                staged == [f EXCEPT !.stage="8.5.16b", !.object=fresh]
            IN /\ BeginInstall8(f,staged,position.objects,objects,fresh,position.used,TRUE,FALSE,TRUE)
               /\ position'=[position EXCEPT !.objects=objects, !.used=@ \cup {fresh},
                               !.transits=DrawRemove(@,{id})]
               /\ tail'=[tail EXCEPT !.stage="Install", !.install=staged, !.choice=server,
                               !.reveal={position.objects[id].card}, !.eligibleRemote=server,
                               !.held=AsideGroupIds8(position.objects,position.transits,1) \ {id}]

PlaceBeale ==
    LET s == position
        f == tail.install
        server == tail.choice
        dest == PrintedRoot(server)
        new == server \notin DOMAIN tail.servers
        declared == [f EXCEPT !.stage="8.5.16c", !.destination=dest, !.newRemote=new]
        payable == [declared EXCEPT !.stage="8.5.16d"]
        tx == [id |-> 20, procedureId |-> 20, object |-> f.object, allPaid |-> TRUE,
               basePart |-> InstallInherentPart8(s.objects[f.object],f.face,s.objects,dest,0),
               installCostIgnored |-> FALSE, paidSomething |-> FALSE, checkpointRequired |-> FALSE]
        barrier == [payable EXCEPT !.stage="CostBarrier", !.transaction=20]
        cleared == [barrier EXCEPT !.stage="8.5.16e"]
        placed == [cleared EXCEPT !.stage="8.5.16f"]
        done == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
        servers == IF new THEN DrawInsert(tail.servers,server,[kind |-> "Remote"]) ELSE tail.servers
        objects == [s.objects EXCEPT ![f.object]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
        event == IF new THEN <<[tag |-> "RemoteCreated", turn |-> tail.turn.id, server |-> server,
                               install |-> f.id, first |-> tail.firstThisTurn="None"]>> ELSE <<>>
    IN /\ DeclareInstallDestination8(f,declared,s.objects,dest,new,tail.servers,DOMAIN tail.servers,FALSE,TRUE,{},{})
       /\ FinishInstallLikeTrash8(declared,payable,s.objects,{},{},
                                  [id \in DOMAIN s.objects |-> s.objects[id].kind],
                                  [id \in DOMAIN s.objects |-> s.objects[id].side],LAMBDA ids : 0,TRUE)
       /\ ~tx.basePart.exists /\ PayInstallStep8(payable,barrier,s.objects,tx,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,cleared,20,0,TRUE)
       /\ ServerRootLimits4(objects,EmptyDrawMap,server)
       /\ InstallAtDestination8(cleared,placed,s.objects,objects,tail.servers,servers,DOMAIN tail.servers,{},TRUE)
       /\ FinishInstall8(placed,done,objects,{InstallBeginEvent8(placed)})
       /\ position'=[s EXCEPT !.objects=objects]
       /\ tail'=[tail EXCEPT !.stage="InstallCheckpoint", !.install=done, !.servers=servers,
                      !.known=DrawInsert(@,server,s.objects[f.object].card),
                      !.newServerEvent=event, !.installedEvent={InstallBeginEvent8(placed)},
                      !.firstThisTurn=IF new /\ @="None" THEN server ELSE @]

HubCondition ==
    /\ position.objects[Hub].zone="CorpIdentity" /\ position.objects[Hub].face="Up"
    /\ Len(tail.newServerEvent)=1
    /\ LET e == tail.newServerEvent[1]
       IN e.tag="RemoteCreated" /\ e.first /\ e.turn=tail.turn.id
          /\ e.server=tail.install.destination.server /\ e.install=tail.install.id
          /\ e.server=tail.firstThisTurn /\ e.server \in DOMAIN tail.servers
          /\ tail.install.installedOccurred
HubDraw ==
    /\ HubCondition /\ ~tail.hostedChild
    /\ PushDraw(position,position',2,{PCorp},[p \in {PCorp} |-> 1],FALSE,PCorp,Hub,HubCaller)
    /\ tail'=[tail EXCEPT !.stage="ChildDraw", !.hostedChild=TRUE]

ReturnBeale ==
    LET f == tail.install
        checked == [f EXCEPT !.verificationDone=TRUE]
        returned == [checked EXCEPT !.returned=TRUE]
        childReturned == IF tail.hostedChild THEN position.frames[2].batch.returned ELSE ~HubCondition
    IN /\ VerifyInstalledCard8(f,checked,FALSE,FALSE,EmptyDrawMap)
       /\ ReturnInstallToCaller8(checked,returned,childReturned,DealingsCaller)
       /\ tail'=[tail EXCEPT !.stage="OuterReturn", !.install=returned]
       /\ UNCHANGED position

PrintedProcess(kind) ==
    LET b == DrawItem(position).batch
    IN CASE b.stage="SetAside" ->
           /\ IF b.countsReady THEN StageDraw(position,position') ELSE DrawLock(position,position',b.amounts)
           /\ tail'=IF position'.winner=PRunner THEN [tail EXCEPT !.stage="Shortage"] ELSE tail
      [] b.stage="Checkpoint" ->
           /\ StartDrawWindow(position,position')
           /\ tail'=IF kind="OuterDraw" THEN [tail EXCEPT !.stage="Dealings"] ELSE tail
      [] b.stage="DrawReactions" ->
           /\ (IF kind="ChildDraw" \/ tail.choice="Decline" THEN TRUE ELSE tail.install.returned)
           /\ DrainDrawWindow(position,position') /\ UNCHANGED tail
      [] b.stage="Return" -> TransferDrawnToHands(position,position',PrintedData) /\ UNCHANGED tail
      [] b.stage="Complete" ->
           /\ ReturnDrawFrame(position,position',IF kind="ChildDraw" THEN HubCaller ELSE TipDrawCaller)
           /\ tail'=[tail EXCEPT !.stage=IF kind="ChildDraw" THEN "InstallReturn" ELSE "TipReturn"]

FinishTip ==
    LET p == tail.play
        s == position
        abilityReceipt == [playId |-> p.id, object |-> p.object, allPlayAbilitiesResolved |-> s.frames[1].batch.returned,
                           ownedTimingIds |-> {1}, returnedTimingIds |-> {1}, ownEndTriggersResolved |-> TRUE]
        beforeTrash == [p EXCEPT !.stage="8.6.7g"]
        old == p.object
        fresh == FreshDrawMap(s.used,{old})
        objects == DrawObjectBatch(s,{old},fresh,"CorpDiscard","Up")
        cleanup == [playId |-> p.id, object |-> p.object, disposition |-> "Trash", trashInstructionComplete |-> TRUE]
        cleared == [beforeTrash EXCEPT !.stage="8.6.7h"]
        met == [cleared EXCEPT !.stage="8.6.7i"]
        done == [met EXCEPT !.stage="Complete", !.complete=TRUE]
        returned == [done EXCEPT !.returned=TRUE]
        a == [tail.action EXCEPT !.status="Complete"]
        events == {[tag |-> "PlayResolved", object |-> p.object, kind |-> p.kind, actor |-> p.actor, playId |-> p.id]}
    IN /\ FinishPlayAbilities8(p,beforeTrash,abilityReceipt)
       /\ CardBatchTransfer8(s.objects,objects,{old},fresh,s.used,"CorpDiscard","Up",[i \in {old} |-> "CorpDiscard"])
       /\ FinishPlayCleanup8(beforeTrash,cleared,s.objects,FALSE,FALSE,cleanup,EmptyDrawMap,EmptyDrawMap,EmptyDrawMap)
       /\ MeetPlayResolvedConditions8(cleared,met,events)
       /\ CompletePlay8(met,done) /\ ReturnPlayToCaller8(done,returned,TRUE,TipActionCaller)
       /\ ActionComplete5(tail.action,a,returned.returned)
       /\ position'=[s EXCEPT !.objects=objects, !.discard[PCorp]=Append(@,fresh[old]), !.used=@ \cup ImagesDrawMap(fresh)]
       /\ tail'=[tail EXCEPT !.stage="Done", !.play=returned, !.action=a]

PrintedMove ==
    CASE tail.stage="Action" -> TakePlayAction
      [] tail.stage="Play" -> PlayTip
      [] tail.stage="Tip" -> TipDraw
      [] tail.stage="Dealings" -> DecideDealings
      [] tail.stage="Install" -> PlaceBeale
      [] tail.stage="InstallCheckpoint" -> IF HubCondition THEN HubDraw ELSE ReturnBeale
      [] tail.stage="InstallReturn" -> ReturnBeale
      [] tail.stage="TipReturn" -> FinishTip
      [] tail.stage \in {"OuterDraw","OuterReturn","ChildDraw"} -> PrintedProcess(tail.stage)
      [] OTHER -> FALSE
PrintedNext == PrintedMove \/ (tail.stage \in {"Done","Shortage"} /\ UNCHANGED printedVars)
PrintedSpec == PrintedInit /\ [][PrintedNext]_printedVars /\ WF_printedVars(PrintedMove)

PrintedInventory ==
    /\ {position.objects[id].card : id \in DOMAIN position.objects}=PrintedCards
    /\ Cardinality(DOMAIN position.objects)=Cardinality(PrintedCards)
    /\ DOMAIN position.transits={id \in DOMAIN position.objects : position.objects[id].zone="SetAside"}
    /\ DOMAIN position.objects \subseteq position.used
    /\ \A p \in SetupPlayers :
        /\ DeckObjectOrder8(position.objects,p,position.decks[p])
        /\ SetupRange(position.hands[p])={id \in DOMAIN position.objects : position.objects[id].zone=p \o "Hand"}
        /\ SetupRange(position.discard[p])={id \in DOMAIN position.objects : position.objects[id].zone=p \o "Discard"}
    /\ tail.credits=5 /\ tail.clicks=(IF tail.stage="Action" THEN 3 ELSE 2)

PhysicalAt(s,ids) == {s.objects[id].card : id \in ids}
ChildAside(s) == AsideGroupIds8(s.objects,s.transits,2)
OuterAside(s) == AsideGroupIds8(s.objects,s.transits,1)

PrintedResults ==
    LET s == position
        hand == PhysicalAt(s,SetupRange(s.hands[PCorp]))
        fourth == IF tail.paired THEN Beanstalk ELSE HedgeB
    IN /\ tail.firstThisTurn=(IF tail.alreadyCreated THEN ExistingRemote ELSE IF NewRemote \in DOMAIN tail.servers THEN NewRemote ELSE "None")
       /\ (tail.hostedChild => /\ tail.choice=NewRemote /\ ~tail.alreadyCreated /\ HubCondition
                                  /\ s.frames[2].parent=1 /\ s.frames[2].batch.caller=HubCaller
                                  /\ s.frames[1].batch.caller=TipDrawCaller)
       /\ (tail.stage="ChildDraw" /\ s.frames[2].batch.stage \in {"SetAside","Checkpoint","DrawReactions","Return"}
           => /\ OuterAside(s)=tail.held /\ hand={} /\ Len(s.receipts)=0
              /\ (s.frames[2].batch.stage#"SetAside" => PhysicalAt(s,ChildAside(s))={fourth}))
       /\ (tail.stage="InstallReturn" =>
              /\ s.frames[2].batch.returned /\ OuterAside(s)=tail.held /\ ChildAside(s)={}
              /\ Len(s.receipts)=1 /\ s.receipts[1].rest=tail.held /\ hand={fourth})
       /\ (tail.stage="Shortage" =>
              /\ tail.short /\ ~tail.alreadyCreated /\ tail.choice=NewRemote /\ s.winner=PRunner /\ s.stack= <<1,2>>
              /\ OuterAside(s)=tail.held /\ ChildAside(s)={} /\ hand={}
              /\ s.events[2]={} /\ s.receipts= <<>> /\ Len(s.decks[PCorp])=0
              /\ ~tail.install.returned /\ ~tail.play.returned /\ tail.action.status="Effects")
       /\ (tail.stage="Done" =>
              /\ s.winner="None" /\ s.stack= <<>> /\ DOMAIN s.transits={}
              /\ tail.play.returned /\ tail.action.status="Complete"
              /\ Tip \in PhysicalAt(s,SetupRange(s.discard[PCorp]))
              /\ IF tail.choice="Decline"
                 THEN /\ hand={Beale} \cup SetupRange(SubSeq(PrintedDeck(tail.short,tail.paired),2,3))
                      /\ DOMAIN tail.known={} /\ DOMAIN tail.servers=DOMAIN InitialServers
                      /\ Len(s.decks[PCorp])=(IF tail.short THEN 0 ELSE 1)
                 ELSE /\ tail.install.returned /\ tail.known[tail.choice]=Beale
                      /\ s.objects[tail.install.object].installed /\ s.objects[tail.install.object].face="Down"
                      /\ s.objects[tail.install.object].card=Beale
                      /\ IF tail.choice=NewRemote /\ ~tail.alreadyCreated
                         THEN /\ hand={HedgeA,Beanstalk,HedgeB} /\ Len(s.decks[PCorp])=0
                              /\ Len(s.receipts)=2 /\ s.receipts[1].batch=2 /\ s.receipts[2].batch=1
                         ELSE /\ tail.choice \in {ExistingRemote,NewRemote} /\ ~tail.hostedChild
                              /\ hand=SetupRange(SubSeq(PrintedDeck(tail.short,tail.paired),2,3))
                              /\ Len(s.decks[PCorp])=(IF tail.short THEN 0 ELSE 1))

FlipSecret(c) == CASE c=Beanstalk -> HedgeB [] c=HedgeB -> Beanstalk [] OTHER -> c
PrintedTwin(s) ==
    [s EXCEPT !.objects=[id \in DOMAIN @ |-> [@[id] EXCEPT !.card=FlipSecret(@)]]]
PrintedOpponent(s) ==
    [draw |-> DrawObserver(s,PRunner,tail.known), chosen |-> tail.choice,
     reveal |-> tail.reveal, servers |-> tail.servers, winner |-> s.winner, openTip |-> tail.stage \in
        {"Tip","OuterDraw","Dealings","Install","InstallCheckpoint","ChildDraw","InstallReturn","OuterReturn","TipReturn","Shortage"}]
PrintedPrivacy ==
    LET public == PrintedOpponent(position)
        twin == PrintedTwin(position)
        own == DrawObserver(position,PCorp,tail.known)
        ownTwin == DrawObserver(twin,PCorp,tail.known)
    IN /\ DOMAIN public.draw.ownAside={} /\ public.draw.ownHand= <<>>
       /\ (~tail.short => public=PrintedOpponent(twin))
       /\ (~tail.short /\ Len(position.stack)>0 /\ position.winner="None" /\ DOMAIN position.transits#{}
           => own.ownAside # ownTwin.ownAside)

NoPrintedNewWitness == ~(tail.stage="Done" /\ tail.choice=NewRemote /\ tail.hostedChild /\ ~tail.paired)
NoPrintedPairedWitness == ~(tail.stage="Done" /\ tail.choice=NewRemote /\ tail.hostedChild /\ tail.paired)
NoPrintedExistingWitness == ~(tail.stage="Done" /\ tail.choice=ExistingRemote)
NoPrintedDeclineWitness == ~(tail.stage="Done" /\ tail.choice="Decline")
NoPrintedPriorWitness == ~(tail.stage="Done" /\ tail.choice=NewRemote /\ tail.alreadyCreated /\ ~tail.hostedChild)
NoPrintedShortWitness == tail.stage#"Shortage"
PrintedTerminates == <> (tail.stage \in {"Done","Shortage"})
==============================================================================
