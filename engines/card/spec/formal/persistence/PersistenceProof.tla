------------------------- MODULE PersistenceProof -------------------------
EXTENDS TLAPS
CONSTANTS CompleteRun6(_,_,_,_,_), PersistentRegistryWorldBound912(_,_),
          PersistentRunEndCaller912(_), PersistentRecognizedIds912(_,_),
          PersistentGeneratedIds912(_,_), PersistentGeneratedWindow912(_,_),
          PersistentCheckpointCompletion912(_,_,_), PersistentCheckpointBound912(_,_),
          PersistentDefinitionIdentity912(_,_), AbilityKey99(_), PersistentLiveKeys912(_)

PersistentApplicationAllowed912(registry,d,runId) ==
 /\ PersistentDefinitionIdentity912(registry,d)
 /\ LET key == AbilityKey99(d)
    IN IF key \notin DOMAIN registry.persistent THEN TRUE
       ELSE LET row == registry.persistent[key]
            IN row.definition=d /\ key \in PersistentLiveKeys912(registry) /\ row.runId#0 /\ runId=row.runId
PersistentGenerationAllowed912(registry,d,runId) ==
 /\ PersistentApplicationAllowed912(registry,d,runId)
 /\ AbilityKey99(d) \notin DOMAIN registry.persistent \/ registry.persistent[AbilityKey99(d)].creationOpen
PersistentCandidateAllowed912(registry,d,cp,eventId,scope) ==
 IF eventId=0 THEN PersistentGenerationAllowed912(registry,d,scope.runId)
 ELSE PersistentGenerationAllowed912(registry,d,cp.occurrences[eventId].run.id)

CutoffPersistentAtRunEnd912(before,after,ledger,cp,beforeEnd,afterEnd,events,expired,boundary) ==
 /\ CompleteRun6(beforeEnd,afterEnd,TRUE,events,expired)
 /\ PersistentRegistryWorldBound912(before,before.frontier.world)
 /\ before.frontier.world.control.run=afterEnd.run /\ cp.processingSnapshot.id=before.frontier.world.id
 /\ cp.id=ledger.lastCheckpoint /\ cp.id \in DOMAIN ledger.checkpoints
 /\ ledger.checkpoints[cp.id].caller=cp.caller /\ ledger.lastSnapshot=cp.processingSnapshot
 /\ cp.caller=PersistentRunEndCaller912(afterEnd.run.id)
 /\ \E id \in DOMAIN cp.occurrences :
       /\ cp.occurrences[id].kind="RunEnds" /\ cp.occurrences[id].run=afterEnd.run
       /\ cp.occurrences[id].actualEvent \in events /\ cp.occurrences[id].actualEvent=[tag |-> "RunEnds",runId |-> afterEnd.run.id]
 (* The full normal checkpoint execution through i-l is a PRIVATE typed
    shared-scheduler completion fact. Recognition alone at a is insufficient.
    Lost-before-window groups require a later explicit delivery contract;
    this bounded adapter never relabels those groups as NoReactionWindow. *)
 /\ PersistentRecognizedIds912(ledger,cp.id)=PersistentGeneratedIds912(ledger,cp.id)
 /\ boundary=[tag |-> "PersistentLastCreationCheckpoint",run |-> afterEnd.run,checkpointId |-> cp.id,caller |-> cp.caller,
       windowId |-> PersistentGeneratedWindow912(ledger,cp.id),completion |-> PersistentCheckpointCompletion912(ledger,cp,before.frontier.world)]
 /\ LET keys == {key \in DOMAIN before.persistent : before.persistent[key].phase="Persisting" /\ before.persistent[key].runId=afterEnd.run.id}
    IN /\ keys#{} /\ \A key \in keys : before.persistent[key].creationOpen
       /\ after=[before EXCEPT !.persistent=[key \in DOMAIN @ |-> IF key \in keys THEN
             [@[key] EXCEPT !.creationOpen=FALSE,!.endCheckpoint=cp.id,!.endWindow=boundary.windowId,!.endMembers=PersistentGeneratedIds912(ledger,cp.id)] ELSE @[key]]]
       /\ PersistentRegistryWorldBound912(after,after.frontier.world) /\ PersistentCheckpointBound912(after,ledger)
PersistentEndWindows912(registry,windowId) ==
 {key \in DOMAIN registry.persistent : registry.persistent[key].phase="Persisting" /\
   ~registry.persistent[key].creationOpen /\ registry.persistent[key].endCheckpoint#0 /\ registry.persistent[key].endWindow=windowId}

PersistentExpirationRegistry912(registry,keys) ==
 [registry EXCEPT !.persistent=[key \in DOMAIN @ |-> IF key \in keys THEN
    [@[key] EXCEPT !.phase="Expired",!.creationOpen=FALSE] ELSE @[key]]]

THEOREM LastRecognitionSealsCreation ==
    ASSUME NEW r, NEW next, NEW ledger, NEW cp, NEW oldRun, NEW endRun, NEW events,
           NEW expired, NEW b, NEW d, NEW k, k=AbilityKey99(d),
           "persistent" \in DOMAIN r, k \in DOMAIN r.persistent,
           {"phase","creationOpen","endCheckpoint","endWindow","endMembers","runId","definition"}
             \subseteq DOMAIN r.persistent[k],
           r.persistent[k].phase="Persisting", r.persistent[k].runId=endRun.run.id,
           r.persistent[k].definition=d, cp.id#0,
           CutoffPersistentAtRunEnd912(r,next,ledger,cp,oldRun,endRun,events,expired,b)
    PROVE /\ next.persistent[k].phase="Persisting" /\ next.persistent[k].definition=d
          /\ next.persistent[k].endMembers=PersistentGeneratedIds912(ledger,cp.id)
          /\ k \in PersistentEndWindows912(next,b.windowId)
          /\ \A other : other#b.windowId => k \notin PersistentEndWindows912(next,other)
          /\ \A runId : ~PersistentGenerationAllowed912(next,d,runId)
          /\ \A outside : outside # endRun.run.id => ~PersistentApplicationAllowed912(next,d,outside)
<1>1. k \in DOMAIN next.persistent
      /\ next.persistent[k].definition=d /\ next.persistent[k].phase="Persisting"
      /\ ~next.persistent[k].creationOpen /\ next.persistent[k].runId=endRun.run.id
      /\ next.persistent[k].endCheckpoint=cp.id /\ next.persistent[k].endWindow=b.windowId
      /\ next.persistent[k].endMembers=PersistentGeneratedIds912(ledger,cp.id)
  BY Zenon DEF CutoffPersistentAtRunEnd912
<1>2. \A runId : ~PersistentGenerationAllowed912(next,d,runId)
  BY <1>1, Zenon DEF PersistentGenerationAllowed912
<1>3. \A outside : outside # endRun.run.id => ~PersistentApplicationAllowed912(next,d,outside)
  BY <1>1, Zenon DEF PersistentApplicationAllowed912
<1>4. QED BY <1>1, <1>2, <1>3, Zenon DEF PersistentEndWindows912

THEOREM ExpiringWindowPreservesOtherRows ==
    ASSUME NEW r, NEW window, NEW k, "persistent" \in DOMAIN r, k \in DOMAIN r.persistent,
           {"phase","creationOpen"} \subseteq DOMAIN r.persistent[k]
    PROVE LET keys == PersistentEndWindows912(r,window)
              next == PersistentExpirationRegistry912(r,keys)
          IN IF k \in keys
             THEN next.persistent[k].phase="Expired" /\ ~next.persistent[k].creationOpen
             ELSE next.persistent[k]=r.persistent[k]
    BY Zenon DEF PersistentExpirationRegistry912
=============================================================================
