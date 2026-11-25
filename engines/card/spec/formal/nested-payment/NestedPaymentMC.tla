---- MODULE NestedPaymentMC ----
EXTENDS Section10

CONSTANT ReverseUnless
VARIABLE n
CorpSeat == "Corp"
RunnerSeat == "Runner"
Charlatan == 1
MIC == 2
RemoteIce == 3
HQIce == 4
MICHeap == 5
Remote == "Remote"
EmptyNested == [i \in {} |-> i]
CharlatanSHA == "c683c3ff12ccf37132e3cc94c711952e10e6ea5792782e5126c2fc0639c815f5"
MICSHA == "9d0161392448ef194df414e3d19b889845d7228bdb098db40b9e318acfab453f"
IceWallSHA == "b04d412cb69399a030ca5c4b6295552c34f4bf9aecdc7694dfb180370d6249d3"
FrameJobSHA == "59072180dfb139ec9948ed90e542dc9cb7c54165d666092820790dc2f89eca6e"
StandoffSHA == "7ca2f6e740b402852c6329849ab7d76d437aaacf56438c19a6224c265848f8ed"
Servers ==
 [server \in CentralServers4 \cup {Remote} |-> [kind |-> IF server=Remote THEN "Remote" ELSE "Central"]]
InitialLayout ==
 [orders |-> [name \in DOMAIN Servers |-> CASE name=Remote -> <<"RemoteInner","RemoteOuter">>
                                             [] name="HQ" -> <<"HQOuter">> [] OTHER -> <<>>],
  slots |-> [p \in {"RemoteInner","RemoteOuter","HQOuter"} |->
     [server |-> IF p="HQOuter" THEN "HQ" ELSE Remote,
      ice |-> CASE p="RemoteInner" -> MIC [] p="RemoteOuter" -> RemoteIce [] OTHER -> HQIce,
      reservation |-> 0,retained |-> FALSE]],used |-> {"RemoteInner","RemoteOuter","HQOuter"}]
Objects ==
 [id \in 1..4 |->
   [form |-> "Card",card |-> id,kind |-> IF id=Charlatan THEN "Resource" ELSE "Ice",
    sourceSHA |-> CASE id=Charlatan -> CharlatanSHA [] id=MIC -> MICSHA [] OTHER -> IceWallSHA,
    zone |-> "Play",loc |-> IF id=Charlatan THEN "Rig" ELSE "Protecting",
    server |-> CASE id=Charlatan -> "None" [] id=HQIce -> "HQ" [] OTHER -> Remote,
    side |-> IF id=Charlatan THEN RunnerSeat ELSE CorpSeat,face |-> "Up",installed |-> TRUE,
    rezzed |-> id#Charlatan,host |-> 0,marks |-> {}, strength |-> IF id \in {RemoteIce,HQIce} THEN 1 ELSE 0]]
Turn == [id |-> 2,owner |-> RunnerSeat,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
         begunCounts |-> [p \in SetupPlayers |-> 1]]
ActionKey == CardActionKey5(Charlatan,11)
RunCaller == <<"Charlatan",11,1>>
ActionRunId == "CharlatanRun"
Run0 == OpenRun6(20,21,RunCaller)
NestedInit ==
 \E clicks \in {2,3}:
 \E credits \in {0,1}:
 n=[stage |-> "Action", startingClicks |-> clicks,startingCredits |-> credits,clicks |-> clicks,credits |-> credits,
    run |-> NoRun6, action |-> <<>>, approach |-> <<>>, encounter |-> <<>>, layout |-> InitialLayout,
    objects |-> Objects, window |-> <<>>, actionWindow |-> <<>>, charChoice |-> "None", micChoice |-> "None", playedMIC |-> FALSE,
    charOffer |-> {}, micOffer |-> {}, seen |-> {}, marker |-> EmptyNested, checkpoint |-> EmptyNested,
    cps |-> <<>>, triggerPayment |-> EmptyNested, micPayment |-> EmptyNested, micUsed |-> FALSE,
    micProcedure |-> EmptyNested,endControl |-> EmptyNested, returned |-> FALSE,
    bypassed |-> FALSE,endReason |-> "None", endEvents |-> {}, directive |-> "None"]
Step(r,s) == [r EXCEPT !.step=s]
Phase(r,name,s,id) == [r EXCEPT !.phase=name,!.step=s,!.phaseId=id,!.usedPhaseIds=@ \cup {id}]
Control(r,encounter,paid) ==
 [run |-> r,phaseEndedIds |-> r.usedPhaseIds \ {r.phaseId},encounter |-> encounter,
  accesses |-> EmptyNested,breaches |-> EmptyNested,abortedEncounters |-> {},abortedAccesses |-> {},abortedBreaches |-> {},
  windowCleanupDue |-> FALSE,onlyWindowCleanup |-> FALSE,phaseStepsSkipped |-> FALSE,
  redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE,paidOpen |-> paid]
NewPaidWindow(r,approach,id) ==
 LET site == RunPrioritySite9(Turn,r,approach,n.layout,[run |-> r,returned |-> FALSE])
 IN NewPriorityWindow9(id,"Paid",site,EmptyNested,0,NoTimingRef9,EmptyNested,0)
Opening(w) ==
 [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> w.kind,site |-> w.site,members |-> {},
  instances |-> EmptyNested,group |-> 0,beginning |-> NoTimingRef9,instruction |-> EmptyNested,effectRevision |-> 0]
Receive(w,next) ==
 LET id == 10*w.id+w.reception
     receipt == [tag |-> "NormalPriorityCheckpoint",id |-> id,windowId |-> w.id,reception |-> w.reception,
                 player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE]
 IN /\ next= <<[w EXCEPT !.stage="Ready",!.checkpoint=id]>>
    /\ CheckpointPriority9(<<w>>,next,receipt)
QuietPaid(r,approach,id) ==
 LET w == NewPaidWindow(r,approach,id)
     ready == [w EXCEPT !.stage="Ready",!.checkpoint=10*w.id+w.reception]
     passed == PassPriorityFrame9(ready)
     second == [passed EXCEPT !.stage="Ready",!.checkpoint=10*passed.id+passed.reception]
     closed == PassPriorityFrame9(second)
 IN /\ OpenPriorityWindow9(<<>>,<<w>>,id,"Paid",w.site,EmptyNested,Opening(w),{})
    /\ Receive(w,<<ready>>) /\ PassPriority9(<<ready>>,<<passed>>,RunnerSeat,EmptyNested)
    /\ Receive(passed,<<second>>) /\ PassPriority9(<<second>>,<<closed>>,CorpSeat,EmptyNested)
StartCharlatan ==
 /\ n.stage="Action" /\ n.objects[Charlatan].installed /\ n.objects[Charlatan].sourceSHA=CharlatanSHA
 /\ LET a == NewAction5(1,RunnerSeat,ActionKey)
        site == TurnPrioritySite9(Turn,"5.7.1f",10,n.clicks,[turn |-> Turn,step |-> "5.7.1f"])
        w == NewPriorityWindow9(10,"Action",site,EmptyNested,0,NoTimingRef9,EmptyNested,0)
        ready == [w EXCEPT !.stage="Ready",!.checkpoint=10*w.id+w.reception]
        opt == PriorityOption9(11,"Action",RunnerSeat,11,0,ObjectAbilitySource9(Charlatan),0,{})
        legality == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> ready.reception,
                     option |-> opt,legal |-> TRUE,active |-> TRUE,transactionId |-> 12,costsPayable |-> n.clicks>=2]
        busy == <<StartPriorityOptionFrame9(ready,opt,12)>>
    IN /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,w.kind,site,EmptyNested,Opening(w),{})
       /\ Receive(w,<<ready>>)
       /\ BeginPriorityOption9(<<ready>>,busy,opt,n.objects,legality,EmptyNested)
       /\ ActionStart5(Turn,RunnerSeat,TRUE,<<[kind |-> "SpendClicks",amount |-> 2]>>,
                          ready.open,n.clicks>=2,TRUE,a.id,ActionKey,a)
       /\ n'=[n EXCEPT !.stage="RunSelection",!.clicks=@-2,!.action=a,!.run=Run0,!.window=busy]
WindowPayment(w) ==
 [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
  allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
LaunchRun ==
 /\ n.stage="RunSelection"
 /\ \E server \in {"HQ",Remote}:
   LET a == [n.action EXCEPT !.status="Effects"]
       nested == [a EXCEPT !.status="Nested",!.nested=ActionRunId]
       f == OpenInitiation6(n.run)
       selected == [f EXCEPT !.run.attacked=server,!.announced=TRUE,!.costsPaid=TRUE]
       bad == [selected EXCEPT !.run.step="6.9.1b"]
       funded == [bad EXCEPT !.badPubAdded=TRUE]
       beforeBegin == [funded EXCEPT !.run.step="6.9.1c"]
       live == [beforeBegin EXCEPT !.run.formalBegun=TRUE]
       beforePos == Step(live.run,"6.9.1d")
       placed == [beforePos EXCEPT !.position=OutermostOccupiedPosition6(n.layout,server)]
       finish == Step(placed,"6.9.1f")
       approach == Phase(finish,"Approach","6.9.2a",22)
       event == {[tag |-> "RunServerAnnounced",runId |-> n.run.id,server |-> server]}
   IN /\ ActionEffectsBegin5(n.action,a,TRUE) /\ ActionNestedBegin5(a,nested,ActionRunId)
      /\ AnnounceRunServer6(f,selected,server,Servers,TRUE,TRUE,event)
      /\ AddInitiationBadPublicity6(bad,funded,0,0,0)
      /\ FormalRunBegin6(beforeBegin,live,{RunBeginEvent6(beforeBegin.run)})
      /\ SetInitialRunnerPosition6(beforePos,placed,n.layout,"6.9.1d")
      /\ QuietPaid(Step(placed,"6.9.1e"),OpenApproach6(placed),25)
      /\ CompleteInitiationRunView6(finish,approach,n.layout,22,TRUE)
      /\ n'=[n EXCEPT !.stage="Approach",!.run=approach,!.action=nested,!.triggerPayment=WindowPayment(WindowTop9(n.window)),!.actionWindow=n.window]

ApproachIce ==
 IF n.run.position \in DOMAIN n.layout.slots THEN n.layout.slots[n.run.position].ice ELSE 0
BeginApproach ==
 /\ n.stage="Approach"
 /\ LET r == n.run
        f == OpenApproach6(r)
        begun == [f EXCEPT !.begun=TRUE]
        event == {[tag |-> "ApproachIce",ice |-> ApproachIce,phaseId |-> r.phaseId,runId |-> r.id]}
    IN /\ BeginApproach6(r,f,begun,n.layout,event)
       /\ n.objects[ApproachIce].rezzed /\ n.seen={}
       /\ n'=[n EXCEPT !.stage="CharlatanOffer",!.approach=begun,!.seen=@ \cup {r.phaseId}]
PositiveMenu == {"Decline"} \cup (IF n.credits>=n.objects[ApproachIce].strength THEN {"Pay"} ELSE {})
NestedOps(payer,kind,amount) ==
 [tag |-> "NestedCostChoice",kind |-> "NestedCostChoice",controlNode |-> 1,chooser |-> payer,
  payer |-> payer,cost |-> [kind |-> kind,amount |-> amount],options |-> {"Pay","Decline"}]
NestedInstructionReceipt(owner,payer,kind,amount,choice) ==
 LET operation == NestedOps(payer,kind,amount)
     source == ObjectAbilitySource9(owner)
     ref == [source |-> source,node |-> 1,run |-> n.run.id]
     effects == [i \in {1} |-> operation]
     ret == [tag |-> "ExpectedEffectsProcedureReturn",contextId |-> 71+owner,
             instruction |-> ref,effects |-> effects,complete |-> TRUE,childrenReturned |-> TRUE]
     context == [id |-> ret.contextId,currentRef |-> ref,actualEffects |-> effects]
     runtime == [id |-> 60+owner,pc |-> 1,specification |-> [repeat |-> [node |-> 0],modal |-> EmptyNested],
                 program |-> [nodes |-> [i \in {1} |-> [options |-> [o \in {"Pay","Decline"} |-> IF o="Pay" THEN 2 ELSE 3]]]]]
     control == [tag |-> "ResolvedInstructionControl",instance |-> runtime.id,node |-> 1,instruction |-> ref,
                 contextId |-> context.id,actualEffects |-> effects,completion |-> ret,mode |-> "Selected",
                 operation |-> 1,chooser |-> payer,option |-> choice]
 IN OccurrenceControlBound912(runtime,context,ret,control)
NewNestedCheckpoint(owner,choice,amount,kind) ==
 [id |-> 80+owner,source |-> ObjectAbilitySource9(owner),run |-> n.run.id,choice |-> choice,
  causes |-> IF choice="Pay" THEN {"InstructionEnd","CostPaid"} ELSE {"InstructionEnd"},
  payment |-> IF choice="Pay" THEN [payer |-> RunnerSeat,kind |-> kind,amount |-> amount,
                                    source |-> ObjectAbilitySource9(owner),run |-> n.run.id] ELSE EmptyNested,
  drained |-> FALSE]
DecideCharlatan ==
 /\ n.stage="CharlatanOffer"
 /\ \E choice \in PositiveMenu:
    LET amount == n.objects[ApproachIce].strength
    IN /\ NestedInstructionReceipt(Charlatan,RunnerSeat,"Credits",amount,choice)
       /\ n'=[n EXCEPT !.stage="CharlatanCheckpoint",!.charChoice=choice,!.charOffer=PositiveMenu,
                        !.credits=IF choice="Pay" THEN @-amount ELSE @,
                        !.checkpoint=NewNestedCheckpoint(Charlatan,choice,amount,"Credits")]
FinishCharlatanChoice ==
 /\ n.stage="CharlatanCheckpoint" /\ ~n.checkpoint.drained
 /\ LET drained == [n.checkpoint EXCEPT !.drained=TRUE]
        r == Step(n.run,"6.9.2b")
        w == NewPaidWindow(r,n.approach,30)
        marker == [source |-> ObjectAbilitySource9(Charlatan),run |-> r.id,approach |-> r.phaseId,ice |-> ApproachIce]
    IN /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,w.kind,w.site,EmptyNested,Opening(w),{})
       /\ n'=[n EXCEPT !.stage="ApproachPaid",!.run=r,!.window= <<w>>,!.cps=Append(@,drained),
                        !.checkpoint=drained,!.marker=IF n.charChoice="Pay" THEN marker ELSE EmptyNested]
MICSource == ObjectAbilitySource9(MIC)
MICOption == PriorityOption9(41,"RegularPaid",CorpSeat,41,0,MICSource,0,{})
MICAllowed ==
 IF n.stage#"ApproachPaid" \/ Len(n.window)=0 \/ MIC \notin DOMAIN n.objects THEN FALSE
 ELSE LET w == WindowTop9(n.window) IN
      /\ w.open /\ w.stage="Ready" /\ w.priority=CorpSeat
      /\ DuringRun6(n.run) /\ n.objects[MIC].installed /\ n.objects[MIC].rezzed
      /\ n.objects[MIC].sourceSHA=MICSHA /\ n.objects[MIC].server=n.run.attacked
ApproachReception ==
 /\ n.stage="ApproachPaid"
 /\ LET w == WindowTop9(n.window)
        ready == <<[w EXCEPT !.stage="Ready",!.checkpoint=10*w.id+w.reception]>>
    IN /\ Receive(w,ready)
       /\ n'=[n EXCEPT !.window=ready]
ApproachPass ==
 /\ n.stage="ApproachPaid"
 /\ LET w == WindowTop9(n.window)
        next == <<PassPriorityFrame9(w)>>
    IN /\ PassPriority9(n.window,next,w.priority,EmptyNested)
       /\ n'=[n EXCEPT !.window=next]
MICDefinition ==
 [syntax |-> [id |-> 41,controller |-> CorpSeat,source |-> MICSource,
  units |-> <<TextUnit93(1,"Condition","Cost",TRUE,0),TextUnit93(2,"Instruction","None",FALSE,0)>>],triggerCost |-> <<[kind |-> "TrashSelf"]>>,
  instructions |-> <<42>>,refersHosted |-> FALSE]
UseMIC ==
 /\ MICAllowed
 /\ LET w == WindowTop9(n.window)
        legality == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,option |-> MICOption,
                     legal |-> TRUE,active |-> TRUE,transactionId |-> 44,costsPayable |-> TRUE]
        busy == <<StartPriorityOptionFrame9(w,MICOption,44)>>
        p == OpenPaidProcedure95(45,MICDefinition,MICOption,w,44,"Play")
        row == [n.objects[MIC] EXCEPT !.zone="CorpDiscard",!.loc="CorpDiscard",!.face="Up",
                      !.installed=FALSE,!.rezzed=FALSE,!.server="None"]
        after == [i \in (DOMAIN n.objects \ {MIC}) \cup {MICHeap} |-> IF i=MICHeap THEN row ELSE n.objects[i]]
        payment == [tag |-> "PaidTriggerPayment",abilityInstance |-> p.id,transactionId |-> p.transaction,
                    ability |-> 41,source |-> MICSource,triggerCost |-> p.definition.triggerCost,
                    beforeObjects |-> n.objects,afterObjects |-> after,announced |-> TRUE,allPaid |-> TRUE,
                    additionalCostsPaid |-> TRUE,restrictionsBefore |-> TRUE,restrictionsAfter |-> TRUE,
                    simultaneousProcedureComplete |-> TRUE,sourceAfter |-> MICHeap,sourceUninstalled |-> TRUE,
                    sourceForfeited |-> FALSE,paidOperations |-> {[kind |-> "Trash",object |-> MIC]},publicEvents |-> {}]
        paid == [p EXCEPT !.ability.detached=TRUE,!.phase="CostCheckpoint",!.costPaid=TRUE]
        use == [tag |-> "AbilityUsed",useId |-> 46,abilityInstance |-> p.id,source |-> MICSource,player |-> CorpSeat]
        uses == [i \in {46} |-> use]
        turnUses == [i \in {46} |-> [turnId |-> p.turnId,ability |-> 41,source |-> MICSource,useId |-> 46]]
        vacated == [n.layout EXCEPT !.slots["RemoteInner"].ice=0]
    IN /\ BeginPriorityOption9(n.window,busy,MICOption,n.objects,legality,EmptyNested)
       /\ CardBatchTransfer8(n.objects,after,{MIC},[i \in {MIC} |-> MICHeap],DOMAIN n.objects,
                              "CorpDiscard","Up",[i \in {MIC} |-> "CorpDiscard"])
       /\ VacatePosition6(n.layout,vacated,"RemoteInner",TRUE)
       /\ PayPaidTrigger95(busy,p,paid,n.objects,after,EmptyNested,EmptyNested,EmptyNested,DOMAIN n.objects,
                            payment,EmptyNested,uses,EmptyNested,turnUses,46,{use})
       /\ n'=[n EXCEPT !.stage="MICTriggerCheckpoint",!.objects=after,!.window=busy,!.layout=vacated,
                         !.playedMIC=TRUE,!.micProcedure=paid]
FinishMICTrigger ==
 /\ n.stage="MICTriggerCheckpoint"
 /\ LET p == n.micProcedure
        next == [p EXCEPT !.phase="Targets",!.checkpoint=47]
        imminent == [next.ability EXCEPT !.phase="Imminent",!.firstImminent=TRUE]
        resolving == [imminent EXCEPT !.phase="Resolving"]
        open == [next EXCEPT !.ability=resolving,!.phase="Resolve"]
        receipt == [tag |-> "PaidCheckpoint",id |-> 47,abilityInstance |-> p.id,transactionId |-> p.transaction,
                    source |-> MICSource,phase |-> p.phase,complete |-> TRUE,allNewerChainsComplete |-> TRUE]
        layout == [n.layout EXCEPT !.slots= [i \in DOMAIN @ \ {"RemoteInner"} |-> n.layout.slots[i]],
                                    !.orders[Remote]= <<"RemoteOuter">>]
    IN /\ PaidCheckpoint95(n.window,p,next,n.objects,EmptyNested,receipt)
       /\ PositionCleanup6(n.layout,layout,n.run.position,"10.3.1i")
       /\ BeginAbilityInstructions9(next.ability,imminent,TRUE,FALSE)
       /\ ResolveCurrentInstruction9(imminent,resolving,TRUE)
       /\ n'=[n EXCEPT !.stage="MICOffer",!.micProcedure=open,!.layout=layout,
                        !.micPayment=WindowPayment(WindowTop9(n.window))]
NegativeMenu == {"Decline"} \cup (IF n.clicks>=1 THEN {"Pay"} ELSE {})

NormalizedNestedForm(form) ==
 CASE form="Unless" -> [nested |-> TRUE, paid |-> FALSE, unpaid |-> TRUE]
   [] form="MayIfDo" -> [nested |-> TRUE, paid |-> TRUE, unpaid |-> FALSE]
   [] form="MayIfNotOtherwise" -> [nested |-> TRUE, paid |-> TRUE, unpaid |-> TRUE]
   [] OTHER -> [nested |-> FALSE, paid |-> FALSE, unpaid |-> FALSE]
SourceForms ==
 [sha \in {MICSHA,CharlatanSHA,FrameJobSHA,StandoffSHA} |->
    CASE sha=MICSHA -> "Unless" [] sha=CharlatanSHA -> "MayIfDo"
      [] sha=FrameJobSHA -> "BareIfDo" [] OTHER -> "MayIfNotOtherwise"]
SyntaxBoundaries ==
 /\ ~NormalizedNestedForm(SourceForms[FrameJobSHA]).nested
 /\ NormalizedNestedForm(SourceForms[StandoffSHA]).paid
 /\ NormalizedNestedForm(SourceForms[StandoffSHA]).unpaid
 /\ NormalizedNestedForm(SourceForms[CharlatanSHA]).paid
 /\ NormalizedNestedForm(SourceForms[MICSHA]).unpaid

MICEndRequired(choice) ==
 (IF choice="Pay" THEN NormalizedNestedForm(SourceForms[MICSHA]).paid ELSE NormalizedNestedForm(SourceForms[MICSHA]).unpaid)#ReverseUnless
DecideMIC ==
 /\ n.stage="MICOffer"
 /\ \E choice \in NegativeMenu:
    LET p == n.micProcedure
        end == MICEndRequired(choice)
        instructions == IF end THEN <<42,43>> ELSE <<42>>
        before == [p.ability EXCEPT !.instructions=instructions]
        a == IF end THEN [before EXCEPT !.phase="Between"]
             ELSE [before EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
        after == [p EXCEPT !.ability=a,!.phase="InstructionCheckpoint",!.checkpoint=0]
    IN /\ NestedInstructionReceipt(MIC,RunnerSeat,"SpendClicks",1,choice)
       /\ FinishAbilityInstruction9(before,a,[abilityInstance |-> p.id,instruction |-> 42,complete |-> TRUE])
       /\ n'=[n EXCEPT !.stage="MICCheckpoint",!.micChoice=choice,!.micOffer=NegativeMenu,
                        !.clicks=IF choice="Pay" THEN @-1 ELSE @,!.checkpoint=NewNestedCheckpoint(MIC,choice,1,"SpendClicks"),
                        !.micProcedure=after]
MICDrain(p,next,cp) ==
 LET receipt == [tag |-> "PaidCheckpoint",id |-> cp,abilityInstance |-> p.id,transactionId |-> p.transaction,
                     source |-> MICSource,phase |-> p.phase,complete |-> TRUE,allNewerChainsComplete |-> TRUE]
 IN PaidCheckpoint95(n.window,p,next,n.objects,EmptyNested,receipt)
FinishMICChoice ==
 /\ n.stage="MICCheckpoint" /\ ~n.checkpoint.drained
 /\ LET p == n.micProcedure
        end == MICEndRequired(n.micChoice)
        drained == [n.checkpoint EXCEPT !.drained=TRUE]
        next == [p EXCEPT !.phase=IF end THEN "Targets" ELSE "Complete",!.checkpoint=drained.id]
        imminent == [next.ability EXCEPT !.cursor=2,!.phase="Imminent"]
        resolving == [imminent EXCEPT !.phase="Resolving"]
        open == IF end THEN [next EXCEPT !.ability=resolving,!.phase="Resolve"] ELSE next
    IN /\ MICDrain(p,next,drained.id)
       /\ IF end THEN
             /\ ContinueAbilityInstructions9(next.ability,imminent,TRUE)
             /\ ResolveCurrentInstruction9(imminent,resolving,TRUE)
          ELSE TRUE
       /\ n'=[n EXCEPT !.stage="MICConsequence",!.checkpoint=drained,!.cps=Append(@,drained),
                        !.directive=IF end THEN "End" ELSE "Continue",!.micProcedure=open]

EndMIC ==
 /\ n.stage="MICConsequence" /\ n.directive="End"
 /\ LET before == Control(n.run,0,TRUE)
        after == EndRunOutcome6(before,29)
        w == WindowTop9(n.window)
        cleanup == [tag |-> "RunEndWindowCleanup",id |-> 48,runId |-> n.run.id,encounterId |-> 0,
                     endInstructionId |-> 43,windowIds |-> {w.id},windows |-> [i \in {w.id} |-> w]]
        closed == <<RunEndCleanupFrame9(w)>>
        p == n.micProcedure
        a == [p.ability EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
        done == [p EXCEPT !.phase="InstructionCheckpoint",!.ability=a,!.checkpoint=0]
    IN /\ EndTheRun6(before,after,29,TRUE,EndRunEffectEvents6(before))
       /\ ApplyRunEndWindowPolicy9(n.window,closed,48,cleanup)
       /\ FinishAbilityInstruction9(p.ability,a,[abilityInstance |-> p.id,instruction |-> 43,complete |-> TRUE])
       /\ n'=[n EXCEPT !.stage="MICFinalCheckpoint",!.run=after.run,!.endControl=after,!.window=closed,!.micProcedure=done,
                         !.endReason="MIC",!.endEvents=EndRunEffectEvents6(before)]
FinishMICEndCheckpoint ==
 /\ n.stage="MICFinalCheckpoint"
 /\ LET p == n.micProcedure
        next == [p EXCEPT !.phase="Complete",!.checkpoint=49]
    IN /\ MICDrain(p,next,49)
       /\ n'=[n EXCEPT !.stage="MICReturn",!.micProcedure=next]
MICReturn ==
 /\ n.stage="MICReturn" \/ (n.stage="MICConsequence" /\ n.directive="Continue")
 /\ LET w == WindowTop9(n.window)
        p == n.micProcedure
        returned == [p EXCEPT !.phase="Returned",!.ability.returned=TRUE]
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
                     transactionId |-> w.busyTransaction,triggerPayment |-> n.micPayment,
                     allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE,
                     finalCheckpointId |-> p.checkpoint]
        stack == <<CompletePriorityOptionFrame9(w)>>
    IN /\ FinishPaidProcedure95(n.window,stack,p,returned,receipt)
       /\ n'=[n EXCEPT !.stage=IF n.run.ending THEN "ReturnRun" ELSE "ApproachPaid",
                        !.window=stack,!.micUsed=TRUE,!.micProcedure=returned]

BeginIceEncounter ==
 /\ n.stage="ApproachPaid" /\ ~WindowTop9(n.window).open
 /\ LET bef == Step(n.run,"6.9.2c")
        after == Phase(bef,"Encounter","6.9.3a",23)
        ice == ApproachIce
        f == OpenEncounter6(after.phaseId,ice,after.id,FALSE,RunCaller,<<61>>)
        begun == [f EXCEPT !.stage="BeginReactions"]
        event == {[tag |-> "EncounterIce",encounterId |-> f.id,ice |-> ice,runId |-> f.runId]}
    IN /\ CompleteApproachRunView6(bef,after,n.approach,n.layout,{ice},23,TRUE)
       /\ BeginEncounter6(f,begun,n.objects[ice].rezzed,event)
       /\ n'=[n EXCEPT !.stage="Encounter",!.run=after,!.encounter=begun]
BypassAllowed ==
 /\ n.marker#EmptyNested /\ n.marker.run=n.run.id /\ n.marker.approach=n.approach.id
 /\ n.marker.ice=n.encounter.ice
 /\ EncounterAfterApproach6([runId |-> n.run.id,standard |-> TRUE,from |-> "Approach",to |-> "Encounter",
                                     fromIce |-> n.marker.ice,toIce |-> n.encounter.ice])
ApplyBypass ==
 /\ n.stage="Encounter" /\ BypassAllowed
 /\ LET e == [n.encounter EXCEPT !.stage="Complete",!.bypassed=TRUE,!.aborted=TRUE]
        before == Control(n.run,e.id,FALSE)
        target == [phase |-> "Movement",phaseId |-> 24,step |-> "6.9.4a",position |-> n.run.position,attacked |-> n.run.attacked]
        requested == [before EXCEPT !.redirect=target,!.phaseStepsSkipped=TRUE,!.run.usedPhaseIds=@ \cup {24},
                         !.phaseEndedIds=@ \cup {n.run.phaseId},!.redirectStage="Checkpoint",!.redirectCheckpointDue=TRUE]
        ready == [requested EXCEPT !.redirectStage="Ready",!.redirectCheckpointDue=FALSE]
        after == [ready EXCEPT !.run.phase="Movement",!.run.step="6.9.4a",!.run.phaseId=24,
                     !.redirect=NoRunRedirect6,!.redirectStage="None",!.phaseStepsSkipped=FALSE]
        event == {[tag |-> "Bypass",encounterId |-> e.id,ice |-> e.ice,runId |-> e.runId]}
    IN /\ BypassEncounter6(n.encounter,e,BypassAllowed,event)
       /\ BypassRunRedirect6(before,requested,e,24,{RunPhaseEndEvent6(n.run)})
       /\ FinishRedirectCheckpoint6(requested,ready,TRUE)
       /\ CommitRunRedirect6(ready,after)
       /\ n'=[n EXCEPT !.stage="Movement",!.run=after.run,!.encounter=e,!.bypassed=TRUE]
IceEndsRun ==
 /\ n.stage="Encounter" /\ ~BypassAllowed
 /\ LET e == n.encounter
        paid == [e EXCEPT !.stage="Paid",!.paidReached=TRUE]
        subs == [paid EXCEPT !.stage="Subroutines"]
        resolved == [subs EXCEPT !.resolved={61}]
        subRun == Step(n.run,"6.9.3c")
        before == Control(subRun,e.id,FALSE)
        after == EndRunOutcome6(before,29)
    IN /\ n.objects[e.ice].sourceSHA=IceWallSHA
       /\ BeginEncounterPaid6(e,paid,TRUE,{})
       /\ QuietPaid(Step(n.run,"6.9.3b"),n.approach,26)
       /\ CloseEncounterPaid6(paid,subs,TRUE) /\ ResolveEncounterSub6(subs,resolved,61,TRUE)
       /\ EndTheRun6(before,after,29,TRUE,EndRunEffectEvents6(before))
       /\ n'=[n EXCEPT !.stage="ReturnRun",!.run=after.run,!.encounter=resolved,
                    !.endReason="IceWall",!.endControl=after,!.endEvents=EndRunEffectEvents6(before)]
JackAfterBypass ==
 /\ n.stage="Movement"
 /\ LET r == n.run
        f == OpenMovement6(r,"Encounter",n.encounter.ice,n.encounter.id,FALSE)
        begun == [f EXCEPT !.begun=TRUE,!.passedIce=n.encounter.ice,
                     !.passedAll=NextInwardPosition6(n.layout,r.attacked,r.position)="None"]
        choice == Step(r,"6.9.4c")
        before == Control(choice,0,FALSE)
        after == [EndRunOutcome6(before,29) EXCEPT !.run.jackedOut=TRUE]
    IN /\ BeginMovement6(r,f,begun,n.layout,MovementPassEvents6(r,n.layout))
       /\ QuietPaid(Step(r,"6.9.4b"),n.approach,27)
       /\ MovementJackOut6(before,after,begun,n.layout,n.layout,29,TRUE,TRUE,TRUE,EndRunEffectEvents6(before))
       /\ n'=[n EXCEPT !.stage="ReturnRun",!.run=after.run,!.endReason="JackOut",
                    !.endControl=after,!.endEvents=EndRunEffectEvents6(before)]
FinishCharlatan ==
 /\ n.stage="ReturnRun"
 /\ LET e == OpenRunEnd6(n.endControl,<<>>)
        windows == [e EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        returnedFund == [fund EXCEPT !.fundReturned=TRUE]
        result == [returnedFund EXCEPT !.run.step="6.9.6c"]
        declared == [result EXCEPT !.resultDeclared=TRUE,!.run.unsuccessful=TRUE]
        finish == [declared EXCEPT !.run.step="6.9.6d"]
        done == [finish EXCEPT !.run.complete=TRUE,!.phaseEndedIds=@ \cup {finish.run.phaseId}]
        returned == [done EXCEPT !.returned=TRUE]
        a == [n.action EXCEPT !.status="Effects",!.nested="None"]
        complete == [a EXCEPT !.status="Complete"]
        unsuccessful == {[tag |-> "UnsuccessfulRun",runId |-> result.run.id,server |-> result.run.attacked]}
        events == {[tag |-> "RunEnds",runId |-> finish.run.id],RunPhaseEndEvent6(finish.run)}
        w == WindowTop9(n.actionWindow)
        closed == <<CompletePriorityOptionFrame9(w)>>
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,
                    transactionId |-> w.busyTransaction,triggerPayment |-> n.triggerPayment,
                    allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> returned.returned,reactionsDrained |-> TRUE]
    IN /\ FinishRunEndWindows6(e,windows)
       /\ ReturnBadPublicityFund6(fund,returnedFund,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,declared,Servers,unsuccessful)
       /\ CompleteRun6(finish,done,TRUE,events,{finish.run.id})
       /\ ReturnRunToCaller6(done,returned,TRUE,RunCaller)
       /\ ActionNestedReturn5(n.action,a,ActionRunId,returned.returned)
       /\ ActionComplete5(a,complete,TRUE)
       /\ CompletePriorityOption9(n.actionWindow,closed,receipt)
       /\ n'=[n EXCEPT !.stage="Done",!.run=returned.run,!.action=complete,!.returned=TRUE,!.actionWindow=closed]
NestedNext ==
 \/ StartCharlatan \/ LaunchRun \/ BeginApproach \/ DecideCharlatan \/ FinishCharlatanChoice
 \/ ApproachReception \/ ApproachPass \/ UseMIC \/ FinishMICTrigger \/ DecideMIC \/ FinishMICChoice
 \/ EndMIC \/ FinishMICEndCheckpoint \/ MICReturn \/ BeginIceEncounter \/ ApplyBypass \/ IceEndsRun \/ JackAfterBypass \/ FinishCharlatan
 \/ (n.stage="Done" /\ UNCHANGED n)

NestedIntegrity ==
 /\ n.clicks=n.startingClicks-(IF n.stage="Action" THEN 0 ELSE 2)-(IF n.micChoice="Pay" THEN 1 ELSE 0)
 /\ n.credits=n.startingCredits-(IF n.charChoice="Pay" THEN 1 ELSE 0)
 /\ (n.charChoice# "None" => n.charOffer=(IF n.startingCredits=0 THEN {"Decline"} ELSE {"Decline","Pay"}))
 /\ (n.micChoice# "None" => n.micOffer=(IF n.startingClicks=2 THEN {"Decline"} ELSE {"Decline","Pay"}))
 /\ (n.stage \in {"MICTriggerCheckpoint","MICOffer","MICCheckpoint","MICConsequence"} =>
        /\ ActionablePriority9(n.window)={} /\ WindowTop9(n.window).busy=MICOption
        /\ MIC \notin DOMAIN n.objects /\ n.objects[MICHeap].zone="CorpDiscard")
 /\ (n.playedMIC => n.run.attacked=Remote)
 /\ (n.stage="CharlatanCheckpoint" => n.marker=EmptyNested)
 /\ (n.stage="MICCheckpoint" => n.directive="None" /\ ~n.run.ending)
 /\ (n.directive# "None" => n.directive=(IF n.micChoice="Pay" THEN "Continue" ELSE "End"))
 /\ (n.endReason="MIC" => n.micChoice="Decline" /\ (n.micUsed \/ n.stage \in {"MICFinalCheckpoint","MICReturn"}))
 /\ (n.micUsed => n.micProcedure.ability.returned)
 /\ (n.stage="ApproachPaid" /\ WindowTop9(n.window).stage="Ready" /\ WindowTop9(n.window).priority=CorpSeat =>
        MICAllowed=(n.run.attacked=Remote /\ MIC \in DOMAIN n.objects))
 /\ \A i \in 1..Len(n.cps) :
       /\ n.cps[i].drained /\ n.cps[i].run=n.run.id
       /\ ("CostPaid" \in n.cps[i].causes)=(n.cps[i].choice="Pay")
       /\ (n.cps[i].choice="Pay" => n.cps[i].payment.payer=RunnerSeat /\ n.cps[i].payment.amount=1)

 /\ (n.bypassed => n.charChoice="Pay")
 /\ (n.stage="Done" => n.returned /\ n.run.complete /\ n.action.status="Complete" /\
                       n.endReason \in {"MIC","IceWall","JackOut"})
====
