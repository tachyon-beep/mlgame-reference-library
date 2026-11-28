--------------------------- MODULE CompileMayflyMC -----------------------------
EXTENDS Section10, TLC

CONSTANT FollowPhysicalAfterExternalMove
VARIABLE s
MayflyBefore == 11
MayflyInstalled == 111
MayflyAfter == 211
Corroder == 12
SureGamble == 13
Compile == 14
IceWall == 15
Run == 41
Encounter == 42
Subroutine == 43
Movement == 44
RunEnds == 45
Reaction == 46
Runner == "Runner"
Corp == "Corp"
CompileInstall == 61
MayflyBreak == 62
CompileDelayed == 63
MayflyDelayed == 64
Empty == [id \in {} |-> id]
Ids == {CompileDelayed,MayflyDelayed}
Caller == <<"CompilePlay",Compile,Run>>
Turn == [OpenTurn5(Runner,2,[p \in SetupPlayers |-> 1]) EXCEPT !.formalBegun=TRUE]
Facts(card) ==
    CASE card="mayfly" -> [kind |-> "Program", installCost |-> 1, strength |-> 1, memory |-> 2,
                            subtypes |-> {"Icebreaker","AI"}]
      [] card="corroder" -> [kind |-> "Program", installCost |-> 2, strength |-> 2, memory |-> 1,
                              subtypes |-> {"Icebreaker","Fracter"}]
      [] card="sure_gamble" -> [kind |-> "Event", installCost |-> 0, playCost |-> 5,subtypes |-> {"Transaction"}]
      [] card="compile" -> [kind |-> "Event", installCost |-> 0, playCost |-> 2,subtypes |-> {"Run"}]
      [] OTHER -> [kind |-> "Ice", installCost |-> 0, strength |-> 1,subtypes |-> {"Barrier"}]
Row(card,side,zone,face,installed,area,server,position) ==
    [form |-> "Card", kind |-> Facts(card).kind, card |-> card, side |-> side, zone |-> zone,
     loc |-> IF zone="RunnerDeck" THEN "Stack" ELSE area,
     area |-> area, server |-> server, serverKind |-> IF server="HQ" THEN "Central" ELSE "None",
     position |-> position, host |-> 0, face |-> face, installed |-> installed,
     rezzed |-> side=Corp /\ face="Up", marks |-> {}, subtypes |-> Facts(card).subtypes,
     installX |-> FALSE, installCost |-> Facts(card).installCost]
InitialObjects ==
    (MayflyBefore :> Row("mayfly",Runner,"RunnerDeck","Down",FALSE,"None","None","None"))
    @@ (Corroder :> Row("corroder",Runner,"RunnerDeck","Down",FALSE,"None","None","None"))
    @@ (SureGamble :> Row("sure_gamble",Runner,"RunnerDeck","Down",FALSE,"None","None","None"))
    @@ (Compile :> Row("compile",Runner,"Play","Up",FALSE,"Played","None","None"))
    @@ (IceWall :> Row("ice_wall",Corp,"Play","Up",TRUE,"Protecting","HQ","Outer"))
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
Layout ==
    [orders |-> [server \in CentralServers4 |-> IF server="HQ" THEN <<"Outer">> ELSE <<>>],
     slots |-> "Outer" :> [ice |-> IceWall,server |-> "HQ",reservation |-> 0,retained |-> FALSE],
     used |-> {"Outer"}]
InitialRun ==
    [OpenRun6(Run,Encounter,Caller) EXCEPT !.phase="Encounter", !.step="6.9.3a",
       !.attacked="HQ", !.position="Outer", !.formalBegun=TRUE]
InitialEncounter == OpenEncounter6(Encounter,IceWall,Run,FALSE,<<"Run",Run>>,<<Subroutine>>)
FixtureInit ==
    s=[stage |-> "Encounter", objects |-> InitialObjects,
       deck |-> <<MayflyBefore,Corroder,SureGamble>>, heap |-> <<>>, usedObjects |-> DOMAIN InitialObjects,
       credits |-> 5-Facts("compile").playCost, clicks |-> 3,
       run |-> InitialRun, encounter |-> InitialEncounter, movement |-> <<>>, runEnd |-> <<>>,
       link |-> <<>>, paid |-> <<>>, mayflyEffect |-> <<>>, history |-> <<>>,
       window |-> <<>>, active |-> 0, ability |-> <<>>, plan |-> <<>>, events |-> {}]

BeginEncounter ==
    LET a == s.encounter
        after == [a EXCEPT !.stage="BeginReactions"]
        event == [tag |-> "EncounterIce",encounterId |-> a.id,ice |-> a.ice,runId |-> a.runId]
    IN /\ BeginEncounter6(a,after,InstalledIce8(s.objects[a.ice]) /\ s.objects[a.ice].rezzed,{event})
       /\ s'=[s EXCEPT !.encounter=after, !.events=@ \cup {event}, !.stage="Search"]

SearchMenu ==
    {id \in DOMAIN s.objects :
       LET o == s.objects[id] IN o.kind="Program" /\ o.zone \in {"RunnerDeck","RunnerDiscard"} /\ Facts(o.card).memory<=4}
SetOn(m,id,value) == [i \in DOMAIN m \cup {id} |-> IF i=id THEN value ELSE m[i]]
Without(m,ids) == [i \in DOMAIN m \ ids |-> m[i]]
InstallMayfly ==
    LET id == MayflyBefore
        f == OpenInstall8(CompileInstall,id,Runner,"Up",<<"CompileInstall",Run>>,"None")
        g == [f EXCEPT !.object=MayflyInstalled, !.stage="8.5.16b"]
        stagedRow == InstallStagingRow8(s.objects[id],"Up",TRUE)
        staged == SetOn(Without(s.objects,{id}),MayflyInstalled,stagedRow)
        dest == [NoInstallDestination8 EXCEPT !.loc="RunnerRig", !.area="RunnerRig"]
        declared == [g EXCEPT !.destination=dest, !.stage="8.5.16c"]
        cost == [declared EXCEPT !.stage="8.5.16d"]
        tx == [id |-> 70,procedureId |-> f.id,object |-> g.object,allPaid |-> TRUE,
               basePart |-> InstallInherentPart8(stagedRow,"Up",staged,dest,0),
               installCostIgnored |-> TRUE,paidSomething |-> FALSE,checkpointRequired |-> FALSE]
        barrier == [cost EXCEPT !.stage="CostBarrier",!.transaction=tx.id]
        ready == [barrier EXCEPT !.stage="8.5.16e"]
        placed == [ready EXCEPT !.stage="8.5.16f"]
        complete == [placed EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
        installed == [staged EXCEPT ![MayflyInstalled]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
        checked == [complete EXCEPT !.verificationDone=TRUE]
        returned == [checked EXCEPT !.returned=TRUE]
        demand == MayflyInstalled :> Facts("mayfly").memory
        memory == [programIds |-> {MayflyInstalled},demand |-> demand,limit |-> 4,
                   allocationFits |-> MemoryFits(0 :> 4,demand,0 :> {MayflyInstalled})]
        link == [source |-> Compile,runId |-> Run,instruction |-> CompileInstall,original |-> id,
                 installed |-> MayflyInstalled,card |-> s.objects[id].card]
    IN /\ id \in SearchMenu /\ id \in SetupRange(s.deck)
       /\ [tag |-> "EncounterIce",encounterId |-> Encounter,ice |-> IceWall,runId |-> Run] \in s.events
       /\ BeginInstall8(f,g,s.objects,staged,MayflyInstalled,s.usedObjects,TRUE,FALSE,TRUE)
       /\ DeclareInstallDestination8(g,declared,staged,dest,FALSE,Servers,DOMAIN Servers,FALSE,TRUE,{},{})
       /\ FinishInstallLikeTrash8(declared,cost,staged,{},{},[i \in DOMAIN staged |-> {staged[i].kind}],
                          [i \in DOMAIN staged |-> staged[i].side],LAMBDA ids : memory,TRUE)
       /\ PayInstallStep8(cost,barrier,staged,tx,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,ready,tx.id,0,TRUE)
       /\ InstallAtDestination8(ready,placed,staged,installed,Servers,Servers,DOMAIN Servers,{},TRUE)
       /\ FinishInstall8(placed,complete,installed,{InstallBeginEvent8(placed)})
       /\ VerifyInstalledCard8(complete,checked,FALSE,TRUE,[performed |-> FALSE,object |-> MayflyInstalled,afterInstallation |-> TRUE])
       /\ ReturnInstallToCaller8(checked,returned,TRUE,f.caller)
       /\ s'=[s EXCEPT !.objects=installed, !.deck=SelectSeq(@,LAMBDA member : member#id),
                         !.usedObjects=@ \cup {MayflyInstalled}, !.link=link, !.stage="BeginPaid"]

BeginPaid ==
    LET after == [s.encounter EXCEPT !.stage="Paid",!.paidReached=TRUE]
    IN /\ BeginEncounterPaid6(s.encounter,after,TRUE,{})
       /\ s'=[s EXCEPT !.encounter=after, !.run.step="6.9.3b", !.stage="PayBreak"]
BreakWindow == [open |-> TRUE,kind |-> "Paid", step |-> s.run.step, phaseId |-> s.run.phaseId,priority |-> Runner]
EligibleBreaks ==
    IF s.encounter.stage#"Paid" \/ s.run.step#"6.9.3b" THEN {}
    ELSE LET program == s.objects[MayflyInstalled]
             ice == s.objects[IceWall]
         IN IF program.installed /\ program.zone="Play" /\ ice.rezzed
                /\ Facts(program.card).strength>=Facts(ice.card).strength
            THEN SubIds6(s.encounter.order) \ s.encounter.broken ELSE {}
PayBreak ==
    LET paid == [abilityInstance |-> MayflyBreak, allPaid |-> TRUE]
        f == OpenAbilityResolution9(MayflyBreak,"Paid",ObjectAbilitySource9(MayflyInstalled),
                                    "Play",<<72>>,<<"Encounter",Encounter>>)
        detached == [f EXCEPT !.detached=TRUE]
    IN /\ s.credits>=1 /\ EligibleBreaks#{}
       /\ DetachPaidAbility9(f,detached,paid)
       /\ s'=[s EXCEPT !.credits=@-1, !.paid=paid, !.ability=detached, !.stage="ResolveBreak"]
ResolveBreak ==
    LET f == s.ability
        ready == [f EXCEPT !.firstImminent=TRUE,!.phase="Imminent"]
        resolving == [ready EXCEPT !.phase="Resolving"]
        complete == [resolving EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
        returned == [complete EXCEPT !.returned=TRUE]
        e == s.encounter
        after == WithFullyBreak6([e EXCEPT !.broken={Subroutine},!.brokenBy[Subroutine]=MayflyInstalled])
        events == NewFullyBreakEvents6(e,after)
    IN /\ EligibleBreaks={Subroutine}
       /\ BeginAbilityInstructions9(f,ready,TRUE,TRUE)
       /\ ResolveCurrentInstruction9(ready,resolving,TRUE)
       /\ PaidBreakEncounterSubs6(e,after,BreakWindow,{Subroutine},MayflyInstalled,TRUE,s.paid.allPaid,events)
       /\ FinishAbilityInstruction9(resolving,complete,[abilityInstance |-> f.id,instruction |-> 72,complete |-> TRUE])
       /\ ReturnAbility9(complete,returned,TRUE,f.caller)
       /\ s'=[s EXCEPT !.encounter=after, !.ability=returned, !.events=@ \cup events,
                        !.mayflyEffect=[runId |-> Run, source |-> MayflyInstalled, createdBy |-> MayflyBreak],
                        !.stage="FinishEncounter"]

FinishEncounter ==
    LET subs == [s.encounter EXCEPT !.stage="Subroutines"]
        done == [subs EXCEPT !.stage="Complete"]
        end == [s.run EXCEPT !.step="6.9.3e"]
        movement == [end EXCEPT !.phase="Movement", !.step="6.9.4a", !.phaseId=Movement,
                                 !.usedPhaseIds=@ \cup {Movement}]
    IN /\ CloseEncounterPaid6(s.encounter,subs,TRUE)
       /\ CompleteEncounter6(subs,done,TRUE)
       /\ CompleteOrdinaryEncounterRunView6(end,movement,done,Movement,TRUE)
       /\ s'=[s EXCEPT !.run=movement,!.encounter=done,!.stage="Pass"]
PassIce ==
    LET r == s.run
        f == OpenMovement6(r,"Encounter",IceWall,Encounter,TRUE)
        m == [f EXCEPT !.begun=TRUE,!.passedIce=IceWall,!.passedAll=TRUE]
        events == {[tag |-> tag,runId |-> r.id,phaseId |-> r.phaseId,ice |-> IceWall] :
                      tag \in {"PassIce","PassAllIce"}}
    IN /\ BeginMovement6(r,f,m,Layout,events)
       /\ s'=[s EXCEPT !.movement=m, !.run.step="6.9.4c", !.events=@ \cup events, !.stage="JackOut"]
JackOut ==
    LET r == s.run
        control == [run |-> r,phaseEndedIds |-> {Encounter},encounter |-> 0,accesses |-> Empty,
           breaches |-> Empty,abortedEncounters |-> {},abortedBreaches |-> {},abortedAccesses |-> {},
           windowCleanupDue |-> FALSE,onlyWindowCleanup |-> FALSE,phaseStepsSkipped |-> FALSE,
           redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE]
        ended == [EndRunOutcome6(control,RunEnds) EXCEPT !.run.jackedOut=TRUE]
    IN /\ MovementJackOut6(control,ended,s.movement,Layout,Layout,RunEnds,TRUE,TRUE,TRUE,EndRunEffectEvents6(control))
       /\ s'=[s EXCEPT !.run=ended.run, !.runEnd=OpenRunEnd6(ended,<<>>), !.stage="MarkRunEnd"]
MarkRunEnd ==
    LET f == s.runEnd
        windows == [f EXCEPT !.windowsDone=TRUE]
        fund == [windows EXCEPT !.run.step="6.9.6b"]
        funded == [fund EXCEPT !.fundReturned=TRUE]
        result == [funded EXCEPT !.run.step="6.9.6c"]
        declared == [result EXCEPT !.resultDeclared=TRUE,!.run.unsuccessful=TRUE]
        end == [declared EXCEPT !.run.step="6.9.6d"]
        done == [end EXCEPT !.run.complete=TRUE,!.phaseEndedIds=@ \cup {RunEnds}]
        event == [tag |-> "RunEnds",runId |-> Run]
    IN /\ FinishRunEndWindows6(f,windows)
       /\ ReturnBadPublicityFund6(fund,funded,0,0,0,0)
       /\ DeclareUnsuccessfulRun6(result,declared,Servers,{[tag |-> "UnsuccessfulRun",runId |-> Run,server |-> "HQ"]})
       /\ CompleteRun6(end,done,TRUE,{event,RunPhaseEndEvent6(end.run)},{Run})
       /\ s'=[s EXCEPT !.run=done.run,!.runEnd=done,!.events=@ \cup {event},!.stage="OpenReaction"]

SourceFor(id) == ObjectAbilitySource9(IF id=CompileDelayed THEN s.link.source ELSE s.mayflyEffect.source)
ActiveDelayed ==
    {id \in Ids :
       [tag |-> "RunEnds",runId |-> Run] \in s.events /\
       IF id=CompileDelayed THEN s.link.runId=Run ELSE s.mayflyEffect.runId=Run}
OpenReaction ==
    LET site == RunPrioritySite9(Turn,s.run,OpenApproach6(s.run),Layout,[run |-> s.run,returned |-> FALSE])
        members == [id \in ActiveDelayed |-> ConditionalInstance9(id,id,SourceFor(id),Runner,TRUE,51,Reaction,FALSE)]
        opening == [tag |-> "PriorityWindowOpening",windowId |-> Reaction,kind |-> "Reaction",site |-> site,
                     members |-> DOMAIN members,instances |-> members,group |-> 51,beginning |-> NoTimingRef9,
                     instruction |-> Empty,effectRevision |-> 0,preparation |-> <<"ConditionsMet","PendingGroup">>]
        w == NewPriorityWindow9(Reaction,"Reaction",site,members,51,NoTimingRef9,Empty,0)
    IN /\ OpenPriorityWindow9(<<>>,<<w>>,Reaction,"Reaction",site,members,opening,{})
       /\ s'=[s EXCEPT !.window= <<w>>, !.stage="Checkpoint"]
Window == WindowTop9(s.window)
ReactionMenu == IF Window.stage="Ready" THEN PendingOwned9(Window,Window.priority,FALSE) ELSE {}
Checkpoint ==
    LET w == Window
        receipt == [tag |-> "NormalPriorityCheckpoint",id |-> 80+w.reception,windowId |-> w.id,
                     reception |-> w.reception,player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE]
        ready == [w EXCEPT !.stage="Ready",!.checkpoint=receipt.id]
    IN /\ CheckpointPriority9(s.window,<<ready>>,receipt)
       /\ s'=[s EXCEPT !.window= <<ready>>,!.stage="Ready"]
Choose ==
    \E id \in ReactionMenu :
       LET w == Window
           option == PriorityOption9(id,"Conditional",Runner,id,id,SourceFor(id),0,{})
           busy == StartPriorityOptionFrame9(w,option,id)
           legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                      option |-> option,legal |-> TRUE,active |-> TRUE,transactionId |-> id,costsPayable |-> TRUE]
           f == OpenAbilityResolution9(id,"Conditional",SourceFor(id),"Play",<<100+id>>,<<"Reaction",Reaction>>)
       IN /\ BeginPriorityOption9(s.window,<<busy>>,option,s.objects,legal,Empty)
          /\ s'=[s EXCEPT !.window= <<busy>>, !.active=id, !.ability=f, !.stage="Imminent"]
PassReaction ==
    LET w == Window
        after == PassPriorityFrame9(w)
    IN /\ ReactionMenu={}
       /\ PassPriority9(s.window,<<after>>,w.priority,Empty)
       /\ s'=[s EXCEPT !.window= <<after>>, !.stage=IF after.open THEN "Checkpoint" ELSE "ReturnRun"]

BeginDelayed ==
    LET f == s.ability
        plan == OpenInstruction93(100+s.active,"Ability",f.id,f.source,f.sourceZone,1,"None",<<"MoveReferenced">>,FALSE)
        imminent == [plan EXCEPT !.phase="Imminent"]
        a == [f EXCEPT !.phase="Imminent",!.firstImminent=TRUE,!.detached=TRUE]
        receipt == [tag |-> "AbilityInstructionEntry",abilityInstance |-> f.id,instruction |-> plan.id,index |-> 1,
                     source |-> f.source,sourceZone |-> f.sourceZone,schedulerAllows |-> TRUE,
                     sourceEligible |-> s.active \in ActiveDelayed]
    IN /\ EnterFirstAbilityInstruction93(f,a,plan,imminent,receipt)
       /\ s'=[s EXCEPT !.ability=a,!.plan=imminent,!.stage="Apply"]

MayflyReference ==
    IF FollowPhysicalAfterExternalMove THEN {id \in DOMAIN s.objects : s.objects[id].card="mayfly"}
    ELSE {id \in DOMAIN s.objects : DetachedSourceTarget9(s.ability,s.objects,id)}
CompileReference ==
    {id \in DOMAIN s.objects : id=s.link.installed /\ s.objects[id].installed /\ s.objects[id].zone="Play"}
CurrentReferences == IF s.active=CompileDelayed THEN CompileReference ELSE MayflyReference

ApplyDelayed ==
    LET refs == CurrentReferences
        moved == refs#{}
        zone == IF s.active=CompileDelayed THEN "RunnerDeck" ELSE "RunnerDiscard"
        loc == IF s.active=CompileDelayed THEN "Stack" ELSE "Heap"
        face == IF s.active=CompileDelayed THEN "Down" ELSE "Up"
        old == IF moved THEN CHOOSE id \in refs : TRUE ELSE 0
        row == IF moved THEN Row(s.objects[old].card,Runner,zone,face,FALSE,loc,"None","None") ELSE <<>>
        objects == IF moved THEN SetOn(Without(s.objects,refs),MayflyAfter,row) ELSE s.objects
        f == s.ability
        resolving == [f EXCEPT !.phase="Resolving"]
        done == [resolving EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
        returned == [done EXCEPT !.returned=TRUE]
        w == Window
        payment == [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
                     allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
                    triggerPayment |-> payment,allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
        entry == [id |-> f.id, source |-> f.source.object, targets |-> s.plan.targets,
                   reference |-> IF s.active=CompileDelayed THEN s.link.installed ELSE f.source.object,
                   actualObject |-> old, successor |-> IF moved THEN MayflyAfter ELSE 0,
                   destination |-> IF moved THEN zone ELSE "None"]
    IN /\ s.plan.phase="Imminent" /\ s.plan.targets={}
       /\ ResolveCurrentInstruction9(f,resolving,TRUE)
       /\ IF moved THEN CardBatchTransfer8(s.objects,objects,{old},old :> MayflyAfter,s.usedObjects,zone,face,old :> loc)
          ELSE TRUE
       /\ FinishAbilityInstruction9(resolving,done,[abilityInstance |-> f.id,instruction |-> s.plan.id,complete |-> TRUE])
       /\ ReturnAbility9(done,returned,TRUE,f.caller)
       /\ CompletePriorityOption9(s.window,<<CompletePriorityOptionFrame9(w)>>,receipt)
       /\ s'=[s EXCEPT !.objects=objects, !.usedObjects=IF moved THEN @ \cup {MayflyAfter} ELSE @,
              !.deck=IF moved /\ zone="RunnerDeck" THEN Append(@,MayflyAfter) ELSE @,
              !.heap=IF moved /\ zone="RunnerDiscard" THEN Append(@,MayflyAfter) ELSE @,
              !.ability=returned,!.plan.phase="Complete", !.active=0,
              !.window= <<CompletePriorityOptionFrame9(w)>>, !.history=Append(@,entry), !.stage="Checkpoint"]

ReturnRun ==
    LET done == [s.runEnd EXCEPT !.returned=TRUE]
    IN /\ ~Window.open /\ Window.pending={}
       /\ ReturnRunToCaller6(s.runEnd,done,TRUE,Caller)
       /\ s'=[s EXCEPT !.runEnd=done,!.stage="Done"]

Step ==
    CASE s.stage="Encounter" -> BeginEncounter
      [] s.stage="Search" -> InstallMayfly
      [] s.stage="BeginPaid" -> BeginPaid
      [] s.stage="PayBreak" -> PayBreak
      [] s.stage="ResolveBreak" -> ResolveBreak
      [] s.stage="FinishEncounter" -> FinishEncounter
      [] s.stage="Pass" -> PassIce
      [] s.stage="JackOut" -> JackOut
      [] s.stage="MarkRunEnd" -> MarkRunEnd
      [] s.stage="OpenReaction" -> OpenReaction
      [] s.stage="Checkpoint" -> Checkpoint
      [] s.stage="Ready" -> Choose \/ PassReaction
      [] s.stage="Imminent" -> BeginDelayed
      [] s.stage="Apply" -> ApplyDelayed
      [] s.stage="ReturnRun" -> ReturnRun
      [] OTHER -> FALSE
Next == Step \/ (s.stage="Done" /\ UNCHANGED s)
FixtureSpec == FixtureInit /\ [][Next]_s /\ WF_s(Step)
Returns == <>(s.stage="Done")

Inventory ==
    /\ {s.objects[id].card : id \in DOMAIN s.objects}={"mayfly","compile","ice_wall","corroder","sure_gamble"}
    /\ Cardinality(DOMAIN s.objects)=5
    /\ SetupRange(s.deck)={i \in DOMAIN s.objects : s.objects[i].zone="RunnerDeck"}
    /\ SetupRange(s.heap)={i \in DOMAIN s.objects : s.objects[i].zone="RunnerDiscard"}
    /\ Len(s.deck)=Cardinality(SetupRange(s.deck)) /\ Len(s.heap)=Cardinality(SetupRange(s.heap))
    /\ s.objects[Corroder]=InitialObjects[Corroder] /\ s.objects[SureGamble]=InitialObjects[SureGamble]
    /\ DOMAIN s.objects \subseteq s.usedObjects

TimingAndMenus ==
    /\ IF s.stage="Search" THEN SearchMenu={MayflyBefore,Corroder} ELSE TRUE
    /\ IF s.stage="PayBreak" THEN s.credits=3 /\ EligibleBreaks={Subroutine} ELSE TRUE
    /\ IF s.stage="ResolveBreak" THEN s.credits=2 /\ s.ability.detached /\ s.encounter.broken={} ELSE TRUE
    /\ IF s.stage="Ready" THEN
          ReactionMenu=(IF Window.priority=Runner THEN Ids \ {s.history[i].id : i \in 1..Len(s.history)} ELSE {})
       ELSE TRUE
    /\ IF s.stage="Apply" THEN
          /\ s.ability.detached /\ s.plan.targets={}
          /\ CurrentReferences=IF Len(s.history)=0 THEN {MayflyInstalled} ELSE {}
       ELSE TRUE
    /\ IF s.stage="Done" THEN s.runEnd.returned /\ s.run.jackedOut /\ s.credits=2 /\ s.clicks=3 ELSE TRUE

MovementProvenance ==
    /\ IF s.link# <<>> THEN
          /\ s.link.source=Compile /\ s.link.instruction=CompileInstall
          /\ s.link.original=MayflyBefore /\ s.link.installed=MayflyInstalled /\ s.link.card="mayfly"
          /\ MayflyBefore \notin DOMAIN s.objects
       ELSE TRUE
    /\ IF s.mayflyEffect# <<>> THEN
          s.mayflyEffect=[runId |-> Run, source |-> MayflyInstalled, createdBy |-> MayflyBreak]
       ELSE TRUE
    /\ IF Len(s.history)>0 THEN
          LET first == s.history[1]
              compileFirst == first.id=CompileDelayed
          IN /\ first.reference=MayflyInstalled /\ first.actualObject=MayflyInstalled /\ first.successor=MayflyAfter
             /\ MayflyInstalled \notin DOMAIN s.objects /\ s.objects[MayflyAfter].card="mayfly"
             /\ IF compileFirst THEN
                   s.deck= <<Corroder,SureGamble,MayflyAfter>> /\ s.heap= <<>> /\ s.objects[MayflyAfter].face="Down"
                ELSE s.deck= <<Corroder,SureGamble>> /\ s.heap= <<MayflyAfter>> /\ s.objects[MayflyAfter].face="Up"
       ELSE TRUE
    /\ IF s.stage="Done" THEN
          /\ Len(s.history)=2 /\ s.history[1].id#s.history[2].id
          /\ s.history[2].reference=MayflyInstalled /\ s.history[2].actualObject=0 /\ s.history[2].successor=0
          /\ \A i \in 1..2 :
               s.history[i].source=(IF s.history[i].id=CompileDelayed THEN Compile ELSE MayflyInstalled)
       ELSE TRUE
=============================================================================
