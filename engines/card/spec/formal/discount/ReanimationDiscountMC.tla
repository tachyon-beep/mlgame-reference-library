---- MODULE ReanimationDiscountMC ----
EXTENDS Section10

CONSTANT RefreshDiscountAtRez
VARIABLE d
EmptyDiscountMap == [id \in {} |-> id]
Defender == "Corp"
Ritual == 1
Eli == 2
Hadrian == 3
Piranhas == 4
NonIce == 5
Played == 50
Installed == 51
SpentOperation == 52
RunnerTag == 53
BadPublicityCost == 54
BadPublicityEffect == 55
Printed ==
 [i \in 1..8 |->
   CASE i=Ritual -> [name |-> "reanimation_protocol",kind |-> "Operation",cost |-> 2,subtypes |-> {"Liability"},
                    sha |-> "0ba82116d7e26747570df8770fd9a8ef4691a88216af1a4f1bed56dd04529658"]
     [] i=Eli -> [name |-> "eli_1_0",kind |-> "Ice",cost |-> 3,subtypes |-> {"Barrier","Bioroid"},
                   sha |-> "ffba454320781678199fed7bd9a9d7d219130e60c069d5a698f3edb731e480f2"]
     [] i=Hadrian -> [name |-> "hadrians_wall",kind |-> "Ice",cost |-> 10,subtypes |-> {"Barrier"},
                       sha |-> "65637087d1fa7e89c54bb27e9cbf08503bc24c59180feeb9b2d0dfbc9b9b2adc"]
     [] i=Piranhas -> [name |-> "piranhas",kind |-> "Ice",cost |-> 5,subtypes |-> {"CodeGate","AP","Liability"},
                        sha |-> "4d6d6a28c644b595a889c4e262972ad146199e1b7b56d95f42737714dd11f3eb"]
     [] i=NonIce -> [name |-> "hedge_fund",kind |-> "Operation",cost |-> 5,subtypes |-> {},
                       sha |-> "34dbd6013ba498eaa4917792e48ab4400981d2846426f687764935d92ec9b8ce"]
     [] OTHER -> [name |-> "ice_wall",kind |-> "Ice",cost |-> 1,subtypes |-> {"Barrier"},
                    sha |-> "b04d412cb69399a030ca5c4b6295552c34f4bf9aecdc7694dfb180370d6249d3"]]
Server == "ExistingRemote"
Servers ==
 [name \in CentralServers4 \cup {Server} |-> [kind |-> IF name=Server THEN "Remote" ELSE "Central"]]
OldPositions == <<"Inner","Middle","Outer">>
NewPosition == "OuterNew"
Destination(position) ==
 [NoInstallDestination8 EXCEPT !.loc="Protecting",!.area="Protecting",!.server=Server,!.serverKind="Remote",!.position=position]
BaseLayout ==
 [orders |-> [name \in DOMAIN Servers |-> IF name=Server THEN OldPositions ELSE <<>>],
  slots |-> [p \in SetupRange(OldPositions) |->
      [server |-> Server,ice |-> 5+PositionIndex6(OldPositions,p),reservation |-> 0,retained |-> FALSE]],
  used |-> SetupRange(OldPositions)]
Row(i,zone) ==
 [card |-> i, kind |-> Printed[i].kind, sourceSHA |-> Printed[i].sha, form |-> "Card",side |-> Defender,
  zone |-> zone,loc |-> zone,face |-> "Down",installed |-> FALSE,rezzed |-> FALSE,
  host |-> 0,marks |-> {},area |-> "None",server |-> "None",serverKind |-> "None",position |-> "None",
  playCost |-> Printed[i].cost,playX |-> FALSE,installCost |-> 0,installX |-> FALSE,
  subtypes |-> Printed[i].subtypes]
Board(tagged) ==
 [i \in (1..8) \cup (IF tagged THEN {RunnerTag} ELSE {}) |->
    CASE i=RunnerTag -> [DamageCoreCounterRow104 EXCEPT !.zone="RunnerTags",!.kind="Tag"]
      [] i=Ritual -> Row(i,"CorpHand")
      [] i<=NonIce -> Row(i,"CorpDiscard")
      [] OTHER -> [WithCardLocation8(Row(i,"Play"),Destination(OldPositions[i-5])) EXCEPT !.installed=TRUE]]
Turn == [id |-> 3,owner |-> Defender,phase |-> "Action",formalBegun |-> TRUE,formalEnded |-> FALSE,
         begunCounts |-> [p \in SetupPlayers |-> IF p=Defender THEN 2 ELSE 1]]
PlayKey == BasicActionKey5(Defender,"Play")
ActionCaller == [kind |-> "Action",id |-> 1,turn |-> Turn.id]
PlayCaller == <<"Operation",10,Played,Printed[Ritual].sha>>
Overlay(objects,id,row) == [i \in DOMAIN objects \cup {id} |-> IF i=id THEN row ELSE objects[i]]
Remove(objects,ids) == [i \in DOMAIN objects \ ids |-> objects[i]]

DiscountInit ==
 \E start \in {4,5}:
 \E tagged \in BOOLEAN:
  d=[stage |-> "Action",initial |-> start,credits |-> start,clicks |-> 3,tagged |-> tagged,
     objects |-> Board(tagged),used |-> DOMAIN Board(tagged),layout |-> BaseLayout,
     action |-> <<>>,play |-> <<>>,install |-> <<>>,rez |-> <<>>,split |-> EmptyDiscountMap,
     target |-> 0,installPayment |-> EmptyDiscountMap,rezPayment |-> EmptyDiscountMap,
     operationPaid |-> FALSE,rezDecision |-> "None",reveal |-> EmptyDiscountMap,rezEvents |-> {}]

StartPlayAction ==
 /\ d.stage="Action"
 /\ LET clicks == BasicAction5(Defender,"Play").clicks
        a == NewAction5(1,Defender,PlayKey)
    IN /\ d.clicks>=clicks /\ d.objects[Ritual].zone="CorpHand"
       /\ BasicCardTarget5(Defender,"Play",d.objects[Ritual].kind,"HQ",FALSE)
       /\ ActionStart5(Turn,Defender,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,a.id,PlayKey,a)
       /\ d'=[d EXCEPT !.stage="PayPlay",!.clicks=@-clicks,!.action=a]
PayOperation ==
 /\ d.stage="PayPlay"
 /\ LET a == [d.action EXCEPT !.status="Effects"]
        f == OpenPlay8(10,Ritual,Defender,ActionCaller)
        objects == Overlay(Remove(d.objects,{Ritual}),Played,PlayedPlacementRow8(d.objects[Ritual],TRUE))
        begun == [f EXCEPT !.object=Played,!.stage="8.6.7b",!.kind="Operation",!.subtypes=Printed[Ritual].subtypes]
        part == PlayInherentPart8(objects[Played],0)
        tx == [id |-> 11,procedureId |-> f.id,object |-> Played, allPaid |-> d.credits>=part.amount,
               basePart |-> part,playCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [begun EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=TRUE]
    IN /\ ActionEffectsBegin5(d.action,a,TRUE)
       /\ BeginPlay8(f,begun,d.objects,objects,Played,d.used,TRUE)
       /\ part.exists /\ part.amount=2 /\ PayPlayStep8(begun,paid,objects,tx,FALSE,0,TRUE)
       /\ d'=[d EXCEPT !.stage="Activate",!.credits=@-part.amount,!.action=a,!.play=paid,
                        !.objects=objects,!.used=@ \cup {Played},!.operationPaid=TRUE]
ActivateOperation ==
 /\ d.stage="Activate"
 /\ LET p == d.play
        drained == [p EXCEPT !.stage="8.6.7c"]
        active == [drained EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        open == [met EXCEPT !.stage="8.6.7f"]
    IN /\ DrainPlayCostBarrier8(p,drained,11,12,TRUE)
       /\ ActivatePlayedCard8(drained,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,open,13,TRUE)
       /\ d'=[d EXCEPT !.play=open,!.stage="ChooseIce"]
EffectActive ==
 /\ Played \in DOMAIN d.objects /\ d.objects[Played].sourceSHA=Printed[Ritual].sha
 /\ d.play.id=10 /\ d.play.stage="8.6.7f" /\ d.play.object=Played
 /\ PlayEffectiveCardActivity8(d.play,Played,d.objects[Played],FALSE)
IceMenu ==
 {id \in DOMAIN d.objects :
    d.objects[id].form="Card" /\ d.objects[id].side=Defender /\ d.objects[id].zone="CorpDiscard" /\
    d.objects[id].kind="Ice" /\ ~d.objects[id].installed}
StageIce ==
 /\ d.stage="ChooseIce" /\ EffectActive
 /\ \E target \in IceMenu:
   LET f == OpenInstall8(20,target,Defender,"Down",PlayCaller,"Normal")
       staged == [f EXCEPT !.object=Installed,!.stage="8.5.16b"]
       objects == Overlay(Remove(d.objects,{target}),Installed,InstallStagingRow8(d.objects[target],"Down",TRUE))
   IN /\ BeginInstall8(f,staged,d.objects,objects,Installed,d.used,TRUE,FALSE,TRUE)
      /\ d'=[d EXCEPT !.stage="Destination",!.target=target,!.objects=objects,!.used=@ \cup {Installed},!.install=staged]
ChooseDestination ==
 /\ d.stage="Destination"
 /\ LET f == d.install
        destination == Destination(NewPosition)
        declared == [f EXCEPT !.destination=destination,!.stage="8.5.16c"]
        after == [d.layout EXCEPT !.orders[Server]=Append(@,NewPosition),
                  !.slots=Overlay(@,NewPosition,[server |-> Server,ice |-> 0,reservation |-> f.id,retained |-> FALSE]),
                  !.used=@ \cup {NewPosition}]
    IN /\ DeclareInstallDestination8(f,declared,d.objects,destination,FALSE,Servers,DOMAIN Servers,FALSE,TRUE,{},{})
       /\ DeclareInstallIcePosition8(f,declared,d.layout,after,Len(d.layout.orders[Server]),"Outermost","None",EmptyDiscountMap)
       /\ d'=[d EXCEPT !.stage="LikeTrash",!.layout=after,!.install=declared]
KeepExistingIce ==
 /\ d.stage="LikeTrash"
 /\ LET f == d.install
        due == [f EXCEPT !.stage="8.5.16d"]
    IN /\ FinishInstallLikeTrash8(f,due,d.objects,{},{},
                  [id \in DOMAIN d.objects |-> d.objects[id].kind],
                  [id \in DOMAIN d.objects |-> Defender],LAMBDA x:0,TRUE)
       /\ d'=[d EXCEPT !.stage="DeclareSplit",!.install=due]

Discount == 10
InstallBase == InstallInherentPart8(d.objects[Installed],"Down",d.objects,d.install.destination,0)
CreditInstall(n) == ModifiedCost(InstallBase.amount,<<>>,<<n>>)
PayableSplits == {n \in 0..Discount : CreditInstall(n)<=d.credits}
DeclareSplit ==
 /\ d.stage="DeclareSplit" /\ EffectActive
 /\ d.install.stage="8.5.16d"
 /\ \E n \in PayableSplits:
    d'=[d EXCEPT !.stage="PayInstall",
                !.split=[source |-> d.play.object, sourceSHA |-> Printed[Ritual].sha, procedure |-> d.install.id,
                         object |-> Installed, install |-> n,rez |-> Discount-n,declaredAt |-> d.install.stage]]
PayInstallation ==
 /\ d.stage="PayInstall" /\ d.split.procedure=d.install.id
 /\ LET f == d.install
        amount == CreditInstall(d.split.install)
        tx == [id |-> 21,procedureId |-> f.id,object |-> Installed,allPaid |-> d.credits>=amount,
               basePart |-> InstallBase,installCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE,
               announced |-> TRUE,actualAmount |-> amount,split |-> d.split]
        paid == [f EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=TRUE]
    IN /\ PayInstallStep8(f,paid,d.objects,tx,0,TRUE)
       /\ d'=[d EXCEPT !.stage="InstallCheckpoint",!.credits=@-amount,!.install=paid,!.installPayment=tx]
PlaceIce ==
 /\ d.stage="InstallCheckpoint"
 /\ LET f == d.install
        cleared == [f EXCEPT !.stage="8.5.16e"]
        placed == [cleared EXCEPT !.stage="8.5.16f"]
        complete == [placed EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
        started == [complete EXCEPT !.rezStarted=TRUE]
        child == OpenRez8(30,Installed,<<"InstallAndRez",f.id>>)
        objects == [d.objects EXCEPT ![Installed]=[WithCardLocation8(@,f.destination) EXCEPT !.installed=TRUE]]
        layout == [d.layout EXCEPT !.slots[NewPosition].ice=Installed,!.slots[NewPosition].reservation=0]
    IN /\ DrainInstallCostBarrier8(f,cleared,21,22,TRUE)
       /\ InstallAtDestination8(cleared,placed,d.objects,objects,Servers,Servers,DOMAIN Servers,{},TRUE)
       /\ OccupyInstallIcePosition8(cleared,placed,d.layout,layout,TRUE)
       /\ FinishInstall8(placed,complete,objects,{InstallBeginEvent8(placed)})
       /\ StartInstallRez8(complete,started,[kind |-> "Rez", object |-> Installed,caller |-> child.caller])
       /\ d'=[d EXCEPT !.stage="RezChoice",!.objects=objects,!.layout=layout,!.install=started,!.rez=child]
RezAmount ==
 ModifiedCost(Printed[d.target].cost,<<>>,<<IF RefreshDiscountAtRez THEN Discount ELSE d.split.rez>>)
RezMenu ==
 IF d.credits<RezAmount THEN {"CannotPay"}
 ELSE IF d.target=Piranhas THEN {"TakeBadPublicity","DeclineAdditional"} \cup
                                (IF MovableTagIds105(d.objects)#{} THEN {"RemoveTag"} ELSE {})
 ELSE {"Pay"}
ExpectedAffordable ==
 IF d.target=Hadrian THEN d.initial=5 /\ d.split.install<=3
 ELSE IF d.target=Eli THEN d.split.install<=7+(d.initial-2)
 ELSE d.split.install<=5+(d.initial-2)
ExpectedMenu ==
 IF ~ExpectedAffordable THEN {"CannotPay"}
 ELSE IF d.target=Piranhas THEN {"TakeBadPublicity","DeclineAdditional"} \cup (IF d.tagged THEN {"RemoveTag"} ELSE {})
 ELSE {"Pay"}
RezPermission ==
 EffectActive /\ d.install.complete /\ d.install.rezStarted /\ d.install.object=d.rez.object /\
 d.rez.caller= <<"InstallAndRez",d.install.id>> /\ d.split.procedure=d.install.id /\ d.split.object=d.rez.object

PayOrDeclineRez ==
 /\ d.stage="RezChoice"
 /\ \E choice \in RezMenu:
    LET f == d.rez
        pay == choice \in {"Pay","TakeBadPublicity","RemoveTag"}
        amount == IF pay THEN RezAmount ELSE 0
        tags == IF choice="RemoveTag" THEN {RunnerTag} ELSE {}
        removed == Remove(d.objects,tags)
        additions == [id \in (IF choice="TakeBadPublicity" THEN {BadPublicityCost} ELSE {}) |-> BadPublicityCounterRow106]
        objects == ReplacementOverlay99(removed,additions)
        after == IF pay THEN [f EXCEPT !.stage="CostCheckpoint",!.transaction=31]
                 ELSE [f EXCEPT !.stage="Complete",!.complete=TRUE,!.result="NotRezzed"]
        payment == [transaction |-> IF pay THEN 31 ELSE 0, source |-> d.play.object, link |-> f.caller,
                    object |-> Installed, split |-> d.split, amount |-> amount, announced |-> pay, choice |-> choice]
    IN /\ IF pay THEN
             /\ PayRez8(f,after,d.objects,[route |-> "CardEffect",effectAuthorizes |-> RezPermission],d.credits>=amount,31)
             /\ BankSpendReturn4(d.objects,removed,tags,tags \subseteq MovableTagIds105(d.objects))
             /\ BankMintProjection4(removed,objects,additions,Cardinality(DOMAIN additions),"BadPublicity",d.used,
                                     [kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
          ELSE CancelRez8(f,after,choice \in {"CannotPay","DeclineAdditional"},{})
       /\ d'=[d EXCEPT !.stage=IF pay THEN "RezCheckpoint" ELSE "Verify",!.credits=@-amount,
                        !.objects=objects,!.used=@ \cup DOMAIN additions,!.rez=after,!.rezPayment=payment,!.rezDecision=choice]
FinishRez ==
 /\ d.stage="RezCheckpoint"
 /\ LET f == d.rez
        ready == [f EXCEPT !.stage="TurnFaceUp"]
        done == [ready EXCEPT !.stage="Complete",!.complete=TRUE,!.result="Rezzed"]
        objects == [d.objects EXCEPT ![Installed].face="Up",![Installed].rezzed=TRUE]
        events == {[tag |-> "Rez",object |-> Installed,rezId |-> f.id]}
    IN /\ DrainRezCostCheckpoint8(f,ready,31,TRUE)
       /\ FinishRez8(ready,done,d.objects,objects,RezPermission,events)
       /\ d'=[d EXCEPT !.stage="Verify",!.objects=objects,!.rez=done,!.rezEvents=events]
VerifyAndReturn ==
 /\ d.stage="Verify"
 /\ LET child == [d.rez EXCEPT !.returned=TRUE]
        parent == [d.install EXCEPT !.rezProcessed=TRUE,!.rezPerformed=child.result="Rezzed"]
        receipt == [performed |-> ~parent.rezPerformed, object |-> Installed,afterInstallation |-> TRUE]
        checked == [parent EXCEPT !.verificationDone=TRUE]
        returned == [checked EXCEPT !.returned=TRUE]
    IN /\ ReturnRez8(d.rez,child,TRUE,<<"InstallAndRez",d.install.id>>)
       /\ FinishInstallRez8(d.install,parent,child)
       /\ VerifyInstalledCard8(parent,checked,FALSE,FALSE,receipt)
       /\ ReturnInstallToCaller8(checked,returned,TRUE,PlayCaller)
       /\ d'=[d EXCEPT !.stage="Consequence",!.rez=child,!.install=returned,!.reveal=receipt]
ApplyConsequence ==
 /\ d.stage="Consequence" /\ d.install.returned
 /\ LET due == d.install.rezPerformed /\ "Liability" \notin d.objects[Installed].subtypes
        added == [id \in (IF due THEN {BadPublicityEffect} ELSE {}) |-> BadPublicityCounterRow106]
        objects == ReplacementOverlay99(d.objects,added)
    IN /\ BankMintProjection4(d.objects,objects,added,Cardinality(DOMAIN added),"BadPublicity",d.used,
                               [kind |-> "Zone",zone |-> "Bank"],TRUE,TRUE)
       /\ d'=[d EXCEPT !.stage="Cleanup",!.objects=objects,!.used=@ \cup DOMAIN added]
FinishOperation ==
 /\ d.stage="Cleanup"
 /\ LET p == d.play
        beforeTrash == [p EXCEPT !.stage="8.6.7g"]
        object == [d.objects[Played] EXCEPT !.zone="CorpDiscard",!.loc="CorpDiscard",!.area="None"]
        objects == Overlay(Remove(d.objects,{Played}),SpentOperation,object)
        receipt == [playId |-> p.id,object |-> Played,allPlayAbilitiesResolved |-> d.install.returned,
                    ownedTimingIds |-> {20,30},returnedTimingIds |-> {d.install.id,d.rez.id},ownEndTriggersResolved |-> TRUE]
        cleanup == [playId |-> p.id,object |-> Played,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
        cleared == [beforeTrash EXCEPT !.stage="8.6.7h"]
        met == [cleared EXCEPT !.stage="8.6.7i"]
        completed == [met EXCEPT !.complete=TRUE,!.stage="Complete"]
        returned == [completed EXCEPT !.returned=TRUE]
        a == [d.action EXCEPT !.status="Complete"]
        events == {[tag |-> "PlayResolved",object |-> Played,kind |-> "Operation",actor |-> Defender,playId |-> p.id]}
    IN /\ FinishPlayAbilities8(p,beforeTrash,receipt)
       /\ CardBatchTransfer8(d.objects,objects,{Played},[i \in {Played} |-> SpentOperation],d.used,
                               "CorpDiscard","Up",[i \in {Played} |-> "CorpDiscard"])
       /\ FinishPlayCleanup8(beforeTrash,cleared,d.objects,FALSE,FALSE,cleanup,EmptyDiscountMap,EmptyDiscountMap,EmptyDiscountMap)
       /\ MeetPlayResolvedConditions8(cleared,met,events)
       /\ CompletePlay8(met,completed) /\ ReturnPlayToCaller8(completed,returned,TRUE,ActionCaller)
       /\ ActionComplete5(d.action,a,returned.returned)
       /\ d'=[d EXCEPT !.stage="Done",!.objects=objects,!.used=@ \cup {SpentOperation},!.play=returned,!.action=a]

DiscountNext ==
 \/ StartPlayAction \/ PayOperation \/ ActivateOperation \/ StageIce \/ ChooseDestination \/ KeepExistingIce
 \/ DeclareSplit \/ PayInstallation \/ PlaceIce \/ PayOrDeclineRez \/ FinishRez \/ VerifyAndReturn
 \/ ApplyConsequence \/ FinishOperation \/ (d.stage="Done" /\ UNCHANGED d)
DiscountIntegrity ==
 /\ (d.stage="ChooseIce" => IceMenu={Eli,Hadrian,Piranhas})
 /\ (d.stage="DeclareSplit" => InstallBase.amount=3 /\ PayableSplits=(IF d.initial=4 THEN 1..10 ELSE 0..10))
 /\ (d.split#EmptyDiscountMap =>
       /\ d.split.install \in 0..10 /\ d.split.rez \in 0..10 /\ d.split.install+d.split.rez=10
       /\ d.split.procedure=d.install.id /\ d.split.object=Installed /\ d.split.source=Played
       /\ d.split.sourceSHA=Printed[Ritual].sha /\ d.split.declaredAt="8.5.16d")
 /\ (d.installPayment#EmptyDiscountMap =>
       /\ d.installPayment.announced /\ d.installPayment.split=d.split
       /\ d.installPayment.actualAmount=(IF d.split.install<3 THEN 3-d.split.install ELSE 0))
 /\ (d.stage="RezChoice" => RezMenu=ExpectedMenu)
 /\ (d.rezPayment#EmptyDiscountMap =>
       /\ d.rezPayment.choice \in ExpectedMenu
       /\ d.rezPayment.announced=(d.rezDecision \notin {"CannotPay","DeclineAdditional"})
       /\ d.rezPayment.split=d.split /\ d.rezPayment.link= <<"InstallAndRez",d.install.id>>
       /\ d.rezPayment.amount=(IF d.rezPayment.announced /\ Printed[d.target].cost>d.split.rez
                               THEN Printed[d.target].cost-d.split.rez ELSE 0))
 /\ d.credits=d.initial-(IF d.operationPaid THEN 2 ELSE 0)
       -(IF d.installPayment#EmptyDiscountMap THEN d.installPayment.actualAmount ELSE 0)
       -(IF d.rezPayment#EmptyDiscountMap THEN d.rezPayment.amount ELSE 0)
 /\ d.credits>=0
 /\ (d.stage="Done" =>
       /\ d.play.returned /\ d.install.returned /\ d.rez.returned
       /\ d.reveal.performed=~d.install.rezPerformed
       /\ d.objects[Installed].rezzed=d.install.rezPerformed
       /\ d.layout.slots[NewPosition].ice=Installed
       /\ TagQuantity105(d.objects)=(IF d.tagged /\ d.rezDecision#"RemoveTag" THEN 1 ELSE 0)
       /\ BadPublicityQuantity106(d.objects)=
              (IF d.rezDecision="TakeBadPublicity" \/ (d.target#Piranhas /\ d.install.rezPerformed) THEN 1 ELSE 0))
====
