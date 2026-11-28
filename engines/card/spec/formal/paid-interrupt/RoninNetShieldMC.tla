---- MODULE RoninNetShieldMC ----
EXTENDS Section10

CONSTANT Fault
VARIABLE s
LOCAL Fixtures == INSTANCE Section9MC WITH block9 <- s

None == [i \in {} |-> i]
Ronin == "ronin"
Shield == "net_shield"
RoninSHA == "b3245f52c38f11c54bdd9ffca577a108e8b5b80898d7c8e1b185fc46a214755d"
ShieldSHA == "4d154c1b87d1106ce15a5a9f517c533aaa3d6185d9605816b5a06d6c253da88b"
Grip == 3..6
Advancement == 7..10
ShieldCredit == 12
RoninSource == ObjectAbilitySource9(1)
ShieldSource == ObjectAbilitySource9(2)
CallerId == 20
InterruptId == 21
ShieldInstance == 31

Card(c,side,kind,zone,loc,face,installed,rezzed) ==
 [card |-> c,form |-> "Card",side |-> side,kind |-> kind,zone |-> zone,loc |-> loc,
  face |-> face,installed |-> installed,rezzed |-> rezzed,host |-> 0,virtual |-> FALSE,marks |-> {}]
GripTitle(i) == IF i=6 THEN "diesel" ELSE "sure_gamble"
Board ==
 [i \in (1..10) \cup {ShieldCredit} |->
  CASE i=1 -> Card(Ronin,"Corp","Asset","Play","remote","Up",TRUE,TRUE)
    [] i=2 -> Card(Shield,"Runner","Program","Play","rig","Up",TRUE,FALSE)
    [] i \in Grip -> Card(GripTitle(i),"Runner","Event","RunnerHand","grip","Down",FALSE,FALSE)
    [] i=ShieldCredit -> [card |-> "none",form |-> "Counter",kind |-> "Credit",
                          zone |-> "RunnerCredits",host |-> 0,virtual |-> FALSE]
    [] OTHER -> Fixtures!PaidCounterFixture95("Advancement",1)]
CardFacts == [c \in {Ronin,Shield} |-> [side |-> IF c=Ronin THEN "Corp" ELSE "Runner",
                                      sourceSHA |-> IF c=Ronin THEN RoninSHA ELSE ShieldSHA]]
Owners == [c \in {GripTitle(i) : i \in Grip} |-> "Runner"]
Turn ==
 [id |-> 3,owner |-> "Corp",phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
  begunCounts |-> [p \in SetupPlayers |-> IF p="Corp" THEN 2 ELSE 1]]
Site == TurnPrioritySite9(Turn,"5.6.2b",CallerId,1,[turn |-> Turn,step |-> "5.6.2b"])
Cost == <<[kind |-> "SpendClicks",amount |-> 1],[kind |-> "TrashSource",amount |-> 1]>>
Definition ==
 LET syntax == [id |-> 100,kind |-> "Paid",side |-> "Corp",controller |-> "Corp",cardKind |-> "Asset",source |-> RoninSource,
                units |-> <<TextUnit93(1,"Condition","Cost",TRUE,0),TextUnit93(10,"Instruction","None",FALSE,0),
                            TextUnit93(11,"Restriction","AbilityUse",FALSE,0)>>,
                arrowAfterFlags |-> FALSE,subroutinePrefix |-> FALSE,paidPrefix |-> [present |-> TRUE,bold |-> TRUE,colon |-> TRUE]]
     iceRequirements == [subtypes |-> {},rezzed |-> FALSE,otherIds |-> {}]
 IN [syntax |-> syntax,activity |-> AbilityDefinition9(100,"Paid",RoninSource,"Printed"),
     triggerCost |-> Cost,instructions |-> <<700>>,instructionHasWould |-> FALSE,ruleTiming |-> "None",
     canBreakSubroutines |-> FALSE,refersApproachedIce |-> FALSE,refersEncounteredIce |-> FALSE,
     approachRequirements |-> iceRequirements,encounterRequirements |-> iceRequirements,
     interfaceSubtype |-> [present |-> FALSE,name |-> "None"],otherRestrictionIds |-> {},refersHosted |-> FALSE]
RoninOption == PriorityOption9(60,"Action","Corp",100,0,RoninSource,0,{})
ShieldOption == PriorityOption9(61,"ConditionalInterrupt","Runner",101,ShieldInstance,ShieldSource,0,{})
ShieldMembers ==
 [i \in {ShieldInstance} |-> ConditionalInstance9(i,101,ShieldSource,"Runner",FALSE,45,InterruptId,TRUE)]
OpeningPlan == OpenInstruction93(700,"Ability",130,RoninSource,"Play",1,"None",<<"DoNetDamage">>,FALSE)
InitialEffects ==
 [i \in {1} |-> [id |-> i,kind |-> "Damage",value |-> 3,damageType |-> "Net",
                 actor |-> "Corp",damageVerb |-> "Do",lineage |-> 1,baseController |-> "Corp",
                 targeted |-> FALSE,targetCard |-> 0,server |-> "None",
                 baseOrigin |-> RoninSource,sourceCard |-> Ronin,sourceSHA |-> RoninSHA,preventable |-> TRUE]]
Period == TimingRef9("Turn",Turn.id)
Criterion ==
 [kind |-> "Damage",subtype |-> "Net",actor |-> "Any",minimumPresent |-> TRUE,
  minimum |-> 1,serverPresent |-> FALSE,server |-> "None"]
ActionKey == CardActionKey5(1,100)
Top == WindowTop9(s.stack)

Init ==
 s=[stage |-> "OpenAction",objects |-> Board,used |-> DOMAIN Board,stack |-> <<>>,
    clicks |-> 1,action |-> None,paid |-> None,plan |-> OpeningPlan,
    effects |-> InitialEffects,would |-> NewWouldAccounting99,shieldUsed |-> FALSE,
    damage |-> None,history |-> None,departures |-> None,accepted |-> TRUE,passes |-> <<>>,returnToken |-> <<>>]

OpenAction ==
 /\ s.stage="OpenAction"
 /\ LET opening == Fixtures!OpeningFixture92(CallerId,"Action",Site,None,0,NoTimingRef9)
        window == Fixtures!WindowFixture92(CallerId,"Action",Site,None,0,NoTimingRef9)
    IN /\ OpenPriorityWindow9(s.stack,<<window>>,CallerId,"Action",Site,None,opening,{})
       /\ s'=[s EXCEPT !.stack= <<window>>,!.stage="ActionPriority"]

CheckpointPriority ==
 /\ s.stage \in {"ActionPriority","Interrupt"}
 /\ Top.stage="NeedCheckpoint"
 /\ LET checkpoint == [Fixtures!CheckpointFixture92(Top) EXCEPT !.id=100*Top.id+Top.reception]
        ready == ReplaceWindowTop9(s.stack,[Top EXCEPT !.stage="Ready",!.checkpoint=checkpoint.id])
    IN /\ CheckpointPriority9(s.stack,ready,checkpoint)
       /\ s'=[s EXCEPT !.stack=ready,!.stage=IF @="ActionPriority" THEN "Reserve" ELSE @]

AdvancementCount(objects) ==
 Cardinality({id \in DOMAIN objects : objects[id].form="Counter" /\ objects[id].kind="Advancement" /\ objects[id].host=1})
Reserve ==
 /\ s.stage="Reserve"
 /\ LET legality == Fixtures!LegalityFixture92(Top,RoninOption)
        stack == ReplaceWindowTop9(s.stack,StartPriorityOptionFrame9(Top,RoninOption,legality.transactionId))
        paid == OpenPaidProcedure95(130,Definition,RoninOption,Top,legality.transactionId,"Play")
        base == Fixtures!PaidContextFixture95(Definition,s.objects,Turn)
        context == [base EXCEPT !.ownRestrictions.results=[u \in {11} |-> AdvancementCount(s.objects)>=4]]
    IN /\ s.objects[1].card=Ronin /\ s.clicks>=1
       /\ ReservePaidAbility95(s.stack,stack,paid,paid.id,Definition,context,RoninOption,legality,{})
       /\ s'=[s EXCEPT !.stack=stack,!.paid=paid,!.stage="Pay",
                        !.returnToken= <<Top.id,Top.site.structure,RoninOption.id,legality.transactionId>>]

Pay ==
 /\ s.stage="Pay"
 /\ LET successors == [id \in {1} |-> 11]
        objects == DamageOwnerMoveMap104(s.objects,{1},successors,"Corp")
        departures == [key \in {<<"Movement",39>>} |->
                          [source |-> 1,scoreLeft |-> FALSE,uninstalled |-> TRUE,hostRemoved |-> TRUE,children |-> Advancement]]
        paid == Fixtures!PaidCommittedFixture95(s.paid,None,FALSE)
        action == NewAction5(130,"Corp",ActionKey)
        payment == Fixtures!PaidPaymentFixture95(s.paid,s.objects,objects,11,TRUE,FALSE)
    IN /\ s.clicks>=1 /\ AdvancementCount(s.objects)>=4
       /\ CardBatchTransfer8(s.objects,objects,{1},successors,s.used,"CorpDiscard","Up",[i \in {1} |-> "discard"])
       /\ PaidPhysicalHosted95(s.objects,1)=Advancement
       /\ RecordHostDeparture103(s.departures,departures,39,s.objects,objects,1,11,None)
       /\ PayPaidTrigger95(s.stack,s.paid,paid,s.objects,objects,None,None,None,s.used,payment,
              None,Fixtures!PaidUsesFixture95(s.paid),None,Fixtures!PaidTurnUsesFixture95(s.paid),1,{Fixtures!PaidUseFixture95(s.paid)})
       /\ ActionStart5(Turn,"Corp",TRUE,Cost,TRUE,paid.costPaid,TRUE,action.id,ActionKey,action)
       /\ s'=[s EXCEPT !.clicks=@-1,!.objects=objects,!.used=@ \cup {11},!.paid=paid,!.action=action,!.departures=departures,!.stage="CostCheckpoint"]

RoninHostCleanup(objects,id) ==
 LET atCleanup == [NewCheckpoint103(id,PaidCheckpointCaller96(s.paid),41,{Site.structure})
                     EXCEPT !.point="10.3.1g",!.owed=SubSeq(CheckpointStages103,7,12),
                            !.done=SetupRange(SubSeq(CheckpointStages103,1,6))]
     afterTrash == [atCleanup EXCEPT !.snapshotId=42,!.hostPasses=1]
     done == [afterTrash EXCEPT !.point="10.3.1h",!.owed=Tail(@),!.done=@ \cup {"10.3.1g"},!.snapshotId=43]
     processed == MergeCheckpointDepartures103(s.departures,CheckpointNewUninstallDepartures103(s.objects,Advancement))
     paid == [p \in {s.paid.id} |-> s.paid]
 IN /\ CheckpointHostedTargets103(s.objects,s.departures,"10.3.1g",None,paid)=Advancement
    /\ CheckpointHostedCleanup103(atCleanup,afterTrash,s.objects,objects,s.departures,processed,None,paid,
                                  None,s.used,None,None,{},42)
    /\ CheckpointHostedCleanup103(afterTrash,done,objects,objects,processed,processed,None,paid,
                                  None,s.used,None,None,{},43)
    /\ BankSpendReturn4(s.objects,objects,Advancement,TRUE)

PaidCheckpoint ==
 /\ s.stage \in {"CostCheckpoint","DamageCheckpoint"}
 /\ LET cost == s.stage="CostCheckpoint"
        id == IF cost THEN 40 ELSE 51
        paid == [s.paid EXCEPT !.checkpoint=id,!.phase=IF cost THEN "Targets" ELSE "Complete"]
        action == IF cost THEN [s.action EXCEPT !.status="Effects"] ELSE s.action
        objects == IF cost THEN [i \in DOMAIN s.objects \ Advancement |-> s.objects[i]] ELSE s.objects
    IN /\ PaidCheckpoint95(s.stack,s.paid,paid,objects,None,Fixtures!PaidCheckpointFixture95(s.paid,id))
       /\ IF cost THEN RoninHostCleanup(objects,id) /\ ActionEffectsBegin5(s.action,action,TRUE)
                   ELSE s.damage.phase="Complete"
       /\ s'=[s EXCEPT !.paid=paid,!.action=action,!.objects=objects,!.stage=IF cost THEN "Enter" ELSE "Return"]

Enter ==
 /\ s.stage="Enter"
 /\ LET paid == Fixtures!PaidImminentFrame95(s.paid)
        plan == [s.plan EXCEPT !.announced=TRUE,!.phase="Imminent"]
        targets == [Fixtures!InstructionTargetsFixture93(s.plan) EXCEPT !.targets={}]
    IN /\ EnterPaidInstruction95(s.stack,s.paid,paid,s.plan,plan,targets,Fixtures!PaidEntryFixture95(s.plan,s.paid.checkpoint))
       /\ s'=[s EXCEPT !.paid=paid,!.plan=plan,!.stage="OpenInterrupt"]

OpenInterrupt ==
 /\ s.stage="OpenInterrupt"
 /\ LET reference == InstructionWindowRef93(s.plan)
        groups == InitialWouldGroups99(s.plan.id,s.effects)
        group == <<s.plan.id,1>>
        snapshot == 44
        receipt == [tag |-> "CurrentExpectedWouldObservation",id |-> snapshot,contextId |-> s.plan.id,imminenceId |-> s.plan.id,
                    reference |-> reference,snapshotId |-> snapshot,effects |-> s.effects,groups |-> groups,
                    periods |-> {Period},order |-> <<1>>]
        witness == [group |-> group,descriptor |-> WouldDescriptor99(s.effects[1]),periods |-> {Period},
                    serial |-> 1,reference |-> reference,snapshotId |-> snapshot]
        owner == [imminenceId |-> s.plan.id,context |-> WouldContextKey99(reference)]
        would == [s.would EXCEPT !.groups=[g \in {group} |-> owner],!.evidence= <<witness>>,
                   !.serial=1,!.observationIds={snapshot},!.observations=[i \in {snapshot} |-> receipt],
                   !.latest=[i \in {s.plan.id} |-> receipt]]
        opening == [Fixtures!OpeningFixture92(InterruptId,"Interrupt",Site,ShieldMembers,45,NoTimingRef9)
                      EXCEPT !.instruction=reference]
        window == NewPriorityWindow9(InterruptId,"Interrupt",Site,ShieldMembers,45,NoTimingRef9,reference,1)
        stack == Append(s.stack,window)
    IN /\ RecordWouldDescriptors99(s.would,would,s.plan.id,s.plan.id,reference,snapshot,s.effects,groups,{Period},<<1>>,receipt)
       /\ WouldOrdinalAtCurrent99(would,group,Period,Criterion)=1
       /\ s.objects[2].card=Shield /\ s.objects[2].installed /\ s.objects[2].face="Up"
       /\ OpenPaidInstructionInterrupt95(s.stack,stack,s.paid,s.plan,InterruptId,Site,ShieldMembers,opening,{CallerId})
       /\ s'=[s EXCEPT !.stack=stack,!.would=would,!.stage="Interrupt"]

CurrentEffect ==
 [tag |-> "CurrentImminentEffect",windowId |-> Top.id,instruction |-> Top.instruction,
  revision |-> s.plan.revision+1,relevantConditional |-> Top.pending,paidInterruptAbilities |-> {}]
Pass ==
 /\ s.stage="Interrupt" /\ Top.stage="Ready"
 /\ LET window == PassPriorityFrame9(Top)
        stack == ReplaceWindowTop9(s.stack,window)
    IN /\ PassPriority9(s.stack,stack,Top.priority,CurrentEffect)
       /\ s'=[s EXCEPT !.stack=stack,!.passes=Append(@,Top.priority),!.stage=IF window.open THEN @ ELSE "ReturnInterrupt"]

UseShield ==
 /\ s.stage="Interrupt" /\ ActionablePriority9(s.stack)={"Runner"}
 /\ ShieldInstance \in Top.pending
 /\ LET legality == [Fixtures!LegalityFixture92(Top,ShieldOption)
                      EXCEPT !.costsPayable=BaseRunnerPoolIds106(s.objects)#{}]
        stack == ReplaceWindowTop9(s.stack,StartPriorityOptionFrame9(Top,ShieldOption,legality.transactionId))
    IN /\ BeginPriorityOption9(s.stack,stack,ShieldOption,s.objects,legality,CurrentEffect)
       /\ s'=[s EXCEPT !.stack=stack,!.stage="ShieldPayment"]

PayShield ==
 /\ s.stage="ShieldPayment" /\ Top.busy=ShieldOption
 /\ \E credit \in BaseRunnerPoolIds106(s.objects) :
    LET remaining == [id \in DOMAIN s.objects \ {credit} |-> s.objects[id]]
    IN /\ BankSpendReturn4(s.objects,remaining,{credit},TRUE)
       /\ s'=[s EXCEPT !.objects=IF Fault="SkipShieldPayment" THEN @ ELSE remaining,!.stage="ShieldEffect"]

PreventAndReturn ==
 /\ s.stage="ShieldEffect" /\ BaseRunnerPoolIds106(s.objects)={} /\ Top.busy=ShieldOption
 /\ LET effects == [s.effects EXCEPT ![1].value=@-1]
        stack == ReplaceWindowTop9(s.stack,CompletePriorityOptionFrame9(Top))
    IN /\ PreventExpectedAmount99(s.effects,effects,1,1)
       /\ CompletePriorityOption9(s.stack,stack,Fixtures!ReturnFixture92(Top))
       /\ s'=[s EXCEPT !.effects=effects,!.plan.revision=@+1,!.shieldUsed=TRUE,
                        !.stack=stack,!.passes= <<>>,!.stage="Interrupt"]

(* Keep the contract result in state so a rejected clearance becomes a
   counterexample with the exact boundary rather than an unexplained deadlock. *)
ReturnInterrupt ==
 /\ s.stage="ReturnInterrupt"
 /\ LET paid == Fixtures!PaidResolvingFrame95(s.paid)
        plan == [s.plan EXCEPT !.phase="Resolving"]
        stack == SubSeq(s.stack,1,Len(s.stack)-1)
        receipt == Fixtures!InstructionClearanceFixture93(s.plan,Top.id,Top.instruction.revision)
        clearance == IF Fault="StaleClearance" /\ s.shieldUsed THEN [receipt EXCEPT !.revision=0] ELSE receipt
        accepted == ResolvePaidAfterInterrupt95(s.stack,stack,s.paid,paid,s.plan,plan,clearance)
    IN s'=[s EXCEPT !.accepted=accepted,!.paid=paid,!.plan=plan,!.stack=stack,!.stage="BeginDamage"]

World == [id |-> 47,turn |-> Turn,objects |-> s.objects,outcome |-> "Playing"]
(* Isolate the map-to-packet bridge: the stale-amount control retains the
   live clearance/reference revision and changes only the expected map. *)
DamageEffects == IF Fault="OriginalAmount" THEN InitialEffects ELSE s.effects
DamageReference == InstructionWindowRef93(s.plan)
DamageContext ==
 [id |-> s.plan.id,imminenceId |-> s.plan.id,currentRef |-> DamageReference,currentWorld |-> World.id,
  phase |-> "Resolving",state |-> [effects |-> DamageEffects],actualEffects |-> ActualExpectedEffects99(DamageEffects)]
Packet ==
 [key |-> DamagePacketKey104(DamageContext,1),contextId |-> s.plan.id,imminenceId |-> s.plan.id,effectId |-> 1,
  reference |-> DamageReference,snapshotId |-> World.id,turnId |-> Turn.id,source |-> RoninSource,
  sourceCard |-> Ronin,sourceSHA |-> CardFacts[Ronin].sourceSHA,verb |-> "Do",responsible |-> "Corp",
  damageType |-> "Net",amount |-> DamageEffects[1].value]
BeginDamage ==
 /\ s.stage="BeginDamage" /\ s.accepted
 /\ LET frame == [packet |-> Packet,beforeObjects |-> s.objects,grip |-> DamageGrip104(s.objects),
                  selected |-> {},selectionOrder |-> <<>>,selections |-> <<>>,policy |-> [id |-> 0],
                  phase |-> "Selecting",outcome |-> "Playing",completion |-> [batchId |-> 0],finalObjects |-> None]
    IN /\ BeginDamage104(DamageContext,DamageReference,World,1,CardFacts,Packet,frame,{},"Playing",{})
       /\ s'=[s EXCEPT !.damage=frame,!.stage="Sample"]

SampleDamage ==
 /\ s.stage="Sample"
 /\ \E selected \in RandomDamageChoices104(s.damage.grip,s.damage.packet.amount):
       LET receipt == [tag |-> "ActualRandomDamageSelection",packet |-> s.damage.packet.key,reference |-> s.damage.packet.reference,
                       population |-> s.damage.grip,amount |-> s.damage.packet.amount,selected |-> selected,actor |-> "Corp"]
           frame == [s.damage EXCEPT !.selected=selected,!.selections= <<receipt>>,!.phase="ReadyToTrash"]
       IN /\ SelectDamageRandomBatch104(s.damage,frame,s.objects,selected,"Corp",receipt)
          /\ s'=[s EXCEPT !.damage=frame,!.stage="Publish"]

PublishDamage ==
 /\ s.stage="Publish"
 /\ LET successors == [id \in s.damage.selected |-> id+100]
        objects == DamageOwnerMoveMap104(s.objects,s.damage.selected,successors,"Runner")
        event == DamageSufferedEvent104(s.damage,50,successors)
        movement == MovementEvent8(50,"Trash",s.damage.selected)
        history == [i \in {50} |-> movement]
        frame == [s.damage EXCEPT !.phase="Complete",!.finalObjects=objects,
                  !.completion=[batchId |-> 50,damageEvent |-> event,movementEvent |-> movement]]
        complete == [s.plan EXCEPT !.completedSteps= <<"DoNetDamage">>,!.phase="Complete",!.cursor=2]
        step == [tag |-> "InstructionStepReturn",instruction |-> s.plan.id,index |-> 1,step |-> "DoNetDamage",complete |-> TRUE]
        paid == Fixtures!PaidFinishedFrame95(s.paid)
    IN /\ ResolveDamageBatch104(s.damage,frame,s.objects,objects,successors,s.used,Owners,None,s.history,history,50,{movement,event})
       /\ DamageBatchReadyForConditionals104(frame,objects,event)
       /\ CarryPaidInstruction95(s.stack,s.paid,paid,s.plan,complete,step)
       /\ s'=[s EXCEPT !.damage=frame,!.objects=objects,!.used=@ \cup {successors[id]: id \in DOMAIN successors},
                        !.history=history,!.paid=paid,!.plan=complete,!.stage="DamageCheckpoint"]

Return ==
 /\ s.stage="Return"
 /\ LET paid == [s.paid EXCEPT !.ability.returned=TRUE,!.phase="Returned"]
        action == [s.action EXCEPT !.status="Complete"]
        closed == ReplaceWindowTop9(s.stack,CompletePriorityOptionFrame9(Top))
        stack == IF Fault="WrongCaller" THEN [closed EXCEPT ![1].id=99] ELSE closed
        receipt == Fixtures!PaidReturnFixture95(Top,s.paid.checkpoint)
        accepted == FinishPaidProcedure95(s.stack,stack,s.paid,paid,receipt)
    IN /\ ActionComplete5(s.action,action,TRUE)
       /\ s'=[s EXCEPT !.accepted=accepted,!.paid=paid,!.action=action,!.stack=stack,!.stage="Returned"]

Next ==
 \/ OpenAction \/ CheckpointPriority \/ Reserve \/ Pay \/ PaidCheckpoint \/ Enter \/ OpenInterrupt
 \/ Pass \/ UseShield \/ PayShield \/ PreventAndReturn \/ ReturnInterrupt
 \/ BeginDamage \/ SampleDamage \/ PublishDamage \/ Return
 \/ (s.stage="Returned" /\ UNCHANGED s)

ClearanceUsesLiveRevision ==
 s.stage \in {"BeginDamage","Sample","Publish","DamageCheckpoint","Return"} =>
 /\ s.accepted /\ s.plan.revision=(IF s.shieldUsed THEN 1 ELSE 0)
 /\ s.passes=IF s.shieldUsed THEN <<"Runner","Corp">> ELSE <<"Corp","Runner">>
 /\ Len(s.stack)=1 /\ Top.id=CallerId /\ Top.busy=RoninOption /\ ActionablePriority9(s.stack)={}

HostedCleanupAtCostBarrier ==
 /\ (s.stage="CostCheckpoint" => Advancement \subseteq DOMAIN s.objects /\ 1 \notin DOMAIN s.objects)
 /\ (s.stage="Enter" => Advancement \cap DOMAIN s.objects={})

GripPreservedUntilDamage ==
 s.stage \in {"Interrupt","ShieldPayment","ShieldEffect","ReturnInterrupt","BeginDamage","Sample","Publish"} =>
 /\ DamageGrip104(s.objects)=Grip
 /\ \A id \in Grip : s.objects[id]=Board[id]

ShieldPaymentUsesPool ==
 /\ (s.stage="ShieldPayment" => BaseRunnerPoolIds106(s.objects)={ShieldCredit})
 /\ (s.stage="ShieldEffect" => BaseRunnerPoolIds106(s.objects)={} /\ ShieldCredit \notin DOMAIN s.objects)

FinalCallerReceivesDamage ==
 s.stage="Returned" =>
 LET amount == IF s.shieldUsed THEN 2 ELSE 3
     selected == s.damage.selected
     publicHeap == {id \in DOMAIN s.objects : s.objects[id].zone="RunnerDiscard"}
 IN /\ s.accepted /\ Len(s.stack)=1 /\ Top.id=s.returnToken[1] /\ Top.site.structure=s.returnToken[2]
    /\ Top.kind="Action" /\ Top.stage="Closed" /\ ~Top.open /\ Top.busy=NoPriorityOption9
    /\ s.paid.windowId=s.returnToken[1] /\ s.paid.option.id=s.returnToken[3] /\ s.paid.transaction=s.returnToken[4]
    /\ s.paid.ability.returned /\ ActionAllowsAdvance5(s.action)
    /\ s.clicks=0 /\ BaseRunnerPoolIds106(s.objects)=(IF s.shieldUsed THEN {} ELSE {ShieldCredit})
    /\ s.damage.packet.amount=amount /\ s.damage.completion.damageEvent.amount=amount
    /\ s.damage.packet.reference.revision=(IF s.shieldUsed THEN 1 ELSE 0)
    /\ Cardinality(selected)=amount /\ DamageGrip104(s.objects)=Grip \ selected
    /\ publicHeap={id+100 : id \in selected}
    /\ \A id \in selected : s.objects[id+100].card=Board[id].card
    /\ 1 \notin DOMAIN s.objects /\ s.objects[11].card=Ronin /\ s.objects[11].zone="CorpDiscard"
    /\ Advancement \cap DOMAIN s.objects={} /\ s.objects[2]=Board[2]

====
