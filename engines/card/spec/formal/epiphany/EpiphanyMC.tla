------------------------------- MODULE EpiphanyMC -------------------------------
EXTENDS Section9
Empty == [id \in {} |-> id]
Targets1 == INSTANCE Section1 WITH s <- Empty, CardData <- Empty, InitialState <- Empty,
  Commands <- LAMBDA t : {}, CardOverride <- LAMBDA t, c, k : FALSE,
  CheckpointOverrideAllowed <- LAMBDA t, k : FALSE
LOCAL INSTANCE Section9MC WITH block9 <- 0
CONSTANT Mutation
VARIABLE s

Identity == "epiphany_analytica_nations_undivided"
CardSHA == "5d0828d4169f8d61732ad21ab5795579406624b677033046b7fb7d81b80e8d7f"
Facts == [name \in {Identity} |-> [sourceSHA |-> CardSHA]]
Source == ObjectAbilitySource9(1)
Definition == [syntax |-> [id |-> 10, source |-> Source, controller |-> "Corp"],
               instructions |-> <<101,102>>]
Window == PaidWindowFixture95(100,"Action","Corp")
PaymentPremise == [clicksBefore |-> 3, clicksAfter |-> 2, hostedPowerBefore |-> 1, hostedPowerAfter |-> 0]
Option == PaidOptionFixture95(Definition,Window)
Caller == StartedFixture92(Window,Option)
Paid == PaidCommittedFixture95(OpenPaidProcedure95(10,Definition,Option,Window,Caller.busyTransaction,"CorpIdentity"),Empty,FALSE)
Types == [id \in 1..5 |-> <<"Identity","Agenda","Upgrade","Operation","Asset">>[id]]
Cards == [id \in 1..5 |-> <<Identity,"project_beale","red_herrings","hedge_fund","pad_campaign">>[id]]
Objects == [id \in 1..5 |->
  [card |-> Cards[id], form |-> "Card", side |-> "Corp", kind |-> Types[id],
   zone |-> IF id=1 THEN "CorpIdentity" ELSE "CorpDeck", loc |-> IF id=1 THEN "CorpIdentity" ELSE "CorpDeck",
   area |-> "None", server |-> "None", serverKind |-> "None", position |-> "None",
   face |-> IF id=1 THEN "Up" ELSE "Down", installed |-> FALSE, rezzed |-> FALSE,
   host |-> 0, marks |-> {}, subtypes |-> {}, installX |-> FALSE, installCost |-> 0]]
Orders == {<<2,4,3,5>>,<<2,4,5,3>>}
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
Destinations == {"HQ","R&D","Archives","Fresh"}
Destination(server) ==
  [NoInstallDestination8 EXCEPT !.loc= <<"Root",server>>, !.area="Root", !.server=server,
    !.serverKind=IF server="Fresh" THEN "Remote" ELSE "Central"]
LegalDestination(object,server) ==
  InstallDestinationAllowed8(s.objects[object],"Corp","Down",Destination(server),server="Fresh",
    s.servers,DOMAIN s.servers,s.objects,FALSE,TRUE,Destinations,{})

Plan(p,i) ==
  OpenInstruction93(p.ability.instructions[i],"Ability",p.id,Source,"CorpIdentity",i,"None",
    <<IF i=1 THEN "LookTopThree" ELSE "OptionalInstallOne">>,i=2)
Init ==
  \E deck \in Orders :
    s = [stage |-> "CostCheckpoint", p |-> Paid, plan |-> Plan(Paid,1), stack |-> <<Caller>>,
      payment |-> PaymentPremise, deck |-> deck, objects |-> Objects, grants |-> Empty, servers |-> Servers,
      selected |-> 0, destination |-> "None", install |-> Empty, events |-> {}, firstTargets |-> {}]

Drain(id,next) ==
  LET p == s.p
      after == [p EXCEPT !.checkpoint=id, !.phase=IF p.ability.lastFinished THEN "Complete" ELSE "Targets"]
      ledger == [checkpoints |-> [i \in {id} |-> [caller |-> PaidCheckpointCaller96(p)]], instances |-> Empty]
  IN /\ PaidCheckpointWithConditionals96(ledger,s.stack,p,after,s.objects,Empty,PaidCheckpointFixture95(p,id))
     /\ s'=[s EXCEPT !.p=after, !.stage=next]

Permission(viewer,object) ==
  ScopedLookPermission911(s.grants,500,viewer,object,[id \in {s.p.id} |-> s.p],s.objects)
Menu ==
  {id \in SubIds6(s.deck) : (Mutation="FourthCard" \/ Permission("Corp",id))
    /\ InstallTypeAllowed8(s.objects[id],"Corp","Down",FALSE)
    /\ \E server \in Destinations : LegalDestination(id,server)}
Enter(i,choice) ==
  LET p == s.p
      plan == s.plan
      targets == IF choice=0 THEN {} ELSE {choice}
      valid == IF i=1 THEN Targets1!AnnouncementValid(targets,IF Mutation="EarlyTarget" THEN {2} ELSE {},Cardinality(targets))
               ELSE Targets1!AnnouncementValid(targets,Menu,Cardinality(targets))
      receipt == [InstructionTargetsFixture93(plan) EXCEPT !.targets=targets, !.valid=valid]
      after == [p EXCEPT !.phase="Imminent", !.checkpoint=0, !.ability.phase="Imminent",
                         !.ability.cursor=i, !.ability.firstImminent=TRUE]
      imminent == [plan EXCEPT !.announced=TRUE, !.targets=targets, !.phase="Imminent"]
  IN /\ EnterPaidInstruction95(s.stack,p,after,plan,imminent,receipt,PaidEntryFixture95(plan,p.checkpoint))
     /\ s'=[s EXCEPT !.p=after, !.plan=imminent, !.stage=IF i=1 THEN "LookImminent" ELSE "InstallImminent",
                !.firstTargets=IF i=1 THEN targets ELSE @, !.selected=IF i=2 THEN choice ELSE @]

Resolve(next) ==
  LET p == PaidResolvingFrame95(s.p)
      plan == [s.plan EXCEPT !.phase="Resolving"]
  IN /\ ResolvePaidWithoutInterrupt95(s.stack,s.p,p,s.plan,plan,
           NoModifiersFixture95(s.plan),InstructionClearanceFixture93(s.plan,0,0))
     /\ s'=[s EXCEPT !.p=p, !.plan=plan, !.stage=next]

Step(plan) ==
  [tag |-> "InstructionStepReturn", instruction |-> plan.id, index |-> 1,
   step |-> Head(plan.steps), complete |-> TRUE]
Completed(plan) == [plan EXCEPT !.phase="Complete", !.cursor=2, !.completedSteps=plan.steps]
Look ==
  LET p == s.p
      plan == s.plan
      instruction == InstructionWindowRef93(plan)
      effect == [kind |-> "Look", amount |-> 3, player |-> "Corp", zone |-> "CorpDeck"]
      context == [id |-> 20, phase |-> "Resolving", currentRef |-> instruction,
                 actualEffects |-> [i \in {1} |-> effect]]
      execution == [tag |-> "LookInstructionExecution", instance |-> p.id, definition |-> Definition.syntax.id,
                     source |-> Source, sourceSHA |-> CardSHA, card |-> Identity, instruction |-> instruction,
                     player |-> effect.player, amount |-> effect.amount, zone |-> effect.zone, deck |-> s.deck,
                     carriedOut |-> TRUE, context |-> context, operation |-> 1]
      grants == [i \in {500} |-> ScopedLookGrant911(i,p,plan,s.objects,s.deck,execution)]
      after == [p EXCEPT !.phase="InstructionCheckpoint", !.ability.phase="Between"]
  IN /\ GrantInstructionLook911(s.grants,grants,500,p,plan,s.objects,s.deck,execution,Facts)
     /\ CarryPaidInstruction95(s.stack,p,after,plan,Completed(plan),Step(plan))
     /\ s'=[s EXCEPT !.p=after, !.plan=Plan(after,2), !.grants=grants, !.stage="LookCheckpoint"]

InstallCaller == InstructionWindowRef93(s.plan)
KeepUnselected == SelectSeq(s.deck,LAMBDA id : id # s.selected)
Install(server) ==
  LET id == s.selected
      successor == 10+id
      dest == Destination(server)
      newRemote == server="Fresh"
      opened == OpenInstall8(300,id,"Corp","Down",InstallCaller,"None")
      staged == [opened EXCEPT !.stage="8.5.16b", !.object=successor]
      current == [i \in (DOMAIN s.objects \ {id}) \cup {successor} |->
                    IF i=successor THEN InstallStagingRow8(s.objects[id],"Down",TRUE) ELSE s.objects[i]]
      declared == [staged EXCEPT !.stage="8.5.16c", !.destination=dest, !.newRemote=newRemote]
      trashDone == [declared EXCEPT !.stage="8.5.16d"]
      transaction == [id |-> 301, procedureId |-> 300, object |-> successor, allPaid |-> TRUE,
                      basePart |-> InstallInherentPart8(current[successor],"Down",current,dest,0),
                      installCostIgnored |-> FALSE, paidSomething |-> FALSE, checkpointRequired |-> FALSE]
      barrier == [trashDone EXCEPT !.stage="CostBarrier", !.transaction=transaction.id]
      cleared == [barrier EXCEPT !.stage="8.5.16e"]
      placed == [cleared EXCEPT !.stage="8.5.16f"]
      afterObjects == [current EXCEPT ![successor]=[WithCardLocation8(current[successor],dest) EXCEPT !.installed=TRUE]]
      afterServers == IF newRemote THEN ReplacementOverlay99(s.servers,[key \in {server} |-> [kind |-> "Remote"]]) ELSE s.servers
      complete == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
      verified == [complete EXCEPT !.verificationDone=TRUE]
      events == {InstallBeginEvent8(placed)}
  IN /\ id \in DOMAIN s.objects /\ LegalDestination(id,server)
     /\ BeginInstall8(opened,staged,s.objects,current,successor,DOMAIN s.objects,
                      Mutation="FourthCard" \/ Permission("Corp",id),FALSE,TRUE)
     /\ DeclareInstallDestination8(staged,declared,current,dest,newRemote,s.servers,DOMAIN s.servers,FALSE,TRUE,Destinations,{})
     /\ FinishInstallLikeTrash8(declared,trashDone,current,{},{},Empty,Empty,LAMBDA cohort : 0,TRUE)
     /\ PayInstallStep8(trashDone,barrier,current,transaction,0,TRUE)
     /\ DrainInstallCostBarrier8(barrier,cleared,transaction.id,0,TRUE)
     /\ InstallAtDestination8(cleared,placed,current,afterObjects,s.servers,afterServers,DOMAIN s.servers,{},TRUE)
     /\ FinishInstall8(placed,complete,afterObjects,events)
     /\ VerifyInstalledCard8(complete,verified,FALSE,TRUE,Empty)
     /\ s'=[s EXCEPT !.stage="InstallStep", !.destination=server, !.deck=KeepUnselected,
                !.objects=afterObjects, !.servers=afterServers, !.install=verified, !.events=events]

FinishStep ==
  LET p == PaidFinishedFrame95(s.p)
  IN /\ CarryPaidInstruction95(s.stack,s.p,p,s.plan,Completed(s.plan),Step(s.plan))
     /\ s'=[s EXCEPT !.p=p, !.plan=Completed(s.plan), !.stage="FinalCheckpoint"]

Return ==
  LET p == [s.p EXCEPT !.phase="Returned", !.ability.returned=TRUE]
      after == <<CompletePriorityOptionFrame9(Caller)>>
      returnedInstall == IF s.selected=0 THEN Empty ELSE [s.install EXCEPT !.returned=TRUE]
  IN /\ IF s.selected=0 THEN TRUE ELSE ReturnInstallToCaller8(s.install,returnedInstall,s.p.checkpoint=3,InstallCaller)
     /\ FinishPaidProcedure95(s.stack,after,s.p,p,PaidReturnFixture95(Caller,s.p.checkpoint))
     /\ s'=[s EXCEPT !.p=p, !.stage="Returned", !.stack=after, !.install=returnedInstall]

Next ==
  CASE s.stage="CostCheckpoint" -> Drain(1,"FirstTargets")
    [] s.stage="FirstTargets" -> Enter(1,IF Mutation="EarlyTarget" THEN 2 ELSE 0)
    [] s.stage="LookImminent" -> Resolve("Look")
    [] s.stage="Look" -> Look
    [] s.stage="LookCheckpoint" -> Drain(2,"SecondTargets")
    [] s.stage="SecondTargets" -> \E choice \in {0} \cup Menu : Enter(2,choice)
    [] s.stage="InstallImminent" -> Resolve(IF s.selected=0 THEN "InstallStep" ELSE "Destination")
    [] s.stage="Destination" -> \E server \in Destinations : Install(server)
    [] s.stage="InstallStep" -> FinishStep
    [] s.stage="FinalCheckpoint" -> Drain(3,"Complete")
    [] s.stage="Complete" -> Return
    [] s.stage="Returned" -> UNCHANGED s

Spec == Init /\ [][Next]_s /\ WF_s(Next)
CorrectTiming == s.firstTargets={}
NoEarlyMenu == s.stage="FirstTargets" => ~(ENABLED (Enter(1,2)))
PrivateLook == \A id \in DOMAIN s.objects : ~Permission("Runner",id)
LookedTarget == s.selected=0 \/ s.selected \in s.grants[500].objects
CorrectMenu ==
  s.stage="SecondTargets" =>
    /\ s.p.checkpoint=2
    /\ Menu = IF s.deck= <<2,4,3,5>> THEN {2,3} ELSE {2,5}
    /\ s.grants[500].objects=SubIds6(SubSeq(s.deck,1,3))
CorrectReturn ==
  s.stage="Returned" =>
    /\ s.p.ability.caller=Caller.id /\ s.stack= <<CompletePriorityOptionFrame9(Caller)>>
    /\ ~WindowTop9(s.stack).open /\ WindowTop9(s.stack).site.step="5.6.2b"
    /\ s.payment=PaymentPremise
    /\ IF s.selected=0 THEN s.objects=Objects /\ s.deck \in Orders /\ s.servers=Servers /\ s.events={}
       ELSE LET id == s.selected
                fresh == 10+id
                original == s.grants[500].execution.deck
                o == s.objects[fresh]
            IN /\ s.deck=SelectSeq(original,LAMBDA old : old # id)
               /\ id \notin DOMAIN s.objects /\ o.card=Cards[id] /\ o.installed /\ o.face="Down" /\ ~o.rezzed
               /\ o.zone="Play" /\ o.server=s.destination
               /\ (Types[id] \in {"Agenda","Asset"} => o.server="Fresh")
               /\ s.install.returned /\ s.install.caller=InstallCaller
               /\ s.events={InstallBeginEvent8(s.install)}
Returns == <>(s.stage="Returned")
NoDecline == ~(s.stage="Returned" /\ s.selected=0)
NoAgenda == ~(s.stage="Returned" /\ s.selected=2)
NoUpgrade == ~(s.stage="Returned" /\ s.selected=3 /\ s.destination="HQ")
NoAsset == ~(s.stage="Returned" /\ s.selected=5)
=================================================================================
