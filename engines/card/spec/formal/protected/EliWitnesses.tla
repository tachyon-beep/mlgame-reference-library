------------------------------- MODULE EliWitnesses --------------------------
EXTENDS EliRunMC

CONSTANT WitnessCase
BothTargetsAfterCost ==
    IF eli.stage#"BreakResolve" THEN FALSE ELSE
       /\ eli.breakOrder= <<>> /\ eli.encounter.broken={}
       /\ flow.clicks[Runner]=2 /\ eli.delay=0
       /\ PriorityPaymentMatches9(WindowTop9(eli.window),eli.breakPayment)
       /\ \A sub \in SubIds6(EliSubs) : ENABLED ResolveEliBreakTarget(sub)

CompletedCase ==
    IF WitnessCase="BothTargetsAfterCost" THEN BothTargetsAfterCost
    ELSE IF ~EliFinished THEN FALSE ELSE
    LET r == remote.run
        breaks == Len(eli.breakOrder)
        available == flow.clicks[Runner]
    IN CASE WitnessCase="UnrezzedJack" ->
                ~EliIsRezzed /\ r.jackedOut /\ eli.funding="Ordinary" /\ available=3
         [] WitnessCase="UnrezzedSteal" ->
                ~EliIsRezzed /\ r.successful /\ eli.funding="Ordinary" /\ available=3
         [] WitnessCase="RezzedJack" -> EliIsRezzed /\ r.jackedOut /\ breaks=2 /\ available=1
         [] WitnessCase="RezzedSteal" -> EliIsRezzed /\ r.successful /\ breaks=2 /\ available=1
         [] WitnessCase="ReverseBreak" -> EliIsRezzed /\ r.successful /\ eli.breakOrder= <<EliSubs[2],EliSubs[1]>>
         [] WitnessCase="NoBreak" -> EliIsRezzed /\ eli.stoppedBy=EliSubs[1] /\ breaks=0 /\ available=3
         [] WitnessCase="SecondStops" -> EliIsRezzed /\ eli.stoppedBy=EliSubs[2] /\ breaks=1 /\ available=2
         [] WitnessCase="FirstStops" -> EliIsRezzed /\ eli.stoppedBy=EliSubs[1] /\ breaks=1 /\ available=2
         [] WitnessCase="LowCorp" -> eli.funding="LowCorp" /\ eli.advances=3 /\ board.pool[Corp]=2
                                     /\ ~EliIsRezzed /\ r.successful /\ cursor.turn.id=4
         [] WitnessCase="OneClick" -> eli.delay=2 /\ breaks=1 /\ eli.stoppedBy#0 /\ available=0
         [] WitnessCase="NoClicks" -> eli.delay=3 /\ breaks=0 /\ eli.stoppedBy#0 /\ available=0
         [] OTHER -> FALSE

WitnessExcluded == ~CompletedCase
=============================================================================
