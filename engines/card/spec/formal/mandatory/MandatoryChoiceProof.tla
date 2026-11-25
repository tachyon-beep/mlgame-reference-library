------------------------ MODULE MandatoryChoiceProof ------------------------
EXTENDS Naturals, TLAPS

CONSTANTS MustSourceBound912(_,_,_,_), MustFeasibilityBound912(_,_,_,_),
          WouldContextKey99(_)

MustResourcePlanAffordable912(plan,world) ==
 /\ DOMAIN plan \subseteq DOMAIN world.resources
 /\ \A resource \in DOMAIN plan : plan[resource] \in Nat /\ plan[resource]<=world.resources[resource]

MustFullyResolvable912(declaration,world,feasibility) ==
 {option \in DOMAIN declaration.options :
   (declaration.form="Choice" \/ declaration.means="Any" \/ declaration.options[option].means=declaration.means) /\
   feasibility.options[option].ordinary.failures={} /\ feasibility.options[option].targetAlternatives#{} /\
   \E plan \in feasibility.options[option].paymentAlternatives : MustResourcePlanAffordable912(plan,world)}

MustAdditionalDeclineBound912(declaration,site,world,feasibility,decision) ==
 /\ declaration.form="Requirement" /\ decision.option \in DOMAIN declaration.options
 /\ declaration.means="Any" \/ declaration.options[decision.option].means=declaration.means
 /\ feasibility.options[decision.option].ordinary.failures={} /\ feasibility.options[decision.option].targetAlternatives#{}
 /\ decision.decline.tag="ActualAdditionalCostDecline" /\ decision.decline.declaration=declaration
 /\ decision.decline.site=site /\ decision.decline.snapshot=world /\ decision.decline.actor=declaration.actor
 /\ decision.decline.option=declaration.options[decision.option]
 /\ decision.decline.costs#{} /\ decision.decline.costs \subseteq declaration.options[decision.option].additionalCosts
DecideMust912(before,after,world,feasibility,decision,cardFacts) ==
 /\ before.id \in Nat \ {0} /\ before.phase="Choosing"
 /\ MustSourceBound912(before.declaration,before.site,world,cardFacts)
 /\ MustFeasibilityBound912(before.declaration,before.site,world,feasibility)
 /\ decision.tag="MustDecision" /\ decision.id \in Nat \ {0}
 /\ decision.requirement=before.id /\ decision.site=before.site /\ decision.snapshot=world /\ decision.actor=before.declaration.actor
 /\ decision.kind \in {"Choose","NoEffect","DeclineAdditional"}
 /\ LET feasible == MustFullyResolvable912(before.declaration,world,feasibility)
    IN /\ CASE decision.kind="Choose" -> decision.option \in feasible
             [] decision.kind="NoEffect" -> feasible={} /\ decision.option="None"
             [] OTHER -> MustAdditionalDeclineBound912(before.declaration,before.site,world,feasibility,decision)
       /\ after=[before EXCEPT !.phase="Committed",!.chosen=IF decision.kind="Choose" THEN decision.option ELSE "None",
            !.disposition=decision.kind,!.choiceSnapshot=world.id,!.feasibleAtChoice=feasible,!.decision=decision]

CompleteChosenMust912(before,after,actualReturn,completion) ==
 /\ before.phase="Resolving" /\ before.chosen \in DOMAIN before.declaration.options
 /\ actualReturn.tag="ExpectedEffectsProcedureReturn"
 /\ WouldContextKey99(actualReturn.instruction)=WouldContextKey99(before.result.entry.instruction)
 /\ actualReturn.instruction.revision>=before.result.entry.instruction.revision
 /\ actualReturn.complete /\ actualReturn.childrenReturned
 /\ completion.tag="MustChosenEffectReturn" /\ completion.requirement=before.id /\ completion.decision=before.decision
 /\ completion.entry=before.result.entry /\ completion.actualReturn=actualReturn
 /\ completion.originalAdditionalDeclines \subseteq before.declaration.options[before.chosen].additionalCosts
 /\ before.declaration.form="Choice" => completion.originalAdditionalDeclines={}
 /\ after=[before EXCEPT !.phase="Complete",!.result=completion]

CurrentDecision(b,w,d) ==
    /\ b.id \in Nat \ {0} /\ b.phase="Choosing"
    /\ d.tag="MustDecision" /\ d.id \in Nat \ {0}
    /\ d.requirement=b.id /\ d.site=b.site /\ d.snapshot=w /\ d.actor=b.declaration.actor

CommitRecord(b,w,f,d) ==
    [b EXCEPT !.phase="Committed", !.chosen=IF d.kind="Choose" THEN d.option ELSE "None",
     !.disposition=d.kind, !.choiceSnapshot=w.id,
     !.feasibleAtChoice=MustFullyResolvable912(b.declaration,w,f), !.decision=d]

THEOREM MandatoryChoiceMenu ==
    ASSUME NEW b, NEW w, NEW f, NEW d, NEW cards,
           CurrentDecision(b,w,d), b.declaration.form="Choice",
           MustSourceBound912(b.declaration,b.site,w,cards),
           MustFeasibilityBound912(b.declaration,b.site,w,f)
    PROVE LET feasible == MustFullyResolvable912(b.declaration,w,f)
          IN DecideMust912(b,CommitRecord(b,w,f,d),w,f,d,cards)
              <=> (d.kind="Choose" /\ d.option \in feasible)
                  \/ (d.kind="NoEffect" /\ feasible={} /\ d.option="None")
    BY Zenon DEF DecideMust912, CurrentDecision, CommitRecord, MustAdditionalDeclineBound912

THEOREM SpecifiedMeansExcludeOtherRoutes ==
    ASSUME NEW decl, NEW w, NEW f, NEW opt,
           decl.form="Requirement", decl.means#"Any",
           opt \in DOMAIN decl.options, decl.options[opt].means#decl.means
    PROVE opt \notin MustFullyResolvable912(decl,w,f)
    BY Zenon DEF MustFullyResolvable912

THEOREM ChoiceReturnPreservesDecision ==
    ASSUME NEW b, NEW after, NEW ret, NEW done,
           "chosen" \in DOMAIN b, "decision" \in DOMAIN b, "phase" \in DOMAIN b,
           b.declaration.form="Choice", CompleteChosenMust912(b,after,ret,done)
    PROVE /\ after.chosen=b.chosen /\ after.decision=b.decision /\ after.phase="Complete"
          /\ done.originalAdditionalDeclines={}
    BY Zenon DEF CompleteChosenMust912
=============================================================================
