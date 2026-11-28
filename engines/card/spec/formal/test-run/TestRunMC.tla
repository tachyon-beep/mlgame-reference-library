----------------------------- MODULE TestRunMC -----------------------------
EXTENDS Section9, TLC

CONSTANT Mutation
VARIABLE s

Runner == "Runner"
EventGrip == 1
EventPlayed == 11
EventHeap == 21
ProgramHeap == 2
OriginalInstall == 12
ScavengedHeap == 22
Reinstalled == 32
ReturnedToStack == 42
OtherCopy == 3
SpareProgram == 4
SpareInstall == 14
StackTop == 5
ScavengeGrip == 6
ScavengePlayed == 16
ScavengeHeap == 26
ReturnedToGrip == 43
ChameleonDefinition == 82
TestRunInstance == 111
ChameleonInstance == 112
ReactionWindow == 92
EffectId == 71
DefinitionId == 72
TurnId == 2
Empty == [i \in {} |-> i]

Card(physical,name,kind,zone,loc,installed,face) ==
 [physical |-> physical,card |-> name,form |-> "Card",side |-> Runner,kind |-> kind,
  zone |-> zone,loc |-> loc,area |-> IF installed THEN "RunnerRig" ELSE "None",
  server |-> "None",serverKind |-> "None",position |-> "None",host |-> 0,installed |-> installed,
  face |-> face,rezzed |-> FALSE,marks |-> {},subtypes |-> IF kind="Program" THEN {"Icebreaker","Fracter"} ELSE {},
  playCost |-> IF name="test_run" THEN 3 ELSE 0,playX |-> FALSE,
  installX |-> FALSE,installCost |-> IF kind="Program" THEN 2 ELSE 0]
InitialObjects ==
 (EventGrip :> Card(EventGrip,"test_run","Event","RunnerHand","Grip",FALSE,"Down"))
 @@ (ProgramHeap :> Card(ProgramHeap,"corroder","Program","RunnerDiscard","Heap",FALSE,"Up"))
 @@ (OtherCopy :> Card(OtherCopy,"corroder","Program","Play","RunnerRig",TRUE,"Up"))
 @@ (SpareProgram :> Card(SpareProgram,"corroder","Program","RunnerHand","Grip",FALSE,"Down"))
 @@ (StackTop :> Card(StackTop,"sure_gamble","Event","RunnerDeck","Stack",FALSE,"Down"))
 @@ (ScavengeGrip :> Card(ScavengeGrip,"scavenge","Event","RunnerHand","Grip",FALSE,"Down"))
Transfer(objects,old,new,row) ==
 [id \in (DOMAIN objects \ {old}) \cup {new} |-> IF id=new THEN row ELSE objects[id]]
Move(objects,old,new,zone,loc,face) ==
 Transfer(objects,old,new,[objects[old] EXCEPT !.zone=zone,!.loc=loc,!.area="None",
      !.face=face,!.installed=FALSE,!.marks={}])
TransferChecked(objects,after,old,new,used,zone,loc,face) ==
 CardBatchTransfer8(objects,after,{old},old :> new,used,zone,face,old :> loc)

Turn == [OpenTurn5(Runner,TurnId,[p \in SetupPlayers |-> 0]) EXCEPT !.formalBegun=TRUE,!.begunCounts[Runner]=1]
SeedLedger == NewConditionalLedger96([activationEpoch |-> Empty,activationSerial |-> 0,definitions |-> Empty])
Init ==
 \E competing \in BOOLEAN:
 LET objects == IF competing THEN InitialObjects @@ (ProgramHeap :> [InitialObjects[ProgramHeap] EXCEPT !.card="chameleon",!.subtypes={"Icebreaker"}])
                ELSE InitialObjects
 IN s=[stage |-> "Play",branch |-> "None",objects |-> objects,used |-> DOMAIN objects,
    deck |-> <<StackTop>>,credits |-> 3,clicks |-> 2,turn |-> Turn,events |-> {},
    play |-> <<>>,ledger |-> SeedLedger,competing |-> competing,
    reference |-> 0,reaction |-> <<>>,reactionOrder |-> <<>>,reactionPasses |-> <<>>,returned |-> 0,resolutions |-> 0,
    finalPaid |-> <<>>,paidPasses |-> <<>>]

PlayEntry(objects,grip,played,used,id,allCostsPaid) ==
 LET open == OpenPlay8(id,grip,Runner,"Action")
     placed == [open EXCEPT !.object=played,!.stage="8.6.7b",!.kind="Event"]
     rows == Transfer(objects,grip,played,PlayedPlacementRow8(objects[grip],TRUE))
     barrier == [placed EXCEPT !.stage="CostBarrier",!.transaction=id+100,!.checkpointRequired=TRUE]
     payment == [id |-> barrier.transaction,procedureId |-> id,object |-> played,allPaid |-> allCostsPaid,
                 basePart |-> PlayInherentPart8(rows[played],0),playCostIgnored |-> FALSE,
                 paidSomething |-> TRUE,checkpointRequired |-> TRUE]
     ready == [barrier EXCEPT !.stage="8.6.7c"]
     active == [ready EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
     met == [active EXCEPT !.stage="8.6.7e"]
     work == [met EXCEPT !.stage="8.6.7f"]
 IN [rows |-> rows,frame |-> work,checked |->
     /\ BeginPlay8(open,placed,objects,rows,played,used,objects[grip].zone="RunnerHand")
     /\ PayPlayStep8(placed,barrier,rows,payment,FALSE,0,TRUE)
     /\ DrainPlayCostBarrier8(barrier,ready,payment.id,id+200,TRUE)
     /\ ActivatePlayedCard8(ready,active)
     /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
     /\ OpenPlayAbilities8(met,work,id+201,TRUE)]
PlayExit(frame,objects,heap,used,effects) ==
 LET cleanup == [frame EXCEPT !.stage="8.6.7g"]
     done == [cleanup EXCEPT !.stage="8.6.7h"]
     met == [done EXCEPT !.stage="8.6.7i"]
     complete == [met EXCEPT !.stage="Complete",!.complete=TRUE]
     returned == [complete EXCEPT !.returned=TRUE]
     disposition == PlayCleanupDisposition8(cleanup,objects,FALSE,FALSE)
     post == Move(objects,frame.object,heap,"RunnerDiscard","Heap","Up")
 IN [rows |-> post,frame |-> returned,checked |->
     /\ FinishPlayAbilities8(frame,cleanup,[playId |-> frame.id,object |-> frame.object,
               allPlayAbilitiesResolved |-> TRUE,ownedTimingIds |-> {},returnedTimingIds |-> {},ownEndTriggersResolved |-> TRUE])
     /\ disposition="Trash"
     /\ FinishPlayCleanup8(cleanup,done,objects,FALSE,FALSE,[playId |-> frame.id,object |-> frame.object,
               disposition |-> disposition,trashInstructionComplete |-> TRUE],effects,effects,Empty)
     /\ TransferChecked(objects,post,frame.object,heap,used,"RunnerDiscard","Heap","Up")
     /\ MeetPlayResolvedConditions8(done,met,{[tag |-> "PlayResolved",object |-> frame.object,
                                    kind |-> frame.kind,actor |-> frame.actor,playId |-> frame.id]})
     /\ CompletePlay8(met,complete)
     /\ ReturnPlayToCaller8(complete,returned,TRUE,frame.caller)]

Install(objects,used,old,new,id,ignored,discount) ==
 LET open == OpenInstall8(id,old,Runner,"Up",<<"PlayInstall",id>>,"None")
     staged == Transfer(objects,old,new,InstallStagingRow8(objects[old],"Up",TRUE))
     stage == [open EXCEPT !.object=new,!.stage="8.5.16b"]
     dest == [NoInstallDestination8 EXCEPT !.loc="RunnerRig",!.area="RunnerRig"]
     declared == [stage EXCEPT !.destination=dest,!.stage="8.5.16c"]
     cost == [declared EXCEPT !.stage="8.5.16d"]
     base == InstallInherentPart8(staged[new],"Up",staged,dest,0)
     (* Discount arithmetic is local. The recovered phase takes a settled transaction
        and treats the explicit credit component as paid even at zero net debit. *)
     tx == [id |-> id+100,procedureId |-> id,object |-> new,allPaid |-> TRUE,
            basePart |-> base,installCostIgnored |-> ignored,paidSomething |-> ~ignored,checkpointRequired |-> ~ignored]
     barrier == [cost EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=tx.checkpointRequired]
     ready == [barrier EXCEPT !.stage="8.5.16e"]
     placed == [ready EXCEPT !.stage="8.5.16f"]
     complete == [placed EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
     checked == [complete EXCEPT !.verificationDone=TRUE]
     returned == [checked EXCEPT !.returned=TRUE]
     installed == [staged EXCEPT ![new]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
     servers == [k \in CentralServers4 |-> [kind |-> "Central"]]
     types == [i \in DOMAIN staged |-> {staged[i].kind}]
     programs == InstalledProgramIds(staged,types) \cup {new}
     demand == [i \in programs |-> 1]
     memory == [programIds |-> programs,demand |-> demand,limit |-> 4,
                allocationFits |-> MemoryFits(0 :> 4,demand,0 :> programs)]
 IN [rows |-> installed,paid |-> IF ignored THEN 0 ELSE IF discount>=base.amount THEN 0 ELSE base.amount-discount,
     checked |->
     /\ BeginInstall8(open,stage,objects,staged,new,used,TRUE,FALSE,TRUE)
     /\ DeclareInstallDestination8(stage,declared,staged,dest,FALSE,servers,DOMAIN servers,FALSE,TRUE,{},{})
     /\ FinishInstallLikeTrash8(declared,cost,staged,{},{},types,[i \in DOMAIN staged |-> staged[i].side],LAMBDA ids : memory,TRUE)
     /\ PayInstallStep8(cost,barrier,staged,tx,0,TRUE)
     /\ DrainInstallCostBarrier8(barrier,ready,tx.id,IF ignored THEN 0 ELSE id+200,TRUE)
     /\ InstallAtDestination8(ready,placed,staged,installed,servers,servers,DOMAIN servers,{},TRUE)
     /\ FinishInstall8(placed,complete,installed,{InstallBeginEvent8(placed)})
     /\ VerifyInstalledCard8(complete,checked,FALSE,TRUE,[performed |-> FALSE,object |-> new,afterInstallation |-> TRUE])
     /\ ReturnInstallToCaller8(checked,returned,TRUE,open.caller)]

ActionStarts(kind,id) ==
 LET key == BasicActionKey5(Runner,kind)
     cardAction == BasicAction5(Runner,kind)
     action == NewAction5(id,Runner,key)
     effects == [action EXCEPT !.status="Effects"]
 IN /\ s.clicks>=cardAction.clicks
    /\ ActionStart5(s.turn,Runner,TRUE,<<[kind |-> "SpendClicks",amount |-> cardAction.clicks]>>,
                    TRUE,TRUE,TRUE,id,key,action)
    /\ ActionEffectsBegin5(action,effects,TRUE)

PlayTestRun ==
 LET cost == s.objects[EventGrip].playCost
     p == PlayEntry(s.objects,EventGrip,EventPlayed,s.used,51,s.credits>=cost)
 IN /\ ActionStarts("Play",51) /\ s.credits>=cost /\ p.checked
    /\ s'=[s EXCEPT !.stage="Install",!.objects=p.rows,!.used=@ \cup {EventPlayed},
            !.play=p.frame,!.clicks=@-1,!.credits=@-cost]

Source == ObjectAbilitySource9(EventPlayed)
Template ==
 LET syntax == [id |-> 70,kind |-> "Conditional",side |-> Runner,cardKind |-> "Event",
          controller |-> Runner,source |-> Source,paidPrefix |-> [present |-> FALSE],
          subroutinePrefix |-> FALSE,arrowAfterFlags |-> FALSE,
          units |-> <<TextUnit93(1,"Condition","Trigger",TRUE,0),TextUnit93(2,"Instruction","None",FALSE,0)>>]
 IN [syntax |-> syntax,activity |-> AbilityDefinition9(syntax.id,"Conditional",Source,"Printed"),
     primaryKind |-> "Trigger",primaryCondition |-> 1,instructions |-> <<74>>,instructionHasWould |-> FALSE,
     trigger |-> [kinds |-> {"TurnEnds"},subject |-> "Any",actor |-> Runner,side |-> Runner],triggerRequirements |-> {},
     effectChoices |-> {{1}},optionalParts |-> {},partsByInstruction |-> 74 :> {1},delayedEffect |-> 0,thisRun |-> FALSE]
ChameleonSource == ObjectAbilitySource9(OriginalInstall)
ChameleonAbility ==
 [Template EXCEPT !.syntax.id=ChameleonDefinition,!.syntax.source=ChameleonSource,!.syntax.cardKind="Program",
  !.activity=AbilityDefinition9(ChameleonDefinition,"Conditional",ChameleonSource,"Printed"),
  !.trigger.kinds={"DiscardPhaseEnds"},!.instructions= <<84>>,!.partsByInstruction=84 :> {1}]
InstallAndCreate ==
 LET i == Install(s.objects,s.used,ProgramHeap,OriginalInstall,52,TRUE,0)
     plan == [OpenInstruction93(73,"Ability",75,Source,"Play",1,"None",<<"CreateConditional">>,FALSE)
                   EXCEPT !.phase="Resolving"]
     parent == [OpenAbilityResolution9(75,"Play",Source,"Play",<<73>>,s.play.id) EXCEPT !.phase="Resolving"]
     trigger == TimingRef9("Turn",s.turn.id)
     receipt == [tag |-> "DelayedConditionalCreation",instruction |-> InstructionWindowRef93(plan),
                 template |-> Template,association |-> "Ordinary",triggerStructure |-> trigger,duration |-> NoTimingRef9]
     effect == [id |-> EffectId,definition |-> DelayedDefinition96(Template,DefinitionId,EffectId),source |-> Source,
                policy |-> "UntilResolution",duration |-> NoTimingRef9,triggerStructure |-> trigger,
                association |-> "Ordinary",runId |-> 0]
     ledger == [s.ledger EXCEPT !.effects=EffectId :> effect,!.usedDelayedEffects={EffectId},!.usedDelayedDefinitions={DefinitionId}]
 IN /\ s.play.stage="8.6.7f"
    /\ ProgramHeap \in SearchZoneIds8(s.objects,"RunnerDiscard") /\ s.objects[ProgramHeap].kind="Program"
    /\ i.checked /\ i.paid=0
    /\ CreateDelayedConditional96(s.ledger,ledger,EffectId,DefinitionId,Template,plan,parent,"None",receipt,NoRun6,{70})
    /\ s'=[s EXCEPT !.stage="Cleanup",!.objects=i.rows,!.used=@ \cup {OriginalInstall},
            !.ledger=ledger,!.reference=OriginalInstall]
Cleanup ==
 LET p == PlayExit(s.play,s.objects,EventHeap,s.used,s.ledger.effects)
 IN /\ p.checked
    /\ s'=[s EXCEPT !.stage="Branch",!.objects=p.rows,!.used=@ \cup {EventHeap},!.play=p.frame]

StartScavenge ==
 LET old == s.reference
     p == PlayEntry(s.objects,ScavengeGrip,ScavengePlayed,s.used,53,
                    old \in DOMAIN s.objects /\ s.objects[old].installed)
     used == s.used \cup {ScavengePlayed}
     trashed == Move(p.rows,old,ScavengedHeap,"RunnerDiscard","Heap","Up")
 IN /\ ~s.competing
    /\ ActionStarts("Play",53) /\ old \in DOMAIN s.objects /\ s.objects[old].kind="Program"
    /\ p.checked /\ p.rows[ScavengePlayed].playCost=0
    /\ TransferChecked(p.rows,trashed,old,ScavengedHeap,used,"RunnerDiscard","Heap","Up")
    /\ UninstallationOccurred8(p.rows[old],trashed[ScavengedHeap])
    /\ s'=[s EXCEPT !.stage="ScavengeInstall",!.objects=trashed,!.used=used \cup {ScavengedHeap},
            !.clicks=@-1,!.play=p.frame,!.events=@ \cup {UninstalledEvent8(old)}]
FinishScavenge ==
 \E branch \in {"Removed","Reinstalled"}:
  LET same == branch="Reinstalled"
      old == IF same THEN ScavengedHeap ELSE SpareProgram
      new == IF same THEN Reinstalled ELSE SpareInstall
      used == s.used \cup {new}
      i == Install(s.objects,s.used,old,new,54,FALSE,s.objects[ScavengedHeap].installCost)
      p == PlayExit(s.play,i.rows,ScavengeHeap,used,s.ledger.effects)
  IN /\ s.objects[old].zone \in {"RunnerHand","RunnerDiscard"} /\ s.objects[old].kind="Program"
     /\ i.checked /\ i.paid=0 /\ p.checked
     /\ s'=[s EXCEPT !.stage="End",!.branch=branch,!.objects=p.rows,!.used=used \cup {ScavengeHeap},!.play=p.frame]

GainCredit ==
 LET a == BasicAction5(Runner,"GainCredit")
 IN /\ ActionStarts("GainCredit",55) /\ a.effect="GainCredit"
    /\ s'=[s EXCEPT !.stage="End",!.branch="Continuous",!.clicks=@-a.clicks,!.credits=@+a.quantity]

EnterFinalPaidWindow ==
 LET decision == [OpenRunnerProcedure5(s.turn) EXCEPT !.step="5.7.1f"]
     latched == [decision EXCEPT !.decision="End"]
     phaseEnd == [decision EXCEPT !.step="5.7.1h"]
     phaseEnded == [phaseEnd EXCEPT !.phaseEndMet=TRUE]
     phaseComplete == [phaseEnded EXCEPT !.step="5.7.1i"]
     discard == [phaseComplete EXCEPT !.step="5.7.2a",!.turn.phase="Discard"]
     hand == SearchZoneIds8(s.objects,"RunnerHand")
     discardCards == [hand |-> hand,discard |-> SearchZoneIds8(s.objects,"RunnerDiscard"),
                      faces |-> [i \in DOMAIN s.objects |-> s.objects[i].face]]
     finalPaid == [discard EXCEPT !.step="5.7.2b"]
     site == TurnPrioritySite9(finalPaid.turn,finalPaid.step,TurnId,s.clicks,finalPaid)
     opening == [tag |-> "PriorityWindowOpening",windowId |-> 91,kind |-> "Paid",site |-> site,
                 members |-> {},instances |-> Empty,group |-> 0,beginning |-> NoTimingRef9,
                 instruction |-> Empty,effectRevision |-> 0]
     stack == <<NewPriorityWindow9(91,"Paid",site,Empty,0,NoTimingRef9,opening.instruction,0)>>
 IN /\ s.play.returned /\ s.clicks=0
    /\ RunnerLatchDecision5(decision,latched,s.clicks,TRUE)
    /\ RunnerStepAdvance5(latched,phaseEnd,TRUE)
    /\ RunnerActionPhaseEndAtStep5(phaseEnd,phaseEnded,{ActionPhaseEndEvent5(s.turn)})
    /\ RunnerStepAdvance5(phaseEnded,phaseComplete,TRUE)
    /\ RunnerStepAdvance5(phaseComplete,discard,TRUE)
    /\ RunnerDiscardAtStep5(discard,discardCards,discardCards,FALSE,MaximumHandSize5(Runner,0,0),{},TRUE,"None",{})
    /\ RunnerStepAdvance5(discard,finalPaid,TRUE)
    /\ OpenPriorityWindow9(s.finalPaid,stack,91,"Paid",site,Empty,opening,{})
    /\ s'=[s EXCEPT !.stage="FinalPaid",!.turn=finalPaid.turn,!.finalPaid=stack]

FinalPaidStep ==
 LET window == WindowTop9(s.finalPaid)
     checkpoint == [tag |-> "NormalPriorityCheckpoint",id |-> 91+window.reception,
                    windowId |-> window.id,reception |-> window.reception,player |-> window.priority,
                    complete |-> TRUE,reactionsDrained |-> TRUE]
     ready == ReplaceWindowTop9(s.finalPaid,[window EXCEPT !.stage="Ready",!.checkpoint=checkpoint.id])
     passed == ReplaceWindowTop9(s.finalPaid,PassPriorityFrame9(window))
 IN \/ /\ CheckpointPriority9(s.finalPaid,ready,checkpoint)
       /\ s'=[s EXCEPT !.finalPaid=ready]
    \/ /\ PassPriority9(s.finalPaid,passed,window.priority,Empty)
       /\ s'=[s EXCEPT !.finalPaid=passed,!.paidPasses=Append(@,window.priority)]

FinalPaidDrained == ~WindowTop9(s.finalPaid).open

EndTurn ==
 LET finalPaid == [OpenRunnerProcedure5(s.turn) EXCEPT !.step="5.7.2b",!.phaseEndMet=TRUE]
     loseClicks == [finalPaid EXCEPT !.step="5.7.2c"]
     pool == [p \in SetupPlayers |-> IF p=Runner THEN s.clicks ELSE 0]
     formal == [loseClicks EXCEPT !.step="5.7.2d"]
     done == [formal EXCEPT !.turn.formalEnded=TRUE]
     events == TurnEndEvents5(formal.turn)
     drained == FinalPaidDrained \/ (Mutation="SkipCorpPass" /\ s.paidPasses= <<Runner>>)
 IN /\ RunnerStepAdvance5(finalPaid,loseClicks,drained)
    /\ RunnerLoseClicksAtStep5(loseClicks,pool,pool)
    /\ RunnerStepAdvance5(loseClicks,formal,TRUE)
    /\ RunnerFormalEndAtStep5(formal,done,events)
    /\ s'=[s EXCEPT !.stage="Recognize",!.turn=done.turn,!.events=@ \cup events]

Installed(id) == id \in DOMAIN s.objects /\ s.objects[id].zone="Play" /\ s.objects[id].installed
Reference ==
 IF Mutation="StaleId"
 THEN {i \in DOMAIN s.objects : Installed(i) /\ s.objects[i].physical=ProgramHeap}
 ELSE IF Installed(s.reference) /\ UninstalledEvent8(s.reference) \notin s.events THEN {s.reference} ELSE {}
ReactionGroup == 1
TurnEndCheckpoint == 1
TurnEndOccurrence == 102
Snapshot(ledger,objects,id,checkpoint,point) ==
 LET delayed == DelayedConditionalDefinitions96(ledger.effects)
     definitions == IF s.competing THEN delayed @@ (ConditionalKey96(ChameleonAbility) :> ChameleonAbility) ELSE delayed
 IN SnapshotWithConditionalRegistry96(
      [id |-> id,checkpointId |-> checkpoint,point |-> point,objects |-> objects,
       definitions |-> definitions,present |-> {definitions[key].syntax.id : key \in DOMAIN definitions},
       effects |-> ledger.effects,holds |-> ledger.holds,
       ordinaryActivity |-> [key \in DOMAIN definitions |-> key.ability=ChameleonDefinition
              /\ OriginalInstall \in DOMAIN objects /\ objects[OriginalInstall].installed],
       activity |-> ActivityContext9,points |-> [p \in SetupPlayers |-> 0],
       activationEpoch |-> ConditionalEpochMap96(ledger,definitions),activationSerial |-> ledger.activationSerial],ledger)
Checkpoint(ledger,objects,caller,events) ==
 LET id == ledger.lastCheckpoint+1
 IN [tag |-> "ConditionalCheckpoint",point |-> "10.3.1a",id |-> id,
     previousCheckpoint |-> ledger.lastCheckpoint,serial |-> ledger.serial+1,previousSnapshot |-> ledger.lastSnapshot,
     beginSnapshot |-> Snapshot(ledger,objects,200+2*id,id,"CheckpointBeginning"),
     processingSnapshot |-> Snapshot(ledger,objects,201+2*id,id,"10.3.1a"),
     stepSerial |-> ledger.stepSerial,occurrences |-> events,caller |-> caller]
CommitCheckpoint(ledger,cp,allocation,bindings) ==
 LET keys == DOMAIN allocation
     ids == {allocation[key] : key \in keys}
 IN [ledger EXCEPT !.activationEpoch=cp.processingSnapshot.activationEpoch,!.lastCheckpoint=cp.id,
     !.checkpointIds=@ \cup {cp.id},!.checkpoints=@ @@ (cp.id :> [caller |-> cp.caller]),
     !.serial=cp.serial,!.lastSnapshot=cp.processingSnapshot,!.processed=@ \cup DOMAIN cp.occurrences,
     !.instances=[id \in DOMAIN @ \cup ids |->
         IF id \in ids THEN LET key == CHOOSE k \in keys : allocation[k]=id
                                binding == bindings[key]
                            IN NewConditionalInstance96(id,cp.processingSnapshot.definitions[key.definition],
                                                         cp,key.occurrence,binding.windowId,binding.group)
         ELSE @[id]]]
ProcessCheckpoint(before,after,stack,cp,conditions,allocation,bindings,usedWindows) ==
 ProcessConditionalCheckpoint96(before,after,stack,stack,cp.processingSnapshot.definitions,cp,
                                conditions,allocation,bindings,Empty,Empty,usedWindows)
Recognize ==
 LET formalEnd == {e \in s.events : e.tag \in {"TurnEnds","DiscardPhaseEnds"}}
     turnEnd == CHOOSE e \in formalEnd : e.tag="TurnEnds"
     snapshot == Snapshot(s.ledger,s.objects,200,TurnEndCheckpoint,"Occurrence")
     eventMap == [id \in {TurnEndOccurrence,TurnEndOccurrence+1} |->
       LET source == CHOOSE e \in formalEnd : e.tag=(IF id=TurnEndOccurrence THEN "TurnEnds" ELSE "DiscardPhaseEnds")
       IN [id |-> id,kind |-> source.tag,actor |-> source.actor,side |-> source.actor,
           scopeKind |-> "Global",structure |-> TimingRef9("Turn",source.turnId),snapshot |-> snapshot]]
     cp == Checkpoint(s.ledger,s.objects,[kind |-> "RunnerFormalEnd",turnId |-> turnEnd.turnId,step |-> "5.7.2d"],eventMap)
     definitions == cp.processingSnapshot.definitions
     conditions == [key \in DOMAIN definitions |-> [id \in DOMAIN eventMap |->
       [tag |-> "ConditionalTriggerStipulations",ability |-> key.ability,source |-> key.source,
        occurrence |-> id,snapshotId |-> snapshot.id,results |-> Empty]]]
     admitted == IF Mutation="SourceLiveness" THEN {key \in DOMAIN definitions : key.source.object \in DOMAIN s.objects}
                 ELSE DOMAIN definitions
     candidates == {[definition |-> key,occurrence |-> IF key.ability=DefinitionId THEN TurnEndOccurrence ELSE TurnEndOccurrence+1]
                    : key \in admitted}
     allocation == [key \in candidates |-> IF key.definition.ability=DefinitionId THEN TestRunInstance ELSE ChameleonInstance]
     bindings == [key \in candidates |-> [kind |-> "Reaction",checkpointId |-> cp.id,windowId |-> ReactionWindow,group |-> ReactionGroup]]
     ledger == CommitCheckpoint(s.ledger,cp,allocation,bindings)
 IN /\ formalEnd=TurnEndEvents5(s.turn) /\ s.turn.formalEnded
    /\ (ProcessCheckpoint(s.ledger,ledger,s.reaction,cp,conditions,allocation,bindings,{91}) \/ Mutation="SourceLiveness")
    /\ s'=[s EXCEPT !.stage="OpenReaction",!.ledger=ledger]

OpenReaction ==
 LET procedure == [OpenRunnerProcedure5(s.turn) EXCEPT !.step="5.7.2d",!.phaseEndMet=TRUE]
     site == TurnPrioritySite9(s.turn,procedure.step,TurnId,s.clicks,procedure)
     members == ConditionalWindowMembers96(s.ledger.instances,ReactionWindow)
     opening == [tag |-> "PriorityWindowOpening",windowId |-> ReactionWindow,kind |-> "Reaction",site |-> site,
                 members |-> DOMAIN members,instances |-> members,group |-> ReactionGroup,beginning |-> NoTimingRef9,
                 instruction |-> Empty,effectRevision |-> 0,preparation |-> <<"ConditionsMet","PendingGroup">>]
     stack == <<NewPriorityWindow9(ReactionWindow,"Reaction",site,members,ReactionGroup,NoTimingRef9,Empty,0)>>
 IN /\ OpenConditionalReaction96(s.reaction,stack,s.ledger,ReactionWindow,site,opening,{91})
    /\ s'=[s EXCEPT !.stage="Reaction",!.reaction=stack]

ReceiveReaction ==
 LET w == WindowTop9(s.reaction)
     cp == Checkpoint(s.ledger,s.objects,ConditionalPriorityCaller96(w),Empty)
     ledger == CommitCheckpoint(s.ledger,cp,Empty,Empty)
     stack == ReplaceWindowTop9(s.reaction,[w EXCEPT !.stage="Ready",!.checkpoint=cp.id])
     receipt == [tag |-> "NormalPriorityCheckpoint",id |-> cp.id,windowId |-> w.id,reception |-> w.reception,
                 player |-> w.priority,complete |-> TRUE,reactionsDrained |-> ConditionalCheckpointDrained96(ledger,s.reaction,cp.id)]
 IN /\ w.stage="NeedCheckpoint"
    /\ ProcessCheckpoint(s.ledger,ledger,s.reaction,cp,Empty,Empty,Empty,{91,ReactionWindow})
    /\ CheckpointPriorityWithConditionals96(ledger,s.reaction,stack,receipt)
    /\ s'=[s EXCEPT !.reaction=stack,!.ledger=ledger]

ResolveReaction(instance) ==
 LET testRun == instance=TestRunInstance
     w == WindowTop9(s.reaction)
     d == s.ledger.instances[instance].definitionCopy
     source == d.syntax.source
     zone == IF source.object \in DOMAIN s.objects THEN s.objects[source.object].zone ELSE "None"
     option == PriorityOption9(instance,"Conditional",Runner,d.syntax.id,instance,source,0,{})
     transaction == 900+instance
     legality == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,option |-> option,
                  legal |-> TRUE,active |-> TRUE,transactionId |-> transaction,costsPayable |-> TRUE]
     busy == ReplaceWindowTop9(s.reaction,StartPriorityOptionFrame9(w,option,transaction))
     p == OpenConditionalProcedure96(instance,d,w,option,transaction,zone)
     work == IF testRun THEN "ReturnOriginalInstallation" ELSE "ReturnChameleonToGrip"
     plan == OpenInstruction93(d.instructions[1],"Ability",instance,source,zone,1,"None",<<work>>,FALSE)
     imminentPlan == [plan EXCEPT !.announced=TRUE,!.phase="Imminent"]
     imminent == [p EXCEPT !.phase="Imminent",!.ability.phase="Imminent",!.ability.firstImminent=TRUE,!.ability.detached=TRUE]
     selected == [s.ledger EXCEPT !.instances[instance].status="Imminent"]
     targets == [tag |-> "InstructionTargets",instruction |-> plan.id,abilityInstance |-> instance,
                 source |-> source,sourceZone |-> zone,index |-> 1,valid |-> TRUE,targets |-> {}]
     entry == [tag |-> "AbilityInstructionEntry",abilityInstance |-> instance,instruction |-> plan.id,
                source |-> source,sourceZone |-> zone,index |-> 1,schedulerAllows |-> TRUE,
                sourceEligible |-> TRUE,checkpointAndAllNewerChainsComplete |-> TRUE,checkpointId |-> 0]
     restrictions == [tag |-> "AbilityRestrictions",ability |-> d.syntax.id,source |-> source,results |-> Empty]
     refs == IF testRun THEN Reference ELSE {OriginalInstall}
     id == IF refs={} THEN 0 ELSE CHOOSE i \in refs : TRUE
     destination == IF testRun THEN ReturnedToStack ELSE ReturnedToGrip
     zoneTo == IF testRun THEN "RunnerDeck" ELSE "RunnerHand"
     locationTo == IF testRun THEN "Stack" ELSE "Grip"
     post == IF id=0 THEN s.objects ELSE Move(s.objects,id,destination,zoneTo,locationTo,"Down")
     expectedEffects == IF testRun /\ id=0 THEN {} ELSE {work}
     expected == [tag |-> "ConditionalExpectedEffects",point |-> "ExpectedEffectsBeforeInterrupt",
                  instruction |-> InstructionWindowRef93(imminentPlan),effects |-> expectedEffects]
     noModifiers == [tag |-> "NoInstructionInterruptModifiers",instruction |-> expected.instruction,
                     conditionalInstances |-> {},paidInterruptAbilities |-> {}]
     clearance == [tag |-> "InstructionInterruptReturn",instruction |-> plan.id,revision |-> plan.revision,
                   origin |-> plan.origin,abilityInstance |-> instance,index |-> 1,source |-> source,sourceZone |-> zone,
                   windowId |-> 0,openingRevision |-> plan.revision,complete |-> TRUE]
     resolving == [imminent EXCEPT !.phase="Resolve",!.ability.phase="Resolving"]
     resolvingPlan == [imminentPlan EXCEPT !.phase="Resolving"]
     resolvingLedger == [selected EXCEPT !.instances[instance].status="Resolving",
                         !.instances[instance].expected=1 :> [instruction |-> expected.instruction,effects |-> expectedEffects]]
     endedPlan == [resolvingPlan EXCEPT !.phase="Complete",!.cursor=2,!.completedSteps= <<work>>]
     ended == [resolving EXCEPT !.phase="InstructionCheckpoint",!.ability.phase="Complete",
               !.ability.lastFinished=TRUE,!.ability.complete=TRUE]
     candidate == [resolvingLedger EXCEPT !.instances[instance].status="Complete",!.effects=EffectsAfterConditionalResolution96(@,d)]
     beforeSnapshot == Snapshot(resolvingLedger,s.objects,300+instance,w.checkpoint,"BeforeInstruction")
     rawAfter == Snapshot(candidate,post,400+instance,w.checkpoint,"AfterInstruction")
     lost == ConditionalActivityLosses96(beforeSnapshot,rawAfter)
     ledger == ConditionalActivityLedger96(
         [candidate EXCEPT !.activationEpoch=[key \in DOMAIN @ |-> @[key]+(IF key \in lost THEN 1 ELSE 0)],
          !.activationSerial=@+(IF lost={} THEN 0 ELSE 1)],rawAfter.definitions,
         [rawAfter EXCEPT !.activationEpoch=[key \in DOMAIN @ |-> @[key]+(IF key \in lost THEN 1 ELSE 0)]])
     readyStack == [i \in 1..Len(busy) |->
         LET lostPending == {a \in busy[i].pending : ledger.instances[a].status="Lost"}
         IN [busy[i] EXCEPT !.pending=@ \ lostPending,!.lostPending=@ \cup lostPending]]
     afterSnapshot == [rawAfter EXCEPT !.activationEpoch=ledger.activationEpoch,!.activationSerial=ledger.activationSerial]
     cp == Checkpoint(ledger,post,ConditionalInstructionCaller96(ended),Empty)
     committed == CommitCheckpoint(ledger,cp,Empty,Empty)
     drained == ConditionalCheckpointDrained96(committed,readyStack,cp.id)
     instructionReceipt == [tag |-> "ConditionalInstructionCheckpoint",id |-> cp.id,abilityInstance |-> instance,
                            transactionId |-> transaction,source |-> source,instruction |-> plan.id,index |-> 1,
                            complete |-> TRUE,allNewerChainsComplete |-> drained]
     complete == [ended EXCEPT !.phase="Complete",!.checkpoint=cp.id]
     finished == [complete EXCEPT !.phase="Returned",!.ability.returned=TRUE]
     returnReceipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> option,transactionId |-> transaction,
                       triggerPayment |-> [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> option,
                         transactionId |-> transaction,allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE],
                       allCostsPaid |-> TRUE,optionComplete |-> complete.ability.complete,
                       childrenReturned |-> drained,reactionsDrained |-> drained,finalCheckpointId |-> cp.id]
     after == ReplaceWindowTop9(readyStack,CompletePriorityOptionFrame9(WindowTop9(readyStack)))
 IN /\ BeginConditionalResolution96(s.ledger,selected,s.reaction,busy,p,imminent,d,
              Snapshot(s.ledger,s.objects,300,w.checkpoint,"BeginResolution"),instance,option,legality,Empty,
              plan,imminentPlan,targets,entry,Empty,restrictions)
    /\ ResolveConditionalWithoutInterrupt96(selected,resolvingLedger,busy,imminent,resolving,
                                             imminentPlan,resolvingPlan,noModifiers,clearance,expected)
    /\ id#0 =>
         /\ TransferChecked(s.objects,post,id,destination,s.used,zoneTo,locationTo,"Down")
         /\ UninstallationOccurred8(s.objects[id],post[destination])
    /\ CarryConditionalInstruction96(resolvingLedger,candidate,ledger,busy,readyStack,resolving,ended,resolvingPlan,endedPlan,
          [tag |-> "InstructionStepReturn",instruction |-> plan.id,index |-> 1,step |-> work,complete |-> TRUE],
          beforeSnapshot,afterSnapshot)
    /\ ProcessCheckpoint(ledger,committed,readyStack,cp,Empty,Empty,Empty,{91,ReactionWindow})
    /\ ConditionalInstructionCheckpoint96(committed,readyStack,ended,complete,instructionReceipt)
    /\ FinishConditionalProcedure96(readyStack,after,complete,finished,returnReceipt)
    /\ s'=[s EXCEPT !.objects=post,!.returned=IF testRun THEN id ELSE @,
      !.deck=IF testRun /\ id#0 THEN <<ReturnedToStack>> \o @ ELSE @,
      !.used=IF id=0 THEN @ ELSE @ \cup {destination},
      !.events=IF id=0 THEN @ ELSE @ \cup {UninstalledEvent8(id)},
      !.ledger=committed,!.reaction=after,!.reactionOrder=Append(@,instance),
      !.resolutions=IF testRun THEN @+1 ELSE @]

PassReaction ==
 LET w == WindowTop9(s.reaction)
     stack == ReplaceWindowTop9(s.reaction,PassPriorityFrame9(w))
     candidate == ConditionalPendingAfterWindows96(s.ledger,stack)
 IN /\ w.stage="Ready"
    /\ (PassConditionalPriority96(s.ledger,candidate,candidate,s.reaction,stack,w.priority,Empty,
          Snapshot(s.ledger,s.objects,500,w.checkpoint,"BeforePass"),
          Snapshot(candidate,s.objects,501,w.checkpoint,"AfterPass"))
        \/ (Mutation="PassMandatoryReaction" /\ w.priority=Runner /\ w.pending # {}))
    /\ s'=[s EXCEPT !.reaction=stack,!.ledger=candidate,!.reactionPasses=Append(@,w.priority)]

FinishTurnEnd ==
 /\ ConditionalCheckpointDrained96(s.ledger,s.reaction,TurnEndCheckpoint)
 /\ PopClosedPriorityWindow9(s.reaction,<<>>)
 /\ s'=[s EXCEPT !.stage="Done",!.reaction= <<>>]

Progress ==
 CASE s.stage="Play" -> PlayTestRun
   [] s.stage="Install" -> InstallAndCreate
   [] s.stage="Cleanup" -> Cleanup
   [] s.stage="Branch" -> StartScavenge \/ GainCredit
   [] s.stage="ScavengeInstall" -> FinishScavenge
   [] s.stage="End" -> EnterFinalPaidWindow
   [] s.stage="FinalPaid" -> FinalPaidStep \/ EndTurn
   [] s.stage="Recognize" -> Recognize
   [] s.stage="OpenReaction" -> OpenReaction
   [] s.stage="Reaction" ->
        ReceiveReaction \/ PassReaction \/ FinishTurnEnd \/
        (WindowTop9(s.reaction).stage="Ready" /\ \E id \in WindowTop9(s.reaction).pending : ResolveReaction(id))
   [] OTHER -> FALSE
Next == Progress \/ (s.stage="Done" /\ UNCHANGED s)
Spec == Init /\ [][Next]_s /\ WF_s(Progress)
Termination == <>(s.stage="Done")

Inventory ==
 /\ DOMAIN s.objects \subseteq s.used
 /\ {s.objects[i].physical : i \in DOMAIN s.objects} = DOMAIN InitialObjects
 /\ Cardinality(DOMAIN s.objects)=Cardinality(DOMAIN InitialObjects)
 /\ s.objects[OtherCopy]=InitialObjects[OtherCopy]
 /\ DeckObjectOrder8(s.objects,Runner,s.deck)

FinalPaidOrder ==
 /\ s.stage="FinalPaid" =>
      LET window == WindowTop9(s.finalPaid)
      IN /\ window.site.step="5.7.2b" /\ window.active=Runner
         /\ window.reception=IF s.paidPasses= <<>> THEN 1 ELSE 2
         /\ window.priority=IF ~window.open THEN "None" ELSE IF s.paidPasses= <<>> THEN Runner ELSE "Corp"
         /\ ~s.turn.formalEnded /\ {e \in s.events : e.tag="TurnEnds"}={}
 /\ s.turn.formalEnded => FinalPaidDrained /\ s.paidPasses= <<Runner,"Corp">>

DelayedReturn ==
 /\ s.stage \in {"Branch","ScavengeInstall","End","FinalPaid","Recognize","OpenReaction","Reaction","Done"} =>
      /\ EventPlayed \notin DOMAIN s.objects /\ s.objects[EventHeap].physical=EventGrip
      /\ s.objects[EventHeap].zone="RunnerDiscard"
      /\ s.credits=(IF s.branch="Continuous" THEN 1 ELSE 0)
      /\ s.reference=OriginalInstall
 /\ s.resolutions=0 => s.deck= <<StackTop>>
 /\ s.stage \in {"Cleanup","Branch","ScavengeInstall","End","FinalPaid","Recognize"} =>
      DOMAIN s.ledger.effects={EffectId}
 /\ s.stage="OpenReaction" => DOMAIN s.ledger.instances={TestRunInstance} \cup (IF s.competing THEN {ChameleonInstance} ELSE {})
 /\ s.stage="Done" =>
      /\ DOMAIN s.ledger.effects={} /\ s.ledger.usedDelayedEffects={EffectId}
      /\ s.clicks=0 /\ s.turn.formalEnded /\ s.resolutions=1
      /\ CASE s.branch="Continuous" ->
               IF s.competing /\ s.reactionOrder[1]=ChameleonInstance THEN
                  /\ s.returned=0 /\ s.deck= <<StackTop>>
                  /\ s.objects[ReturnedToGrip].physical=ProgramHeap /\ s.objects[ReturnedToGrip].zone="RunnerHand"
               ELSE
                  /\ s.returned=OriginalInstall /\ s.deck= <<ReturnedToStack,StackTop>>
                  /\ s.objects[ReturnedToStack].physical=ProgramHeap /\ s.objects[ReturnedToStack].face="Down"
            [] s.branch="Reinstalled" ->
               /\ s.returned=0 /\ s.deck= <<StackTop>>
               /\ Installed(Reinstalled) /\ s.objects[Reinstalled].physical=ProgramHeap /\ ~Installed(OriginalInstall)
            [] s.branch="Removed" ->
               /\ s.returned=0 /\ s.deck= <<StackTop>>
               /\ s.objects[ScavengedHeap].physical=ProgramHeap /\ s.objects[ScavengedHeap].zone="RunnerDiscard"
               /\ Installed(SpareInstall) /\ s.objects[SpareInstall].physical=SpareProgram
            [] OTHER -> FALSE
ReactionOrder ==
 LET expected == IF s.competing THEN {TestRunInstance,ChameleonInstance} ELSE {TestRunInstance}
     completed == {s.reactionOrder[i] : i \in 1..Len(s.reactionOrder)}
     lost == IF s.competing /\ s.reactionOrder= <<TestRunInstance>> THEN {ChameleonInstance} ELSE {}
     drained == completed \cup lost
 IN /\ completed \subseteq expected /\ Cardinality(completed)=Len(s.reactionOrder)
    /\ s.reactionPasses # <<>> => drained=expected
    /\ s.stage \in {"Reaction","Done"} =>
         /\ \A id \in completed : s.ledger.instances[id].status="Complete"
         /\ \A id \in lost : s.ledger.instances[id].status="Lost"
    /\ s.stage="Reaction" =>
         LET w == WindowTop9(s.reaction)
         IN /\ w.site.step="5.7.2d" /\ w.active=Runner /\ s.turn.formalEnded
            /\ DOMAIN w.members=expected
            /\ w.pending=expected \ drained
            /\ s.reactionPasses= <<>> => w.priority=Runner
    /\ s.stage="Done" => s.reaction= <<>> /\ s.reactionPasses= <<Runner,"Corp">> /\ drained=expected
=============================================================================
