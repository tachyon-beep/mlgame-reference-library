-------------------------- MODULE StealTriggerMC --------------------------
EXTENDS Section10, TLC
(* SPDX-License-Identifier: MIT *)

LOCAL Shapes == INSTANCE Section9MC WITH block9 <- 0
VARIABLE state

EmptyMap == [i \in {} |-> i]
Poetri == 1
OldAgenda == 2
NewAgenda == 12
StealEventId == 100
InstanceId == 200
AbilityId == 11
WindowId == 20
IdentityCard == "poetri_luxury_brands_all_the_rage"
Source == ObjectAbilitySource9(Poetri)
SourceRevision == "86ba04d8f4e4297adc2c8338f8fb5192de628cc1b8bdbcf4e99c7eaaf1a79d56"
Definition ==
    LET syntax == [Shapes!SyntaxFixture93(AbilityId,"Conditional","Corp","Identity",
                          <<TextUnit93(1,"Condition","Trigger",TRUE,0),Shapes!InstructionFixture93>>)
                   EXCEPT !.source = Source]
    IN [syntax |-> syntax, activity |-> AbilityDefinition9(AbilityId,"Conditional",Source,"Printed"),
        primaryKind |-> "Trigger", primaryCondition |-> 1, instructions |-> <<50>>,
        instructionHasWould |-> FALSE,
        trigger |-> [kinds |-> {"AgendaStolen"},subject |-> "Any",actor |-> "Runner",side |-> "Corp"],
        triggerRequirements |-> {}, optionalParts |-> {1}, effectChoices |-> {{},{1}},
        partsByInstruction |-> [i \in {50} |-> {1}], delayedEffect |-> 0, thisRun |-> FALSE]

Definitions == [key \in {ConditionalKey96(Definition)} |-> Definition]
CardFacts == [id \in {IdentityCard} |-> [sourceSHA |-> SourceRevision]]
Lexemes ==
    [key \in DOMAIN Definitions |->
        [tag |-> "NormalizedAbilityLexemes",definition |-> Definition,source |-> Source,
         card |-> IdentityCard,sourceSHA |-> SourceRevision,mentions |-> EmptyMap,
         origin |-> [tag |-> "AbilityTextOrigin",recipientSource |-> Source,
                     provider |-> "Printed",card |-> IdentityCard,sourceSHA |-> SourceRevision]]]
Card(card,kind,zone,face) ==
    [card |-> card,kind |-> kind,form |-> "Card",side |-> "Corp",
     zone |-> zone,loc |-> zone,face |-> face,host |-> 0,installed |-> FALSE,
     rezzed |-> FALSE,marks |-> {},area |-> "None",server |-> "None",
     serverKind |-> "None",position |-> "None"]
InitialObjects(winning) ==
    [id \in 1..5 |->
        CASE id = Poetri -> Card(IdentityCard,"Identity","CorpIdentity","Up")
          [] id = OldAgenda -> Card("offworld_office_1","Agenda","CorpHand","Down")
          [] id = 3 -> Card("offworld_office_2","Agenda","RunnerScore","Up")
          [] id = 4 -> Card(IF winning THEN "send_a_message" ELSE "offworld_office_3","Agenda","RunnerScore","Up")
          [] OTHER -> Card("palisade","Ice","CorpHand","Down")]
EffectivePoints(objects) ==
    [id \in DOMAIN objects |->
        CASE objects[id].kind # "Agenda" -> 0
          [] objects[id].card = "send_a_message" -> 3
          [] OTHER -> 2]
RunnerPoints(objects) == ScoreAreaPoints4(objects,"Runner",EffectivePoints(objects))
Snapshot(objects,id,cp,point,used) ==
    [Shapes!ConditionalSnapshotFixture96(id,cp,point,Definitions,objects)
     EXCEPT !.usedObjects = used, !.points["Runner"] = RunnerPoints(objects)]
Access(objects) ==
    [OpenAccess7(1,OldAgenda,objects[OldAgenda],1,1,"BreachHQ",{})
     EXCEPT !.step = "7.2.3", !.active = TRUE, !.beginMet = TRUE, !.midDone = TRUE]
Turn == [OpenTurn5("Runner",2,[p \in SetupPlayers |-> 1]) EXCEPT !.formalBegun = TRUE]
Scopes == {TimingRef9("Run",1),TimingRef9("Breach",1)}
Init ==
    \E winning \in BOOLEAN :
        LET objects == InitialObjects(winning)
            previous == Snapshot(objects,1,0,"PreviousCheckpoint",DOMAIN objects)
            cp == NewCheckpoint103(1,"BeforeSteal",2,Scopes \cup {TimingRef9("Access",1)})
        IN state = [winning |-> winning, stage |-> "BeforeSteal", objects |-> objects,
                    used |-> DOMAIN objects, access |-> Access(objects), event |-> [id |-> 0],
                    cp |-> cp, ledger |-> NewConditionalLedger96(previous), stack |-> <<>>]

TypedOccurrence(event,objects,snapshotId,checkpointId,used) ==
    Shapes!ConditionalEventFixture96(event.id,event.tag,event.object,event.actor,"Corp",
        Snapshot(objects,snapshotId,checkpointId,"ActualOccurrence",used),event.id)
    @@ [actualEvent |-> event]
Occurrences ==
    IF state.event.id = 0 THEN EmptyMap
    ELSE [id \in {StealEventId} |-> TypedOccurrence(state.event,state.objects,4,2,state.used)]

Recognize ==
    /\ state.stage \in {"BeforeSteal","RecognizeSteal"}
    /\ LET f == state.cp
           bare == Snapshot(state.objects,f.beginSnapshotId,f.id,"CheckpointBeginning",state.used)
           bound == SnapshotWithConditionalRegistry96(bare,state.ledger)
           begin == [bound EXCEPT !.activationEpoch = ConditionalEpochMap96(state.ledger,Definitions),
                                  !.activationSerial = state.ledger.activationSerial]
           current == [begin EXCEPT !.point = "10.3.1a"]
           cp == [Shapes!ConditionalCheckpointFixture96(state.ledger,f.id,begin,current,Occurrences)
                  EXCEPT !.caller = f.caller]
           conditions == Shapes!ConditionalConditionsFixture96(Definitions,Occurrences)
           keys == CheckpointCandidates96(Definitions,state.ledger,cp,conditions)
           allocation == [key \in keys |-> InstanceId]
           bindings == Shapes!ConditionalBindingsFixture96(keys,f.id,WindowId,f.id)
           x == [route |-> "Ordinary", cp |-> cp,definitions |-> Definitions,lexemes |-> Lexemes,
                 conditions |-> conditions,allocation |-> allocation,bindings |-> bindings,
                 departures |-> EmptyMap,holds |-> EmptyMap,usedWindows |-> {},cardFacts |-> CardFacts]
           ledger == Shapes!ConditionalCommittedFixture96(state.ledger,Definitions,cp,allocation,bindings,EmptyMap)
           after == [f EXCEPT !.owed = Tail(@), !.done = @ \cup {"10.3.1a"}, !.point = "10.3.1b",
                              !.recognition = cp, !.recognized = CheckpointMemberMap103(ledger,f.id)]
       IN /\ RecognizeCheckpoint103(f,after,state.ledger,ledger,state.stack,state.stack,x)
          /\ state' = [state EXCEPT !.cp = after, !.ledger = ledger,
                    !.stage = IF state.stage = "BeforeSteal" THEN "Precheck" ELSE "StealCheck"]

AdvanceQuietStage ==
    /\ state.stage \in {"Precheck","StealCheck"}
    /\ state.cp.point # "10.3.1c"
    /\ LET f == state.cp
           rest == Tail(f.owed)
           done == rest = <<>>
           after == [f EXCEPT !.owed = rest, !.done = @ \cup {f.point},
                              !.point = IF done THEN "10.3.2" ELSE rest[1],
                              !.phase = IF done THEN "Completed" ELSE "Steps"]
       IN /\ CheckpointStageAdvance103(f,after,f.point,f.snapshotId)
          /\ state' = [state EXCEPT !.cp = after,
                       !.stage = IF ~done THEN @ ELSE IF state.stage = "Precheck" THEN "PreReturn" ELSE "OpenWindow"]

ReturnPrecheck ==
    /\ state.stage = "PreReturn"
    /\ LET f == state.cp
           returned == [f EXCEPT !.phase = "Returned", !.returned = TRUE]
           reading == [id |-> f.snapshotId]
           completion == PersistentCheckpointCompletion912(state.ledger,f.recognition,reading)
       IN /\ ReturnCheckpointWithoutReaction103(f,returned,state.ledger,reading,completion,f.caller)
          /\ state' = [state EXCEPT !.cp = returned, !.stage = "Commit"]

CommitSteal ==
    /\ state.stage = "Commit"
    /\ LET a == state.access
           o == state.objects[OldAgenda]
           stealing == [a EXCEPT !.stealResolving = TRUE]
           score == [o EXCEPT !.zone = "RunnerScore", !.loc = "RunnerScore", !.face = "Up"]
           after == [id \in (DOMAIN state.objects \ {OldAgenda}) \cup {NewAgenda} |->
                        IF id = NewAgenda THEN score ELSE state.objects[id]]
           ended == [stealing EXCEPT !.active = FALSE, !.complete = TRUE, !.step = "Complete",
                                    !.completionReason = "Moved"]
           event == [id |-> StealEventId,tag |-> "AgendaStolen",formerObject |-> OldAgenda,
                     object |-> NewAgenda,card |-> o.card,actor |-> "Runner",access |-> a.id]
           checkpoint == NewCheckpoint103(2,"StealAgenda",5,Scopes)
       IN /\ ResolveAccessSteal7(a,stealing,state.objects,FALSE,FALSE,TRUE,TRUE,TRUE,TRUE)
          /\ CardBatchTransfer8(state.objects,after,{OldAgenda},[id \in {OldAgenda} |-> NewAgenda],
                               state.used,"RunnerScore","Up",[id \in {OldAgenda} |-> "RunnerScore"])
          /\ NormalScoreStealPost4(score,"Runner","Stolen",TRUE)
          /\ AccessMovementOutcome7(stealing,ended,after,TRUE,{AccessEndEvent7(a)})
          /\ state' = [state EXCEPT !.objects = after, !.used = @ \cup {NewAgenda},
                       !.access = ended, !.event = event, !.cp = checkpoint, !.stage = "RecognizeSteal"]

CheckVictory ==
    /\ state.stage \in {"Precheck","StealCheck"}
    /\ state.cp.point = "10.3.1c"
    /\ LET f == state.cp
           points == EffectivePoints(state.objects)
           outcome == CheckpointAgendaOutcome103(state.objects,points)
           after == IF outcome = "Playing"
                    THEN [f EXCEPT !.owed = Tail(@), !.done = @ \cup {"10.3.1c"}, !.point = "10.3.1d"]
                    ELSE [f EXCEPT !.phase = "Terminal", !.point = "GameEnded", !.outcome = outcome]
       IN /\ CheckpointVictory103(f,after,state.objects,points,f.snapshotId)
          /\ state' = [state EXCEPT !.cp = after, !.stage = IF outcome = "Playing" THEN @ ELSE "Victory"]

OpenWindow ==
    /\ state.stage = "OpenWindow"
    /\ LET f == state.cp
           site == AccessPrioritySite9(Turn,state.access,state.objects)
           completion == PersistentCheckpointCompletion912(state.ledger,f.recognition,[id |-> f.snapshotId])
           template == Shapes!OpeningFixture92(WindowId,"Reaction",site,f.recognized,f.id,NoTimingRef9)
           opening == template @@ [checkpointId |-> f.id,caller |-> f.caller,completion |-> completion]
           window == NewPriorityWindow9(WindowId,"Reaction",site,f.recognized,f.id,NoTimingRef9,opening.instruction,0)
           opened == [f EXCEPT !.phase = "Reaction", !.windowId = WindowId]
       IN /\ OpenCheckpointReaction103(f,opened,state.ledger,state.stack,<<window>>,site,opening,{})
          /\ state' = [state EXCEPT !.cp = opened, !.stack = <<window>>, !.stage = "Reaction"]

Done == state.stage \in {"Victory","Reaction"}
Next == Recognize \/ AdvanceQuietStage \/ ReturnPrecheck \/ CommitSteal \/ CheckVictory \/ OpenWindow \/
        (Done /\ UNCHANGED state)
Spec == Init /\ [][Next]_state /\ WF_state(Next)

TransferBeforePending ==
    /\ IF state.event.id = 0
       THEN /\ state.objects[OldAgenda].zone = "CorpHand"
            /\ DOMAIN state.ledger.instances = {} /\ DOMAIN state.cp.recognized = {}
       ELSE /\ OldAgenda \notin DOMAIN state.objects /\ state.objects[NewAgenda].zone = "RunnerScore"
            /\ state.objects[NewAgenda].face = "Up" /\ state.event.object = NewAgenda
            /\ state.event.formerObject = OldAgenda /\ ~state.access.active
            /\ state.objects[NewAgenda].card = state.event.card
            /\ IF state.stage = "RecognizeSteal" THEN DOMAIN state.ledger.instances = {}
               ELSE /\ DOMAIN state.ledger.instances = {InstanceId}
                    /\ state.ledger.instances[InstanceId].status = "Pending"
                    /\ state.ledger.instances[InstanceId].occurrence = StealEventId
                    /\ state.ledger.instances[InstanceId].member.source = Source
                    /\ state.ledger.instances[InstanceId].member.controller = "Corp"
                    /\ ~state.ledger.instances[InstanceId].member.mandatory
                    /\ state.cp.recognition.occurrences[StealEventId].actualEvent = state.event
                    /\ state.cp.recognition.occurrences[StealEventId].snapshot.objects = state.objects

VictoryBeforeWindow ==
    /\ state.stage = "Victory" =>
        /\ state.winning /\ state.cp.outcome = "Runner" /\ RunnerPoints(state.objects) = 7
        /\ state.stack = <<>> /\ DOMAIN state.cp.recognized = {InstanceId}
    /\ state.stage = "Reaction" =>
        /\ ~state.winning /\ state.cp.outcome = "Playing" /\ RunnerPoints(state.objects) = 6
        /\ WindowTop9(state.stack).pending = {InstanceId}
    /\ state.stage # "Reaction" => state.stack = <<>>

ReachesBoundary == <>Done
=============================================================================
