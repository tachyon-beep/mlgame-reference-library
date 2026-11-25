---- MODULE BlackstonePaymentMC ----
EXTENDS EliRunMC

CONSTANT Fault
VARIABLE pay
Blackstone == 802
Cloak == 803
Cyberfeeder == 804
Lockpick == 805
Nasir == 806
PrintSHA(id) ==
 CASE id=Blackstone -> "312b5b224aaf2aced97e69dee601fa40077d7bbc7b8ba1a855483cf47eb58c44"
   [] id=Cloak -> "d0e7066049f18a8be70076328c492b82a3e6863ce2e9728a860164f9ef441316"
   [] id=Cyberfeeder -> "4b174d9e60e77331937a213fe0c26ce2ace3f04ecc36ee8b58a3aa86963bd0b6"
   [] id=Lockpick -> "34230a9df1e4f673f309b25a82be9648c583a32a7b3f92ac1f6f67ea978d778d"
   [] id=Nasir -> "8fb33ee97c65e7325ae983667596b1eb1ca048360be35dd926f651ae3e847322"
RigRow(id) ==
 [card |-> id+1000, sourceSHA |-> PrintSHA(id), form |-> "Card", side |-> Runner,
  zone |-> IF id=Nasir THEN "RunnerIdentity" ELSE "Play",
  kind |-> IF id=Nasir THEN "Identity" ELSE IF id \in {Blackstone,Cloak} THEN "Program" ELSE "Hardware",
  subtypes |-> CASE id \in {Cloak,Lockpick} -> {"Stealth"} [] id=Blackstone -> {"Icebreaker","Fracter"} [] OTHER -> {},
  face |-> "Up", installed |-> id#Nasir, rezzed |-> FALSE, host |-> 0]
Rig(withCloak) ==
 [id \in {Blackstone,Cyberfeeder,Lockpick,Nasir} \cup (IF withCloak THEN {Cloak} ELSE {}) |-> RigRow(id)]
RecurringHosts(objects) ==
 {id \in DOMAIN objects : objects[id].form="Card" /\ objects[id].side=Runner /\ objects[id].installed /\
    id \in {Cloak,Lockpick,Cyberfeeder} /\ objects[id].sourceSHA=PrintSHA(id)}
CreditRow(host,zone) ==
 [card |-> "none",form |-> "Counter", kind |-> "Credit",side |-> Runner,zone |-> zone,
  creditLocation |-> IF host=0 THEN "RunnerPool" ELSE "Hosted",host |-> host,virtual |-> FALSE]
PaymentVars == <<eliVars,pay>>
PaymentInit ==
 /\ EliInit
 /\ \E withCloak \in BOOLEAN :
    pay=[stage |-> "Prefix", withCloak |-> withCloak, rig |-> Rig(withCloak), refilled |-> FALSE,
         encounter |-> <<>>, window |-> <<>>, lost |-> {}, retained |-> {}, gained |-> {},
         lossEvent |-> EmptyRemoteMap, spendEvents |-> {}, selected |-> {}, menuAtOffer |-> {},
         payment |-> EmptyRemoteMap, procedure |-> EmptyRemoteMap, uses |-> EmptyRemoteMap,
         turnUses |-> EmptyRemoteMap, ledger |-> EmptyRemoteMap, strength |-> 3, initialPool |-> 0,
         costCP |-> 0, finalCP |-> 0, expires |-> 0, replayDenied |-> FALSE]
RefillDue ==
 pay.stage="Prefix" /\ ~pay.refilled /\ flow.status="RunnerRefill" /\ cursor.turn.owner=Runner
RefillRig ==
 /\ RefillDue
 /\ LET hosts == RecurringHosts(pay.rig)
        added == [id \in {host+100 : host \in hosts} |-> CreditRow(id-100,"Play")]
        result == ReplacementOverlay99(pay.rig,added)
    IN /\ \A host \in hosts : RunnerRefillAtStep5(cursor,0,1,1,TRUE)
       /\ BankMintProjection4(pay.rig,result,added,Cardinality(hosts),"Credit",DOMAIN pay.rig,
                                [kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
       /\ pay'=[pay EXCEPT !.rig=result,!.refilled=TRUE]
 /\ UNCHANGED eliVars
StartNasir ==
 /\ pay.stage="Prefix" /\ eli.stage="OpenEncounter" /\ EliIsRezzed /\ pay.refilled
 /\ LET r == remote.run
        f == OpenEncounter6(r.phaseId,EliObject,r.id,FALSE,<<"Run",r.id>>,EliSubs)
        begun == [f EXCEPT !.stage="BeginReactions"]
        pool == board.pool[Runner]
        poolObjects == [id \in 1001..(1000+pool) |-> CreditRow(0,"RunnerCredits")]
        objects == ReplacementOverlay99(ReplacementOverlay99(remote.objects,pay.rig),poolObjects)
        event == [tag |-> "EncounterIce",encounterId |-> f.id,ice |-> EliObject,runId |-> r.id]
    IN /\ eli.rez.returned /\ eli.rez.object=EliObject /\ eli.approach.id \in r.usedPhaseIds
       /\ BeginEncounter6(f,begun,remote.objects[EliObject].rezzed,{event})
       /\ pay'=[pay EXCEPT !.stage="LosePool",!.encounter=begun,!.initialPool=pool]
       /\ remote'=[remote EXCEPT !.objects=objects]
 /\ UNCHANGED <<roundVars,eli>>
PaymentPrefix ==
 /\ pay.stage="Prefix" /\ ~RefillDue /\ eli.stage#"OpenEncounter"
 /\ EliNext /\ eli'.funding="Ordinary" /\ eli'.delay=0
 /\ UNCHANGED pay
HostedCredits(objects) ==
 {id \in DOMAIN objects : objects[id].form="Counter" /\ objects[id].kind="Credit" /\ objects[id].host#0}
RemoveKeyBatch(objects,ids) == [id \in DOMAIN objects \ ids |-> objects[id]]
LoseNasirPool ==
 /\ pay.stage="LosePool"
 /\ remote.objects[Nasir]=RigRow(Nasir)
 /\ LET pool == BaseRunnerPoolIds106(remote.objects)
        result == RemoveKeyBatch(remote.objects,pool)
        event == [tag |-> IF Fault="LossIsSpend" THEN "CreditsSpent" ELSE "CreditsLost",
                  player |-> Runner,source |-> ObjectAbilitySource9(Nasir),counters |-> pool,amount |-> Cardinality(pool)]
    IN /\ board'=[board EXCEPT !.pool[Runner]=0]
       /\ remote'=[remote EXCEPT !.objects=result]
       /\ pay'=[pay EXCEPT !.lost=pool,!.retained=HostedCredits(result),!.lossEvent=event,!.stage="GainNasir"]
 /\ UNCHANGED <<cursor,flow,loop,round,profile,installed,decisions,mode,allotment,discardState,eli>>
GainNasir ==
 /\ pay.stage="GainNasir"
 /\ LET gain == EliFacts.rezCost
        added == [id \in 1101..(1100+gain) |-> CreditRow(0,"RunnerCredits")]
        objects == ReplacementOverlay99(remote.objects,added)
    IN /\ BankMintProjection4(remote.objects,objects,added,gain,"Credit",DOMAIN remote.objects \cup pay.lost,
                               [kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
       /\ board'=[board EXCEPT !.pool[Runner]=@+gain]
       /\ remote'=[remote EXCEPT !.objects=objects]
       /\ pay'=[pay EXCEPT !.stage="OpenPaid",!.gained=DOMAIN added]
 /\ UNCHANGED <<cursor,flow,loop,round,profile,installed,decisions,mode,allotment,discardState,eli>>
OpenPaid ==
 /\ pay.stage="OpenPaid"
 /\ LET r == RunStep(remote.run,"6.9.3b")
        e == [pay.encounter EXCEPT !.stage="Paid",!.paidReached=TRUE]
        stack == ProtectedWindow(r,eli.approach,3)
    IN /\ BeginEncounterPaid6(pay.encounter,e,pay.lossEvent#EmptyRemoteMap /\ pay.gained#{},{})
       /\ OpenProtectedPriority(r,eli.approach,3,stack)
       /\ pay'=[pay EXCEPT !.stage="NeedReception",!.encounter=e,!.window=stack]
       /\ remote'=[remote EXCEPT !.run=r]
 /\ UNCHANGED <<roundVars,eli>>
CreditReception ==
 /\ pay.stage \in {"NeedReception","Returned"}
 /\ LET w == WindowTop9(pay.window)
        ready == <<[w EXCEPT !.stage="Ready",!.checkpoint=w.id*10+w.reception]>>
    IN /\ ReceiveProtectedPriority(pay.window,ready)
       /\ pay'=[pay EXCEPT !.stage=IF pay.stage="Returned" THEN "ReplayCheck" ELSE "Offer",!.window=ready]
 /\ UNCHANGED eliVars
BoostSource == ObjectAbilitySource9(Blackstone)
BoostId == 71
BoostInstruction == 72
BoostSyntax ==
 [id |-> BoostId,kind |-> "Paid",side |-> Runner,controller |-> Runner,cardKind |-> "Program",source |-> BoostSource,
  units |-> <<TextUnit93(1,"Condition","Cost",TRUE,0),TextUnit93(2,"Instruction","None",FALSE,0)>>,
  arrowAfterFlags |-> TRUE,subroutinePrefix |-> FALSE,paidPrefix |-> [present |-> TRUE,bold |-> TRUE,colon |-> TRUE]]
BoostDefinition ==
 [syntax |-> BoostSyntax,activity |-> AbilityDefinition9(BoostId,"Paid",BoostSource,"Printed"),
  triggerCost |-> <<[kind |-> "Credits",amount |-> 3,stealthAtLeast |-> 1]>>,instructions |-> <<BoostInstruction>>,
  instructionHasWould |-> FALSE,ruleTiming |-> "None",
  canBreakSubroutines |-> FALSE,refersApproachedIce |-> FALSE,refersEncounteredIce |-> FALSE,
  approachRequirements |-> [subtypes |-> {},rezzed |-> FALSE,otherIds |-> {}],
  encounterRequirements |-> [subtypes |-> {},rezzed |-> FALSE,otherIds |-> {}],
  interfaceSubtype |-> [present |-> FALSE,name |-> "None"],otherRestrictionIds |-> {},refersHosted |-> FALSE]
CostAmount == BoostDefinition.triggerCost[1].amount
BoostContext ==
 [objects |-> remote.objects,turn |-> cursor.turn,run |-> remote.run,
  runControl |-> EliControl(remote.run,pay.encounter.id),encounter |-> pay.encounter,
  present |-> {BoostId},defaultActive |-> remote.objects[Blackstone].installed,
  activity |-> ActivityContext9,points |-> [p \in SetupPlayers |-> 0],uses |-> pay.turnUses,useProhibitions |-> {},
  ownRestrictions |-> [tag |-> "AbilityRestrictions",ability |-> BoostId,source |-> BoostSource,results |-> EmptyRemoteMap],
  otherRestrictions |-> [tag |-> "OtherPaidRestrictions",ability |-> BoostId,source |-> BoostSource,results |-> EmptyRemoteMap],
  currentEffect |-> EmptyRemoteMap,approach |-> eli.approach,layout |-> eli.layout,
  subtypes |-> [id \in DOMAIN remote.objects |-> IF id=Blackstone THEN {"Icebreaker","Fracter"} ELSE {}],
  strengths |-> [id \in DOMAIN remote.objects |-> [exists |-> TRUE,amount |-> IF id=Blackstone THEN pay.strength ELSE 4]],
  references |-> [ref \in {"Approach","Encounter"} |->
      [tag |-> "PaidIceReference",ability |-> BoostId,source |-> BoostSource,reference |-> ref,
       ice |-> EliObject,structure |-> TimingRef9("RunPhase",IF ref="Approach" THEN eli.approach.id ELSE pay.encounter.id),
       runId |-> remote.run.id,results |-> EmptyRemoteMap]],paidRelevance |-> EmptyRemoteMap]
HostedPaymentSource(objects,id) ==
 LET source == objects[id].host
 IN /\ source \in DOMAIN objects
    /\ objects[source].form="Card" /\ objects[source].side=Runner /\ objects[source].installed /\ objects[source].face="Up"
    /\ source \in {Cloak,Cyberfeeder,Lockpick} /\ objects[source].sourceSHA=PrintSHA(source)
    /\ IF source=Lockpick THEN Fault="IgnoreRestriction" \/ "Decoder" \in objects[Blackstone].subtypes
       ELSE "Icebreaker" \in objects[Blackstone].subtypes
EligibleCredits(objects) ==
 BaseRunnerPoolIds106(objects) \cup
 {id \in HostedCredits(objects) : ~objects[id].virtual /\ HostedPaymentSource(objects,id)}
StealthCredits(objects) ==
 {id \in EligibleCredits(objects) \cap HostedCredits(objects) :
      "Stealth" \in objects[objects[id].host].subtypes}
Allocations(objects) ==
 {choice \in SUBSET EligibleCredits(objects) :
    Cardinality(choice)=CostAmount /\
    Cardinality(choice \cap StealthCredits(objects))>=BoostDefinition.triggerCost[1].stealthAtLeast}
BoostOption == PriorityOption9(BoostId,"RegularPaid",Runner,BoostId,0,BoostSource,0,{})
Menu ==
 IF pay.stage="Offer" /\ PaidEligibility95(BoostDefinition,BoostContext,WindowTop9(pay.window))
 THEN Allocations(remote.objects) ELSE {}
ExpectedAllocations ==
 {pick \in SUBSET (pay.gained \cup {Cloak+100,Cyberfeeder+100}) :
      pay.withCloak /\ Cloak+100 \in pick /\ Cardinality(pick)=3}
TakeOffer ==
 /\ pay.stage="Offer" /\ Menu#{}
 /\ LET w == WindowTop9(pay.window)
        legality == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                     option |-> BoostOption,legal |-> TRUE,active |-> TRUE, transactionId |-> 88,costsPayable |-> Menu#{}]
        busy == <<StartPriorityOptionFrame9(w,BoostOption,88)>>
        p == OpenPaidProcedure95(87,BoostDefinition,BoostOption,w,88,"Play")
    IN /\ ReservePaidAbility95(pay.window,busy,p,87,BoostDefinition,BoostContext,BoostOption,legality,{})
       /\ pay'=[pay EXCEPT !.stage="SelectPayment",!.window=busy,!.procedure=p,!.menuAtOffer=Menu]
 /\ UNCHANGED eliVars
DeclineBoost ==
 /\ pay.stage="Offer"
 /\ LET w == WindowTop9(pay.window)
        next == <<PassPriorityFrame9(w)>>
    IN /\ PassPriority9(pay.window,next,Runner,EmptyRemoteMap)
       /\ pay'=[pay EXCEPT !.stage=IF Menu={} THEN "Unable" ELSE "Declined",!.window=next,!.menuAtOffer=Menu]
 /\ UNCHANGED eliVars
PayBoost ==
 /\ pay.stage="SelectPayment"
 /\ \E selected \in Allocations(remote.objects):
    LET p == pay.procedure
        before == remote.objects
        after == RemoveKeyBatch(before,selected)
        poolUsed == Cardinality(selected \cap BaseRunnerPoolIds106(before))
        event == [tag |-> "CreditsSpent",kind |-> "SpendCredits",object |-> Blackstone,player |-> Runner,source |-> BoostSource,amount |-> CostAmount,
                  counters |-> selected,transaction |-> p.transaction,window |-> p.windowId,turn |-> p.turnId,
                  run |-> remote.run.id,reception |-> WindowTop9(pay.window).reception]
        proof == [tag |-> "PaidTriggerPayment",abilityInstance |-> p.id,transactionId |-> p.transaction,
                  ability |-> BoostId,source |-> BoostSource,triggerCost |-> p.definition.triggerCost,
                  beforeObjects |-> before,afterObjects |-> after,announced |-> TRUE,allPaid |-> TRUE,
                  additionalCostsPaid |-> TRUE,restrictionsBefore |-> TRUE,restrictionsAfter |-> TRUE,
                  simultaneousProcedureComplete |-> TRUE,sourceAfter |-> Blackstone,sourceUninstalled |-> FALSE,
                  sourceForfeited |-> FALSE,paidOperations |-> {event},publicEvents |-> {event}]
        paid == [p EXCEPT !.ability.detached=TRUE,!.phase="CostCheckpoint",!.costPaid=TRUE]
        used == [tag |-> "AbilityUsed",useId |-> 92,abilityInstance |-> p.id,source |-> BoostSource,player |-> Runner]
        uses == [id \in {92} |-> used]
        turnUses == [id \in {92} |-> [turnId |-> p.turnId,ability |-> BoostId,source |-> BoostSource,useId |-> 92]]
    IN /\ selected \in pay.menuAtOffer
       /\ BankSpendReturn4(before,after,selected,selected \in Allocations(before))
       /\ PayPaidTrigger95(pay.window,p,paid,before,after,EmptyRemoteMap,EmptyRemoteMap,EmptyRemoteMap,
             DOMAIN before \cup pay.lost,proof,EmptyRemoteMap,uses,EmptyRemoteMap,turnUses,92,{event,used})
       /\ pay'=[pay EXCEPT !.stage="CostCheckpoint",!.procedure=paid,!.selected=selected,
                            !.spendEvents={event},!.uses=uses,!.turnUses=turnUses,!.ledger=event]
       /\ board'=[board EXCEPT !.pool[Runner]=@-poolUsed]
       /\ remote'=[remote EXCEPT !.objects=after]
 /\ UNCHANGED <<cursor,flow,loop,round,profile,installed,decisions,mode,allotment,discardState,eli>>
DrainCheckpoint(p,id,nextPhase,next) ==
 LET completion == [tag |-> "PaidCheckpoint",id |-> id,abilityInstance |-> p.id,transactionId |-> p.transaction,
                     source |-> BoostSource,phase |-> p.phase,complete |-> TRUE,allNewerChainsComplete |-> TRUE]
 IN /\ next=[p EXCEPT !.phase=nextPhase,!.checkpoint=id]
    /\ PaidCheckpoint95(pay.window,p,next,remote.objects,EmptyRemoteMap,completion)
AfterBoostCost ==
 /\ pay.stage="CostCheckpoint"
 /\ LET p == pay.procedure
        next == [p EXCEPT !.phase="Targets",!.checkpoint=89]
    IN /\ DrainCheckpoint(p,89,"Targets",next)
       /\ pay'=[pay EXCEPT !.stage="Boost",!.procedure=next,!.costCP=89,
                           !.payment=ProtectedOptionPayment(WindowTop9(pay.window))]
 /\ UNCHANGED eliVars
ResolveBoost ==
 /\ pay.stage="Boost"
 /\ LET p == pay.procedure
        plan == OpenInstruction93(BoostInstruction,"Ability",p.id,BoostSource,"Play",1,"None",<<"AddStrength">>,TRUE)
        imminentPlan == [plan EXCEPT !.announced=TRUE,!.phase="Imminent"]
        imminent == [p EXCEPT !.ability.phase="Imminent",!.ability.firstImminent=TRUE,!.phase="Imminent",!.checkpoint=0]
        target == [tag |-> "InstructionTargets",instruction |-> plan.id,abilityInstance |-> p.id,
                    source |-> BoostSource,sourceZone |-> "Play",index |-> 1,valid |-> TRUE,targets |-> {}]
        entry == [tag |-> "AbilityInstructionEntry",abilityInstance |-> p.id,instruction |-> plan.id,
                   source |-> BoostSource,sourceZone |-> "Play",index |-> 1,schedulerAllows |-> TRUE,sourceEligible |-> TRUE,
                   checkpointAndAllNewerChainsComplete |-> TRUE,checkpointId |-> p.checkpoint]
        noMod == [tag |-> "NoInstructionInterruptModifiers",instruction |-> InstructionWindowRef93(imminentPlan),
                   conditionalInstances |-> {},paidInterruptAbilities |-> {}]
        clear == [tag |-> "InstructionInterruptReturn",instruction |-> plan.id,revision |-> 0,
                   origin |-> "Ability",abilityInstance |-> p.id,index |-> 1,source |-> BoostSource,sourceZone |-> "Play",
                   windowId |-> 0,openingRevision |-> 0,complete |-> TRUE]
        resolving == [imminent EXCEPT !.ability.phase="Resolving",!.phase="Resolve"]
        resolvingPlan == [imminentPlan EXCEPT !.phase="Resolving"]
        completePlan == [resolvingPlan EXCEPT !.phase="Complete",!.cursor=2,!.completedSteps= <<"AddStrength">>]
        completed == [resolving EXCEPT !.ability.phase="Complete",!.ability.lastFinished=TRUE,
                       !.ability.complete=TRUE,!.phase="InstructionCheckpoint",!.checkpoint=0]
        effect == [tag |-> "InstructionStepReturn",instruction |-> plan.id,index |-> 1,step |-> "AddStrength",complete |-> TRUE]
    IN /\ EnterPaidInstruction95(pay.window,p,imminent,plan,imminentPlan,target,entry)
       /\ ResolvePaidWithoutInterrupt95(pay.window,imminent,resolving,imminentPlan,resolvingPlan,noMod,clear)
       /\ CarryPaidInstruction95(pay.window,resolving,completed,resolvingPlan,completePlan,effect)
       /\ pay'=[pay EXCEPT !.stage="BoostCheckpoint",!.procedure=completed,!.strength=@+4,!.expires=remote.run.id]
 /\ UNCHANGED eliVars
ReturnBoost ==
 /\ pay.stage="BoostCheckpoint"
 /\ LET p == pay.procedure
        complete == [p EXCEPT !.phase="Complete",!.checkpoint=90]
        returned == [complete EXCEPT !.phase="Returned",!.ability.returned=TRUE]
        w == WindowTop9(pay.window)
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
                     transactionId |-> w.busyTransaction,triggerPayment |-> pay.payment,allCostsPaid |-> TRUE,
                     optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE,finalCheckpointId |-> 90]
        stack == <<CompletePriorityOptionFrame9(w)>>
    IN /\ DrainCheckpoint(p,90,"Complete",complete)
       /\ FinishPaidProcedure95(pay.window,stack,complete,returned,receipt)
       /\ pay'=[pay EXCEPT !.stage="Returned",!.procedure=returned,!.window=stack,!.finalCP=90]
 /\ UNCHANGED eliVars
ReceiptMatchesScope(receipt,turn,run,w) ==
 /\ receipt.source=w.busy.source /\ receipt.window=w.id /\ receipt.transaction=w.busyTransaction
 /\ (Fault#"LocalIdOnly" => receipt.turn=turn /\ receipt.run=run /\ receipt.reception=w.reception)
ReplayCheck ==
 /\ pay.stage="ReplayCheck"
 /\ LET ready == WindowTop9(pay.window)
        laterReception == StartPriorityOptionFrame9(ready,BoostOption,pay.ledger.transaction)
        sameReception == [laterReception EXCEPT !.reception=pay.ledger.reception]
        current == ReceiptMatchesScope(pay.ledger,cursor.turn.id,remote.run.id,sameReception)
        newReceptionDenied == ~ReceiptMatchesScope(pay.ledger,cursor.turn.id,remote.run.id,laterReception)
        anotherTurnDenied == ~ReceiptMatchesScope(pay.ledger,cursor.turn.id+2,remote.run.id,sameReception)
    IN /\ current
       /\ pay'=[pay EXCEPT !.stage="Done",!.replayDenied=newReceptionDenied /\ anotherTurnDenied]
 /\ UNCHANGED eliVars

PaymentNext ==
 \/ PaymentPrefix \/ RefillRig \/ StartNasir \/ LoseNasirPool \/ GainNasir \/ OpenPaid \/ CreditReception
 \/ TakeOffer \/ DeclineBoost \/ PayBoost \/ AfterBoostCost \/ ResolveBoost \/ ReturnBoost \/ ReplayCheck
 \/ (pay.stage \in {"Unable","Declined","Done"} /\ UNCHANGED PaymentVars)
PaymentRules ==
 pay.stage="Prefix" \/
 /\ board.pool[Runner]=Cardinality(BaseRunnerPoolIds106(remote.objects))
 /\ (pay.lossEvent#EmptyRemoteMap =>
       /\ pay.lossEvent.tag="CreditsLost" /\ pay.lossEvent.amount=pay.initialPool /\ pay.lossEvent.counters=pay.lost
       /\ pay.retained=(IF pay.withCloak THEN {Cloak+100,Cyberfeeder+100,Lockpick+100}
                        ELSE {Cyberfeeder+100,Lockpick+100}))
 /\ (pay.stage="Offer" => Menu=ExpectedAllocations)
 /\ (pay.stage="Unable" => ~pay.withCloak /\ pay.menuAtOffer={} /\ pay.spendEvents={})
 /\ (pay.stage="Declined" => pay.withCloak /\ pay.menuAtOffer=ExpectedAllocations /\ pay.spendEvents={})
 /\ (pay.selected#{} =>
       /\ pay.selected \in ExpectedAllocations /\ Cardinality(pay.spendEvents)=1
       /\ pay.selected \cap DOMAIN remote.objects={} /\ Lockpick+100 \in DOMAIN remote.objects
       /\ pay.ledger.counters=pay.selected /\ pay.ledger.source=BoostSource /\ pay.ledger.run=remote.run.id
       /\ pay.ledger.transaction=pay.procedure.transaction /\ pay.ledger.turn=cursor.turn.id)
 /\ (pay.stage \in {"CostCheckpoint","Boost"} => pay.strength=3)
 /\ (pay.stage \in {"BoostCheckpoint","Returned","ReplayCheck","Done"} =>
       pay.strength=7 /\ pay.costCP=89 /\ pay.expires=remote.run.id)
 /\ (pay.stage="Done" => pay.replayDenied /\ pay.finalCP=90 /\ pay.procedure.ability.returned)
====
