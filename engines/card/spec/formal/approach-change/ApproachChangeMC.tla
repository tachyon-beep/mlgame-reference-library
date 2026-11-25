--------------------------- MODULE ApproachChangeMC ----------------------------
EXTENDS DrawFrameStore, Section10

VARIABLE s
vars == <<s>>
LOCAL RunHarness == INSTANCE IceMovementMC WITH s <- s

Corp == "Corp"
Runner == "Runner"
RD == "R&D"
PopUp == 41
EliCard == 42
Chip == 43
Parasite == 44
Yagi == 45
OtherIce == 46
Cards == PopUp..OtherIce
RunId == RunHarness!RunId
Empty == EmptyDrawMap
Servers == [r \in CentralServers4 |-> [kind |-> "Central"]]
Outer == "RDOuter"
OtherSlot == "HQOuter"
InitialLayout ==
    [orders |-> [r \in DOMAIN Servers |-> CASE r=RD -> <<Outer>> [] r="HQ" -> <<OtherSlot>> [] OTHER -> <<>>],
     slots |-> [p \in {Outer,OtherSlot} |-> [server |-> IF p=Outer THEN RD ELSE "HQ",
                 ice |-> IF p=Outer THEN PopUp ELSE OtherIce,reservation |-> 0,retained |-> FALSE]],
     used |-> {Outer,OtherSlot}]
CardKind(c) ==
    CASE c \in {PopUp,EliCard,OtherIce} -> "Ice" [] c=Yagi -> "Agenda"
      [] c=Chip -> "Hardware" [] OTHER -> "Program"
InitialCard(c) ==
    LET installed == c \in {PopUp,OtherIce,Chip}
        zone == CASE installed -> "Play" [] c=EliCard -> "CorpHand"
                  [] c=Parasite -> "RunnerDiscard" [] OTHER -> "CorpScore"
        iceSlot == CASE c=PopUp -> Outer [] c=OtherIce -> OtherSlot [] OTHER -> "None"
    IN [card |-> c, form |-> "Card", side |-> IF c \in {Chip,Parasite} THEN Runner ELSE Corp,
        kind |-> CardKind(c), virtual |-> FALSE, properties |-> [kind |-> CardKind(c)], zone |-> zone, loc |-> IF iceSlot#"None" THEN "Protecting" ELSE zone,
        area |-> IF iceSlot#"None" THEN "Protecting" ELSE IF c=Chip THEN "RunnerRig" ELSE "None",
        face |-> CASE c=EliCard -> "None" [] c=OtherIce -> "Down" [] OTHER -> "Up",
        installed |-> installed, rezzed |-> c=PopUp, host |-> 0, marks |-> {},
        server |-> CASE c=PopUp -> RD [] c=OtherIce -> "HQ" [] OTHER -> "None",
        serverKind |-> IF iceSlot="None" THEN "None" ELSE "Central", position |-> iceSlot,
        subtypes |-> {}, installX |-> FALSE, installCost |-> IF c=Parasite THEN 2 ELSE 0,
        rezCost |-> CASE c=EliCard -> 3 [] c=OtherIce -> 2 [] OTHER -> 0,
        strength |-> IF c=EliCard THEN 4 ELSE 0, viruses |-> 0,
        agendaCounters |-> IF c=Yagi THEN 1 ELSE 0]

Init ==
    s=[stage |-> "Action",objects |-> [c \in Cards |-> InitialCard(c)], layout |-> InitialLayout, used |-> Cards,
       turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
       action |-> <<>>, run |-> NoRun6, clicks |-> 4, corpCredits |-> 3, runnerCredits |-> 2,
       approach |-> <<>>, approaches |-> <<>>, window |-> <<>>, originWindow |-> 0, incoming |-> 0,
       swap |-> <<>>, swapConditions |-> {}, install |-> <<>>, installHost |-> 0,
       trash |-> <<>>, departures |-> Empty, control |-> <<>>, phaseEnd |-> {}, checkpoint |-> 0,
       rez |-> <<>>, rezEvents |-> {}, jackAnswer |-> "None",
       encounters |-> {}, move |-> <<>>, moveEvents |-> {}, nextIce |-> 0]

AtStep(r,step) == [r EXCEPT !.step=step]
AtPhase(r,phase,step) ==
    [r EXCEPT !.phase=phase, !.step=step, !.phaseId=@+1, !.usedPhaseIds=@ \cup {r.phaseId+1}]
StartAction == RunHarness!StartAction
AfterActionCost == RunHarness!AfterActionCost
BeginRun == RunHarness!BeginRun

OpenApproach ==
    LET r == s.run
        f == OpenApproach6(r)
        a == [f EXCEPT !.begun=TRUE]
        paid == AtStep(r,"6.9.2b")
        event == [tag |-> "ApproachIce",ice |-> ApproachedIce6(a,s.layout),phaseId |-> r.phaseId,runId |-> RunId]
        w == RunHarness!Window(paid,a,102)
    IN /\ BeginApproach6(r,f,a,s.layout,{event})
       /\ RunHarness!OpenPaid(paid,a,w)
       /\ s'=[s EXCEPT !.stage="Paid", !.run=paid, !.approach=a, !.window=w, !.originWindow=w.id,
                        !.approaches=Append(@,event)]

ObjectFor(card) == CHOOSE id \in DOMAIN s.objects : s.objects[id].card=card
Current == ApproachedIce6(s.approach,s.layout)
PaidReady(viewer) ==
    IF s.stage="Paid" THEN s.window.open /\ s.window.stage="Ready" /\ s.window.priority=viewer ELSE FALSE
RezHandles(viewer) ==
    IF PaidReady(viewer) THEN
       {id \in DOMAIN s.objects : RezPermission8(id,s.objects[id],PaidRezContext9(s.window)) /\ s.corpCredits>=s.objects[id].rezCost}
    ELSE {}
ChipTargets ==
    {id \in DOMAIN s.objects : s.objects[id].kind="Ice" /\ s.objects[id].installed /\ s.objects[id].rezzed}
OptionMenu(viewer) ==
    IF ~PaidReady(viewer) THEN {}
    ELSE {"Pass"} \cup
       (IF viewer=Runner /\ s.objects[ObjectFor(Chip)].installed /\ s.runnerCredits>=2 /\ ChipTargets#{}
        THEN {"CloneChip"} ELSE {}) \cup
       (IF viewer=Corp /\ DuringRun6(s.run) /\ s.objects[Yagi].agendaCounters>0 /\ Current#0 /\
           s.objects[ObjectFor(EliCard)].zone="CorpHand" THEN {"Yagi"} ELSE {}) \cup
       (IF RezHandles(viewer)#{} THEN {"RezApproached"} ELSE {})

StartOption(option,source,target,kind,w,after) ==
    LET tx == w.id*10+w.reception
        choice == PriorityOption9(tx,kind,w.priority,source,0,ObjectAbilitySource9(source),target,{})
        legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                  option |-> choice,legal |-> TRUE,active |-> TRUE,transactionId |-> tx,costsPayable |-> TRUE]
    IN /\ option \in OptionMenu(w.priority)
       /\ after=StartPriorityOptionFrame9(w,choice,tx)
       /\ BeginPriorityOption9(<<w>>,<<after>>,choice,s.objects,legal,Empty)
OptionReturned(w,after) ==
    LET payment == [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
                    transactionId |-> w.busyTransaction,allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
                    triggerPayment |-> payment,allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
    IN CompletePriorityOption9(<<w>>,<<after>>,receipt)
RefreshAfter(w,l) == [w EXCEPT !.site.approachedIce=ApproachedIce6(s.approach,l)]

PayYagi ==
    LET w == s.window
        tx == w.id*10+w.reception
        option == PriorityOption9(tx,"RegularPaid",Corp,Yagi,0,ObjectAbilitySource9(Yagi),0,{})
        pending == StartPriorityOptionFrame9(w,option,tx)
    IN /\ StartOption("Yagi",Yagi,0,"RegularPaid",w,pending)
       /\ s'=[s EXCEPT !.objects[Yagi].agendaCounters=@-1, !.window=pending, !.stage="YagiSwap"]

YagiSwap ==
    LET old == Current
        other == ObjectFor(EliCard)
        ids == {old,other}
        fresh == FreshDrawMap(s.used,ids)
        place(id) == CardLocation8(s.objects[IF id=old THEN other ELSE old])
        objects == DrawInsert(DrawInsert(DrawRemove(s.objects,ids),fresh[old],DrawZone(s.objects[old],"CorpHand","None")),
                   fresh[other],[WithCardLocation8(s.objects[other],place(other)) EXCEPT !.installed=TRUE, !.face="Down"])
        legacy == [objects EXCEPT ![fresh[old]].face="Down"]
        checks == [id \in ids |-> [destination |-> place(id),gameRulesHold |-> s.objects[id].kind="Ice",
                    cardAbilitiesHold |-> TRUE]]
        arrivals == [id \in ids |-> [source |-> id,complete |-> TRUE,row |-> legacy[fresh[id]],
                      destination |-> place(id),destinationHidden |-> id=old,runnerCouldSee |-> id=old,
                      faceExceptionAuthorized |-> FALSE]]
        movement == [sources |-> ids,successors |-> fresh, complete |-> TRUE,
                     installProcedurePerformed |-> FALSE,installCostPaid |-> FALSE,likeCardsTrashed |-> FALSE]
        l == [s.layout EXCEPT !.slots[s.run.position].ice=fresh[other]]
        plan == SwapIceRunPlan8(s.run,objects,fresh[other])
        follow == OpenSwapCheckpoint8(301,s.objects,objects,old,other,fresh,10)
        atCondition == [follow EXCEPT !.met=TRUE]
        events == {[tag |-> "Installed",object |-> fresh[other],swapId |-> follow.swapId],
                   [tag |-> "Uninstalled",object |-> old,swapId |-> follow.swapId]}
    IN /\ s.window.busy.source=ObjectAbilitySource9(Yagi) /\ s.objects[Yagi].agendaCounters=0
       /\ old=PopUp /\ other=EliCard /\ s.objects[other].zone="CorpHand"
       /\ SwapOtherCards8(s.objects,legacy,old,other,fresh,s.used,checks,arrivals,movement,{},{},301,{},
                           {MovementEvent8(301,"Swap",ids)})
       /\ ComposeSwapIcePosition8(s.layout,l,s.run.position,fresh[other],"None",TRUE)
       /\ ~plan.needsRedirect /\ ~plan.approachCondition
       /\ MeetSwapInstallConditions8(follow,atCondition,11,TRUE,events)
       /\ s'=[s EXCEPT !.objects=objects, !.layout=l, !.used=@ \cup ImagesDrawMap(fresh), !.run=plan.run,
                        !.window=RefreshAfter(@,l), !.incoming=fresh[other], !.swap=movement,
                        !.swapConditions=events, !.stage="YagiJack"]

EndControl(r) ==
    [run |-> r, encounter |-> 0, phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId},
     accesses |-> Empty,breaches |-> Empty,abortedEncounters |-> {},abortedBreaches |-> {},abortedAccesses |-> {},
     windowCleanupDue |-> FALSE,onlyWindowCleanup |-> FALSE,phaseStepsSkipped |-> FALSE,
     redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE,paidOpen |-> TRUE]
YagiJackMenu(viewer) == IF s.stage="YagiJack" /\ viewer=Runner THEN {"JackOut","Continue"} ELSE {}
YagiJack ==
    \/ /\ "Continue" \in YagiJackMenu(Runner)
       /\ LET w == s.window
              after == CompletePriorityOptionFrame9(w)
          IN /\ OptionReturned(w,after)
             /\ s'=[s EXCEPT !.jackAnswer="Continue", !.stage="Paid", !.window=after]
    \/ /\ "JackOut" \in YagiJackMenu(Runner)
       /\ LET c == EndControl(s.run)
              end == [EndRunOutcome6(c,s.run.phaseId+1) EXCEPT !.run.jackedOut=TRUE]
          IN /\ JackOut6(c,end,s.run.phaseId+1,TRUE,TRUE,TRUE,EndRunEffectEvents6(c))
             /\ s'=[s EXCEPT !.jackAnswer="JackOut", !.stage="RunEnds", !.run=end.run, !.control=end]

PayChip ==
    LET w == s.window
        id == ObjectFor(Chip)
        tx == w.id*10+w.reception
        option == PriorityOption9(tx,"RegularPaid",Runner,id,0,ObjectAbilitySource9(id),0,{})
        pending == StartPriorityOptionFrame9(w,option,tx)
        fresh == FreshDrawMap(s.used,{id})
        objects == DrawObjectBatch(s,{id},fresh,"RunnerDiscard","Up")
    IN /\ StartOption("CloneChip",id,0,"RegularPaid",w,pending)
       /\ CardBatchTransfer8(s.objects,objects,{id},fresh,s.used,"RunnerDiscard","Up",[i \in {id} |-> "RunnerDiscard"])
       /\ s'=[s EXCEPT !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh), !.window=pending,
                        !.stage="ParasiteInstall", !.trash=Append(@,s.objects[id].card)]

ChipCaller == <<"CloneChip",s.window.id,s.window.busyTransaction>>
InstallParasite ==
    \E host \in ChipTargets :
       LET old == ObjectFor(Parasite)
           opening == OpenInstall8(401,old,Runner,"Up",ChipCaller,"None")
           id == NextIncarnation(s.used)
           stageObjects == DrawInsert(DrawRemove(s.objects,{old}),id,InstallStagingRow8(s.objects[old],"Up",TRUE))
           f == [opening EXCEPT !.object=id, !.stage="8.5.16b"]
           dest == [NoInstallDestination8 EXCEPT !.loc= <<"Host",host>>, !.area="Hosted", !.host=host]
           zone == [f EXCEPT !.destination=dest, !.stage="8.5.16c"]
           like == [zone EXCEPT !.stage="8.5.16d"]
           costs == [id |-> 402, procedureId |-> f.id, object |-> id, allPaid |-> TRUE,
                     basePart |-> InstallInherentPart8(stageObjects[id],"Up",stageObjects,dest,0),
                     installCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE]
           paid == [like EXCEPT !.stage="CostBarrier", !.transaction=402, !.checkpointRequired=TRUE]
           proceed == [paid EXCEPT !.stage="8.5.16e"]
           placed == [proceed EXCEPT !.stage="8.5.16f"]
           objects == [stageObjects EXCEPT ![id]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
           installed == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
       IN /\ s.objects[old].zone="RunnerDiscard"
          /\ s.window.busy.source=ObjectAbilitySource9(Chip)
          /\ BeginInstall8(opening,f,s.objects,stageObjects,id,s.used,TRUE,FALSE,TRUE)
          /\ DeclareInstallDestination8(f,zone,stageObjects,dest,FALSE,Servers,{},TRUE,TRUE,{},{})
          /\ FinishInstallLikeTrash8(zone,like,stageObjects,{},{},[i \in DOMAIN stageObjects |-> {stageObjects[i].kind}],
                     [i \in DOMAIN stageObjects |-> stageObjects[i].side],LAMBDA ids : [programIds |-> {id}, demand |-> [p \in {id} |-> 1], limit |-> 4, allocationFits |-> TRUE],TRUE)
          /\ costs.basePart.exists /\ costs.basePart.amount=2 /\ s.runnerCredits>=2
          /\ PayInstallStep8(like,paid,stageObjects,costs,0,TRUE)
          /\ DrainInstallCostBarrier8(paid,proceed,402,403,TRUE)
          /\ InstallAtDestination8(proceed,placed,stageObjects,objects,Servers,Servers,{},{},TRUE)
          /\ FinishInstall8(placed,installed,objects,{InstallBeginEvent8(placed)})
          /\ s'=[s EXCEPT !.objects=objects, !.used=@ \cup {id}, !.runnerCredits=@-2,
                    !.install=installed, !.installHost=host, !.stage="ParasiteCheckpoint"]

HostStrength == s.objects[s.installHost].strength-s.objects[s.install.object].viruses
ParasiteMustTrash ==
    s.stage="ParasiteCheckpoint" /\ s.install.installedOccurred /\ s.objects[s.install.object].host=s.installHost /\
    s.objects[s.installHost].rezzed /\ HostStrength<=0

TrashHost ==
    LET old == s.installHost
        fresh == FreshDrawMap(s.used,{old})
        objects == DrawObjectBatch(s,{old},fresh,"CorpDiscard","Up")
        vacant == [s.layout EXCEPT !.slots[s.run.position].ice=0]
        plan == IceChangeRunPlan6(s.run,"Uninstall",s.run.position,s.run.attacked)
        c == EndControl(s.run)
        target == IceChangeRedirectTarget6(plan,s.run.phaseId+1)
        departure == [ev \in {<<"Movement",410>>} |->
                          [source |-> old,scoreLeft |-> FALSE,uninstalled |-> TRUE,hostRemoved |-> TRUE,
                           children |-> {s.install.object}]]
        scheduled == [c EXCEPT !.redirect=target, !.phaseStepsSkipped=TRUE, !.redirectStage="PaidWindow",
                              !.run.usedPhaseIds=@ \cup {target.phaseId}]
    IN /\ ParasiteMustTrash /\ old=Current /\ old=PopUp
       /\ CardBatchTransfer8(s.objects,objects,{old},fresh,s.used,"CorpDiscard","Up",[i \in {old} |-> "CorpDiscard"])
       /\ RecordHostDeparture103(s.departures,departure,410,s.objects,objects,old,fresh[old],Empty)
       /\ plan.needsRedirect /\ ~plan.approachCondition
       /\ RequestRunRedirect6(c,scheduled,target,TRUE,{})
       /\ s'=[s EXCEPT !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh),
                      !.layout=vacant, !.window=RefreshAfter(@,vacant),
                      !.run=scheduled.run, !.control=scheduled, !.stage="HostedCleanup", !.departures=departure,
                      !.trash=Append(@,PopUp)]

FinishHostedCleanup ==
    LET old == s.install.object
        fresh == FreshDrawMap(s.used,{old})
        labels == {ToString(c) : c \in Cards}
        physical(label) == CHOOSE c \in Cards : ToString(c)=label
        printed == [c \in labels |-> [kind |-> CardKind(physical(c))]]
        owners == [c \in labels |-> IF physical(c) \in {Chip,Parasite} THEN Runner ELSE Corp]
        oracle == [id \in DOMAIN s.objects |-> [s.objects[id] EXCEPT !.card=ToString(@)]]
        discarded == CheckpointTrashMap103(oracle,{old},fresh,printed,owners,{old})
        arrival == DrawZone([discarded[fresh[old]] EXCEPT !.card=Parasite],"RunnerDiscard","Up")
        objects == DrawInsert(DrawRemove(s.objects,{old}),fresh[old],arrival)
        cp == [NewCheckpoint103(701,<<"ParasiteTrash",410>>,700,{TimingRef9("RunPhase",s.run.phaseId)})
                  EXCEPT !.point="10.3.1g", !.owed=SubSeq(CheckpointStages103,7,12),
                         !.done=SetupRange(SubSeq(CheckpointStages103,1,6))]
        iteration == [cp EXCEPT !.snapshotId=702, !.hostPasses=1]
        departures == MergeCheckpointDepartures103(s.departures,CheckpointNewUninstallDepartures103(s.objects,{old}))
        hostDone == [iteration EXCEPT !.point="10.3.1h", !.owed=Tail(@), !.done=@ \cup {"10.3.1g"}, !.snapshotId=703]
        ready == [hostDone EXCEPT !.point="10.3.1i", !.owed=Tail(@), !.done=@ \cup {"10.3.1h"}, !.snapshotId=704]
        moved == [ready EXCEPT !.point="10.3.1j", !.owed=Tail(@), !.done=@ \cup {"10.3.1i"}, !.snapshotId=705]
        l == [s.layout EXCEPT !.slots[s.run.position].retained=TRUE]
    IN /\ old \in DOMAIN s.objects /\ s.objects[old].host=s.installHost /\ s.installHost \notin DOMAIN s.objects
       /\ CheckpointHostedCleanup103(cp,iteration,oracle,discarded,s.departures,departures,Empty,Empty,
                                        fresh,s.used,printed,owners,{old},702)
       /\ CheckpointHostedCleanup103(iteration,hostDone,discarded,discarded,departures,departures,Empty,Empty,
                                        Empty,s.used \cup ImagesDrawMap(fresh),printed,owners,{},703)
       /\ CheckpointRemoteCleanup103(hostDone,ready,Servers,Servers,objects,Empty,704)
       /\ CheckpointPositionCleanup103(ready,moved,s.layout,l,s.run.position,Empty,705)
       /\ s'=[s EXCEPT !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh), !.layout=l,
                         !.stage="ReturnChip", !.trash=Append(@,Parasite)]

ReturnChip ==
    LET f == s.install
        verified == [f EXCEPT !.verificationDone=TRUE]
        done == [verified EXCEPT !.returned=TRUE]
        w == s.window
        after == CompletePriorityOptionFrame9(w)
    IN /\ VerifyInstalledCard8(f,verified,FALSE,FALSE,Empty)
       /\ ReturnInstallToCaller8(verified,done,TRUE,ChipCaller)
       /\ OptionReturned(w,after)
       /\ s'=[s EXCEPT !.stage="Paid", !.window=after, !.install=done]

PayIncomingRez ==
    \E card \in RezHandles(Corp) :
       LET w == s.window
           tx == w.id*10+w.reception
           choice == PriorityOption9(tx,"Rez",Corp,card,0,ObjectAbilitySource9(card),card,{})
           pending == StartPriorityOptionFrame9(w,choice,tx)
           f == OpenRez8(501,card,<<"Paid",w.id>>)
           ready == [f EXCEPT !.stage="CostCheckpoint", !.transaction=tx]
       IN /\ StartOption("RezApproached",card,card,"Rez",w,pending)
          /\ card=s.incoming /\ s.corpCredits>=s.objects[card].rezCost
          /\ PayRez8(f,ready,s.objects,PaidRezContext9(w),TRUE,tx)
          /\ s'=[s EXCEPT !.stage="Rez", !.window=pending, !.rez=ready, !.corpCredits=@-s.objects[card].rezCost]

FlipIncoming ==
    LET f == s.rez
        w == s.window
        ready == [f EXCEPT !.stage="TurnFaceUp"]
        done == [ready EXCEPT !.stage="Complete", !.complete=TRUE, !.result="Rezzed"]
        returned == [done EXCEPT !.returned=TRUE]
        objects == [s.objects EXCEPT ![f.object].face="Up", ![f.object].rezzed=TRUE]
        result == {[tag |-> "Rez",object |-> f.object,rezId |-> f.id]}
        window == CompletePriorityOptionFrame9(w)
    IN /\ DrainRezCostCheckpoint8(f,ready,w.busyTransaction,TRUE)
       /\ FinishRez8(ready,done,s.objects,objects,f.object=Current,result)
       /\ ReturnRez8(done,returned,TRUE,<<"Paid",w.id>>)
       /\ OptionReturned(w,window)
       /\ s'=[s EXCEPT !.stage="Paid", !.rez=returned, !.objects=objects, !.window=window, !.rezEvents=result]

HasRedirect == IF s.control= <<>> THEN FALSE ELSE s.control.redirect#NoRunRedirect6
ClosePaid ==
    IF HasRedirect THEN
       LET c == s.control
           finished == [c EXCEPT !.paidOpen=FALSE, !.redirectStage="Checkpoint", !.redirectCheckpointDue=TRUE,
                          !.phaseEndedIds=@ \cup {s.run.phaseId}]
           events == RunPhaseEndEventsOnce6(c)
       IN /\ FinishRedirectPaidWindow6(c,finished,~s.window.open,events)
          /\ s'=[s EXCEPT !.stage="PhaseEndCheckpoint", !.control=finished, !.phaseEnd=events]
    ELSE
       LET before == AtStep(s.run,"6.9.2c")
           current == Current
           currentRezzed == {id \in DOMAIN s.objects : s.objects[id].rezzed}
           phase == IF current \in currentRezzed THEN "Encounter" ELSE "Movement"
           after == AtPhase(before,phase,IF phase="Encounter" THEN "6.9.3a" ELSE "6.9.4a")
       IN /\ CompleteApproachRunView6(before,after,s.approach,s.layout,currentRezzed,after.phaseId,TRUE)
          /\ s'=[s EXCEPT !.stage=IF phase="Encounter" THEN "StartEncounter" ELSE "Movement", !.run=after]

PayOptions ==
    LET w == s.window
    IN CASE ~w.open -> ClosePaid
          [] w.stage="NeedCheckpoint" ->
                /\ RunHarness!ReceivePaid(w)
                /\ s'=[s EXCEPT !.window=RunHarness!Reception(w)]
          [] w.stage="Ready" ->
                \/ /\ "Pass" \in OptionMenu(w.priority)
                   /\ PassPriority9(<<w>>,<<PassPriorityFrame9(w)>>,w.priority,Empty)
                   /\ s'=[s EXCEPT !.window=PassPriorityFrame9(w)]
                \/ PayChip
                \/ PayYagi
                \/ PayIncomingRez
          [] OTHER -> FALSE

PhaseEndCheckpoint ==
    LET c == s.control
        checked == [c EXCEPT !.redirectStage="Ready", !.redirectCheckpointDue=FALSE]
        target == c.redirect
        applied == [checked EXCEPT !.run.phase=target.phase, !.run.step=target.step, !.run.phaseId=target.phaseId,
                         !.redirect=NoRunRedirect6, !.redirectStage="None", !.phaseStepsSkipped=FALSE]
    IN /\ ~s.window.open /\ s.phaseEnd={RunPhaseEndEvent6(s.run)}
       /\ FinishRedirectCheckpoint6(c,checked,TRUE)
       /\ CommitRunRedirect6(checked,applied)
       /\ s'=[s EXCEPT !.run=applied.run, !.control=applied, !.stage="Movement", !.checkpoint=601]

BeginEncounter ==
    LET r == s.run
        ice == s.layout.slots[r.position].ice
        order == IF s.objects[ice].card=PopUp THEN <<71>> ELSE <<72,73>>
        frame == OpenEncounter6(r.phaseId,ice,RunId,FALSE,<<"Run",RunId>>,order)
        opened == [frame EXCEPT !.stage="BeginReactions"]
        resolved == [opened EXCEPT !.stage="Paid", !.paidReached=TRUE]
        events == {[tag |-> "EncounterIce",encounterId |-> frame.id,ice |-> ice,runId |-> RunId]}
    IN /\ BeginEncounter6(frame,opened,s.objects[ice].rezzed,events)
       /\ BeginEncounterPaid6(opened,resolved,TRUE,{})
       /\ s'=[s EXCEPT !.stage="EncounterReady", !.nextIce=ice, !.encounters=events,
                        !.run.step="6.9.3b", !.corpCredits=IF s.objects[ice].card=PopUp THEN @+1 ELSE @]

BeginMovement ==
    LET r == s.run
        ice == MovementIce6(r,s.layout)
        f == OpenMovement6(r,"Approach",ice,0,TRUE)
        begun == [f EXCEPT !.begun=TRUE, !.passedIce=ice, !.passedAll=ice#0]
        events == MovementPassEvents6(r,s.layout)
    IN /\ BeginMovement6(r,f,begun,s.layout,events)
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.4b"),s.approach,602)
       /\ s'=[s EXCEPT !.stage="MovementDecision", !.run.step="6.9.4c", !.move=begun,
                         !.moveEvents=events, !.nextIce=ice]

MovementMenu(viewer) == IF s.stage="MovementDecision" /\ viewer=Runner THEN {"Continue","JackOut"} ELSE {}
AfterLeaving ==
    IF s.layout.slots[Outer].retained THEN
       [s.layout EXCEPT !.slots=DrawRemove(@,{Outer}), !.orders[RD]= <<>>]
    ELSE s.layout
ContinueMovement ==
    LET ready == s.run
        r == AtStep(ready,"6.9.4d")
        m == s.move
        choice == [m EXCEPT !.declined=TRUE]
        moved == [r EXCEPT !.position="None"]
        after == [choice EXCEPT !.advanced=TRUE]
        l == AfterLeaving
    IN /\ "Continue" \in MovementMenu(Runner)
       /\ DeclineMovementJackOut6(ready,m,choice,TRUE)
       /\ AdvanceMovement6(r,moved,choice,after,s.layout,l)
       /\ s'=[s EXCEPT !.stage="InnerPaidReady", !.layout=l, !.run=[moved EXCEPT !.step="6.9.4e"], !.move=after]
JackOutMovement ==
    LET c == EndControl(s.run)
        after == [EndRunOutcome6(c,s.run.phaseId+1) EXCEPT !.run.jackedOut=TRUE]
        l == AfterLeaving
    IN /\ "JackOut" \in MovementMenu(Runner)
       /\ MovementJackOut6(c,after,s.move,s.layout,l,s.run.phaseId+1,TRUE,TRUE,TRUE,EndRunEffectEvents6(c))
       /\ s'=[s EXCEPT !.stage="RunEnds", !.layout=l, !.run=after.run]

Move ==
    CASE s.stage="Action" -> StartAction
      [] s.stage="ActionCost" -> AfterActionCost
      [] s.stage="Initiation" -> BeginRun
      [] s.stage="Approach" -> OpenApproach
      [] s.stage="Paid" -> PayOptions
      [] s.stage="YagiSwap" -> YagiSwap
      [] s.stage="YagiJack" -> YagiJack
      [] s.stage="Rez" -> FlipIncoming
      [] s.stage="ParasiteInstall" -> InstallParasite
      [] s.stage="ParasiteCheckpoint" ->
              IF ParasiteMustTrash THEN TrashHost ELSE s'=[s EXCEPT !.stage="ReturnChip"]
      [] s.stage="HostedCleanup" -> FinishHostedCleanup
      [] s.stage="ReturnChip" -> ReturnChip
      [] s.stage="PhaseEndCheckpoint" -> PhaseEndCheckpoint
      [] s.stage="StartEncounter" -> BeginEncounter
      [] s.stage="Movement" -> BeginMovement
      [] s.stage="MovementDecision" -> ContinueMovement \/ JackOutMovement
      [] OTHER -> FALSE
Stops == {"EncounterReady","InnerPaidReady","RunEnds"}
Next == Move \/ (s.stage \in Stops /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Inventory ==
    /\ {s.objects[id].card : id \in DOMAIN s.objects}=Cards
    /\ Cardinality(DOMAIN s.objects)=Cardinality(Cards)
    /\ DOMAIN s.objects \subseteq s.used
    /\ PositionLayoutValid6(s.layout,ProtectingIceForPositions6(s.objects))
    /\ RunnerPositionValid6(s.run,s.layout)
    /\ \A p \in {id \in DOMAIN s.layout.slots : s.layout.slots[id].ice#0} :
          s.objects[s.layout.slots[p].ice].position=p
    /\ Len(s.approaches)<=1
    /\ \A i \in 1..Len(s.approaches) : s.approaches[i].ice=PopUp
    /\ s.objects[Yagi].agendaCounters \in 0..1
    /\ s.runnerCredits=(IF s.install= <<>> THEN 2 ELSE 0)

RunnerObservation ==
    [approached |-> IF s.stage \in {"Paid","YagiJack","Rez"} THEN
                      IF Current=0 THEN "Vacant" ELSE IF ~s.objects[Current].rezzed THEN "Facedown"
                      ELSE IF s.objects[Current].card=PopUp THEN "Pop-up Window" ELSE "Eli 1.0"
                    ELSE "None",
     departed |-> IF s.incoming#0 THEN "Pop-up Window" ELSE "None",
     choices |-> OptionMenu(Runner) \cup YagiJackMenu(Runner) \cup MovementMenu(Runner)]

Menus ==
    /\ (s.stage \in {"Paid","YagiJack","Rez"} /\ s.incoming#0 /\ s.rezEvents={} =>
           RunnerObservation.approached="Facedown")
    /\ RezHandles(Runner)={} /\ OtherIce \notin RezHandles(Corp)
    /\ (s.stage="Paid" /\ PaidReady(Corp) =>
           /\ s.window.id=s.originWindow /\ s.window.site.approachedIce=Current
           /\ RezHandles(Corp)=
               (IF s.incoming#0 /\ ~s.objects[s.incoming].rezzed THEN {s.incoming} ELSE {}))
    /\ (s.rez# <<>> => s.rez.object=s.incoming /\ s.rez.caller= <<"Paid",s.originWindow>> /\ s.corpCredits=0)
    /\ (s.rezEvents#{} =>
           /\ s.rez.returned /\ s.objects[s.incoming].rezzed
           /\ s.rezEvents={[tag |-> "Rez",object |-> s.incoming,rezId |-> s.rez.id]})
    /\ (s.stage="YagiJack" => YagiJackMenu(Corp)={})

SwapAndRemoval ==
    /\ (s.stage="PhaseEndCheckpoint" => ~s.window.open /\ HasRedirect /\ Cardinality(s.phaseEnd)=1)
    /\ (s.stage \in {"Movement","MovementDecision"} /\ PopUp \in SetupRange(s.trash) =>
           /\ s.checkpoint#0 /\ ~HasRedirect /\ s.layout.slots[Outer].retained
           /\ s.layout.slots[Outer].ice=0 /\ ~s.window.open)
    /\ (s.incoming#0 =>
          /\ s.objects[s.incoming].card=EliCard /\ s.objects[s.incoming].installed
          /\ ~s.swap.installProcedurePerformed /\ ~s.swap.installCostPaid /\ ~s.swap.likeCardsTrashed
          /\ {PopUp,EliCard} \cap DOMAIN s.objects={}
          /\ s.objects[ObjectFor(PopUp)].zone="CorpHand" /\ s.objects[ObjectFor(PopUp)].face="None"
          /\ s.objects[Yagi].agendaCounters=0 /\ s.layout.slots[Outer].ice=s.incoming
          /\ s.checkpoint=0 /\ s.phaseEnd={}
          /\ s.swapConditions={[tag |-> "Installed",object |-> s.incoming,swapId |-> 301],
                                  [tag |-> "Uninstalled",object |-> PopUp,swapId |-> 301]}
          /\ (s.stage \in {"Paid","YagiJack","Rez","ParasiteInstall","ParasiteCheckpoint","ReturnChip"} =>
                 s.run.phase="Approach" /\ s.run.step="6.9.2b" /\ s.run.phaseId=s.approaches[1].phaseId
                 /\ s.run.position=Outer /\ s.window.id=s.originWindow))
    /\ (PopUp \in SetupRange(s.trash) =>
          /\ s.incoming=0 /\ s.swapConditions={} /\ s.objects[ObjectFor(PopUp)].zone="CorpDiscard"
          /\ s.objects[ObjectFor(PopUp)].face="Up"
          /\ (s.run.phase="Approach" => HasRedirect /\ s.run.step="6.9.2b" /\ s.run.position=Outer)
          /\ (s.checkpoint#0 => s.run.phase \in {"Movement","RunEnds"} /\ Cardinality(s.phaseEnd)=1)
          /\ s.rez= <<>> /\ s.moveEvents={} /\ s.encounters={}
          /\ (s.stage \in Stops => /\ Outer \notin DOMAIN s.layout.slots /\ ~HasRedirect
                                     /\ s.objects[ObjectFor(Parasite)].zone="RunnerDiscard"
                                     /\ s.objects[ObjectFor(Parasite)].host=0
                                     /\ s.install.returned /\ s.trash= <<Chip,PopUp,Parasite>>))
    /\ (s.stage="EncounterReady" =>
          /\ s.nextIce \in DOMAIN s.objects /\ s.objects[s.nextIce].rezzed
          /\ s.nextIce=(IF s.incoming=0 THEN PopUp ELSE s.incoming) /\ Cardinality(s.encounters)=1)
    /\ (s.stage="InnerPaidReady" /\ s.incoming#0 => ~s.objects[s.incoming].rezzed /\ s.move.passedIce=s.incoming)
    /\ (s.jackAnswer="JackOut" => s.run.jackedOut /\ s.run.phase="RunEnds" /\ s.encounters={} /\ s.moveEvents={})

NoReplacementRezWitness == ~(s.stage="EncounterReady" /\ s.incoming#0 /\ s.nextIce=s.incoming /\ s.rez.returned)
NoUnrezzedPassWitness == ~(s.stage="InnerPaidReady" /\ s.incoming#0 /\ s.move.passedIce=s.incoming)
NoRedirectWitness == ~(s.stage="InnerPaidReady" /\ s.checkpoint#0 /\ s.trash= <<Chip,PopUp,Parasite>>)
NoYagiJackWitness == s.jackAnswer#"JackOut"
NoOrdinaryEncounterWitness == ~(s.stage="EncounterReady" /\ s.nextIce=PopUp /\ s.corpCredits=4)
NoNonlethalParasiteWitness ==
    ~(s.stage="EncounterReady" /\ s.incoming#0 /\ s.installHost=s.incoming /\ s.install.returned /\ s.checkpoint=0)
StopsEventually == <> (s.stage \in Stops)
==============================================================================
