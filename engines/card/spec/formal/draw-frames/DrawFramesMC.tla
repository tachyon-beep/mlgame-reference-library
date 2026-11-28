--------------------------- MODULE DrawFramesMC ------------------------------
EXTENDS DefenderActionMC, DrawFrameStore

VARIABLES draw, store
drawVars == <<phaseVars,draw,store>>
FixtureModes == {"Parallel","Nested","Short"}
DrawParentCaller(a) == [kind |-> "ActionCompletion", action |-> a]
DrawChildCaller == [kind |-> "DrawReaction", reaction |-> 2001]
DrawFixtureObject(card,zone,face) ==
    [card |-> card, form |-> "Card", side |-> CardFaces[card].side, kind |-> CardFaces[card].kind,
     zone |-> zone, loc |-> zone, face |-> face, host |-> 0, installed |-> FALSE,
     rezzed |-> FALSE, marks |-> {}, area |-> "None", server |-> "None",
     serverKind |-> "None", position |-> "None"]
StoreFromBoard(b) ==
    LET all == UNION {SetupRange(b.hand[p]) \cup SetupRange(b.deck[p]) \cup {b.identity[p]} : p \in SetupPlayers}
        objects == [c \in all |->
            LET p == CardFaces[c].side
                zone == CASE c \in SetupRange(b.deck[p]) -> p \o "Deck"
                          [] c \in SetupRange(b.hand[p]) -> p \o "Hand"
                          [] OTHER -> p \o "Identity"
            IN DrawFixtureObject(c,zone,IF zone=p \o "Identity" THEN b.identityFace[p] ELSE "None")]
    IN OpenDrawStore(objects,b.deck,b.hand,Seats(<<>>))
DrawFixtureInit ==
    /\ ActionInit /\ profile="Ordinary" /\ mode="Plain"
    /\ store=EmptyDrawMap
    /\ \E scenario \in FixtureModes :
         draw=[scenario |-> scenario, stage |-> "Seeking",
               source |-> 0, universe |-> {}, anchor |-> <<>>]

BeginOuter ==
    LET initial == StoreFromBoard(board)
        simultaneous == draw.scenario="Parallel"
        seats == IF simultaneous THEN SetupPlayers ELSE {Corp}
    IN /\ FinishCredit
       /\ PushDraw(initial,store',1,seats,[p \in seats |-> IF simultaneous THEN 0 ELSE 2],
                   simultaneous,Corp,101,DrawParentCaller(loop.frame.id))
       /\ draw'=[draw EXCEPT !.stage="Resolving", !.source=loop.frame.id,
                    !.universe={initial.objects[i].card : i \in DOMAIN initial.objects}]
       /\ UNCHANGED <<profile,mode,installed,decisions,allotment>>
SeekDraw ==
    CASE flow.status="TakeAction" ->
              /\ ActionStep /\ loop'.frame.key=BasicActionKey5(Corp,"GainCredit")
              /\ UNCHANGED <<allotment,draw,store>>
      [] flow.status="ResolveAction" -> BeginOuter
      [] OTHER -> AdvanceGame /\ UNCHANGED <<draw,store>>

PossibleDrawAmounts == Seats({0,1,2})
ProcessDraw ==
    LET s == store
        b == DrawItem(s).batch
        childNeeded == draw.scenario#"Parallel" /\ b.id=1 /\ 2 \notin DOMAIN s.frames
        sNext == store'
    IN /\ CASE b.stage="Decisions" ->
                   \E amount \in PossibleDrawAmounts[b.order[b.nextChoice]] :
                      DrawSelectCount(s,sNext,b.order[b.nextChoice],amount,PossibleDrawAmounts)
             [] b.stage="SetAside" -> IF b.countsReady THEN StageDraw(s,sNext) ELSE DrawLock(s,sNext,b.amounts)
             [] b.stage="Checkpoint" -> StartDrawWindow(s,sNext)
             [] b.stage="DrawReactions" ->
                   IF childNeeded
                   THEN PushDraw(s,sNext,2,{Corp},
                                 [p \in {Corp} |-> IF draw.scenario="Short" THEN Len(s.decks[Corp])+1 ELSE 1],
                                 FALSE,Corp,102,DrawChildCaller)
                   ELSE DrainDrawWindow(s,sNext)
             [] b.stage="Return" -> TransferDrawnToHands(s,sNext,CardFaces)
             [] b.stage="Complete" -> ReturnDrawFrame(s,sNext,
                                      IF b.id=1 THEN DrawParentCaller(draw.source) ELSE DrawChildCaller)
       /\ draw'=[draw EXCEPT !.stage=CASE sNext.winner="Runner" -> "Shortage"
                               [] Len(sNext.stack)=0 -> "Returned"
                               [] OTHER -> "Resolving",
                     !.anchor=IF childNeeded /\ b.stage="DrawReactions"
                              THEN <<AsideGroupIds8(s.objects,s.transits,1),s.hands[Corp],s.decks[Corp]>> ELSE @]
       /\ board'=[board EXCEPT
              !.deck=[p \in SetupPlayers |-> DrawCards(sNext.objects,sNext.decks[p])],
              !.hand=[p \in SetupPlayers |-> DrawCards(sNext.objects,sNext.hands[p])]]
       /\ flow'=IF sNext.winner="Runner" THEN [flow EXCEPT !.status="GameOver", !.winner="Runner"] ELSE flow
       /\ UNCHANGED <<profile,mode,installed,decisions,allotment,loop,cursor>>

DrawMove ==
    CASE draw.stage="Seeking" -> SeekDraw
      [] draw.stage="Resolving" -> ProcessDraw
      [] draw.stage="Returned" -> /\ CompletionReactions /\ UNCHANGED <<profile,mode,installed,decisions,allotment,store>>
                                  /\ draw'=[draw EXCEPT !.stage="Resumed"]
      [] OTHER -> FALSE
DrawNext == DrawMove \/ (draw.stage \in {"Resumed","Shortage"} /\ UNCHANGED drawVars)
DrawSpec == DrawFixtureInit /\ [][DrawNext]_drawVars /\ WF_drawVars(DrawMove)

LiveDraw == draw.stage#"Seeking"
PhysicalObjects(s) == {s.objects[id].card : id \in DOMAIN s.objects}
DrawInventory ==
    LiveDraw =>
    LET s == store
    IN /\ PhysicalObjects(s)=draw.universe /\ Cardinality(draw.universe)=Cardinality(DOMAIN s.objects)
       /\ DOMAIN s.objects \subseteq s.used
       /\ DOMAIN s.transits={id \in DOMAIN s.objects : s.objects[id].zone="SetAside"}
       /\ \A p \in SetupPlayers :
              /\ DeckObjectOrder8(s.objects,p,s.decks[p])
              /\ SetupRange(s.hands[p])={id \in DOMAIN s.objects : s.objects[id].zone=p \o "Hand"}
              /\ \A id \in SetupRange(s.hands[p]) : CardFaces[s.objects[id].card].owner=p /\ s.objects[id].face="None"
              /\ board.deck[p]=DrawCards(s.objects,s.decks[p])
              /\ board.hand[p]=DrawCards(s.objects,s.hands[p])
       /\ \A id \in DOMAIN s.transits :
              /\ s.transits[id].effect \in SetupRange(s.stack)
              /\ s.transits[id].drawPlayer=CardFaces[s.objects[id].card].owner
              /\ s.objects[id].face="Down"
       /\ \A i \in DOMAIN s.frames :
              /\ s.frames[i].parent=(IF i=1 THEN 0 ELSE 1)
              /\ s.frames[i].batch.order=(IF draw.scenario="Parallel" THEN <<Corp,Runner>> ELSE <<Corp>>)
       /\ \A i \in DOMAIN s.prefixes :
              \A p \in DOMAIN s.prefixes[i] : SetupRange(s.prefixes[i][p]) \cap DOMAIN s.objects={}
       /\ \A r \in SetupRange(s.receipts) :
              /\ r.sources \cap DOMAIN s.objects={}
              /\ r.sources \cap ImagesDrawMap(r.fresh)={}
              /\ DOMAIN r.fresh=r.sources

DrawPrivacy ==
    LiveDraw =>
    LET s == store
        known == EmptyDrawMap
        visible == [p \in SetupPlayers |-> DrawObserver(s,p,known)]
        staged == IF s.winner="None" THEN DOMAIN s.transits ELSE {}
    IN /\ visible[Corp].counts=visible[Runner].counts
       /\ \A p \in SetupPlayers :
              DOMAIN visible[p].ownAside={i \in staged : CardFaces[s.objects[i].card].owner=p}
       /\ \A id \in DOMAIN s.transits :
              ~DrawTransitObservation8(s.transits[id],FALSE,"Enter","None").visible
       /\ \A id \in staged :
            LET f == s.frames[s.transits[id].effect].batch
                p == s.transits[id].drawPlayer
                request == [triggerRefersDrawn |-> TRUE,batchId |-> f.id,player |-> p]
            IN /\ DrawSpecificAbilitySees8(f,s.objects,s.transits,id,request)=(f.stage="DrawReactions")
               /\ ~DrawSpecificAbilitySees8(f,s.objects,s.transits,id,[request EXCEPT !.batchId=@+100])
               /\ ~DrawSpecificAbilitySees8(f,s.objects,s.transits,id,[request EXCEPT !.player=IF p=Corp THEN Runner ELSE Corp])

DrawResults ==
    LiveDraw =>
    LET s == store
    IN /\ (draw.stage="Shortage" =>
             /\ s.winner=Runner /\ flow.winner=Runner /\ flow.status="GameOver" /\ s.stack= <<1,2>>
             /\ Len(s.decks[Corp])=0 /\ s.prefixes[2][Corp]=draw.anchor[3]
             /\ s.hands[Corp]=draw.anchor[2] /\ s.events[2]={}
             /\ AsideGroupIds8(s.objects,s.transits,1)=draw.anchor[1]
             /\ Cardinality(AsideGroupIds8(s.objects,s.transits,2))=Len(draw.anchor[3])
             /\ s.receipts= <<>> /\ ~ENABLED DrawMove)
       /\ (draw.stage \in {"Returned","Resumed"} =>
             /\ loop.frame.id=draw.source /\ loop.frame.status="Complete"
             /\ s.frames[1].batch.returned /\ DOMAIN s.transits={}
             /\ IF draw.scenario="Nested"
                THEN /\ s.frames[2].batch.returned
                     /\ Len(s.receipts)=2 /\ s.receipts[1].batch=2 /\ s.receipts[2].batch=1
                     /\ s.receipts[1].rest=draw.anchor[1]
                     /\ Len(s.hands[Corp])=Len(s.initial[2][Corp])+3
                     /\ s.hands[Runner]=s.initial[2][Runner]
                ELSE /\ DOMAIN s.frames={1}
                     /\ \A p \in SetupPlayers :
                          Len(s.hands[p])=Len(s.initial[2][p])+s.frames[1].batch.amounts[p]
                     /\ IF 1 \in DOMAIN s.events
                        THEN {e.player : e \in s.events[1]}={p \in SetupPlayers : s.frames[1].batch.amounts[p]>0}
                        ELSE s.frames[1].batch.amounts=Seats(0))

NoNestedReceiptWitness == ~(draw.stage="Resumed" /\ draw.scenario="Nested")
NoSimultaneousWitness == ~(draw.stage="Resumed" /\ draw.scenario="Parallel" /\ store.frames[1].batch.amounts=[p \in SetupPlayers |-> IF p=Corp THEN 2 ELSE 1])
NoAllDeclineWitness == ~(draw.stage="Resumed" /\ draw.scenario="Parallel" /\ store.frames[1].batch.amounts=Seats(0))
NoShortageWitness == draw.stage#"Shortage"

DrawTerminates == <> (draw.stage \in {"Resumed","Shortage"})
==============================================================================
