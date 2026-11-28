---- MODULE NextInstructionProof ----
EXTENDS Sequences, Naturals, TLAPS

ContinueAbilityInstructions9(before,after,actualCheckpointAndAllNewerChainsComplete) ==
 /\ before.phase = "Between" /\ ~before.complete /\ before.cursor < Len(before.instructions)
 /\ actualCheckpointAndAllNewerChainsComplete
 /\ after = [before EXCEPT !.cursor = @+1,!.phase = "Imminent"]

InstructionPlanMatches93(plan,ability,index) ==
 /\ plan.origin="Ability" /\ plan.abilityInstance=ability.id /\ plan.source=ability.source /\ plan.sourceZone=ability.sourceZone
 /\ index \in 1..Len(ability.instructions) /\ plan.index=index /\ plan.id=ability.instructions[index]

InstructionPlanReady93(plan) ==
 /\ plan.phase="Planning" /\ plan.id \in Nat \ {0} /\ Len(plan.steps)>0
 /\ ~plan.requiresTargets \/ plan.announced
InstructionEntryReceipt93(plan,actualEntry) ==
 /\ actualEntry.tag="AbilityInstructionEntry" /\ actualEntry.abilityInstance=plan.abilityInstance
 /\ actualEntry.instruction=plan.id /\ actualEntry.index=plan.index /\ actualEntry.source=plan.source /\ actualEntry.sourceZone=plan.sourceZone

EnterNextAbilityInstruction93(beforeAbility,afterAbility,before,after,actualEntry) ==
 /\ InstructionPlanReady93(before) /\ InstructionPlanMatches93(before,beforeAbility,beforeAbility.cursor+1)
 /\ InstructionEntryReceipt93(before,actualEntry)
 /\ ContinueAbilityInstructions9(beforeAbility,afterAbility,actualEntry.checkpointAndAllNewerChainsComplete)
 /\ after=[before EXCEPT !.phase="Imminent"]

THEOREM NextEntryRequirements ==
    ASSUME NEW b, NEW a, NEW p, NEW q, NEW receipt,
           EnterNextAbilityInstruction93(b,a,p,q,receipt)
    PROVE /\ receipt.checkpointAndAllNewerChainsComplete
          /\ (p.requiresTargets => p.announced)
          /\ p.index=b.cursor+1 /\ receipt.index=p.index
          /\ receipt.instruction=b.instructions[b.cursor+1]
          /\ receipt.abilityInstance=b.id
    BY DEF EnterNextAbilityInstruction93, InstructionEntryReceipt93,
           ContinueAbilityInstructions9, InstructionPlanReady93, InstructionPlanMatches93

THEOREM NextEntryPreservesAnnouncement ==
    ASSUME NEW b, NEW a, NEW p, NEW q, NEW receipt,
           {"phase","targets"} \subseteq DOMAIN p,
           {"cursor","phase"} \subseteq DOMAIN b,
           EnterNextAbilityInstruction93(b,a,p,q,receipt)
    PROVE /\ q.targets=p.targets /\ q.phase="Imminent"
          /\ a.cursor=p.index /\ a.phase="Imminent"
    BY SMT DEF EnterNextAbilityInstruction93, ContinueAbilityInstructions9, InstructionPlanMatches93

THEOREM EligibleContinuationHasSuccessor ==
    ASSUME NEW b, NEW p, NEW receipt,
           b.phase="Between", ~b.complete, b.cursor<Len(b.instructions),
           receipt.checkpointAndAllNewerChainsComplete, InstructionEntryReceipt93(p,receipt),
           InstructionPlanReady93(p), InstructionPlanMatches93(p,b,b.cursor+1)
    PROVE EnterNextAbilityInstruction93(b,[b EXCEPT !.cursor=@+1, !.phase="Imminent"],
                  p,[p EXCEPT !.phase="Imminent"],receipt)
    BY DEF EnterNextAbilityInstruction93, ContinueAbilityInstructions9
====
