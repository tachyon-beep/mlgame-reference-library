------------------------- MODULE PositionVacancyProof -------------------------
EXTENDS Integers, Sequences, TLAPS
CONSTANTS CheckpointAt103(_,_), CheckpointStageAdvance103(_,_,_,_)
CheckpointPendingIceServers103(installing) ==
 {installing[id].destination.server : id \in {id \in DOMAIN installing : installing[id].form="Card" /\ installing[id].kind="Ice" /\
       installing[id].destination.zone="Play" /\ installing[id].destination.area="Protecting"}}
CheckpointPositionCleanup103(before,after,layout,afterLayout,currentRunnerPosition,installing,newSnapshotId) ==
 /\ CheckpointAt103(before,"10.3.1i")
 /\ LET pendingServers==CheckpointPendingIceServers103(installing)
        remove=={p \in DOMAIN layout.slots : layout.slots[p].ice=0 /\ p#currentRunnerPosition /\ layout.slots[p].server \notin pendingServers}
    IN /\ afterLayout=[layout EXCEPT !.slots=[p \in DOMAIN layout.slots \ remove |->
          [layout.slots[p] EXCEPT !.retained=(p=currentRunnerPosition /\ layout.slots[p].ice=0)]],
          !.orders=[server \in DOMAIN @ |-> SelectSeq(layout.orders[server],LAMBDA p : p \notin remove)]]
       /\ CheckpointStageAdvance103(before,after,"10.3.1i",newSnapshotId)
ReleaseDepartedRunnerPosition6(before,after,oldPosition,newPosition) ==
    LET release == oldPosition # newPosition /\ oldPosition \in DOMAIN before.slots /\
                   before.slots[oldPosition].ice = 0 /\ before.slots[oldPosition].reservation = 0 /\
                   before.slots[oldPosition].retained
        remove == IF release THEN {oldPosition} ELSE {}
    IN after = [before EXCEPT !.slots = [p \in DOMAIN @ \ remove |-> before.slots[p]],
          !.orders = [s \in DOMAIN @ |-> SelectSeq(before.orders[s],LAMBDA p: p \notin remove)]]

Frame(b) == {"slots","orders"} \subseteq DOMAIN b
Vacant(b,p) == p \in DOMAIN b.slots /\ b.slots[p].ice=0

THEOREM ProtectingInstallWitness ==
    ASSUME NEW inst, NEW server
    PROVE (server \in CheckpointPendingIceServers103(inst)) <=>
          (\E i \in DOMAIN inst : inst[i].form = "Card" /\ inst[i].kind = "Ice"
             /\ inst[i].destination.zone = "Play" /\ inst[i].destination.area = "Protecting"
             /\ inst[i].destination.server = server)
BY DEF CheckpointPendingIceServers103

THEOREM SurvivingPositions ==
    ASSUME NEW b, NEW a, NEW c, NEW d, NEW cur, NEW inst, NEW snap, NEW p,
           Frame(b), CheckpointPositionCleanup103(c,d,b,a,cur,inst,snap)
    PROVE (p \in DOMAIN a.slots) <=>
          (p \in DOMAIN b.slots /\
           (b.slots[p].ice # 0 \/ p = cur \/ b.slots[p].server \in CheckpointPendingIceServers103(inst)))
BY DEF Frame, CheckpointPositionCleanup103

THEOREM EntireServerProtected ==
    ASSUME NEW b, NEW a, NEW c, NEW d, NEW cur, NEW inst, NEW snap,
           NEW p, NEW q, Frame(b), Vacant(b,p), Vacant(b,q),
           b.slots[p].server = b.slots[q].server,
           b.slots[p].server \in CheckpointPendingIceServers103(inst),
           CheckpointPositionCleanup103(c,d,b,a,cur,inst,snap)
    PROVE {p,q} \subseteq DOMAIN a.slots
BY SurvivingPositions DEF Vacant

THEOREM DepartureRemovesExactlyRetainedVacancy ==
    ASSUME NEW b, NEW a, NEW old, NEW next, Frame(b),
           ReleaseDepartedRunnerPosition6(b,a,old,next)
    PROVE DOMAIN a.slots = IF old # next /\ Vacant(b,old) /\ b.slots[old].reservation = 0 /\ b.slots[old].retained
                           THEN DOMAIN b.slots \ {old} ELSE DOMAIN b.slots
BY DEF Frame, Vacant, ReleaseDepartedRunnerPosition6
=============================================================================
