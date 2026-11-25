----------------------------- MODULE HostCleanupMC ---------------------------
EXTENDS Section10MC

VARIABLES parent, objects, history, frame
allVars == <<block10,parent,objects,history,frame>>
Ids == 1..5
Forests == {p \in [Ids -> 0..4] : \A i \in Ids : p[i]<i}
StartingObjects(p) == [i \in Ids |-> CheckpointObject103("chisel","Play",TRUE,p[i])]
Fresh(due) == [id \in due |-> id+100]
Trashed(o,due) == CheckpointTrashMap103(o,due,Fresh(due),CheckpointPrinted103,CheckpointOwners103,DOMAIN o)

Begin ==
    /\ block10=3 /\ parent \in Forests
    /\ LET old == StartingObjects(parent)
           departed == Trashed(old,{1})
           children == {i \in Ids : parent[i]=1}
           receipt == [source |-> 1,scoreLeft |-> FALSE,uninstalled |-> TRUE,
                       hostRemoved |-> TRUE,children |-> children]
       IN /\ objects=departed
          /\ CheckpointTrashPost103(old,objects,{1},Fresh({1}),Ids,CheckpointPrinted103,CheckpointOwners103,Ids)
          /\ history=[key \in {<<"Movement",11>>} |-> receipt]
          /\ RecordHostDeparture103(Empty10,history,11,old,objects,1,101,Empty10)
    /\ frame=CheckpointFrameAt103(7)

Pass ==
    LET due == CheckpointHostedTargets103(objects,history,frame.point,Empty10,Empty10)
        nextId == frame.snapshotId+1
    IN /\ frame.point="10.3.1g"
       /\ objects'=Trashed(objects,due)
       /\ frame'=IF due={} THEN CheckpointNextFrame103(frame,nextId)
                 ELSE [frame EXCEPT !.snapshotId=nextId,!.hostPasses=@+1]
       /\ history'=MergeCheckpointDepartures103(history,CheckpointNewUninstallDepartures103(objects,due))
       /\ CheckpointHostedCleanup103(frame,frame',objects,objects',history,history',Empty10,Empty10,
                        Fresh(due),Ids \cup DOMAIN objects,CheckpointPrinted103,CheckpointOwners103,DOMAIN objects,nextId)
       /\ UNCHANGED <<parent,block10>>

Next == Pass \/ (frame.point="10.3.1h" /\ UNCHANGED allVars)
HostSpec == Begin /\ [][Next]_allVars /\ WF_allVars(Pass)

Ancestor(i) == IF i=0 THEN 0 ELSE parent[i]
Family == {i \in Ids : 1 \in {i,Ancestor(i),Ancestor(Ancestor(i)),
                                Ancestor(Ancestor(Ancestor(i))),Ancestor(Ancestor(Ancestor(Ancestor(i))))}}
Removed == {i \in Ids : i+100 \in DOMAIN objects}
ExpectedNext == {i \in Ids \ Removed : parent[i] \in Removed}
Cascade ==
    /\ DOMAIN objects=(Ids \ Removed) \cup {i+100 : i \in Removed}
    /\ \A i \in Removed : objects[i+100].zone="RunnerDiscard" /\ objects[i+100].host=0
    /\ \A i \in Ids \ Removed : objects[i]=StartingObjects(parent)[i]
    /\ frame.point="10.3.1g" => CheckpointHostedTargets103(objects,history,frame.point,Empty10,Empty10)=ExpectedNext
    /\ frame.point="10.3.1h" => Removed=Family
Drains == <> (frame.point="10.3.1h")
=============================================================================
