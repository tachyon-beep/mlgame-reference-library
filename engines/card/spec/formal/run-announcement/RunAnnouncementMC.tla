---- MODULE RunAnnouncementMC ----
EXTENDS Section6
CONSTANT Fault
VARIABLES wallet, frame

EmptyMap == [i \in {} |-> i]
Native == INSTANCE Section1 WITH s <- wallet, InitialState <- EmptyMap, CardData <- EmptyMap,
    Commands <- LAMBDA state : {}, CardOverride <- LAMBDA state, cmd, key : FALSE,
    CheckpointOverrideAllowed <- LAMBDA state, key : FALSE
RunHandle(id) == IF id=2 THEN "Run2" ELSE "None"
RunAction == BasicActionKey5("Runner","Run")
ServerMap == [i \in {"HQ","R&D","Archives","Remote"} |-> TRUE]
Facts == [i \in {"ruhr_valley"} |-> [side |-> "Corp"]]
TurnState == [OpenTurn5("Runner",2,[p \in SetupPlayers |-> 1]) EXCEPT !.phase="Action",!.formalBegun=TRUE]
InitialCard(rezzed) == [card |-> "ruhr_valley",form |-> "Card",kind |-> "Upgrade",
    zone |-> "Play",installed |-> TRUE,rezzed |-> rezzed,face |-> IF rezzed THEN "Up" ELSE "Down",server |-> "Remote"]
Spend(n) == Native!DoClicks([player |-> "Runner",amount |-> n,announced |-> TRUE,mode |-> "Spend"])
Tax(server) == IF DefaultActive(frame.card,TRUE,Facts) /\ frame.card.server=server THEN 1 ELSE 0
InitialWallet(n) == [clicks |-> [p \in SetupPlayers |-> IF p="Runner" THEN n ELSE 0],
    spent |-> [p \in SetupPlayers |-> 0],turn |-> "Runner",checkpointDue |-> FALSE,event |-> "None"]
Init == \E n \in 1..2, rez \in BOOLEAN :
    /\ wallet=InitialWallet(n)
    /\ frame=[stage |-> "Action",budget |-> n,card |-> InitialCard(rez),fund |-> 0,
              action |-> EmptyMap,run |-> OpenInitiation6(NoRun6),event |-> {}]

BasicRun ==
    /\ frame.stage="Action"
    /\ LET cost == <<[kind |-> "SpendClicks",amount |-> BasicAction5("Runner","Run").clicks]>>
           a == NewAction5(1,"Runner",RunAction)
       IN /\ ActionStart5(TurnState,"Runner",TRUE,cost,TRUE,wallet.clicks["Runner"]>=cost[1].amount,
                          TRUE,1,RunAction,a)
          /\ Spend(cost[1].amount)
          /\ frame'=[frame EXCEPT !.stage="ActionCheckpoint",!.action=a]
StartInitiation ==
    /\ frame.stage="ActionCheckpoint" /\ wallet.checkpointDue
    /\ LET a == [frame.action EXCEPT !.status="Effects"]
           nested == [a EXCEPT !.status="Nested",!.nested=RunHandle(2)]
       IN /\ ActionEffectsBegin5(frame.action,a,TRUE)
          /\ ActionNestedBegin5(a,nested,RunHandle(2))
          /\ wallet'=[wallet EXCEPT !.checkpointDue=FALSE]
          /\ frame'=[frame EXCEPT !.stage="Choose",!.action=nested,!.run=OpenInitiation6(OpenRun6(2,3,a.id))]
SelectServer(server) ==
    /\ frame.stage="Choose" /\ ~wallet.checkpointDue
    /\ LET cost == IF Fault="IgnoreTax" THEN 0 ELSE Tax(server)
           affordable == wallet.clicks["Runner"]>=cost
           announced == [frame.run EXCEPT !.run.attacked=server,!.announced=TRUE,!.costsPaid=TRUE]
           event == {[tag |-> "RunServerAnnounced",runId |-> 2,server |-> server]}
       IN /\ AnnounceRunServer6(frame.run,announced,server,ServerMap,TRUE,affordable,event)
          /\ IF cost=0 \/ Fault="KeepClick" THEN UNCHANGED wallet ELSE Spend(cost)
          /\ frame'=[frame EXCEPT !.stage="Announced",!.run=announced,!.event=event]
AfterAnnouncement ==
    /\ frame.stage="Announced"
    /\ frame'=[frame EXCEPT !.stage="Funding",!.run.run.step="6.9.1b"]
    /\ wallet'=[wallet EXCEPT !.checkpointDue=FALSE]
GrantFund ==
    /\ frame.stage="Funding"
    /\ LET added == [frame.run EXCEPT !.badPubAdded=TRUE]
       IN /\ AddInitiationBadPublicity6(frame.run,added,frame.fund,frame.fund+1,1)
          /\ frame'=[frame EXCEPT !.run=added,!.run.run.step="6.9.1c",!.fund=@+1,!.stage="Begin"]
    /\ UNCHANGED wallet
BeginRun ==
    /\ frame.stage="Begin"
    /\ LET begun == [frame.run EXCEPT !.run.formalBegun=TRUE]
           event == {RunBeginEvent6(frame.run.run)}
       IN /\ FormalRunBegin6(frame.run,begun,event)
          /\ frame'=[frame EXCEPT !.run=begun,!.event=event,!.stage="Begun"]
    /\ UNCHANGED wallet

Next == BasicRun \/ StartInitiation \/ (\E server \in DOMAIN ServerMap : SelectServer(server))
        \/ AfterAnnouncement \/ GrantFund \/ BeginRun \/ (frame.stage="Begun" /\ UNCHANGED <<wallet,frame>>)
Spec == Init /\ [][Next]_<<wallet,frame>> /\ WF_<<wallet,frame>>(Next)
LegalDestinations ==
    frame.stage="Choose" =>
      {server \in DOMAIN ServerMap : ENABLED SelectServer(server)}
      = IF frame.card.rezzed /\ frame.budget=1 THEN DOMAIN ServerMap \ {"Remote"} ELSE DOMAIN ServerMap
PaidAtAnnouncement ==
    frame.stage \in {"Announced","Funding","Begin","Begun"} =>
    LET expected == IF frame.card.rezzed /\ frame.run.run.attacked="Remote" THEN 2 ELSE 1
    IN /\ wallet.spent["Runner"]=expected /\ wallet.clicks["Runner"]=frame.budget-expected
       /\ (frame.stage="Announced" => wallet.checkpointDue=(expected=2))
       /\ frame.run.run.caller=frame.action.id /\ frame.action.nested=RunHandle(frame.run.run.id)
       /\ frame.fund=(IF frame.stage \in {"Begin","Begun"} THEN 1 ELSE 0)
       /\ DuringRun6(frame.run.run)=(frame.stage="Begun")
       /\ (frame.stage="Begun" => frame.event={RunBeginEvent6(frame.run.run)})
ReachesRun == <>(frame.stage="Begun")
====
