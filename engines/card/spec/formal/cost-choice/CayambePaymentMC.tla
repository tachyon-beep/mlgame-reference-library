---- MODULE CayambePaymentMC ----
EXTENDS Section10

CONSTANT Mutation
VARIABLES wallet, caseState

Corp == "Corp"
Runner == "Runner"
Grid == 1
GameNET == 2
HomeIce == {3,4,5}
AwayIce == 6
Remote == "Remote"
Empty == [id \in {} |-> id]
NoCommands(t) == {}
NoOverride(t,c,r) == FALSE
NoCheckpointOverride(t,c) == FALSE
Facts == [i \in 1..6 |-> [owner |-> Corp,side |-> Corp,recurring |-> 0]]
Native == INSTANCE Section1 WITH s <- wallet, CardData <- Facts, InitialState <- Empty,
 Commands <- NoCommands, CardOverride <- NoOverride, CheckpointOverrideAllowed <- NoCheckpointOverride

Card(id,kind,zone) ==
 [Native!Token(kind,zone,0,Corp,FALSE) EXCEPT !.card=id,!.form="Card",
   !.installed=(zone="Play" /\ kind#"Identity"),!.rezzed=(zone="Play" /\ kind#"Identity")]
InitialWallet(credits) ==
 LET cards == [id \in 1..6 |-> CASE id=Grid -> Card(id,"Upgrade","Play")
                                [] id=GameNET -> Card(id,"Identity","Play")
                                [] OTHER -> Card(id,"Ice","Play")]
     state == [obj |-> cards,past |-> Empty,next |-> 7,pendingTrash |-> {},
               checkpointDue |-> FALSE,used |-> {},event |-> "None",outcome |-> "Playing",started |-> TRUE]
     one == Native!Mint(state,"Advancement",2,"Play",3,Corp,FALSE)
     two == Native!Mint(one,"Advancement",1,"Play",4,Corp,FALSE)
     away == Native!Mint(two,"Advancement",1,"Play",AwayIce,Corp,FALSE)
 IN Native!Mint(away,"Credit",credits,Native!Pool(Runner),0,Runner,FALSE)

Run ==
 [OpenRun6(20,24,"RunnerRun") EXCEPT !.phase="Movement",!.step="6.9.4g",
  !.attacked=Remote,!.position="None",!.formalBegun=TRUE]
RunControl ==
 [run |-> Run,phaseEndedIds |-> {},encounter |-> 0,breaches |-> Empty,accesses |-> Empty,
  abortedEncounters |-> {},abortedBreaches |-> {},abortedAccesses |-> {},
  windowCleanupDue |-> FALSE,onlyWindowCleanup |-> FALSE,phaseStepsSkipped |-> FALSE,
  redirect |-> NoRunRedirect6,redirectStage |-> "None",redirectCheckpointDue |-> FALSE]
BeforeApproach ==
 [OpenMovement6(Run,"Encounter",3,23,TRUE) EXCEPT !.begun=TRUE,
  !.passedIce=3,!.passedAll=TRUE,!.declined=TRUE,!.advanced=TRUE]
AdvancedOnServer(t) ==
 {id \in HomeIce : t.obj[id].installed /\ Native!Advanced(t,id)}
Cost(t) == CalculatedCost(2*Cardinality(AdvancedOnServer(t)),<<>>,<<>>)
RunnerCredits(t) == Native!CounterSet(t,"Credit",Native!Pool(Runner),0)

Init ==
 \E placeThird \in BOOLEAN, credits \in {3,4,6}:
   /\ wallet=InitialWallet(credits)
   /\ caseState=[stage |-> "BeforePlacement",placeThird |-> placeThird,initial |-> credits,
      oldCost |-> Cost(wallet),movement |-> BeforeApproach,approach |-> {},due |-> 0,
      menu |-> {},choice |-> "None",remaining |-> 0,spend |-> <<>>,costCheckpoints |-> <<>>,
      recognized |-> {},corpGain |-> 0,resultRun |-> Run]

GridTurnBeginning ==
 /\ caseState.stage="BeforePlacement"
 /\ LET target == IF caseState.placeThird THEN 5 ELSE 4
    IN wallet'=Native!Mint(wallet,"Advancement",1,"Play",target,Corp,FALSE)
 /\ caseState'=[caseState EXCEPT !.stage="Approach"]

ApproachAndOffer ==
 /\ caseState.stage="Approach" /\ DuringRun6(Run)
 /\ wallet.obj[Grid].rezzed
 /\ LET nextMovement == [caseState.movement EXCEPT !.approachedServer=TRUE]
        events == {[tag |-> "ApproachServer",runId |-> Run.id,server |-> Remote,phaseId |-> Run.phaseId]}
        due == IF Mutation="StaleCount" THEN caseState.oldCost ELSE Cost(wallet)
    IN /\ ApproachServer6(Run,caseState.movement,nextMovement,events)
       /\ caseState'=[caseState EXCEPT !.stage="Choice",!.movement=nextMovement,!.approach=events,
                       !.due=due,!.menu={"Decline"} \cup IF Cardinality(RunnerCredits(wallet))>=due THEN {"Pay"} ELSE {}]
 /\ UNCHANGED wallet

Choose ==
 /\ caseState.stage="Choice"
 /\ \E choice \in caseState.menu:
       caseState'=[caseState EXCEPT !.choice=choice,!.stage=IF choice="Pay" THEN "Spend" ELSE "Finish",
                  !.remaining=IF choice="Pay" THEN caseState.due ELSE 0]
 /\ UNCHANGED wallet

Caller == [kind |-> "CayambeNestedCost",source |-> Grid,run |-> Run.id,instruction |-> 1]
Spend ==
 /\ caseState.stage="Spend"
 /\ LET amount == IF Mutation="SplitDebit" THEN 2 ELSE caseState.remaining
        tx == 30+Len(caseState.spend)
        available == RunnerCredits(wallet)
        selected == {i \in available : Cardinality({j \in available : j<i})<amount}
        occurrence == [tag |-> "CostPaid",id |-> tx,transactionId |-> tx,caller |-> Caller,
                       payer |-> Runner,selected |-> selected,amount |-> amount,complete |-> TRUE]
    IN /\ Native!DoSpendCredits([player |-> Runner,selected |-> selected,amount |-> amount,
                                   permittedHosted |-> {},permissionSources |-> Empty,
                                   announced |-> caseState.choice="Pay",
                                   restrictionsHold |-> caseState.movement.approachedServer,
                                   mandatoryPrevents |-> FALSE])
       /\ caseState'=[caseState EXCEPT !.stage="CostCheckpoint",!.remaining=@-amount,
                       !.spend=Append(@,occurrence)]

CostCheckpoint ==
 /\ caseState.stage="CostCheckpoint" /\ wallet.checkpointDue
 /\ LET occurrence == caseState.spend[Len(caseState.spend)]
        site == [kind |-> "Cost",snapshotId |-> occurrence.id,caller |-> occurrence.caller,
                 eventId |-> occurrence.id,inside |-> {Run.id}]
        frame == NewCheckpoint103(occurrence.id,site.caller,site.snapshotId,{Run.id})
        instance == [source |-> GameNET,triggeredBy |-> occurrence.id]
        seen == IF Native!Active(wallet,GameNET) /\ DuringRun6(Run) /\ occurrence.caller.run=Run.id /\ occurrence.payer=Runner
                     /\ Facts[occurrence.caller.source].side=Corp /\ occurrence.amount>0
                THEN {instance} ELSE {}
    IN /\ OpenCheckpointAtSite103(frame,occurrence.id,site,occurrence,{Run.id},
                                    {caseState.costCheckpoints[i].id : i \in 1..Len(caseState.costCheckpoints)})
       /\ Native!DoCheckpoint([readyForSection1Checks |-> TRUE,simultaneous |-> {}])
       /\ caseState'=[caseState EXCEPT !.stage="GameNET",
                        !.costCheckpoints=Append(@,frame),!.recognized=@ \cup seen]

ResolveGameNET ==
 /\ caseState.stage="GameNET" /\ ~wallet.checkpointDue
 /\ LET trigger == [source |-> GameNET,triggeredBy |-> caseState.spend[Len(caseState.spend)].id]
    IN /\ trigger \in caseState.recognized
       /\ Native!DoGainCredits([player |-> Corp,amount |-> 1])
       /\ caseState'=[caseState EXCEPT !.stage=IF caseState.remaining=0 THEN "Finish" ELSE "Spend",
                       !.corpGain=@+1]

Finish ==
 /\ caseState.stage="Finish" /\ ~wallet.checkpointDue
 /\ LET control == IF caseState.choice="Pay" THEN RunControl ELSE EndRunOutcome6(RunControl,25)
    IN /\ IF caseState.choice="Pay"
          THEN caseState.remaining=0
          ELSE EndTheRun6(RunControl,control,25,TRUE,EndRunEffectEvents6(RunControl))
       /\ caseState'=[caseState EXCEPT !.stage="Done",!.resultRun=control.run]
 /\ UNCHANGED wallet

Next ==
 \/ GridTurnBeginning \/ ApproachAndOffer \/ Choose \/ Spend \/ CostCheckpoint \/ ResolveGameNET \/ Finish
 \/ /\ caseState.stage="Done" /\ UNCHANGED <<wallet,caseState>>

ExpectedAmount == IF caseState.placeThird THEN 6 ELSE 4
LiveCost ==
 caseState.stage \notin {"BeforePlacement","Approach"} =>
   /\ caseState.due=ExpectedAmount
   /\ caseState.menu=(IF caseState.initial>=ExpectedAmount THEN {"Pay","Decline"} ELSE {"Decline"})
AggregatePayment ==
 /\ Cardinality(RunnerCredits(wallet)) =
      caseState.initial - SeqSum([i \in 1..Len(caseState.spend) |-> caseState.spend[i].amount])
 /\ \A i \in 1..Len(caseState.spend):
      caseState.spend[i].selected \subseteq DOMAIN wallet.past
 /\ caseState.stage="Done" =>
      IF caseState.choice="Pay"
      THEN /\ Len(caseState.spend)=1 /\ Len(caseState.costCheckpoints)=1
           /\ caseState.spend[1].amount=ExpectedAmount
           /\ caseState.costCheckpoints[1].id=caseState.spend[1].transactionId
           /\ caseState.recognized={[source |-> GameNET,triggeredBy |-> caseState.spend[1].id]}
           /\ caseState.corpGain=1 /\ Native!Credits(wallet,Corp)=1
           /\ caseState.resultRun=Run
      ELSE /\ caseState.spend= <<>> /\ caseState.costCheckpoints= <<>>
           /\ caseState.recognized={} /\ Native!Credits(wallet,Corp)=0
           /\ caseState.resultRun.ending /\ caseState.resultRun.phase="RunEnds"
Termination == <>(caseState.stage="Done")
Spec == Init /\ [][Next]_<<wallet,caseState>> /\ WF_<<wallet,caseState>>(Next)
====
