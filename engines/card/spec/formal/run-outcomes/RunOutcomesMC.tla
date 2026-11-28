------------------------- MODULE RunOutcomesMC -------------------------
EXTENDS Section10
(* SPDX-License-Identifier: MIT *)

VARIABLE state

Cases == {"RezzedCrisium","UnrezzedCrisium","OtherServerCrisium","EmptyRemote","JackOut"}
Target == "Target"
OtherRemote == "OtherRemote"
Caller == "BasicRunAction"
RunId == 1
RunStructure == "RunStructure1"
Grid == 10
Doctor == 20
RemovedDoctor == 21
ArchiveCard == 30
DeckCard == 31
EmptyMap == [i \in {} |-> i]
InitialServers(choice) ==
    [s \in CentralServers4 \cup {Target} \cup (IF choice = "OtherServerCrisium" THEN {OtherRemote} ELSE {})
     |-> [kind |-> IF s \in CentralServers4 THEN "Central" ELSE "Remote"]]
Root(card,kind,server,face) ==
    [card |-> card, kind |-> kind, side |-> "Corp", form |-> "Card",
     zone |-> "Play", area |-> "Root", server |-> server, installed |-> TRUE,
     face |-> face, host |-> 0]
InitialObjects(choice) ==
    [id \in (IF choice \in {"EmptyRemote","JackOut"} THEN {Doctor,ArchiveCard}
             ELSE IF choice = "OtherServerCrisium" THEN {Grid,Doctor} ELSE {Grid})
     |-> CASE id = Doctor -> Root("spin_doctor","Asset",Target,"Up")
           [] id = ArchiveCard ->
                [Root("hedge_fund","Operation","None","Up") EXCEPT
                    !.zone = "CorpDiscard", !.area = "None", !.installed = FALSE]
           [] OTHER -> Root("crisium_grid","Upgrade",
                   IF choice = "OtherServerCrisium" THEN OtherRemote ELSE Target,
                   IF choice = "UnrezzedCrisium" THEN "Down" ELSE "Up")]
CrisiumApplies(objects,server) ==
    \E id \in InstalledServerCards4(objects,server) :
        objects[id].card = "crisium_grid" /\ RezStatus8(objects[id]) = "Rezzed"
ZoneContents(objects) ==
    [zone \in ZoneInstances4 |-> {objects[id].card : id \in {i \in DOMAIN objects : objects[i].zone = zone}}]
CheckpointSlice ==
    [NewCheckpoint103(1,"SpinDoctorCost",1,{}) EXCEPT
        !.point = "10.3.1h", !.owed = SubSeq(@,8,12), !.done = {CheckpointStages103[i] : i \in 1..7}]
MovementRun ==
    [OpenRun6(RunId,1,Caller) EXCEPT !.attacked = Target, !.formalBegun = TRUE,
      !.phase = "Movement", !.phaseId = 2, !.usedPhaseIds = {1,2}, !.step = "6.9.4b"]
Control(run) ==
    [run |-> run, phaseEndedIds |-> {1}, encounter |-> 0, accesses |-> EmptyMap, breaches |-> EmptyMap,
     abortedEncounters |-> {}, abortedBreaches |-> {}, abortedAccesses |-> {},
     windowCleanupDue |-> FALSE, onlyWindowCleanup |-> FALSE, phaseStepsSkipped |-> FALSE,
     redirect |-> NoRunRedirect6, redirectStage |-> "None", redirectCheckpointDue |-> FALSE]
PaidWindow == [id |-> 1, kind |-> "Paid", open |-> TRUE, priority |-> "Corp"]
Layout == [slots |-> EmptyMap, orders |-> [s \in {Target} |-> <<>>], used |-> {}]
ParentAction == NewAction5(Caller,"Runner",BasicActionKey5("Runner","Run"))
Init ==
    \E choice \in Cases :
        LET effects == [ParentAction EXCEPT !.status = "Effects"]
            nested == [effects EXCEPT !.status = "Nested", !.nested = RunStructure]
        IN /\ ActionEffectsBegin5(ParentAction,effects,TRUE)
           /\ ActionNestedBegin5(effects,nested,RunStructure)
           /\ state = [choice |-> choice, stage |-> "Paid", objects |-> InitialObjects(choice),
                 servers |-> InitialServers(choice), cp |-> CheckpointSlice,
                 window |-> PaidWindow, run |-> MovementRun,
                 movement |-> [OpenMovement6(MovementRun,"Initiation",0,0,TRUE) EXCEPT !.begun = TRUE],
                 finish |-> OpenRunEnd6(Control(MovementRun),<<>>), success |-> OpenSuccess6(MovementRun),
                 lostServer |-> FALSE, doctorResolved |-> FALSE, breach |-> FALSE, fund |-> 1, bank |-> 0,
                 action |-> nested, stepCDrained |-> FALSE, endDrained |-> FALSE,
                 events |-> {}, expirations |-> {}, resumed |-> {}]

RemoveDoctor ==
    /\ state.stage = "Paid" /\ state.choice = "EmptyRemote"
    /\ state.window.open /\ state.window.priority = "Corp"
    /\ Doctor \in InstalledServerCards4(state.objects,Target)
    /\ state.objects[Doctor].card = "spin_doctor" /\ RezStatus8(state.objects[Doctor]) = "Rezzed"
    /\ LET plan == DirectRelocationPlan8("RemoveFromGame","Corp","None")
           source == state.objects[Doctor]
           after == [id \in (DOMAIN state.objects \ {Doctor}) \cup {RemovedDoctor} |->
               IF id = RemovedDoctor THEN
                   [source EXCEPT !.zone = plan.destination, !.installed = FALSE, !.server = "None", !.area = "None"]
               ELSE state.objects[id]]
       IN /\ plan.valid /\ RemovedDoctor \notin DOMAIN state.objects
          /\ AtomicZoneMove4({state.objects[id].card : id \in DOMAIN state.objects},
               ZoneContents(state.objects),ZoneContents(after),source.card,"Play",plan.destination,TRUE,FALSE,FALSE)
          /\ state' = [state EXCEPT !.objects = after, !.stage = "Cleanup"]

CleanupRemote ==
    /\ state.stage = "Cleanup"
    /\ \E retained \in SUBSET DOMAIN state.servers :
        LET remaining == [s \in retained |-> state.servers[s]]
            cpAfter == [state.cp EXCEPT !.point = "10.3.1i", !.owed = SubSeq(@,2,Len(@)),
                                           !.done = @ \cup {"10.3.1h"}, !.snapshotId = 2]
            gate == RunAfterRemoteCleanup4(
                       [active |-> TRUE, attacked |-> state.run.attacked,
                        serverGone |-> FALSE, result |-> "Undeclared"],remaining,state.window.open)
        IN /\ CheckpointRemoteCleanup103(state.cp,cpAfter,state.servers,remaining,state.objects,EmptyMap,2)
           /\ state' = [state EXCEPT !.servers = remaining, !.cp = cpAfter,
                      !.lostServer = gate.serverGone, !.stage = "ResolveDoctor"]

ResolveDoctor ==
    /\ state.stage = "ResolveDoctor" /\ state.window.open
    /\ LET card == state.objects[ArchiveCard]
           after == [id \in (DOMAIN state.objects \ {ArchiveCard}) \cup {DeckCard} |->
               IF id = DeckCard THEN [card EXCEPT !.zone = "CorpDeck", !.face = "Down"] ELSE state.objects[id]]
       IN /\ DeckCard \notin DOMAIN state.objects
          /\ AtomicZoneMove4({state.objects[id].card : id \in DOMAIN state.objects},
               ZoneContents(state.objects),ZoneContents(after),card.card,"CorpDiscard","CorpDeck",TRUE,FALSE,FALSE)
          /\ state' = [state EXCEPT !.objects = after, !.doctorResolved = TRUE, !.stage = "PaidAfterCleanup"]

ClosePaid ==
    /\ state.stage \in {"Paid","PaidAfterCleanup"}
    /\ state.stage = "Paid" => state.choice # "EmptyRemote"
    /\ state.window.open
    /\ state' = [state EXCEPT !.window.open = FALSE, !.window.priority = "None",
          !.run.step = IF state.lostServer THEN @ ELSE "6.9.4c",
          !.stage = IF state.lostServer THEN "ForcedEnd" ELSE "Decision"]

StartEarlyEnd ==
    /\ state.stage = "ForcedEnd" \/ (state.stage = "Decision" /\ state.choice = "JackOut")
    /\ LET before == Control(state.run)
           ended == EndRunOutcome6(before,3)
           events == EndRunEffectEvents6(before)
           jack == state.stage = "Decision"
           after == [ended EXCEPT !.run.jackedOut = jack]
       IN /\ IF jack THEN MovementJackOut6(before,after,state.movement,Layout,Layout,3,TRUE,TRUE,TRUE,events)
             ELSE /\ ~state.window.open /\ state.run.attacked \notin DOMAIN state.servers
                  /\ EndTheRun6(before,after,3,state.lostServer,events)
          /\ state' = [state EXCEPT !.finish = OpenRunEnd6(after,<<>>), !.run = after.run,
                      !.events = @ \cup events, !.stage = "EndWindows"]

ContinueMovement ==
    /\ state.stage = "Decision" /\ state.choice # "JackOut"
    /\ LET r == state.run
           declined == [state.movement EXCEPT !.declined = TRUE]
           advancing == [r EXCEPT !.step = "6.9.4d"]
           advanced == [declined EXCEPT !.advanced = TRUE]
           approaching == [r EXCEPT !.step = "6.9.4g"]
           approached == [advanced EXCEPT !.approachedServer = TRUE]
           phaseDone == [r EXCEPT !.step = "6.9.4h"]
           successRun == [r EXCEPT !.step = "6.9.5a", !.phase = "Success", !.phaseId = 3,
                                   !.usedPhaseIds = @ \cup {3}, !.reachedSuccess = TRUE]
           event == [tag |-> "ApproachServer",runId |-> RunId,server |-> Target,phaseId |-> 2]
       IN /\ DeclineMovementJackOut6(r,state.movement,declined,TRUE)
          /\ AdvanceMovement6(advancing,advancing,declined,advanced,Layout,Layout)
          /\ ApproachServer6(approaching,advanced,approached,{event})
          /\ CompleteMovementRunView6(phaseDone,successRun,approached,3,TRUE)
          /\ state' = [state EXCEPT !.movement = approached, !.run = successRun,
                     !.success = OpenSuccess6(successRun), !.events = @ \cup {event}, !.stage = "DeclareSuccess"]

DeclareSuccess ==
    /\ state.stage = "DeclareSuccess"
    /\ \E label \in BOOLEAN :
        LET allowed == ~CrisiumApplies(state.objects,state.run.attacked)
            s == [state.success EXCEPT !.declarationProcessed = TRUE, !.run.successful = label]
            events == IF label THEN {[tag |-> "SuccessfulRun",runId |-> RunId,server |-> Target]} ELSE {}
        IN /\ DeclareSuccessfulRun6(state.success,s,allowed,events)
           /\ state' = [state EXCEPT !.success = s, !.run = s.run,
                      !.events = @ \cup events, !.stage = "Breach"]

CompleteBreach ==
    /\ state.stage = "Breach"
    /\ LET s == [state.success EXCEPT !.run.step = "6.9.5b"]
           selected == [s EXCEPT !.breachChosen = TRUE]
           directive == [kind |-> "Breach",choice |-> "Breach",runId |-> RunId,server |-> Target,origin |-> "RulesRunBreach"]
           finished == [selected EXCEPT !.breachFinished = TRUE]
           phaseDone == [finished EXCEPT !.run.step = "6.9.5c"]
           ended == [phaseDone EXCEPT !.run.phase = "RunEnds", !.run.step = "6.9.6a", !.run.ending = TRUE,
                                        !.run.phaseId = 4, !.run.usedPhaseIds = @ \cup {4}]
           control == [Control(ended.run) EXCEPT !.phaseEndedIds = {1,2,3}]
       IN /\ Target \in DOMAIN state.servers
          /\ ChooseRulesBreach6(s,selected,"Breach",{"Breach"},TRUE,directive)
          /\ FinishRulesBreachInstruction6(selected,finished,TRUE)
          /\ CompleteSuccessRunView6(phaseDone,ended,4,TRUE)
          /\ state' = [state EXCEPT !.run = ended.run, !.success = ended,
                     !.finish = OpenRunEnd6(control,<<>>), !.breach = TRUE, !.stage = "EndWindows"]

FinishWindows ==
    /\ state.stage = "EndWindows"
    /\ LET done == [state.finish EXCEPT !.windowsDone = TRUE]
           next == [done EXCEPT !.run.step = "6.9.6b"]
       IN /\ FinishRunEndWindows6(state.finish,done)
          /\ state' = [state EXCEPT !.finish = next, !.run = next.run, !.stage = "Fund"]

ReturnFund ==
    /\ state.stage = "Fund"
    /\ LET done == [state.finish EXCEPT !.fundReturned = TRUE]
           next == [done EXCEPT !.run.step = "6.9.6c"]
       IN /\ ReturnBadPublicityFund6(state.finish,done,state.fund,0,state.bank,state.bank+state.fund)
          /\ state' = [state EXCEPT !.finish = next, !.run = next.run,
                     !.bank = @ + state.fund, !.fund = 0, !.stage = "DeclareUnsuccessful"]

DeclareUnsuccessful ==
    /\ state.stage = "DeclareUnsuccessful"
    /\ \E label \in BOOLEAN :
        LET done == [state.finish EXCEPT !.resultDeclared = TRUE, !.run.unsuccessful = label]
            next == [done EXCEPT !.run.step = "6.9.6d"]
            events == IF label THEN {[tag |-> "UnsuccessfulRun",runId |-> RunId,server |-> Target]} ELSE {}
        IN /\ DeclareUnsuccessfulRun6(state.finish,done,state.servers,events)
           /\ state' = [state EXCEPT !.finish = next, !.run = next.run,
                      !.events = @ \cup events, !.stage = "StepCReactions"]

DrainStepCReactions ==
    /\ state.stage = "StepCReactions"
    /\ state' = [state EXCEPT !.stepCDrained = TRUE, !.stage = "Complete"]

CompleteTiming ==
    /\ state.stage = "Complete"
    /\ LET done == [state.finish EXCEPT !.run.complete = TRUE, !.phaseEndedIds = @ \cup {state.run.phaseId}]
           events == {[tag |-> "RunEnds",runId |-> RunId],RunPhaseEndEvent6(state.run)}
       IN /\ CompleteRun6(state.finish,done,state.stepCDrained,events,{RunId})
          /\ state' = [state EXCEPT !.finish = done, !.run = done.run,
                     !.events = @ \cup events, !.expirations = {RunId}, !.stage = "EndReactions"]

DrainEndReactions ==
    /\ state.stage = "EndReactions"
    /\ state' = [state EXCEPT !.endDrained = TRUE, !.stage = "Return"]

ReturnCaller ==
    /\ state.stage \in {"EndReactions","Return"}
    /\ \E caller \in {Caller,"AnotherAction"} :
        LET returned == [state.finish EXCEPT !.returned = TRUE]
            effects == [state.action EXCEPT !.status = "Effects", !.nested = "None"]
            finished == [effects EXCEPT !.status = "Complete"]
        IN /\ ReturnRunToCaller6(state.finish,returned,state.endDrained,caller)
           /\ caller = state.action.id
           /\ ActionNestedReturn5(state.action,effects,RunStructure,returned.returned)
           /\ ActionComplete5(effects,finished,TRUE)
           /\ state' = [state EXCEPT !.finish = returned, !.resumed = {caller}, !.action = finished, !.stage = "Done"]

Next ==
    RemoveDoctor \/ CleanupRemote \/ ResolveDoctor \/ ClosePaid \/ StartEarlyEnd \/ ContinueMovement \/
    DeclareSuccess \/ CompleteBreach \/ FinishWindows \/ ReturnFund \/ DeclareUnsuccessful \/
    DrainStepCReactions \/ CompleteTiming \/ DrainEndReactions \/ ReturnCaller \/ (state.stage = "Done" /\ UNCHANGED state)

Spec == Init /\ [][Next]_state /\ WF_state(Next)
EventSeen(tag) == \E event \in state.events : event.tag = tag
ExpectedSuccess == state.choice \in {"UnrezzedCrisium","OtherServerCrisium"}
ExpectedReach == state.choice \in {"RezzedCrisium","UnrezzedCrisium","OtherServerCrisium"}

OutcomeLabels ==
    /\ state.success.declarationProcessed =>
        /\ state.run.successful = ExpectedSuccess
        /\ EventSeen("SuccessfulRun") = ExpectedSuccess
    /\ state.finish.resultDeclared =>
        /\ state.run.reachedSuccess = ExpectedReach
        /\ state.run.successful = ExpectedSuccess
        /\ state.run.unsuccessful = (state.choice = "JackOut")
        /\ EventSeen("UnsuccessfulRun") = (state.choice = "JackOut")
        /\ state.breach = ExpectedReach
        /\ state.run.jackedOut = (state.choice = "JackOut")

TimingBoundaries ==
    /\ state.stage = "Cleanup" =>
        /\ Target \in DOMAIN state.servers /\ Doctor \notin DOMAIN state.objects
        /\ state.objects[RemovedDoctor].zone = "Removed"
        /\ state.window.open /\ ~state.run.ending
    /\ state.stage \in {"ResolveDoctor","PaidAfterCleanup"} =>
        /\ Target \notin DOMAIN state.servers /\ state.lostServer
        /\ state.window.open /\ ~state.run.ending /\ DuringRun6(state.run)
        /\ "10.3.1h" \in state.cp.done
    /\ state.stage = "PaidAfterCleanup" =>
        /\ state.doctorResolved /\ state.objects[DeckCard].zone = "CorpDeck"
    /\ state.run.ending =>
        /\ ~state.window.open
        /\ (Target \notin DOMAIN state.servers) = (state.choice = "EmptyRemote")
        /\ state.doctorResolved = (state.choice = "EmptyRemote")
    /\ state.finish.resultDeclared => state.fund = 0 /\ state.bank = 1
    /\ EventSeen("RunEnds") = state.run.complete
    /\ state.expirations = (IF state.run.complete THEN {RunId} ELSE {})
    /\ state.resumed = (IF state.stage = "Done" THEN {Caller} ELSE {})
    /\ state.stage = "Done" => state.finish.returned /\ state.run.complete /\ state.endDrained
    /\ ActionAllowsAdvance5(state.action) = (state.stage = "Done")
    /\ state.stage # "Done" => state.action.status = "Nested" /\ state.action.nested = RunStructure
    /\ state.run.complete => state.stepCDrained

EveryRunReturns == <>(state.stage = "Done")
=============================================================================
