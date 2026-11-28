----------------------------- MODULE AttackerRoundMC ---------------------------
EXTENDS DefenderDiscardMC

VARIABLE round
roundVars == <<discardVars, round>>
RoundInit ==
    /\ DiscardInit /\ profile="Ordinary" /\ mode \in {"Plain","Effects","Last","Empty"}
    /\ round=[entry |-> <<>>, fixture |-> "Pending", windows |-> <<>>,
               begun |-> {}, beginDrained |-> FALSE, refill |-> FALSE,
               action |-> NewAction5(0,Runner,BasicActionKey5(Runner,"GainCredit")),
               completed |-> 0, drained |-> 0, phaseDrained |-> FALSE,
               selected |-> {}, heap |-> <<>>, checked |-> FALSE, batch |-> {},
               ending |-> {}, endDrained |-> FALSE, returned |-> 0,
               handoff |-> <<>>, secondBegin |-> {}, secondDrained |-> FALSE]

InRunnerTurn == round.entry# <<>> /\ cursor.turn.owner=Runner
RunnerAdvance == RunnerStepAdvance5(cursor,cursor',TRUE)
WindowStart(f, p) ==
    [f EXCEPT !.status="RoundPaidCheckpoint", !.priority=p, !.passSeen=FALSE,
              !.history= <<>>, !.checkpoints=0]
OpenRunnerWindow ==
    /\ RunnerAdvance /\ UNCHANGED board
    /\ flow'=WindowStart(flow,Runner)
    /\ round'=[round EXCEPT !.windows=Append(@,cursor'.step)]

StartRunner ==
    \E fixture \in IF mode="Plain" THEN {"Standard","Excess","Zero","Negative","SkipNegative",
                                         "SkipExcess","LateReturn"} ELSE {"Standard"} :
      LET clicks == [flow.clicks EXCEPT ![Runner]=@+RunnerDefaultAllotment5]
      IN /\ RunnerAllotmentAtStep5(cursor,flow.clicks,clicks,RunnerDefaultAllotment5)
         /\ RunnerAdvance /\ UNCHANGED board
         /\ flow'=WindowStart([flow EXCEPT !.clicks=clicks],Runner)
         /\ round'=[round EXCEPT !.entry= <<board,flow,cursor>>, !.fixture=fixture,
                                 !.windows= <<"5.7.1b">>]

RoundPaidCheckpoint ==
    /\ UNCHANGED <<board,cursor,round>>
    /\ flow'=[flow EXCEPT !.status="RoundPaidReady", !.checkpoints=@+1]
RoundPaidChoice ==
    LET p == flow.priority
        add(choice) == Append(flow.history,[seat |-> p,choice |-> choice])
        runnerTurn == cursor.turn.owner=Runner
        destination == CASE cursor.step="5.7.1b" -> "RunnerRefill"
                         [] cursor.step="5.7.1e" -> "RunnerDecision"
                         [] cursor.step="5.7.2b" -> "RunnerLoseClicks"
                         [] OTHER -> "SecondRefill"
    IN /\ UNCHANGED round
       /\ \/ /\ Enhanced /\ p \notin flow.used /\ flow.hosted[p]>0
              /\ board'=[board EXCEPT !.pool[p]=@+1]
              /\ UNCHANGED cursor
              /\ flow'=[flow EXCEPT !.hosted[p]=@-1, !.used=@ \cup {p}, !.history=add("Use"),
                                    !.passSeen=FALSE, !.status="RoundPaidCheckpoint"]
          \/ /\ UNCHANGED board
              /\ IF flow.passSeen
                  THEN /\ IF runnerTurn THEN RunnerAdvance ELSE Advance
                       /\ flow'=[flow EXCEPT !.history=add("Pass"), !.status=destination]
                  ELSE /\ UNCHANGED cursor
                       /\ flow'=[flow EXCEPT !.priority=TurnOtherPlayer5(p), !.passSeen=TRUE,
                                             !.history=add("Pass"), !.status="RoundPaidCheckpoint"]

RunnerRefill ==
    LET recurring == Reserve[Runner]
        hosted == MaxOf(recurring,flow.hosted[Runner])
    IN /\ IF Enhanced THEN RunnerRefillAtStep5(cursor,flow.hosted[Runner],hosted,recurring,TRUE) ELSE hosted=flow.hosted[Runner]
       /\ RunnerAdvance /\ UNCHANGED board
       /\ round'=[round EXCEPT !.refill=TRUE]
       /\ flow'=[flow EXCEPT !.hosted[Runner]=hosted, !.status="RunnerBegin"]
MarkRunnerBegin ==
    LET t == [cursor.turn EXCEPT !.formalBegun=TRUE, !.begunCounts[Runner]=@+1]
        begin == {TurnBeginEvent5(cursor.turn)}
    IN /\ cursor'=[cursor EXCEPT !.turn=t] /\ UNCHANGED board
       /\ RunnerFormalBeginAtStep5(cursor,cursor',begin)
       /\ round'=[round EXCEPT !.begun=begin]
       /\ flow'=[flow EXCEPT !.status="RunnerBeginReactions"]
DrainRunnerBegin ==
    /\ UNCHANGED cursor
    /\ board'=[board EXCEPT !.pool[Runner]=@+(IF Enhanced THEN 1 ELSE 0)]
    /\ round'=[round EXCEPT !.beginDrained=TRUE]
    /\ flow'=[flow EXCEPT !.status="RunnerFirstLoop"]

ChooseRunnerAction ==
    /\ RunnerLatchDecision5(cursor,cursor',flow.clicks[Runner],TRUE)
    /\ UNCHANGED <<board,round>>
    /\ flow'=[flow EXCEPT !.status=IF cursor'.decision="Action" THEN "RunnerPayAction" ELSE "RunnerNoAction"]
PayRunnerAction ==
    LET id == round.completed+1
        key == BasicActionKey5(Runner,"GainCredit")
        action == NewAction5(id,Runner,key)
    IN /\ cursor.decision="Action" /\ flow.clicks[Runner]>0
       /\ ActionStart5(cursor.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,TRUE,id,key,action)
       /\ UNCHANGED <<board,cursor>>
       /\ round'=[round EXCEPT !.action=action]
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-1, !.status="RunnerCostReactions"]
DrainRunnerCost ==
    LET a == [round.action EXCEPT !.status="Effects"]
    IN /\ ActionEffectsBegin5(round.action,a,TRUE)
       /\ UNCHANGED <<board,cursor>>
       /\ round'=[round EXCEPT !.action=a]
       /\ flow'=[flow EXCEPT !.status="RunnerEffect"]
CompleteRunnerAction ==
    LET a == [round.action EXCEPT !.status="Complete"]
    IN /\ ActionComplete5(round.action,a,TRUE)
       /\ UNCHANGED cursor
       /\ board'=[board EXCEPT !.pool[Runner]=@+1]
       /\ round'=[round EXCEPT !.action=a, !.completed=@+1]
       /\ flow'=[flow EXCEPT !.status="RunnerActionReactions"]
DrainRunnerAction ==
    /\ ActionCompletionReactionStep5(Runner)="After5.7.1f"
    /\ RunnerAdvance /\ UNCHANGED board
    /\ round'=[round EXCEPT !.drained=@+1]
    /\ flow'=[flow EXCEPT !.status="RunnerLoop"]
AdvanceRunnerTo(status) ==
    /\ RunnerAdvance /\ UNCHANGED <<board,round>>
    /\ flow'=[flow EXCEPT !.status=status]
MarkRunnerPhaseEnd ==
    /\ cursor'=[cursor EXCEPT !.phaseEndMet=TRUE] /\ UNCHANGED <<board,round>>
    /\ RunnerActionPhaseEndAtStep5(cursor,cursor',{ActionPhaseEndEvent5(cursor.turn)})
    /\ flow'=[flow EXCEPT !.status="RunnerPhaseReactions"]
DrainRunnerPhase ==
    /\ RunnerAdvance /\ UNCHANGED board
    /\ round'=[round EXCEPT !.phaseDrained=TRUE]
    /\ flow'=[flow EXCEPT !.status="RunnerPhaseComplete"]

SkippedRunnerDiscard == round.fixture \in {"SkipNegative","SkipExcess"}
RunnerMaximum ==
    MaximumHandSize5(Runner,0,CASE round.fixture \in {"Negative","SkipNegative"} -> -6
                                 [] round.fixture="Zero" -> -5
                                 [] round.fixture \in {"Excess","SkipExcess","LateReturn"} -> -2
                                 [] OTHER -> 0)
DiscardRunner ==
    LET hand == board.hand[Runner]
        cards == SetupRange(hand)
        old == [hand |-> cards,discard |-> {},faces |-> [c \in cards |-> "Up"]]
        terminal == ~SkippedRunnerDiscard /\ RunnerMaximum<0
        winner == IF terminal THEN Corp ELSE "None"
    IN \E chosen \in SUBSET cards :
        LET new == [old EXCEPT !.hand=@ \ chosen, !.discard=chosen]
            batch == IF chosen={} THEN {} ELSE {DiscardBatchEvent5(Runner,chosen)}
        IN /\ RunnerDiscardAtStep5(cursor,old,new,SkippedRunnerDiscard,RunnerMaximum,
                                    chosen,~SkippedRunnerDiscard,winner,batch)
           /\ board'=[board EXCEPT !.hand[Runner]=RetainHand(hand,chosen)]
           /\ flow'=IF terminal THEN [flow EXCEPT !.status="GameOver", !.winner=winner]
                     ELSE WindowStart(flow,Runner)
           /\ IF terminal THEN UNCHANGED cursor ELSE RunnerAdvance
           /\ round'=[round EXCEPT !.checked=~SkippedRunnerDiscard,
                                   !.selected=chosen, !.batch=batch,
                                   !.heap=DiscardedHand(hand,chosen),
                                   !.windows=IF terminal THEN @ ELSE Append(@,cursor'.step)]
LoseRunnerClicks ==
    LET clicks == [flow.clicks EXCEPT ![Runner]=IF @>0 THEN 0 ELSE @]
    IN /\ RunnerLoseClicksAtStep5(cursor,flow.clicks,clicks)
       /\ RunnerAdvance /\ UNCHANGED <<board,round>>
       /\ flow'=[flow EXCEPT !.clicks=clicks, !.status="RunnerFormalEnd"]
MarkRunnerEnd ==
    LET end == TurnEndEvents5(cursor.turn)
    IN /\ cursor'=[cursor EXCEPT !.turn.formalEnded=TRUE] /\ UNCHANGED board
       /\ RunnerFormalEndAtStep5(cursor,cursor',end)
       /\ round'=[round EXCEPT !.ending=end]
       /\ flow'=[flow EXCEPT !.status="RunnerEndReactions"]
DrainRunnerEnd ==
    /\ round.ending=TurnEndEvents5(cursor.turn)
    /\ RunnerAdvance
    /\ IF round.fixture="LateReturn"
        THEN /\ board'=[board EXCEPT !.hand[Runner]=Append(@,Head(round.heap))]
             /\ round'=[round EXCEPT !.returned=Head(round.heap), !.heap=Tail(@), !.endDrained=TRUE]
        ELSE /\ UNCHANGED board
             /\ round'=[round EXCEPT !.endDrained=TRUE]
    /\ flow'=[flow EXCEPT !.status="RunnerHandoff"]
ToSecondDefender ==
    /\ cursor'=OpenCorpProcedure5(OpenTurn5(Corp,cursor.turn.id+1,cursor.turn.begunCounts))
    /\ RunnerAdvance /\ UNCHANGED board
    /\ round'=[round EXCEPT !.handoff= <<board,flow,cursor>>]
    /\ flow'=[flow EXCEPT !.status="SecondHandoffCheckpoint"]

SecondHandoffCheckpoint ==
    /\ UNCHANGED <<board,cursor,round>>
    /\ flow'=[flow EXCEPT !.status="SecondAllot"]
SecondDefenderAllot ==
    LET clicks == [flow.clicks EXCEPT ![Corp]=@+CorpDefaultAllotment5]
    IN /\ CorpAllotmentAtStep5(cursor,flow.clicks,clicks,CorpDefaultAllotment5)
       /\ Advance /\ UNCHANGED <<board,round>>
       /\ flow'=WindowStart([flow EXCEPT !.clicks=clicks],Corp)
SecondDefenderRefill ==
    LET hosted == MaxOf(Reserve[Corp],flow.hosted[Corp])
    IN /\ IF Enhanced THEN CorpRefillAtStep5(cursor,flow.hosted[Corp],hosted,Reserve[Corp],TRUE) ELSE hosted=flow.hosted[Corp]
       /\ Advance /\ UNCHANGED <<board,round>>
       /\ flow'=[flow EXCEPT !.hosted[Corp]=hosted, !.status="SecondBegin"]
SecondDefenderBegin ==
    LET events == {TurnBeginEvent5(cursor.turn)}
    IN /\ cursor'=[cursor EXCEPT !.turn.formalBegun=TRUE, !.turn.begunCounts[Corp]=@+1]
       /\ CorpFormalBeginAtStep5(cursor,cursor',events)
       /\ UNCHANGED board
       /\ round'=[round EXCEPT !.secondBegin=events]
       /\ flow'=[flow EXCEPT !.status="SecondBeginReactions"]
SecondDefenderDrain ==
    /\ Advance /\ UNCHANGED board
    /\ round'=[round EXCEPT !.secondDrained=TRUE]
    /\ flow'=[flow EXCEPT !.status="SecondDraw", !.bottom=0, !.drawChecked=FALSE]
SecondDrawStep ==
    /\ UNCHANGED round
    /\ CASE flow.status="SecondDraw" -> Draw
         [] flow.status="DrawCheckpoint" -> DrawCheckpoint
         [] flow.status="ToHand" -> ToHand
         [] flow.status="DrawComplete" -> FinishDraw
         [] flow.status="PhaseComplete" -> FinishPhase
         [] OTHER -> FALSE

RoundFinished == flow.status="GameOver" \/ (round.handoff# <<>> /\ flow.status="Action")
RoundMove ==
    /\ ~RoundFinished
    /\ IF round.entry= <<>> /\ flow.status#"RunnerEntry"
       THEN AdvanceDiscardGame /\ UNCHANGED round
       ELSE
         /\ UNCHANGED <<profile,installed,decisions,mode,allotment,loop,discardState>>
         /\ CASE flow.status="RunnerEntry" -> StartRunner
              [] flow.status="RoundPaidCheckpoint" -> RoundPaidCheckpoint
              [] flow.status="RoundPaidReady" -> RoundPaidChoice
              [] flow.status="RunnerRefill" -> RunnerRefill
              [] flow.status="RunnerBegin" -> MarkRunnerBegin
              [] flow.status="RunnerBeginReactions" -> DrainRunnerBegin
              [] flow.status \in {"RunnerFirstLoop","RunnerLoop"} -> OpenRunnerWindow
              [] flow.status="RunnerDecision" -> ChooseRunnerAction
              [] flow.status="RunnerPayAction" -> PayRunnerAction
              [] flow.status="RunnerCostReactions" -> DrainRunnerCost
              [] flow.status="RunnerEffect" -> CompleteRunnerAction
              [] flow.status="RunnerActionReactions" -> DrainRunnerAction
              [] flow.status="RunnerNoAction" -> AdvanceRunnerTo("RunnerPhaseEnd")
              [] flow.status="RunnerPhaseEnd" -> MarkRunnerPhaseEnd
              [] flow.status="RunnerPhaseReactions" -> DrainRunnerPhase
              [] flow.status="RunnerPhaseComplete" -> AdvanceRunnerTo("RunnerDiscard")
              [] flow.status="RunnerDiscard" -> DiscardRunner
              [] flow.status="RunnerLoseClicks" -> LoseRunnerClicks
              [] flow.status="RunnerFormalEnd" -> MarkRunnerEnd
              [] flow.status="RunnerEndReactions" -> DrainRunnerEnd
              [] flow.status="RunnerHandoff" -> ToSecondDefender
              [] flow.status="SecondHandoffCheckpoint" -> SecondHandoffCheckpoint
              [] flow.status="SecondAllot" -> SecondDefenderAllot
              [] flow.status="SecondRefill" -> SecondDefenderRefill
              [] flow.status="SecondBegin" -> SecondDefenderBegin
              [] flow.status="SecondBeginReactions" -> SecondDefenderDrain
              [] OTHER -> SecondDrawStep

RoundNext == RoundMove \/ (RoundFinished /\ UNCHANGED roundVars)
RoundSpec == RoundInit /\ [][RoundNext]_roundVars /\ WF_roundVars(RoundMove)
EventuallySecondActionOrTerminal == <>RoundFinished

BeforeRunner == round.entry= <<>>
FirstDefenderPreserved ==
    IF BeforeRunner THEN UpstreamChecks /\ DiscardPosition /\ DiscardMovement /\ FinalPaidWindow
                             /\ DiscardTiming /\ SecretChoicePrivacy /\ TerminalPosition
    ELSE TRUE

RunnerPaidOrder ==
    IF flow.status \notin {"RoundPaidCheckpoint","RoundPaidReady"} THEN TRUE ELSE
    LET h == flow.history
        n == Len(h)
        next(i) == IF i=1 THEN cursor.turn.owner
                   ELSE IF h[i-1].choice="Pass" THEN TurnOtherPlayer5(h[i-1].seat) ELSE h[i-1].seat
        ready == flow.status="RoundPaidReady"
        site == IF InRunnerTurn THEN RunnerStepInfo5(cursor.step) ELSE CorpStepInfo5(cursor.step)
        ctx == [route |-> "Paid",open |-> TRUE,kind |-> "Paid",priority |-> flow.priority,
                step |-> cursor.step,nonIceRezAllowed |-> "Rez" \in site.options,approachedIce |-> 0]
        probe(k) == [form |-> "Card",side |-> Corp,installed |-> TRUE,zone |-> "Play",
                     face |-> "Down",kind |-> k]
    IN /\ flow.priority=next(n+1)
       /\ \A i \in 1..n : h[i].seat=next(i)
       /\ IF n<2 THEN TRUE ELSE ~(h[n-1].choice="Pass" /\ h[n].choice="Pass")
       /\ flow.passSeen=(IF n=0 THEN FALSE ELSE h[n].choice="Pass")
       /\ flow.checkpoints=n+(IF ready THEN 1 ELSE 0)
       /\ site.options=(IF InRunnerTurn THEN {"PaidAbility","Rez"} ELSE {"PaidAbility","Rez","Score"})
       /\ \A k \in {"Asset","Upgrade","Ice","Agenda"} :
              RezPermission8(1,probe(k),ctx)=(flow.priority=Corp /\ k \in {"Asset","Upgrade"})

RunnerOrder ==
    IF BeforeRunner THEN TRUE ELSE
    LET entry == round.entry[3].turn
        phaseFinished == round.phaseDrained
        finalWindow == Len(round.windows)=7
        loops == Len(round.windows)-1-(IF finalWindow THEN 1 ELSE 0)
        expectedActionCount == RunnerDefaultAllotment5
        paidActions == round.completed+(IF flow.status \in {"RunnerCostReactions","RunnerEffect"} THEN 1 ELSE 0)
    IN /\ round.windows[1]="5.7.1b"
       /\ \A i \in 2..(1+loops) : round.windows[i]="5.7.1e"
       /\ (loops>0 => round.beginDrained)
       /\ (round.begun#{} => round.refill)
       /\ (round.beginDrained => round.begun={TurnBeginEvent5(entry)})
       /\ round.completed \in round.drained..(round.drained+1)
       /\ loops \in round.drained..(round.drained+1)
       /\ flow.clicks[Runner]=round.entry[2].clicks[Runner]+expectedActionCount-paidActions
       /\ (phaseFinished => /\ round.drained=expectedActionCount
                            /\ loops=expectedActionCount+1 /\ flow.clicks[Runner]=0)
       /\ (finalWindow => /\ round.windows[7]="5.7.2b" /\ phaseFinished /\ flow.winner#Corp)
       /\ (round.endDrained => /\ finalWindow
                                /\ round.ending=TurnEndEvents5([entry EXCEPT !.begunCounts[Runner]=@+1]))
       /\ IF InRunnerTurn THEN
             /\ RunnerProcedureValid5(cursor) /\ ~HasDrawPhase5(Runner)
             /\ cursor.turn.formalBegun=(round.begun#{})
             /\ cursor.turn.formalEnded=(round.ending#{})
             /\ cursor.turn.begunCounts=[entry.begunCounts EXCEPT ![Runner]=@+IF cursor.turn.formalBegun THEN 1 ELSE 0]
          ELSE round.endDrained

RunnerZones ==
    IF BeforeRunner THEN TRUE ELSE
    LET before == round.entry[1]
        h == before.hand[Runner]
        entryFlow == round.entry[2]
        discardReached == Len(round.windows)=7 \/ (InRunnerTurn /\ flow.winner=Corp)
        expectedSize == IF ~discardReached \/ SkippedRunnerDiscard \/ RunnerMaximum<0
                           \/ Len(h)<=RunnerMaximum THEN 0 ELSE Len(h)-RunnerMaximum
        restored == IF round.returned=0 THEN <<>> ELSE <<round.returned>>
    IN /\ board.deck[Runner]=before.deck[Runner]
       /\ round.selected \subseteq SetupRange(h)
       /\ Cardinality(round.selected)=expectedSize
       /\ round.checked=(discardReached /\ ~SkippedRunnerDiscard)
       /\ board.hand[Runner]=RetainHand(h,round.selected) \o restored
       /\ round.heap=RetainHand(DiscardedHand(h,round.selected),SetupRange(restored))
       /\ (round.returned#0 => round.fixture="LateReturn" /\ round.endDrained /\ Len(board.hand[Runner])=RunnerMaximum+1)
       /\ round.batch=(IF expectedSize=0 THEN {} ELSE {DiscardBatchEvent5(Runner,round.selected)})
       /\ (flow.winner=Corp)=(discardReached /\ ~SkippedRunnerDiscard /\ RunnerMaximum<0)
       /\ \A c \in SetupRange(round.heap) :
              DiscardArrivalFace4(Runner,"RunnerHand","Discard",FALSE)="Up"
       /\ Len(board.deck[Runner] \o board.hand[Runner] \o round.heap)=45
       /\ SetupRange(board.deck[Runner] \o board.hand[Runner] \o round.heap)=46..90
       /\ \A p \in SetupPlayers :
            LET paid == IF p \in flow.used \ entryFlow.used THEN 1 ELSE 0
                credits == IF p=Runner THEN round.completed+(IF round.beginDrained /\ Enhanced THEN 1 ELSE 0) ELSE 0
            IN board.pool[p]=before.pool[p]+paid+credits
       /\ board.identity=before.identity /\ board.extras=before.extras
       /\ flow.discard=entryFlow.discard
       /\ IF InRunnerTurn THEN /\ board.deck[Corp]=before.deck[Corp] /\ board.hand[Corp]=before.hand[Corp]
                                /\ flow.clicks[Corp]=entryFlow.clicks[Corp] /\ flow.aside=entryFlow.aside
          ELSE TRUE

RunnerObservation(viewer) ==
    [ownHand |-> board.hand[viewer], runnerHandCount |-> Len(board.hand[Runner]),
     publicHeap |-> [c \in SetupRange(round.heap) |-> CardFaces[c].name]]
PublicRunnerDiscard ==
    IF BeforeRunner THEN TRUE ELSE
      /\ RunnerObservation(Corp).publicHeap=RunnerObservation(Runner).publicHeap
      /\ DOMAIN RunnerObservation(Corp).publicHeap=SetupRange(round.heap)
      /\ \A c \in SetupRange(round.heap) : RunnerObservation(Corp).publicHeap[c]=CardFaces[c].name

SecondDefenderPosition ==
    IF round.handoff= <<>> THEN TRUE ELSE
    LET h == round.handoff[1]
        f == round.handoff[2]
        ending == round.handoff[3]
        initial == OpenTurn5(Corp,ending.turn.id+1,ending.turn.begunCounts)
        drawReached == flow.status \in DrawStages
        postDraw == flow.status \in {"DrawComplete","PhaseComplete","Action"}
        take == IF Len(h.deck[Corp])=0 THEN <<>> ELSE Take(h.deck[Corp],1)
        awaitingAllot == flow.status \in {"SecondHandoffCheckpoint","SecondAllot"}
    IN /\ round.endDrained /\ ending.turn.formalEnded /\ ending.step="5.7.2e"
       /\ h.deck=round.entry[1].deck /\ h.hand[Corp]=round.entry[1].hand[Corp]
       /\ CorpProcedureValid5(cursor)
       /\ cursor.turn.id=initial.id /\ cursor.turn.formalBegun=(round.secondBegin#{})
       /\ cursor.turn.begunCounts=[initial.begunCounts EXCEPT ![Corp]=@+IF cursor.turn.formalBegun THEN 1 ELSE 0]
       /\ (cursor.turn.formalBegun => round.secondBegin={TurnBeginEvent5(initial)})
       /\ (awaitingAllot => board=h /\ cursor=OpenCorpProcedure5(initial))
       /\ flow.clicks[Corp]=f.clicks[Corp]+IF awaitingAllot THEN 0 ELSE CorpDefaultAllotment5
       /\ IF drawReached THEN
             /\ round.secondDrained /\ DrawComparison
             /\ flow.beforeDeck=h.deck[Corp] /\ flow.beforeHand=h.hand[Corp]
             /\ board.deck[Corp]=Drop(h.deck[Corp],Len(take))
             /\ board.hand[Corp]=h.hand[Corp] \o (IF postDraw THEN take ELSE <<>>)
             /\ (RoundFinished => (flow.winner=Runner)=(take= <<>>))
          ELSE /\ board.deck=h.deck /\ board.hand[Corp]=h.hand[Corp]

AbsorbingRoundEnd ==
    RoundFinished => ~ENABLED RoundMove
=============================================================================
