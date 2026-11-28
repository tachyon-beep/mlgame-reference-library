----------------------------- MODULE ScoreExitMC -----------------------------
EXTENDS Section10MC

VARIABLES origin, stage, objects, history, conversions
varsExit == <<block10,origin,stage,objects,history,conversions>>
Converted(z,h) == [CheckpointCounter103("Condition",z,h) EXCEPT !.card="casting_call",!.side="Corp"]
StartObjects(z) == [i \in 1..6 |-> CASE
    i=1 -> CheckpointObject103("braintrust",z,FALSE,0)
 [] i=2 -> Converted(z,1)
 [] i=3 -> CheckpointCounter103("Agenda",z,1)
 [] i=4 -> CheckpointCounter103("Power",z,2)
 [] i=5 -> [CheckpointObject103("news_team","CorpDiscard",FALSE,0) EXCEPT !.kind="Agenda",
        !.properties=[kind |-> "Agenda",agendaPoints |-> -1]]
 [] OTHER -> CheckpointCounter103("Virus","RunnerDiscard",0)]
Moved(z) == [i \in {2,3,4,5,6,11} |-> IF i=11 THEN CheckpointObject103("braintrust","Removed",FALSE,0)
                                         ELSE StartObjects(z)[i]]
Departure == [source |-> 1,scoreLeft |-> TRUE,uninstalled |-> FALSE,hostRemoved |-> TRUE,children |-> {2,3}]
Registry == [i \in {2,5} |-> IF i=2
    THEN [mode |-> "Counter",card |-> "casting_call",owner |-> "Corp",createdBy |-> 44,gained |-> [kind |-> "Condition"]]
    ELSE [mode |-> "Agenda",card |-> "news_team",owner |-> "Corp",createdBy |-> 45,gained |-> [kind |-> "Agenda",agendaPoints |-> -1]]]
ExitInit ==
    /\ block10=3 /\ origin \in SetupScoreZones /\ stage=CheckpointFrameAt103(6)
    /\ conversions=Registry /\ objects=Moved(origin)
    /\ history=[key \in {<<"Movement",91>>} |-> Departure]
    /\ RecordHostDeparture103(Empty10,history,91,StartObjects(origin),objects,1,11,Empty10)
NextFrame == CheckpointNextFrame103(stage,stage.snapshotId+1)
Cleanup ==
    /\ stage.point \in {"10.3.1f","10.3.1g"}
    /\ LET due == CheckpointHostedTargets103(objects,history,stage.point,Empty10,Empty10)
           successors == [i \in {j \in due : objects[j].card#"none"} |-> i+10]
       IN /\ objects'=CheckpointTrashMap103(objects,due,successors,CheckpointPrinted103,CheckpointOwners103,DOMAIN objects)
          /\ history'=MergeCheckpointDepartures103(history,CheckpointNewUninstallDepartures103(objects,due))
          /\ stage'=IF stage.point="10.3.1g" /\ due#{} THEN [stage EXCEPT !.hostPasses=@+1,!.snapshotId=@+1] ELSE NextFrame
          /\ CheckpointHostedCleanup103(stage,stage',objects,objects',history,history',Empty10,Empty10,
                 successors,(1..6) \cup DOMAIN objects,CheckpointPrinted103,CheckpointOwners103,DOMAIN objects,stage.snapshotId+1)
          /\ conversions'=Without101(conversions,due)
    /\ UNCHANGED <<origin,block10>>
Quiet ==
    /\ stage.point \in {"10.3.1h","10.3.1i","10.3.1j"}
    /\ stage'=NextFrame /\ CheckpointStageAdvance103(stage,stage',stage.point,stage.snapshotId+1)
    /\ UNCHANGED <<objects,history,conversions,origin,block10>>
Restore ==
    /\ stage.point="10.3.1k" /\ stage'=NextFrame
    /\ objects'=[objects EXCEPT ![5].kind=CheckpointPrinted103["news_team"].kind,
                         ![5].properties=CheckpointPrinted103["news_team"]]
    /\ conversions'=Empty10
    /\ CheckpointRestoreDiscard103(stage,stage',objects,objects',conversions,conversions',CheckpointPrinted103,stage.snapshotId+1)
    /\ UNCHANGED <<history,origin,block10>>
Bank ==
    /\ stage.point="10.3.1l" /\ stage'=NextFrame /\ objects'=Without101(objects,{6})
    /\ CheckpointReturnDiscardCounters103(stage,stage',objects,objects',stage.snapshotId+1)
    /\ UNCHANGED <<history,conversions,origin,block10>>
AdvanceExit == Cleanup \/ Quiet \/ Restore \/ Bank
ExitSpec == ExitInit /\ [][AdvanceExit]_varsExit /\ WF_varsExit(AdvanceExit)
CompletedExit == <> (stage.phase="Completed")
ExitOrder ==
    /\ objects[11].zone="Removed"
    /\ IF stage.point="10.3.1f" THEN DOMAIN objects={2,3,4,5,6,11}
       ELSE /\ objects[12].zone="CorpDiscard" /\ objects[12].form="Card" /\ objects[12].kind="Operation"
            /\ (4 \in DOMAIN objects)=(stage.point="10.3.1g" /\ stage.hostPasses=0)
            /\ 2 \notin DOMAIN objects /\ 3 \notin DOMAIN objects
    /\ (objects[5].kind="Agenda")=(stage.point \notin {"10.3.1l","10.3.2"})
    /\ (objects[5].properties=CheckpointPrinted103["news_team"])=(stage.point \in {"10.3.1l","10.3.2"})
    /\ (6 \in DOMAIN objects)=(stage.phase#"Completed")
    /\ stage.phase="Completed" => DOMAIN objects={5,11,12} /\ conversions=Empty10
=============================================================================
