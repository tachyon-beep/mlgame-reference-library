------------------------- MODULE InstallVerificationMC ------------------------
EXTENDS Section10, TLC

CONSTANT RevealWithoutNeed
VARIABLES fixture, install
vars == <<fixture,install>>
Cases == {"TypeOnly","ServerLimit","TextHidden","TextObserved","ObDeclined"}
IsRoot == fixture \in {"TypeOnly","ServerLimit"}
FromArchive == fixture="TextObserved"
IsOb == fixture="ObDeclined"

Facts(card) ==
    CASE card="manegarm_skunkworks" -> [title |-> "Manegarm Skunkworks",kind |-> "Upgrade",rez |-> 2,subtypes |-> {}]
      [] card="offworld_office" -> [title |-> "Offworld Office",kind |-> "Agenda",rez |-> 0,subtypes |-> {"Expansion"}]
      [] card="crisium_grid" -> [title |-> "Crisium Grid",kind |-> "Upgrade",rez |-> 3,subtypes |-> {"Region"}]
      [] card="archer" -> [title |-> "Archer",kind |-> "Ice",rez |-> 4,subtypes |-> {"Sentry","Destroyer"}, additionalRezCost |-> "ForfeitAgenda"]
      [] card="hakarl_1_0" -> [title |-> "Hakarl 1.0",kind |-> "Ice",rez |-> 5,subtypes |-> {"Barrier","Bioroid","AP"}]
Card == IF IsRoot THEN "manegarm_skunkworks" ELSE "archer"
Old == 1
Installed == 101
Server == IF IsRoot THEN "Remote1" ELSE "HQ"
Position == "Outer"
Caller == IF IsRoot THEN <<"BasicInstall",1>> ELSE <<"InstallInstruction",1>>
Empty == [id \in {} |-> id]
ZoneBefore == IF IsRoot THEN "CorpHand" ELSE IF FromArchive THEN "CorpDiscard" ELSE "CorpDeck"

Row(card,zone,face,placed,area,server) ==
    [form |-> "Card", side |-> "Corp", card |-> card, zone |-> zone, kind |-> Facts(card).kind,
     loc |-> IF placed THEN area ELSE zone, area |-> area, host |-> 0, server |-> server,
     serverKind |-> IF placed THEN "Remote" ELSE "None", position |-> "None",
     face |-> face, installed |-> placed, rezzed |-> placed /\ face="Up",
     marks |-> {}, subtypes |-> Facts(card).subtypes, installX |-> FALSE, installCost |-> 0]
PriorObjects ==
    IF IsRoot THEN 2 :> (IF fixture="TypeOnly" THEN Row("offworld_office","Play","Down",TRUE,"Root",Server)
                       ELSE Row("crisium_grid","Play","Up",TRUE,"Root",Server))
    ELSE IF IsOb THEN 3 :> Row("offworld_office","CorpScore","Up",FALSE,"None","None")
         ELSE Empty
InitialObjects ==
    PriorObjects @@ (Old :> Row(Card,ZoneBefore,IF FromArchive THEN "Up" ELSE "Down",FALSE,"None","None"))
Servers == [s \in CentralServers4 \cup {Server} |-> [kind |-> IF s="Remote1" THEN "Remote" ELSE "Central"]]
InitialLayout == [orders |-> [s \in DOMAIN Servers |-> <<>>], slots |-> Empty, used |-> {}]
Destination ==
    [NoInstallDestination8 EXCEPT !.loc=IF IsRoot THEN "RemoteRoot" ELSE "ProtectingIce",
         !.area=IF IsRoot THEN "Root" ELSE "Protecting", !.server=Server, !.serverKind=Servers[Server].kind,
         !.position=IF IsRoot THEN "None" ELSE Position]
Turn == [OpenTurn5("Corp",1,[p \in SetupPlayers |-> 0]) EXCEPT !.phase="Action", !.formalBegun=TRUE, !.begunCounts["Corp"]=1]

VerificationInit ==
    /\ fixture \in Cases
    /\ install=[stage |-> "Origin", objects |-> InitialObjects, layout |-> InitialLayout,
                 clicks |-> 1, credits |-> 5, action |-> <<>>, frame |-> <<>>, rez |-> <<>>,
                 trigger |-> IF IsRoot THEN <<>> ELSE [tag |-> "Trash",source |-> "hakarl_1_0",
                     printedRez |-> Facts("hakarl_1_0").rez, rezzed |-> TRUE, duringInstall |-> FALSE],
                 evidence |-> <<>>, proof |-> <<>>, paidCheckpoint |-> FALSE]

CurrentFact(objects,id,grants,snapshot) ==
    CardIdentityFact102(id,objects,[object \in DOMAIN objects |-> "Corp"],grants,snapshot)
OriginFacts == "OriginSlot" :> CurrentFact(install.objects,Old,Empty,1)
SourceSeen == "OriginSlot" \in DOMAIN PlayerInformationView102(OriginFacts,"Runner",1)
Observed(fact,view,snapshot) ==
    Append(install.evidence,[tag |-> "AuthoritativeObservation", player |-> "Runner",
           fact |-> fact, value |-> view[fact], snapshot |-> snapshot])
ObserveOrigin ==
    LET observed == IF SourceSeen THEN Observed("OriginSlot",PlayerInformationView102(OriginFacts,"Runner",1),1)
                    ELSE install.evidence
    IN /\ (SourceSeen => ObserveCurrentInformation102(install.evidence,observed,OriginFacts,"OriginSlot","Runner",1))
       /\ install'=[install EXCEPT !.stage="Initiate", !.evidence=observed]

TriggerAllows ==
    IF IsRoot THEN BasicCardTarget5("Corp","Install",install.objects[Old].kind,"HQ",FALSE)
    ELSE /\ install.trigger.tag="Trash" /\ install.trigger.rezzed /\ ~install.trigger.duringInstall
         /\ Facts(install.objects[Old].card).rez=install.trigger.printedRez-1
Initiate ==
    LET key == BasicActionKey5("Corp","Install")
        a == NewAction5(1,"Corp",key)
    IN /\ TriggerAllows
       /\ IF IsRoot THEN
            /\ install.clicks>=BasicAction5("Corp","Install").clicks
            /\ ActionStart5(Turn,"Corp",TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,key,a)
            /\ install'=[install EXCEPT !.clicks=@-1, !.action=a, !.stage="ActionCostCheckpoint"]
          ELSE install'=[install EXCEPT !.stage="Stage"]
ActionCost ==
    LET resolved == [install.action EXCEPT !.status="Effects"]
    IN /\ ActionEffectsBegin5(install.action,resolved,TRUE)
       /\ install'=[install EXCEPT !.action=resolved, !.stage="Stage"]

StageCard ==
    LET f == OpenInstall8(10,Old,"Corp","Down",Caller,IF IsOb THEN "Normal" ELSE "None")
        g == [f EXCEPT !.object=Installed, !.stage="8.5.16b"]
        staged == InstallStagingRow8(install.objects[Old],"Down",TRUE)
        objects == PriorObjects @@ (Installed :> staged)
    IN /\ BeginInstall8(f,g,install.objects,objects,Installed,DOMAIN install.objects,TRUE,FALSE,TRUE)
       /\ install'=[install EXCEPT !.frame=g, !.objects=objects, !.stage="Declare"]
Declare ==
    LET f == install.frame
        g == [f EXCEPT !.destination=Destination, !.stage="8.5.16c"]
        layout == IF IsRoot THEN install.layout ELSE
                 [install.layout EXCEPT !.orders[Server]= <<Position>>,
                   !.slots=Position :> [server |-> Server,ice |-> 0,reservation |-> f.id,retained |-> FALSE],
                   !.used={Position}]
    IN /\ DeclareInstallDestination8(f,g,install.objects,Destination,FALSE,Servers,DOMAIN Servers,FALSE,TRUE,DOMAIN Servers,{})
       /\ IF IsRoot THEN TRUE ELSE DeclareInstallIcePosition8(f,g,install.layout,layout,0,"Outermost","None",Empty)
       /\ install'=[install EXCEPT !.frame=g, !.layout=layout, !.stage="PayInstall"]
PayInstall ==
    LET f == install.frame
        before == [f EXCEPT !.stage="8.5.16d"]
        base == InstallInherentPart8(install.objects[f.object],f.face,install.objects,f.destination,0)
        paid == base.exists /\ ~IsOb
        tx == [id |-> 20,procedureId |-> f.id,object |-> f.object,allPaid |-> TRUE,
               basePart |-> base,installCostIgnored |-> IsOb,paidSomething |-> paid,checkpointRequired |-> paid]
        barrier == [before EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=paid]
    IN /\ FinishInstallLikeTrash8(f,before,install.objects,{},{},
              [id \in DOMAIN install.objects |-> install.objects[id].kind],
              [id \in DOMAIN install.objects |-> "Corp"],LAMBDA ids : 0,TRUE)
       /\ install.credits>=base.amount
       /\ PayInstallStep8(before,barrier,install.objects,tx,0,TRUE)
       /\ install'=[install EXCEPT !.frame=barrier, !.stage="InstallBarrier",
                            !.credits=@-(IF paid THEN base.amount ELSE 0)]
InstallBarrier ==
    LET f == install.frame
        next == [f EXCEPT !.stage="8.5.16e"]
    IN /\ DrainInstallCostBarrier8(f,next,f.transaction,IF f.checkpointRequired THEN 21 ELSE 0,TRUE)
       /\ install'=[install EXCEPT !.frame=next, !.paidCheckpoint=f.checkpointRequired, !.stage="Place"]
Place ==
    LET f == install.frame
        placed == [f EXCEPT !.stage="8.5.16f"]
        complete == [placed EXCEPT !.stage="Complete", !.complete=TRUE, !.installedOccurred=TRUE]
        objects == [install.objects EXCEPT ![Installed]=[WithCardLocation8(@,Destination) EXCEPT !.installed=TRUE]]
        layout == IF IsRoot THEN install.layout ELSE [install.layout EXCEPT !.slots[Position].ice=Installed,
                                                                       !.slots[Position].reservation=0]
    IN /\ ServerRootLimits4(objects,Empty,Server)
       /\ InstallAtDestination8(f,placed,install.objects,objects,Servers,Servers,DOMAIN Servers,{},TRUE)
       /\ IF IsRoot THEN TRUE ELSE OccupyInstallIcePosition8(f,placed,install.layout,layout,TRUE)
       /\ FinishInstall8(placed,complete,objects,{InstallBeginEvent8(placed)})
       /\ install'=[install EXCEPT !.frame=complete, !.objects=objects, !.layout=layout,
                            !.stage=IF IsOb THEN "DeclineRez" ELSE "Verify"]
DeclineObRez ==
    LET f == install.frame
        caller == <<"InstallAndRez",f.id>>
        opened == OpenRez8(30,f.object,caller)
        started == [f EXCEPT !.rezStarted=TRUE]
        cancelled == [opened EXCEPT !.complete=TRUE, !.result="NotRezzed", !.stage="Complete"]
        returned == [cancelled EXCEPT !.returned=TRUE]
        done == [started EXCEPT !.rezProcessed=TRUE]
    IN /\ Facts(install.objects[f.object].card).additionalRezCost="ForfeitAgenda"
       /\ ScoreAreaCount4(install.objects,"Corp")=1
       /\ InstallAndRezChoiceAllowed8("Normal",TRUE,TRUE,TRUE)
       /\ StartInstallRez8(f,started,[kind |-> "Rez",object |-> f.object,caller |-> caller])
       /\ CancelRez8(opened,cancelled,TRUE,{}) /\ ReturnRez8(cancelled,returned,TRUE,caller)
       /\ FinishInstallRez8(started,done,returned)
       /\ install'=[install EXCEPT !.frame=done, !.rez=returned, !.stage="Verify"]

OtherwiseVerified ==
    \E i \in 1..Len(install.evidence) :
        LET evidence == install.evidence[i] IN
        /\ evidence.player="Runner" /\ evidence.fact="OriginSlot" /\ evidence.snapshot=1
        /\ evidence.value=install.objects[Installed].card
HasTextRequirement == ~IsRoot
NeedsVerificationReveal ==
    InstallRevealRequired8(HasTextRequirement,OtherwiseVerified,IsOb /\ ~install.frame.rezPerformed)
RevealReceipt(performed) == [performed |-> performed,object |-> Installed,afterInstallation |-> TRUE]
VerifiedFrame == [install.frame EXCEPT !.verificationDone=TRUE]
DecideVerification ==
    LET show == NeedsVerificationReveal \/ (RevealWithoutNeed /\ IsRoot)
    IN /\ VerifyInstalledCard8(install.frame,VerifiedFrame,HasTextRequirement,OtherwiseVerified,RevealReceipt(show))
       /\ install'=[install EXCEPT !.stage=IF show THEN "Show" ELSE "Return",
                         !.frame=IF show THEN @ ELSE VerifiedFrame,
                         !.proof=IF show THEN @ ELSE RevealReceipt(FALSE)]
PublicHandle == IF IsRoot THEN <<"Root",Server,2>> ELSE <<"Protecting",Server,1>>
CurrentInstallFacts ==
    LET o == install.objects[Installed]
        live == IF install.stage="Show"
                THEN 40 :> [object |-> Installed,zone |-> o.zone,loc |-> o.loc,viewers |-> SetupPlayers]
                ELSE Empty
    IN PublicHandle :> CurrentFact(install.objects,Installed,live,2)
RunnerCurrentView == PlayerInformationView102(CurrentInstallFacts,"Runner",2)
ShowFront ==
    LET observed == Observed(PublicHandle,RunnerCurrentView,2)
    IN /\ VerifyInstalledCard8(install.frame,VerifiedFrame,HasTextRequirement,OtherwiseVerified,RevealReceipt(TRUE))
       /\ ObserveCurrentInformation102(install.evidence,observed,CurrentInstallFacts,PublicHandle,"Runner",2)
       /\ install'=[install EXCEPT !.stage="Return", !.frame=VerifiedFrame,
                           !.proof=RevealReceipt(TRUE), !.evidence=observed]
Return ==
    LET f == [install.frame EXCEPT !.returned=TRUE]
        a == IF IsRoot THEN [install.action EXCEPT !.status="Complete"] ELSE <<>>
    IN /\ ReturnInstallToCaller8(install.frame,f,TRUE,Caller)
       /\ IF IsRoot THEN ActionComplete5(install.action,a,TRUE) ELSE TRUE
       /\ install'=[install EXCEPT !.frame=f, !.action=a, !.stage="Done"]

Advance ==
    /\ UNCHANGED fixture
    /\ CASE install.stage="Origin" -> ObserveOrigin
         [] install.stage="Initiate" -> Initiate
         [] install.stage="ActionCostCheckpoint" -> ActionCost
         [] install.stage="Stage" -> StageCard
         [] install.stage="Declare" -> Declare
         [] install.stage="PayInstall" -> PayInstall
         [] install.stage="InstallBarrier" -> InstallBarrier
         [] install.stage="Place" -> Place
         [] install.stage="DeclineRez" -> DeclineObRez
         [] install.stage="Verify" -> DecideVerification
         [] install.stage="Show" -> ShowFront
         [] install.stage="Return" -> Return
         [] OTHER -> FALSE
Next == Advance \/ (install.stage="Done" /\ UNCHANGED vars)
VerificationSpec == VerificationInit /\ [][Next]_vars /\ WF_vars(Advance)
AllReturned == <>(install.stage="Done")

ShouldShow == fixture \in {"TextHidden","ObDeclined"}
RecordedInstallShow ==
    \E i \in 1..Len(install.evidence) :
           install.evidence[i].snapshot=2 /\ install.evidence[i].fact=PublicHandle

VerificationObservation ==
    /\ IF install.stage="Initiate" THEN SourceSeen=FromArchive ELSE TRUE
    /\ IF install.stage="Verify" THEN
            /\ OtherwiseVerified=FromArchive
            /\ NeedsVerificationReveal=ShouldShow
            /\ (PublicHandle \notin DOMAIN RunnerCurrentView)
            /\ LET none == RevealReceipt(FALSE) IN
                  /\ VerifyInstalledCard8(install.frame,VerifiedFrame,HasTextRequirement,OtherwiseVerified,none)=~ShouldShow
                  /\ VerifyInstalledCard8(install.frame,VerifiedFrame,HasTextRequirement,OtherwiseVerified,RevealReceipt(TRUE))
       ELSE TRUE
    /\ IF Installed \in DOMAIN install.objects THEN
          /\ (PublicHandle \in DOMAIN RunnerCurrentView)=(ShouldShow /\ install.stage="Show")
          /\ IF install.stage="Show" THEN
                RunnerCurrentView[PublicHandle]=Card
             ELSE TRUE
       ELSE TRUE
    /\ IF install.stage \in {"Return","Done"} THEN
          /\ install.proof.performed=ShouldShow /\ RecordedInstallShow=ShouldShow
          /\ Len(install.evidence)=(IF FromArchive \/ ShouldShow THEN 1 ELSE 0)
       ELSE TRUE

RegionNoRemovalRejects ==
    LET f == install.frame
        otherRegion == [install.objects EXCEPT ![Installed].subtypes={"Region"}]
        next == [f EXCEPT !.stage="8.5.16d"]
    IN ~FinishInstallLikeTrash8(f,next,otherRegion,{},{},
            [id \in DOMAIN otherRegion |-> otherRegion[id].kind],
            [id \in DOMAIN otherRegion |-> "Corp"],LAMBDA ids : 0,TRUE)
PaidAndPlaced ==
    /\ install.credits=5
    /\ IF fixture="ServerLimit" /\ install.stage="PayInstall" THEN RegionNoRemovalRejects ELSE TRUE
    /\ IF install.stage="ActionCostCheckpoint" THEN
          /\ install.clicks=0 /\ install.action.status="CostReactions"
          /\ Old \in DOMAIN install.objects /\ install.frame= <<>>
       ELSE TRUE
    /\ IF Installed \in DOMAIN install.objects THEN
          /\ Old \notin DOMAIN install.objects /\ install.objects[Installed].card=Card
          /\ install.objects[Installed].face="Down" /\ ~install.objects[Installed].rezzed
          /\ install.clicks=IF IsRoot THEN 0 ELSE 1
       ELSE TRUE
    /\ IF install.stage="Done" THEN
          /\ install.frame.returned /\ install.frame.verificationDone /\ install.objects[Installed].installed
          /\ install.paidCheckpoint=(~IsRoot /\ ~IsOb)
          /\ IF IsOb THEN install.rez.returned /\ install.rez.result="NotRezzed"
                          /\ ScoreAreaCount4(install.objects,"Corp")=1
                       ELSE TRUE
       ELSE TRUE
=============================================================================
