------------------------------ MODULE StimhackMC ------------------------------
EXTENDS DrawFrameStore, Section10, Section10Cards

VARIABLE s
vars == <<s>>
LOCAL RunHarness == INSTANCE IceMovementMC WITH s <- s

Corp == "Corp"
Runner == "Runner"
RD == "R&D"
Stimhack == 10
Popup == 11
Filter == 12
Agenda == 21
Scores == 31..33
Filler == {1,2}
EventTokens == 100..108
PaidPool == {200,201}
Publicity == 203
FundToken == 220
CoreToken == 230
RunId == 30
ActionCaller == <<"Action",4,1>>
RunScope == "StimhackRun"
RunCaller(play) == <<"PlayAbility",play.id,play.object>>
PlaySubtypes == {"Run"}
BreachCaller == <<"RulesBreach",RunId>>
ActionKey == BasicActionKey5(Runner,"Play")
Empty == EmptyDrawMap
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
Layout ==
    [orders |-> [p \in DOMAIN Servers |-> IF p=RD THEN <<"Outer">> ELSE <<>>],
     slots |-> [p \in {"Outer"} |-> [server |-> RD,ice |-> Popup,reservation |-> 0,retained |-> FALSE]],
     used |-> {"Outer"}]
CardLabel(c) ==
    CASE c=Stimhack -> "stimhack" [] c=Popup -> "pop_up_window" [] c=Filter -> "feedback_filter"
      [] c=Agenda -> "hostile_takeover" [] c=31 -> "project_beale" [] c=32 -> "project_vitruvius"
      [] c=33 -> "project_atlas" [] c=1 -> "sure_gamble" [] OTHER -> "diesel"
CardKind(c) == CASE c=Popup -> "Ice" [] c=Filter -> "Hardware" [] c=Agenda \/ c \in Scores -> "Agenda"
                     [] OTHER -> "Event"
PhysicalCards(grip,victory) == {Stimhack,Popup,Filter} \cup (1..grip) \cup (IF victory THEN {Agenda} \cup Scores ELSE {})
InitialObject(c) ==
    LET z == CASE c \in {Popup,Filter} -> "Play" [] c=Agenda -> "CorpDeck" [] c \in Scores -> "RunnerScore"
                  [] OTHER -> "RunnerHand"
    IN [form |-> "Card",card |-> CardLabel(c),kind |-> CardKind(c),
        side |-> IF c=Popup \/ c=Agenda \/ c \in Scores THEN Corp ELSE Runner,
        zone |-> z,loc |-> IF c=Popup THEN "Protecting" ELSE z,
        position |-> IF c=Popup THEN "Outer" ELSE "None",
        server |-> IF c=Popup THEN RD ELSE "None",serverKind |-> IF c=Popup THEN "Central" ELSE "None",
        area |-> IF c=Popup THEN "Protecting" ELSE IF c=Filter THEN "RunnerRig" ELSE "None",
        face |-> IF z \in {"CorpDeck","RunnerHand"} THEN "None" ELSE "Up",
        installed |-> c \in {Popup,Filter}, rezzed |-> c=Popup, host |-> 0, marks |-> {}, virtual |-> FALSE,
        playCost |-> 0, playX |-> FALSE, subtypes |-> IF c=Stimhack THEN PlaySubtypes ELSE {},
        agendaPoints |-> IF c=Agenda THEN 1 ELSE IF c \in Scores THEN 2 ELSE 0]
Credit(kind,zone,host) ==
    ReplacementOverlay99(DamageCoreCounterRow104,[kind |-> "Credit",zone |-> zone,creditLocation |-> kind,host |-> host])
InitialBoard(grip,victory) ==
    [i \in PhysicalCards(grip,victory) \cup PaidPool \cup {Publicity} |->
       CASE i \in PaidPool -> Credit("RunnerPool","RunnerCredits",0)
         [] i=Publicity -> BadPublicityCounterRow106 [] OTHER -> InitialObject(i)]
Init ==
    \E grip \in 0..2, clicks \in 1..2, victory \in BOOLEAN :
      LET o == InitialBoard(grip,victory)
      IN s=[stage |-> "Action", objects |-> o, used |-> DOMAIN o,
            cards |-> {CardLabel(c) : c \in PhysicalCards(grip,victory)}, originalGrip |-> grip,
            holdClicks |-> clicks, clicks |-> clicks, corpCredits |-> 0, layout |-> Layout,
            turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
            action |-> <<>>, play |-> <<>>, run |-> NoRun6, runReturn |-> <<>>, eventObject |-> 0, heapEvent |-> 0,
            funded |-> FALSE, paymentCheckpoint |-> 0, designatedRun |-> 0, spent |-> <<>>, returnedFund |-> {}, hostedCleanup |-> {},
            approach |-> <<>>, encounter |-> <<>>, movement |-> <<>>, breach |-> <<>>, access |-> <<>>,
            accessEvents |-> {}, scoreEvent |-> <<>>, victoryCheck |-> <<>>, victoryFixture |-> victory,
            runEnd |-> {}, optionsShown |-> {}, damage |-> <<>>, damageEvents |-> {}, history |-> Empty,
            outcome |-> "Playing", cleanupCheckpoint |-> 0, cursor |-> "5.7.1f", afterAction |-> "None"]

AtStep(r,step) == [r EXCEPT !.step=step]
AtPhase(r,phase,step) ==
    [r EXCEPT !.phase=phase, !.step=step, !.phaseId=@+1, !.usedPhaseIds=@ \cup {r.phaseId+1}]
Hosted == {id \in DOMAIN s.objects \cap EventTokens : s.objects[id].host=s.eventObject}
Fund == BadPublicityFundIds106(s.objects)
Ordinary == BaseRunnerPoolIds106(s.objects)
OwnRun == DuringRun6(s.run) /\ s.run.id=s.designatedRun
HostedInPool == IF OwnRun THEN Hosted ELSE {}
Pool == Ordinary \cup HostedInPool
GroupFor(id) == IF id \in Fund THEN "Fund" ELSE IF id \in HostedInPool THEN "Hosted" ELSE "Ordinary"
PhysicalPaymentOptions ==
    IF s.stage="Subroutine" /\ OwnRun THEN Pool \cup Fund ELSE {}
PaymentMenu(viewer) ==
    IF viewer=Runner /\ s.stage="Subroutine" THEN {"Decline"} \cup {GroupFor(id) : id \in PhysicalPaymentOptions} ELSE {}

StartAction ==
    LET a == NewAction5(1,Runner,ActionKey)
    IN /\ Stimhack \in DamageGrip104(s.objects) /\ s.clicks>0
       /\ BasicCardTarget5(Runner,"Play",s.objects[Stimhack].kind,"Grip",FALSE)
       /\ ActionStart5(s.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,ActionKey,a)
       /\ s'=[s EXCEPT !.stage="Play", !.clicks=@-1, !.action=a]

PlayStimhack ==
    LET f == OpenPlay8(10,Stimhack,Runner,ActionCaller)
        id == 40
        objects == DrawInsert(DrawRemove(s.objects,{Stimhack}),id,PlayedPlacementRow8(s.objects[Stimhack],TRUE))
        begun == [f EXCEPT !.object=id, !.stage="8.6.7b", !.kind="Event", !.subtypes=PlaySubtypes]
        tx == [id |-> 501, procedureId |-> f.id, object |-> id, allPaid |-> TRUE,
               basePart |-> PlayInherentPart8(objects[id],0),playCostIgnored |-> FALSE,
               paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [begun EXCEPT !.stage="CostBarrier", !.transaction=tx.id, !.checkpointRequired=TRUE]
        reached == [paid EXCEPT !.stage="8.6.7c"]
        active == [reached EXCEPT !.stage="8.6.7d", !.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        resolving == [met EXCEPT !.stage="8.6.7f"]
        a == [s.action EXCEPT !.status="Effects"]
    IN /\ ActionEffectsBegin5(s.action,a,TRUE)
       /\ BeginPlay8(f,begun,s.objects,objects,id,s.used,TRUE)
       /\ tx.basePart.exists /\ tx.basePart.amount=0
       /\ PayPlayStep8(begun,paid,objects,tx,FALSE,0,TRUE)
       /\ DrainPlayCostBarrier8(paid,reached,tx.id,502,TRUE)
       /\ ActivatePlayedCard8(reached,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,resolving,503,TRUE)
       /\ s'=[s EXCEPT !.stage="Host", !.objects=objects, !.used=@ \cup {id},
                     !.eventObject=id, !.play=resolving, !.action=a]

HostCredits ==
    LET credits == [id \in EventTokens |-> Credit("HostedEvent","Play",s.eventObject)]
        objects == ReplacementOverlay99(s.objects,credits)
    IN /\ PlayEffectiveCardActivity8(s.play,s.eventObject,s.objects[s.eventObject],FALSE)
       /\ BankMintProjection4(s.objects,objects,credits,9,"Credit",s.used,[kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
       /\ s'=[s EXCEPT !.stage="ChooseServer", !.objects=objects, !.used=@ \cup EventTokens]

RunTargetOptions == {server \in DOMAIN Servers : ServerRunTargetGate4(Runner,Servers,server,TRUE)}
RunByEvent ==
    LET a == [s.action EXCEPT !.status="Nested", !.nested=RunScope]
    IN /\ RD \in RunTargetOptions /\ s.run.id=0 /\ Cardinality(Hosted)=9
       /\ ActionNestedBegin5(s.action,a,RunScope)
       /\ s'=[s EXCEPT !.stage="Initiation", !.action=a,
                     !.run=OpenRun6(RunId,1,RunCaller(s.play)), !.designatedRun=RunId]

Initiate ==
    LET f == OpenInitiation6(s.run)
        announced == [f EXCEPT !.run.attacked=RD, !.announced=TRUE, !.costsPaid=TRUE]
        pub == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [pub EXCEPT !.badPubAdded=TRUE]
        added == [i \in {FundToken} |-> BadPublicityFundRow106]
        objects == ReplacementOverlay99(s.objects,added)
        world == [run |-> pub.run,objects |-> s.objects,id |-> 506,outcome |-> "Playing"]
        e == [tag |-> "BadPublicityFundLoaded",runId |-> RunId,source |-> RuleAbilitySource9("10.6.3a"),
              snapshotId |-> world.id,added |-> {FundToken},amount |-> 1]
        start == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [start EXCEPT !.run.formalBegun=TRUE]
        locate == AtStep(begun.run,"6.9.1d")
        outer == [locate EXCEPT !.position="Outer"]
        done == AtStep(outer,"6.9.1f")
        next == AtPhase(done,"Approach","6.9.2a")
    IN /\ AnnounceRunServer6(f,announced,RD,Servers,TRUE,TRUE,
                  {[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> RD]})
       /\ GrantBadPublicityFund106(pub,funded,world,objects,Empty,CardFacts10,added,s.used,{e})
       /\ FormalRunBegin6(start,begun,{RunBeginEvent6(start.run)})
       /\ SetInitialRunnerPosition6(locate,outer,Layout,"6.9.1d")
       /\ RunHarness!QuietPaid(AtStep(outer,"6.9.1e"),OpenApproach6(outer),101)
       /\ CompleteInitiationRunView6(done,next,Layout,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="Approach", !.run=next, !.objects=objects, !.used=@ \cup {FundToken}, !.funded=TRUE]

Approach ==
    LET r == s.run
        f == OpenApproach6(r)
        a == [f EXCEPT !.begun=TRUE]
        e == [tag |-> "ApproachIce",ice |-> Popup,phaseId |-> r.phaseId,runId |-> r.id]
        done == AtStep(r,"6.9.2c")
        next == AtPhase(done,"Encounter","6.9.3a")
    IN /\ BeginApproach6(r,f,a,Layout,{e})
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.2b"),a,102)
       /\ CompleteApproachRunView6(done,next,a,Layout,{Popup},next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="BeginEncounter", !.run=next, !.approach=a]

BeginEncounter ==
    LET r == s.run
        f == OpenEncounter6(r.phaseId,Popup,RunId,FALSE,<<"Run",RunId>>,<<701>>)
        begun == [f EXCEPT !.stage="BeginReactions"]
        paid == [begun EXCEPT !.stage="Paid", !.paidReached=TRUE]
        ready == [paid EXCEPT !.stage="Subroutines"]
        e == [tag |-> "EncounterIce",encounterId |-> f.id,ice |-> Popup,runId |-> RunId]
    IN /\ BeginEncounter6(f,begun,s.objects[Popup].rezzed,{e})
       /\ BeginEncounterPaid6(begun,paid,TRUE,{})
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.3b"),s.approach,103)
       /\ CloseEncounterPaid6(paid,ready,TRUE)
       /\ s'=[s EXCEPT !.stage="Subroutine", !.corpCredits=@+1, !.encounter=ready, !.run.step="6.9.3d",
                      !.optionsShown={GroupFor(id) : id \in Pool \cup Fund}]

PayPopup ==
    \E id \in PhysicalPaymentOptions :
       LET source == GroupFor(id)
           o == DrawRemove(s.objects,{id})
           payment == [instruction |-> <<"Subroutine",s.encounter.id,701>>,source |-> source,
                       counter |-> id,amount |-> 1,beforePool |-> Cardinality(Pool),
                       afterPool |-> Cardinality(Pool \ {id}),beforeFund |-> Cardinality(Fund),
                       afterFund |-> Cardinality(Fund \ {id}),beforeHosted |-> Cardinality(Hosted),
                       afterHosted |-> Cardinality(Hosted \ {id})]
       IN /\ source \in PaymentMenu(Runner) /\ s.encounter.ice=Popup
          /\ BankSpendReturn4(s.objects,o,{id},TRUE)
          /\ s'=[s EXCEPT !.objects=o, !.spent=Append(@,payment), !.stage="PopupCost"]

CompletePaidPopup ==
    LET tx == s.spent[1]
        resolved == [s.encounter EXCEPT !.resolved=@ \cup {701}]
        done == [resolved EXCEPT !.stage="Complete"]
        old == AtStep(s.run,"6.9.3e")
        next == AtPhase(old,"Movement","6.9.4a")
    IN /\ tx.instruction= <<"Subroutine",s.encounter.id,701>>
       /\ tx.afterPool=Cardinality(Pool) /\ tx.afterFund=Cardinality(Fund)
       /\ tx.afterHosted=Cardinality(Hosted)
       /\ ResolveEncounterSub6(s.encounter,resolved,701,TRUE)
       /\ CompleteEncounter6(resolved,done,TRUE)
       /\ CompleteOrdinaryEncounterRunView6(old,next,done,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.encounter=done, !.run=next, !.stage="Movement", !.paymentCheckpoint=702]

EndControl(r,encounter) ==
    [run |-> r,phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId},encounter |-> encounter,
     accesses |-> Empty, breaches |-> Empty, abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
     windowCleanupDue |-> FALSE,onlyWindowCleanup |-> FALSE,phaseStepsSkipped |-> FALSE,
     redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE]
DeclinePopup ==
    LET r == s.run
        e == [s.encounter EXCEPT !.resolved=@ \cup {701}]
        c == EndControl(r,e.id)
        after == EndRunOutcome6(c,r.phaseId+1)
    IN /\ "Decline" \in PaymentMenu(Runner)
       /\ ResolveEncounterSub6(s.encounter,e,701,TRUE)
       /\ EndTheRun6(c,after,r.phaseId+1,TRUE,EndRunEffectEvents6(c))
       /\ e.id \in after.abortedEncounters
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=after.run,
                    !.encounter=[e EXCEPT !.aborted=TRUE, !.stage="Complete"]]

Movement ==
    LET r == s.run
        f == OpenMovement6(r,"Encounter",Popup,s.encounter.id,TRUE)
        m == [f EXCEPT !.begun=TRUE, !.passedIce=Popup, !.passedAll=TRUE]
    IN /\ BeginMovement6(r,f,m,Layout,MovementPassEvents6(r,Layout))
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.4b"),s.approach,104)
       /\ s'=[s EXCEPT !.stage="JackChoice", !.run.step="6.9.4c", !.movement=m]
MoveMenu(viewer) == IF viewer=Runner /\ s.stage="JackChoice" THEN {"Continue","JackOut"} ELSE {}
JackOut ==
    LET c == EndControl(s.run,0)
        new == s.run.phaseId+1
        ended == [EndRunOutcome6(c,new) EXCEPT !.run.jackedOut=TRUE]
    IN /\ "JackOut" \in MoveMenu(Runner)
       /\ MovementJackOut6(c,ended,s.movement,Layout,Layout,new,TRUE,TRUE,TRUE,EndRunEffectEvents6(c))
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=ended.run]
ContinueRun ==
    LET r == s.run
        m == s.movement
        declined == [m EXCEPT !.declined=TRUE]
        entering == AtStep(r,"6.9.4d")
        placed == [entering EXCEPT !.position="None"]
        moved == [declined EXCEPT !.advanced=TRUE]
        reached == [moved EXCEPT !.approachedServer=TRUE]
        done == AtStep(placed,"6.9.4h")
        next == [AtPhase(done,"Success","6.9.5a") EXCEPT !.reachedSuccess=TRUE]
    IN /\ "Continue" \in MoveMenu(Runner)
       /\ DeclineMovementJackOut6(r,m,declined,TRUE)
       /\ AdvanceMovement6(entering,placed,declined,moved,Layout,Layout)
       /\ RunHarness!QuietPaid(AtStep(placed,"6.9.4e"),s.approach,105)
       /\ ApproachServer6(AtStep(placed,"6.9.4g"),moved,reached,
                 {[tag |-> "ApproachServer",runId |-> RunId,phaseId |-> r.phaseId,server |-> RD]})
       /\ CompleteMovementRunView6(done,next,reached,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="Success", !.run=next, !.movement=reached]

OpenBreach ==
    LET f == OpenSuccess6(s.run)
        success == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        request == [success EXCEPT !.run.step="6.9.5b"]
        chosen == [request EXCEPT !.breachChosen=TRUE]
        directive == [kind |-> "Breach",choice |-> "Breach",runId |-> RunId,server |-> RD,origin |-> "RulesRunBreach"]
        b == OpenBreach7(800,RD,RD,RunId,directive.origin,BreachCaller,{},BreachPolicy7("Normal",0))
        begun == [b EXCEPT !.active=TRUE, !.beginMet=TRUE]
        memory == OpenCandidateMemory7(begun,s.objects)
        prep == [begun EXCEPT !.step="7.5.2"]
        limit == [prep EXCEPT !.step="7.5.3"]
        frozen == [limit EXCEPT !.limitSet=TRUE]
        ready == [frozen EXCEPT !.step="7.5.4"]
    IN /\ DeclareSuccessfulRun6(f,success,TRUE,{[tag |-> "SuccessfulRun",runId |-> RunId,server |-> RD]})
       /\ ChooseRulesBreach6(request,chosen,"Breach",{"Breach"},TRUE,directive)
       /\ BeginBreachWithCandidates7(b,begun,memory,s.objects,0,DOMAIN Servers,TRUE,TRUE,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(begun,prep,TRUE,TRUE) /\ AdvanceBreachStep7(prep,limit,TRUE,TRUE)
       /\ FreezeBreachLimit7(limit,frozen,TRUE) /\ AdvanceBreachStep7(frozen,ready,TRUE,TRUE)
       /\ s'=[s EXCEPT !.stage="Breach", !.run=chosen.run, !.breach=ready]

Deck == IF Agenda \in DOMAIN s.objects THEN <<Agenda>> ELSE <<>>
CandidateMemory == OpenCandidateMemory7(s.breach,s.objects)
Candidates == BreachCandidates7(s.breach,CandidateMemory,s.objects,Deck,{})
DeckMenu(viewer) == IF viewer=Runner /\ s.stage="Breach" THEN
                       IF Candidates.central#{} THEN {"NextDeckCard"} ELSE {} ELSE {}
CloseEmptyBreach ==
    LET b == s.breach
        last == [b EXCEPT !.step="7.5.7"]
        ended == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
        f == [OpenSuccess6(s.run) EXCEPT !.declarationProcessed=TRUE, !.breachChosen=TRUE]
        confirmed == [f EXCEPT !.breachFinished=TRUE]
        finishing == [confirmed EXCEPT !.run.step="6.9.5c"]
        next == [finishing EXCEPT !.run=[AtPhase(@,"RunEnds","6.9.6a") EXCEPT !.ending=TRUE]]
    IN /\ DeckMenu(Runner)={}
       /\ SkipBreachSelection7(b,last,CandidateMemory,s.objects,Deck,{},FALSE,TRUE)
       /\ CompleteNormalBreach7(last,ended,TRUE,{BreachEndEvent7(last)})
       /\ ReturnBreachToCaller7(ended,returned,TRUE,BreachCaller)
       /\ FinishRulesBreachInstruction6(f,confirmed,returned.returned)
       /\ CompleteSuccessRunView6(finishing,next,next.run.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=next.run, !.breach=returned]

ChooseDeck ==
    \E handle \in DeckMenu(Runner) :
       LET b == s.breach
           id == CHOOSE i \in Candidates.central : TRUE
           picked == [b EXCEPT !.choices=Append(@,[object |-> id,source |-> "Central",chooser |-> Runner]),
                              !.selectionPending=TRUE, !.selectedObject=id, !.selectedSource="Central"]
           ready == [picked EXCEPT !.step="7.5.5"]
           a == OpenAccess7(810,id,s.objects[id],RunId,b.id,BreachAccessCaller7(b),{})
           begun == [a EXCEPT !.active=TRUE, !.beginMet=TRUE]
           event == AccessBeginEvent7(a)
           attached == [ready EXCEPT !.currentAccessId=a.id, !.usedAccessIds=@ \cup {a.id}]
       IN /\ handle="NextDeckCard" /\ id=Agenda
          /\ ChooseSpecificBreachCard7(b,picked,id,Candidates) /\ AdvanceBreachSelection7(picked,ready,TRUE)
          /\ BeginAccess7(a,begun,s.objects,TRUE,TRUE,TRUE,{event})
          /\ AttachChosenAccess7(ready,attached,begun,event)
          /\ s'=[s EXCEPT !.stage="Access", !.breach=attached, !.access=begun, !.accessEvents={event}]

Steal ==
    LET a == s.access
        o == s.objects[a.object]
        mid == [a EXCEPT !.step="7.2.2"]
        skipped == [mid EXCEPT !.midDone=TRUE]
        decision == [skipped EXCEPT !.step="7.2.3"]
        taking == [decision EXCEPT !.stealResolving=TRUE]
        fresh == FreshDrawMap(s.used,{a.object})
        id == fresh[a.object]
        objects == DrawObjectBatch(s,{a.object},fresh,"RunnerScore","Up")
        ended == [taking EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Moved"]
        cp == NewCheckpoint103(820,<<"Steal",a.id>>,821,{TimingRef9("Run",RunId),TimingRef9("Breach",a.breachId)})
        event == [tag |-> "AgendaStolen",actor |-> Runner,formerObject |-> a.object,
                   object |-> id,card |-> o.card,accessId |-> a.id,turnId |-> s.turn.id]
    IN /\ AdvanceAccessStep7(a,mid,s.objects,TRUE,TRUE)
       /\ DeclineMidAccess7(mid,skipped,s.objects,{},FALSE,FALSE,TRUE)
       /\ AdvanceAccessStep7(skipped,decision,s.objects,TRUE,TRUE)
       /\ ResolveAccessSteal7(decision,taking,s.objects,FALSE,FALSE,TRUE,TRUE,TRUE,TRUE)
       /\ CardBatchTransfer8(s.objects,objects,{a.object},fresh,s.used,"RunnerScore","Up",[j \in {a.object} |-> "RunnerScore"])
       /\ NormalScoreStealPost4(objects[id],Runner,"Stolen",TRUE)
       /\ AccessMovementOutcome7(taking,ended,objects,TRUE,{AccessEndEvent7(taking)})
       /\ s'=[s EXCEPT !.stage="VictoryCheckpoint", !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh),
                    !.access=ended, !.scoreEvent=event, !.victoryCheck=cp]

Points == [id \in DOMAIN s.objects |-> s.objects[id].agendaPoints]
CheckVictory ==
    LET cp == s.victoryCheck
        recognized == [cp EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1a"}, !.point="10.3.1b"]
        ready == [recognized EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1b"}, !.point="10.3.1c"]
        outcome == CheckpointAgendaOutcome103(s.objects,Points)
        done == [ready EXCEPT !.outcome=outcome, !.phase="Terminal", !.point="GameEnded"]
    IN /\ outcome=Runner
       /\ CheckpointStageAdvance103(cp,recognized,"10.3.1a",cp.snapshotId)
       /\ CheckpointStageAdvance103(recognized,ready,"10.3.1b",cp.snapshotId)
       /\ CheckpointVictory103(ready,done,s.objects,Points,cp.snapshotId)
       /\ s'=[s EXCEPT !.stage="Victory", !.outcome=Runner, !.victoryCheck=done]

CloseEndWindows ==
    LET r == s.run
        frame == OpenRunEnd6([run |-> r,phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId}],<<>>)
        quiet == [frame EXCEPT !.windowsDone=TRUE]
        fund == [quiet EXCEPT !.run.step="6.9.6b"]
    IN /\ FinishRunEndWindows6(frame,quiet)
       /\ s'=[s EXCEPT !.run=fund.run, !.runReturn=fund, !.stage="ReturnFund"]

ReturnFund ==
    LET before == s.runReturn
        done == [before EXCEPT !.fundReturned=TRUE]
        world == [run |-> before.run,objects |-> s.objects,outcome |-> "Playing"]
        objects == DrawRemove(s.objects,Fund)
    IN /\ ReturnBadPublicityFund106(before,done,world,objects,Empty,s.used,Empty,Empty,{},901,s.history,s.history,{})
       /\ s'=[s EXCEPT !.stage="RunResult", !.objects=objects, !.returnedFund=Fund,
                     !.run=AtStep(done.run,"6.9.6c"), !.runReturn=[done EXCEPT !.run.step="6.9.6c"]]

RunResult ==
    LET f == s.runReturn
        unsuccessful == ShouldDeclareUnsuccessful6(f.run,Servers)
        done == [f EXCEPT !.resultDeclared=TRUE, !.run.unsuccessful=unsuccessful]
        events == IF unsuccessful THEN {[tag |-> "UnsuccessfulRun",runId |-> RunId,server |-> RD]} ELSE {}
    IN /\ DeclareUnsuccessfulRun6(f,done,Servers,events)
       /\ s'=[s EXCEPT !.stage="CompleteRun", !.run=AtStep(done.run,"6.9.6d"),
                     !.runReturn=[done EXCEPT !.run.step="6.9.6d"]]

CompleteRun ==
    LET f == s.runReturn
        r == f.run
        done == [f EXCEPT !.run.complete=TRUE, !.phaseEndedIds=@ \cup {r.phaseId}]
        events == {[tag |-> "RunEnds",runId |-> r.id],RunPhaseEndEvent6(r)}
    IN /\ CompleteRun6(f,done,IF r.successful THEN s.breach.returned ELSE TRUE,events,{RunId})
       /\ s.run.id=s.designatedRun /\ s.eventObject \in DOMAIN s.objects
       /\ PlayEffectiveCardActivity8(s.play,s.eventObject,s.objects[s.eventObject],FALSE)
       /\ s'=[s EXCEPT !.stage="DamageImminent", !.run=done.run, !.runReturn=done, !.runEnd=events]

DamageEffects ==
    [i \in {1} |-> [id |-> i,kind |-> "Damage",value |-> 1,damageType |-> "Core",
      actor |-> Runner,damageVerb |-> "Suffer",lineage |-> 1,baseController |-> Runner,
      targeted |-> FALSE,targetCard |-> 0,server |-> RD,baseOrigin |-> ObjectAbilitySource9(s.eventObject),
      sourceCard |-> "stimhack",sourceSHA |-> CardFacts10["stimhack"].sourceSHA,preventable |-> FALSE]]
Reference == [source |-> DamageEffects[1].baseOrigin, revision |-> 0]
World == [id |-> 910,turn |-> s.turn,objects |-> s.objects,outcome |-> s.outcome]
Context == [id |-> 911,imminenceId |-> 912,phase |-> "Resolving",currentRef |-> Reference,
            currentWorld |-> World.id,templates |-> DamageEffects,state |-> [effects |-> DamageEffects],
            actualEffects |-> ActualExpectedEffects99(DamageEffects)]
Packet ==
    [key |-> DamagePacketKey104(Context,1),contextId |-> Context.id,imminenceId |-> Context.imminenceId,
     effectId |-> 1,reference |-> Reference,snapshotId |-> World.id,turnId |-> s.turn.id,
     source |-> ObjectAbilitySource9(s.eventObject),sourceCard |-> "stimhack",
     sourceSHA |-> CardFacts10["stimhack"].sourceSHA,verb |-> "Suffer",responsible |-> Runner,damageType |-> "Core",amount |-> 1]
PreventionMenu(viewer) ==
    IF s.stage="DamageImminent" /\ viewer=Runner /\ s.objects[Filter].installed
       /\ ExpectedEffectPreventable99(DamageEffects,1)
    THEN {"TrashFeedbackFilter"} ELSE {}

BeginDamage ==
    LET grip == DamageGrip104(s.objects)
        fatal == Cardinality(grip)=0
        outcome == IF fatal THEN Corp ELSE "Playing"
        frame == [packet |-> Packet,beforeObjects |-> s.objects,grip |-> grip,selected |-> {},
                   selectionOrder |-> <<>>,selections |-> <<>>, policy |-> [id |-> 0],
                   phase |-> IF fatal THEN "Flatlined" ELSE "Selecting",outcome |-> outcome,
                   completion |-> [batchId |-> 0],finalObjects |-> Empty]
    IN /\ s.run.complete /\ [tag |-> "RunEnds",runId |-> s.designatedRun] \in s.runEnd
       /\ PlayEffectiveCardActivity8(s.play,s.eventObject,s.objects[s.eventObject],FALSE)
       /\ BeginDamage104(Context,Reference,World,1,CardFacts10,Packet,frame,{},outcome,{})
       /\ s'=[s EXCEPT !.stage=IF fatal THEN "Flatline" ELSE "SelectDamage",
                      !.outcome=outcome, !.damage=frame]

SelectDamage ==
    LET f == s.damage
        p == f.packet
    IN \E selected \in RandomDamageChoices104(f.grip,p.amount) :
        LET receipt == [tag |-> "ActualRandomDamageSelection",packet |-> p.key,reference |-> p.reference,
                         population |-> f.grip,amount |-> p.amount,selected |-> selected,actor |-> p.responsible]
            ready == [f EXCEPT !.selected=selected, !.selections= <<receipt>>, !.phase="ReadyToTrash"]
        IN /\ SelectDamageRandomBatch104(f,ready,s.objects,selected,p.responsible,receipt)
           /\ s'=[s EXCEPT !.stage="TrashDamage", !.damage=ready]

TrashDamage ==
    LET f == s.damage
        chosen == f.selected
        fresh == FreshDrawMap(s.used,chosen)
        saved == DamageOwnerMoveMap104(s.objects,chosen,fresh,Runner)
        core == [id \in {CoreToken} |-> DamageCoreCounterRow104]
        objects == ReplacementOverlay99(saved,core)
        owners == [id \in s.cards |-> IF id \in {CardLabel(c) : c \in {Stimhack,Filter} \cup Filler}
                                       THEN Runner ELSE Corp]
        movement == MovementEvent8(920,"Trash",chosen)
        suffered == DamageSufferedEvent104(f,920,fresh)
        history == DrawInsert(s.history,920,movement)
        done == [f EXCEPT !.phase="Complete", !.finalObjects=objects,
                       !.completion=[batchId |-> 920,damageEvent |-> suffered,movementEvent |-> movement]]
    IN /\ ResolveDamageBatch104(f,done,s.objects,objects,fresh,s.used,owners,core,s.history,history,920,{movement,suffered})
       /\ s'=[s EXCEPT !.stage="ReturnRun", !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh) \cup {CoreToken},
                      !.damage=done, !.damageEvents={movement,suffered}, !.history=history]

ReturnRun ==
    LET f == s.runReturn
        done == [f EXCEPT !.returned=TRUE]
        a == [s.action EXCEPT !.status="Effects", !.nested="None"]
    IN /\ DamageBatchReadyForConditionals104(s.damage,s.objects,s.damage.completion.damageEvent)
       /\ ReturnRunToCaller6(f,done,TRUE,RunCaller(s.play))
       /\ ActionNestedReturn5(s.action,a,RunScope,done.returned)
       /\ s'=[s EXCEPT !.stage="TrashEvent", !.runReturn=done, !.action=a]

TrashEvent ==
    LET p == s.play
        ready == [p EXCEPT !.stage="8.6.7g"]
        after == [ready EXCEPT !.stage="8.6.7h"]
        old == p.object
        fresh == FreshDrawMap(s.used,{old})
        id == fresh[old]
        objects == DrawObjectBatch(s,{old},fresh,"RunnerDiscard","Up")
        receipt == [playId |-> p.id,object |-> old,allPlayAbilitiesResolved |-> s.runReturn.returned,
                       ownedTimingIds |-> {RunId},returnedTimingIds |-> {RunId},ownEndTriggersResolved |-> s.damage.phase="Complete"]
        trash == [playId |-> p.id,object |-> old,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
    IN /\ FinishPlayAbilities8(p,ready,receipt)
       /\ CardBatchTransfer8(s.objects,objects,{old},fresh,s.used,"RunnerDiscard","Up",[i \in {old} |-> "RunnerDiscard"])
       /\ FinishPlayCleanup8(ready,after,s.objects,FALSE,FALSE,trash,Empty,Empty,Empty)
       /\ s'=[s EXCEPT !.stage="PlayResolved", !.objects=objects, !.used=@ \cup {id}, !.heapEvent=id, !.play=after]

MarkPlayResolved ==
    LET f == s.play
        met == [f EXCEPT !.stage="8.6.7i"]
        complete == [met EXCEPT !.stage="Complete", !.complete=TRUE]
        events == {[tag |-> "PlayResolved",object |-> f.object,kind |-> f.kind,actor |-> f.actor,playId |-> f.id]}
    IN /\ MeetPlayResolvedConditions8(f,met,events)
       /\ CompletePlay8(met,complete)
       /\ s'=[s EXCEPT !.stage="HostedCleanup", !.play=complete]

CleanupOldHost ==
    LET lingering == Hosted
        objects == DrawRemove(s.objects,lingering)
        legal == [i \in DOMAIN s.objects |-> i \notin lingering]
        f == s.play
        returned == [f EXCEPT !.returned=TRUE]
        a == [s.action EXCEPT !.status="Complete"]
    IN /\ s.eventObject \notin DOMAIN s.objects /\ s.objects[s.heapEvent].zone="RunnerDiscard"
       /\ {i \in DOMAIN s.objects : s.objects[i].host=s.eventObject}=lingering
       /\ CheckpointTrashPost103(s.objects,objects,lingering,Empty,s.used,Empty,Empty,{})
       /\ BankCheckpointReturn4(s.objects,objects,legal,TRUE)
       /\ ReturnPlayToCaller8(f,returned,TRUE,ActionCaller)
       /\ ActionComplete5(s.action,a,returned.returned)
       /\ s'=[s EXCEPT !.stage="ActionReactions", !.objects=objects, !.play=returned,
                      !.hostedCleanup=lingering, !.cleanupCheckpoint=930, !.action=a]

AfterActionWindow ==
    LET f == [OpenRunnerProcedure5(s.turn) EXCEPT !.step=s.cursor, !.decision="Action"]
        loop == [f EXCEPT !.step="5.7.1g", !.decision="None"]
        paid == [loop EXCEPT !.step="5.7.1e"]
        site == TurnPrioritySite9(s.turn,paid.step,4,s.clicks,[turn |-> s.turn,step |-> paid.step])
        w == NewPriorityWindow9(940,"Paid",site,Empty,0,NoTimingRef9,Empty,0)
        receipt == [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> "Paid",site |-> site,
                     members |-> {},instances |-> Empty,group |-> 0,beginning |-> NoTimingRef9,
                     instruction |-> Empty,effectRevision |-> 0]
        first == RunHarness!Reception(w)
        passed == PassPriorityFrame9(first)
        second == RunHarness!Reception(passed)
        closed == PassPriorityFrame9(second)
        deciding == [paid EXCEPT !.step="5.7.1f"]
        decision == IF s.clicks>0 THEN "Action" ELSE "End"
        latch == [deciding EXCEPT !.decision=decision]
        next == [latch EXCEPT !.step="5.7.1h", !.decision="None"]
    IN /\ s.action.status="Complete" /\ s.play.returned /\ s.cleanupCheckpoint#0
       /\ RunnerStepAdvance5(f,loop,TRUE) /\ RunnerStepAdvance5(loop,paid,TRUE)
       /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,"Paid",site,Empty,receipt,{})
       /\ RunHarness!ReceivePaid(w) /\ PassPriority9(<<first>>,<<passed>>,Runner,Empty)
       /\ RunHarness!ReceivePaid(passed) /\ PassPriority9(<<second>>,<<closed>>,Corp,Empty)
       /\ RunnerStepAdvance5(paid,deciding,TRUE) /\ RunnerLatchDecision5(deciding,latch,s.clicks,TRUE)
       /\ IF decision="End" THEN RunnerStepAdvance5(latch,next,TRUE) ELSE TRUE
       /\ s'=[s EXCEPT !.stage="Done", !.cursor=IF decision="End" THEN next.step ELSE latch.step,
                      !.afterAction=decision]

Move ==
    CASE s.stage="Action" -> StartAction
      [] s.stage="Play" -> PlayStimhack
      [] s.stage="Host" -> HostCredits
      [] s.stage="ChooseServer" -> RunByEvent
      [] s.stage="Initiation" -> Initiate
      [] s.stage="Approach" -> Approach
      [] s.stage="BeginEncounter" -> BeginEncounter
      [] s.stage="Subroutine" -> PayPopup \/ DeclinePopup
      [] s.stage="PopupCost" -> CompletePaidPopup
      [] s.stage="Movement" -> Movement
      [] s.stage="JackChoice" -> JackOut \/ ContinueRun
      [] s.stage="Success" -> OpenBreach
      [] s.stage="Breach" -> ChooseDeck \/ CloseEmptyBreach
      [] s.stage="Access" -> Steal
      [] s.stage="VictoryCheckpoint" -> CheckVictory
      [] s.stage="RunEnd" -> CloseEndWindows
      [] s.stage="ReturnFund" -> ReturnFund
      [] s.stage="RunResult" -> RunResult
      [] s.stage="CompleteRun" -> CompleteRun
      [] s.stage="DamageImminent" -> BeginDamage
      [] s.stage="SelectDamage" -> SelectDamage
      [] s.stage="TrashDamage" -> TrashDamage
      [] s.stage="ReturnRun" -> ReturnRun
      [] s.stage="TrashEvent" -> TrashEvent
      [] s.stage="PlayResolved" -> MarkPlayResolved
      [] s.stage="HostedCleanup" -> CleanupOldHost
      [] s.stage="ActionReactions" -> AfterActionWindow
      [] OTHER -> FALSE
Stops == {"Done","Victory","Flatline"}
Next == Move \/ (s.stage \in Stops /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Grip == DamageGrip104(s.objects)
Observation(viewer) ==
    [pool |-> Cardinality(Pool), badPublicityFund |-> Cardinality(Fund),
     creditsOnEvent |-> Cardinality(Hosted), gripCount |-> Cardinality(Grip),
     grip |-> IF viewer=Runner THEN {s.objects[id].card : id \in Grip} ELSE {},
     heap |-> {s.objects[id].card : id \in {i \in DOMAIN s.objects : s.objects[i].zone="RunnerDiscard"}},
     access |-> IF s.stage="Access"
                  THEN IF viewer \in AccessViewers7(s.access,s.objects,{},FALSE) THEN s.objects[s.access.object].card ELSE "None"
                ELSE "None",
     payment |-> PaymentMenu(viewer), prevention |-> PreventionMenu(viewer),
     nextAction |-> IF viewer=Runner /\ s.stage="Done" /\ s.afterAction="Action" THEN {"GainCredit"} ELSE {},
     outcome |-> s.outcome]
Inventory ==
    LET ids == {id \in DOMAIN s.objects : s.objects[id].form="Card"}
    IN /\ {s.objects[id].card : id \in ids}=s.cards /\ Cardinality(ids)=Cardinality(s.cards)
       /\ DOMAIN s.objects \subseteq s.used
       /\ PositionLayoutValid6(Layout,ProtectingIceForPositions6(s.objects))
       /\ RunnerPositionValid6(s.run,Layout)
       /\ Fund \cap Pool={} /\ Ordinary \cap Hosted={}
       /\ DOMAIN s.objects \cap EventTokens=Hosted
       /\ s.clicks=s.holdClicks-(IF s.stage="Action" THEN 0 ELSE 1)
       /\ BadPublicityQuantity106(s.objects)=1 /\ s.objects[Filter].installed

PaymentIntegrity ==
    /\ Len(s.spent)<=1
    /\ (s.stage="ChooseServer" => Cardinality(Hosted)=9 /\ Cardinality(Pool)=2 /\ Fund={})
    /\ (s.stage="Subroutine" =>
            /\ PaymentMenu(Runner)={"Decline","Fund","Hosted","Ordinary"}
            /\ Cardinality(Pool)=11 /\ Fund={FundToken} /\ Cardinality(Hosted)=9)
    /\ \A tx \in SetupRange(s.spent) :
           /\ tx.instruction= <<"Subroutine",s.encounter.id,701>> /\ tx.amount=1
           /\ tx.counter \notin DOMAIN s.objects
           /\ tx.beforePool=11 /\ tx.beforeFund=1 /\ tx.beforeHosted=9
           /\ CASE tx.source="Fund" -> tx.afterPool=11 /\ tx.afterFund=0 /\ tx.afterHosted=9 /\ tx.counter=FundToken
                [] tx.source="Hosted" -> tx.afterPool=10 /\ tx.afterFund=1 /\ tx.afterHosted=8 /\ tx.counter \in EventTokens
                [] OTHER -> tx.source="Ordinary" /\ tx.afterPool=10 /\ tx.afterFund=1 /\ tx.afterHosted=9 /\ tx.counter \in PaidPool
    /\ (s.runReturn# <<>> =>
           (s.runReturn.fundReturned => Fund={} /\
            s.returnedFund=IF Len(s.spent)>0 THEN IF s.spent[1].source="Fund" THEN {} ELSE {FundToken} ELSE {FundToken}))
    /\ (s.run.complete => HostedInPool={})
    /\ (s.stage="PopupCost" => s.paymentCheckpoint=0 /\ s.run.phase="Encounter")
    /\ (Len(s.spent)>0 /\ s.stage#"PopupCost" => s.paymentCheckpoint#0)
    /\ (s.stage \in {"RunResult","CompleteRun"} =>
           /\ Fund={} /\ HostedInPool=Hosted /\ ~s.run.complete
           /\ s.runEnd={} /\ s.damage= <<>>)
    /\ (s.cleanupCheckpoint=0 /\ s.designatedRun=RunId =>
          Cardinality(Hosted)=IF Len(s.spent)>0 THEN IF s.spent[1].source="Hosted" THEN 8 ELSE 9 ELSE 9)

Visibility ==
    /\ Observation(Corp).grip={} /\ Observation(Corp).access="None"
    /\ Observation(Corp).pool=Observation(Runner).pool
    /\ Observation(Corp).gripCount=Observation(Runner).gripCount
    /\ Observation(Corp).heap=Observation(Runner).heap
    /\ PaymentMenu(Corp)={} /\ DeckMenu(Corp)={}
    /\ PreventionMenu(Runner)={} /\ PreventionMenu(Corp)={}
    /\ (s.stage="Access" => Observation(Runner).access="hostile_takeover")
    /\ (s.stage#"Done" => Observation(Runner).nextAction={})

ReturnsAndCutoffs ==
    /\ (s.runEnd#{} =>
           /\ s.run.complete /\ s.runReturn.fundReturned
           /\ s.runEnd={[tag |-> "RunEnds",runId |-> RunId],RunPhaseEndEvent6(s.run)})
    /\ (s.damage# <<>> =>
           /\ s.runEnd#{} /\ s.damage.packet.source=ObjectAbilitySource9(s.eventObject)
           /\ s.damage.packet.sourceCard="stimhack" /\ s.damage.packet.responsible=Runner
           /\ s.damage.packet.damageType="Core" /\ s.damage.packet.amount=1)
    /\ (s.stage \in {"DamageImminent","SelectDamage","TrashDamage","ReturnRun","TrashEvent"} =>
           /\ s.eventObject \in DOMAIN s.objects /\ s.objects[s.eventObject].zone="Play"
           /\ PlayEffectiveCardActivity8(s.play,s.eventObject,s.objects[s.eventObject],FALSE)
           /\ s.heapEvent=0 /\ s.cleanupCheckpoint=0)
    /\ (s.heapEvent#0 =>
           /\ s.eventObject \notin DOMAIN s.objects /\ s.objects[s.heapEvent].zone="RunnerDiscard"
           /\ s.runReturn.returned /\ CoreDamageQuantity104(s.objects)=1
           /\ DamageMaximumHandSize104(s.objects,0)=4)
    /\ (s.cleanupCheckpoint#0 =>
           /\ Hosted={} /\ Cardinality(s.hostedCleanup)=IF Len(s.spent)>0 THEN IF s.spent[1].source="Hosted" THEN 8 ELSE 9 ELSE 9
           /\ s.play.returned /\ s.action.status="Complete")
    /\ (s.stage="Done" =>
           /\ s.outcome="Playing" /\ s.play.returned /\ s.action.status="Complete"
           /\ s.runReturn.returned /\ s.cleanupCheckpoint#0
           /\ Cardinality(Grip)=s.originalGrip-1 /\ s.damage.phase="Complete"
           /\ IF s.clicks=0 THEN s.afterAction="End" /\ s.cursor="5.7.1h"
                            ELSE s.afterAction="Action" /\ s.cursor="5.7.1f")
    /\ (s.stage="Flatline" =>
           /\ s.outcome=Corp /\ s.run.complete /\ s.runEnd#{} /\ s.runReturn.fundReturned /\ Fund={}
           /\ s.damage.phase="Flatlined" /\ Grip={} /\ CoreDamageQuantity104(s.objects)=0
           /\ s.eventObject \in DOMAIN s.objects /\ ~s.runReturn.returned /\ ~s.play.returned
           /\ s.heapEvent=0 /\ s.cleanupCheckpoint=0 /\ s.action.status="Nested")
    /\ (s.stage="Victory" =>
           /\ s.outcome=Runner /\ s.victoryCheck.phase="Terminal" /\ ScoreAreaPoints4(s.objects,Runner,Points)=7
           /\ s.run.phase="Success" /\ ~s.run.complete /\ s.breach.active /\ s.runEnd={}
           /\ s.runReturn= <<>> /\ s.returnedFund={} /\ s.damage= <<>> /\ s.damageEvents={}
           /\ Fund=(IF s.spent[1].source="Fund" THEN {} ELSE {FundToken})
           /\ s.eventObject \in DOMAIN s.objects /\ ~s.play.returned /\ s.heapEvent=0
           /\ s.cleanupCheckpoint=0 /\ s.action.status="Nested" /\ CoreDamageQuantity104(s.objects)=0)

PaidFrom(source) == IF Len(s.spent)>0 THEN s.spent[1].source=source ELSE FALSE
NoFundPaymentWitness == ~(s.stage="Done" /\ s.run.successful /\ PaidFrom("Fund") /\ s.returnedFund={})
NoHostedPaymentWitness == ~(s.stage="Done" /\ s.run.successful /\ PaidFrom("Hosted") /\ Cardinality(s.hostedCleanup)=8)
NoOrdinaryPaymentWitness == ~(s.stage="Done" /\ s.run.successful /\ PaidFrom("Ordinary") /\ s.returnedFund={FundToken})
NoJackWitness == ~(s.stage="Done" /\ s.run.jackedOut /\ s.afterAction="Action" /\ s.damage.phase="Complete")
NoSubroutineEndWitness == ~(s.stage="Done" /\ s.run.unsuccessful /\ ~s.run.jackedOut /\ Len(s.spent)=0)
NoEqualDamageLastClickWitness == ~(s.stage="Done" /\ s.originalGrip=1 /\ s.afterAction="End" /\ Grip={})
NoRandomFirstWitness == ~(s.stage="Done" /\ s.originalGrip=2 /\ s.damage.selected={1})
NoRandomSecondWitness == ~(s.stage="Done" /\ s.originalGrip=2 /\ s.damage.selected={2})
NoFlatlineWitness == ~(s.stage="Flatline" /\ Cardinality(Hosted)=8 /\ s.returnedFund={FundToken})
NoStealVictoryWitness == ~(s.stage="Victory" /\ PaidFrom("Ordinary") /\ Fund={FundToken} /\ Cardinality(Hosted)=9)
Finishes == <> (s.stage \in Stops)
==============================================================================
