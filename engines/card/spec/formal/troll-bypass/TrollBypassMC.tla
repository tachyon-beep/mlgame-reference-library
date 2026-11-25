---------------------------- MODULE TrollBypassMC ----------------------------
EXTENDS Section10
VARIABLE t
RunnerSeat == "Runner"
CorpSeat == "Corp"
Troll == 1
OtherTroll == 2
Femme == 3
Lustig == 4
Cyberdelia == 5
Sunny == 6
LustigHeap == 7
FemmeInstance == 101
TrollInstance == 102
EncounterId == 22
MovementId == 23
EmptyT == [i \in {} |-> i]
Printed ==
    [i \in 1..6 |-> CASE i \in {Troll,OtherTroll} -> "troll" [] i=Femme -> "femme_fatale"
             [] i=Lustig -> "lustig" [] i=Cyberdelia -> "cyberdelia" [] OTHER -> "sunny_lebeau_security_specialist"]
CardSHA(print) ==
    CASE print="troll" -> "16224c7ada515c54e9b7006241efc25c3a4ef017f6bb94dafef7cea4ce32ae29"
      [] print="femme_fatale" -> "4c1e1e1679901033087c06afe079bffb572ba4be18012d0a6ad97d30fa5c8576"
      [] print="lustig" -> "9cfba9330ebcc3a0595fb548a72def4543a16c59f80a1f0d05a67355e6f47cc6"
      [] print="cyberdelia" -> "e72150ef3f403dfe84da259dc5c8767c8a8bbbcaeb0016a22ab98673227a3313"
      [] print="sunny_lebeau_security_specialist" -> "06d0a5a2af1f4cefd5036c6951886f0bdcf070102c99de08f4c00d9236a2fa7e"
InitialCards ==
    [i \in 1..6 |-> [card |-> i, print |-> Printed[i], sourceSHA |-> CardSHA(Printed[i]), zone |-> "Play", installed |-> i#Sunny,
        face |-> "Up", rezzed |-> i \in {Troll,OtherTroll}, side |-> IF i \in {Troll,OtherTroll} THEN CorpSeat ELSE RunnerSeat,
        subtypes |-> IF i \in {Troll,OtherTroll} THEN {"Sentry"} ELSE {},
        subs |-> <<>>, trace |-> IF i \in {Troll,OtherTroll} THEN 2 ELSE 0,
        link |-> IF i=Sunny THEN 2 ELSE 0]]
ServersT == [server \in CentralServers4 |-> [kind |-> "Central"]]
LayoutT ==
    [orders |-> [s \in CentralServers4 |-> CASE s="HQ" -> <<"HQOuter">> [] s="R&D" -> <<"DeckOuter">> [] OTHER -> <<>>],
     slots |-> [p \in {"HQOuter","DeckOuter"} |->
       [server |-> IF p="HQOuter" THEN "HQ" ELSE "R&D", ice |-> IF p="HQOuter" THEN Troll ELSE OtherTroll,
        reservation |-> 0, retained |-> FALSE]],
     used |-> {"HQOuter","DeckOuter"}]
TurnT == [id |-> 2,owner |-> RunnerSeat,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
          begunCounts |-> [p \in SetupPlayers |-> 1]]
CallerT == <<"BasicRun",TurnT.id,1>>
FreshT == OpenRun6(10,20,CallerT)
TrollInit ==
    \E chosen \in {Troll,OtherTroll} :
      t=[stage |-> "Action",run |-> FreshT, approach |-> <<>>, encounter |-> <<>>, window |-> <<>>, begin |-> <<>>,
         objects |-> InitialCards, bound |-> [source |-> Femme, target |-> chosen],
         clicks |-> 4, credits |-> [p \in SetupPlayers |-> 5], branch |-> "None",
         events |-> <<>>, payment |-> <<>>, traceBids |-> <<>>, trace |-> <<>>,
         paidVisit |-> FALSE, subVisit |-> FALSE, fullSeenThisTurn |-> FALSE,
         redirect |-> <<>>, movement |-> <<>>, checkpoints |-> <<>>, bypassSource |-> 0]
StepT(r,step) == [r EXCEPT !.step=step]
PhaseT(r,phase,step,id) ==
    [r EXCEPT !.phase=phase, !.step=step, !.phaseId=id, !.usedPhaseIds=@ \cup {id}]
ActiveT(id,print) ==
    IF id \notin DOMAIN t.objects THEN FALSE
    ELSE t.objects[id].print=print /\ t.objects[id].sourceSHA=CardSHA(print) /\ t.objects[id].installed /\ t.objects[id].zone="Play"
FemmeBinding(ice) ==
    /\ ActiveT(Femme,"femme_fatale") /\ t.bound.source=Femme /\ t.bound.target=ice
FemmeBound ==
    /\ FemmeBinding(t.encounter.ice)
    /\ t.encounter.ice \in DOMAIN t.objects
    /\ t.encounter.runId=t.run.id /\ t.encounter.id=t.run.phaseId
EventT(tag,source) == [tag |-> tag, encounterId |-> t.encounter.id, ice |-> t.encounter.ice, runId |-> t.run.id, source |-> source]
AppendEvents(seq,events) ==
    IF events={} THEN seq ELSE Append(seq,CHOOSE e \in events : TRUE)
TakeRun ==
    /\ t.stage="Action"
    /\ LET action == NewAction5(1,RunnerSeat,BasicActionKey5(RunnerSeat,"Run"))
           start == OpenInitiation6(t.run)
           announcedRun == [FreshT EXCEPT !.attacked="HQ"]
           announced == [start EXCEPT !.run=announcedRun, !.announced=TRUE, !.costsPaid=TRUE]
           badPubBefore == [announced EXCEPT !.run=StepT(announcedRun,"6.9.1b")]
           badPub == [badPubBefore EXCEPT !.badPubAdded=TRUE]
           begin == [badPub EXCEPT !.run=StepT(badPub.run,"6.9.1c")]
           begun == [begin EXCEPT !.run.formalBegun=TRUE]
           place == StepT(begun.run,"6.9.1d")
           placed == [place EXCEPT !.position=OutermostOccupiedPosition6(LayoutT,"HQ")]
           finish == StepT(placed,"6.9.1f")
           approach == PhaseT(finish,"Approach","6.9.2a",21)
           cost == BasicAction5(RunnerSeat,"Run").clicks
       IN /\ t.clicks>=cost
          /\ ActionStart5(TurnT,RunnerSeat,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,action.id,action.key,action)
          /\ AnnounceRunServer6(start,announced,"HQ",ServersT,TRUE,TRUE,{[tag |-> "RunServerAnnounced",runId |-> t.run.id,server |-> "HQ"]})
          /\ AddInitiationBadPublicity6(badPubBefore,badPub,0,0,0)
          /\ FormalRunBegin6(begin,begun,{RunBeginEvent6(begin.run)})
          /\ SetInitialRunnerPosition6(place,placed,LayoutT,"6.9.1d")
          /\ CompleteInitiationRunView6(finish,approach,LayoutT,21,TRUE)
          /\ t'=[t EXCEPT !.stage="Approach", !.run=approach, !.clicks=@-cost]
EncounterT ==
    /\ t.stage="Approach"
    /\ LET a == OpenApproach6(t.run)
           approached == [a EXCEPT !.begun=TRUE]
           ice == ApproachedIce6(a,LayoutT)
           prior == StepT(t.run,"6.9.2c")
           next == PhaseT(prior,"Encounter","6.9.3a",EncounterId)
           e == OpenEncounter6(next.phaseId,ice,next.id,FALSE,CallerT,t.objects[ice].subs)
           opened == [e EXCEPT !.stage="BeginReactions"]
           event == [tag |-> "EncounterIce",encounterId |-> e.id,ice |-> ice,runId |-> e.runId]
           pending == (IF ActiveT(ice,"troll") THEN {TrollInstance} ELSE {})
                     \cup (IF FemmeBinding(ice) THEN {FemmeInstance} ELSE {})
       IN /\ BeginApproach6(t.run,a,approached,LayoutT,
                   {[tag |-> "ApproachIce",ice |-> ice,phaseId |-> a.id,runId |-> a.runId]})
          /\ CompleteApproachRunView6(prior,next,approached,LayoutT,{i \in DOMAIN t.objects : t.objects[i].rezzed},EncounterId,TRUE)
          /\ BeginEncounter6(e,opened,t.objects[ice].rezzed,{event})
          /\ t'=[t EXCEPT !.stage="Beginning", !.run=next, !.approach=approached, !.encounter=opened,
                   !.events=Append(@,event),
                   !.begin=[kind |-> "Reaction", open |-> TRUE, beginPhaseId |-> e.id,
                            priority |-> RunnerSeat, pending |-> pending, lostPending |-> {}]]
FemmeMenu ==
    IF t.stage="Beginning" /\ t.begin.open /\ t.begin.priority=RunnerSeat /\ FemmeBound
       /\ FemmeInstance \in t.begin.pending /\ t.credits[RunnerSeat]>=Len(t.encounter.order)
    THEN {"Femme"} ELSE {}
FemmeChoice ==
    /\ "Femme" \in FemmeMenu
    /\ LET cost == Len(t.encounter.order)
       IN t'=[t EXCEPT !.stage="FemmeCostCheckpoint", !.branch="Early", !.begin.pending=@ \ {FemmeInstance},
               !.credits[RunnerSeat]=@-cost,
               !.payment=[source |-> Femme, target |-> t.encounter.ice, credits |-> cost, trashed |-> 0, drained |-> FALSE]]
DeclineFemme ==
    /\ t.stage="Beginning" /\ t.begin.open /\ t.begin.priority=RunnerSeat
    /\ t'=[t EXCEPT !.stage="TraceCorp", !.begin.priority=CorpSeat,
             !.begin.lostPending=@ \cup (t.begin.pending \cap {FemmeInstance}), !.begin.pending=@ \ {FemmeInstance}]
TraceBid(player,stage,next) ==
    /\ t.stage=stage /\ t.begin.priority=CorpSeat /\ t.begin.pending={TrollInstance}
    /\ ActiveT(t.encounter.ice,"troll")
    /\ t'=[t EXCEPT !.stage=next, !.traceBids=Append(@,[player |-> player,boost |-> 0]),
             !.events=IF player=CorpSeat THEN Append(@,EventT("TraceBegin",t.encounter.ice)) ELSE @]
TraceResolve ==
    /\ t.stage="TraceResult" /\ Len(t.traceBids)=2 /\ t.begin.pending={TrollInstance}
    /\ t.traceBids[1].player=CorpSeat /\ t.traceBids[2].player=RunnerSeat
    /\ t.objects[Sunny].sourceSHA=CardSHA("sunny_lebeau_security_specialist")
    /\ LET trace == t.objects[t.encounter.ice].trace + t.traceBids[1].boost
           link == t.objects[Sunny].link + t.traceBids[2].boost
       IN /\ trace<=link
          /\ t'=[t EXCEPT !.stage="EnteringPaid", !.begin.pending={}, !.begin.open=FALSE, !.begin.priority="None",
                !.trace=[instance |-> TrollInstance, strength |-> trace, link |-> link, successful |-> trace>link],
                !.events=Append(@,EventT("TraceUnsuccessful",t.encounter.ice))]
OpeningT(w) ==
    [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> w.kind,site |-> w.site,members |-> {},
     instances |-> EmptyT,group |-> 0,beginning |-> NoTimingRef9,instruction |-> EmptyT,effectRevision |-> 0]
EnterPaid ==
    /\ t.stage="EnteringPaid" /\ ~t.begin.open /\ t.begin.pending={}
    /\ LET run == StepT(t.run,"6.9.3b")
           e == WithFullyBreak6([t.encounter EXCEPT !.stage="Paid", !.paidReached=TRUE])
           events == NewFullyBreakEvents6(t.encounter,e)
           site == RunPrioritySite9(TurnT,run,t.approach,LayoutT,[run |-> run,returned |-> FALSE])
           w == NewPriorityWindow9(31,"Paid",site,EmptyT,0,NoTimingRef9,EmptyT,0)
       IN /\ BeginEncounterPaid6(t.encounter,e,~t.begin.open,events)
          /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,w.kind,w.site,EmptyT,OpeningT(w),{})
          /\ t'=[t EXCEPT !.stage="FullBreakReaction", !.run=run, !.encounter=e, !.window = <<w>>,
                    !.paidVisit=TRUE, !.events=AppendEvents(@,events), !.checkpoints=Append(@,"Beginning")]
CyberdeliaGain ==
    /\ t.stage="FullBreakReaction" /\ ~t.fullSeenThisTurn /\ ActiveT(Cyberdelia,"cyberdelia")
    /\ \E i \in 1..Len(t.events) : IF t.events[i].tag="FullyBreak"
       THEN t.events[i].encounterId=t.encounter.id ELSE FALSE
    /\ t'=[t EXCEPT !.stage="Paid", !.fullSeenThisTurn=TRUE, !.credits[RunnerSeat]=@+1,
             !.events=Append(@,EventT("CyberdeliaCredit",Cyberdelia))]
ReceivePaid ==
    /\ t.stage \in {"Paid","DrainPaid"} /\ LET w == WindowTop9(t.window)
           id == 10*w.id+w.reception
           next == [w EXCEPT !.stage="Ready", !.checkpoint=id]
           cp == [tag |-> "NormalPriorityCheckpoint",id |-> id,windowId |-> w.id,reception |-> w.reception,
                   player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE]
       IN /\ CheckpointPriority9(t.window,<<next>>,cp)
          /\ t'=[t EXCEPT !.window = <<next>>, !.checkpoints=Append(@,id)]
LustigOption == PriorityOption9(104,"RegularPaid",RunnerSeat,104,0,ObjectAbilitySource9(Lustig),t.encounter.ice,{})
LustigMenu ==
    IF t.stage="Paid" /\ RunnerSeat \in ActionablePriority9(t.window) /\ ActiveT(Lustig,"lustig")
       /\ t.run.step="6.9.3b" /\ t.encounter.stage="Paid" /\ "Sentry" \in t.objects[t.encounter.ice].subtypes
    THEN {LustigOption} ELSE {}
PayLustig ==
    /\ t.stage="Paid"
    /\ LustigOption \in LustigMenu
    /\ LET w == WindowTop9(t.window)
           option == LustigOption
           legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                       option |-> option,legal |-> TRUE,active |-> TRUE,transactionId |-> 32,costsPayable |-> TRUE]
           busy == StartPriorityOptionFrame9(w,option,32)
           heap == [t.objects[Lustig] EXCEPT !.zone="RunnerDiscard", !.installed=FALSE]
           after == [id \in (DOMAIN t.objects \ {Lustig}) \cup {LustigHeap} |->
                         IF id=LustigHeap THEN heap ELSE t.objects[id]]
       IN /\ BeginPriorityOption9(t.window,<<busy>>,option,t.objects,legal,EmptyT)
          /\ t'=[t EXCEPT !.stage="LustigCostCheckpoint", !.branch="Late", !.window = <<busy>>, !.objects=after,
                    !.payment=[source |-> Lustig, target |-> t.encounter.ice, credits |-> 0, trashed |-> Lustig, drained |-> FALSE]]
CostCheckpoint ==
    /\ t.stage \in {"FemmeCostCheckpoint","LustigCostCheckpoint"} /\ ~t.payment.drained
    /\ t'=[t EXCEPT !.stage=IF t.stage="FemmeCostCheckpoint" THEN "EarlyEffect" ELSE "LateEffect",
               !.payment.drained=TRUE, !.checkpoints=Append(@,IF t.stage="FemmeCostCheckpoint" THEN "FemmeCost" ELSE "LustigCost")]
ControlT(paid) ==
    [run |-> t.run,phaseEndedIds |-> t.run.usedPhaseIds \ {t.run.phaseId},
     redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE,
     phaseStepsSkipped |-> FALSE,paidOpen |-> paid]
LustigReceipt(w) ==
    [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
     transactionId |-> w.busyTransaction,allTriggerCostsPaid |-> t.payment.trashed=Lustig,
     costCheckpointAndReactionsDrained |-> t.payment.drained]
LustigReturn(w) ==
    [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
     transactionId |-> w.busyTransaction,triggerPayment |-> LustigReceipt(w),
     allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
ResolveBypass ==
    /\ t.stage \in {"EarlyEffect","LateEffect"} /\ t.payment.drained /\ t.payment.target=t.encounter.ice
    /\ LET late == t.stage="LateEffect"
           auth == IF late THEN /\ t.payment.source=Lustig /\ t.payment.trashed=Lustig
                                    /\ Lustig \notin DOMAIN t.objects /\ t.objects[LustigHeap].card=Lustig
                                    /\ WindowTop9(t.window).busy=LustigOption
                                    /\ PriorityPaymentMatches9(WindowTop9(t.window),LustigReceipt(WindowTop9(t.window)))
                   ELSE FemmeBound /\ t.payment.source=Femme
           e == [t.encounter EXCEPT !.stage="Complete", !.bypassed=TRUE, !.aborted=TRUE]
           control == ControlT(late)
           target == [phase |-> "Movement",phaseId |-> MovementId,step |-> "6.9.4a",
                       position |-> t.run.position,attacked |-> t.run.attacked]
           redirect == [control EXCEPT !.redirect=target, !.phaseStepsSkipped=TRUE, !.run.usedPhaseIds=@ \cup {MovementId},
                          !.phaseEndedIds=IF late THEN @ ELSE @ \cup {t.run.phaseId},
                          !.redirectStage=IF late THEN "PaidWindow" ELSE "Checkpoint",
                          !.redirectCheckpointDue=~late]
           endEvents == IF late THEN {} ELSE {RunPhaseEndEvent6(t.run)}
           reaction == [t.begin EXCEPT !.open=FALSE, !.pending={}, !.priority="None", !.lostPending=@ \cup t.begin.pending]
           event == [tag |-> "Bypass",encounterId |-> e.id,ice |-> e.ice,runId |-> e.runId]
           events == AppendEvents(Append(t.events,event),endEvents)
           window == IF late THEN <<CompletePriorityOptionFrame9(WindowTop9(t.window))>> ELSE t.window
       IN /\ (late => CompletePriorityOption9(t.window,window,LustigReturn(WindowTop9(t.window))))
          /\ BypassEncounter6(t.encounter,e,auth,{event})
          /\ BypassRunRedirect6(control,redirect,e,MovementId,endEvents)
          /\ (late \/ CloseEndedBeginReaction6(t.begin,reaction,redirect.phaseEndedIds))
          /\ t'=[t EXCEPT !.stage=IF late THEN "DrainPaid" ELSE "RedirectCheckpoint", !.encounter=e,
                   !.redirect=redirect, !.begin=IF late THEN @ ELSE reaction,
                   !.window=window,
                   !.events=events, !.bypassSource=t.payment.source]
PassPaid ==
    /\ t.stage \in {"Paid","DrainPaid"}
    /\ LET w == WindowTop9(t.window)
           passed == PassPriorityFrame9(w)
       IN /\ PassPriority9(t.window,<<passed>>,w.priority,EmptyT)
          /\ t'=[t EXCEPT !.window = <<passed>>,
                 !.stage=IF passed.open THEN @ ELSE IF t.stage="Paid" THEN "NormalSubs" ELSE "FinishPaidDrain"]
FinishPaidDrain ==
    /\ t.stage="FinishPaidDrain" /\ ~WindowTop9(t.window).open
    /\ LET control == t.redirect
           after == [control EXCEPT !.paidOpen=FALSE, !.redirectStage="Checkpoint", !.redirectCheckpointDue=TRUE,
                       !.phaseEndedIds=@ \cup {t.run.phaseId}]
           events == {RunPhaseEndEvent6(t.run)}
       IN /\ FinishRedirectPaidWindow6(control,after,TRUE,events)
          /\ t'=[t EXCEPT !.stage="RedirectCheckpoint", !.redirect=after, !.events=AppendEvents(@,events)]
RedirectCheckpoint ==
    /\ t.stage="RedirectCheckpoint" /\ ~t.begin.open
    /\ LET before == t.redirect
           ready == [before EXCEPT !.redirectStage="Ready", !.redirectCheckpointDue=FALSE]
           after == [ready EXCEPT !.run=PhaseT(ready.run,"Movement","6.9.4a",MovementId),
                      !.redirect=NoRunRedirect6, !.redirectStage="None", !.phaseStepsSkipped=FALSE]
       IN /\ FinishRedirectCheckpoint6(before,ready,~before.paidOpen)
          /\ CommitRunRedirect6(ready,after)
          /\ t'=[t EXCEPT !.stage="Movement", !.run=after.run, !.redirect=after, !.checkpoints=Append(@,"EncounterPhase")]
NormalSubs ==
    /\ t.stage="NormalSubs" /\ ~WindowTop9(t.window).open
    /\ LET e == [t.encounter EXCEPT !.stage="Subroutines"]
       IN /\ CloseEncounterPaid6(t.encounter,e,TRUE)
          /\ t'=[t EXCEPT !.stage="NormalEnd", !.branch="Keep", !.subVisit=TRUE, !.run=StepT(@,"6.9.3c"), !.encounter=e]
NormalEnd ==
    /\ t.stage="NormalEnd"
    /\ LET e == [t.encounter EXCEPT !.stage="Complete"]
           before == StepT(t.run,"6.9.3e")
           after == PhaseT(before,"Movement","6.9.4a",MovementId)
       IN /\ CompleteEncounter6(t.encounter,e,TRUE)
          /\ CompleteOrdinaryEncounterRunView6(before,after,e,MovementId,TRUE)
          /\ t'=[t EXCEPT !.stage="Movement", !.run=after, !.encounter=e, !.checkpoints=Append(@,"EncounterPhase"),
                  !.events=Append(@,RunPhaseEndEvent6(before))]
PassTroll ==
    /\ t.stage="Movement"
    /\ LET m == OpenMovement6(t.run,"Encounter",t.encounter.ice,t.encounter.id,TRUE)
           passed == [m EXCEPT !.begun=TRUE, !.passedIce=Troll, !.passedAll=TRUE]
           events == MovementPassEvents6(t.run,LayoutT)
       IN /\ BeginMovement6(t.run,m,passed,LayoutT,events)
          /\ t'=[t EXCEPT !.stage="Done", !.movement=passed,
                 !.events=Append(Append(@,[tag |-> "PassIce",runId |-> t.run.id,phaseId |-> t.run.phaseId,ice |-> Troll]),
                               [tag |-> "PassAllIce",runId |-> t.run.id,phaseId |-> t.run.phaseId,ice |-> Troll])]
TrollNext ==
    \/ TakeRun \/ EncounterT \/ FemmeChoice \/ DeclineFemme
    \/ TraceBid(CorpSeat,"TraceCorp","TraceRunner") \/ TraceBid(RunnerSeat,"TraceRunner","TraceResult") \/ TraceResolve
    \/ EnterPaid \/ CyberdeliaGain \/ ReceivePaid \/ PayLustig \/ CostCheckpoint \/ ResolveBypass
    \/ PassPaid \/ FinishPaidDrain \/ RedirectCheckpoint \/ NormalSubs \/ NormalEnd \/ PassTroll
    \/ (t.stage="Done" /\ UNCHANGED t)
TrollSpec == TrollInit /\ [][TrollNext]_t /\ WF_t(TrollNext)
PassReached == <>(t.stage="Done")
Tags(name) == {i \in 1..Len(t.events) : t.events[i].tag=name}
EncounterIdentity ==
    /\ (t.stage="Beginning" => (FemmeMenu # {}) = (t.bound.target=Troll))
    /\ (t.branch="Early" => t.bound.target=Troll)
    /\ (t.stage \notin {"Action","Approach"} =>
           t.encounter.ice=Troll /\ t.encounter.id=EncounterId /\ t.encounter.runId=t.run.id /\ t.run.attacked="HQ"
           /\ t.encounter.order = <<>> /\ Cardinality(Tags("EncounterIce"))=1)
    /\ \A i \in 1..Len(t.events) : t.events[i].runId=t.run.id /\ (t.events[i].tag#"PhaseEnds" => t.events[i].ice=Troll)
PrintedBranch ==
    /\ (t.branch="Early" => /\ ~t.paidVisit /\ ~t.subVisit /\ t.traceBids = <<>> /\ Tags("TraceUnsuccessful")={} /\ Tags("TraceBegin")={}
                    /\ Tags("FullyBreak")={} /\ t.payment.credits=0 /\ ActiveT(Lustig,"lustig")
                    /\ t.credits[RunnerSeat]=5)
    /\ (t.branch="Late" => /\ t.paidVisit /\ ~t.subVisit /\ t.payment.trashed=Lustig
                    /\ Lustig \notin DOMAIN t.objects /\ t.objects[LustigHeap].card=Lustig
                    /\ t.objects[LustigHeap].zone="RunnerDiscard")
    /\ (t.stage="Done" => /\ t.branch \in {"Early","Late","Keep"} /\ t.clicks=3
           /\ Cardinality(Tags("PassIce"))=1 /\ Cardinality(Tags("PassAllIce"))=1 /\ t.movement.passedIce=Troll
           /\ Cardinality(Tags("Bypass"))=(IF t.branch="Keep" THEN 0 ELSE 1)
           /\ IF t.branch="Early" THEN TrollInstance \in t.begin.lostPending /\ t.bypassSource=Femme
              ELSE /\ t.trace.strength=2 /\ t.trace.link=2 /\ ~t.trace.successful
                   /\ Cardinality(Tags("TraceBegin"))=1 /\ Cardinality(Tags("TraceUnsuccessful"))=1
                   /\ Cardinality(Tags("CyberdeliaCredit"))=1
                   /\ t.credits[RunnerSeat]=6
                   /\ IF t.branch="Late" THEN t.bypassSource=Lustig ELSE t.subVisit /\ ActiveT(Lustig,"lustig"))
TimingAndAccounting ==
    /\ t.credits[CorpSeat]=5
    /\ Cardinality(Tags("FullyBreak"))=(IF t.paidVisit THEN 1 ELSE 0)
    /\ \A i \in Tags("FullyBreak") : t.events[i].objects={} /\ t.events[i].encounterId=EncounterId
    /\ \A i \in Tags("CyberdeliaCredit") : \E j \in Tags("FullyBreak") : j<i
    /\ \A i \in Tags("Bypass") : t.payment.drained /\ t.payment.target=Troll
    /\ (t.stage="Done" => Cardinality(Tags("PhaseEnds"))=1 /\ Len(t.encounter.order)=0
          /\ t.encounter.resolved={} /\ t.encounter.broken={})
    /\ (t.stage="Done" /\ t.branch="Late" => ~WindowTop9(t.window).open)
NoEarlyWitness == ~(t.stage="Done" /\ t.branch="Early")
NoLateWitness == ~(t.stage="Done" /\ t.branch="Late")
NoKeepWitness == ~(t.stage="Done" /\ t.branch="Keep")
=============================================================================
