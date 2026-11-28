------------------------- MODULE SimultaneousDrawMC -------------------------
EXTENDS DrawFrameStore

VARIABLES flow, live
vars == <<flow,live>>
Corp == "Corp"
Runner == "Runner"
Fisk == 21
Agroplex == 22
Foods == 23
Bug == 24
Cards == (1..4) \cup (11..14) \cup (21..26)
PhysicalSeat(c) == IF c \in (1..4) \cup {Agroplex,Foods,25} THEN Corp ELSE Runner
CardFacts == [c \in Cards |-> [owner |-> PhysicalSeat(c)]]
InitialHand(p) == IF p=Corp THEN <<25>> ELSE <<26,Fisk>>
OriginalOrder(p) == IF p=Corp THEN <<1,2,3,4>> ELSE <<11,12,13,14>>
Counts(n) == [p \in SetupPlayers |-> n]
Cut(seq,n) == SubSeq(seq,1,n)
Drop(seq,n) == SubSeq(seq,n+1,Len(seq))

InitialDeckPair(c,r) ==
    [p \in SetupPlayers |-> Cut(OriginalOrder(p),IF p=Corp THEN c ELSE r)]
InitialArchivePair(c,r) ==
    [p \in SetupPlayers |-> Drop(OriginalOrder(p),IF p=Corp THEN c ELSE r)]
InitialSimObject(c,decks) ==
    LET p == PhysicalSeat(c)
        installed == c \in {Agroplex,Bug}
        zone == CASE installed -> "Play" [] c=Foods -> "CorpIdentity"
                  [] c \in SetupRange(InitialHand(p)) -> p \o "Hand"
                  [] c \in SetupRange(decks[p]) -> p \o "Deck"
                  [] OTHER -> p \o "Discard"
        face == CASE zone=p \o "Deck" \/ zone=p \o "Hand" -> "None"
                  [] zone="CorpDiscard" -> "Down" [] OTHER -> "Up"
    IN [card |-> c, form |-> "Card", side |-> p, zone |-> zone, loc |-> zone,
        kind |-> CASE c=Fisk -> "Event" [] c=Agroplex -> "Asset" [] c=Foods -> "Identity"
                  [] c=Bug -> "Program" [] p=Corp -> "Operation" [] OTHER -> "Event",
        face |-> face, installed |-> installed, rezzed |-> c=Agroplex, host |-> 0, marks |-> {},
        area |-> CASE c=Agroplex -> "Root" [] c=Bug -> "RunnerRig" [] OTHER -> "None",
        server |-> IF c=Agroplex THEN "Remote1" ELSE "None",
        serverKind |-> IF c=Agroplex THEN "Remote" ELSE "None", position |-> "None",
        subtypes |-> IF c=Fisk THEN {"Priority"} ELSE {},
        playCost |-> 0,playX |-> FALSE]

Init ==
    \E source \in {"Fisk","Agroplex"}, terminal \in {"Atomic","PreemptRunner"} :
      LET n == IF source="Fisk" THEN 3 ELSE 1
          p == IF source="Fisk" THEN Runner ELSE Corp
          turn == OpenTurn5(p,IF p=Corp THEN 5 ELSE 4,[seat \in SetupPlayers |-> IF seat=Corp THEN 2 ELSE 1])
      IN \E c,r \in 0..(n+1) :
          LET decks == InitialDeckPair(c,r)
              objects == [id \in Cards |-> InitialSimObject(id,decks)]
          IN /\ flow=[source |-> source, terminal |-> terminal, active |-> p,
                        stage |-> IF p=Corp THEN "FormalBegin" ELSE "Action",
                        initialCounts |-> [seat \in SetupPlayers |-> IF seat=Corp THEN c ELSE r],
                        turn |-> IF p=Corp THEN turn ELSE [turn EXCEPT !.formalBegun=TRUE, !.begunCounts[Runner]=2],
                        clicks |-> [seat \in SetupPlayers |-> IF seat=p THEN IF p=Corp THEN 3 ELSE 4 ELSE 0],
                        spent |-> 0, pool |-> Counts(4), action |-> <<>>, play |-> <<>>,
                        turnEvents |-> {}, jointReceipt |-> <<>>, outcomes |-> <<>>, prior |-> <<>>,
                        priorities |-> <<>>, window |-> 0, pending |-> EmptyDrawMap, food |-> "Absent",
                        reveals |-> <<>>, paid |-> <<>>, drawCheckpoint |-> 0, winnerCause |-> "None"]
             /\ live=OpenDrawStore(objects,decks,[seat \in SetupPlayers |-> InitialHand(seat)],InitialArchivePair(c,r))

FiskActionKey == BasicActionKey5(Runner,"Play")
PlayCaller == [kind |-> "Action",turn |-> 4,action |-> 1]
JointCaller == IF flow.source="Fisk"
    THEN [kind |-> "PlayAbility",source |-> Fisk,play |-> 10]
    ELSE [kind |-> "TurnBeginReaction",source |-> Agroplex,turn |-> flow.turn.id]
MandatoryCaller == [kind |-> "MandatoryDraw",turn |-> flow.turn.id,step |-> "5.6.1d"]
DrawAmount == IF flow.source="Fisk" THEN 3 ELSE 1
FiskOffer(viewer) ==
    IF viewer=Runner /\ flow.stage="Action" /\ flow.spent=0 /\ flow.clicks[Runner]>0 /\
       Fisk \in SetupRange(live.hands[Runner]) THEN {"PlayFisk"} ELSE {}
PayFiskClick ==
    LET a == NewAction5(1,Runner,FiskActionKey)
    IN /\ "PlayFisk" \in FiskOffer(Runner)
       /\ BasicCardTarget5(Runner,"Play",live.objects[Fisk].kind,"Grip",FALSE)
       /\ ActionStart5(flow.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,1,FiskActionKey,a)
       /\ flow'=[flow EXCEPT !.stage="Play", !.clicks[Runner]=@-1, !.spent=@+1, !.action=a]
       /\ UNCHANGED live

PlayFisk ==
    LET effects == [flow.action EXCEPT !.status="Effects"]
        f == OpenPlay8(10,Fisk,Runner,PlayCaller)
        id == NextIncarnation(live.used)
        objects == DrawInsert(DrawRemove(live.objects,{Fisk}),id,PlayedPlacementRow8(live.objects[Fisk],TRUE))
        started == [f EXCEPT !.object=id, !.stage="8.6.7b", !.kind="Event", !.subtypes={"Priority"}]
        tx == [id |-> 10, procedureId |-> 10, object |-> id, allPaid |-> TRUE,
               basePart |-> PlayInherentPart8(objects[id],0),playCostIgnored |-> FALSE,
               paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        paid == [started EXCEPT !.stage="CostBarrier", !.transaction=10, !.checkpointRequired=TRUE]
        checked == [paid EXCEPT !.stage="8.6.7c"]
        active == [checked EXCEPT !.stage="8.6.7d", !.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
        open == [met EXCEPT !.stage="8.6.7f"]
    IN /\ ActionEffectsBegin5(flow.action,effects,TRUE)
       /\ BeginPlay8(f,started,live.objects,objects,id,live.used,TRUE)
       /\ tx.basePart.exists /\ tx.basePart.amount=0
       /\ PayPlayStep8(started,paid,objects,tx,FALSE,0,TRUE)
       /\ DrainPlayCostBarrier8(paid,checked,10,100,TRUE)
       /\ ActivatePlayedCard8(checked,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,open,101,TRUE)
       /\ PlayEffectiveCardActivity8(open,id,objects[id],FALSE)
       /\ live'=[live EXCEPT !.objects=objects, !.used=@ \cup {id}, !.hands[Runner]= <<26>>]
       /\ flow'=[flow EXCEPT !.stage="Draw", !.play=open, !.action=effects]

FormalBegin ==
    LET t == flow.turn
        started == [t EXCEPT !.formalBegun=TRUE, !.begunCounts[Corp]=@+1]
        e == TurnBeginEvent5(t)
    IN /\ TurnFormalBegin5(t,started,TRUE,{e})
       /\ e.actor=Corp /\ live.objects[Agroplex].installed /\ live.objects[Agroplex].rezzed
       /\ flow'=[flow EXCEPT !.stage="Draw", !.turn=started, !.turnEvents={e}]
       /\ UNCHANGED live

OpenJoint ==
    /\ PushDraw(live,live',1,SetupPlayers,Counts(DrawAmount),FALSE,flow.active,
                 IF flow.source="Fisk" THEN Fisk ELSE Agroplex,JointCaller)
    /\ flow'=[flow EXCEPT !.stage="Lock", !.prior= <<live.decks,live.hands>>]

HaltJoint(s,after,sameStep) ==
    LET b == DrawItem(s).batch
        available == DrawPrefixes8(b,s.decks)
        moved == [p \in SetupPlayers |->
                     IF p=Corp \/ sameStep THEN available[p] ELSE <<>>]
        ids == UNION {SetupRange(moved[p]) : p \in SetupPlayers}
        successors == FreshDrawMap(s.used,ids)
        objects == DrawObjectBatch(s,ids,successors,"SetAside","Down")
        decks == [p \in SetupPlayers |-> Drop(s.decks[p],Len(moved[p]))]
        transits == DrawAsideTransits8(s.transits,s.objects,ids,successors,b)
    IN /\ b.participants=SetupPlayers /\ b.stage="SetAside" /\ b.countsReady
       /\ DrawDeckoutWinner8(b,s.decks)=Runner
       /\ CardBatchTransfer8(s.objects,objects,ids,successors,s.used,"SetAside","Down",[i \in ids |-> "SetAside"])
       /\ after=[s EXCEPT !.objects=objects, !.decks=decks, !.transits=transits,
                   !.used=@ \cup ImagesDrawMap(successors), !.winner=Runner,
                   !.events=DrawInsert(@,b.id,{}), !.prefixes=DrawInsert(@,b.id,moved)]

JointStage ==
    LET b == DrawItem(live).batch
    IN IF DrawDeckoutWinner8(b,live.decks)=Runner
       THEN /\ HaltJoint(live,live',flow.terminal="Atomic")
            /\ flow'=[flow EXCEPT !.stage="Over", !.winnerCause="JointShortage"]
       ELSE /\ StageDraw(live,live')
            /\ flow'=[flow EXCEPT !.stage="DrawCheckpoint"]

ShownCorpCards(events) == UNION {e.objects : e \in {r \in events : r.player=Corp}}
FoodMeets(events) ==
    live.objects[Foods].zone="CorpIdentity" /\ live.objects[Foods].face="Up" /\
    \E e \in events : e.player=Runner
OpenDrawReactions ==
    LET b == DrawItem(live).batch
        events == live.events[b.id]
        bug == live.objects[Bug]
        eligible == IF bug.installed /\ bug.face="Up" THEN ShownCorpCards(events) ELSE {}
    IN \E handles \in [1..Cardinality(eligible) -> eligible] :
         /\ ImagesDrawMap(handles)=eligible
         /\ StartDrawWindow(live,live')
         /\ flow'=[flow EXCEPT !.stage="Reaction", !.window=live'.frames[b.id].batch.reactionId,
                         !.drawCheckpoint=live'.frames[b.id].batch.checkpointId,
                         !.pending=handles, !.food=IF FoodMeets(events) THEN "Pending" ELSE "Absent",
                         !.priorities= <<flow.active>>]

Other(p) == IF p=Corp THEN Runner ELSE Corp
Priority == flow.priorities[Len(flow.priorities)]
ReactionMenu(viewer) ==
    IF flow.stage#"Reaction" THEN {}
    ELSE IF viewer#Priority THEN {}
    ELSE IF viewer=Corp
         THEN IF flow.food="Pending" THEN {<<"Foods">>} ELSE {<<"Pass">>}
         ELSE {<<"Pass">>} \cup
              (IF flow.pool[Runner]>=2 THEN {<<"Bug",i>> : i \in DOMAIN flow.pending} ELSE {})

ResolveFood ==
    /\ <<"Foods">> \in ReactionMenu(Corp)
    /\ flow'=[flow EXCEPT !.pool[Corp]=@+1, !.food="Resolved"]
    /\ UNCHANGED live
ResolveBug ==
    \E choice \in ReactionMenu(Runner) \ {<<"Pass">>} :
       LET handle == choice[2]
           id == flow.pending[handle]
           b == DrawItem(live).batch
           revealed == live.objects[id].card
           receipt == [handle |-> handle, object |-> id, before |-> flow.pool[Runner],
                       after |-> flow.pool[Runner]-2, reaction |-> flow.window]
       IN /\ choice[1]="Bug"
          /\ DrawSpecificAbilitySees8(b,live.objects,live.transits,id,
                 [triggerRefersDrawn |-> TRUE,batchId |-> b.id,player |-> Corp])
          /\ flow'=[flow EXCEPT !.pool[Runner]=@-2, !.reveals=Append(@,revealed), !.paid=Append(@,receipt),
                             !.pending=DrawRemove(@,{handle})]
          /\ UNCHANGED live
PassReaction ==
    LET p == Priority
        cleared == IF p=Runner THEN EmptyDrawMap ELSE flow.pending
    IN /\ <<"Pass">> \in ReactionMenu(p)
       /\ IF p=flow.active
          THEN /\ flow'=[flow EXCEPT !.priorities=Append(@,Other(p)), !.pending=cleared]
               /\ UNCHANGED live
          ELSE /\ DrainDrawWindow(live,live')
               /\ flow'=[flow EXCEPT !.stage="Transfer", !.pending=cleared]

ReturnJoint ==
    /\ ReturnDrawFrame(live,live',JointCaller)
    /\ flow'=[flow EXCEPT !.stage=IF flow.source="Fisk" THEN "FinishFisk" ELSE "MandatoryEntry",
             !.jointReceipt=live'.frames[1].batch, !.outcomes= <<live'.decks,live'.hands>>]

FinishFisk ==
    LET f == flow.play
        ready == [f EXCEPT !.stage="8.6.7g"]
        moved == [ready EXCEPT !.stage="8.6.7h"]
        met == [moved EXCEPT !.stage="8.6.7i"]
        done == [met EXCEPT !.stage="Complete", !.complete=TRUE]
        returned == [done EXCEPT !.returned=TRUE]
        a == [flow.action EXCEPT !.status="Complete"]
        old == f.object
        fresh == FreshDrawMap(live.used,{old})
        objects == DrawObjectBatch(live,{old},fresh,"RunnerDiscard","Up")
        procedure == [playId |-> f.id,object |-> old,allPlayAbilitiesResolved |-> flow.jointReceipt.returned,
                      ownedTimingIds |-> {1},returnedTimingIds |-> {1},ownEndTriggersResolved |-> TRUE]
        trash == [playId |-> f.id,object |-> old,disposition |-> "Trash",trashInstructionComplete |-> TRUE]
        event == [tag |-> "PlayResolved",object |-> old,kind |-> "Event",actor |-> Runner,playId |-> f.id]
    IN /\ FinishPlayAbilities8(f,ready,procedure)
       /\ CardBatchTransfer8(live.objects,objects,{old},fresh,live.used,"RunnerDiscard","Up",[i \in {old} |-> "RunnerDiscard"])
       /\ FinishPlayCleanup8(ready,moved,live.objects,FALSE,FALSE,trash,EmptyDrawMap,EmptyDrawMap,EmptyDrawMap)
       /\ MeetPlayResolvedConditions8(moved,met,{event})
       /\ CompletePlay8(met,done) /\ ReturnPlayToCaller8(done,returned,TRUE,PlayCaller)
       /\ ActionComplete5(flow.action,a,returned.returned)
       /\ live'=[live EXCEPT !.objects=objects, !.discard[Runner]=Append(@,fresh[old]), !.used=@ \cup {fresh[old]}]
       /\ flow'=[flow EXCEPT !.stage="Done", !.play=returned, !.action=a]

BeginMandatoryDraw ==
    /\ flow.turn.formalBegun /\ flow.turn.owner=Corp /\ flow.turn.phase="Draw" /\ flow.jointReceipt.returned
    /\ PushDraw(live,live',2,{Corp},[p \in {Corp} |-> 1],FALSE,Corp,2,MandatoryCaller)
    /\ flow'=[flow EXCEPT !.stage="Mandatory"]

CheckMandatoryDraw ==
    LET b == DrawItem(live).batch
    IN CASE ~b.countsReady ->
             /\ DrawLock(live,live',b.amounts) /\ UNCHANGED flow
         [] Len(live.decks[Corp])=0 ->
             /\ StageDraw(live,live')
             /\ flow'=[flow EXCEPT !.stage="Over", !.winnerCause="NextMandatory"]
         [] OTHER ->
             /\ flow'=[flow EXCEPT !.stage="MandatoryReady"]
             /\ UNCHANGED live

Move ==
    CASE flow.stage="Action" -> PayFiskClick
      [] flow.stage="Play" -> PlayFisk
      [] flow.stage="FormalBegin" -> FormalBegin
      [] flow.stage="Draw" -> OpenJoint
      [] flow.stage="Lock" ->
             /\ DrawLock(live,live',DrawItem(live).batch.amounts)
             /\ flow'=[flow EXCEPT !.stage="SetAside"]
      [] flow.stage="SetAside" -> JointStage
      [] flow.stage="DrawCheckpoint" -> OpenDrawReactions
      [] flow.stage="Reaction" -> ResolveFood \/ ResolveBug \/ PassReaction
      [] flow.stage="Transfer" ->
             /\ TransferDrawnToHands(live,live',CardFacts)
             /\ flow'=[flow EXCEPT !.stage="Return"]
      [] flow.stage="Return" -> ReturnJoint
      [] flow.stage="FinishFisk" -> FinishFisk
      [] flow.stage="MandatoryEntry" -> BeginMandatoryDraw
      [] flow.stage="Mandatory" -> CheckMandatoryDraw
      [] OTHER -> FALSE
Stops == {"Done","Over","MandatoryReady"}
Next == Move \/ (flow.stage \in Stops /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

Physical(cards,ids) == {cards[id].card : id \in ids}
Clipped(p) == IF flow.initialCounts[p]<DrawAmount THEN flow.initialCounts[p] ELSE DrawAmount
CorpShort == flow.initialCounts[Corp]<DrawAmount
JointStaged(p) == {id \in DOMAIN live.transits : live.transits[id].drawPlayer=p}
Captured(p) == IF flow.winnerCause="JointShortage" /\ p=Runner /\ flow.terminal="PreemptRunner" THEN 0 ELSE Clipped(p)

RecoveredAdmission ==
    flow.stage="SetAside" =>
    LET b == DrawItem(live).batch
        prefixes == DrawPrefixes8(b,live.decks)
        ids == UNION {SetupRange(prefixes[p]) : p \in SetupPlayers}
        successors == FreshDrawMap(live.used,ids)
        objects == DrawObjectBatch(live,ids,successors,"SetAside","Down")
        decks == [p \in SetupPlayers |-> Drop(live.decks[p],Len(prefixes[p]))]
        transits == DrawAsideTransits8(live.transits,live.objects,ids,successors,b)
        ready == [b EXCEPT !.stage="Checkpoint",
                    !.initialDrawn=[p \in SetupPlayers |-> {successors[id] : id \in SetupRange(prefixes[p])}],
                    !.actualCounts=[p \in SetupPlayers |-> Len(prefixes[p])]]
    IN BeginDrawBatch8(b,ready,live.objects,objects,live.decks,decks,live.transits,transits,successors,
                       live.used,DrawStartEvents8(ready)) = (~CorpShort)

Inventory ==
    /\ Physical(live.objects,DOMAIN live.objects)=Cards
    /\ Cardinality(DOMAIN live.objects)=Cardinality(Cards)
    /\ DOMAIN live.objects \subseteq live.used
    /\ DOMAIN live.transits={id \in DOMAIN live.objects : live.objects[id].zone="SetAside"}
    /\ \A p \in SetupPlayers :
           /\ DeckObjectOrder8(live.objects,p,live.decks[p])
           /\ SetupRange(live.hands[p])={i \in DOMAIN live.objects : live.objects[i].zone=p \o "Hand"}
           /\ SetupRange(live.discard[p])={i \in DOMAIN live.objects : live.objects[i].zone=p \o "Discard"}
           /\ \A id \in SetupRange(live.hands[p]) :
                    PhysicalSeat(live.objects[id].card)=p /\ live.objects[id].face="None"
    /\ \A i \in DOMAIN live.transits :
           live.transits[i].drawPlayer=PhysicalSeat(live.objects[i].card) /\ live.objects[i].face="Down"
    /\ \A id \in DOMAIN live.prefixes :
           \A p \in DOMAIN live.prefixes[id] : SetupRange(live.prefixes[id][p]) \cap DOMAIN live.objects={}

Observed(p) ==
    [draw |-> DrawObserver(live,p,flow.reveals), menu |-> ReactionMenu(p) \cup {<<label>> : label \in FiskOffer(p)},
     result |-> live.winner, credits |-> flow.pool, priority |-> IF flow.stage="Reaction" THEN Priority ELSE "None"]
Visibility ==
    LET defender == Observed(Corp)
        attacker == Observed(Runner)
    IN /\ defender.draw.counts=attacker.draw.counts /\ defender.draw.deckCounts=attacker.draw.deckCounts
       /\ defender.draw.known=attacker.draw.known
       /\ \A p \in SetupPlayers :
            DOMAIN Observed(p).draw.ownAside=(IF live.winner="None" THEN JointStaged(p) ELSE {})
       /\ \A item \in DOMAIN live.transits :
              ~DrawTransitObservation8(live.transits[item],FALSE,"Enter","None").visible
       /\ (flow.stage="Reaction" =>
              /\ flow.window=DrawItem(live).batch.reactionId
              /\ DOMAIN Observed(Priority).draw.ownAside=JointStaged(Priority)
              /\ Observed(Other(Priority)).menu={}
              /\ \A choice \in ReactionMenu(Runner) : choice[1] \in {"Pass","Bug"})
       /\ flow.pool[Corp]=4+(IF flow.food="Resolved" THEN 1 ELSE 0)
       /\ (flow.stage="Reaction" /\ flow.food="Pending" /\ Priority=Corp =>
              ReactionMenu(Corp)={<<"Foods">>})
       /\ flow.pool[Runner]=4-2*Len(flow.paid)
       /\ Len(flow.reveals)=Len(flow.paid)
       /\ \A i \in 1..Len(flow.paid) :
              /\ flow.paid[i].reaction=flow.window /\ flow.paid[i].before-flow.paid[i].after=2
              /\ flow.reveals[i] \in SetupRange(Cut(OriginalOrder(Corp),Clipped(Corp)))

Timing ==
    /\ (flow.stage \in {"DrawCheckpoint","Reaction","Transfer"} =>
           /\ live.stack= <<1>> /\ live.winner="None" /\ live.hands=flow.prior[2]
           /\ \A p \in SetupPlayers :
                /\ live.prefixes[1][p]=Cut(flow.prior[1][p],Clipped(p))
                /\ Physical(live.objects,JointStaged(p))=SetupRange(Cut(OriginalOrder(p),Clipped(p)))
                /\ Cardinality(JointStaged(p))=Clipped(p)
           /\ {e.player : e \in live.events[1]}={p \in SetupPlayers : Clipped(p)>0})
    /\ (flow.priorities# <<>> =>
           flow.priorities= <<flow.active>> \/ flow.priorities= <<flow.active,Other(flow.active)>>)
    /\ (flow.jointReceipt# <<>> =>
           /\ flow.jointReceipt.returned /\ flow.jointReceipt.caller=JointCaller
           /\ Len(live.receipts)=1 /\ live.receipts[1].batch=1
           /\ flow.food=(IF Clipped(Runner)>0 THEN "Resolved" ELSE "Absent")
           /\ \A p \in SetupPlayers :
              /\ Len(flow.outcomes[1][p])=flow.initialCounts[p]-Clipped(p)
              /\ Len(flow.outcomes[2][p])=Len(flow.prior[2][p])+Clipped(p)
              /\ Physical(live.objects,SetupRange(flow.outcomes[2][p]))=
                    SetupRange(DrawCards(live.objects,flow.prior[2][p])) \cup SetupRange(Cut(OriginalOrder(p),Clipped(p))))
    /\ (flow.stage="Done" => flow.source="Fisk" /\ flow.play.returned /\ flow.action.status="Complete"
                            /\ flow.spent=1 /\ flow.clicks[Runner]=3 /\ live.winner="None")
    /\ (flow.stage="MandatoryReady" => flow.source="Agroplex" /\ ~CorpShort /\ live.winner="None"
                                      /\ Len(live.decks[Corp])=1 /\ flow.jointReceipt.returned)

Terminal ==
    (flow.stage="Over") = (live.winner=Runner) /\
    (flow.stage="Over" =>
       /\ ~ENABLED Move
       /\ \A p \in SetupPlayers : Observed(p).menu={} /\ DOMAIN Observed(p).draw.ownAside={}
       /\ IF flow.winnerCause="JointShortage"
          THEN /\ CorpShort /\ Len(live.decks[Corp])=0 /\ live.hands=flow.prior[2]
               /\ live.stack= <<1>> /\ live.receipts= <<>> /\ flow.jointReceipt= <<>>
               /\ flow.priorities= <<>> /\ flow.window=0 /\ flow.drawCheckpoint=0
               /\ live.events[1]={} /\ flow.paid= <<>> /\ flow.reveals= <<>> /\ flow.pool=Counts(4)
               /\ IF flow.source="Fisk" THEN ~flow.play.returned /\ flow.action.status="Effects"
                                          ELSE flow.turn.formalBegun
               /\ \A p \in SetupPlayers :
                    /\ live.prefixes[1][p]=Cut(flow.prior[1][p],Captured(p))
                    /\ live.decks[p]=Drop(flow.prior[1][p],Captured(p))
                    /\ Physical(live.objects,JointStaged(p))=SetupRange(Cut(OriginalOrder(p),Captured(p)))
          ELSE /\ flow.source="Agroplex" /\ flow.winnerCause="NextMandatory"
               /\ flow.initialCounts[Corp]=1 /\ flow.jointReceipt.returned /\ live.stack= <<2>>
               /\ live.events[2]={} /\ DOMAIN live.transits={})

NoFiskAtomicWitness == ~(flow.winnerCause="JointShortage" /\ flow.source="Fisk" /\ flow.terminal="Atomic" /\
                         flow.initialCounts[Corp]=2 /\ flow.initialCounts[Runner]=4 /\ Len(live.decks[Runner])=1)
NoFiskPreemptionWitness == ~(flow.winnerCause="JointShortage" /\ flow.source="Fisk" /\ flow.terminal="PreemptRunner" /\
                         flow.initialCounts[Corp]=2 /\ flow.initialCounts[Runner]=4 /\ Len(live.decks[Runner])=4)
NoFiskExactWitness == ~(flow.stage="Done" /\ flow.initialCounts[Corp]=3 /\ live.decks[Corp]= <<>> /\
                        flow.initialCounts[Runner]=3 /\ Len(flow.paid)=2 /\ flow.food="Resolved")
NoRunnerOnlyShortWitness == ~(flow.stage="Done" /\ flow.initialCounts[Corp]=3 /\ flow.initialCounts[Runner]=1 /\
                             Len(live.hands[Runner])=2 /\ live.winner="None")
NoAgroplexAtomicWitness == ~(flow.winnerCause="JointShortage" /\ flow.source="Agroplex" /\ flow.terminal="Atomic" /\
                            flow.initialCounts[Runner]=1 /\ live.decks[Runner]= <<>>)
NoAgroplexPreemptionWitness == ~(flow.winnerCause="JointShortage" /\ flow.source="Agroplex" /\ flow.terminal="PreemptRunner" /\
                            flow.initialCounts[Runner]=1 /\ Len(live.decks[Runner])=1)
NoAgroplexPositiveWitness == ~(flow.stage="MandatoryReady" /\ Len(flow.paid)=1 /\ flow.food="Resolved")
NoBothShortWitness == ~(flow.winnerCause="JointShortage" /\ flow.source="Fisk" /\ flow.terminal="Atomic" /\
                        flow.initialCounts[Corp]=1 /\ flow.initialCounts[Runner]=2 /\ Len(live.decks[Runner])=0)
NoAgroplexNextDrawWitness == ~(flow.winnerCause="NextMandatory" /\ flow.jointReceipt.returned /\ flow.food="Resolved")
Completes == <> (flow.stage \in Stops)
==============================================================================
