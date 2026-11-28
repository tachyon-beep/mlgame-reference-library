-------------------------- MODULE RestrictedMemoryMC -------------------------
EXTENDS DrawFrameStore, Section10, RepairMenu

VARIABLE s
vars == <<s>>
Runner == "Runner"
Puffer == 11
Torch == 12
Hemorrhage == 13
MemStrips == 14
Identity == 15
Torch2 == 16
ProgramIds == {Puffer,Torch,Hemorrhage,Torch2}
Cards == {"puffer","torch","hemorrhage","memstrips","ken_express_tenma_disappeared_clone","torch_copy_two"}
Names == [id \in 11..16 |->
    CASE id=Puffer -> "puffer" [] id=Torch -> "torch" [] id=Hemorrhage -> "hemorrhage"
      [] id=MemStrips -> "memstrips" [] id=Torch2 -> "torch_copy_two" [] OTHER -> "ken_express_tenma_disappeared_clone"]
Printed ==
    [name \in Cards |->
         [kind |-> CASE name=Names[Identity] -> "Identity" [] name=Names[MemStrips] -> "Hardware" [] OTHER -> "Program",
          memory |-> IF name \in {Names[id] : id \in ProgramIds} THEN 1 ELSE 0,
          strength |-> CASE name=Names[Puffer] -> 2 [] name \in {Names[Torch],Names[Torch2]} -> 4 [] OTHER -> 0,
          subtypes |-> IF name=Names[Hemorrhage] THEN {"Virus"} ELSE {},
          dedicated |-> IF name=Names[MemStrips] THEN 3 ELSE 0,
          startingMUPrinted |-> FALSE, startingMU |-> IF name=Names[Identity] THEN 4 ELSE 0]]
Owners == [name \in Cards |-> Runner]
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
Powers == {101,102,103}
Virus == 104
Empty == EmptyDrawMap
CardRow(card) ==
    LET props == Printed[card]
        identity == props.kind="Identity"
    IN [card |-> card, form |-> "Card", side |-> Runner, kind |-> props.kind, properties |-> props,
        face |-> "Up",zone |-> IF identity THEN "RunnerIdentity" ELSE "Play",
        loc |-> IF identity THEN "RunnerIdentity" ELSE "Rig",
        area |-> IF identity THEN "None" ELSE "RunnerRig", server |-> "None", serverKind |-> "None",
        position |-> "None",installed |-> ~identity,rezzed |-> FALSE,virtual |-> FALSE,host |-> 0,marks |-> {}]
Token(kind,host) ==
    [DamageCoreCounterRow104 EXCEPT !.kind=kind, !.host=host, !.zone="Play", !.loc= <<"Host",host>>]
Board(duplicate,metadata) ==
    LET included == IF duplicate THEN DOMAIN Names ELSE DOMAIN Names \ {Torch2}
        cards == [id \in included |->
                  [CardRow(Names[id]) EXCEPT !.properties.startingMUPrinted=(id=Identity /\ metadata)]]
        tokenIds == (IF duplicate THEN {101} ELSE {101,102}) \cup {Virus}
        tokens == [id \in tokenIds |-> IF id=Virus THEN Token("Virus",Hemorrhage) ELSE Token("Power",Puffer)]
    IN ReplacementOverlay99(cards,tokens)
Init ==
    \E clicks \in 1..2 : \E duplicate, metadata \in BOOLEAN :
        LET o == Board(duplicate,metadata)
        IN s=[stage |-> "Action", objects |-> o,used |-> DOMAIN o,
              duplicate |-> duplicate, metadata |-> metadata,
              cards |-> {o[id].card : id \in {i \in DOMAIN o : o[i].form="Card"}},
              originalPower |-> IF duplicate THEN 1 ELSE 2,
              clickStart |-> clicks,clicks |-> clicks,
              turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
              action |-> <<>>,choice |-> "None",removedCounter |-> 0, costCheckpoint |-> <<>>,
              chooseCheckpoint |-> <<>>, effectCheckpoint |-> <<>>, selected |-> {}, newCards |-> Empty, cleaned |-> {},
              departures |-> Empty, cursor |-> "5.7.1f", seenMenu |-> {},
              actionEvents |-> <<>>, readiness |-> "None"]

PowerIds(o) ==
    {id \in DOMAIN o : o[id].form="Counter" /\ o[id].kind="Power" /\ o[id].host=Puffer}
Programs(o) == InstalledProgramIds(o,[id \in DOMAIN o |-> {o[id].kind}])
Limits(o) ==
    LET id == o[Identity].properties
        source == o[MemStrips]
        active == source.form="Card" /\ source.installed /\ source.face="Up" /\ source.zone="Play"
    IN [pool \in {"Ordinary","VirusOnly"} |->
           IF pool="Ordinary" THEN StartingMemory(id.startingMUPrinted,id.startingMU)
           ELSE IF active THEN source.properties.dedicated ELSE 0]
Demand(o,sign) ==
    [id \in Programs(o) |-> o[id].properties.memory + (IF id=Puffer THEN sign*Cardinality(PowerIds(o)) ELSE 0)]
Permits(o) ==
    [source \in DOMAIN Limits(o) |->
         IF source="Ordinary" THEN Programs(o)
         ELSE {id \in Programs(o) : "Virus" \in o[id].properties.subtypes}]
MemoryAtSource(demand,ids) == SumMap([id \in ids |-> demand[id]])
OrdinaryPressure(o) == MemoryAtSource(Demand(o,1),Programs(o) \ Permits(o)["VirusOnly"])
ConstructedAssignment(demand,dedicated) ==
    [unit \in ProgramMemoryUnits(demand) |->
       LET id == unit[1]
           group == IF id \in dedicated THEN dedicated ELSE DOMAIN demand \ dedicated
           prior == {other \in group : other<id}
       IN <<IF id \in dedicated THEN "VirusOnly" ELSE "Ordinary",MemoryAtSource(demand,prior)+unit[2]>>]
MemoryLegal(o) ==
    LET caps == Limits(o)
        demand == Demand(o,1)
        eligible == Permits(o)
        dedicated == eligible["VirusOnly"]
        (*  All eligible demand fits the dedicated source in this fixture. Non-virus
           demand greater than the ordinary capacity has no assignment. *)
        assignable == IF OrdinaryPressure(o)>caps["Ordinary"] THEN FALSE
                      ELSE ValidMemoryAssignment(caps,demand,eligible,ConstructedAssignment(demand,dedicated))
    IN /\ MemoryAtSource(demand,dedicated)<=caps["VirusOnly"]
       /\ ProgramMemoryLegal(demand,MemoryLimit(caps),assignable)
AfterRemoval(removed) == DrawRemove(s.objects,removed)
LegalAfter(removed) == MemoryLegal(AfterRemoval(removed))
Eligibility == Programs(s.objects)
Legalizing == {removed \in SUBSET Eligibility : LegalAfter(removed)}
TextChoices == OneObjectRepairChoices(Eligibility,Legalizing)
RecoveredChoices == AppropriateTrashSets103(Eligibility,LegalAfter)
RecoveryChooser == IllegalTrashChooser103(RecoveredChoices,[id \in DOMAIN s.objects |-> s.objects[id].side],Runner)
LiveMenu(viewer) ==
    IF s.stage="Repair" /\ viewer=Runner /\ ~LegalAfter({}) THEN TextChoices ELSE {}
CounterMenu(viewer) ==
    IF s.stage="CounterChoice" /\ viewer=Runner THEN {"Place"} \cup
        (IF PowerIds(s.objects)#{} THEN {"Remove"} ELSE {}) ELSE {}

ActionKey == CardActionKey5(Puffer,1)
ActionCaller == [kind |-> "CardAction",source |-> Puffer,action |-> 1,turn |-> 4]
CostEvent == [tag |-> "CostPaid",caller |-> ActionCaller,id |-> 201,complete |-> TRUE,transactionId |-> 202]
CheckpointSite(kind,id,event) ==
    [kind |-> kind,snapshotId |-> id,eventId |-> event.id,caller |-> event.caller,
     inside |-> {TimingRef9("TurnPhase",4)}]
At(point,cp) ==
    LET i == CHOOSE n \in 1..Len(CheckpointStages103) : CheckpointStages103[n]=point
    IN [cp EXCEPT !.point=point, !.owed=SubSeq(CheckpointStages103,i,Len(CheckpointStages103)),
                  !.done=SetupRange(SubSeq(CheckpointStages103,1,i-1))]
QuietComplete(cp) ==
    [cp EXCEPT !.owed= <<>>, !.done=CheckpointStageSet103, !.phase="Completed", !.point="10.3.2"]

StartAction ==
    LET a == NewAction5(1,Runner,ActionKey)
        site == CheckpointSite("Cost",203,CostEvent)
        cp == NewCheckpoint103(204,ActionCaller,site.snapshotId,site.inside)
    IN /\ s.clicks>0 /\ s.objects[Puffer].installed /\ s.objects[Puffer].face="Up"
       /\ ActionStart5(s.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,ActionKey,a)
       /\ OpenCheckpointAtSite103(cp,cp.id,site,CostEvent,site.inside,{})
       /\ s'=[s EXCEPT !.stage="CostCheckpoint", !.clicks=@-1, !.costCheckpoint=cp,
                    !.action=a, !.actionEvents=Append(@,CostEvent)]

CompleteCost ==
    LET cp == QuietComplete(s.costCheckpoint)
        a == [s.action EXCEPT !.status="Effects"]
    IN /\ MemoryLegal(s.objects) /\ ActionEffectsBegin5(s.action,a,cp.phase="Completed")
       /\ s'=[s EXCEPT !.stage="CounterChoice", !.action=a, !.costCheckpoint=cp]

CounterInstruction(choice) == [tag |-> "InstructionFinished",caller |-> ActionCaller,id |-> 301,
                                 origin |-> "Ability",instruction |-> choice,complete |-> TRUE]
MadeCounter(choice,o,newObjects,removed,created) ==
    CASE choice="Place" ->
          /\ removed=0
          /\ LET tokens == [i \in {103} |-> Token("Power",Puffer)]
             IN /\ created=DOMAIN tokens
                /\ BankMintProjection4(o,newObjects,tokens,1,"Power",s.used,
                                        [kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
      [] choice="Remove" ->
          /\ created={} /\ removed \in PowerIds(o) /\ BankPhysicalToken4(o[removed])
          /\ newObjects=DrawRemove(o,{removed})
ChooseCounter ==
    \E choice \in CounterMenu(Runner) :
        LET event == [tag |-> "InstructionFinished",caller |-> ActionCaller,id |-> 205,
                       origin |-> "Ability",instruction |-> "ChooseCounterEffect",complete |-> TRUE]
            site == CheckpointSite("Instruction",206,event)
            cp == NewCheckpoint103(207,ActionCaller,site.snapshotId,site.inside)
        IN /\ s.costCheckpoint.phase="Completed" /\ s.action.status="Effects"
           /\ OpenCheckpointAtSite103(cp,cp.id,site,event,site.inside,{s.costCheckpoint.id})
           /\ s'=[s EXCEPT !.stage="ChoiceCheckpoint", !.choice=choice, !.chooseCheckpoint=cp,
                        !.actionEvents=Append(@,event)]

CompleteChoice ==
    /\ MemoryLegal(s.objects) /\ Cardinality(PowerIds(s.objects))=s.originalPower
    /\ s'=[s EXCEPT !.stage="CounterEffect", !.chooseCheckpoint=QuietComplete(@)]

ApplyCounter ==
    LET choice == s.choice
    IN \E removed \in IF choice="Remove" THEN PowerIds(s.objects) ELSE {0} :
        LET token == [i \in {103} |-> Token("Power",Puffer)]
            objects == IF choice="Place" THEN ReplacementOverlay99(s.objects,token) ELSE DrawRemove(s.objects,{removed})
            created == IF choice="Place" THEN {103} ELSE {}
            event == CounterInstruction(choice)
            site == CheckpointSite("Instruction",303,event)
            cp == NewCheckpoint103(304,ActionCaller,site.snapshotId,site.inside)
        IN /\ MadeCounter(choice,s.objects,objects,removed,created)
           /\ s.chooseCheckpoint.phase="Completed" /\ s.action.status="Effects"
           /\ OpenCheckpointAtSite103(cp,cp.id,site,event,site.inside,{s.costCheckpoint.id,s.chooseCheckpoint.id})
           /\ s'=[s EXCEPT !.stage="Compute", !.objects=objects, !.used=@ \cup created,
                        !.removedCounter=removed, !.effectCheckpoint=cp, !.actionEvents=Append(@,event)]

Compute ==
    LET cp == At("10.3.1e",s.effectCheckpoint)
    IN /\ CheckpointAt103(cp,"10.3.1e")
       /\ s'=[s EXCEPT !.stage="Repair", !.effectCheckpoint=cp,
                    !.seenMenu=IF LegalAfter({}) THEN {} ELSE TextChoices]

SkipLegal ==
    LET cp == s.effectCheckpoint
        next == [cp EXCEPT !.point="10.3.1f", !.done=@ \cup {"10.3.1e"}, !.owed=Tail(@)]
    IN /\ LegalAfter({}) /\ LiveMenu(Runner)={}
       /\ CheckpointStageAdvance103(cp,next,"10.3.1e",cp.snapshotId)
       /\ s'=[s EXCEPT !.stage="HostedCleanup", !.effectCheckpoint=next]

Repair ==
    \E chosen \in LiveMenu(Runner) :
       LET old == CHOOSE id \in chosen : TRUE
           successors == FreshDrawMap(s.used,chosen)
           expected == CheckpointTrashMap103(s.objects,chosen,successors,Printed,Owners,chosen)
           objects == [id \in DOMAIN expected |->
                      IF id \in ImagesDrawMap(successors) THEN DrawZone(expected[id],"RunnerDiscard","Up") ELSE expected[id]]
           cp == s.effectCheckpoint
           next == [cp EXCEPT !.point="10.3.1f", !.done=@ \cup {"10.3.1e"}, !.owed=Tail(@), !.snapshotId=305]
           d == [key \in {<<"Movement",306>>} |->
                   [source |-> old,scoreLeft |-> FALSE,uninstalled |-> TRUE,hostRemoved |-> TRUE,
                    children |-> {id \in DOMAIN s.objects : s.objects[id].host=old}]]
       IN /\ Cardinality(chosen)=1 /\ RecoveryChooser=Runner /\ ~LegalAfter({})
          /\ CheckpointIllegalTrash103(cp,next,s.objects,expected,Eligibility,LegalAfter,
                     [id \in DOMAIN s.objects |-> s.objects[id].side],Runner,Servers,[applies |-> FALSE,value |-> 0],
                     RecoveryChooser,chosen,successors,s.used,Printed,Owners,chosen,305)
          /\ RecordHostDeparture103(s.departures,d,306,s.objects,objects,old,successors[old],Empty)
          /\ s'=[s EXCEPT !.stage="HostedCleanup", !.objects=objects, !.used=@ \cup ImagesDrawMap(successors),
                       !.selected=chosen, !.effectCheckpoint=next, !.newCards=successors, !.departures=d]

Cleanup ==
    LET f == At("10.3.1g",s.effectCheckpoint)
        due == CheckpointHostedTargets103(s.objects,s.departures,f.point,Empty,Empty)
        o == DrawRemove(s.objects,due)
        d == MergeCheckpointDepartures103(s.departures,CheckpointNewUninstallDepartures103(s.objects,due))
        g == IF due={} THEN f ELSE [f EXCEPT !.snapshotId=307, !.hostPasses=@+1]
        h == [g EXCEPT !.point="10.3.1h", !.done=@ \cup {"10.3.1g"}, !.owed=Tail(@), !.snapshotId=308]
    IN /\ IF due={} THEN TRUE
          ELSE CheckpointHostedCleanup103(f,g,s.objects,o,s.departures,d,Empty,Empty,Empty,s.used,Printed,Owners,{},307)
       /\ CheckpointHostedCleanup103(g,h,o,o,d,d,Empty,Empty,Empty,s.used,Printed,Owners,{},308)
       /\ MemoryLegal(o)
       /\ s'=[s EXCEPT !.stage="ReturnAction", !.objects=o, !.departures=d,
                        !.effectCheckpoint=QuietComplete(h), !.cleaned=due]

ReturnAction ==
    LET a == [s.action EXCEPT !.status="Complete"]
        f == [OpenRunnerProcedure5(s.turn) EXCEPT !.step=s.cursor, !.decision="Action"]
        g == [f EXCEPT !.step="5.7.1g", !.decision="None"]
    IN /\ ActionComplete5(s.action,a,s.effectCheckpoint.phase="Completed")
       /\ RunnerStepAdvance5(f,g,TRUE)
       /\ s'=[s EXCEPT !.stage="Done", !.action=a, !.cursor=g.step, !.readiness=ActionCompletionReactionStep5(Runner)]

Move ==
    CASE s.stage="Action" -> StartAction
      [] s.stage="CostCheckpoint" -> CompleteCost
      [] s.stage="CounterChoice" -> ChooseCounter
      [] s.stage="ChoiceCheckpoint" -> CompleteChoice
      [] s.stage="CounterEffect" -> ApplyCounter
      [] s.stage="Compute" -> Compute
      [] s.stage="Repair" -> Repair \/ SkipLegal
      [] s.stage="HostedCleanup" -> Cleanup
      [] s.stage="ReturnAction" -> ReturnAction
      [] OTHER -> FALSE
Next == Move \/ (s.stage="Done" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Strength == s.objects[Puffer].properties.strength+Cardinality(PowerIds(s.objects))
NumericFits(removed) ==
    LET o == AfterRemoval(removed)
    IN ProgramMemoryArithmeticFits(Demand(o,1),MemoryLimit(Limits(o)))
AggregateRepair == AppropriateTrashSets103(Eligibility,NumericFits)
PufferAllocation(pufferUnits,hSource) ==
    [unit \in ProgramMemoryUnits(Demand(s.objects,1)) |->
        CASE unit[1]=Puffer -> <<"Ordinary",unit[2]>>
          [] unit[1]=Torch -> <<"Ordinary",pufferUnits+1>>
          [] unit[1]=Torch2 -> <<"Ordinary",pufferUnits+2>>
          [] OTHER -> IF hSource="Ordinary"
                      THEN <<"Ordinary",pufferUnits+IF s.duplicate THEN 3 ELSE 2>>
                      ELSE <<"VirusOnly",1>>]
ValidAssignment(n,source) ==
    ValidMemoryAssignment(Limits(s.objects),Demand(s.objects,1),Permits(s.objects),PufferAllocation(n,source))
InitialStages == {"Action","CostCheckpoint","CounterChoice","ChoiceCheckpoint","CounterEffect"}
LegalTargets == IF s.duplicate THEN {Puffer,Torch,Torch2} ELSE {Puffer,Torch}
ExpectedMenu == {{id} : id \in LegalTargets}

Inventory ==
    LET cardIds == {i \in DOMAIN s.objects : s.objects[i].form="Card"}
    IN /\ {s.objects[i].card : i \in cardIds}=s.cards /\ Cardinality(cardIds)=Cardinality(s.cards)
       /\ DOMAIN s.objects \subseteq s.used
       /\ s.objects[MemStrips]=Board(s.duplicate,s.metadata)[MemStrips]
       /\ s.objects[Hemorrhage]=Board(s.duplicate,s.metadata)[Hemorrhage]
       /\ s.objects[Virus]=Board(s.duplicate,s.metadata)[Virus]
       /\ s.clicks=s.clickStart-(IF s.stage="Action" THEN 0 ELSE 1)
       /\ \A id \in PowerIds(s.objects) : id \in Powers /\ s.objects[id].zone="Play"
       /\ (s.choice="Remove" /\ s.stage \notin InitialStages =>
           s.removedCounter \in {101,102} /\ s.removedCounter \notin DOMAIN s.objects /\ 103 \notin s.used)
       /\ (s.choice="Place" /\ s.stage \notin InitialStages => 103 \in s.used)

Allocation ==
    /\ Limits(s.objects)=[source \in {"Ordinary","VirusOnly"} |-> IF source="Ordinary" THEN 4 ELSE 3]
    /\ Permits(s.objects)["VirusOnly"]={Hemorrhage}
    /\ Demand(s.objects,1) \in [Programs(s.objects) -> Nat]
    /\ (s.stage \in InitialStages =>
           /\ Programs(s.objects)=LegalTargets \cup {Hemorrhage}
           /\ PowerIds(s.objects)=(IF s.duplicate THEN {101} ELSE {101,102})
           /\ Demand(s.objects,1)[Puffer]=1+s.originalPower /\ Strength=2+s.originalPower
           /\ ValidAssignment(1+s.originalPower,"VirusOnly")
           /\ ~ValidAssignment(1+s.originalPower,"Ordinary")
           /\ OrdinaryPressure(s.objects)=4 /\ MemoryUsed(Demand(s.objects,1))=5
           /\ UnusedMemory(Limits(s.objects),Demand(s.objects,1))=2)
    /\ (s.stage \in {"Compute","Repair"} =>
           LET add == s.choice="Place"
               delta == IF add THEN 1 ELSE -1
               signedAlternative == Demand(s.objects,-1)
           IN /\ Demand(s.objects,1)[Puffer]=1+s.originalPower+delta
              /\ Strength=2+s.originalPower+delta
              /\ OrdinaryPressure(s.objects)=4+delta
              /\ MemoryUsed(Demand(s.objects,1))=5+delta
              /\ UnusedMemory(Limits(s.objects),Demand(s.objects,1))=2-delta
              /\ IF add THEN
                    /\ ~MemoryLegal(s.objects) /\ NumericFits({}) /\ AggregateRepair={{}}
                    /\ signedAlternative[Puffer]<0
                    /\ signedAlternative \notin [Programs(s.objects) -> Nat]
                 ELSE /\ MemoryLegal(s.objects)
                      /\ ValidAssignment(s.originalPower,"Ordinary")
                      /\ ValidAssignment(s.originalPower,"VirusOnly"))

RepairMenuIntegrity ==
    /\ LiveMenu("Corp")={} /\ CounterMenu("Corp")={}
    /\ (s.stage="CounterChoice" => CounterMenu(Runner)={"Place","Remove"})
    /\ (s.stage="Repair" =>
           /\ s.effectCheckpoint.point="10.3.1e"
           /\ TextChoices=RecoveredChoices
           /\ IF s.choice="Place" THEN
                 /\ s.seenMenu=ExpectedMenu /\ LiveMenu(Runner)=ExpectedMenu /\ RecoveryChooser=Runner
                 /\ Legalizing={set \in SUBSET Eligibility : set \cap LegalTargets#{}}
                 /\ ~LegalAfter({Hemorrhage}) /\ ~LegalAfter({})
                 /\ \A pair \in {set \in SUBSET Eligibility : Cardinality(set)>1} :
                       LegalAfter(pair) /\ pair \notin LiveMenu(Runner)
               ELSE /\ LiveMenu(Runner)={} /\ s.seenMenu={} /\ ~({} \in LiveMenu(Runner)))

CleanupOrder ==
    /\ (s.stage="HostedCleanup" /\ s.selected={Puffer} =>
           /\ Puffer \notin DOMAIN s.objects /\ s.cleaned={}
           /\ PowerIds(s.objects)=(IF s.duplicate THEN {101,103} ELSE Powers)
           /\ s.departures[<<"Movement",306>>].children=PowerIds(s.objects)
           /\ s.effectCheckpoint.point="10.3.1f")
    /\ (s.stage="ReturnAction" /\ s.selected={Puffer} =>
           /\ PowerIds(s.objects)={} /\ s.effectCheckpoint.phase="Completed")

Result ==
    s.stage="Done" =>
       /\ s.action.status="Complete" /\ s.action.key=ActionKey /\ s.cursor="5.7.1g"
       /\ s.costCheckpoint.phase="Completed" /\ s.chooseCheckpoint.phase="Completed"
       /\ s.effectCheckpoint.phase="Completed" /\ s.readiness=ActionCompletionReactionStep5(Runner)
       /\ Len(s.actionEvents)=3 /\ s.actionEvents[1]=CostEvent
       /\ s.actionEvents[2].instruction="ChooseCounterEffect" /\ s.actionEvents[3]=CounterInstruction(s.choice)
       /\ MemoryLegal(s.objects)
       /\ IF s.choice="Remove" THEN
             /\ s.selected={} /\ s.cleaned={} /\ s.newCards=Empty
             /\ Strength=2+s.originalPower-1 /\ UnusedMemory(Limits(s.objects),Demand(s.objects,1))=3
          ELSE
             /\ s.selected \in ExpectedMenu
             /\ \A id \in s.selected :
                    /\ id \notin DOMAIN s.objects /\ s.newCards[id] \in DOMAIN s.objects
                    /\ s.objects[s.newCards[id]].card=Names[id] /\ s.objects[s.newCards[id]].zone="RunnerDiscard"
                    /\ s.objects[s.newCards[id]].face="Up" /\ ~s.objects[s.newCards[id]].installed
             /\ IF s.selected={Puffer}
                 THEN /\ PowerIds(s.objects)={} /\ Cardinality(s.cleaned)=s.originalPower+1
                      /\ s.cleaned=(IF s.duplicate THEN {101,103} ELSE Powers)
                      /\ UnusedMemory(Limits(s.objects),Demand(s.objects,1))=(IF s.duplicate THEN 4 ELSE 5)
                 ELSE /\ s.cleaned={} /\ 103 \in PowerIds(s.objects)
                      /\ Strength=3+s.originalPower /\ UnusedMemory(Limits(s.objects),Demand(s.objects,1))=2

NoPufferRepairWitness == ~(s.stage="Done" /\ ~s.duplicate /\ s.selected={Puffer} /\ s.cleaned=Powers)
NoTorchRepairWitness == ~(s.stage="Done" /\ ~s.duplicate /\ s.selected={Torch} /\ PowerIds(s.objects)=Powers)
NoSecondTorchWitness == ~(s.stage="Done" /\ s.duplicate /\ s.selected={Torch2})
NoCounterRemovalWitness == ~(s.stage="Done" /\ ~s.duplicate /\ s.choice="Remove" /\ s.removedCounter=102)
NoLastClickWitness == ~(s.stage="Done" /\ s.clicks=0 /\ s.selected={Torch})
NoCostBeforeChoiceWitness ==
    ~(s.stage="ChoiceCheckpoint" /\ Cardinality(PowerIds(s.objects))=s.originalPower /\ s.clicks=s.clickStart-1)
NoHostedInterimWitness == ~(s.stage="HostedCleanup" /\ s.selected={Puffer} /\ PowerIds(s.objects)=Powers)
Completes == <> (s.stage="Done")
==============================================================================
