---------------------------- MODULE LaterTargetsMC ----------------------------
EXTENDS Section9
Empty == [id \in {} |-> id]
Targets1 == INSTANCE Section1 WITH s <- Empty, CardData <- Empty, InitialState <- Empty,
  Commands <- LAMBDA t : {}, CardOverride <- LAMBDA t, c, k : FALSE,
  CheckpointOverrideAllowed <- LAMBDA t, k : FALSE
LOCAL INSTANCE Section9MC WITH block9 <- 0

CONSTANT StaleMenu
VARIABLE s

Source == ObjectAbilitySource9(1)
Definition == [syntax |-> [id |-> 10, source |-> Source, controller |-> "Corp"],
               instructions |-> <<101,102>>]
Window == PaidWindowFixture95(100,"Paid","Corp")
Option == PaidOptionFixture95(Definition,Window)
Caller == StartedFixture92(Window,Option)
Paid == PaidCommittedFixture95(OpenPaidProcedure95(10,Definition,Option,Window,Caller.busyTransaction,"Play"),Empty,FALSE)
Objects == [id \in 1..4 |-> [installed |-> TRUE, eligible |-> id=2, amount |-> 0]]
BeforeFirstMenu == {Targets1!ObjectTarget(2)}

Menu(objects) ==
  LET table == [obj |-> objects]
      eligible == {Targets1!ObjectTarget(id) : id \in {i \in DOMAIN objects : objects[i].eligible}}
  IN {target \in eligible : Targets1!TargetExists(table,target,{}) /\ Targets1!DefaultTarget(table,target,"none",eligible)}

Plan(p,i,step,requires) ==
  OpenInstruction93(p.ability.instructions[i],"Ability",p.id,Source,"Play",i,"None",<<step>>,requires)
Receipt(plan,checkpoint) == PaidEntryFixture95(plan,checkpoint)
Targets(plan,selected,menu,wanted) ==
  [InstructionTargetsFixture93(plan) EXCEPT !.targets=selected,!.valid=Targets1!AnnouncementValid(selected,menu,wanted)]

Init ==
  s = [stage |-> "CostCheckpoint", p |-> Paid, plan |-> Plan(Paid,1,"Enable3",FALSE),
       stack |-> <<Caller>>, objects |-> Objects, firstMenu |-> Menu(Objects),
       choice |-> 0, reaction |-> "Unscheduled"]

CheckpointReady(p,id) ==
  [p EXCEPT !.checkpoint=id,!.phase=IF p.ability.lastFinished THEN "Complete" ELSE "Targets"]
Drain(id,withReaction,nextStage) ==
  LET p == s.p
      after == CheckpointReady(p,id)
      ledger == [checkpoints |-> [i \in {id} |-> [caller |-> PaidCheckpointCaller96(p)]],
                 instances |-> IF withReaction THEN
                   [i \in {901} |-> [checkpointId |-> id,member |-> [windowId |-> 902,interrupt |-> FALSE],status |-> s.reaction]]
                   ELSE Empty]
  IN /\ PaidCheckpointWithConditionals96(ledger,s.stack,p,after,s.objects,Empty,PaidCheckpointFixture95(p,id))
     /\ s'=[s EXCEPT !.p=after,!.stage=nextStage]

Enter(first) ==
  LET p == s.p
      plan == s.plan
      menu == IF first THEN {} ELSE IF StaleMenu THEN s.firstMenu ELSE Menu(s.objects)
      wanted == IF first THEN 0 ELSE 1
      entered == [p EXCEPT !.phase="Imminent",!.checkpoint=0,!.ability.phase="Imminent",
                        !.ability.cursor=IF first THEN @ ELSE @+1,!.ability.firstImminent=TRUE]
  IN \E selected \in SUBSET menu :
       LET imminent == [plan EXCEPT !.announced=TRUE,!.targets=selected,!.phase="Imminent"]
       IN /\ EnterPaidInstruction95(s.stack,p,entered,plan,imminent,Targets(plan,selected,menu,wanted),Receipt(plan,p.checkpoint))
          /\ s'=[s EXCEPT !.p=entered,!.plan=imminent,!.stage=IF first THEN "FirstImminent" ELSE "SecondImminent"]

StepReturn(plan) ==
  [tag |-> "InstructionStepReturn",instruction |-> plan.id,index |-> plan.cursor,
   step |-> plan.steps[plan.cursor],complete |-> TRUE]
CompletedPlan(plan) ==
  [plan EXCEPT !.cursor=2,!.completedSteps=plan.steps,!.phase="Complete"]
FirstStep ==
  LET after == [s.p EXCEPT !.phase="InstructionCheckpoint", !.ability.phase="Between"]
      chosen == IF Head(s.plan.steps)="Enable4" THEN 4 ELSE 3
  IN /\ CarryPaidInstruction95(s.stack,s.p,after,s.plan,CompletedPlan(s.plan),StepReturn(s.plan))
     /\ s'=[s EXCEPT !.p=after, !.plan=Plan(after,2,"PlaceOne",TRUE), !.stage="Reaction",
                !.choice=chosen, !.objects[chosen].eligible=TRUE, !.reaction="Pending"]

React ==
  s'=[s EXCEPT !.reaction="Complete", !.stage="InstructionCheckpoint", !.objects[2].eligible=FALSE]

InterruptId(plan) == 200 + plan.index
OpenInterrupt ==
  LET plan == s.plan
      id == InterruptId(plan)
      opening == [OpeningFixture92(id,"Interrupt",Caller.site,Empty,id,NoTimingRef9)
                    EXCEPT !.instruction=InstructionWindowRef93(plan)]
      window == TypedWindowFixture93(id,Caller.site,Empty,opening)
      used == IF plan.index=1 THEN {Caller.id} ELSE {Caller.id,201}
  IN /\ OpenPaidInstructionInterrupt95(s.stack,Append(s.stack,window),s.p,plan,id,Caller.site,Empty,opening,used)
     /\ s'=[s EXCEPT !.stack=Append(@,window), !.stage="Modifier"]
ModifyInstruction ==
  LET plan == s.plan
      w == WindowTop9(s.stack)
      ready == ReadyFixture92(w)
      option == PriorityOption9(99,"PaidInterrupt",ready.priority,999,0,ObjectAbilitySource9(1),0,{})
      legality == LegalityFixture92(ready,option)
      busy == StartPriorityOptionFrame9(ready,option,legality.transactionId)
      step == IF plan.index=1 THEN "Enable4" ELSE "PlaceTwo"
      change == [tag |-> "InstructionModification", instruction |-> plan.id, revision |-> plan.revision,
                 authorized |-> TRUE, steps |-> <<step>>]
      after == [plan EXCEPT !.revision=@+1, !.steps=change.steps]
  IN /\ CheckpointPriority9(s.stack,<<Caller,ready>>,CheckpointFixture92(w))
     /\ BeginPriorityOption9(<<Caller,ready>>,<<Caller,busy>>,option,s.objects,legality,EffectFixture92(w,{}, {999}))
     /\ AlterAbilityInstruction93(s.p.ability,plan,after,change)
     /\ CompletePriorityOption9(<<Caller,busy>>,<<Caller,CompletePriorityOptionFrame9(busy)>>,ReturnFixture92(busy))
     /\ s'=[s EXCEPT !.plan=after, !.stack= <<Caller,CompletePriorityOptionFrame9(busy)>>, !.stage="InterruptReceptions"]

CloseInterrupt ==
  LET w == WindowTop9(s.stack)
      ready == ReadyFixture92(w)
      pass == PassPriorityFrame9(ready)
      readyAgain == ReadyFixture92(pass)
      closed == PassPriorityFrame9(readyAgain)
      effect == [EffectFixture92(w,{},IF s.plan.revision=0 THEN {999} ELSE {}) EXCEPT !.revision=s.plan.revision+1]
  IN /\ CheckpointPriority9(s.stack,<<Caller,ready>>,CheckpointFixture92(w))
     /\ PassPriority9(<<Caller,ready>>,<<Caller,pass>>,ready.priority,effect)
     /\ CheckpointPriority9(<<Caller,pass>>,<<Caller,readyAgain>>,CheckpointFixture92(pass))
     /\ PassPriority9(<<Caller,readyAgain>>,<<Caller,closed>>,readyAgain.priority,effect)
     /\ s'=[s EXCEPT !.stack= <<Caller,closed>>, !.stage="InterruptReturn"]
ReturnInterrupt ==
  LET p == PaidResolvingFrame95(s.p)
      plan == [s.plan EXCEPT !.phase="Resolving"]
  IN /\ ResolvePaidAfterInterrupt95(s.stack,<<Caller>>,s.p,p,s.plan,plan,
           InstructionClearanceFixture93(s.plan,InterruptId(plan),0))
     /\ s'=[s EXCEPT !.p=p, !.plan=plan, !.stack= <<Caller>>,
           !.stage=IF plan.index=1 THEN "FirstResolve" ELSE "SecondResolve"]

SecondStep ==
  LET p == PaidFinishedFrame95(s.p)
      selected == s.plan.targets \cap Menu(s.objects)
      applied == Targets1!InstructionParts(FALSE,s.plan.targets,selected)
      amount == IF Head(s.plan.steps)="PlaceTwo" THEN 2 ELSE 1
  IN /\ CarryPaidInstruction95(s.stack,s.p,p,s.plan,CompletedPlan(s.plan),StepReturn(s.plan))
     /\ s'=[s EXCEPT !.p=p,!.plan=CompletedPlan(s.plan),!.stage="FinalCheckpoint",
           !.objects=[id \in DOMAIN @ |-> [@[id] EXCEPT !.amount=IF Targets1!ObjectTarget(id) \in applied THEN amount ELSE @]]]
ReturnPaid ==
  LET p == [s.p EXCEPT !.phase="Returned",!.ability.returned=TRUE]
      stack == <<CompletePriorityOptionFrame9(Caller)>>
  IN /\ FinishPaidProcedure95(s.stack,stack,s.p,p,PaidReturnFixture95(Caller,s.p.checkpoint))
     /\ s'=[s EXCEPT !.p=p,!.stack=stack,!.stage="Returned"]

Next ==
  CASE s.stage="CostCheckpoint" -> Drain(1,FALSE,"FirstTargets")
    [] s.stage="FirstTargets" -> Enter(TRUE)
    [] s.stage="FirstImminent" -> OpenInterrupt
    [] s.stage="FirstResolve" -> FirstStep
    [] s.stage="Reaction" -> React
    [] s.stage="InstructionCheckpoint" -> Drain(2,TRUE,"SecondTargets")
    [] s.stage="SecondTargets" -> Enter(FALSE)
    [] s.stage="SecondImminent" -> OpenInterrupt
    [] s.stage="Modifier" -> ModifyInstruction \/ (s.plan.index=1 /\ CloseInterrupt)
    [] s.stage="InterruptReceptions" -> CloseInterrupt
    [] s.stage="InterruptReturn" -> ReturnInterrupt
    [] s.stage="SecondResolve" -> SecondStep
    [] s.stage="FinalCheckpoint" -> Drain(3,FALSE,"Complete")
    [] s.stage="Complete" -> ReturnPaid
    [] s.stage="Returned" -> UNCHANGED s

Spec == Init /\ [][Next]_s /\ WF_s(Next)
LiveMenu ==
  s.plan.index=2 /\ s.plan.announced
  => /\ s.reaction="Complete"
     /\ s.choice \in {3,4}
     /\ s.plan.targets = {Targets1!ObjectTarget(s.choice)}
     /\ s.plan.targets = Menu(s.objects)
     /\ s.plan.targets \cap BeforeFirstMenu = {}
     /\ s.plan.index=2 /\ s.plan.id=102
WaitsForReaction == s.stage="Reaction" => ~(ENABLED (Drain(2,TRUE,"SecondTargets")))
SameCaller ==
  s.stage="Returned" =>
    /\ s.stack= <<CompletePriorityOptionFrame9(Caller)>>
    /\ s.p.ability.caller=Caller.id /\ s.p.ability.returned
    /\ s.plan.revision=1 /\ s.plan.completedSteps= <<"PlaceTwo">>
    /\ \A id \in DOMAIN s.objects : s.objects[id].amount=IF id=s.choice THEN 2 ELSE 0
Terminates == <>(s.stage="Returned")
NoBranch3 == ~(s.stage="Returned" /\ s.choice=3)
NoBranch4 == ~(s.stage="Returned" /\ s.choice=4)
=============================================================================
