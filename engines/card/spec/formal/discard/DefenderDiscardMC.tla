---------------------------- MODULE DefenderDiscardMC --------------------------
EXTENDS DefenderActionMC

VARIABLE discardState
discardVars == <<phaseVars, discardState>>
EmptyDiscardState ==
    [fixture |-> "Pending", entry |-> <<>>, selected |-> {}, archivedDown |-> {},
     checked |-> FALSE, batch |-> {}, ending |-> {}, startClicks |-> 0,
     startIdentity |-> 0, turnReaction |-> FALSE, phaseReaction |-> FALSE,
     endingCheckpoint |-> FALSE, handoffCheckpoint |-> FALSE]
DiscardInit == ActionInit /\ discardState=EmptyDiscardState
BeforeDiscard == discardState.fixture="Pending"
DiscardFixtures ==
    IF profile="Ordinary" /\ mode="Plain" THEN {"Standard","Equal","Below","Skip","Negative"}
    ELSE {"Standard"}
DiscardMaximum(f, size) ==
    MaximumHandSize5(Corp,0,CASE f="Negative" -> -6
                             [] f="Equal" -> size-5
                             [] f="Below" -> size-4
                             [] OTHER -> 0)
RetainHand(hand, selected) == SelectSeq(hand,LAMBDA c : c \notin selected)
DiscardedHand(hand, selected) == SelectSeq(hand,LAMBDA c : c \in selected)
NewArchiveFaces(cards) == [c \in cards |-> "Down"]
DiscardFromHQ ==
    /\ flow.status="DiscardEntry" /\ BeforeDiscard
    /\ \E f \in DiscardFixtures :
       LET hand == board.hand[Corp]
           h == SetupRange(hand)
           old == [hand |-> h, discard |-> SetupRange(flow.discard),
                   faces |-> [c \in h |-> "Up"]]
           checked == f#"Skip"
           maximum == DiscardMaximum(f,Len(hand))
       IN \E selected \in SUBSET h :
           LET now == [hand |-> h \ selected, discard |-> old.discard \cup selected,
                       faces |-> [c \in h |-> IF c \in selected THEN "Down" ELSE old.faces[c]]]
               batch == IF selected={} THEN {} ELSE {DiscardBatchEvent5(Corp,selected)}
           IN /\ CorpDiscardAtStep5(cursor,old,now,~checked,maximum,selected,checked,"None",batch)
              /\ Advance
              /\ board'=[board EXCEPT !.hand[Corp]=RetainHand(hand,selected)]
              /\ flow'=[flow EXCEPT !.discard=@ \o DiscardedHand(hand,selected),
                           !.status="PaidCheckpoint", !.priority=Corp, !.passSeen=FALSE,
                           !.checkpoints=0, !.history= <<>>]
              /\ discardState'=[discardState EXCEPT !.fixture=f,!.entry= <<board,flow,cursor>>,
                                  !.selected=selected, !.batch=batch, !.checked=checked,
                                  !.archivedDown=selected, !.startClicks=flow.clicks[Corp],
                                  !.startIdentity=board.identity[Corp]]
ClearDefenderClicks ==
    LET clicks == [flow.clicks EXCEPT ![Corp]=IF @>0 THEN 0 ELSE @]
    IN /\ CorpLoseClicksAtStep5(cursor,flow.clicks,clicks)
       /\ Advance /\ UNCHANGED <<board,discardState>>
       /\ flow'=[flow EXCEPT !.clicks=clicks, !.status="DiscardClickCheckpoint"]
DiscardCheckpoint(next) ==
    /\ UNCHANGED <<board,cursor>>
    /\ flow'=[flow EXCEPT !.status=next]
MarkDefenderTurnEnd ==
    LET t == [cursor.turn EXCEPT !.formalEnded=TRUE]
        ending == TurnEndEvents5(cursor.turn)
    IN /\ cursor'=[cursor EXCEPT !.turn=t]
       /\ CorpFormalEndAtStep5(cursor,cursor',ending)
       /\ UNCHANGED board
       /\ flow'=[flow EXCEPT !.status="DiscardEndCheckpoint"]
       /\ discardState'=[discardState EXCEPT !.ending=ending]
DiscardEndEvent ==
    IF cursor.step="5.6.3d" /\ cursor.turn.formalEnded /\ discardState.ending=TurnEndEvents5(cursor.turn)
       /\ flow.status="DiscardPhaseReaction" /\ discardState.endingCheckpoint /\ ~discardState.phaseReaction
    THEN "CorpDiscardPhaseEnd"
    ELSE "None"
ProvidedMelies(b) == b.extras[Corp] \cup {b.identity[Corp]}
PresentedMelies(b) ==
    [MeliesPresentation(b.identity[Corp],ProvidedMelies(b))
        EXCEPT !.face[b.identity[Corp]]=b.identityFace[Corp],
               !.front[b.identity[Corp]]=b.identityFront[Corp]]
ResolveDefenderTurnEnd ==
    /\ discardState.ending=TurnEndEvents5(cursor.turn)
    /\ board'=[board EXCEPT !.pool[Corp]=@+(IF mode="Effects" THEN 1 ELSE 0)]
    /\ discardState'=[discardState EXCEPT !.turnReaction=TRUE]
    /\ UNCHANGED cursor
    /\ flow'=[flow EXCEPT !.status="DiscardPhaseReaction"]
ResolveDefenderDiscardEnd ==
    /\ DiscardEndEvent="CorpDiscardPhaseEnd"
    /\ IF UsesMelies(profile)
       THEN LET before == PresentedMelies(board)
                provided == ProvidedMelies(board)
            IN \E chosen \in MeliesMenu(DiscardEndEvent,before,Corp,provided) :
                LET after == MeliesPresentation(chosen,provided)
                IN /\ MeliesResolve(DiscardEndEvent,before,after,provided,chosen,CardFaces)
                   /\ board'=[board EXCEPT !.identity[Corp]=after.active,
                                  !.extras[Corp]=after.outside,
                                  !.identityFace[Corp]=after.face[chosen],
                                  !.identityFront[Corp]=after.front[chosen]]
       ELSE UNCHANGED board
    /\ discardState'=[discardState EXCEPT !.phaseReaction=TRUE]
    /\ UNCHANGED cursor
    /\ flow'=[flow EXCEPT !.status="DiscardEndDrained"]
FinishDefenderDiscardEnd ==
    /\ Advance /\ UNCHANGED <<board,discardState>>
    /\ flow'=[flow EXCEPT !.status="DiscardHandoff"]
HandoffToRunner ==
    /\ cursor'=OpenRunnerProcedure5(OpenTurn5(Runner,cursor.turn.id+1,cursor.turn.begunCounts))
    /\ Advance /\ UNCHANGED <<board,discardState>>
    /\ flow'=[flow EXCEPT !.status="DiscardHandoffCheckpoint"]
DefenderDiscardStep ==
    /\ UNCHANGED <<profile,installed,decisions,mode,allotment,loop>>
    /\ CASE flow.status="DiscardEntry" -> DiscardFromHQ
         [] flow.status="PaidCheckpoint" -> PaidCheckpoint /\ UNCHANGED discardState
         [] flow.status="PaidReady" -> PaidChoiceAt("DiscardClickLoss") /\ UNCHANGED discardState
         [] flow.status="DiscardClickLoss" -> ClearDefenderClicks
         [] flow.status="DiscardClickCheckpoint" -> DiscardCheckpoint("DiscardFormalEnd") /\ UNCHANGED discardState
         [] flow.status="DiscardFormalEnd" -> MarkDefenderTurnEnd
         [] flow.status="DiscardEndCheckpoint" ->
                /\ DiscardCheckpoint("DiscardTurnReaction")
                /\ discardState'=[discardState EXCEPT !.endingCheckpoint=TRUE]
         [] flow.status="DiscardTurnReaction" -> ResolveDefenderTurnEnd
         [] flow.status="DiscardPhaseReaction" -> ResolveDefenderDiscardEnd
         [] flow.status="DiscardEndDrained" -> FinishDefenderDiscardEnd
         [] flow.status="DiscardHandoff" -> HandoffToRunner
         [] flow.status="DiscardHandoffCheckpoint" ->
                /\ DiscardCheckpoint("RunnerEntry")
                /\ discardState'=[discardState EXCEPT !.handoffCheckpoint=TRUE]
         [] OTHER -> FALSE
DiscardFinished == flow.status \in {"GameOver","RunnerEntry"}
AdvanceDiscardGame ==
    /\ ~DiscardFinished
    /\ IF BeforeDiscard /\ flow.status#"DiscardEntry"
       THEN AdvanceGame /\ UNCHANGED discardState
       ELSE DefenderDiscardStep
DiscardNext == AdvanceDiscardGame \/ (DiscardFinished /\ UNCHANGED discardVars)
DiscardSpec == DiscardInit /\ [][DiscardNext]_discardVars /\ WF_discardVars(AdvanceDiscardGame)
ReachesRunnerOrTerminal == <>DiscardFinished

UpstreamChecks == BeforeDiscard => Inventory /\ LoopOrder /\ ResourceBalance /\ ActionDraw /\ AtBoundary
DiscardPosition ==
    IF BeforeDiscard THEN TRUE ELSE
    LET old == discardState.entry[1]
        initialFlow == discardState.entry[2]
        newlyUsed(p) == IF p \in flow.used \ initialFlow.used THEN 1 ELSE 0
        gain(p) == IF p=Corp /\ mode="Effects" /\ discardState.turnReaction THEN 1 ELSE 0
    IN /\ Inventory
       /\ board.deck=old.deck /\ board.hand[Runner]=old.hand[Runner]
       /\ board.identity[Runner]=old.identity[Runner] /\ board.extras[Runner]=old.extras[Runner]
       /\ flow.aside=initialFlow.aside
       /\ \A p \in SetupPlayers :
             /\ board.pool[p]=old.pool[p]+newlyUsed(p)+gain(p)
             /\ flow.hosted[p]=initialFlow.hosted[p]-newlyUsed(p)
       /\ flow.clicks[Runner]=initialFlow.clicks[Runner]
DiscardMovement ==
    IF BeforeDiscard THEN TRUE ELSE
    LET h == discardState.entry[1].hand[Corp]
        a == discardState.entry[2].discard
        selected == discardState.selected
        fixture == discardState.fixture
        max == DiscardMaximum(fixture,Len(h))
        expected == IF fixture="Skip" \/ Len(h)<=max THEN 0 ELSE IF max<0 THEN Len(h) ELSE Len(h)-max
    IN /\ discardState.checked=(fixture#"Skip")
       /\ selected \subseteq SetupRange(h) /\ Cardinality(selected)=expected
       /\ board.hand[Corp]=RetainHand(h,selected)
       /\ flow.discard=a \o DiscardedHand(h,selected)
       /\ discardState.archivedDown=selected
       /\ \A c \in selected : NewArchiveFaces(discardState.archivedDown)[c]
                                      =DiscardArrivalFace4(Corp,"CorpHand","Discard",TRUE)
       /\ discardState.batch=IF expected=0 THEN {} ELSE {DiscardBatchEvent5(Corp,selected)}
DiscardWindowOpen == flow.status \in {"PaidReady","PaidCheckpoint"}
FinalPaidWindow ==
    IF BeforeDiscard THEN TRUE ELSE
    /\ PaidOrderAt(~DiscardWindowOpen)
    /\ IF DiscardWindowOpen
       THEN LET site == CorpStepInfo5(cursor.step)
                ctx == [route |-> "Paid",open |-> TRUE,kind |-> "Paid",priority |-> flow.priority,
                        step |-> cursor.step,nonIceRezAllowed |-> "Rez" \in site.options,
                        approachedIce |-> 0]
                probe(k) == [form |-> "Card",side |-> Corp,installed |-> TRUE,zone |-> "Play",
                             face |-> "Down",kind |-> k]
            IN /\ site.options={"PaidAbility","Rez"} /\ site.rezNonIceOnly
               /\ \A k \in {"Asset","Upgrade","Ice","Agenda"} :
                    RezPermission8(1,probe(k),ctx)=(flow.priority=Corp /\ k \in {"Asset","Upgrade"})
       ELSE TRUE
DiscardTiming ==
    IF BeforeDiscard THEN TRUE ELSE
    LET stage == flow.status
        oldTurn == discardState.entry[3].turn
        handed == stage \in {"DiscardHandoffCheckpoint","RunnerEntry"}
        formal == stage \in {"DiscardEndCheckpoint","DiscardTurnReaction","DiscardPhaseReaction",
                             "DiscardEndDrained","DiscardHandoff"} \/ handed
        throughWindow == DiscardWindowOpen \/ stage="DiscardClickLoss"
    IN /\ cursor.step=CASE DiscardWindowOpen -> "5.6.3b"
                        [] stage="DiscardClickLoss" -> "5.6.3c"
                        [] stage="DiscardHandoff" -> "5.6.3e"
                        [] handed -> "5.7.1a"
                        [] OTHER -> "5.6.3d"
       /\ flow.clicks[Corp]=(IF throughWindow THEN discardState.startClicks ELSE 0)
       /\ discardState.ending=(IF formal THEN TurnEndEvents5(oldTurn) ELSE {})
       /\ discardState.endingCheckpoint=(formal /\ stage#"DiscardEndCheckpoint")
       /\ discardState.turnReaction=(stage \in {"DiscardPhaseReaction","DiscardEndDrained","DiscardHandoff"} \/ handed)
       /\ discardState.phaseReaction=(stage \in {"DiscardEndDrained","DiscardHandoff"} \/ handed)
       /\ discardState.handoffCheckpoint=(stage="RunnerEntry")
       /\ IF handed THEN
               RunnerProcedureValid5(cursor) /\ cursor=OpenRunnerProcedure5(OpenTurn5(Runner,oldTurn.id+1,oldTurn.begunCounts))
          ELSE CorpProcedureValid5(cursor) /\ cursor.turn=[oldTurn EXCEPT !.formalEnded=formal]
DefenderDiscardObservation(b, viewer) ==
    [status |-> flow.status, turn |-> cursor.turn, step |-> cursor.step,
     ownHand |-> b.hand[viewer], pools |-> b.pool,
     hqCount |-> Len(b.hand[Corp]), archiveCount |-> Len(flow.discard),
     downCount |-> Cardinality(discardState.archivedDown),
     identity |-> MeliesObservation(DiscardEndEvent,PresentedMelies(b),viewer,ProvidedMelies(b),CardFaces)]
SecretChoicePrivacy ==
    IF BeforeDiscard \/ ~UsesMelies(profile) THEN TRUE ELSE
    LET provided == ProvidedMelies(board)
        id == PresentedMelies(board)
        event == DiscardEndEvent
    IN /\ provided=ProvidedMelies(discardState.entry[1])
       /\ board.identity[Corp] \in provided
       /\ board.identityFace[Corp]="Up" /\ board.identityFront[Corp]
       /\ (~discardState.phaseReaction => board.identity[Corp]=discardState.startIdentity)
       /\ MeliesMenu(event,id,Corp,provided)=(IF event="CorpDiscardPhaseEnd" THEN provided ELSE {})
       /\ MeliesMenu(event,id,Runner,provided)={}
       /\ DefenderDiscardObservation(board,Corp).identity.identity.ownerBack=CardFaces[board.identity[Corp]].back
       /\ \A c \in provided :
            DefenderDiscardObservation(board,Runner) =
              DefenderDiscardObservation([board EXCEPT !.identity[Corp]=c,
                                            !.extras[Corp]=provided \ {c}],Runner)
TerminalPosition ==
    flow.status="GameOver" => BeforeDiscard /\ flow.winner=Runner /\ ~ENABLED AdvanceDiscardGame
=============================================================================
