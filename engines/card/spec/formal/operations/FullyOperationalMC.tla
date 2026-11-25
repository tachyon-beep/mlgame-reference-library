---- MODULE FullyOperationalMC ----
EXTENDS DrawFrameStore, Section10

CONSTANT RecountAfterPass
VARIABLES state, cards

CorpSeat == "Corp"
Operation == 1
Political == 2
Atlas == 10
PlaySHA == "87cdf61e260ec075f214828e8d9bae36cfab860c6431c4ba733f10d611595793"
PoliticalSHA == "4d54028ee72f7d934578ae13cd8f7e40d92a25c80fdf5d642c4c3ad54fcc7c20"
AtlasSHA == "778902b38283c3db90dd305f062d32a5a79c1bd9387d8a9c1fd70f9ffa39c53b"
FundedRemote == "Funded"
IceOnly == "IceOnly"
RootOnly == "RootOnly"
Servers == [server \in CentralServers4 \cup {FundedRemote,IceOnly,RootOnly} |->
              [kind |-> IF server \in CentralServers4 THEN "Central" ELSE "Remote"]]
Deck == <<Atlas,11,12,13,14,15>>
RootFor(server) ==
 [NoInstallDestination8 EXCEPT !.loc=IF server \in CentralServers4 THEN "CentralRoot" ELSE "RemoteRoot",
      !.area="Root",!.server=server,!.serverKind=Servers[server].kind]
ProtectionFor(server) ==
 [RootFor(server) EXCEPT !.loc="Protecting",!.area="Protecting",!.position=server \o "Outer"]
Row(c,title,sha,kind,zone) ==
 [card |-> c, title |-> title, sourceSHA |-> sha, form |-> "Card", side |-> CorpSeat, kind |-> kind,
  zone |-> zone, loc |-> zone, face |-> "Down", host |-> 0, installed |-> FALSE, rezzed |-> FALSE,
  marks |-> {}, area |-> "None", server |-> "None", serverKind |-> "None", position |-> "None",
  playCost |-> IF c=Operation THEN 1 ELSE 0, playX |-> FALSE, subtypes |-> {},
  installCost |-> 0, installX |-> FALSE]
Ice(c,server) ==
 [WithCardLocation8(Row(c,"Ice Wall","b04d412cb69399a030ca5c4b6295552c34f4bf9aecdc7694dfb180370d6249d3",
                        "Ice","Play"),ProtectionFor(server)) EXCEPT !.installed=TRUE]
Root(c,title,sha,kind,server) ==
 [WithCardLocation8(Row(c,title,sha,kind,"Play"),RootFor(server)) EXCEPT !.installed=TRUE]
Board(funded) ==
 [c \in (1..7 \cup SetupRange(Deck)) \ (IF funded THEN {} ELSE {3}) |->
    CASE c=Operation -> Row(c,"Fully Operational",PlaySHA,"Operation","CorpHand")
      [] c=Political -> [Root(c,"Political Dealings",PoliticalSHA,"Asset",FundedRemote)
                         EXCEPT !.rezzed=TRUE,!.face="Up"]
      [] c=3 -> Ice(c,FundedRemote)
      [] c=4 -> Ice(c,IceOnly)
      [] c=5 -> Root(c,"Ash 2X3ZB9CY","1ec361cb753692fe141f9ba96caf4fdf1b65353de488c826a2f2ef775d3f56e2",
                     "Upgrade",RootOnly)
      [] c=6 -> Ice(c,"HQ")
      [] c=7 -> Root(c,"Crisium Grid","897f91a116017e8f4496e20c0839c37dea1915e1d1fae54eca999b3df364c5ba","Upgrade","HQ")
      [] c=Atlas -> Row(c,"Project Atlas",AtlasSHA,"Agenda","CorpDeck")
      [] c \in {11,13,15} -> Row(c,"Hedge Fund","34dbd6013ba498eaa4917792e48ab4400981d2846426f687764935d92ec9b8ce",
                                "Operation","CorpDeck")
      [] OTHER -> Row(c,"Beanstalk Royalties","ec4847f5c970a36db65f34dab1c8168176cdb29913f8be8cb3a13b322573cab3","Operation","CorpDeck")]
Owners == [c \in 1..15 |-> [owner |-> CorpSeat]]
Turn == [id |-> 3,owner |-> CorpSeat,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
         begunCounts |-> [p \in SetupPlayers |-> IF p=CorpSeat THEN 2 ELSE 1]]
ActionKey == BasicActionKey5(CorpSeat,"Play")
ActionCaller == [kind |-> "Action",id |-> 1,turn |-> Turn.id]
Program == [definition |-> [card |-> "fully_operational", sha |-> PlaySHA],entry |-> 1,
            nodes |-> [n \in 1..4 |->
                 [kind |-> IF n=1 THEN "Choice" ELSE "Effect",next |-> IF n \in {2,3} THEN 4 ELSE 0,
                  options |-> [i \in {1,2} |-> i+1]]]]
Spec == [modal |-> EmptyDrawMap,repeat |-> [kind |-> "Fixed",node |-> 4]]
InitialRepeat == [pass |-> 0,requested |-> FALSE,captured |-> FALSE,total |-> 0,remaining |-> 0]
OperationInit ==
 \E funded \in BOOLEAN:
 /\ cards=OpenDrawStore(Board(funded),
       [p \in SetupPlayers |-> IF p=CorpSeat THEN Deck ELSE <<>>],
       [p \in SetupPlayers |-> IF p=CorpSeat THEN <<Operation>> ELSE <<>>],
       [p \in SetupPlayers |-> <<>>])
 /\ state=[stage |-> "PlayAction",funded |-> funded,credits |-> 5,clicks |-> 3,
            action |-> <<>>,play |-> <<>>,pc |-> 1,repeat |-> InitialRepeat,
            capture |-> EmptyDrawMap,paid |-> FALSE,payouts |-> <<>>,passEnds |-> <<>>,
            installations |-> <<>>,install |-> <<>>,passCheckpoint |-> EmptyDrawMap]
RootCards(objects,server) ==
 {o \in DOMAIN objects: objects[o].form="Card" /\ objects[o].zone="Play" /\
                         objects[o].installed /\ objects[o].server=server /\ objects[o].area="Root"}
Qualified(objects) ==
 {server \in RemoteServerIds4(Servers):
    RootCards(objects,server)#{} /\ InstalledProtectingIce8(objects,server)#{}}
Runtime == [id |-> 10, pc |-> state.pc, repeat |-> state.repeat, program |-> Program,
            specification |-> Spec, modal |-> EmptyDrawMap,
            ability |-> [source |-> ObjectAbilitySource9(state.play.object)]]
DrawId == 100+state.repeat.pass
DrawCaller == [kind |-> "PlayAbility",play |-> state.play.id,source |-> state.play.object,
               occurrence |-> <<Runtime.id,state.repeat.pass,3>>]
InstallCaller == [kind |-> "DrawReaction",batch |-> DrawId,source |-> Political]
PlayAction ==
 /\ state.stage="PlayAction"
 /\ LET cost == BasicAction5(CorpSeat,"Play").clicks
        a == NewAction5(1,CorpSeat,ActionKey)
    IN /\ state.clicks>=cost /\ Operation \in SetupRange(cards.hands[CorpSeat])
       /\ BasicCardTarget5(CorpSeat,"Play",cards.objects[Operation].kind,"HQ",FALSE)
       /\ ActionStart5(Turn,CorpSeat,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,a.id,ActionKey,a)
       /\ state'=[state EXCEPT !.stage="StagePlay",!.clicks=@-cost,!.action=a]
 /\ UNCHANGED cards
StagePlay ==
 /\ state.stage="StagePlay"
 /\ LET a == [state.action EXCEPT !.status="Effects"]
        f == OpenPlay8(10,Operation,CorpSeat,ActionCaller)
        id == NextIncarnation(cards.used)
        objects == DrawInsert(DrawRemove(cards.objects,{Operation}),id,PlayedPlacementRow8(cards.objects[Operation],TRUE))
        started == [f EXCEPT !.object=id,!.stage="8.6.7b",!.kind="Operation",!.subtypes=objects[id].subtypes]
        base == PlayInherentPart8(objects[id],0)
        tx == [id |-> 20,procedureId |-> f.id,object |-> id,allPaid |-> state.credits>=base.amount,
               basePart |-> base,playCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [started EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=TRUE]
    IN /\ ActionEffectsBegin5(state.action,a,TRUE)
       /\ BeginPlay8(f,started,cards.objects,objects,id,cards.used,TRUE)
       /\ base.exists /\ base.amount=1
       /\ PayPlayStep8(started,paid,objects,tx,FALSE,0,TRUE)
       /\ state'=[state EXCEPT !.stage="CostBarrier",!.action=a,!.play=paid,!.paid=TRUE,!.credits=@-base.amount]
       /\ cards'=[cards EXCEPT !.objects=objects,!.hands[CorpSeat]= <<>>,!.used=@ \cup {id}]
ActivateOperation ==
 /\ state.stage="CostBarrier"
 /\ LET f == state.play
        drained == [f EXCEPT !.stage="8.6.7c"]
        active == [drained EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        resolving == [met EXCEPT !.stage="8.6.7f"]
    IN /\ DrainPlayCostBarrier8(f,drained,20,21,TRUE)
       /\ ActivatePlayedCard8(drained,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,resolving,22,TRUE)
       /\ state'=[state EXCEPT !.stage="Choose",!.play=resolving]
 /\ UNCHANGED cards
Continuation(r,control,capture) == OccurrenceContinuation912(r,control,capture)
NoCapture == [tag |-> "NoRepetitionCount"]
NoChoice == [mode |-> "Removed",option |-> 0,requested |-> FALSE]
ReadjustedRuntime ==
 IF RecountAfterPass /\ state.repeat.captured
 THEN [Runtime EXCEPT !.repeat.remaining=@+MaxOf(0,Cardinality(Qualified(cards.objects))-state.repeat.total)]
 ELSE Runtime
ChoosePayout ==
 /\ state.stage="Choose"
 /\ PlayEffectiveCardActivity8(state.play,state.play.object,cards.objects[state.play.object],FALSE)
 /\ \E choice \in {1,2}:
    LET next == Continuation(Runtime,[mode |-> "Selected",option |-> choice,requested |-> FALSE],NoCapture)
    IN /\ state'=[state EXCEPT !.stage=IF choice=1 THEN "Gain" ELSE "OpenDraw",!.pc=next.sourceNode]
       /\ UNCHANGED cards
CompletePayout(kind,newCredits) ==
 LET next == Continuation(ReadjustedRuntime,NoChoice,NoCapture)
     boundary == NewCheckpoint103(300+Len(state.payouts)+1,
                      <<Runtime.id,Runtime.ability.source,state.repeat.pass>>,Cardinality(cards.used),{state.play.id})
     payouts == Append(state.payouts,[pass |-> state.repeat.pass,source |-> Runtime.ability.source,kind |-> kind,
                                      node |-> state.pc,draw |-> IF kind="Draw" THEN DrawId ELSE 0])
 IN state'=[state EXCEPT !.stage=IF state.repeat.pass=0 THEN "Capture" ELSE "PassCheckpoint",
                          !.payouts=payouts,!.credits=newCredits,!.pc=next.sourceNode,!.repeat=next.repeat,
                          !.passCheckpoint=IF state.repeat.pass=0 THEN @ ELSE boundary]
GainPayout ==
 /\ state.stage="Gain" /\ state.pc=2
 /\ CompletePayout("Gain",state.credits+2)
 /\ UNCHANGED cards
OpenOperationDraw ==
 /\ state.stage="OpenDraw" /\ state.pc=3
 /\ PushDraw(cards,cards',DrawId,{CorpSeat},[p \in {CorpSeat} |-> 2],FALSE,CorpSeat,Runtime.id,DrawCaller)
 /\ state'=[state EXCEPT !.stage="Draw"]
DrawProgress ==
 /\ state.stage="Draw"
 /\ LET b == DrawItem(cards).batch
    IN CASE b.stage="SetAside" -> /\ (IF b.countsReady THEN StageDraw(cards,cards') ELSE DrawLock(cards,cards',b.amounts))
                                   /\ UNCHANGED state
         [] b.stage="Checkpoint" -> /\ StartDrawWindow(cards,cards')
                                    /\ state'=[state EXCEPT !.stage="DealingsChoice"]
         [] OTHER -> FALSE
DrawnAgenda ==
 {o \in DrawnIds8(DrawItem(cards).batch,cards.objects,cards.transits,CorpSeat):
     o \in UNION {event.objects : event \in cards.events[DrawId]} /\
     cards.objects[o].kind="Agenda" /\ cards.objects[o].sourceSHA=AtlasSHA /\
     DrawSpecificAbilitySees8(DrawItem(cards).batch,cards.objects,cards.transits,o,
         [triggerRefersDrawn |-> TRUE,batchId |-> DrawId,player |-> CorpSeat])}
DealingsMenu ==
 IF cards.objects[Political].installed /\ cards.objects[Political].rezzed /\ cards.objects[Political].face="Up"
 THEN {<<o,server>> : o \in DrawnAgenda,
                       server \in {r \in {IceOnly} : RootCards(cards.objects,r)={}}}
 ELSE {}
ChooseDealings ==
 /\ state.stage="DealingsChoice"
 /\ \/ /\ state'=[state EXCEPT !.stage="DrawReturn"] /\ UNCHANGED cards
    \/ \E choice \in DealingsMenu:
       LET o == choice[1]
           f == OpenInstall8(600+DrawId,o,CorpSeat,"Down",InstallCaller,"None")
           fresh == NextIncarnation(cards.used)
           objects == DrawInsert(DrawRemove(cards.objects,{o}),fresh,InstallStagingRow8(cards.objects[o],"Down",TRUE))
           staged == [f EXCEPT !.object=fresh,!.stage="8.5.16b"]
       IN /\ BeginInstall8(f,staged,cards.objects,objects,fresh,cards.used,TRUE,FALSE,TRUE)
          /\ cards'=[cards EXCEPT !.objects=objects,!.transits=DrawRemove(@,{o}),!.used=@ \cup {fresh}]
          /\ state'=[state EXCEPT !.stage="Install",!.install=staged,
                !.installations=Append(@,[pass |-> state.repeat.pass,card |-> cards.objects[o].card,reveal |-> o,
                                          installed |-> fresh,server |-> choice[2]])]
PlaceAtlas ==
 /\ state.stage="Install"
 /\ LET f == state.install
        server == IceOnly
        dest == RootFor(server)
        declared == [f EXCEPT !.stage="8.5.16c",!.destination=dest]
        payable == [declared EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(cards.objects[f.object],f.face,cards.objects,dest,0)
        tx == [id |-> f.id,procedureId |-> f.id,object |-> f.object,allPaid |-> TRUE,basePart |-> base,
               installCostIgnored |-> FALSE,paidSomething |-> FALSE,checkpointRequired |-> FALSE]
        barrier == [payable EXCEPT !.stage="CostBarrier",!.transaction=tx.id]
        cleared == [barrier EXCEPT !.stage="8.5.16e"]
        placed == [cleared EXCEPT !.stage="8.5.16f"]
        done == [placed EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
        checked == [done EXCEPT !.verificationDone=TRUE]
        returned == [checked EXCEPT !.returned=TRUE]
        objects == [cards.objects EXCEPT ![f.object]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
    IN /\ DeclareInstallDestination8(f,declared,cards.objects,dest,FALSE,Servers,DOMAIN Servers,FALSE,TRUE,{},{})
       /\ FinishInstallLikeTrash8(declared,payable,cards.objects,{},{},
              [i \in DOMAIN cards.objects |-> cards.objects[i].kind],
              [i \in DOMAIN cards.objects |-> CorpSeat],LAMBDA ids : 0,TRUE)
       /\ ~base.exists /\ PayInstallStep8(payable,barrier,cards.objects,tx,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,cleared,tx.id,0,TRUE)
       /\ InstallAtDestination8(cleared,placed,cards.objects,objects,Servers,Servers,DOMAIN Servers,{},TRUE)
       /\ ServerRootLimits4(objects,EmptyDrawMap,server)
       /\ FinishInstall8(placed,done,objects,{InstallBeginEvent8(placed)})
       /\ VerifyInstalledCard8(done,checked,FALSE,FALSE,EmptyDrawMap)
       /\ ReturnInstallToCaller8(checked,returned,TRUE,InstallCaller)
       /\ cards'=[cards EXCEPT !.objects=objects]
       /\ state'=[state EXCEPT !.stage="DrawReturn",!.install=returned]
ReturnOperationDraw ==
 /\ state.stage="DrawReturn"
 /\ LET b == DrawItem(cards).batch
    IN CASE b.stage="DrawReactions" -> /\ DrainDrawWindow(cards,cards') /\ UNCHANGED state
         [] b.stage="Return" -> /\ TransferDrawnToHands(cards,cards',Owners) /\ UNCHANGED state
         [] b.stage="Complete" -> /\ ReturnDrawFrame(cards,cards',DrawCaller) /\ CompletePayout("Draw",state.credits)

CaptureCount ==
 /\ state.stage="Capture" /\ state.pc=4 /\ Len(state.payouts)=1
 /\ cards.objects[state.play.object].card=Operation
 /\ cards.objects[state.play.object].sourceSHA=Program.definition.sha
 /\ PlayEffectiveCardActivity8(state.play,state.play.object,cards.objects[state.play.object],FALSE)
 /\ LET qualified == Qualified(cards.objects)
        ref == [source |-> Runtime.ability.source,node |-> 4,revision |-> 0]
        context == [id |-> 14,currentRef |-> ref]
        ret == [tag |-> "ExpectedEffectsProcedureReturn",contextId |-> 14,instruction |-> ref,
                snapshotId |-> Cardinality(cards.used),complete |-> TRUE,childrenReturned |-> TRUE]
        cap == [tag |-> "ResolvedRepetitionCount",instance |-> Runtime.id,source |-> Runtime.ability.source,
                definition |-> Program.definition,directive |-> 4,pass |-> 0,contextId |-> context.id,
                instruction |-> ref,snapshotId |-> ret.snapshotId,completion |-> ret,
                count |-> Cardinality(qualified),qualified |-> qualified]
        next == Continuation(Runtime,[mode |-> "Selected",option |-> 0,requested |-> TRUE],cap)
        boundary == NewCheckpoint103(301,<<Runtime.id,Runtime.ability.source,0>>,ret.snapshotId,{state.play.id})
    IN /\ OccurrenceCountCapture912(Runtime,context,ret,cap)
       /\ state'=[state EXCEPT !.stage="PassCheckpoint",!.capture=cap,!.pc=next.sourceNode,!.repeat=next.repeat,!.passCheckpoint=boundary]
 /\ UNCHANGED cards
StepPassCheckpoint ==
 /\ state.stage="PassCheckpoint" /\ state.passCheckpoint.phase="Steps"
 /\ LET f == state.passCheckpoint
        remaining == Tail(f.owed)
        after == [f EXCEPT !.owed=remaining,!.done=@ \cup {f.point},!.snapshotId=@+1,
                           !.point=IF remaining= <<>> THEN "10.3.2" ELSE Head(remaining),
                           !.phase=IF remaining= <<>> THEN "Completed" ELSE "Steps"]
    IN /\ CheckpointStageAdvance103(f,after,f.point,f.snapshotId+1)
       /\ state'=[state EXCEPT !.passCheckpoint=after]
 /\ UNCHANGED cards
FinishPassCheckpoint ==
 /\ state.stage="PassCheckpoint" /\ state.passCheckpoint.phase="Completed"
 /\ state.passCheckpoint.done=CheckpointStageSet103
 /\ state'=[state EXCEPT !.passEnds=Append(@,state.passCheckpoint),
                          !.stage=IF state.pc=0 THEN "FinishPlay" ELSE "Choose"]
 /\ UNCHANGED cards

CleanupOperation ==
 /\ state.stage="FinishPlay"
 /\ LET p == state.play
        draws == DOMAIN cards.frames
        receipt == [playId |-> p.id,object |-> p.object,
                     allPlayAbilitiesResolved |-> \A i \in draws : cards.frames[i].batch.returned,
                     ownedTimingIds |-> draws,returnedTimingIds |-> draws,ownEndTriggersResolved |-> TRUE]
        beforeTrash == [p EXCEPT !.stage="8.6.7g"]
        old == p.object
        fresh == FreshDrawMap(cards.used,{old})
        objects == DrawObjectBatch(cards,{old},fresh,"CorpDiscard","Up")
        cleanup == [playId |-> p.id,object |-> old,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
        cleared == [beforeTrash EXCEPT !.stage="8.6.7h"]
        met == [cleared EXCEPT !.stage="8.6.7i"]
        done == [met EXCEPT !.stage="Complete",!.complete=TRUE]
        returned == [done EXCEPT !.returned=TRUE]
        a == [state.action EXCEPT !.status="Complete"]
        events == {[tag |-> "PlayResolved",object |-> old,kind |-> p.kind,actor |-> p.actor,playId |-> p.id]}
    IN /\ FinishPlayAbilities8(p,beforeTrash,receipt)
       /\ CardBatchTransfer8(cards.objects,objects,{old},fresh,cards.used,"CorpDiscard","Up",
                             [i \in {old} |-> "CorpDiscard"])
       /\ FinishPlayCleanup8(beforeTrash,cleared,cards.objects,FALSE,FALSE,cleanup,EmptyDrawMap,EmptyDrawMap,EmptyDrawMap)
       /\ MeetPlayResolvedConditions8(cleared,met,events)
       /\ CompletePlay8(met,done) /\ ReturnPlayToCaller8(done,returned,TRUE,ActionCaller)
       /\ ActionComplete5(state.action,a,returned.returned)
       /\ cards'=[cards EXCEPT !.objects=objects,!.discard[CorpSeat]=Append(@,fresh[old]),!.used=@ \cup ImagesDrawMap(fresh)]
       /\ state'=[state EXCEPT !.stage="Done",!.play=returned,!.action=a]
OperationNext ==
 \/ PlayAction \/ StagePlay \/ ActivateOperation \/ ChoosePayout \/ GainPayout
 \/ OpenOperationDraw \/ DrawProgress \/ ChooseDealings \/ PlaceAtlas \/ ReturnOperationDraw
 \/ CaptureCount \/ StepPassCheckpoint \/ FinishPassCheckpoint \/ CleanupOperation
 \/ (state.stage="Done" /\ UNCHANGED <<cards,state>>)
Financial ==
 /\ state.clicks=IF state.stage="PlayAction" THEN 3 ELSE 2
 /\ state.credits=5-(IF state.paid THEN 1 ELSE 0)+
       2*Cardinality({i \in 1..Len(state.payouts) : state.payouts[i].kind="Gain"})
 /\ Len(cards.decks[CorpSeat])+2*Cardinality({id \in DOMAIN cards.frames : id \in DOMAIN cards.prefixes})=Len(Deck)
RepeatIntegrity ==
 /\ Len(state.passEnds)<=Len(state.payouts) /\ Len(state.payouts)-Len(state.passEnds)<=1
 /\ \A i \in 1..Len(state.passEnds) :
      /\ state.passEnds[i].done=CheckpointStageSet103
      /\ state.passEnds[i].caller = <<Runtime.id,Runtime.ability.source,i-1>>
 /\ \A i \in 1..Len(state.payouts) : state.payouts[i].pass=i-1 /\ state.payouts[i].source=Runtime.ability.source
 /\ (state.capture#EmptyDrawMap =>
        /\ state.capture.source=Runtime.ability.source
        /\ state.capture.count=state.repeat.total
        /\ Len(state.payouts)<=1+state.capture.count
        /\ state.capture.qualified=
              (IF state.funded THEN {FundedRemote} ELSE {}) \cup
              (IF \E j \in 1..Len(state.installations): state.installations[j].pass=0 THEN {IceOnly} ELSE {}))
 /\ (state.stage \in {"FinishPlay","Done"} => Len(state.payouts)=1+state.capture.count /\ state.repeat.remaining=0)
 /\ (state.stage="Done" => state.play.returned /\ cards.stack= <<>> /\ DOMAIN cards.transits={})
====
