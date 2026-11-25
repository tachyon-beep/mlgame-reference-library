---------------------------- MODULE HostedRepairMC -----------------------------
EXTENDS Section10, RepairMenu, TLC

VARIABLES state, independentIceDefect
CONSTANT IncludeHostByAssociation
vars == <<state,independentIceDefect>>
Tithonium == 11
Chisel == 12
IceWall == 13
HQPosition == 61
RnDPosition == 62
Cards == {
    "tithonium", "chisel", "ice_wall"}
Printed ==
    [card \in Cards |->
        CASE card="tithonium" -> [kind |-> "Ice", side |-> "Corp", faction |-> "Weyland Consortium",
            rezCost |-> 9, strength |-> 5, forbidsHostedCards |-> TRUE, requiresIceHost |-> FALSE]
          [] card="chisel" -> [kind |-> "Program", side |-> "Runner", faction |-> "Anarch",
            installCost |-> 2, memoryCost |-> 1, forbidsHostedCards |-> FALSE, requiresIceHost |-> TRUE]
          [] OTHER -> [kind |-> "Ice", side |-> "Corp", faction |-> "Weyland Consortium",
            rezCost |-> 1, strength |-> 1, forbidsHostedCards |-> FALSE, requiresIceHost |-> FALSE]]
Owners == [card \in Cards |-> Printed[card].side]
Object(card,face,area,server,position,host) ==
    [form |-> "Card", card |-> card, kind |-> Printed[card].kind, side |-> Owners[card],
     properties |-> Printed[card], zone |-> "Play", loc |-> area, area |-> area,
     server |-> server, position |-> position, host |-> host,
     installed |-> TRUE, rezzed |-> FALSE, face |-> face, virtual |-> FALSE, marks |-> {}]
EmptyMap == [id \in {} |-> id]
FixtureObjects ==
    [id \in {Tithonium,Chisel,IceWall} |->
        CASE id=Tithonium -> Object("tithonium","Down","Protecting","HQ",HQPosition,0)
          [] id=Chisel -> Object("chisel","Up","Hosted","None","None",Tithonium)
          [] OTHER -> Object("ice_wall","Down","Protecting","R&D",RnDPosition,0)]
Slot(server,id) == [server |-> server, ice |-> id, reservation |-> 0, retained |-> FALSE]
FixtureLayout ==
    [orders |-> ("HQ" :> <<HQPosition>>) @@ ("R&D" :> <<RnDPosition>>),
     slots |-> (HQPosition :> Slot("HQ",Tithonium)) @@ (RnDPosition :> Slot("R&D",IceWall)),
     used |-> {HQPosition,RnDPosition}]
FixtureServers == [server \in CentralServers4 |-> [kind |-> "Central"]]
RezContext ==
    [route |-> "Paid",open |-> TRUE,kind |-> "Paid",priority |-> "Corp",
     step |-> "6.9.2b",approachedIce |-> FixtureLayout.slots[HQPosition].ice,nonIceRezAllowed |-> FALSE]
RezEvent(r) == [tag |-> "Rez",object |-> r.object,rezId |-> r.id]

IcePositionMatches(objects,layout,id) ==
    LET ice == objects[id]
        p == ice.position
    IN IF p \notin DOMAIN layout.slots THEN FALSE
       ELSE /\ id \in ProtectingIceForPositions6(objects)
            /\ layout.slots[p].ice=id /\ layout.slots[p].server=ice.server
            /\ IF ice.server \in DOMAIN layout.orders
               THEN p \in SetupRange(layout.orders[ice.server])
               ELSE FALSE

HostingIsLegal(objects,id) ==
    LET o == objects[id]
    IN IF o.host=0 THEN ~o.properties.requiresIceHost
       ELSE IF o.host \notin DOMAIN objects THEN FALSE
       ELSE LET h == objects[o.host]
            IN /\ h.zone=o.zone /\ h.installed
               /\ (o.properties.requiresIceHost => InstalledIce8(h))
               /\ ~(o.form="Card" /\ h.properties.forbidsHostedCards /\ RezStatus8(h)="Rezzed")

IllegalObjects(objects,layout) ==
    {id \in DOMAIN objects :
       LET o == objects[id] IN
       /\ o.installed \/ o.host#0
       /\ \/ ~HostingIsLegal(objects,id)
          \/ (o.kind="Ice" /\ ~IcePositionMatches(objects,layout,id))}
WithoutObjects(objects,removed) == [id \in DOMAIN objects \ removed |-> objects[id]]
BoardLegalAfter(removed) ==
    IllegalObjects(WithoutObjects(state.objects,removed),state.layout)={}

Eligibility ==
    LET directlyIllegal == IllegalObjects(state.objects,state.layout)
    IN IF IncludeHostByAssociation THEN
          directlyIllegal \cup ({state.objects[id].host : id \in directlyIllegal} \ {0})
       ELSE directlyIllegal
LegalSets == {s \in SUBSET Eligibility : BoardLegalAfter(s)}
Menu == OneObjectRepairChoices(Eligibility,LegalSets)
RecoveredMenu == AppropriateTrashSets103(Eligibility,BoardLegalAfter)
Controllers == [id \in DOMAIN state.objects |-> state.objects[id].side]
Chooser == IllegalTrashChooser103(Menu,Controllers,"Runner")

HostedRepairInit ==
    /\ independentIceDefect \in BOOLEAN
    /\ state=[stage |-> "Pay", objects |-> FixtureObjects, layout |-> FixtureLayout,
              credits |-> 10, rez |-> OpenRez8(71,Tithonium,<<"Approach",HQPosition>>),
              checkpoint |-> <<>>, selected |-> {}, events |-> {}]
Pay ==
    LET cost == state.objects[Tithonium].properties.rezCost
        after == [state.rez EXCEPT !.stage="CostCheckpoint", !.transaction=72]
    IN /\ state.credits>=cost
       /\ PayRez8(state.rez,after,state.objects,RezContext,TRUE,72)
       /\ state'=[state EXCEPT !.credits=@-cost, !.rez=after, !.stage="CostCheckpoint"]
DrainCost ==
    LET after == [state.rez EXCEPT !.stage="TurnFaceUp"]
    IN /\ DrainRezCostCheckpoint8(state.rez,after,72,TRUE)
       /\ state'=[state EXCEPT !.rez=after, !.stage="Expose"]
Expose ==
    LET after == [state.rez EXCEPT !.stage="Complete",!.complete=TRUE,!.result="Rezzed"]
        objectsAfter == [state.objects EXCEPT ![Tithonium].face="Up",![Tithonium].rezzed=TRUE]
        events == {RezEvent(state.rez)}
        cp == NewCheckpoint103(73,<<"Rez",state.rez.id>>,74,{state.rez.id})
        atE == [cp EXCEPT !.point="10.3.1e", !.owed=SubSeq(@,5,Len(@)),
                         !.done={"10.3.1a","10.3.1b","10.3.1c","10.3.1d"}]
        layoutAfter == IF independentIceDefect THEN [state.layout EXCEPT !.slots[HQPosition].ice=0]
                       ELSE state.layout
    IN /\ FinishRez8(state.rez,after,state.objects,objectsAfter,TRUE,events)
       /\ state'=[state EXCEPT !.rez=after, !.objects=objectsAfter, !.layout=layoutAfter,
                                  !.checkpoint=atE, !.events=events, !.stage="Repair"]
ApplyRepair ==
    \E chosen \in Menu :
        LET nextIds == [id \in chosen |-> 100+id]
            objectsAfter == CheckpointTrashMap103(state.objects,chosen,nextIds,Printed,Owners,{Tithonium})
            cp == state.checkpoint
            after == [cp EXCEPT !.point="10.3.1f", !.done=@ \cup {"10.3.1e"},
                                !.owed=Tail(@), !.snapshotId=75]
        IN /\ CheckpointIllegalTrash103(cp,after,state.objects,objectsAfter,Eligibility,
                BoardLegalAfter,Controllers,"Runner",FixtureServers,[applies |-> FALSE,value |-> 0],
                Chooser,chosen,nextIds,DOMAIN state.objects,Printed,Owners,{Tithonium},75)
           /\ state'=[state EXCEPT !.objects=objectsAfter, !.selected=chosen,
                                    !.checkpoint=after, !.stage="Done"]

Step ==
    /\ UNCHANGED independentIceDefect
    /\ CASE state.stage="Pay" -> Pay
         [] state.stage="CostCheckpoint" -> DrainCost
         [] state.stage="Expose" -> Expose
         [] state.stage="Repair" -> ApplyRepair
         [] OTHER -> FALSE
HostedRepairNext == Step \/ (state.stage="Done" /\ UNCHANGED vars)
HostedRepairSpec == HostedRepairInit /\ [][HostedRepairNext]_vars /\ WF_vars(Step)
RepairCompletes == <>(state.stage="Done")

ExpectedTargets == IF independentIceDefect THEN {Tithonium,Chisel} ELSE {Chisel}
RepairEligibility ==
    CASE state.stage \in {"Pay","CostCheckpoint","Expose"} ->
              /\ IllegalObjects(state.objects,state.layout)={}
              /\ state.objects[Tithonium].face="Down"
      [] state.stage="Repair" ->
              /\ Eligibility=ExpectedTargets
              /\ Menu={ExpectedTargets} /\ RecoveredMenu=Menu /\ Chooser="None"
              /\ ~BoardLegalAfter({Tithonium}) /\ BoardLegalAfter({Tithonium,Chisel})
              /\ BoardLegalAfter({Chisel})=~independentIceDefect
      [] OTHER -> TRUE

RepairOutcome ==
    /\ state.credits=IF state.stage="Pay" THEN 10 ELSE 1
    /\ state.objects[IceWall]=FixtureObjects[IceWall]
    /\ {state.objects[id].card : id \in DOMAIN state.objects}=Cards
    /\ Cardinality(DOMAIN state.objects)=Cardinality(Cards)
    /\ IF state.stage="Done" THEN
          /\ state.selected=ExpectedTargets /\ state.checkpoint.point="10.3.1f"
          /\ IllegalObjects(state.objects,state.layout)={}
          /\ Chisel \notin DOMAIN state.objects
          /\ state.objects[100+Chisel].card="chisel" /\ state.objects[100+Chisel].host=0
          /\ DiscardArrivalPost4(state.objects[100+Chisel],"Runner","Play","Trash",TRUE)
          /\ state.events={RezEvent(state.rez)}
          /\ IF independentIceDefect THEN
                  /\ Tithonium \notin DOMAIN state.objects
                  /\ state.objects[100+Tithonium].card="tithonium"
                  /\ DiscardArrivalPost4(state.objects[100+Tithonium],"Corp","Play","Trash",TRUE)
             ELSE
                  /\ Tithonium \in DOMAIN state.objects
                  /\ state.objects[Tithonium].installed /\ state.objects[Tithonium].rezzed
                  /\ state.objects[Tithonium].face="Up"
       ELSE TRUE
=============================================================================
