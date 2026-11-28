----------------------------- MODULE DefenderActionMC --------------------------
EXTENDS OpeningDrawMC

VARIABLES allotment, loop
phaseVars == <<allVars, allotment, loop>>
IdleAction == NewAction5(0,Corp,BasicActionKey5(Corp,"GainCredit"))
InitialLoop ==
    [windows |-> 0, starts |-> 0, finishes |-> 0, drained |-> 0,
     bonus |-> FALSE, forced |-> FALSE, frame |-> IdleAction, entryPool |-> Seats(0),
     entryUses |-> {}, endEvents |-> 0, draws |-> 0, reactionGains |-> 0, endGain |-> 0]
ActionInit ==
    /\ OpeningInit /\ loop=InitialLoop
    /\ allotment \in IF mode="Effects" THEN {0,3} ELSE {3}
BeforeAction ==
    /\ loop.windows=0 /\ flow.status \notin {"Action","GameOver"}
    /\ IF flow.status="Allot"
       THEN AllotAt(allotment) /\ UNCHANGED <<profile,installed,decisions,mode>>
       ELSE Move
    /\ UNCHANGED loop

StartWindow ==
    /\ flow.status \in {"Action","ReturnToWindow"}
    /\ IF flow.status="Action" THEN UNCHANGED cursor ELSE Advance
    /\ UNCHANGED board
    /\ flow'=[flow EXCEPT !.status="PaidCheckpoint",!.history= <<>>,!.checkpoints=0,
                        !.priority=Corp,!.passSeen=FALSE]
    /\ loop'=[loop EXCEPT !.windows=@+1,
                !.entryPool=IF loop.windows=0 THEN board.pool ELSE @,
                !.entryUses=IF loop.windows=0 THEN flow.used ELSE @]

\* A once-per-game synthetic paid ability in the Effects profile costs a pool
\* credit and grants one click. It is offered in the loop at zero clicks.
BuyClick ==
    /\ mode="Effects" /\ flow.priority=Corp /\ flow.clicks[Corp]=0
    /\ ~loop.bonus /\ board.pool[Corp]>0
    /\ board'=[board EXCEPT !.pool[Corp]=@-1] /\ UNCHANGED cursor
    /\ loop'=[loop EXCEPT !.bonus=TRUE]
    /\ flow'=[flow EXCEPT !.clicks[Corp]=@+1,!.passSeen=FALSE,!.status="PaidCheckpoint",
                  !.history=Append(@,[seat |-> Corp,choice |-> "Use"])]

Latch ==
    /\ CorpLatchDecision5(cursor,cursor',flow.clicks[Corp],TRUE)
    /\ flow'=[flow EXCEPT !.status=IF cursor'.decision="Action" THEN "TakeAction" ELSE "SkipToEnd"]
    /\ UNCHANGED <<loop,board>>
StartAction ==
    \E kind \in CASE mode="Effects" -> {"GainCredit","Terminal"}
                     [] mode="Plain" -> {"GainCredit","Draw"} [] OTHER -> {"GainCredit"} :
       LET key == IF kind#"Terminal" THEN BasicActionKey5(Corp,kind)
                  ELSE CardActionKey5(board.identity[Corp],"EndPhase")
           frame == NewAction5(loop.starts+1,Corp,key)
       IN /\ cursor.step="5.6.2b" /\ cursor.decision="Action" /\ flow.clicks[Corp]>0
          /\ ActionStart5(cursor.turn,Corp,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,TRUE,
                          loop.starts=loop.finishes,loop.starts+1,key,frame)
          /\ flow'=[flow EXCEPT !.clicks[Corp]=@-1,!.status="CostCheckpoint"]
          /\ loop'=[loop EXCEPT !.starts=@+1,!.frame=frame]
          /\ UNCHANGED <<board,cursor>>
AfterCost ==
    LET f == [loop.frame EXCEPT !.status="Effects"] IN
    /\ ActionEffectsBegin5(loop.frame,f,TRUE)
    /\ loop'=[loop EXCEPT !.frame=f]
    /\ flow'=[flow EXCEPT !.status="ResolveAction"]
    /\ UNCHANGED <<board,cursor>>
FinishCredit ==
    LET f == [loop.frame EXCEPT !.status="Complete"] IN
    /\ ActionComplete5(loop.frame,f,TRUE) /\ ActionAllowsAdvance5(f)
    /\ board'=[board EXCEPT !.pool[Corp]=@+1]
    /\ loop'=[loop EXCEPT !.frame=f,!.finishes=@+1]
    /\ UNCHANGED cursor /\ flow'=[flow EXCEPT !.status="AfterAction"]
StartBasicDraw ==
    LET d == board.deck[Corp]
    IN /\ Len(d)>0
       /\ board'=[board EXCEPT !.deck[Corp]=Tail(d)]
       /\ flow'=[flow EXCEPT !.aside= <<Head(d)>>, !.beforeHand=board.hand[Corp],
                      !.beforeDeck=d, !.status="BasicDrawCheckpoint"]
       /\ UNCHANGED <<cursor,loop>>
BasicCheckpoint ==
    /\ UNCHANGED <<board,cursor,loop>>
    /\ flow'=[flow EXCEPT !.status="BasicDrawReturn"]
FinishBasicDraw ==
    LET f == [loop.frame EXCEPT !.status="Complete"] IN
    /\ ActionComplete5(loop.frame,f,TRUE)
    /\ board'=[board EXCEPT !.hand[Corp]=@ \o flow.aside]
    /\ loop'=[loop EXCEPT !.frame=f,!.finishes=@+1,!.draws=@+1]
    /\ flow'=[flow EXCEPT !.status="AfterAction",!.aside= <<>>]
    /\ UNCHANGED cursor
CompletionReactions ==
    /\ ActionCompletionReactionStep5(Corp)="After5.6.2b"
    /\ Advance
    /\ LET gain == IF mode="Effects" THEN 1 ELSE 0 IN
       /\ board'=[board EXCEPT !.pool[Runner]=@+gain]
       /\ loop'=[loop EXCEPT !.drained=@+1,!.reactionGains=@+gain]
    /\ flow'=[flow EXCEPT !.status="ReturnToWindow"]

\* Recovered forced-end projection for the one resolving fixture action.
ForcedInput ==
    [turn |-> cursor.turn, ending |-> FALSE, step |-> cursor.step,
     remainingSteps |-> <<"5.6.2c","5.6.2a">>, openWindows |-> {"Action"},
     priority |-> "none", pending |-> {}, pendingWindow |-> NoEntries,
     completedActions |-> {}, completedAbilities |-> {},
     resolvingActions |-> {loop.frame.id}, resolvingAbilities |-> {"EndPhase"},
     checkpointDue |-> FALSE]
ForcedCheckpoint ==
    [ForcedInput EXCEPT !.ending=TRUE, !.step="EndingCheckpoint", !.remainingSteps= <<>>,
       !.openWindows={}, !.completedActions={loop.frame.id}, !.completedAbilities={"EndPhase"},
       !.resolvingActions={}, !.resolvingAbilities={}, !.checkpointDue=TRUE]
ForcedReactions == [ForcedCheckpoint EXCEPT !.step="EndingReactions",!.checkpointDue=FALSE]
ForceEnd ==
    /\ ForceActionPhaseEnd5(ForcedInput,ForcedCheckpoint,Corp,TRUE,{ActionPhaseEndEvent5(cursor.turn)})
    /\ loop'=[loop EXCEPT !.forced=TRUE,!.endEvents=@+1,!.finishes=@+1,!.frame.status="Complete"]
    /\ cursor'=[cursor EXCEPT !.phaseEndMet=TRUE]
    /\ flow'=[flow EXCEPT !.status="EndCheckpoint"] /\ UNCHANGED board
FormalEnd ==
    /\ CorpActionPhaseEndAtStep5(cursor,cursor',{ActionPhaseEndEvent5(cursor.turn)})
    /\ loop'=[loop EXCEPT !.endEvents=@+1]
    /\ flow'=[flow EXCEPT !.status="EndCheckpoint"] /\ UNCHANGED board
EndCheckpoint ==
    /\ IF loop.forced THEN ActionPhaseEndCheckpoint5(ForcedCheckpoint,ForcedReactions,TRUE) ELSE TRUE
    /\ UNCHANGED <<board,cursor,loop>> /\ flow'=[flow EXCEPT !.status="EndReactions"]
ResolveEndReaction ==
    LET gain == IF mode="Effects" THEN 1 ELSE 0 IN
    /\ board'=[board EXCEPT !.pool[Corp]=@+gain]
    /\ loop'=[loop EXCEPT !.endGain=gain]
    /\ UNCHANGED cursor /\ flow'=[flow EXCEPT !.status="EndDrained"]
EndReactions ==
    /\ IF loop.forced THEN
           /\ LET done == [ForcedReactions EXCEPT !.turn.phase="Discard",!.ending=FALSE,!.step="DiscardStep"]
              IN ActionPhaseEndDrain5(ForcedReactions,done,TRUE)
           /\ cursor'=[cursor EXCEPT !.turn.phase="Discard",!.step="5.6.3a",!.decision="None"]
       ELSE Advance
    /\ flow'=[flow EXCEPT !.status=IF loop.forced THEN "DiscardEntry" ELSE "PhaseDone"]
    /\ UNCHANGED <<board,loop>>

ActionStep ==
    /\ UNCHANGED <<profile,installed,decisions,mode>>
    /\ CASE flow.status \in {"Action","ReturnToWindow"} -> StartWindow
         [] flow.status="PaidCheckpoint" -> PaidCheckpoint /\ UNCHANGED loop
         [] flow.status="PaidReady" -> (PaidChoiceAt("Decision") /\ UNCHANGED loop) \/ BuyClick
         [] flow.status="Decision" -> Latch
         [] flow.status="TakeAction" -> StartAction
         [] flow.status="CostCheckpoint" -> AfterCost
         [] flow.status="ResolveAction" ->
                 CASE loop.frame.key=BasicActionKey5(Corp,"GainCredit") -> FinishCredit
                   [] loop.frame.key=BasicActionKey5(Corp,"Draw") -> StartBasicDraw
                   [] OTHER -> ForceEnd
         [] flow.status="BasicDrawCheckpoint" -> BasicCheckpoint
         [] flow.status="BasicDrawReturn" -> FinishBasicDraw
         [] flow.status="AfterAction" -> CompletionReactions
         [] flow.status="SkipToEnd" ->
                Advance /\ flow'=[flow EXCEPT !.status="FormalEnd"] /\ UNCHANGED <<board,loop>>
         [] flow.status="FormalEnd" -> FormalEnd
         [] flow.status="EndCheckpoint" -> EndCheckpoint
         [] flow.status="EndReactions" -> ResolveEndReaction
         [] flow.status="EndDrained" -> EndReactions
         [] flow.status="PhaseDone" ->
                Advance /\ flow'=[flow EXCEPT !.status="DiscardEntry"] /\ UNCHANGED <<board,loop>>
         [] OTHER -> FALSE
Finished == flow.status \in {"GameOver","DiscardEntry"}
AdvanceGame ==
    /\ UNCHANGED allotment
    /\ IF loop.windows=0 /\ flow.status#"Action" THEN BeforeAction ELSE ActionStep
PhaseNext == AdvanceGame \/ (Finished /\ UNCHANGED phaseVars)
PhaseSpec == ActionInit /\ [][PhaseNext]_phaseVars /\ WF_phaseVars(AdvanceGame)
ReachesBoundary == <>Finished

WindowState == flow.status \in {"PaidReady","PaidCheckpoint"}
LoopOrder ==
    IF loop.windows=0 THEN TRUE ELSE
    /\ CorpProcedureValid5(cursor)
    /\ PaidOrderAt(~WindowState) /\ WindowPermissions
    /\ CASE WindowState -> cursor.step="5.6.2a" /\ loop.windows=loop.drained+1
         [] flow.status \in {"Decision","TakeAction","SkipToEnd","CostCheckpoint","ResolveAction","BasicDrawCheckpoint","BasicDrawReturn","AfterAction"} ->
                 cursor.step="5.6.2b" /\ loop.windows=loop.drained+1
         [] flow.status="ReturnToWindow" -> cursor.step="5.6.2c" /\ loop.windows=loop.drained
         [] flow.status="FormalEnd" -> cursor.step="5.6.2d" /\ flow.clicks[Corp]=0
         [] flow.status \in {"EndCheckpoint","EndReactions","EndDrained"} ->
                 cursor.turn.phase="Action" /\ loop.endEvents=1 /\ cursor.phaseEndMet
         [] flow.status="PhaseDone" -> cursor.step="5.6.2e"
         [] OTHER -> flow.status="DiscardEntry" /\ cursor.step="5.6.3a" /\ cursor.turn.phase="Discard"
    /\ (flow.status="TakeAction" => flow.clicks[Corp]>0 /\ cursor.decision="Action")
    /\ (flow.status="SkipToEnd" => flow.clicks[Corp]=0 /\ cursor.decision="End")
    /\ (flow.status \in {"CostCheckpoint","ResolveAction","BasicDrawCheckpoint","BasicDrawReturn","AfterAction"} => cursor.decision="Action")
    /\ (loop.endEvents=1 => flow.status \in {"EndCheckpoint","EndReactions","EndDrained","PhaseDone","DiscardEntry"})
ResourceBalance ==
    IF loop.windows=0 THEN TRUE ELSE
    LET newlyUsed(p) == IF p \in flow.used \ loop.entryUses THEN 1 ELSE 0
        bonus == IF loop.bonus THEN 1 ELSE 0
        ordinary == loop.finishes-loop.draws-(IF loop.forced THEN 1 ELSE 0)
    IN /\ flow.clicks[Corp]=allotment+bonus-loop.starts
       /\ board.pool[Corp]=loop.entryPool[Corp]+ordinary+newlyUsed(Corp)-bonus+loop.endGain
       /\ board.pool[Runner]=loop.entryPool[Runner]+loop.reactionGains+newlyUsed(Runner)
       /\ loop.endGain=(IF mode="Effects" /\ flow.status \in {"EndDrained","PhaseDone","DiscardEntry"} THEN 1 ELSE 0)
       /\ loop.reactionGains=(IF mode="Effects" THEN loop.drained ELSE 0)
       /\ loop.starts-loop.finishes=(IF flow.status \in {"CostCheckpoint","ResolveAction","BasicDrawCheckpoint","BasicDrawReturn"} THEN 1 ELSE 0)
ActionDraw ==
    IF loop.windows=0 \/ loop.frame.key#BasicActionKey5(Corp,"Draw") THEN TRUE ELSE
    LET batch == [OpenDrawBatch8(loop.frame.id,{Corp},[p \in {Corp} |-> 1],FALSE,Corp,loop.frame.id,"BasicDraw")
                  EXCEPT !.effective[Corp]=1,!.countsReady=TRUE]
        pre == [board.deck EXCEPT ![Corp]=flow.beforeDeck]
    IN CASE flow.status \in {"BasicDrawCheckpoint","BasicDrawReturn"} ->
              /\ board.hand[Corp]=flow.beforeHand /\ flow.aside= <<Head(flow.beforeDeck)>>
              /\ CompareSetAside(batch,pre,board.deck,flow.aside,TRUE)
         [] flow.status="AfterAction" ->
              /\ board.hand[Corp]=Append(flow.beforeHand,Head(flow.beforeDeck))
              /\ CompareHandReturn(batch,<<Head(flow.beforeDeck)>>,flow.beforeHand,board.hand[Corp],CardFaces)
         [] OTHER -> TRUE
AtBoundary ==
    IF flow.status="GameOver" THEN loop.windows=0 ELSE
    IF flow.status#"DiscardEntry" THEN TRUE ELSE
    /\ loop.starts=loop.finishes /\ loop.endEvents=1
    /\ IF loop.forced THEN loop.windows=loop.drained+1 /\ loop.starts=loop.drained+1
       ELSE flow.clicks[Corp]=0 /\ loop.drained=loop.starts /\ loop.windows=loop.starts+1
=============================================================================
