---------------------------- MODULE IceMovementMC ----------------------------
EXTENDS Section9

VARIABLE s
vars == <<s>>
Corp == "Corp"
Runner == "Runner"
RD == "R&D"
Eli == 11
Wraparound == 12
Surfer == 21
Sipa == 22
Parasite == 23
Cards == {Eli,Wraparound,Surfer,Sipa,Parasite}
RunId == 30
ActionCaller == <<"Action",4,1>>
RunScope == "RDIceMovement"
RulesCaller == <<"RulesBreach",RunId>>
RunAction == BasicActionKey5(Runner,"Run")
Servers == [r \in CentralServers4 |-> [kind |-> "Central"]]
Empty == [id \in {} |-> id]

InitialObject(c) ==
    LET ice == c \in {Eli,Wraparound}
        hosted == c=Parasite
    IN [card |-> c, form |-> "Card", side |-> IF ice THEN Corp ELSE Runner,
          kind |-> IF ice THEN "Ice" ELSE "Program", installed |-> TRUE, rezzed |-> c=Eli,
          face |-> IF c=Wraparound THEN "Down" ELSE "Up",
          zone |-> "Play", loc |-> IF ice THEN "Protecting" ELSE IF hosted THEN <<"Host",Eli>> ELSE "Rig",
          area |-> IF ice THEN "Protecting" ELSE IF hosted THEN "Hosted" ELSE "RunnerRig",
          server |-> IF ice THEN RD ELSE "None", serverKind |-> IF ice THEN "Central" ELSE "None",
          position |-> CASE c=Eli -> "Outer" [] c=Wraparound -> "Inner" [] OTHER -> "None",
          host |-> IF hosted THEN Eli ELSE 0, marks |-> {}, virus |-> IF hosted THEN 1 ELSE 0,
          subtypes |-> IF ice THEN {"Barrier"} ELSE {}]
InitialLayout ==
    [orders |-> [r \in DOMAIN Servers |-> IF r=RD THEN <<"Inner","Outer">> ELSE <<>>],
     slots |-> [p \in {"Inner","Outer"} |-> [server |-> RD,ice |-> IF p="Inner" THEN Wraparound ELSE Eli,
                reservation |-> 0, retained |-> FALSE]], used |-> {"Inner","Outer"}]

Init ==
    s=[stage |-> "Action", objects |-> [c \in Cards |-> InitialObject(c)], layout |-> InitialLayout,
       turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
       action |-> <<>>, run |-> NoRun6, clicks |-> 4, credits |-> 2, corpCredits |-> 0,
       encounter |-> <<>>, openedEncounters |-> <<>>, afterApproach |-> <<>>, window |-> <<>>,
       movement |-> <<>>, approaches |-> <<>>, passes |-> <<>>, fully |-> {}, sipaSeen |-> FALSE,
       sipa |-> "None", stopSub |-> 0, swaps |-> <<>>, breakPayments |-> <<>>,
       breach |-> <<>>, runReturn |-> <<>>]
AtStep(r,step) == [r EXCEPT !.step=step]
AtPhase(r,phase,step) ==
    [r EXCEPT !.phase=phase, !.step=step, !.phaseId=@+1, !.usedPhaseIds=@ \cup {r.phaseId+1}]

StartAction ==
    LET a == NewAction5(1,Runner,RunAction)
    IN /\ s.clicks>0 /\ ServerRunTargetGate4(Runner,Servers,RD,TRUE)
       /\ ActionStart5(s.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,RunAction,a)
       /\ s'=[s EXCEPT !.stage="ActionCost", !.clicks=@-1, !.action=a]
AfterActionCost ==
    LET a == [s.action EXCEPT !.status="Effects"]
        nested == [a EXCEPT !.status="Nested", !.nested=RunScope]
    IN /\ ActionEffectsBegin5(s.action,a,TRUE) /\ ActionNestedBegin5(a,nested,RunScope)
       /\ s'=[s EXCEPT !.stage="Initiation", !.action=nested, !.run=OpenRun6(RunId,1,ActionCaller)]

PaidSite(r,a) == RunPrioritySite9(s.turn,r,a,s.layout,[run |-> r,returned |-> FALSE])
Window(r,a,id) == NewPriorityWindow9(id,"Paid",PaidSite(r,a),Empty,0,NoTimingRef9,Empty,0)
OpenPaid(r,a,w) ==
    LET receipt == [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> "Paid",site |-> w.site,
                    members |-> {}, instances |-> Empty,group |-> 0,beginning |-> NoTimingRef9,
                    instruction |-> Empty,effectRevision |-> 0]
    IN /\ w=Window(r,a,w.id)
       /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,"Paid",w.site,Empty,receipt,{})
Reception(w) == [w EXCEPT !.stage="Ready", !.checkpoint=w.id*20+w.reception]
ReceivePaid(w) ==
    LET ready == Reception(w)
        cp == [tag |-> "NormalPriorityCheckpoint",id |-> ready.checkpoint,windowId |-> w.id,
               reception |-> w.reception, player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE]
    IN CheckpointPriority9(<<w>>,<<ready>>,cp)
QuietPaid(r,a,id) ==
    LET w == Window(r,a,id)
        first == Reception(w)
        passed == PassPriorityFrame9(first)
        second == Reception(passed)
        closed == PassPriorityFrame9(second)
    IN /\ OpenPaid(r,a,w)
       /\ ReceivePaid(w) /\ PassPriority9(<<first>>,<<passed>>,Runner,Empty)
       /\ ReceivePaid(passed) /\ PassPriority9(<<second>>,<<closed>>,Corp,Empty)
       /\ (second.site.approachedIce=Wraparound => s.corpCredits<2)

BeginRun ==
    LET f == OpenInitiation6(s.run)
        announced == [f EXCEPT !.run.attacked=RD, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        begin == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [begin EXCEPT !.run.formalBegun=TRUE]
        locate == AtStep(begun.run,"6.9.1d")
        outer == [locate EXCEPT !.position=OutermostOccupiedPosition6(s.layout,RD)]
        done == AtStep(outer,"6.9.1f")
        now == AtPhase(done,"Approach","6.9.2a")
    IN /\ AnnounceRunServer6(f,announced,RD,Servers,TRUE,TRUE,
              {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> RD]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(begin,begun,{RunBeginEvent6(begin.run)})
       /\ SetInitialRunnerPosition6(locate,outer,s.layout,"6.9.1d")
       /\ QuietPaid(AtStep(outer,"6.9.1e"),OpenApproach6(outer),101)
       /\ CompleteInitiationRunView6(done,now,s.layout,now.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="Approach", !.run=now]

Approach ==
    LET r == s.run
        f == OpenApproach6(r)
        begun == [f EXCEPT !.begun=TRUE]
        ice == ApproachedIce6(begun,s.layout)
        done == AtStep(r,"6.9.2c")
        rez == {i \in {Eli,Wraparound} : s.objects[i].rezzed}
        phase == IF ice \in rez THEN "Encounter" ELSE "Movement"
        now == AtPhase(done,phase,IF phase="Encounter" THEN "6.9.3a" ELSE "6.9.4a")
        event == [tag |-> "ApproachIce",ice |-> ice,phaseId |-> r.phaseId,runId |-> RunId]
    IN /\ BeginApproach6(r,f,begun,s.layout,{event})
       /\ QuietPaid(AtStep(r,"6.9.2b"),begun,100+r.phaseId)
       /\ CompleteApproachRunView6(done,now,begun,s.layout,rez,now.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage=IF phase="Encounter" THEN "Encounter" ELSE "Movement",
                    !.run=now, !.afterApproach=begun, !.approaches=Append(@,event)]

BeginEncounter ==
    LET r == s.run
        ice == s.layout.slots[r.position].ice
        order == <<r.phaseId*10+1,r.phaseId*10+2>>
        f == OpenEncounter6(r.phaseId,ice,RunId,FALSE,<<"Run",RunId>>,order)
        begun == [f EXCEPT !.stage="BeginReactions"]
        e == [begun EXCEPT !.stage="Paid", !.paidReached=TRUE]
        now == AtStep(r,"6.9.3b")
        w == Window(now,s.afterApproach,200+r.phaseId)
    IN /\ ice=Eli
       /\ BeginEncounter6(f,begun,s.objects[ice].rezzed,
              {[tag |-> "EncounterIce",encounterId |-> e.id,ice |-> ice,runId |-> RunId]})
       /\ BeginEncounterPaid6(begun,e,TRUE,{})
       /\ OpenPaid(now,s.afterApproach,w)
       /\ s'=[s EXCEPT !.stage="Paid", !.run=now, !.window=w, !.encounter=e,
                    !.openedEncounters=Append(@,e)]

CanChoosePaid(viewer) ==
    IF s.stage="Paid" THEN
       viewer=Runner /\ s.window.open /\ s.window.stage="Ready" /\ s.window.priority=Runner
    ELSE FALSE
Unbroken == SubIds6(s.encounter.order) \ s.encounter.broken
Abs(n) == IF n<0 THEN -n ELSE n
AvailableIceTargets(origin,adjacent) ==
    {s.layout.slots[p].ice : p \in {q \in DOMAIN s.layout.slots :
        q#origin /\ s.layout.slots[q].ice#0 /\
        (~adjacent \/ /\ s.layout.slots[q].server=s.layout.slots[origin].server
                       /\ Abs(PositionIndex6(s.layout.orders[RD],q)-PositionIndex6(s.layout.orders[RD],origin))=1)}}
ActiveProgram(c) == s.objects[c].installed /\ s.objects[c].face="Up"
SurferTargets ==
    IF s.encounter.ice=Eli /\ "Barrier" \in s.objects[Eli].subtypes /\ ActiveProgram(Surfer)
    THEN AvailableIceTargets(s.run.position,TRUE) ELSE {}
PaidMenu(viewer) ==
    IF ~CanChoosePaid(viewer) THEN {}
    ELSE {"Pass"} \cup (IF s.clicks>0 /\ Unbroken#{} THEN {"Break"} ELSE {})
         \cup (IF s.credits>=2 /\ SurferTargets#{} THEN {"Surfer"} ELSE {})

BeginOption(option) ==
    LET w == s.window
        tx == w.id*10+w.reception
        source == IF option="Break" THEN Eli ELSE Surfer
        ability == PriorityOption9(tx,"RegularPaid",Runner,source,0,ObjectAbilitySource9(source),Eli,{})
        pending == StartPriorityOptionFrame9(w,ability,tx)
        legality == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                     option |-> ability,legal |-> TRUE,active |-> TRUE,transactionId |-> tx,costsPayable |-> TRUE]
    IN /\ option \in PaidMenu(Runner) \ {"Pass"}
       /\ BeginPriorityOption9(<<w>>,<<pending>>,ability,s.objects,legality,Empty)
       /\ ~IsAction5(TRUE,<<[kind |-> IF option="Break" THEN "LoseClicks" ELSE "SpendCredits"]>>)
       /\ s'=[s EXCEPT !.stage=IF option="Break" THEN "Break" ELSE "Surfer",
                    !.window=pending, !.credits=IF option="Surfer" THEN @-2 ELSE @,
                    !.clicks=IF option="Break" THEN @-1 ELSE @]
OptionPayment(w) ==
    [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
     allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
OptionReturned(before,after) ==
    LET payment == OptionPayment(before)
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> before.id,option |-> before.busy,
                    transactionId |-> before.busyTransaction,triggerPayment |-> payment,
                    allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
    IN /\ PriorityPaymentMatches9(before,payment)
       /\ CompletePriorityOption9(<<before>>,<<after>>,receipt)

ResolveBreak ==
    \E sub \in Unbroken :
       LET e == s.encounter
           after == WithFullyBreak6([e EXCEPT !.broken=@ \cup {sub}, !.brokenBy[sub]=Eli])
           w == s.window
           paid == [open |-> w.open,kind |-> "Paid",step |-> s.run.step,phaseId |-> s.run.phaseId,priority |-> Runner]
           ready == CompletePriorityOptionFrame9(w)
           occurrence == [runId |-> RunId,encounterId |-> e.id,ice |-> Eli]
       IN /\ w.busy.source=ObjectAbilitySource9(Eli)
          /\ PaidBreakEncounterSubs6(e,after,paid,{sub},Eli,TRUE,PriorityPaymentMatches9(w,OptionPayment(w)),
                                     NewFullyBreakEvents6(e,after))
          /\ OptionReturned(w,ready)
          /\ s'=[s EXCEPT !.stage="Paid", !.encounter=after, !.window=ready,
                         !.breakPayments=Append(@,<<e.id,sub,w.busyTransaction>>),
                         !.fully=IF after.fullyBroken THEN @ \cup {occurrence} ELSE @]

SwapPositions(before,after,target,producer) ==
    LET r == before.run
        e == before.encounter
        original == before.layout.slots[r.position].ice
        targetPosition == before.objects[target].position
        targetServer == before.objects[target].server
        checks == [i \in {original,target} |->
                    [destination |-> CardLocation8(before.objects[IF i=original THEN target ELSE original]),
                     gameRulesHold |-> before.objects[i].zone="Play" /\ before.objects[i].kind="Ice",
                     cardAbilitiesHold |-> TRUE]]
        objects == ExchangeInstalledLocations8(before.objects,original,target)
        l == [before.layout EXCEPT !.slots[r.position].ice=target, !.slots[targetPosition].ice=original]
        occurrence == 500+Len(before.swaps)
        event == MovementEvent8(occurrence,"Swap",{original,target})
        plan == SwapIceRunPlan8(r,objects,original)
        afterWindow == IF producer=Surfer THEN CompletePriorityOptionFrame9(before.window) ELSE before.window
        swap == [producer |-> producer, event |-> event,
                 before |-> r, after |-> plan.run, oldLayout |-> before.layout, newLayout |-> l,
                 encounter |-> e, approachCount |-> Len(before.approaches), passCount |-> Len(before.passes),
                 windowBefore |-> IF producer=Surfer THEN before.window.id ELSE 0,
                 windowAfter |-> IF producer=Surfer THEN afterWindow.id ELSE 0,
                 target |-> target, original |-> original]
    IN /\ original=Eli /\ target=Wraparound /\ targetServer=RD
       /\ SwapInstalledCards8(before.objects,objects,original,target,checks,occurrence,
                       {before.swaps[i].event.occurrenceId : i \in 1..Len(before.swaps)},{event})
       /\ ComposeSwapIcePosition8(before.layout,l,r.position,target,targetPosition,TRUE)
       /\ ~plan.needsRedirect /\ ~plan.approachCondition
       /\ IF producer=Surfer THEN OptionReturned(before.window,afterWindow) ELSE TRUE
       /\ after=[before EXCEPT !.objects=objects, !.layout=l, !.run=plan.run, !.window=afterWindow,
                         !.swaps=Append(@,swap), !.sipa=IF producer=Sipa THEN "Used" ELSE @,
                         !.stage=IF producer=Surfer THEN "Paid" ELSE "MovePaid"]

ResolveSurfer ==
    \E target \in SurferTargets :
       /\ s.window.busy.source=ObjectAbilitySource9(Surfer)
       /\ SwapPositions(s,s',target,Surfer)

Paid ==
    LET w == s.window
    IN CASE ~w.open ->
              LET e == [s.encounter EXCEPT !.stage="Subroutines"]
              IN /\ CloseEncounterPaid6(s.encounter,e,TRUE)
                 /\ s'=[s EXCEPT !.stage="Subs", !.window= <<>>, !.encounter=e, !.run.step="6.9.3c"]
          [] w.stage="NeedCheckpoint" -> ReceivePaid(w) /\ s'=[s EXCEPT !.window=Reception(w)]
          [] w.stage="Ready" ->
               \/ /\ PassPriority9(<<w>>,<<PassPriorityFrame9(w)>>,w.priority,Empty)
                  /\ s'=[s EXCEPT !.window=PassPriorityFrame9(w)]
               \/ \E option \in PaidMenu(Runner) \ {"Pass"} : BeginOption(option)
          [] OTHER -> FALSE

EndControl(r,e) ==
    [run |-> r, encounter |-> e, phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId},
     accesses |-> Empty, breaches |-> Empty, abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
     windowCleanupDue |-> FALSE, onlyWindowCleanup |-> FALSE, phaseStepsSkipped |-> FALSE,
     redirect |-> NoRunRedirect6, redirectStage |-> "None", redirectCheckpointDue |-> FALSE]
Subroutines ==
    LET e == s.encounter
        sub == NextEncounterSub6(e)
        r == s.run
    IN IF sub=0 THEN
          LET after == [e EXCEPT !.stage="Complete"]
              done == AtStep(r,"6.9.3e")
              next == AtPhase(done,"Movement","6.9.4a")
          IN /\ CompleteEncounter6(e,after,TRUE)
             /\ CompleteOrdinaryEncounterRunView6(done,next,after,next.phaseId,TRUE)
             /\ s'=[s EXCEPT !.stage="Movement", !.run=next, !.encounter=after]
       ELSE
          LET resolved == [e EXCEPT !.resolved=@ \cup {sub}]
              ready == AtStep(r,"6.9.3d")
              c == EndControl(ready,e.id)
              outcome == EndRunOutcome6(c,r.phaseId+1)
          IN /\ ResolveEncounterSub6(e,resolved,sub,TRUE) /\ e.ice=Eli
             /\ EndRunWithPositionCleanup6(c,outcome,s.layout,s.layout,r.phaseId+1,TRUE,EndRunEffectEvents6(c))
             /\ e.id \in outcome.abortedEncounters
             /\ s'=[s EXCEPT !.stage="RunEnd", !.stopSub=sub, !.run=outcome.run,
                          !.encounter=[resolved EXCEPT !.aborted=TRUE, !.stage="Complete"]]

BeginMovement ==
    LET r == s.run
        ice == s.layout.slots[r.position].ice
        enc == ice=Eli
        e == IF enc THEN s.encounter.id ELSE 0
        f == OpenMovement6(r,IF enc THEN "Encounter" ELSE "Approach",ice,e,TRUE)
        m == [f EXCEPT !.begun=TRUE, !.passedIce=ice, !.passedAll=NextInwardPosition6(s.layout,RD,r.position)="None"]
        edge == MovementPassEdge6(m)
        offered == ActiveProgram(Sipa) /\ ~s.sipaSeen /\ r.position=OutermostOccupiedPosition6(s.layout,RD)
                 /\ PassAfterFullyBreak6(edge,s.fully)
    IN /\ BeginMovement6(r,f,m,s.layout,MovementPassEvents6(r,s.layout))
       /\ s'=[s EXCEPT !.stage=IF offered THEN "Sipa" ELSE "MovePaid", !.movement=m, !.passes=Append(@,edge),
                    !.sipaSeen=@ \/ offered, !.sipa=IF offered THEN "Pending" ELSE @]

SipaMenu(viewer) ==
    IF viewer=Runner /\ s.stage="Sipa" /\ s.sipa="Pending" THEN {"Decline","SwapNeighbor"} ELSE {}
ResolveSipa ==
    \/ /\ "Decline" \in SipaMenu(Runner)
       /\ s'=[s EXCEPT !.stage="MovePaid", !.sipa="Declined"]
    \/ /\ "SwapNeighbor" \in SipaMenu(Runner)
       /\ \E target \in AvailableIceTargets(s.run.position,FALSE) : SwapPositions(s,s',target,Sipa)

MovementPaid ==
    LET r == s.run
    IN /\ QuietPaid(AtStep(r,"6.9.4b"),s.afterApproach,300+r.phaseId)
       /\ s'=[s EXCEPT !.run.step="6.9.4c", !.stage="JackChoice"]
MovementMenu(viewer) == IF viewer=Runner /\ s.stage="JackChoice" THEN {"JackOut","Continue"} ELSE {}
JackOut ==
    LET r == s.run
        c == EndControl(r,0)
        after == [EndRunOutcome6(c,r.phaseId+1) EXCEPT !.run.jackedOut=TRUE]
    IN /\ "JackOut" \in MovementMenu(Runner)
       /\ MovementJackOut6(c,after,s.movement,s.layout,s.layout,r.phaseId+1,TRUE,TRUE,TRUE,EndRunEffectEvents6(c))
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=after.run]

Continue ==
    LET r == s.run
        m == s.movement
        leave == [m EXCEPT !.declined=TRUE]
        source == AtStep(r,"6.9.4d")
        pos == NextInwardPosition6(s.layout,RD,r.position)
        advanced == [source EXCEPT !.position=pos]
        moved == [leave EXCEPT !.advanced=TRUE, !.movedToNew=pos#"None"]
        approaching == [moved EXCEPT !.approachedServer=TRUE]
        again == pos#"None"
        done == AtStep(advanced,IF again THEN "6.9.4f" ELSE "6.9.4h")
        next == [AtPhase(done,IF again THEN "Approach" ELSE "Success",IF again THEN "6.9.2a" ELSE "6.9.5a")
                   EXCEPT !.reachedSuccess=~again]
    IN /\ "Continue" \in MovementMenu(Runner)
       /\ DeclineMovementJackOut6(r,m,leave,TRUE)
       /\ AdvanceMovement6(source,advanced,leave,moved,s.layout,s.layout)
       /\ QuietPaid(AtStep(advanced,"6.9.4e"),s.afterApproach,400+r.phaseId)
       /\ IF again THEN TRUE ELSE ApproachServer6(AtStep(advanced,"6.9.4g"),moved,approaching,
                        {[tag |-> "ApproachServer",runId |-> RunId,phaseId |-> r.phaseId,server |-> RD]})
       /\ CompleteMovementRunView6(done,next,IF again THEN moved ELSE approaching,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage=IF again THEN "Approach" ELSE "Success", !.run=next]

BreachEmptyRD ==
    LET f == OpenSuccess6(s.run)
        declared == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        request == [declared EXCEPT !.run.step="6.9.5b"]
        chosen == [request EXCEPT !.breachChosen=TRUE]
        directive == [kind |-> "Breach",choice |-> "Breach",runId |-> RunId,server |-> RD,origin |-> "RulesRunBreach"]
        b == OpenBreach7(601,RD,RD,RunId,directive.origin,RulesCaller,{},BreachPolicy7("Normal",0))
        open == [b EXCEPT !.active=TRUE, !.beginMet=TRUE]
        mem == OpenCandidateMemory7(open,s.objects)
        prep == [open EXCEPT !.step="7.5.2"]
        limit == [prep EXCEPT !.step="7.5.3"]
        frozen == [limit EXCEPT !.limitSet=TRUE]
        menu == [frozen EXCEPT !.step="7.5.4"]
        last == [menu EXCEPT !.step="7.5.7"]
        ended == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
        confirmed == [chosen EXCEPT !.breachFinished=TRUE]
        finishing == [confirmed EXCEPT !.run.step="6.9.5c"]
        next == [finishing EXCEPT !.run=[AtPhase(@,"RunEnds","6.9.6a") EXCEPT !.ending=TRUE]]
    IN /\ DeclareSuccessfulRun6(f,declared,TRUE,{[tag |-> "SuccessfulRun",runId |-> RunId,server |-> RD]})
       /\ ChooseRulesBreach6(request,chosen,"Breach",{"Breach"},TRUE,directive)
       /\ BeginBreachWithCandidates7(b,open,mem,s.objects,0,DOMAIN Servers,TRUE,TRUE,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(open,prep,TRUE,TRUE)
       /\ AdvanceBreachStep7(prep,limit,TRUE,TRUE)
       /\ FreezeBreachLimit7(limit,frozen,TRUE)
       /\ AdvanceBreachStep7(frozen,menu,TRUE,TRUE)
       /\ SkipBreachSelection7(menu,last,mem,s.objects,<<>>,{},FALSE,TRUE)
       /\ CompleteNormalBreach7(last,ended,TRUE,{BreachEndEvent7(last)})
       /\ ReturnBreachToCaller7(ended,returned,TRUE,RulesCaller)
       /\ FinishRulesBreachInstruction6(chosen,confirmed,returned.returned)
       /\ CompleteSuccessRunView6(finishing,next,next.run.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=next.run, !.breach=returned]

ReturnRun ==
    LET r == s.run
        f == OpenRunEnd6([run |-> r,phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId}],<<>>)
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        result == [funded EXCEPT !.run.step="6.9.6c"]
        marked == [result EXCEPT !.resultDeclared=TRUE, !.run.unsuccessful=~r.reachedSuccess]
        close == [marked EXCEPT !.run.step="6.9.6d"]
        done == [close EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        returned == [done EXCEPT !.returned=TRUE]
        effect == [s.action EXCEPT !.status="Effects", !.nested="None"]
        a == [effect EXCEPT !.status="Complete"]
        events == IF r.reachedSuccess THEN {} ELSE {[tag |-> "UnsuccessfulRun",runId |-> RunId,server |-> RD]}
    IN /\ FinishRunEndWindows6(f,windows) /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,marked,Servers,events)
       /\ CompleteRun6(close,done,IF r.successful THEN s.breach.returned ELSE TRUE,
                       {[tag |-> "RunEnds",runId |-> RunId],RunPhaseEndEvent6(r)},{RunId})
       /\ ReturnRunToCaller6(done,returned,TRUE,ActionCaller)
       /\ ActionNestedReturn5(s.action,effect,RunScope,returned.returned) /\ ActionComplete5(effect,a,TRUE)
       /\ s'=[s EXCEPT !.stage="Done", !.run=returned.run, !.runReturn=returned, !.action=a]

Move ==
    CASE s.stage="Action" -> StartAction
      [] s.stage="ActionCost" -> AfterActionCost
      [] s.stage="Initiation" -> BeginRun
      [] s.stage="Approach" -> Approach
      [] s.stage="Encounter" -> BeginEncounter
      [] s.stage="Paid" -> Paid
      [] s.stage="Break" -> ResolveBreak
      [] s.stage="Surfer" -> ResolveSurfer
      [] s.stage="Subs" -> Subroutines
      [] s.stage="Movement" -> BeginMovement
      [] s.stage="Sipa" -> ResolveSipa
      [] s.stage="MovePaid" -> MovementPaid
      [] s.stage="JackChoice" -> JackOut \/ Continue
      [] s.stage="Success" -> BreachEmptyRD
      [] s.stage="RunEnd" -> ReturnRun
      [] OTHER -> FALSE
Next == Move \/ (s.stage="Done" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Inventory ==
    /\ DOMAIN s.objects=Cards /\ \A c \in Cards : s.objects[c].card=c /\ s.objects[c].installed
    /\ PositionLayoutValid6(s.layout,ProtectingIceForPositions6(s.objects))
    /\ RunnerPositionValid6(s.run,s.layout)
    /\ s.layout.orders=InitialLayout.orders /\ s.layout.used=InitialLayout.used
    /\ \A p \in DOMAIN s.layout.slots :
           LET ice == s.layout.slots[p].ice
           IN s.objects[ice].position=p /\ s.objects[ice].server=RD
    /\ s.objects[Parasite]=InitialObject(Parasite) /\ 4-s.objects[Parasite].virus=3
    /\ s.objects[Eli].rezzed /\ ~s.objects[Wraparound].rezzed
    /\ s.credits=2-2*(Cardinality({i \in 1..Len(s.swaps) : s.swaps[i].producer=Surfer})+
                      IF s.stage="Surfer" THEN 1 ELSE 0)
    /\ s.clicks=4-(IF s.stage="Action" THEN 0 ELSE 1)-Len(s.breakPayments)-(IF s.stage="Break" THEN 1 ELSE 0)

SwapIntegrity ==
    /\ \A i \in 1..Len(s.swaps) :
           LET x == s.swaps[i]
               origin == x.before.position
               arrival == IF origin="Outer" THEN "Inner" ELSE "Outer"
           IN /\ x.event.originalObjects={Eli,Wraparound}
              /\ x.oldLayout.slots[origin].ice=Eli /\ x.newLayout.slots[arrival].ice=Eli
              /\ x.newLayout.slots[origin].ice=Wraparound /\ x.newLayout.orders=x.oldLayout.orders
              /\ IF x.producer=Surfer
                 THEN /\ x.before.phase="Encounter" /\ x.after.position=arrival
                      /\ x.after.phaseId=x.before.phaseId /\ x.after.step="6.9.3b"
                      /\ x.encounter.id=x.after.phaseId /\ x.encounter.ice=Eli
                      /\ x.windowBefore=x.windowAfter
                      /\ (s.stage="Paid" /\ i=Len(s.swaps) /\ s.run=x.after =>
                            /\ s.window.id=x.windowAfter
                            /\ s.encounter.id=x.encounter.id /\ s.encounter.ice=x.encounter.ice
                            /\ x.encounter.broken \subseteq s.encounter.broken
                            /\ \A sub \in x.encounter.broken : x.encounter.brokenBy[sub]=s.encounter.brokenBy[sub])
                 ELSE /\ x.before.phase="Movement" /\ x.before=x.after /\ origin="Outer"
                      /\ x.encounter.fullyBroken /\ x.passCount=1
                      /\ s.passes[x.passCount].toIce=Eli
    /\ \A i,j \in 1..Len(s.swaps) : i#j => s.swaps[i].event.occurrenceId#s.swaps[j].event.occurrenceId
    /\ Cardinality({s.openedEncounters[i].id : i \in 1..Len(s.openedEncounters)})=Len(s.openedEncounters)
    /\ \A i \in 1..Len(s.openedEncounters) :
          /\ s.openedEncounters[i].broken={} /\ s.openedEncounters[i].resolved={}
          /\ s.openedEncounters[i].ice=Eli

RunnerObserve ==
    [layout |-> [p \in DOMAIN s.layout.slots |-> IF s.objects[s.layout.slots[p].ice].rezzed THEN "Eli 1.0" ELSE "Facedown"],
     position |-> s.run.position, phase |-> s.run.phase, options |-> PaidMenu(Runner) \cup SipaMenu(Runner) \cup MovementMenu(Runner)]
Visibility ==
    /\ {RunnerObserve.layout[p] : p \in DOMAIN RunnerObserve.layout}={"Eli 1.0","Facedown"}
    /\ PaidMenu(Corp)={} /\ SipaMenu(Corp)={} /\ MovementMenu(Corp)={}

Timing ==
    /\ (Len(s.swaps)>0 /\ s.swaps[1].producer=Surfer =>
            /\ Len(s.approaches)=1 /\ s.approaches[1].ice=Eli
            /\ ~s.sipaSeen /\ Len(s.passes)<=1)
    /\ (s.sipa="Used" =>
            /\ Len(s.approaches)<=2
            /\ (Len(s.approaches)=2 => s.approaches[2].ice=Eli)
            /\ Len(s.passes)=1 /\ s.passes[1].toIce=Eli)
    /\ (Len(s.swaps)=0 /\ Len(s.approaches)=2 => s.approaches[2].ice=Wraparound)
    /\ (s.stage="Done" =>
            /\ s.run.complete /\ s.runReturn.returned /\ s.action.status="Complete" /\ s.run.caller=ActionCaller
            /\ IF s.run.successful
               THEN /\ s.breach.returned /\ s.breach.caller=RulesCaller /\ s.breach.choices= <<>>
               ELSE s.run.jackedOut \/ s.stopSub#0)

NoSurferPersistenceWitness ==
    ~(s.stage="Done" /\ s.run.successful /\ Len(s.swaps)=1 /\ s.swaps[1].producer=Surfer /\
      Cardinality(s.swaps[1].encounter.broken)=1 /\ Len(s.openedEncounters)=1 /\ Len(s.passes)=1)
NoSipaReapproachWitness ==
    ~(s.stage="Done" /\ s.sipa="Used" /\ Len(s.swaps)=1 /\ Len(s.openedEncounters)=2 /\ s.stopSub#0)
NoSipaJackWitness == ~(s.stage="Done" /\ s.sipa="Used" /\ s.run.jackedOut /\ Len(s.approaches)=1)
NoOrdinaryOrderWitness ==
    ~(s.stage="Done" /\ s.run.successful /\ Len(s.swaps)=0 /\ Len(s.passes)=2 /\ s.passes[2].toIce=Wraparound)
NoSecondEncounterSurferWitness ==
    ~(s.stage="Done" /\ Len(s.swaps)=2 /\ s.swaps[1].producer=Sipa /\ s.swaps[2].producer=Surfer /\ s.stopSub#0)
Returns == <> (s.stage="Done")
==============================================================================
