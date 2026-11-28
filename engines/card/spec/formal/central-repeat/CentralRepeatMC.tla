--------------------------- MODULE CentralRepeatMC -----------------------------
EXTENDS DrawFrameStore, Section9

VARIABLE s
vars == <<s>>
Corp == "Corp"
Runner == "Runner"
RD == "R&D"
Shiro == 10
Hudson == 11
Seidr == 12
Mike == 13
ArchiveCard == 4
FirstBreach == 51
SecondBreach == 52
RunId == 31
ActionCaller == <<"Action",2,1>>
RunScope == "BasicRDRun"
RunAction == BasicActionKey5(Runner,"Run")
ShiroSub == 102
HudsonSubs == <<201,202>>
ShiroCaller == <<"Subroutine",RunId,ShiroSub>>
RulesCaller == <<"RulesBreach",RunId>>
Cards == 1..4 \cup {Shiro,Hudson,Seidr,Mike}
Names == [c \in Cards |-> CASE c \in {1,4} -> "Hedge Fund" [] c=2 -> "Beanstalk Royalties"
                             [] c=3 -> "IPO" [] c=Shiro -> "Shiro" [] c=Mike -> "Psych Mike"
                             [] c=Hudson -> "Hudson 1.0" [] OTHER -> "Seidr Laboratories"]
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
InitialRow(c) ==
    LET ice == c \in {Shiro,Hudson}
        z == CASE ice \/ c=Mike -> "Play" [] c=Seidr -> "CorpIdentity" [] c=ArchiveCard -> "CorpDiscard" [] OTHER -> "CorpDeck"
    IN [card |-> c, form |-> "Card", side |-> IF c=Mike THEN Runner ELSE Corp,
        kind |-> CASE ice -> "Ice" [] c=Seidr -> "Identity" [] c=Mike -> "Resource" [] OTHER -> "Operation",
        zone |-> z, loc |-> IF ice THEN "Protecting" ELSE z, area |-> IF ice THEN "Protecting" ELSE "None",
        face |-> IF z="CorpDeck" THEN "None" ELSE "Up", rezzed |-> ice, installed |-> ice \/ c=Mike,
        server |-> IF ice THEN RD ELSE "None", serverKind |-> IF ice THEN "Central" ELSE "None",
        position |-> CASE c=Shiro -> "Outer" [] c=Hudson -> "Inner" [] OTHER -> "None",
        marks |-> {},host |-> 0]
Layout ==
    [orders |-> [server \in DOMAIN Servers |-> IF server=RD THEN <<"Inner","Outer">> ELSE <<>>],
     slots |-> [p \in {"Inner","Outer"} |-> [server |-> RD, ice |-> IF p="Inner" THEN Hudson ELSE Shiro,
                 reservation |-> 0, retained |-> FALSE]],used |-> {"Inner","Outer"}]
Init ==
    \E promotion, repeatAllowed \in BOOLEAN :
      s=[stage |-> "Action", promote |-> promotion, repeatAllowed |-> repeatAllowed,
         objects |-> [c \in Cards |-> InitialRow(c)], used |-> Cards, deck |-> <<1,2,3>>,
         aside |-> EmptyDrawMap, archive |-> <<ArchiveCard>>, moved |-> 0,
         turn |-> [OpenTurn5(Runner,2,[p \in SetupPlayers |-> 1]) EXCEPT !.formalBegun=TRUE],
         action |-> <<>>, run |-> NoRun6, clicks |-> 4, credits |-> 1, runnerCredits |-> 5, mike |-> "Pending", runEndEvents |-> {},
         encounter |-> <<>>, approach |-> <<>>, movement |-> <<>>, window |-> <<>>,
         arrange |-> <<>>, paidShiro |-> FALSE, placement |-> "None", clickEvents |-> <<>>,
         restricted |-> FALSE, limitSources |-> {}, passes |-> <<>>, history |-> EmptyDrawMap,
         frames |-> EmptyDrawMap, memory |-> <<>>, current |-> 0, seenFirst |-> 0,
         access |-> <<>>, shown |-> <<>>, firstMenu |-> {}, secondMenu |-> {}, secondEntered |-> FALSE,
         encounterReturn |-> <<>>, runReturn |-> <<>>]
AtStep(r,t) == [r EXCEPT !.step=t]
AtPhase(r,phase,t) ==
    [r EXCEPT !.phase=phase, !.step=t, !.phaseId=@+1, !.usedPhaseIds=@ \cup {r.phaseId+1}]

NewRunAction ==
    LET action == NewAction5(1,Runner,RunAction)
    IN /\ s.clicks>0 /\ ServerRunTargetGate4(Runner,Servers,RD,TRUE)
       /\ ActionStart5(s.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,RunAction,action)
       /\ s'=[s EXCEPT !.stage="ActionCost", !.action=action, !.clicks=@-1]
RunAfterCost ==
    LET effects == [s.action EXCEPT !.status="Effects"]
        nested == [effects EXCEPT !.status="Nested", !.nested=RunScope]
    IN /\ ActionEffectsBegin5(s.action,effects,TRUE)
       /\ ActionNestedBegin5(effects,nested,RunScope)
       /\ s'=[s EXCEPT !.stage="Initiation", !.action=nested, !.run=OpenRun6(RunId,1,ActionCaller)]

PaidSite(r,approach) == RunPrioritySite9(s.turn,r,approach,Layout,[run |-> r,returned |-> FALSE])
PaidWindow(r,approach,serial) ==
    NewPriorityWindow9(serial,"Paid",PaidSite(r,approach),EmptyDrawMap,0,NoTimingRef9,EmptyDrawMap,0)
PaidOpened(r,approach,serial,w) ==
    LET receipt == [tag |-> "PriorityWindowOpening", windowId |-> serial, kind |-> "Paid", site |-> w.site,
                    members |-> {}, instances |-> EmptyDrawMap, group |-> 0,
                    beginning |-> NoTimingRef9, instruction |-> EmptyDrawMap,effectRevision |-> 0]
    IN /\ w=PaidWindow(r,approach,serial)
       /\ OpenPriorityWindow9(<<>>,<<w>>,serial,"Paid",w.site,EmptyDrawMap,receipt,{})
PaidReception(w) == [w EXCEPT !.stage="Ready", !.checkpoint=w.id*20+w.reception]
PaidReceived(w,after) ==
    CheckpointPriority9(<<w>>,<<after>>,
        [tag |-> "NormalPriorityCheckpoint",id |-> after.checkpoint,windowId |-> w.id,
         reception |-> w.reception,player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE])
QuietPaid(r,approach,serial) ==
    LET w == PaidWindow(r,approach,serial)
        runner == PaidReception(w)
        pass == PassPriorityFrame9(runner)
        corp == PaidReception(pass)
        closed == PassPriorityFrame9(corp)
    IN /\ PaidOpened(r,approach,serial,w)
       /\ PaidReceived(w,runner) /\ PassPriority9(<<runner>>,<<pass>>,Runner,EmptyDrawMap)
       /\ PaidReceived(pass,corp) /\ PassPriority9(<<corp>>,<<closed>>,Corp,EmptyDrawMap)
       /\ ~closed.open

Initiate ==
    LET f == OpenInitiation6(s.run)
        announced == [f EXCEPT !.run.attacked=RD, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        start == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [start EXCEPT !.run.formalBegun=TRUE]
        locate == AtStep(begun.run,"6.9.1d")
        positioned == [locate EXCEPT !.position="Outer"]
        done == AtStep(positioned,"6.9.1f")
        next == AtPhase(done,"Approach","6.9.2a")
    IN /\ AnnounceRunServer6(f,announced,RD,Servers,TRUE,TRUE,
               {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> RD]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(start,begun,{RunBeginEvent6(start.run)})
       /\ SetInitialRunnerPosition6(locate,positioned,Layout,"6.9.1d")
       /\ QuietPaid(AtStep(positioned,"6.9.1e"),OpenApproach6(positioned),100)
       /\ CompleteInitiationRunView6(done,next,Layout,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.run=next, !.stage="Approach"]

Approach ==
    LET r == s.run
        f == OpenApproach6(r)
        begun == [f EXCEPT !.begun=TRUE]
        ice == ApproachedIce6(f,Layout)
        done == AtStep(r,"6.9.2c")
        next == AtPhase(done,"Encounter","6.9.3a")
    IN /\ BeginApproach6(r,f,begun,Layout,{[tag |-> "ApproachIce",ice |-> ice,phaseId |-> r.phaseId,runId |-> RunId]})
       /\ QuietPaid(AtStep(r,"6.9.2b"),begun,100+r.phaseId)
       /\ CompleteApproachRunView6(done,next,begun,Layout,{i \in {Shiro,Hudson} : s.objects[i].rezzed},next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.run=next, !.approach=begun, !.stage="OpenEncounter"]

BeginEncounter ==
    LET r == s.run
        ice == ApproachedIce6(s.approach,Layout)
        order == IF ice=Shiro THEN <<101,ShiroSub>> ELSE HudsonSubs
        f == OpenEncounter6(r.phaseId,ice,r.id,FALSE,<<"Run",r.id>>,order)
        started == [f EXCEPT !.stage="BeginReactions"]
        paid == [started EXCEPT !.stage="Paid", !.paidReached=TRUE]
        now == AtStep(r,"6.9.3b")
        w == PaidWindow(now,s.approach,200+r.phaseId)
    IN /\ BeginEncounter6(f,started,s.objects[ice].rezzed,{[tag |-> "EncounterIce",encounterId |-> f.id,ice |-> ice,runId |-> r.id]})
       /\ BeginEncounterPaid6(started,paid,TRUE,{})
       /\ PaidOpened(now,s.approach,200+r.phaseId,w)
       /\ s'=[s EXCEPT !.run=now, !.encounter=paid, !.window=w, !.stage="EncounterPaid"]

HudsonBreaks ==
    LET w == s.window
        f == s.encounter
    IN IF s.stage="EncounterPaid" /\ w.open /\ w.stage="Ready" /\ w.priority=Runner /\
          f.ice=Hudson /\ s.clicks>0
       THEN SubIds6(f.order) \ f.broken ELSE {}
SeidrEligible(event) ==
    /\ s.objects[Seidr].face="Up" /\ s.objects[Seidr].zone="CorpIdentity"
    /\ DuringRun6(s.run) /\ event.player=Runner /\ event.run=RunId
    /\ event.kind \in {"LoseClicks","SpendClicks"} /\ Len(s.clickEvents)=0
OpenHudsonOption ==
    /\ HudsonBreaks#{}
    /\ LET w == s.window
           tx == 300+w.reception
           ability == PriorityOption9(tx,"RegularPaid",Runner,1,0,ObjectAbilitySource9(Hudson),Hudson,{})
           pending == StartPriorityOptionFrame9(w,ability,tx)
           legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                      option |-> ability,legal |-> TRUE,active |-> TRUE,transactionId |-> tx,costsPayable |-> TRUE]
           event == [tag |-> "CostPaid",kind |-> "LoseClicks",player |-> Runner,run |-> RunId,
                     id |-> tx]
       IN /\ BeginPriorityOption9(<<w>>,<<pending>>,ability,s.objects,legal,EmptyDrawMap)
          /\ ~IsAction5(TRUE,<<[kind |-> "LoseClicks"]>>)
          /\ s'=[s EXCEPT !.stage=IF SeidrEligible(event) THEN "Seidr" ELSE "ResolveHudson",
                          !.clicks=@-1, !.window=pending, !.clickEvents=Append(@,event)]

SeidrChoices == IF s.stage="Seidr" THEN {"Decline","ArchivesCard"} ELSE {}
DeclineSeidr ==
    /\ "Decline" \in SeidrChoices
    /\ s'=[s EXCEPT !.stage="ResolveHudson", !.placement="Declined"]
PlaceSeidr ==
    LET id == Head(s.archive)
        fresh == FreshDrawMap(s.used,{id})
        objects == DrawObjectBatch(s,{id},fresh,"CorpDeck","None")
        legacy == [objects EXCEPT ![fresh[id]].face="Down"]
    IN /\ "ArchivesCard" \in SeidrChoices
       /\ s.objects[id].zone="CorpDiscard"
       /\ CardBatchTransfer8(s.objects,legacy,{id},fresh,s.used,"CorpDeck","Down",[i \in {id} |-> "CorpDeck"])
       /\ s'=[s EXCEPT !.objects=objects, !.deck= <<fresh[id]>> \o @, !.archive=Tail(@),
                        !.moved=fresh[id], !.used=@ \cup {fresh[id]}, !.stage="ResolveHudson", !.placement="Inserted"]

HudsonTargets(viewer) ==
    IF viewer=Runner /\ s.stage="ResolveHudson"
    THEN SubIds6(s.encounter.order) \ s.encounter.broken ELSE {}

ResolveHudsonSub(sub) ==
    LET w == s.window
        event == s.clickEvents[Len(s.clickEvents)]
        e == s.encounter
        done == WithFullyBreak6([e EXCEPT !.broken=@ \cup {sub}, !.brokenBy[sub]=Hudson])
        payment == [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
                    transactionId |-> event.id,allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
        returned == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
                     transactionId |-> event.id,triggerPayment |-> payment,
                     allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
        paid == [open |-> w.open,kind |-> "Paid",step |-> s.run.step,phaseId |-> s.run.phaseId,priority |-> Runner]
        resumed == CompletePriorityOptionFrame9(w)
    IN /\ sub \in HudsonTargets(Runner)
       /\ Len(s.clickEvents)>0 /\ s.placement \in {"Declined","Inserted"}
       /\ PaidBreakEncounterSubs6(e,done,paid,{sub},Hudson,TRUE,PriorityPaymentMatches9(w,payment),NewFullyBreakEvents6(e,done))
       /\ CompletePriorityOption9(<<w>>,<<resumed>>,returned)
       /\ s'=[s EXCEPT !.encounter=done, !.window=resumed, !.stage="EncounterPaid"]

ResolveHudsonOption == \E sub \in HudsonTargets(Runner) : ResolveHudsonSub(sub)

EncounterPaid ==
    LET w == s.window
    IN CASE ~w.open ->
             LET f == s.encounter
                 done == [f EXCEPT !.stage="Subroutines"]
             IN /\ CloseEncounterPaid6(f,done,TRUE)
                /\ s'=[s EXCEPT !.encounter=done, !.run.step="6.9.3c", !.stage="Subroutine"]
         [] w.stage="NeedCheckpoint" ->
             LET ready == PaidReception(w)
             IN /\ PaidReceived(w,ready) /\ s'=[s EXCEPT !.window=ready]
         [] w.stage="Ready" ->
             \/ /\ PassPriority9(<<w>>,<<PassPriorityFrame9(w)>>,w.priority,EmptyDrawMap)
                /\ s'=[s EXCEPT !.window=PassPriorityFrame9(w)]
             \/ OpenHudsonOption
         [] OTHER -> FALSE

ArrangeShiro ==
    LET f == OpenDeckArrangement8(40,Corp,Corp,3,101)
        prefix == DeckArrangePrefix8(s.deck,3)
        group == SetupRange(prefix)
        fresh == FreshDrawMap(s.used,group)
        objects == DrawObjectBatch(s,group,fresh,"SetAside","Down")
        transits == [i \in ImagesDrawMap(fresh) |->
                      LET old == CHOOSE o \in group : fresh[o]=i
                      IN SetAsideTransit4(i,s.objects[old].zone,s.objects[old].loc,f.id,f.ability,FALSE,FALSE)]
        remaining == SubSeq(s.deck,Len(prefix)+1,Len(s.deck))
        begun == [f EXCEPT !.stage="OtherEffects", !.originalIds=group, !.originalCount=Len(prefix)]
    IN /\ BeginDeckArrangement8(f,begun,s.objects,objects,s.deck,remaining,s.aside,transits,fresh,s.used,FALSE)
       /\ s'=[s EXCEPT !.objects=objects, !.deck=remaining, !.aside=transits, !.used=@ \cup ImagesDrawMap(fresh),
                        !.arrange=begun, !.stage="Arrange"]

ResolveSub(e) == [e EXCEPT !.resolved=@ \cup {NextEncounterSub6(e)}]
ArrangeGroup == AsideGroupIds8(s.objects,s.aside,s.arrange.id)
ArrangementHandles(viewer) ==
    IF s.stage="Arrange" THEN
       IF DeckArrangeMayLook8(s.arrange,viewer) THEN {<<i,Names[s.objects[i].card]>> : i \in ArrangeGroup} ELSE {}
    ELSE {}
ReturnArrangement ==
    LET group == ArrangeGroup
    IN \E order \in [1..Cardinality(group) -> group] :
        LET f == s.arrange
            fresh == FreshDrawMap(s.used,group)
            live == DrawObjectBatch(s,group,fresh,"CorpDeck","None")
            check == [i \in DOMAIN live |-> IF i \notin ImagesDrawMap(fresh) THEN live[i]
                        ELSE [live[i] EXCEPT !.face="Down", !.loc= <<"Deck",f.id,PositionIndex6(order,CHOOSE old \in group : fresh[old]=i)>>]]
            deck == [i \in 1..Len(order) |-> fresh[order[i]]] \o s.deck
            done == [f EXCEPT !.stage="Complete", !.complete=TRUE]
            resolved == ResolveSub(s.encounter)
        IN /\ \A i \in 1..Len(order) : <<order[i],Names[s.objects[order[i]].card]>> \in ArrangementHandles(Corp)
           /\ DeckArrangeOtherEffects8(f,s.objects,s.aside,{}, {})
           /\ ReturnDeckArrangement8(f,done,s.objects,check,s.deck,deck,s.aside,EmptyDrawMap,order,fresh,s.used,TRUE)
           /\ ResolveEncounterSub6(s.encounter,resolved,101,done.complete)
           /\ s'=[s EXCEPT !.objects=live, !.deck=deck, !.aside=EmptyDrawMap, !.used=@ \cup ImagesDrawMap(fresh),
                            !.arrange=done, !.encounter=resolved, !.stage="Subroutine"]

ShiroOptions == IF s.stage="ShiroChoice" THEN {"LetBreach"} \cup (IF s.credits>0 THEN {"Pay"} ELSE {}) ELSE {}
PayShiro ==
    LET e == ResolveSub(s.encounter)
    IN /\ "Pay" \in ShiroOptions
       /\ ResolveEncounterSub6(s.encounter,e,ShiroSub,TRUE)
       /\ s'=[s EXCEPT !.credits=@-1, !.paidShiro=TRUE, !.encounter=e, !.stage="Subroutine"]

CompleteEncounter ==
    LET e == [s.encounter EXCEPT !.stage="Complete"]
        r == AtStep(s.run,"6.9.3e")
        next == AtPhase(r,"Movement","6.9.4a")
    IN /\ CompleteEncounter6(s.encounter,e,TRUE)
       /\ CompleteOrdinaryEncounterRunView6(r,next,e,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.run=next, !.encounter=e, !.stage="Movement"]
Subroutine ==
    LET sub == NextEncounterSub6(s.encounter)
    IN CASE sub=0 -> CompleteEncounter
         [] sub=101 -> ArrangeShiro
         [] sub=ShiroSub -> s'=[s EXCEPT !.run.step="6.9.3d", !.stage="ShiroChoice"]
         [] OTHER ->
              LET e == ResolveSub(s.encounter)
              IN /\ sub \in SetupRange(HudsonSubs) /\ s.encounter.ice=Hudson
                 /\ ResolveEncounterSub6(s.encounter,e,sub,TRUE)
                 /\ s'=[s EXCEPT !.restricted=TRUE, !.limitSources=@ \cup {sub}, !.encounter=e, !.run.step="6.9.3d"]

BeginMovement ==
    LET r == s.run
        e == s.encounter
        f == OpenMovement6(r,"Encounter",e.ice,e.id,TRUE)
        m == [f EXCEPT !.begun=TRUE, !.passedIce=e.ice, !.passedAll=e.ice=Hudson]
        decision == AtStep(r,"6.9.4c")
    IN /\ BeginMovement6(r,f,m,Layout,MovementPassEvents6(r,Layout))
       /\ QuietPaid(AtStep(r,"6.9.4b"),s.approach,300+r.phaseId)
       /\ s'=[s EXCEPT !.movement=m, !.run=decision, !.passes=Append(@,MovementPassEdge6(m)), !.stage="MoveChoice"]

MoveOptions == IF s.stage="MoveChoice" THEN {"Continue","JackOut"} ELSE {}
Continue ==
    LET r == s.run
        m == s.movement
        declined == [m EXCEPT !.declined=TRUE]
        position == NextInwardPosition6(Layout,r.attacked,r.position)
        inward == AtStep(r,"6.9.4d")
        moved == [inward EXCEPT !.position=position]
        advanced == [declined EXCEPT !.advanced=TRUE, !.movedToNew=position#"None"]
        approached == [advanced EXCEPT !.approachedServer=TRUE]
        done == AtStep(moved,IF position="None" THEN "6.9.4h" ELSE "6.9.4f")
        next == [AtPhase(done,IF position="None" THEN "Success" ELSE "Approach",
                             IF position="None" THEN "6.9.5a" ELSE "6.9.2a")
                   EXCEPT !.reachedSuccess=position="None"]
        ev == [tag |-> "ApproachServer",runId |-> r.id,phaseId |-> r.phaseId,server |-> RD]
    IN /\ "Continue" \in MoveOptions
       /\ DeclineMovementJackOut6(r,m,declined,TRUE)
       /\ AdvanceMovement6(inward,moved,declined,advanced,Layout,Layout)
       /\ QuietPaid(AtStep(moved,"6.9.4e"),s.approach,400+r.phaseId)
       /\ IF position="None" THEN ApproachServer6(AtStep(moved,"6.9.4g"),advanced,approached,{ev}) ELSE TRUE
       /\ CompleteMovementRunView6(done,next,IF position="None" THEN approached ELSE advanced,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.run=next, !.stage=IF position="None" THEN "Success" ELSE "Approach"]
JackOut ==
    LET r == s.run
        c == [run |-> r, encounter |-> 0, phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId},
              accesses |-> EmptyDrawMap, breaches |-> EmptyDrawMap,
              abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
              windowCleanupDue |-> FALSE, onlyWindowCleanup |-> FALSE, phaseStepsSkipped |-> FALSE,
              redirect |-> NoRunRedirect6, redirectStage |-> "None", redirectCheckpointDue |-> FALSE]
        after == [EndRunOutcome6(c,r.phaseId+1) EXCEPT !.run.jackedOut=TRUE]
    IN /\ "JackOut" \in MoveOptions
       /\ MovementJackOut6(c,after,s.movement,Layout,Layout,r.phaseId+1,TRUE,TRUE,TRUE,EndRunEffectEvents6(c))
       /\ s'=[s EXCEPT !.run=after.run, !.stage="RunEnd"]

BreachEdge(base,st,id,origin,caller,ancestors) ==
    LET b == OpenBreach7(id,RD,RD,RunId,origin,caller,ancestors,BreachPolicy7("Normal",0))
        begun == [b EXCEPT !.beginMet=TRUE, !.active=TRUE]
        m == OpenCandidateMemory7(begun,s.objects)
        prep == [begun EXCEPT !.step="7.5.2"]
        limit == [prep EXCEPT !.step="7.5.3"]
        frozen == [limit EXCEPT !.limitSet=TRUE]
        ready == [frozen EXCEPT !.step="7.5.4"]
    IN /\ BeginBreachWithCandidates7(b,begun,m,s.objects,s.current,DOMAIN Servers,TRUE,TRUE,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(begun,prep,TRUE,TRUE)
       /\ AdvanceBreachStep7(prep,limit,TRUE,TRUE)
       /\ FreezeBreachLimit7(limit,frozen,TRUE)
       /\ AdvanceBreachStep7(frozen,ready,TRUE,TRUE)
       /\ st=[base EXCEPT !.stage="Publish", !.frames=DrawInsert(@,id,ready), !.memory=m, !.current=id]
OpenShiroBreach ==
    /\ "LetBreach" \in ShiroOptions /\ s.encounter.ice=Shiro /\ NextEncounterSub6(s.encounter)=ShiroSub
    /\ s.current=0 /\ DOMAIN s.frames={}
    /\ BreachEdge(s,s',FirstBreach,"Shiro",ShiroCaller,{s.encounter.id})
OpenRulesBreach ==
    LET f == OpenSuccess6(s.run)
        declared == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        site == [declared EXCEPT !.run.step="6.9.5b"]
        chosen == [site EXCEPT !.breachChosen=TRUE]
        directive == [kind |-> "Breach",choice |-> "Breach",runId |-> RunId,server |-> RD,origin |-> "RulesRunBreach"]
    IN /\ DeclareSuccessfulRun6(f,declared,TRUE,{[tag |-> "SuccessfulRun",runId |-> RunId,server |-> RD]})
       /\ ChooseRulesBreach6(site,chosen,"Breach",{"Breach"},TRUE,directive)
       /\ BreachEdge([s EXCEPT !.run=chosen.run, !.secondEntered=TRUE],s',
                     SecondBreach,directive.origin,RulesCaller,{})

CurrentBreach == s.frames[s.current]
Exceptions == IF s.repeatAllowed THEN {s.seenFirst} ELSE {}
RunProhibited == OneCardRunProhibition7(CurrentBreach,s.history,DOMAIN s.objects,s.restricted,Exceptions)
RecoveredCandidates == BreachCandidates7(CurrentBreach,s.memory,s.objects,s.deck,RunProhibited)
PrimeMenu ==
    LET cs == RecoveredCandidates
        initial == IF Len(s.deck)>0 THEN {Head(s.deck)} \ RunProhibited ELSE {}
    IN [cs EXCEPT !.roots=IF s.current=FirstBreach THEN {} ELSE @,
                   !.central=IF ~s.promote /\ Len(CurrentBreach.choices)=0 THEN initial ELSE @]
Offer(viewer) ==
    IF viewer=Runner /\ s.stage="Menu" THEN IF PrimeMenu.central#{} THEN {"NextDeckCard"} ELSE {} ELSE {}
ExpectedSecond ==
    IF ~s.restricted \/ s.seenFirst=0 THEN {Head(s.deck)}
    ELSE IF ~s.repeatAllowed THEN {}
    ELSE IF s.placement#"Inserted" \/ s.promote THEN {s.seenFirst} ELSE {}
Publish ==
    /\ s'=[s EXCEPT !.stage="Menu",
        !.firstMenu=IF s.current=FirstBreach THEN PrimeMenu.central ELSE @,
        !.secondMenu=IF s.current=SecondBreach THEN PrimeMenu.central ELSE @]

SelectDeckCard ==
    \E handle \in Offer(Runner) :
       LET b == CurrentBreach
           id == CHOOSE item \in PrimeMenu.central : TRUE
           picked == [b EXCEPT !.choices=Append(@,[object |-> id,source |-> "Central",chooser |-> Runner]),
                              !.selectionPending=TRUE, !.selectedObject=id, !.selectedSource="Central"]
           next == [picked EXCEPT !.step="7.5.5"]
           access == OpenAccess7(b.id+100,id,s.objects[id],RunId,b.id,BreachAccessCaller7(b),b.encounterAncestors)
       IN /\ handle="NextDeckCard" /\ ChooseSpecificBreachCard7(b,picked,id,PrimeMenu)
          /\ AdvanceBreachSelection7(picked,next,TRUE)
          /\ s'=[s EXCEPT !.frames[b.id]=next, !.access=access, !.stage="BeginAccess"]

BeginAccess ==
    LET a == s.access
        active == [a EXCEPT !.active=TRUE, !.beginMet=TRUE]
        e == AccessBeginEvent7(a)
        b == CurrentBreach
        attached == [b EXCEPT !.currentAccessId=a.id, !.usedAccessIds=@ \cup {a.id}]
        history == DrawInsert(s.history,a.id,[object |-> a.object,runId |-> RunId,breachId |-> b.id,
                                            turnId |-> s.turn.id,hadTrashCost |-> FALSE])
    IN /\ a.sourceZone="CorpDeck"
       /\ BeginAccess7(a,active,s.objects,a.object \notin RunProhibited,TRUE,TRUE,{e})
       /\ AttachChosenAccess7(b,attached,active,e)
       /\ RecordActualAccess7(s.history,history,active,s.turn.id,FALSE,e)
       /\ s'=[s EXCEPT !.stage="Access", !.access=active, !.history=history, !.frames[b.id]=attached,
                        !.shown=Append(@,Names[s.objects[a.object].card]),
                        !.seenFirst=IF s.current=FirstBreach THEN a.object ELSE @]
AccessFace(viewer) ==
    IF s.stage="Access" THEN IF viewer \in AccessViewers7(s.access,s.objects,{},FALSE)
                            THEN Names[s.objects[s.access.object].card] ELSE "None" ELSE "None"
FinishAccess ==
    LET a == s.access
        mid == [a EXCEPT !.step="7.2.2"]
        skipped == [mid EXCEPT !.midDone=TRUE]
        check == [skipped EXCEPT !.step="7.2.3"]
        noSteal == [check EXCEPT !.stealDone=TRUE]
        last == [noSteal EXCEPT !.step="7.2.4"]
        complete == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [complete EXCEPT !.returned=TRUE]
        b == CurrentBreach
        drained == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0, !.selectedSource="None", !.currentAccessId=0]
        repeat == [drained EXCEPT !.step="7.5.6"]
        ready == [repeat EXCEPT !.step="7.5.4"]
    IN /\ AdvanceAccessStep7(a,mid,s.objects,TRUE,TRUE)
       /\ s.objects[a.object].kind="Operation"
       /\ DeclineMidAccess7(mid,skipped,s.objects,{},FALSE,FALSE,TRUE)
       /\ AdvanceAccessStep7(skipped,check,s.objects,TRUE,TRUE)
       /\ ResolveAccessSteal7(check,noSteal,s.objects,FALSE,FALSE,TRUE,TRUE,FALSE,FALSE)
       /\ AdvanceAccessStep7(noSteal,last,s.objects,TRUE,TRUE)
       /\ CompleteNormalAccess7(last,complete,s.objects,TRUE,{AccessEndEvent7(last)})
       /\ ReturnAccessToCaller7(complete,returned,TRUE,BreachAccessCaller7(b))
       /\ FinishBreachAccessInstruction7(b,drained,returned.returned)
       /\ AdvanceBreachStep7(drained,repeat,TRUE,TRUE)
       /\ AdvanceBreachStep7(repeat,ready,TRUE,TRUE)
       /\ s'=[s EXCEPT !.stage="Menu", !.frames[b.id]=ready, !.access=returned]

CloseBreach ==
    LET b == CurrentBreach
        last == [b EXCEPT !.step="7.5.7"]
        done == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        caller == IF b.id=FirstBreach THEN ShiroCaller ELSE RulesCaller
        returned == [done EXCEPT !.returned=TRUE]
        envelope == DrawInsert(s.frames,b.id,returned)
    IN /\ Offer(Runner)={}
       /\ IF RecoveredCandidates.central={} THEN
                SkipBreachSelection7(b,last,s.memory,s.objects,s.deck,RunProhibited,FALSE,TRUE)
          ELSE /\ b.id=SecondBreach /\ ~s.promote /\ b.choices= <<>>
               /\ b.active /\ b.step="7.5.4" /\ ~b.selectionPending /\ b.currentAccessId=0
               /\ CandidateInputsValid7(b,s.memory,s.objects,s.deck)
               /\ PrimeMenu.roots \cup PrimeMenu.central={}
       /\ CompleteNormalBreach7(last,done,TRUE,{BreachEndEvent7(last)})
       /\ ReturnBreachToCaller7(done,returned,TRUE,caller)
       /\ IF b.id=FirstBreach THEN
             LET resolved == ResolveSub(s.encounter)
             IN /\ ResolveEncounterSub6(s.encounter,resolved,ShiroSub,returned.returned)
                /\ s'=[s EXCEPT !.stage="Subroutine", !.frames=envelope, !.current=0,
                            !.encounter=resolved, !.encounterReturn= <<s.run.phaseId,s.encounter.id,b.id,caller>>]
          ELSE
             LET f == [OpenSuccess6(s.run) EXCEPT !.declarationProcessed=TRUE, !.breachChosen=TRUE]
                 finished == [f EXCEPT !.breachFinished=TRUE]
                 closing == [finished EXCEPT !.run.step="6.9.5c"]
                 next == [closing EXCEPT !.run=[AtPhase(@,"RunEnds","6.9.6a") EXCEPT !.ending=TRUE]]
             IN /\ FinishRulesBreachInstruction6(f,finished,returned.returned)
                /\ CompleteSuccessRunView6(closing,next,next.run.phaseId,TRUE)
                /\ s'=[s EXCEPT !.stage="RunEnd", !.frames=envelope, !.current=0, !.run=next.run]

CompleteRun ==
    LET r == s.run
        f == OpenRunEnd6([run |-> r,phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId}],<<>>)
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        declare == [funded EXCEPT !.run.step="6.9.6c"]
        result == [declare EXCEPT !.resultDeclared=TRUE, !.run.unsuccessful=ShouldDeclareUnsuccessful6(r,Servers)]
        close == [result EXCEPT !.run.step="6.9.6d"]
        done == [close EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        events == {[tag |-> "RunEnds",runId |-> r.id],RunPhaseEndEvent6(r)}
        unsuccess == IF r.reachedSuccess THEN {} ELSE {[tag |-> "UnsuccessfulRun",runId |-> r.id,server |-> RD]}
        children == \A id \in DOMAIN s.frames : s.frames[id].returned
    IN /\ FinishRunEndWindows6(f,windows)
       /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(declare,result,Servers,unsuccess)
       /\ CompleteRun6(close,done,children,events,{r.id})
       /\ s'=[s EXCEPT !.stage=IF r.successful THEN "Mike" ELSE "ReturnRun",
                    !.run=done.run, !.runReturn=done, !.runEndEvents=events]

MikeOptions ==
    IF s.stage="Mike" /\ s.run.complete /\ s.run.successful /\ s.run.attacked=RD /\ s.mike="Pending" /\
       [tag |-> "RunEnds",runId |-> s.run.id] \in s.runEndEvents /\
       s.objects[Mike].installed /\ s.objects[Mike].face="Up"
    THEN {"Gain","Decline"} ELSE {}
UseMike ==
    \E choice \in MikeOptions :
       s'=[s EXCEPT !.stage="ReturnRun", !.mike=choice,
             !.runnerCredits=IF choice="Gain" THEN @+Cardinality(ActualAccessesInRun7(s.history,RunId)) ELSE @]
ReturnRun ==
    LET f == s.runReturn
        done == [f EXCEPT !.returned=TRUE]
        effect == [s.action EXCEPT !.status="Effects", !.nested="None"]
        completed == [effect EXCEPT !.status="Complete"]
    IN /\ ReturnRunToCaller6(f,done,~s.run.successful \/ s.mike \in {"Gain","Decline"},ActionCaller)
       /\ ActionNestedReturn5(s.action,effect,RunScope,done.returned)
       /\ ActionComplete5(effect,completed,TRUE)
       /\ s'=[s EXCEPT !.stage="Done", !.runReturn=done, !.action=completed]

Move ==
    CASE s.stage="Action" -> NewRunAction
      [] s.stage="ActionCost" -> RunAfterCost
      [] s.stage="Initiation" -> Initiate
      [] s.stage="Approach" -> Approach
      [] s.stage="OpenEncounter" -> BeginEncounter
      [] s.stage="EncounterPaid" -> EncounterPaid
      [] s.stage="Subroutine" -> Subroutine
      [] s.stage="Arrange" -> ReturnArrangement
      [] s.stage="ShiroChoice" -> PayShiro \/ OpenShiroBreach
      [] s.stage="Seidr" -> DeclineSeidr \/ PlaceSeidr
      [] s.stage="ResolveHudson" -> ResolveHudsonOption
      [] s.stage="Movement" -> BeginMovement
      [] s.stage="MoveChoice" -> Continue \/ JackOut
      [] s.stage="Success" -> OpenRulesBreach
      [] s.stage="Publish" -> Publish
      [] s.stage="Menu" -> SelectDeckCard \/ CloseBreach
      [] s.stage="BeginAccess" -> BeginAccess
      [] s.stage="Access" -> FinishAccess
      [] s.stage="RunEnd" -> CompleteRun
      [] s.stage="Mike" -> UseMike
      [] s.stage="ReturnRun" -> ReturnRun
      [] OTHER -> FALSE
Next == Move \/ (s.stage="Done" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Inventory ==
    /\ {s.objects[id].card : id \in DOMAIN s.objects}=Cards
    /\ Cardinality(DOMAIN s.objects)=Cardinality(Cards)
    /\ DOMAIN s.objects \subseteq s.used
    /\ DeckOrderValid7(s.objects,s.deck)
    /\ SetupRange(s.archive)=CorpZoneCards7(s.objects,"CorpDiscard")
    /\ DOMAIN s.aside=CorpZoneCards7(s.objects,"SetAside")
    /\ PositionLayoutValid6(Layout,ProtectingIceForPositions6(s.objects))
    /\ (s.moved#0 => /\ ArchiveCard \notin DOMAIN s.objects /\ Head(s.deck)=s.moved
                    /\ s.objects[s.moved].card=ArchiveCard /\ s.seenFirst#s.moved)
    /\ (s.seenFirst#0 => s.seenFirst \in SetupRange(s.deck))
    /\ \A id \in DOMAIN s.history : s.history[id].object \in SetupRange(s.deck)
    /\ s.clicks=4-(IF s.stage="Action" THEN 0 ELSE 1)-Len(s.clickEvents)
    /\ s.credits=(IF s.paidShiro THEN 0 ELSE 1)

Timing ==
    /\ (s.seenFirst#0 => /\ s.firstMenu={s.seenFirst}
                        /\ ActualAccessesInBreach7(s.history,FirstBreach)={FirstBreach+100})
    /\ (s.encounterReturn# <<>> =>
          /\ s.encounterReturn[1]=s.encounterReturn[2] /\ s.encounterReturn[3]=FirstBreach
          /\ s.frames[FirstBreach].caller=ShiroCaller /\ s.frames[FirstBreach].returned
          /\ s.frames[FirstBreach].encounterAncestors={s.encounterReturn[2]})
    /\ (s.secondEntered => /\ s.frames[SecondBreach].caller=RulesCaller
                           /\ s.frames[SecondBreach].encounterAncestors={}
                           /\ (IF s.paidShiro THEN TRUE ELSE s.frames[FirstBreach].returned))
    /\ (s.stage="Menu" /\ s.current=SecondBreach /\ CurrentBreach.choices= <<>> =>
           /\ ActualAccessesInBreach7(s.history,SecondBreach)={}
           /\ PrimeMenu.central=s.secondMenu /\ s.secondMenu=ExpectedSecond)
    /\ (s.stage="Done" =>
           /\ s.runReturn.returned /\ s.action.status="Complete" /\ s.action.key=RunAction
           /\ \A id \in DOMAIN s.frames : s.frames[id].returned)
    /\ (s.stage="Done" /\ s.run.successful =>
           /\ s.secondEntered /\ Len(s.passes)=2 /\ s.passes[1].toIce=Shiro /\ s.passes[2].toIce=Hudson
           /\ s.restricted=(Len(s.clickEvents)<2)
           /\ IF s.secondMenu={}
              THEN ActualAccessesInBreach7(s.history,SecondBreach)={}
              ELSE /\ ActualAccessesInBreach7(s.history,SecondBreach)={SecondBreach+100}
                   /\ {s.history[SecondBreach+100].object}=s.secondMenu)

RunnerObserve ==
    [menu |-> Offer(Runner) \cup MoveOptions \cup MikeOptions,
     canPayHudson |-> HudsonBreaks#{}, breakTargets |-> HudsonTargets(Runner), current |-> AccessFace(Runner), previouslySeen |-> s.shown,
     firstKnownArchivesMove |-> IF s.placement="Inserted" THEN Names[ArchiveCard] ELSE "None",
     pool |-> s.runnerCredits]
CorpObserve ==
    [menu |-> ShiroOptions \cup SeidrChoices, arrangement |-> ArrangementHandles(Corp),
     current |-> AccessFace(Corp), runnerPool |-> s.runnerCredits]
Privacy ==
    /\ CorpObserve.current="None" /\ Offer(Corp)={}
    /\ ArrangementHandles(Runner)={} /\ HudsonTargets(Corp)={}
    /\ (s.stage="Access" =>
          /\ RunnerObserve.current=Names[s.objects[s.access.object].card]
          /\ AccessViewers7(s.access,s.objects,{},FALSE)={Runner})
    /\ (s.stage="Menu" => RunnerObserve.menu \subseteq {"NextDeckCard"})
    /\ ~("NextDeckCard" \in CorpObserve.menu)
    /\ (s.mike="Gain" => s.runnerCredits=5+Cardinality(DOMAIN s.history))
    /\ (s.mike#"Gain" => s.runnerCredits=5)

EndSuccess == s.stage="Done" /\ s.run.successful
RestrictedInsertion == EndSuccess /\ s.seenFirst#0 /\ s.restricted /\ s.placement="Inserted"
RestrictedDecline == EndSuccess /\ s.seenFirst#0 /\ s.restricted /\ s.placement="Declined"
OriginalPair == IF s.seenFirst=0 THEN FALSE ELSE s.objects[s.seenFirst].card=1
NoCapStrictWitness == ~(RestrictedInsertion /\ OriginalPair /\ ~s.repeatAllowed /\ ~s.promote /\ s.secondMenu={} /\ s.runnerCredits=6)
NoCapPromotedWitness == ~(RestrictedInsertion /\ OriginalPair /\ ~s.repeatAllowed /\ s.promote /\ s.secondMenu={} /\ s.runnerCredits=6)
NoRepeatStrictWitness == ~(RestrictedInsertion /\ OriginalPair /\ s.repeatAllowed /\ ~s.promote /\ s.secondMenu={} /\ s.runnerCredits=6)
NoRepeatPromotedWitness == ~(RestrictedInsertion /\ OriginalPair /\ s.repeatAllowed /\ s.promote /\ s.secondMenu={s.seenFirst} /\ s.runnerCredits=7)
NoRepeatOnTopWitness == ~(RestrictedDecline /\ OriginalPair /\ s.repeatAllowed /\ s.secondMenu={s.seenFirst})
NoCapOnTopWitness == ~(RestrictedDecline /\ OriginalPair /\ ~s.repeatAllowed /\ s.secondMenu={})
NoPublisherControlWitness == ~(EndSuccess /\ OriginalPair /\ ~s.restricted /\ s.placement="Declined" /\
                               s.secondMenu={s.seenFirst} /\ s.runnerCredits=7)
NoUnrestrictedInsertionWitness == ~(EndSuccess /\ OriginalPair /\ ~s.restricted /\ s.placement="Inserted" /\
                                     s.secondMenu={s.moved} /\ s.secondMenu#{s.seenFirst} /\ s.runnerCredits=7)
NoPaymentWitness == ~(EndSuccess /\ s.paidShiro /\ DOMAIN s.frames={SecondBreach} /\ s.runnerCredits=6)
NoJackWitness == ~(s.stage="Done" /\ s.run.jackedOut /\ Len(s.passes)=1 /\ s.seenFirst#0)
NoDeclineMikeWitness == ~(EndSuccess /\ OriginalPair /\ s.secondMenu={s.seenFirst} /\ s.mike="Decline" /\ s.runnerCredits=5)
Completed == <> (s.stage="Done")
==============================================================================
