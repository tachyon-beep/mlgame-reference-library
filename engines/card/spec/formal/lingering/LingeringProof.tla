--------------------------- MODULE LingeringProof ---------------------------
EXTENDS Naturals, Sequences, TLAPS

(* Observe and cleanup below are verbatim Section9 operators. The
   lifecycle works for every interpretation of the duration policy. *)
CONSTANT LingeringWantsActive910(_,_,_)

ObserveLingeringEffects910(before,world) ==
 [id \in DOMAIN before |-> IF before[id].status="Expired" \/ ~LingeringWantsActive910(before[id],before,world)
                         THEN [before[id] EXCEPT !.status="Expired"] ELSE before[id]]
ObserveLingering910(before,after,world) ==
 /\ world.id \in Nat \ {0}
 /\ after=[before EXCEPT !.effects=ObserveLingeringEffects910(@,world)]
ActiveLingeringIds910(registry,world) ==
 {id \in DOMAIN registry.effects : registry.effects[id].status="Active" /\ LingeringWantsActive910(registry.effects[id],registry.effects,world)}

LingeringCheckpointFrame910(ledger,cp,world) ==
 [tag |-> "LingeringCheckpointCursor",checkpointId |-> cp.id,caller |-> ledger.checkpoints[cp.id].caller,
  recognition |-> cp,snapshotId |-> world.id,point |-> "10.3.1b",returned |-> FALSE]
OpenLingeringCheckpoint910(ledger,cp,world,frame) ==
 /\ cp.id \in DOMAIN ledger.checkpoints /\ cp.tag="ConditionalCheckpoint" /\ cp.point="10.3.1a"
 /\ ledger.lastCheckpoint=cp.id /\ ledger.checkpoints[cp.id].caller=cp.caller
 /\ ledger.serial=cp.serial /\ ledger.lastSnapshot=cp.processingSnapshot
 /\ world.id=cp.processingSnapshot.id /\ world.objects=cp.processingSnapshot.objects
 /\ frame=LingeringCheckpointFrame910(ledger,cp,world)
CleanupLingering910(before,after,ledger,world,frame,afterFrame,actualCleanup) ==
 /\ OpenLingeringCheckpoint910(ledger,frame.recognition,world,frame)
 /\ frame.checkpointId \notin before.cleanupIds /\ ~frame.returned
 /\ before.effects=ObserveLingeringEffects910(before.effects,world)
 /\ actualCleanup.tag="LingeringCheckpointCleanup" /\ actualCleanup.frame=frame
 /\ actualCleanup.expired={id \in DOMAIN before.effects : before.effects[id].status="Expired"}
 /\ actualCleanup.complete
 /\ after=[before EXCEPT !.effects=[id \in DOMAIN @ \ actualCleanup.expired |-> @[id]],!.cleanupIds=@ \cup {frame.checkpointId}]
 /\ afterFrame=[frame EXCEPT !.returned=TRUE,!.point="10.3.1c"]

Marked(reg,id) ==
    /\ "effects" \in DOMAIN reg /\ id \in DOMAIN reg.effects
    /\ "status" \in DOMAIN reg.effects[id]
    /\ reg.effects[id].status="Expired"

THEOREM ObservationKeepsExpiry ==
    ASSUME NEW reg, NEW next, NEW world, NEW id,
           Marked(reg,id), ObserveLingering910(reg,next,world)
    PROVE Marked(next,id) /\ id \notin ActiveLingeringIds910(next,world)
    BY Zenon DEF Marked, ObserveLingering910, ObserveLingeringEffects910, ActiveLingeringIds910

THEOREM DurationFailureMarksExpiry ==
    ASSUME NEW reg, NEW next, NEW world, NEW id,
           "effects" \in DOMAIN reg, id \in DOMAIN reg.effects,
           "status" \in DOMAIN reg.effects[id],
           ~LingeringWantsActive910(reg.effects[id],reg.effects,world),
           ObserveLingering910(reg,next,world)
    PROVE Marked(next,id)
    BY Zenon DEF Marked, ObserveLingering910, ObserveLingeringEffects910

VARIABLE registry
ObservationStep == \E world : ObserveLingering910(registry,registry',world)

THEOREM ObservationsCannotRevive ==
    ASSUME NEW CONSTANT id
    PROVE Marked(registry,id) /\ [][ObservationStep]_registry => []Marked(registry,id)
<1>1. Marked(registry,id) /\ [ObservationStep]_registry => Marked(registry,id)'
  BY ObservationKeepsExpiry, Zenon DEF ObservationStep
<1>2. QED BY <1>1, PTL

THEOREM CheckpointRemovesExactlyExpired ==
    ASSUME NEW reg, NEW next, NEW ledger, NEW world, NEW frame, NEW cursor, NEW receipt,
           "effects" \in DOMAIN reg, "cleanupIds" \in DOMAIN reg,
           CleanupLingering910(reg,next,ledger,world,frame,cursor,receipt)
    PROVE /\ DOMAIN next.effects = {id \in DOMAIN reg.effects : reg.effects[id].status # "Expired"}
          /\ \A id \in DOMAIN next.effects : next.effects[id]=reg.effects[id]
          /\ next.cleanupIds=reg.cleanupIds \cup {frame.checkpointId}
          /\ frame.checkpointId \notin reg.cleanupIds
          /\ cursor.returned /\ cursor.point="10.3.1c"
<1>1. receipt.expired={id \in DOMAIN reg.effects : reg.effects[id].status="Expired"}
  BY DEF CleanupLingering910
<1>2. next.effects=[id \in DOMAIN reg.effects \ receipt.expired |-> reg.effects[id]]
  BY Zenon DEF CleanupLingering910
<1>3. DOMAIN next.effects={id \in DOMAIN reg.effects : reg.effects[id].status # "Expired"}
  BY <1>1, <1>2, Zenon
<1>4. \A id \in DOMAIN next.effects : next.effects[id]=reg.effects[id]
  BY <1>2, Zenon
<1>5. cursor.returned /\ cursor.point="10.3.1c"
  BY Zenon DEF CleanupLingering910, OpenLingeringCheckpoint910, LingeringCheckpointFrame910
<1>6. QED BY <1>3, <1>4, <1>5, Zenon DEF CleanupLingering910

CONSTANTS SubIds6(_), LifetimeAuthorityValid910(_), RememberedChoices910(_,_,_,_)

LifetimeFrontier910(a,position) ==
 LET order == SubSeq(a.order,1,position)
 IN [position |-> position,order |-> order,world |-> a.worlds[order[position]],
     worlds |-> [id \in SubIds6(order) |-> a.worlds[id]],
     transitions |-> [id \in SubIds6(Tail(order)) |-> a.transitions[id]]]

LifetimeFrontierBound910(registry,a) ==
 /\ LifetimeAuthorityValid910(a) /\ "frontier" \in DOMAIN registry
 /\ registry.frontier.position \in 1..Len(a.order)
 /\ registry.frontier=LifetimeFrontier910(a,registry.frontier.position)
LifetimeReady910(registry,a) ==
 LifetimeFrontierBound910(registry,a) /\ registry.frontier.position=Len(a.order)
NextLifetimeWorld910(registry,a) == a.worlds[a.order[registry.frontier.position+1]]
(* Catch-up consumes exactly the next immutable journal row, even when the
   authoritative head is further ahead. Reads remain blocked until caught up.
   This lifetime-only adapter is for worlds with no maintained delayed rows;
   the full conditional publication adapter below must be used otherwise. *)
PublishNextLifetime910(before,after,a) ==
 /\ LifetimeFrontierBound910(before,a) /\ before.frontier.position<Len(a.order)
 /\ ~\E id \in DOMAIN before.effects : before.effects[id].kind="Delayed"
 /\ LET next == NextLifetimeWorld910(before,a)
        local == [after EXCEPT !.frontier=before.frontier]
    IN /\ a.transitions[next.id].before=before.frontier.world
       /\ ObserveLingering910(before,local,next)
       /\ after.frontier=LifetimeFrontier910(a,before.frontier.position+1)
ReadRememberedChoices910(registry,a,source,key,receipt) ==
 /\ LifetimeReady910(registry,a)
 /\ receipt=[tag |-> "CurrentRememberedChoices",worldId |-> a.current.id,source |-> source,key |-> key,
              values |-> RememberedChoices910(registry,a.current,source,key)]

THEOREM PublicationConsumesNextObservation ==
    ASSUME NEW before, NEW after, NEW a, NEW id,
           "effects" \in DOMAIN before, id \in DOMAIN before.effects,
           "status" \in DOMAIN before.effects[id], PublishNextLifetime910(before,after,a)
    PROVE /\ after.frontier.position=before.frontier.position+1
          /\ LET world == a.worlds[a.order[before.frontier.position+1]]
             IN (Marked(before,id) \/ ~LingeringWantsActive910(before.effects[id],before.effects,world))
                 => Marked(after,id)
<1> DEFINE world == NextLifetimeWorld910(before,a)
           local == [after EXCEPT !.frontier=before.frontier]
<1>1. after.frontier.position=before.frontier.position+1
  <2>1. after.frontier=LifetimeFrontier910(a,before.frontier.position+1)
    BY DEF PublishNextLifetime910
  <2>2. LifetimeFrontier910(a,before.frontier.position+1).position=before.frontier.position+1
    BY DEF LifetimeFrontier910
  <2>3. QED BY <2>1, <2>2
<1>2. ObserveLingering910(before,local,world)
  BY DEF PublishNextLifetime910
<1>3. (Marked(before,id) \/ ~LingeringWantsActive910(before.effects[id],before.effects,world)) => Marked(local,id)
  BY <1>2, DurationFailureMarksExpiry, ObservationKeepsExpiry, Zenon
<1>4. Marked(local,id) => Marked(after,id) BY Zenon DEF local, Marked
<1>5. QED BY <1>1, <1>3, <1>4 DEF world, NextLifetimeWorld910

THEOREM ChoiceReadNeedsCurrentJournal ==
    ASSUME NEW reg, NEW a, NEW source, NEW key, NEW receipt,
           ReadRememberedChoices910(reg,a,source,key,receipt)
    PROVE /\ reg.frontier.position=Len(a.order)
          /\ receipt.worldId=a.current.id
          /\ receipt.values=RememberedChoices910(reg,a.current,source,key)
    BY Zenon DEF ReadRememberedChoices910, LifetimeReady910
=============================================================================
