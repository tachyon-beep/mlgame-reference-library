--------------------------- MODULE RedirectProof ---------------------------
EXTENDS Integers, Sequences, TLAPS

NoRunRedirect6 == [phase |-> "None",phaseId |-> 0,step |-> "None",attacked |-> "None",position |-> "None"]
RunPhases6 == {"Initiation","Approach","Encounter","Movement","Success","RunEnds"}

RunTimingPresent6(r) == r.id # 0 /\ ~r.complete

RunPhaseEndEvent6(r) == [tag |-> "PhaseEnds",phase |-> r.phase,phaseId |-> r.phaseId,runId |-> r.id]
RunPhaseEndEventsOnce6(control) ==
    IF control.run.phaseId \in control.phaseEndedIds THEN {} ELSE {RunPhaseEndEvent6(control.run)}

RequestRunRedirect6(before,after,target,actualAuthorizedDirective,events) ==
    /\ RunTimingPresent6(before.run) /\ ~before.run.ending /\ actualAuthorizedDirective
    /\ before.redirect = NoRunRedirect6 /\ target.phase \in RunPhases6 \ {"RunEnds"}
    /\ target.phaseId \in Nat \ {0} /\ target.phaseId \notin before.run.usedPhaseIds
    /\ after = [before EXCEPT !.redirect = target,!.phaseStepsSkipped = TRUE,
         !.run.position = target.position,!.run.attacked = target.attacked,
         !.run.usedPhaseIds = @ \cup {target.phaseId},
         !.phaseEndedIds = IF before.paidOpen THEN @ ELSE @ \cup {before.run.phaseId},
         !.redirectStage = IF before.paidOpen THEN "PaidWindow" ELSE "Checkpoint",
         !.redirectCheckpointDue = ~before.paidOpen]
    /\ events = IF before.paidOpen THEN {} ELSE RunPhaseEndEventsOnce6(before)

FinishRedirectPaidWindow6(before,after,actualWindowIncludingReactionsComplete,events) ==
    /\ before.redirect # NoRunRedirect6 /\ before.redirectStage = "PaidWindow" /\ before.paidOpen
    /\ actualWindowIncludingReactionsComplete
    /\ after = [before EXCEPT !.paidOpen = FALSE,!.redirectStage = "Checkpoint",!.redirectCheckpointDue = TRUE,
         !.phaseEndedIds = @ \cup {before.run.phaseId}]
    /\ events = RunPhaseEndEventsOnce6(before)
FinishRedirectCheckpoint6(before,after,actualNormalCheckpointAndReactionsComplete) ==
    /\ before.redirect # NoRunRedirect6 /\ before.redirectStage = "Checkpoint" /\ before.redirectCheckpointDue
    /\ actualNormalCheckpointAndReactionsComplete
    /\ after = [before EXCEPT !.redirectStage = "Ready",!.redirectCheckpointDue = FALSE]
CommitRunRedirect6(before,after) ==
    /\ before.redirect # NoRunRedirect6 /\ before.redirectStage = "Ready" /\ ~before.redirectCheckpointDue
    /\ LET t == before.redirect
       IN after = [before EXCEPT !.run.phase = t.phase,!.run.step = t.step,!.run.phaseId = t.phaseId,
                  !.run.usedPhaseIds = @ \cup {t.phaseId},
                  !.redirect = NoRunRedirect6,!.redirectStage = "None",!.phaseStepsSkipped = FALSE]

ReturnForcedEncounter6(before,after,r,afterRun,caller,completedIds,afterCompletedIds) ==
    /\ Len(before) > 0 /\ before[Len(before)].forced /\ before[Len(before)].stage = "Complete"
    /\ caller = before[Len(before)].caller
    /\ after = SubSeq(before,1,Len(before)-1) /\ afterRun = r
    /\ afterCompletedIds = completedIds \cup {before[Len(before)].id}
ForcedInstructionFinished6(waitingEncounter,completedEncounterIds) == waitingEncounter \in completedEncounterIds
MoveRunDuringForcedEncounter6(before,after,runBefore,runAfter,actualUnderlyingRunMovement) ==
    /\ Len(before) > 0 /\ before[Len(before)].forced /\ before[Len(before)].stage # "Complete"
    /\ actualUnderlyingRunMovement /\ after = before

THEOREM ForcedHelperIgnoresRunArguments ==
    ASSUME NEW stack, NEW next, NEW a, NEW b, NEW c, NEW d, NEW authorized
    PROVE MoveRunDuringForcedEncounter6(stack,next,a,b,authorized)
          <=> MoveRunDuringForcedEncounter6(stack,next,c,d,authorized)
    BY DEF MoveRunDuringForcedEncounter6

THEOREM PaidRedirectDuringForced ==
    ASSUME NEW stack, NEW nextStack, NEW ctl, NEW pending, NEW target, NEW ev,
           "run" \in DOMAIN ctl, "redirectStage" \in DOMAIN ctl,
           {"position","attacked","id","phase","step","phaseId"} \subseteq DOMAIN ctl.run,
           ctl.paidOpen,
           MoveRunDuringForcedEncounter6(stack,nextStack,ctl.run,pending.run,
              RequestRunRedirect6(ctl,pending,target,TRUE,ev))
    PROVE /\ nextStack=stack /\ pending.run.id=ctl.run.id
          /\ pending.run.position=target.position /\ pending.run.attacked=target.attacked
          /\ pending.run.phase=ctl.run.phase /\ pending.run.step=ctl.run.step
          /\ pending.run.phaseId=ctl.run.phaseId /\ ev={}
          /\ pending.redirectStage="PaidWindow"
          /\ \A premature : ~CommitRunRedirect6(pending,premature)
<1>1. nextStack=stack /\ RequestRunRedirect6(ctl,pending,target,TRUE,ev)
  BY DEF MoveRunDuringForcedEncounter6
<1>2. pending.redirectStage="PaidWindow"
  BY <1>1, Zenon DEF RequestRunRedirect6
<1>3. \A premature : ~CommitRunRedirect6(pending,premature)
  BY <1>2, Zenon DEF CommitRunRedirect6
<1>4. QED BY <1>1, <1>2, <1>3, Zenon DEF RequestRunRedirect6

THEOREM DrainingWindowStillNeedsCheckpoint ==
    ASSUME NEW pending, NEW closed, NEW ev, NEW drained,
           {"redirectStage","redirectCheckpointDue"} \subseteq DOMAIN pending,
           FinishRedirectPaidWindow6(pending,closed,drained,ev)
    PROVE /\ closed.redirectStage="Checkpoint" /\ closed.redirectCheckpointDue
          /\ \A premature : ~CommitRunRedirect6(closed,premature)
<1>1. closed.redirectStage="Checkpoint" /\ closed.redirectCheckpointDue
  BY Zenon DEF FinishRedirectPaidWindow6
<1>2. QED BY <1>1, Zenon DEF CommitRunRedirect6

THEOREM CommitAfterCheckpoint ==
    ASSUME NEW closed, NEW ready, NEW done, NEW drained,
           {"run","redirect","redirectStage","redirectCheckpointDue"} \subseteq DOMAIN closed,
           {"phase","step","phaseId","attacked","position","id"} \subseteq DOMAIN closed.run,
           FinishRedirectCheckpoint6(closed,ready,drained), CommitRunRedirect6(ready,done)
    PROVE /\ done.run.phase=closed.redirect.phase /\ done.run.step=closed.redirect.step
          /\ done.run.phaseId=closed.redirect.phaseId /\ done.run.id=closed.run.id
          /\ done.run.position=closed.run.position /\ done.run.attacked=closed.run.attacked
          /\ done.redirect=NoRunRedirect6
<1>1. ready.run=closed.run /\ ready.redirect=closed.redirect
  BY Zenon DEF FinishRedirectCheckpoint6
<1>2. DOMAIN ready=DOMAIN closed BY Zenon DEF FinishRedirectCheckpoint6
<1>3. QED BY <1>1, <1>2, Zenon DEF CommitRunRedirect6

THEOREM ReturningChildUsesCurrentRun ==
    ASSUME NEW stack, NEW rest, NEW runNow, NEW afterRun, NEW caller, NEW completed, NEW afterIds,
           ReturnForcedEncounter6(stack,rest,runNow,afterRun,caller,completed,afterIds)
    PROVE /\ afterRun=runNow /\ caller=stack[Len(stack)].caller
          /\ rest=SubSeq(stack,1,Len(stack)-1)
          /\ \A k : ForcedInstructionFinished6(k,afterIds)
                   <=> (k=stack[Len(stack)].id \/ ForcedInstructionFinished6(k,completed))
    BY Zenon DEF ReturnForcedEncounter6, ForcedInstructionFinished6
=============================================================================
