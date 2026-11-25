---- MODULE BlueLevelActionMC ----
EXTENDS Section10

CONSTANT DetachPlayCost
VARIABLES wallet, playState
Corp == "Corp"
Jeeves == 1
Blue == "BlueLevelClearance"
Hedge == "HedgeFund"
PlayKey == BasicActionKey5(Corp,"Play")
Turn == [OpenTurn5(Corp,1,[p \in SetupPlayers |-> 1]) EXCEPT !.phase="Action",!.formalBegun=TRUE]
TriggerCost == <<[kind |-> "SpendClicks",amount |-> BasicAction5(Corp,"Play").clicks]>>
Empty == [id \in {} |-> id]
NoCommands(t) == {}
NoOverride(t,c,r) == FALSE
NoCheckpointOverride(t,c) == FALSE
Facts == [i \in {"Jeeves",Blue,Hedge,"SecondHedgeFund"} |-> [owner |-> Corp,side |-> Corp,recurring |-> 0]]
Native == INSTANCE Section1 WITH s <- wallet, CardData <- Facts, InitialState <- Empty,
 Commands <- NoCommands, CardOverride <- NoOverride, CheckpointOverrideAllowed <- NoCheckpointOverride

Card(id,zone) ==
 [card |-> CASE id=Jeeves -> "Jeeves" [] id=2 -> Blue [] id=3 -> Hedge [] OTHER -> "SecondHedgeFund",
  kind |-> IF id=Jeeves THEN "Asset" ELSE "Operation",form |-> "Card",
  side |-> Corp,placedBy |-> Corp,zone |-> zone,loc |-> zone,area |-> zone,
  face |-> IF zone="Play" THEN "Up" ELSE "NA",front |-> TRUE,
  server |-> "None",serverKind |-> "None",position |-> "None",host |-> 0,marks |-> {},
  installed |-> id=Jeeves,rezzed |-> id=Jeeves,agendaPoints |-> 0,virtual |-> FALSE,
  playCost |-> IF id=2 THEN 2 ELSE 5,playX |-> FALSE,
  subtypes |-> IF id=2 THEN {"Double","Transaction"} ELSE {"Transaction"}]
Cards == [i \in 1..4 |-> Card(i,CASE i=Jeeves -> "Play" [] i=2 -> "CorpHand" [] OTHER -> "CorpDeck")]
StartWallet ==
 Native!Mint([obj |-> Cards,past |-> Empty,next |-> 5,pendingTrash |-> {},checkpointDue |-> FALSE,
              started |-> TRUE,turn |-> Corp,used |-> {},event |-> "None",outcome |-> "Playing",
              clicks |-> [p \in SetupPlayers |-> IF p=Corp THEN 3 ELSE 0],
              spent |-> [p \in SetupPlayers |-> 0]],"Credit",2,Native!Pool(Corp),0,Corp,FALSE)
Init ==
 /\ wallet=StartWallet
 /\ playState=[stage |-> "Start",number |-> 1,action |-> Empty,play |-> Empty,
                deck |-> <<3,4>>,journal |-> <<>>,checkpoints |-> <<>>,award |-> 0,
                finished |-> <<>>,drawCount |-> 0]
PlayId == 10+playState.number
NestedPlayId == IF playState.number=1 THEN "BlueProcedure" ELSE "HedgeProcedure"
TargetCard == IF playState.number=1 THEN Blue ELSE Hedge
SelectedOperation ==
 CHOOSE i \in Native!CardsIn(wallet,"CorpHand") : wallet.obj[i].card=TargetCard
TargetVisible ==
 \E i \in Native!CardsIn(wallet,"CorpHand") : wallet.obj[i].card=TargetCard
AdditionalClicks == IF TargetCard=Blue THEN 1 ELSE 0
Clicks(mode,amount) == [player |-> Corp,amount |-> amount,mode |-> mode,announced |-> TRUE]
PaymentRow(id,occurrence,key,procedure,clicks,credits) ==
 [id |-> id,action |-> occurrence,key |-> key,procedure |-> procedure,
  clicks |-> clicks,credits |-> credits,turn |-> Turn.id]
Start ==
 /\ playState.stage="Start" /\ ~wallet.checkpointDue /\ TargetVisible
 /\ LET target == SelectedOperation
        action == NewAction5(playState.number,Corp,PlayKey)
        amount == TriggerCost[1].amount
        affordable == wallet.clicks[Corp]>=amount+AdditionalClicks /\
                      Native!Credits(wallet,Corp)>=wallet.obj[target].playCost
        payment == PaymentRow(10*action.id,action.id,action.key,0,amount,0)
    IN /\ BasicCardTarget5(Corp,"Play",wallet.obj[target].kind,"HQ",wallet.obj[target].installed)
       /\ ActionStart5(Turn,Corp,TRUE,TriggerCost,TRUE,affordable,
                         Len(playState.finished)=playState.number-1,action.id,PlayKey,action)
       /\ Native!DoClicks(Clicks("Spend",amount))
       /\ playState'=[playState EXCEPT !.stage="ActionCost",!.action=action,!.journal=Append(@,payment)]

OpenAndRunCheckpoint(payment) ==
 LET caller == [action |-> payment.action,procedure |-> payment.procedure,turn |-> payment.turn]
     event == [id |-> payment.id,tag |-> "CostPaid",caller |-> caller,transactionId |-> payment.id,complete |-> TRUE]
     site == [kind |-> "Cost",snapshotId |-> payment.id,caller |-> caller,eventId |-> event.id,
              inside |-> IF payment.procedure=0 THEN {payment.action} ELSE {payment.action,payment.procedure}]
     frame == NewCheckpoint103(payment.id,caller,site.snapshotId,site.inside)
 IN /\ wallet.checkpointDue
    /\ OpenCheckpointAtSite103(frame,payment.id,site,event,site.inside,
                               {playState.checkpoints[i] : i \in 1..Len(playState.checkpoints)})
    /\ Native!DoCheckpoint([readyForSection1Checks |-> TRUE,simultaneous |-> {}])
Latest == playState.journal[Len(playState.journal)]
ActionCostCheckpoint ==
 /\ playState.stage="ActionCost"
 /\ OpenAndRunCheckpoint(Latest)
 /\ playState'=[playState EXCEPT !.stage="CheckJeeves",!.checkpoints=Append(@,Latest.id)]
SpentWith(key) ==
 SeqSum([i \in 1..Len(playState.journal) |->
          LET row == playState.journal[i] IN IF row.key=key /\ row.turn=Turn.id THEN row.clicks ELSE 0])
CheckJeeves ==
 /\ playState.stage="CheckJeeves" /\ ~wallet.checkpointDue
 /\ LET trigger == Native!Active(wallet,Jeeves) /\ playState.award=0 /\ SpentWith(PlayKey)>=3
    IN /\ IF trigger THEN Native!DoClicks(Clicks("Gain",1)) ELSE UNCHANGED wallet
       /\ playState'=[playState EXCEPT !.stage="BeginPlay",!.award=IF trigger THEN 1 ELSE @]
BeginPlay ==
 /\ playState.stage="BeginPlay" /\ TargetVisible
 /\ LET effects == [playState.action EXCEPT !.status="Effects"]
        busy == [effects EXCEPT !.status="Nested",!.nested=NestedPlayId]
        frame == OpenPlay8(PlayId,SelectedOperation,Corp,effects.id)
        fresh == wallet.next
        nextFrame == [frame EXCEPT !.object=fresh,!.stage="8.6.7b",!.kind="Operation",
                                     !.subtypes=wallet.obj[frame.object].subtypes]
        nextObjects == [i \in (DOMAIN wallet.obj \ {frame.object}) \cup {fresh} |->
                          IF i=fresh THEN PlayedPlacementRow8(wallet.obj[frame.object],TRUE) ELSE wallet.obj[i]]
    IN /\ ActionEffectsBegin5(playState.action,effects,Latest.id=playState.checkpoints[Len(playState.checkpoints)])
       /\ ActionNestedBegin5(effects,busy,NestedPlayId)
       /\ BeginPlay8(frame,nextFrame,wallet.obj,nextObjects,fresh,DOMAIN wallet.past,TRUE)
       /\ wallet'=[Native!Remember(wallet,{frame.object}) EXCEPT !.obj=nextObjects,!.next=@+1]
       /\ playState'=[playState EXCEPT !.stage="PayPlay",!.action=busy,!.play=nextFrame]
PlayPayment ==
 /\ playState.stage="PayPlay" /\ ~wallet.checkpointDue
 /\ LET f == playState.play
        credits == wallet.obj[f.object].playCost
        clicks == AdditionalClicks
        pool == Native!CounterSet(wallet,"Credit",Native!Pool(Corp),0)
        selected == {i \in pool : Cardinality({j \in pool : j<i})<credits}
        payable == Native!SpendCreditsOK(wallet,Corp,selected,credits,{}) /\ wallet.clicks[Corp]>=clicks
        candidate == [Native!Remove(wallet,selected) EXCEPT !.clicks[Corp]=@-clicks,!.spent[Corp]=@+clicks]
        evidence == [announced |-> TRUE,full |-> payable,restrictionBefore |-> f.caller=playState.action.id,
          restrictionAfter |-> candidate.clicks[Corp]>=0,mandatoryPrevents |-> FALSE,staticPrevents |-> FALSE,
          additionalAccepted |-> TRUE,controlExceptions |-> {},procedureValid |-> payable]
        tx == 10*playState.action.id+1
        receipt == [id |-> tx,procedureId |-> f.id,object |-> f.object,allPaid |-> payable,
          basePart |-> PlayInherentPart8(wallet.obj[f.object],0),playCostIgnored |-> FALSE,
          paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [f EXCEPT !.stage="CostBarrier",!.transaction=tx,!.checkpointRequired=TRUE]
        action == playState.action
        row == PaymentRow(tx,IF DetachPlayCost THEN f.id ELSE f.caller,
                          IF DetachPlayCost THEN <<"PlayProcedure",Corp,"Play">> ELSE action.key,f.id,clicks,credits)
    IN /\ Native!DoPay([player |-> Corp,bundle |-> selected,candidate |-> candidate,evidence |-> evidence])
       /\ PayPlayStep8(f,paid,wallet.obj,receipt,FALSE,0,TRUE)
       /\ playState'=[playState EXCEPT !.stage="PlayCheckpoint",!.play=paid,!.journal=Append(@,row)]
PlayCheckpoint ==
 /\ playState.stage="PlayCheckpoint"
 /\ LET f == playState.play
        after == [f EXCEPT !.stage="8.6.7c"]
    IN /\ OpenAndRunCheckpoint(Latest)
       /\ DrainPlayCostBarrier8(f,after,Latest.id,Latest.id,TRUE)
       /\ playState'=[playState EXCEPT !.stage="Activate",!.play=after,!.checkpoints=Append(@,Latest.id)]
Activate ==
 /\ playState.stage="Activate" /\ ~wallet.checkpointDue
 /\ LET f == playState.play
        active == [f EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        ready == [met EXCEPT !.stage="8.6.7f"]
    IN /\ ActivatePlayedCard8(f,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,ready,100+f.id,TRUE)
       /\ playState'=[playState EXCEPT !.stage="Gain",!.play=ready]
 /\ UNCHANGED wallet
ResolveGain ==
 /\ playState.stage="Gain"
 /\ Native!DoGainCredits([player |-> Corp,amount |-> IF TargetCard=Blue THEN 5 ELSE 9])
 /\ playState'=[playState EXCEPT !.stage=IF TargetCard=Blue THEN "Draw" ELSE "Trash"]
ResolveDraw ==
 /\ playState.stage="Draw"
 /\ LET draw == Native!DrawView(playState.deck,2)
        first == Native!Relocate(wallet,draw.drawn[1],"CorpHand","HQ",TRUE,Corp)
        second == Native!Relocate(first.state,draw.drawn[2],"CorpHand","HQ",TRUE,Corp)
    IN /\ Len(draw.drawn)=2
       /\ wallet'=Native!Commit(wallet,second.state,"Draw")
       /\ playState'=[playState EXCEPT !.stage="Trash",!.deck=draw.remaining,!.drawCount=Len(draw.drawn)]
CleanAndReturn ==
 /\ playState.stage="Trash"
 /\ LET f == playState.play
        resolution == [playId |-> f.id,object |-> f.object,allPlayAbilitiesResolved |-> TRUE,
                        ownedTimingIds |-> {},returnedTimingIds |-> {},ownEndTriggersResolved |-> TRUE]
        beforeTrash == [f EXCEPT !.stage="8.6.7g"]
        cleanup == [playId |-> f.id,object |-> f.object,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
        trashed == [beforeTrash EXCEPT !.stage="8.6.7h"]
        resolved == [trashed EXCEPT !.stage="8.6.7i"]
        events == {[tag |-> "PlayResolved",object |-> f.object,kind |-> f.kind,actor |-> Corp,playId |-> f.id]}
        complete == [resolved EXCEPT !.stage="Complete",!.complete=TRUE]
        returned == [complete EXCEPT !.returned=TRUE]
        action == playState.action
        effects == [action EXCEPT !.status="Effects",!.nested="None"]
        done == [effects EXCEPT !.status="Complete"]
    IN /\ FinishPlayAbilities8(f,beforeTrash,resolution)
       /\ Native!DoTrash([object |-> f.object,allowed |-> TRUE])
       /\ FinishPlayCleanup8(beforeTrash,trashed,wallet.obj,FALSE,FALSE,cleanup,Empty,Empty,Empty)
       /\ MeetPlayResolvedConditions8(trashed,resolved,events)
       /\ CompletePlay8(resolved,complete)
       /\ ReturnPlayToCaller8(complete,returned,TRUE,action.id)
       /\ ActionNestedReturn5(action,effects,NestedPlayId,returned.id=PlayId /\returned.complete /\ returned.returned)
       /\ ActionComplete5(effects,done,TRUE)
       /\ playState'=[playState EXCEPT !.stage=IF playState.number=1 THEN "Start" ELSE "Done",
                         !.finished=Append(@,done),!.number=IF @=1 THEN 2 ELSE @,!.play=returned,!.action=done]
Next ==
 \/ Start \/ ActionCostCheckpoint \/ CheckJeeves \/ BeginPlay \/ PlayPayment \/ PlayCheckpoint
 \/ Activate \/ ResolveGain \/ ResolveDraw \/ CleanAndReturn
 \/ /\ playState.stage="Done" /\ UNCHANGED <<wallet,playState>>

ActionPaymentAttribution ==
 playState.stage="Done" =>
   /\ playState.journal = <<PaymentRow(10,1,PlayKey,0,1,0),PaymentRow(11,1,PlayKey,11,1,2),
                          PaymentRow(20,2,PlayKey,0,1,0),PaymentRow(21,2,PlayKey,12,0,5)>>
   /\ playState.checkpoints= <<10,11,20,21>>
   /\ playState.award=1 /\ wallet.clicks[Corp]=1 /\ wallet.spent[Corp]=3
   /\ Native!Credits(wallet,Corp)=9 /\ playState.drawCount=2 /\ playState.deck= <<>>
   /\ Len(playState.finished)=2 /\ AllSameActions5(<<playState.finished[1].key,playState.finished[2].key>>)
   /\ {wallet.obj[i].card : i \in Native!CardsIn(wallet,"CorpDiscard")}={Blue,Hedge}
Termination == <>(playState.stage="Done")
Spec == Init /\ [][Next]_<<wallet,playState>> /\ WF_<<wallet,playState>>(Next)
====
