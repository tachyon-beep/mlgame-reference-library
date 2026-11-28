---- MODULE DecoyGalleryMC ----
EXTENDS Section10

CONSTANT Fault
VARIABLE s
EmptyGallery == [i \in {} |-> i]
CorpSeat == "Corp"
RunnerSeat == "Runner"
BigBrother == 1
FirstDecoy == 2
Gallery == 3
HandDecoy == 4
HandNoOne == 5
OldTag == 6
PlayedOperation == 10
FirstTrash == 11
InstalledChild == 12
SecondTrash == 13
OperationHeap == 14
BigBrotherSHA == "da368cab5c914a29c702f2334d04e19f842f438f8b673c2efdf9a9c500e5359e"
DecoySHA == "a70c88d7b6592de54935bde4a1722991f0d356058a3f078fdede1cbcb85f99bc"
GallerySHA == "c0fab2187d54a0cdece4cd6aaf7bf0ef28b02d001468b3aee55a68f95265b057"
NoOneSHA == "f92242ad88b826f6bb270561f2681bb44b66ead707bf7f5c9b790690502a5bdf"
CardRow(c,sha,side,kind,zone,face,installed,cost) ==
 [card |-> c,sourceSHA |-> sha,form |-> "Card",side |-> side,kind |-> kind,zone |-> zone,loc |-> zone,
  face |-> face,installed |-> installed,rezzed |-> FALSE,host |-> 0,marks |-> {},subtypes |-> {},
  server |-> "None",serverKind |-> "None",area |-> "None",position |-> "None",
  playCost |-> cost,playX |-> FALSE,installCost |-> cost,installX |-> FALSE]
Board ==
 [id \in 1..6 |->
  CASE id=BigBrother -> CardRow(id,BigBrotherSHA,CorpSeat,"Operation","CorpHand","Down",FALSE,0)
    [] id=FirstDecoy -> CardRow(id,DecoySHA,RunnerSeat,"Resource","Play","Up",TRUE,1)
    [] id=Gallery -> CardRow(id,GallerySHA,RunnerSeat,"Resource","Play","Up",TRUE,3)
    [] id=HandDecoy -> CardRow(id,DecoySHA,RunnerSeat,"Resource","RunnerHand","Down",FALSE,1)
    [] id=HandNoOne -> CardRow(id,NoOneSHA,RunnerSeat,"Resource","RunnerHand","Down",FALSE,0)
    [] OTHER -> TagCounterRow105]
Overlay(objects,id,row) == [i \in DOMAIN objects \cup {id} |-> IF i=id THEN row ELSE objects[i]]
Remove(objects,ids) == [i \in DOMAIN objects \ ids |-> objects[i]]
Turn ==
 [id |-> 3,owner |-> CorpSeat,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
  begunCounts |-> [p \in SetupPlayers |-> IF p=CorpSeat THEN 2 ELSE 1]]
Site == TurnPrioritySite9(Turn,"5.6.2b",20,2,[turn |-> Turn,step |-> "5.6.2b"])
PlayKey == BasicActionKey5(CorpSeat,"Play")
PlayCaller == <<"Action",Turn.id,1>>
GalleryCaller == <<"Reaction",32,Gallery,33>>
OpRef ==
 [id |-> 21,abilityInstance |-> 22,index |-> 1,source |-> ObjectAbilitySource9(PlayedOperation),revision |-> 0]
Effects0 ==
 [id \in {1} |-> [id |-> 1,kind |-> "Tags",value |-> 2,actor |-> CorpSeat,
                  baseOrigin |-> OpRef.source,preventable |-> TRUE]]
Period == TimingRef9("Turn",Turn.id)
TagCriterion ==
 [kind |-> "Tags",subtype |-> "None",actor |-> "Any",minimumPresent |-> TRUE,minimum |-> 1,
  serverPresent |-> FALSE,server |-> "None"]
HasResources(sha,objects) ==
 {i \in DOMAIN objects : objects[i].form="Card" /\ objects[i].side=RunnerSeat /\
     objects[i].kind="Resource" /\ objects[i].zone="Play" /\ objects[i].installed /\
     objects[i].face="Up" /\ objects[i].sourceSHA=sha}
DecoyGalleryInit ==
 s=[stage |-> "Play",objects |-> Board,used |-> DOMAIN Board,clicks |-> 3,runnerPool |-> 0,
    action |-> <<>>,play |-> <<>>,stack |-> <<>>,effects |-> Effects0,revision |-> 0,
    would |-> NewWouldAccounting99,openingPaid |-> {},frozen |-> {},
    paid |-> EmptyGallery,trash |-> <<>>,avoidance |-> <<>>,gallery |-> "None",
    child |-> EmptyGallery,install |-> EmptyGallery,conditionalReceipt |-> EmptyGallery,
    installReceipt |-> EmptyGallery, tagsTaken |-> EmptyGallery, paidReturns |-> <<>>, history |-> <<>>]
PlayBigBrother ==
 /\ s.stage="Play" /\ TagStateView105(s.objects,EmptyGallery).tagged
 /\ LET a == NewAction5(1,CorpSeat,PlayKey)
        effects == [a EXCEPT !.status="Effects"]
        f == OpenPlay8(20,BigBrother,CorpSeat,PlayCaller)
        objects == Overlay(Remove(s.objects,{BigBrother}),PlayedOperation,PlayedPlacementRow8(s.objects[BigBrother],TRUE))
        begun == [f EXCEPT !.object=PlayedOperation,!.stage="8.6.7b",!.kind="Operation"]
        part == PlayInherentPart8(objects[PlayedOperation],0)
        tx == [id |-> 23,procedureId |-> f.id,object |-> PlayedOperation,allPaid |-> TRUE,basePart |-> part,
               paidSomething |-> TRUE,checkpointRequired |-> TRUE,playCostIgnored |-> FALSE]
        paid == [begun EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=TRUE]
        afterCost == [paid EXCEPT !.stage="8.6.7c"]
        active == [afterCost EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        resolving == [met EXCEPT !.stage="8.6.7f"]
    IN /\ s.objects[BigBrother].sourceSHA=BigBrotherSHA /\ s.clicks>=1
       /\ BasicCardTarget5(CorpSeat,"Play",s.objects[BigBrother].kind,"HQ",FALSE)
       /\ ActionStart5(Turn,CorpSeat,TRUE,<<[kind |-> "SpendClicks",amount |-> 1]>>,TRUE,TRUE,TRUE,a.id,PlayKey,a)
       /\ ActionEffectsBegin5(a,effects,TRUE)
       /\ BeginPlay8(f,begun,s.objects,objects,PlayedOperation,s.used,TRUE)
       /\ part.amount=0 /\ PayPlayStep8(begun,paid,objects,tx,FALSE,0,TRUE)
       /\ DrainPlayCostBarrier8(paid,afterCost,tx.id,24,TRUE)
       /\ ActivatePlayedCard8(afterCost,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,resolving,25,TRUE)
       /\ s'=[s EXCEPT !.stage="Imminence",!.objects=objects,!.used=@ \cup {PlayedOperation},
                        !.clicks=@-1,!.action=effects,!.play=resolving]
Opening(w,prep) ==
 [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> w.kind,site |-> w.site,members |-> DOMAIN w.members,
  instances |-> w.members,group |-> w.group,beginning |-> w.beginning,instruction |-> w.instruction,
  effectRevision |-> w.effectRevision,preparation |-> prep,modifiersExist |-> TRUE]
RecordWouldAndOpen ==
 /\ s.stage="Imminence"
 /\ LET groups == InitialWouldGroups99(21,s.effects)
        period == {Period}
        receipt == [tag |-> "CurrentExpectedWouldObservation",id |-> 26,contextId |-> 21,imminenceId |-> 21,
                    reference |-> OpRef,snapshotId |-> 26,effects |-> s.effects,groups |-> groups,
                    periods |-> period,order |-> <<1>>]
        witness == [group |-> <<21,1>>,descriptor |-> WouldDescriptor99(s.effects[1]),
                    periods |-> period,serial |-> 1,reference |-> OpRef,snapshotId |-> 26]
        owner == [imminenceId |-> 21,context |-> WouldContextKey99(OpRef)]
        would == [s.would EXCEPT !.groups=[key \in {<<21,1>>} |-> owner],!.evidence= <<witness>>,!.serial=1,
                   !.observationIds={26},!.observations=[i \in {26} |-> receipt],!.latest=[i \in {21} |-> receipt]]
        paid == HasResources(DecoySHA,s.objects)
        frozen == HasResources(NoOneSHA,s.objects)
        members == [i \in frozen |-> ConditionalInstance9(i,i,ObjectAbilitySource9(i),RunnerSeat,FALSE,29,30,TRUE)]
        w == NewPriorityWindow9(30,"Interrupt",Site,members,29,NoTimingRef9,OpRef,1)
    IN /\ RecordWouldDescriptors99(s.would,would,21,21,OpRef,26,s.effects,groups,period,<<1>>,receipt)
       /\ paid#{}
       /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,w.kind,Site,members,
                               Opening(w,<<"ExpectedEffects","ReplacementEffects","ConditionalPending">>),{})
       /\ s'=[s EXCEPT !.stage="Window",!.stack= <<w>>,!.would=would,!.openingPaid=paid,!.frozen=frozen]
LiveDecoys ==
 IF s.effects[1].value>0 /\ ExpectedEffectPreventable99(s.effects,1)
 THEN HasResources(DecoySHA,s.objects) ELSE {}
RelevantNoOne ==
 IF s.effects[1].value>0 /\ WouldOrdinalAtCurrent99(s.would,<<21,1>>,Period,TagCriterion)=1
 THEN HasResources(NoOneSHA,s.objects) ELSE {}
PaidCandidates == IF Fault="FreezePaid" THEN LiveDecoys \cap s.openingPaid ELSE LiveDecoys
ConditionalCandidates ==
 IF Fault="RetroactiveConditional" THEN RelevantNoOne
 ELSE RelevantNoOne \cap s.frozen \cap s.stack[1].pending
DecoyOption(id) == PriorityOption9(100+id,"PaidInterrupt",RunnerSeat,id,0,ObjectAbilitySource9(id),0,{})
NoOneOption(id) == PriorityOption9(200+id,"ConditionalInterrupt",RunnerSeat,id,id,ObjectAbilitySource9(id),0,{})
GalleryOption == PriorityOption9(300,"Conditional",RunnerSeat,31,33,ObjectAbilitySource9(Gallery),0,{})
InterruptMenu ==
 IF s.stage="Window" /\ ActionablePriority9(s.stack)={RunnerSeat}
 THEN {DecoyOption(id) : id \in PaidCandidates} \cup {NoOneOption(id) : id \in ConditionalCandidates}
 ELSE {}
ImminentReceipt(w) ==
 [tag |-> "CurrentImminentEffect",windowId |-> w.id,instruction |-> w.instruction,revision |-> s.revision+1,
  relevantConditional |-> ConditionalCandidates,paidInterruptAbilities |-> PaidCandidates]
ReceivePriority ==
 /\ s.stage \in {"Window","GalleryWindow"}
 /\ LET w == WindowTop9(s.stack)
        id == 10*w.id+w.reception
        receipt == [tag |-> "NormalPriorityCheckpoint",id |-> id,windowId |-> w.id,reception |-> w.reception,
                    player |-> w.priority, complete |-> TRUE,reactionsDrained |-> TRUE]
        stack == ReplaceWindowTop9(s.stack,[w EXCEPT !.stage="Ready",!.checkpoint=id])
    IN /\ CheckpointPriority9(s.stack,stack,receipt)
       /\ s'=[s EXCEPT !.stack=stack]
PassWindow ==
 /\ s.stage \in {"Window","GalleryWindow"}
 /\ LET w == WindowTop9(s.stack)
        stack == ReplaceWindowTop9(s.stack,PassPriorityFrame9(w))
    IN /\ PassPriority9(s.stack,stack,w.priority,IF w.kind="Interrupt" THEN ImminentReceipt(w) ELSE EmptyGallery)
       /\ s'=[s EXCEPT !.stack=stack]
Legality(w,option,transaction) ==
 [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,option |-> option,
  legal |-> TRUE,active |-> TRUE,transactionId |-> transaction,costsPayable |-> TRUE]
PriorityPayment(w) ==
 [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
  transactionId |-> w.busyTransaction,allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
PriorityReturn(w,cp) ==
 [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
  triggerPayment |-> PriorityPayment(w),allCostsPaid |-> TRUE,optionComplete |-> TRUE,
  childrenReturned |-> TRUE,reactionsDrained |-> TRUE,finalCheckpointId |-> cp]
DecoyDefinition(id) ==
 [syntax |-> [id |-> id,controller |-> RunnerSeat,source |-> ObjectAbilitySource9(id),
      units |-> <<TextUnit93(1,"Condition","Cost",TRUE,0),TextUnit93(2,"Instruction","None",FALSE,0)>>],
  triggerCost |-> <<[kind |-> "TrashSelf"]>>,instructions |-> <<40+id>>,refersHosted |-> FALSE]
PayDecoy ==
 /\ s.stage="Window"
 /\ \E id \in PaidCandidates:
    LET option == DecoyOption(id)
        w == WindowTop9(s.stack)
        tx == 50+id
        busy == <<StartPriorityOptionFrame9(w,option,tx)>>
        p == OpenPaidProcedure95(60+id,DecoyDefinition(id),option,w,tx,"Play")
        fresh == IF id=FirstDecoy THEN FirstTrash ELSE SecondTrash
        trash == [s.objects[id] EXCEPT !.zone="RunnerDiscard",!.loc="RunnerDiscard",!.face="Up",
                      !.installed=FALSE,!.area="None"]
        objects == Overlay(Remove(s.objects,{id}),fresh,trash)
        paid == [p EXCEPT !.ability.detached=TRUE,!.phase="CostCheckpoint",!.costPaid=TRUE]
        receipt == [tag |-> "PaidTriggerPayment",abilityInstance |-> p.id,transactionId |-> tx,
                    ability |-> id,source |-> p.ability.source,triggerCost |-> p.definition.triggerCost,
                    beforeObjects |-> s.objects,afterObjects |-> objects,announced |-> TRUE,allPaid |-> TRUE,
                    additionalCostsPaid |-> TRUE,restrictionsBefore |-> TRUE,restrictionsAfter |-> TRUE,
                    simultaneousProcedureComplete |-> TRUE,sourceAfter |-> fresh,sourceUninstalled |-> TRUE,
                    sourceForfeited |-> FALSE,paidOperations |-> {[kind |-> "Trash",object |-> id]},publicEvents |-> {}]
        used == [tag |-> "AbilityUsed",useId |-> tx,abilityInstance |-> p.id,source |-> p.ability.source,player |-> RunnerSeat]
        uses == [i \in {tx} |-> used]
        turnUses == [i \in {tx} |-> [turnId |-> p.turnId,ability |-> id,source |-> p.ability.source,useId |-> tx]]
    IN /\ option \in InterruptMenu
       /\ BeginPriorityOption9(s.stack,busy,option,s.objects,Legality(w,option,tx),ImminentReceipt(w))
       /\ CardBatchTransfer8(s.objects,objects,{id},[i \in {id} |-> fresh],s.used,
                              "RunnerDiscard","Up",[i \in {id} |-> "RunnerDiscard"])
       /\ PayPaidTrigger95(busy,p,paid,s.objects,objects,EmptyGallery,EmptyGallery,EmptyGallery,
                            s.used,receipt,EmptyGallery,uses,EmptyGallery,turnUses,tx,{used})
       /\ s'=[s EXCEPT !.stage="DecoyCost",!.objects=objects,!.used=@ \cup {fresh},!.stack=busy,
                        !.paid=paid,!.trash=Append(@,[card |-> s.objects[id].card,old |-> id,new |-> fresh])]
DrainPaid(p,after,id) ==
 LET receipt == [tag |-> "PaidCheckpoint",id |-> id,abilityInstance |-> p.id,transactionId |-> p.transaction,
                     source |-> p.ability.source,phase |-> p.phase,complete |-> TRUE,allNewerChainsComplete |-> TRUE]
 IN PaidCheckpoint95(s.stack,p,after,s.objects,EmptyGallery,receipt)
BeginDecoyEffect ==
 /\ s.stage="DecoyCost"
 /\ LET p == s.paid
        ready == [p EXCEPT !.phase="Targets",!.checkpoint=70+p.id]
        imminent == [ready.ability EXCEPT !.phase="Imminent",!.firstImminent=TRUE]
        resolving == [imminent EXCEPT !.phase="Resolving"]
    IN /\ DrainPaid(p,ready,ready.checkpoint)
       /\ BeginAbilityInstructions9(ready.ability,imminent,TRUE,FALSE)
       /\ ResolveCurrentInstruction9(imminent,resolving,TRUE)
       /\ s'=[s EXCEPT !.stage="DecoyEffect",!.paid=[ready EXCEPT !.phase="Resolve",!.ability=resolving]]
ResolveAvoidance ==
 /\ s.stage="DecoyEffect"
 /\ LET p == s.paid
        effects == [s.effects EXCEPT ![1].value=@-1]
        done == [p.ability EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
        paid == [p EXCEPT !.phase="InstructionCheckpoint",!.ability=done,!.checkpoint=0]
        proof == [tag |-> "ResolvedInterruptEffectModification",status |-> "Resolved",classification |-> "Interrupt",
                    abilityKind |-> "Paid",id |-> p.transaction,abilityInstance |-> p.id,source |-> p.ability.source,
                    beforeEffects |-> s.effects,afterEffects |-> effects,revisionBefore |-> s.revision,
                    revisionAfter |-> s.revision+1,operation |-> "PreventAmount",instruction |-> OpRef]
        event == PositivePreventionObservations99(s.effects,effects,proof)
        trigger == s.avoidance= <<>> /\ Gallery \in HasResources(GallerySHA,s.objects)
    IN /\ PreventExpectedAmount99(s.effects,effects,1,1)
       /\ FinishAbilityInstruction9(p.ability,done,[abilityInstance |-> p.id,instruction |-> p.definition.instructions[1],complete |-> TRUE])
       /\ Cardinality(event)=1
       /\ s'=[s EXCEPT !.stage=IF trigger THEN "OpenGallery" ELSE "DecoyReturn",!.effects=effects,!.paid=paid,
                         !.revision=@+1,!.avoidance=Append(@,event)]
OpenGalleryReaction ==
 /\ s.stage="OpenGallery" /\ Len(s.avoidance)=1
 /\ \E event \in s.avoidance[1]:
   LET member == ConditionalInstance9(33,31,ObjectAbilitySource9(Gallery),RunnerSeat,FALSE,34,32,FALSE)
       members == [i \in {33} |-> member]
       w == NewPriorityWindow9(32,"Reaction",Site,members,34,NoTimingRef9,EmptyGallery,0)
       stack == Append(s.stack,w)
   IN /\ event.kind="AvoidTag" /\ event.amount=1 /\ event.source=s.paid.ability.source
      /\ OpenPriorityWindow9(s.stack,stack,w.id,w.kind,Site,members,Opening(w,<<"ConditionsMet","PendingGroup">>),{30})
      /\ s'=[s EXCEPT !.stage="GalleryWindow",!.stack=stack,!.gallery="Pending"]
SelectGallery ==
 /\ s.stage="GalleryWindow" /\ ActionablePriority9(s.stack)={RunnerSeat}
 /\ LET w == WindowTop9(s.stack)
        next == ReplaceWindowTop9(s.stack,StartPriorityOptionFrame9(w,GalleryOption,35))
    IN /\ BeginPriorityOption9(s.stack,next,GalleryOption,s.objects,Legality(w,GalleryOption,35),EmptyGallery)
       /\ s'=[s EXCEPT !.stage="ChooseInstall",!.stack=next,!.gallery="Triggered"]
GalleryDeclineInstall ==
 /\ s.stage="ChooseInstall"
 /\ s'=[s EXCEPT !.stage="ReturnGallery",!.gallery="DeclinedInstall"]
GripMenu ==
 {id \in DOMAIN s.objects : s.objects[id].zone="RunnerHand" /\ s.objects[id].side=RunnerSeat /\
     s.objects[id].kind="Resource" /\ ModifiedCost(s.objects[id].installCost,<<>>,<<1>>) <= s.runnerPool}
StageGalleryInstall ==
 /\ s.stage="ChooseInstall"
 /\ \E card \in GripMenu:
    LET f == OpenInstall8(36,card,RunnerSeat,"Up",GalleryCaller,"None")
        staged == [f EXCEPT !.object=InstalledChild,!.stage="8.5.16b"]
        objects == Overlay(Remove(s.objects,{card}),InstalledChild,InstallStagingRow8(s.objects[card],"Up",TRUE))
    IN /\ BeginInstall8(f,staged,s.objects,objects,InstalledChild,s.used,TRUE,FALSE,TRUE)
       /\ s'=[s EXCEPT !.stage="GalleryInstall",!.objects=objects,!.used=@ \cup {InstalledChild},!.install=staged,
                        !.child=[card |-> card,object |-> InstalledChild,sha |-> s.objects[card].sourceSHA]]
FinishGalleryInstall ==
 /\ s.stage="GalleryInstall"
 /\ LET f == s.install
        destination == [NoInstallDestination8 EXCEPT !.area="RunnerRig",!.loc="Rig"]
        declared == [f EXCEPT !.stage="8.5.16c",!.destination=destination]
        payable == [declared EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(s.objects[f.object],f.face,s.objects,destination,0)
        amount == ModifiedCost(base.amount,<<>>,<<1>>)
        tx == [id |-> 37,procedureId |-> f.id,object |-> f.object,allPaid |-> s.runnerPool>=amount,basePart |-> base,
               installCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE,actualAmount |-> amount,
               source |-> ObjectAbilitySource9(Gallery)]
        barrier == [payable EXCEPT !.stage="CostBarrier",!.transaction=37,!.checkpointRequired=TRUE]
        cleared == [barrier EXCEPT !.stage="8.5.16e"]
        placed == [cleared EXCEPT !.stage="8.5.16f"]
        done == [placed EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
        verified == [done EXCEPT !.verificationDone=TRUE]
        returned == [verified EXCEPT !.returned=TRUE]
        objects == [s.objects EXCEPT ![InstalledChild]=[WithCardLocation8(@,destination) EXCEPT !.installed=TRUE]]
        servers == [name \in CentralServers4 |-> [kind |-> "Central"]]
    IN /\ DeclareInstallDestination8(f,declared,s.objects,destination,FALSE,servers,DOMAIN servers,FALSE,TRUE,{},{})
       /\ FinishInstallLikeTrash8(declared,payable,s.objects,{},{},
              [i \in DOMAIN s.objects |-> s.objects[i].kind],[i \in DOMAIN s.objects |-> RunnerSeat],LAMBDA ids : 0,TRUE)
       /\ PayInstallStep8(payable,barrier,s.objects,tx,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,cleared,tx.id,38,TRUE)
       /\ InstallAtDestination8(cleared,placed,s.objects,objects,servers,servers,DOMAIN servers,{},TRUE)
       /\ FinishInstall8(placed,done,objects,{InstallBeginEvent8(placed)})
       /\ VerifyInstalledCard8(done,verified,FALSE,FALSE,EmptyGallery)
       /\ ReturnInstallToCaller8(verified,returned,TRUE,GalleryCaller)
       /\ s'=[s EXCEPT !.stage="ReturnGallery",!.objects=objects,!.install=returned,!.runnerPool=@-amount,
                        !.gallery="Installed",!.installReceipt=tx]
ReturnGallery ==
 /\ s.stage="ReturnGallery"
 /\ LET w == WindowTop9(s.stack)
        receipt == PriorityReturn(w,39)
        stack == ReplaceWindowTop9(s.stack,CompletePriorityOptionFrame9(w))
    IN /\ CompletePriorityOption9(s.stack,stack,receipt)
       /\ s'=[s EXCEPT !.stage="GalleryWindow",!.stack=stack,!.conditionalReceipt=receipt]
CloseGallery ==
 /\ s.stage="GalleryWindow" /\ ~WindowTop9(s.stack).open
 /\ LET outer == <<s.stack[1]>>
    IN /\ PopClosedPriorityWindow9(s.stack,outer)
       /\ s'=[s EXCEPT !.stage="DecoyReturn",!.stack=outer,!.gallery=IF @="Pending" THEN "DeclinedTrigger" ELSE @]
ReturnDecoy ==
 /\ s.stage="DecoyReturn"
 /\ LET p == s.paid
        cp == 90+p.id
        complete == [p EXCEPT !.phase="Complete",!.checkpoint=cp]
        returned == [complete EXCEPT !.phase="Returned",!.ability.returned=TRUE]
        window == WindowTop9(s.stack)
        receipt == PriorityReturn(window,cp)
        resumed == CompletePriorityOptionFrame9(window)
        stack == <<resumed>>
        record == [window |-> resumed.id,oldReception |-> window.reception,newReception |-> resumed.reception,
                   priority |-> resumed.priority,stage |-> resumed.stage,checkpoint |-> resumed.checkpoint]
    IN /\ DrainPaid(p,complete,cp)
       /\ FinishPaidProcedure95(s.stack,stack,complete,returned,receipt)
       /\ s'=[s EXCEPT !.stage="Window",!.stack=stack,!.paid=returned,!.paidReturns=Append(@,receipt),!.history=Append(@,record)]
ResolveTags ==
 /\ s.stage="Window" /\ ~WindowTop9(s.stack).open
 /\ LET amount == s.effects[1].value
        reference == [OpRef EXCEPT !.revision=s.revision]
        context == [id |-> 21,phase |-> "Resolving",currentRef |-> reference,currentWorld |-> 99,
                    state |-> [effects |-> s.effects],actualEffects |-> ActualExpectedEffects99(s.effects)]
        world == [id |-> 99,objects |-> s.objects,outcome |-> "Playing"]
        added == [i \in 80..(79+amount) |-> TagCounterRow105]
        objects == ReplacementOverlay99(s.objects,added)
        event == [tag |-> "TagsTaken",contextId |-> context.id,reference |-> reference,effectId |-> 1,source |-> reference.source,
                  actor |-> CorpSeat,player |-> RunnerSeat,amount |-> amount,counters |-> DOMAIN added]
    IN /\ IF amount>0 THEN TakeTags105(context,reference,world,1,objects,added,s.used,event)
          ELSE DOMAIN context.actualEffects={}
       /\ s'=[s EXCEPT !.stage="PlayCleanup",!.objects=objects,!.used=@ \cup DOMAIN added,
                        !.tagsTaken=IF amount>0 THEN event ELSE EmptyGallery]
CleanupOperation ==
 /\ s.stage="PlayCleanup"
 /\ LET p == s.play
        beforeTrash == [p EXCEPT !.stage="8.6.7g"]
        object == [s.objects[PlayedOperation] EXCEPT !.zone="CorpDiscard",!.loc="CorpDiscard",!.area="None"]
        objects == Overlay(Remove(s.objects,{PlayedOperation}),OperationHeap,object)
        receipt == [playId |-> p.id,object |-> PlayedOperation,allPlayAbilitiesResolved |-> TRUE,
                    ownedTimingIds |-> {30},returnedTimingIds |-> {30},ownEndTriggersResolved |-> TRUE]
        cleanup == [playId |-> p.id,object |-> PlayedOperation,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
        cleared == [beforeTrash EXCEPT !.stage="8.6.7h"]
        met == [cleared EXCEPT !.stage="8.6.7i"]
        done == [met EXCEPT !.complete=TRUE,!.stage="Complete"]
        returned == [done EXCEPT !.returned=TRUE]
        a == [s.action EXCEPT !.status="Complete"]
        events == {[tag |-> "PlayResolved",object |-> PlayedOperation,kind |-> "Operation",actor |-> CorpSeat,playId |-> p.id]}
    IN /\ FinishPlayAbilities8(p,beforeTrash,receipt)
       /\ CardBatchTransfer8(s.objects,objects,{PlayedOperation},[i \in {PlayedOperation} |-> OperationHeap],s.used,
                              "CorpDiscard","Up",[i \in {PlayedOperation} |-> "CorpDiscard"])
       /\ FinishPlayCleanup8(beforeTrash,cleared,s.objects,FALSE,FALSE,cleanup,EmptyGallery,EmptyGallery,EmptyGallery)
       /\ MeetPlayResolvedConditions8(cleared,met,events)
       /\ CompletePlay8(met,done) /\ ReturnPlayToCaller8(done,returned,TRUE,PlayCaller)
       /\ ActionComplete5(s.action,a,returned.returned)
       /\ s'=[s EXCEPT !.stage="Done",!.play=returned,!.objects=objects,!.action=a,!.used=@ \cup {OperationHeap}]
DecoyGalleryNext ==
 \/ PlayBigBrother \/ RecordWouldAndOpen \/ ReceivePriority \/ PassWindow \/ PayDecoy \/ BeginDecoyEffect
 \/ ResolveAvoidance \/ OpenGalleryReaction \/ SelectGallery \/ GalleryDeclineInstall \/ StageGalleryInstall
 \/ FinishGalleryInstall \/ ReturnGallery \/ CloseGallery \/ ReturnDecoy \/ ResolveTags \/ CleanupOperation
 \/ (s.stage="Done" /\ UNCHANGED s)
ExpectedMenu ==
 IF s.stage="Window" /\ ActionablePriority9(s.stack)={RunnerSeat}
 THEN IF s.revision=0 THEN {DecoyOption(FirstDecoy)}
      ELSE IF s.revision=1 /\ s.child#EmptyGallery /\ s.child.card=HandDecoy THEN {DecoyOption(InstalledChild)} ELSE {}
 ELSE {}
MenuIntegrity ==
 /\ InterruptMenu=ExpectedMenu
 /\ (Len(s.stack)>0 => s.stack[1].members=EmptyGallery /\ s.frozen={})
 /\ (s.child#EmptyGallery /\ s.child.card=HandNoOne /\ s.stage="Window" /\ s.revision=1 =>
       /\ RelevantNoOne={InstalledChild} /\ s.stack[1].pending={})
 /\ (Len(s.stack)=2 => s.stack[1].busy.kind="PaidInterrupt" /\ s.stack[1].priority="None" /\
                       s.stack[2].kind="Reaction" /\ Len(s.avoidance)=1)
 /\ Len(s.history)=Len(s.paidReturns)
 /\ \A i \in 1..Len(s.history) :
      LET resumed == s.history[i]
      IN /\ resumed.window=30 /\ resumed.priority=RunnerSeat
         /\ resumed.newReception=resumed.oldReception+1
         /\ resumed.stage="NeedCheckpoint" /\ resumed.checkpoint=0
 /\ (s.installReceipt#EmptyGallery /\ s.stage \in {"Window","PlayCleanup","Done"} =>
       /\ s.conditionalReceipt.windowId=32 /\ s.conditionalReceipt.option=GalleryOption)

MovementAndTags ==
 /\ s.revision=Len(s.avoidance) /\ s.effects[1].value=2-s.revision
 /\ Len(s.trash)>=s.revision /\ Len(s.trash)<=2 /\ s.runnerPool=0
 /\ \A i \in 1..Len(s.trash) :
       /\ s.trash[i].old \notin DOMAIN s.objects /\ s.objects[s.trash[i].new].card=s.trash[i].card
       /\ s.objects[s.trash[i].new].zone="RunnerDiscard" /\ s.objects[s.trash[i].new].face="Up"
 /\ (s.installReceipt#EmptyGallery => s.installReceipt.actualAmount=0 /\ s.install.returned)
 /\ (s.stage \in {"PlayCleanup","Done"} => TagQuantity105(s.objects)=1+s.effects[1].value)
 /\ (s.stage="Done" => s.play.returned /\ s.action.status="Complete" /\ Len(s.paidReturns)=Len(s.trash))
====
