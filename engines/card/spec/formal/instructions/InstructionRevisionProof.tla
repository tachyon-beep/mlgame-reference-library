---------------------- MODULE InstructionRevisionProof ----------------------
EXTENDS Sequences, Naturals, TLAPS

AlterImminentInstruction93(before,after,actualModification) ==
 /\ before.phase="Imminent" /\ actualModification.tag="InstructionModification"
 /\ actualModification.instruction=before.id /\ actualModification.revision=before.revision
 /\ actualModification.authorized /\ Len(actualModification.steps)>0
 /\ after=[before EXCEPT !.steps=actualModification.steps,!.revision=@+1]
BeginAtomicInstruction93(before,after,actualInterruptReturn) ==
 /\ before.phase="Imminent" /\ actualInterruptReturn.tag="InstructionInterruptReturn"
 /\ actualInterruptReturn.instruction=before.id /\ actualInterruptReturn.revision=before.revision /\ actualInterruptReturn.complete
 /\ after=[before EXCEPT !.phase="Resolving"]
CarryInstructionStep93(before,after,actualStep) ==
 /\ before.phase="Resolving" /\ actualStep.tag="InstructionStepReturn" /\ actualStep.instruction=before.id
 /\ actualStep.index=before.cursor /\ actualStep.step=before.steps[before.cursor] /\ actualStep.complete
 /\ after=[before EXCEPT !.completedSteps=Append(@,before.steps[before.cursor]),!.cursor=@+1,
       !.phase=IF before.cursor=Len(before.steps) THEN "Complete" ELSE "Resolving"]

THEOREM StaleClearanceRejected ==
    ASSUME NEW b, NEW m, NEW updated, NEW executing, NEW receipt,
           {"revision","steps"} \subseteq DOMAIN b, b.revision \in Nat,
           AlterImminentInstruction93(b,updated,m), receipt.revision=b.revision
    PROVE ~BeginAtomicInstruction93(updated,executing,receipt)
    BY SMT DEF AlterImminentInstruction93, BeginAtomicInstruction93

THEOREM CannotModifyExecutingInstruction ==
    ASSUME NEW before, NEW executing, NEW receipt, NEW changed, NEW modification,
           "phase" \in DOMAIN before, BeginAtomicInstruction93(before,executing,receipt)
    PROVE ~AlterImminentInstruction93(executing,changed,modification)
    BY SMT DEF BeginAtomicInstruction93, AlterImminentInstruction93

THEOREM OrderedReturn ==
    ASSUME NEW b, NEW a, NEW r,
           {"phase","cursor","completedSteps","steps"} \subseteq DOMAIN b,
           CarryInstructionStep93(b,a,r)
    PROVE /\ a.completedSteps=Append(b.completedSteps,r.step)
          /\ r.index=b.cursor /\ a.cursor=r.index+1 /\ a.steps=b.steps
          /\ a.phase=IF r.index=Len(b.steps) THEN "Complete" ELSE "Resolving"
    BY SMT DEF CarryInstructionStep93

CanonicalStep(b) ==
    [tag |-> "InstructionStepReturn", instruction |-> b.id, complete |-> TRUE,
     index |-> b.cursor, step |-> b.steps[b.cursor]]
ExpectedNext(b) ==
    [b EXCEPT !.completedSteps=Append(@,b.steps[b.cursor]),!.cursor=@+1,
       !.phase=IF b.cursor=Len(b.steps) THEN "Complete" ELSE "Resolving"]

THEOREM EveryCurrentStepHasReturn ==
    ASSUME NEW b, b.phase="Resolving", b.cursor \in 1..Len(b.steps)
    PROVE CarryInstructionStep93(b,ExpectedNext(b),CanonicalStep(b))
    BY DEF ExpectedNext, CanonicalStep, CarryInstructionStep93

THEOREM NoSkippedOccurrence ==
    ASSUME NEW b, NEW a, NEW r, NEW earlier, NEW later,
           earlier=b.cursor, later#earlier, r.index=later,
           b.steps[later]=b.steps[earlier]
    PROVE ~CarryInstructionStep93(b,a,r)
    BY DEF CarryInstructionStep93
=============================================================================
