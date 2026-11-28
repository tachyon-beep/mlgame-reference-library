--------------------------- MODULE DrawExampleMC -----------------------------
EXTENDS DrawFrameStore

VARIABLES example, live
exampleVars == <<example,live>>
ExampleCorp == "Corp"
ExampleRunner == "Runner"
Wraparound == 1
Enigma == 2
Tollbooth == 3
RamanRai == 4
DailyBusinessShow == 5
Later == 6
ExampleCards == 1..6
ExampleData == [c \in ExampleCards |-> [owner |-> ExampleCorp]]
ExampleZone(c) ==
    CASE c=Tollbooth -> "CorpDiscard"
      [] c \in {RamanRai,DailyBusinessShow} -> "RemoteRoot"
      [] OTHER -> "CorpDeck"
ExampleRow(c) ==
    LET zone == ExampleZone(c)
        installed == zone="RemoteRoot"
    IN [card |-> c, form |-> "Card", side |-> ExampleCorp,
        kind |-> IF installed THEN "Asset" ELSE "Ice",
        zone |-> zone, loc |-> IF installed THEN <<"Root",c>> ELSE zone,
        face |-> IF installed THEN "Up" ELSE IF c=Tollbooth THEN "Down" ELSE "None",
        installed |-> installed, rezzed |-> installed, host |-> 0, marks |-> {},
        area |-> IF installed THEN "Root" ELSE "None",
        server |-> IF installed THEN c ELSE "None",
        serverKind |-> IF installed THEN "Remote" ELSE "None", position |-> "None"]
MandatoryCaller == [kind |-> "MandatoryDraw", step |-> "5.6.1d"]
ExampleInit ==
    /\ example=[stage |-> "Start", clicks |-> 3, spent |-> FALSE, revealed |-> {},
                 swap |-> <<>>, bottom |-> 0, bottomOld |-> 0, bottomNew |-> 0]
    /\ live=OpenDrawStore([c \in ExampleCards |-> ExampleRow(c)],
                         [p \in SetupPlayers |-> IF p=ExampleCorp THEN <<Wraparound,Enigma,Later>> ELSE <<>>],
                         [p \in SetupPlayers |-> <<>>],
                         [p \in SetupPlayers |-> IF p=ExampleCorp THEN <<Tollbooth>> ELSE <<>>])

Eligible(s,id,ability) ==
    DrawSpecificAbilitySees8(DrawItem(s).batch,s.objects,s.transits,id,
        [triggerRefersDrawn |-> TRUE, batchId |-> TopDraw(s), player |-> ExampleCorp])
    /\ s.objects[ability].installed /\ s.objects[ability].rezzed

SwapRaman ==
    LET s == live
        group == AsideGroupIds8(s.objects,s.transits,1)
        a == CHOOSE id \in group : s.objects[id].card=Enigma
        b == Tollbooth
        ids == {a,b}
        fresh == FreshDrawMap(s.used,ids)
        retained == DrawRemove(s.objects,ids)
        objects == DrawInsert(DrawInsert(retained,fresh[a],DrawZone(s.objects[a],"CorpDiscard","Up")),
                              fresh[b],DrawZone(s.objects[b],"SetAside","Down"))
        transits == DrawInsert(DrawRemove(s.transits,ids),fresh[b],SwapAsideTransit8(b,a,fresh[b],s.objects,s.transits))
        destination(i) == CardLocation8(s.objects[IF i=a THEN b ELSE a])
        checks == [i \in ids |-> [destination |-> destination(i), gameRulesHold |-> TRUE, cardAbilitiesHold |-> TRUE]]
        arrivals == [i \in ids |-> [source |-> i, complete |-> TRUE, row |-> objects[fresh[i]],
                     destination |-> destination(i), destinationHidden |-> i=b,
                     runnerCouldSee |-> TRUE, faceExceptionAuthorized |-> FALSE]]
        receipt == [sources |-> ids, successors |-> fresh, complete |-> TRUE,
                    installProcedurePerformed |-> FALSE, installCostPaid |-> FALSE, likeCardsTrashed |-> FALSE]
    IN /\ example.clicks>0 /\ ~example.spent /\ Eligible(s,a,RamanRai)
       /\ b \in SetupRange(s.discard[ExampleCorp]) /\ s.objects[a].kind=s.objects[b].kind
       /\ SwapOtherCards8(s.objects,objects,a,b,fresh,s.used,checks,arrivals,receipt,{},{},100,{},
                         {MovementEvent8(100,"Swap",ids)})
       /\ TransferSwapAsideGroups8(s.objects,objects,s.transits,transits,a,b,fresh)
       /\ live'=[s EXCEPT !.objects=objects, !.transits=transits, !.used=@ \cup ImagesDrawMap(fresh),
                          !.discard[ExampleCorp]= <<fresh[a]>>]
       /\ example'=[example EXCEPT !.stage="Show", !.clicks=@-1, !.spent=TRUE,
                 !.revealed={Enigma,Tollbooth}, !.swap= <<a,b,fresh[a],fresh[b]>>]

BottomDrawn ==
    LET s == live
    IN \E id \in AsideGroupIds8(s.objects,s.transits,1) :
        LET fresh == FreshDrawMap(s.used,{id})
            objects == DrawObjectBatch(s,{id},fresh,"CorpDeck","None")
            legacy == [objects EXCEPT ![fresh[id]].face="Down"]
        IN /\ Eligible(s,id,DailyBusinessShow)
           /\ CardBatchTransfer8(s.objects,legacy,{id},fresh,s.used,"CorpDeck","Down",[i \in {id} |-> "CorpDeck"])
           /\ live'=[s EXCEPT !.objects=objects, !.transits=DrawRemove(@,{id}), !.used=@ \cup {fresh[id]},
                              !.decks[ExampleCorp]=Append(@,fresh[id])]
           /\ example'=[example EXCEPT !.stage="Drain", !.bottom=s.objects[id].card, !.bottomOld=id, !.bottomNew=fresh[id]]

WithExampleStage(stage) == example'=[example EXCEPT !.stage=stage]
ExampleMove ==
    CASE example.stage="Start" ->
           /\ PushDraw(live,live',1,{ExampleCorp},[p \in {ExampleCorp} |-> 1],FALSE,ExampleCorp,5,MandatoryCaller)
           /\ WithExampleStage("Modifier")
      [] example.stage="Modifier" ->
           /\ live.objects[DailyBusinessShow].rezzed
           /\ DrawLock(live,live',[p \in {ExampleCorp} |-> 2])
           /\ WithExampleStage("Stage")
      [] example.stage="Stage" -> StageDraw(live,live') /\ WithExampleStage("Window")
      [] example.stage="Window" -> StartDrawWindow(live,live') /\ WithExampleStage("Raman")
      [] example.stage="Raman" -> SwapRaman \/ (WithExampleStage("Show") /\ UNCHANGED live)
      [] example.stage="Show" -> BottomDrawn
      [] example.stage="Drain" -> DrainDrawWindow(live,live') /\ WithExampleStage("Transfer")
      [] example.stage="Transfer" -> TransferDrawnToHands(live,live',ExampleData) /\ WithExampleStage("Return")
      [] example.stage="Return" -> ReturnDrawFrame(live,live',MandatoryCaller) /\ WithExampleStage("Done")
      [] OTHER -> FALSE
ExampleNext == ExampleMove \/ (example.stage="Done" /\ UNCHANGED exampleVars)
ExampleSpec == ExampleInit /\ [][ExampleNext]_exampleVars /\ WF_exampleVars(ExampleMove)

ExampleInventory ==
    /\ {live.objects[id].card : id \in DOMAIN live.objects}=ExampleCards
    /\ Cardinality(DOMAIN live.objects)=Cardinality(ExampleCards)
    /\ DOMAIN live.transits={id \in DOMAIN live.objects : live.objects[id].zone="SetAside"}
    /\ example.clicks=(IF example.spent THEN 2 ELSE 3)
    /\ IF example.spent THEN
           /\ example.revealed={Enigma,Tollbooth}
           /\ example.swap[1] \notin DOMAIN live.objects /\ example.swap[2] \notin DOMAIN live.objects
           /\ live.objects[example.swap[3]].card=Enigma /\ live.objects[example.swap[3]].face="Up"
           /\ IF example.stage="Show"
              THEN /\ example.swap[4] \in DOMAIN live.transits
                   /\ live.transits[example.swap[4]].effect=1 /\ live.transits[example.swap[4]].originZone="CorpDiscard"
                   /\ Eligible(live,example.swap[4],DailyBusinessShow)
                   /\ DOMAIN DrawObserver(live,ExampleRunner,example.revealed).ownAside={}
              ELSE TRUE
       ELSE example.revealed={}
ExampleResults ==
    example.stage="Done" =>
    LET remaining == IF example.spent THEN {Wraparound,Tollbooth} ELSE {Wraparound,Enigma}
    IN /\ example.bottom \in remaining
       /\ DrawCards(live.objects,live.decks[ExampleCorp])= <<Later,example.bottom>>
       /\ SetupRange(DrawCards(live.objects,live.hands[ExampleCorp]))=remaining \ {example.bottom}
       /\ DrawCards(live.objects,live.discard[ExampleCorp])= <<IF example.spent THEN Enigma ELSE Tollbooth>>
       /\ example.bottomOld \notin DOMAIN live.objects
       /\ live.frames[1].batch.returned /\ DOMAIN live.transits={}
NoCRExampleWitness == ~(example.stage="Done" /\ example.spent /\ example.bottom=Tollbooth)
NoSwappedCardInHQWitness == ~(example.stage="Done" /\ example.spent /\ example.bottom=Wraparound)
NoDeclinedSwapWitness == ~(example.stage="Done" /\ ~example.spent)
ExampleTerminates == <> (example.stage="Done")
==============================================================================
