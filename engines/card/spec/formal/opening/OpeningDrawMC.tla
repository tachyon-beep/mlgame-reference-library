----------------------------- MODULE OpeningDrawMC ----------------------------
EXTENDS SetupHandoffMC, DrawOracle
VARIABLES mode, flow
allVars == <<vars,mode,flow>>
Corp == "Corp"
Runner == "Runner"
Seats(n) == [p \in SetupPlayers |-> n]
Take(s,n) == SubSeq(s,1,n)
Drop(s,n) == SubSeq(s,n+1,Len(s))
Modes == {"Plain","Effects","Double","Last","Empty","Short"}
Enhanced == mode # "Plain"
Amount == IF mode \in {"Double","Short"} THEN 2 ELSE 1
KeepCount == CASE mode = "Empty" -> 0 [] mode \in {"Short","Last"} -> 1 [] OTHER -> 40
Reserve == [p \in SetupPlayers |-> IF Enhanced THEN IF p=Corp THEN 2 ELSE 1 ELSE 0]
InitialFlow ==
    [status |-> "Setup", clicks |-> Seats(0), hosted |-> Seats(0), used |-> {},
     priority |-> Corp, passSeen |-> FALSE, history |-> <<>>, checkpoints |-> 0,
     resolved |-> {}, discard |-> <<>>, aside |-> <<>>, bottom |-> 0,
     beforeDeck |-> <<>>, beforeHand |-> <<>>, drawChecked |-> FALSE, winner |-> "None"]
OpeningInit ==
    /\ Init /\ mode \in IF profile="Ordinary" THEN Modes ELSE {"Plain"}
    /\ flow = InitialFlow

SetupStep ==
    /\ Progress
    /\ flow' = IF board'.gameStarted
               THEN [flow EXCEPT !.status="Allot", !.hosted=Reserve] ELSE flow
Advance == CorpStepAdvance5(cursor,cursor',TRUE)
AllotAt(n) ==
    /\ Advance /\ UNCHANGED board
    /\ LET gained == [flow.clicks EXCEPT ![Corp]=@+n]
       IN /\ CorpAllotmentAtStep5(cursor,flow.clicks,gained,n)
          /\ flow' = [flow EXCEPT !.clicks=gained, !.status="PaidCheckpoint"]
Allot == AllotAt(CorpDefaultAllotment5)
PaidCheckpoint ==
    /\ UNCHANGED <<board,cursor>>
    /\ flow' = [flow EXCEPT !.checkpoints=@+1, !.status="PaidReady"]
PaidChoiceAt(nextStatus) ==
    LET p == flow.priority
        entry(kind) == Append(flow.history,[seat |-> p,choice |-> kind])
    IN
    \/ /\ Enhanced /\ p \notin flow.used /\ flow.hosted[p] > 0
       /\ board' = [board EXCEPT !.pool[p]=@+1] /\ UNCHANGED cursor
       /\ flow' = [flow EXCEPT !.hosted[p]=@-1, !.used=@ \cup {p},
                     !.history=entry("Use"), !.passSeen=FALSE, !.status="PaidCheckpoint"]
    \/ /\ UNCHANGED board
       /\ IF flow.passSeen
          THEN /\ Advance /\ flow' = [flow EXCEPT !.history=entry("Pass"), !.status=nextStatus]
          ELSE /\ UNCHANGED cursor
               /\ flow' = [flow EXCEPT !.priority=TurnOtherPlayer5(p),
                               !.history=entry("Pass"), !.passSeen=TRUE, !.status="PaidCheckpoint"]
PaidChoice == PaidChoiceAt("Refill")
Refill ==
    /\ Advance /\ UNCHANGED board
    /\ IF Enhanced THEN CorpRefillAtStep5(cursor,flow.hosted[Corp],Reserve[Corp],2,TRUE)
                   ELSE TRUE
    /\ flow' = [flow EXCEPT !.hosted[Corp]=Reserve[Corp], !.status="Begin"]
BeginTurn ==
    LET t == [cursor.turn EXCEPT !.formalBegun=TRUE,!.begunCounts[Corp]=@+1]
    IN /\ cursor' = [cursor EXCEPT !.turn=t]
       /\ CorpFormalBeginAtStep5(cursor,cursor',{TurnBeginEvent5(cursor.turn)})
       /\ UNCHANGED board
       /\ flow' = [flow EXCEPT !.status=IF Enhanced THEN "CorpReaction" ELSE "BeginComplete"]
\* Synthetic identity instructions on the ordinary profile only. Move real deck
\* cards to discard to construct shortages without replacing the setup board.
CorpReaction ==
    LET n == Len(board.deck[Corp])-KeepCount IN
    /\ board' = [board EXCEPT !.pool[Corp]=@+1, !.deck[Corp]=Drop(@,n)]
    /\ UNCHANGED cursor
    /\ flow' = [flow EXCEPT !.discard=Take(board.deck[Corp],n),
                 !.resolved={Corp}, !.status="RunnerReaction"]
RunnerReaction ==
    /\ board' = [board EXCEPT !.pool[Runner]=@+1] /\ UNCHANGED cursor
    /\ flow' = [flow EXCEPT !.resolved=@ \cup {Runner}, !.status="BeginComplete"]
BeginComplete ==
    /\ Advance /\ UNCHANGED board
    /\ flow' = [flow EXCEPT !.status="Draw"]
Draw ==
    LET d == board.deck[Corp]
        n == IF Len(d)<Amount THEN Len(d) ELSE Amount
        shortage == n<Amount
    IN /\ board' = [board EXCEPT !.deck[Corp]=Drop(d,n)]
       /\ UNCHANGED cursor
       /\ flow' = [flow EXCEPT !.beforeDeck=d, !.beforeHand=board.hand[Corp],
                       !.aside=Take(d,n), !.winner=IF shortage THEN Runner ELSE "None",
                       !.status=IF shortage THEN "GameOver" ELSE "DrawCheckpoint"]
DrawCheckpoint ==
    /\ UNCHANGED <<cursor,board>>
    /\ flow' = [flow EXCEPT !.drawChecked=TRUE,
                    !.status=IF Amount=2 THEN "DrawReaction" ELSE "ToHand"]
DrawReaction ==
    \E i \in 1..Len(flow.aside) :
        /\ board' = [board EXCEPT !.deck[Corp]=Append(@,flow.aside[i])]
        /\ UNCHANGED cursor
        /\ flow' = [flow EXCEPT !.bottom=flow.aside[i],
                       !.aside=Take(@,i-1) \o Drop(@,i), !.status="ToHand"]
ToHand ==
    /\ board' = [board EXCEPT !.hand[Corp]=@ \o flow.aside] /\ UNCHANGED cursor
    /\ flow' = [flow EXCEPT !.aside= <<>>, !.status="DrawComplete"]
FinishDraw ==
    /\ Advance /\ UNCHANGED board /\ flow' = [flow EXCEPT !.status="PhaseComplete"]
FinishPhase ==
    /\ Advance /\ UNCHANGED board /\ flow' = [flow EXCEPT !.status="Action"]
PlayStep ==
    /\ UNCHANGED <<profile,installed,decisions>>
    /\ CASE flow.status="Allot" -> Allot
         [] flow.status="PaidCheckpoint" -> PaidCheckpoint
         [] flow.status="PaidReady" -> PaidChoice
         [] flow.status="Refill" -> Refill
         [] flow.status="Begin" -> BeginTurn
         [] flow.status="CorpReaction" -> CorpReaction
         [] flow.status="RunnerReaction" -> RunnerReaction
         [] flow.status="BeginComplete" -> BeginComplete
         [] flow.status="Draw" -> Draw
         [] flow.status="DrawCheckpoint" -> DrawCheckpoint
         [] flow.status="DrawReaction" -> DrawReaction
         [] flow.status="ToHand" -> ToHand
         [] flow.status="DrawComplete" -> FinishDraw
         [] flow.status="PhaseComplete" -> FinishPhase
         [] OTHER -> FALSE
Move == UNCHANGED mode /\ IF flow.status="Setup" THEN SetupStep ELSE PlayStep
Ended == flow.status \in {"Action","GameOver"}
OpeningNext == Move \/ (Ended /\ UNCHANGED allVars)
OpeningSpec == OpeningInit /\ [][OpeningNext]_allVars /\ WF_allVars(Move)
OrdinaryDeals == (OpeningInit /\ profile="Ordinary" /\ mode="Plain")
                 /\ [][OpeningNext]_allVars /\ WF_allVars(Move)
EventuallyFinished == <>Ended

StepGroups ==
    [s \in {"Allot","PaidCheckpoint","PaidReady","Refill","Begin","CorpReaction",
            "RunnerReaction","BeginComplete","Draw","DrawCheckpoint","DrawReaction","ToHand",
            "DrawComplete","GameOver","PhaseComplete","Action"} |->
       CASE s="Allot" -> "5.6.1a" [] s \in {"PaidCheckpoint","PaidReady"} -> "5.6.1b"
         [] s="Refill" -> "5.6.1c" [] s \in {"Begin","CorpReaction","RunnerReaction","BeginComplete"} -> "5.6.1d"
         [] s="PhaseComplete" -> "5.6.1f" [] s="Action" -> "5.6.2a" [] OTHER -> "5.6.1e"]
Timing ==
    IF flow.status="Setup" THEN ~board.gameStarted ELSE
    LET begun == flow.status \notin {"Allot","PaidCheckpoint","PaidReady","Refill","Begin"}
        prior == flow.status \in {"Allot","PaidCheckpoint","PaidReady","Refill"}
    IN /\ board.gameStarted /\ CorpProcedureValid5(cursor) /\ cursor.step=StepGroups[flow.status]
       /\ cursor.turn.formalBegun=begun /\ cursor.turn.begunCounts[Corp]=(IF begun THEN 1 ELSE 0)
       /\ flow.clicks=[Seats(0) EXCEPT ![Corp]=IF flow.status="Allot" THEN 0 ELSE 3]
       /\ \A p \in SetupPlayers :
          LET spent == IF p \in flow.used THEN 1 ELSE 0 IN
          /\ flow.hosted[p]=Reserve[p]-(IF p=Runner \/ prior THEN spent ELSE 0)
          /\ board.pool[p]=5+spent+(IF p \in flow.resolved THEN 1 ELSE 0)
       /\ IF cursor.step \in {"5.6.1e","5.6.1f","5.6.2a"} THEN
              flow.resolved=(IF Enhanced THEN SetupPlayers ELSE {}) ELSE TRUE
       /\ IF cursor.step \notin {"5.6.1a","5.6.1b"} THEN flow.checkpoints>=2 ELSE TRUE
WindowPermissions ==
    IF flow.status # "PaidReady" THEN TRUE ELSE
    LET site == CorpStepInfo5(cursor.step)
        context == [route |-> "Paid", open |-> TRUE, kind |-> "Paid", priority |-> flow.priority,
                    step |-> cursor.step, nonIceRezAllowed |-> "Rez" \in site.options, approachedIce |-> 0]
        probe(k) == [form |-> "Card", side |-> Corp, installed |-> TRUE, zone |-> "Play",
                     face |-> "Down", kind |-> k]
    IN /\ site.options={"PaidAbility","Rez","Score"} /\ site.rezNonIceOnly
       /\ \A k \in {"Asset","Upgrade","Ice","Agenda"} :
             RezPermission8(1,probe(k),context)=(flow.priority=Corp /\ k \in {"Asset","Upgrade"})
       /\ \A c \in installed : CardFaces[c].side=Runner
PaidOrderAt(closed) ==
    LET h == flow.history
        n == Len(h)
        twice == IF n<2 THEN FALSE ELSE h[n-1].choice="Pass" /\ h[n].choice="Pass"
    IN /\ twice=closed
       /\ \A i \in 1..n : h[i].seat =
           IF i=1 THEN Corp ELSE IF h[i-1].choice="Pass" THEN TurnOtherPlayer5(h[i-1].seat)
                                 ELSE h[i-1].seat
       /\ flow.checkpoints=n+(IF flow.status="PaidReady" THEN 1 ELSE 0)
       /\ IF flow.status="PaidReady" THEN
               flow.priority=(IF n=0 THEN Corp ELSE IF h[n].choice="Pass"
                              THEN TurnOtherPlayer5(h[n].seat) ELSE h[n].seat)
          ELSE TRUE
PaidOrder == PaidOrderAt(flow.status \notin {"Setup","Allot","PaidCheckpoint","PaidReady"})
Inventory ==
    IF ~board.gameStarted THEN PhysicalInventory ELSE
    LET corp == board.deck[Corp] \o board.hand[Corp] \o flow.aside \o flow.discard
        runner == board.deck[Runner] \o board.hand[Runner]
    IN /\ Len(corp)=45 /\ SetupRange(corp)=1..45
       /\ Len(runner)=45 /\ SetupRange(runner)=46..90 /\ AdamTiming /\ PrivateFront

\* Compare the same before/after positions to both recovered projections.
\* Section 5 takes a set for the hand; Section 8 takes ordered deck IDs.
DrawStages == {"DrawCheckpoint","DrawReaction","ToHand","DrawComplete","PhaseComplete","Action","GameOver"}
ExpectedPrefix == Take(flow.beforeDeck,IF Amount>Len(flow.beforeDeck) THEN Len(flow.beforeDeck) ELSE Amount)
DrawComparison ==
    IF flow.status \notin DrawStages THEN TRUE ELSE
    LET start == OpenDrawBatch8(1,{Corp},[p \in {Corp} |-> 1],FALSE,Corp,1,"Mandatory")
        amt == [p \in {Corp} |-> Amount]
        batch == [start EXCEPT !.effective=amt,!.countsReady=TRUE]
        decks == [board.deck EXCEPT ![Corp]=flow.beforeDeck]
        complete == flow.status \in {"DrawComplete","PhaseComplete","Action"}
        old == [deck |-> flow.beforeDeck, hand |-> SetupRange(flow.beforeHand)]
        now == [deck |-> board.deck[Corp], hand |-> SetupRange(board.hand[Corp])]
        drawCursor == [cursor EXCEPT !.step="5.6.1e",!.turn.phase="Draw"]
        survivors == IF flow.bottom=0 THEN ExpectedPrefix ELSE
                        IF flow.bottom=Head(ExpectedPrefix) THEN Tail(ExpectedPrefix) ELSE Take(ExpectedPrefix,1)
    IN /\ LockDrawCounts8(start,batch,amt,TRUE)
       /\ DrawDeckoutWinner8(batch,decks)=flow.winner
       /\ DrawPrefixes8(batch,decks)[Corp]=ExpectedPrefix
       /\ IF flow.status \in {"DrawCheckpoint","GameOver"} THEN
              CompareSetAside(batch,decks,board.deck,flow.aside,flow.winner="None") ELSE TRUE
       /\ IF complete THEN CompareHandReturn(batch,survivors,flow.beforeHand,board.hand[Corp],CardFaces)
          ELSE TRUE
       /\ (flow.winner=Runner) = (flow.status="GameOver")
       /\ flow.drawChecked=(flow.status \notin {"GameOver","DrawCheckpoint"})
       /\ flow.aside=(IF complete THEN <<>> ELSE survivors)
       /\ board.hand[Corp]=(IF complete THEN flow.beforeHand \o survivors ELSE flow.beforeHand)
       /\ board.deck[Corp]=Drop(flow.beforeDeck,Len(ExpectedPrefix)) \o
                                 (IF flow.bottom=0 THEN <<>> ELSE <<flow.bottom>>)
       /\ IF Amount=1 /\ (complete \/ flow.status="GameOver") THEN
              CorpMandatoryDrawAtStep5(drawCursor,old,now,TRUE,flow.winner,
                   IF flow.winner=Runner THEN {} ELSE {MandatoryDrawEvent5})
          ELSE TRUE
Outcome ==
    IF ~Ended THEN TRUE ELSE
    /\ (flow.winner=Runner)=(mode \in {"Empty","Short"})
    /\ IF flow.winner=Runner THEN
           /\ board.hand[Corp]=flow.beforeHand /\ flow.bottom=0 /\ ~flow.drawChecked
           /\ Len(flow.aside)=(IF mode="Short" THEN 1 ELSE 0)
       ELSE /\ Len(board.hand[Corp])=6 /\ cursor.turn.phase="Action"
            /\ Len(board.deck[Corp])=IF mode="Last" THEN 0 ELSE 39
            /\ (flow.bottom#0)=(mode="Double")
=============================================================================
