---------------------------- MODULE RecoveryDraw ---------------------------
EXTENDS Section8MC
Probe(n, expectedWinner, canTransfer) ==
 LET corp == {"Corp"}
     amount == [p \in corp |-> 1]
     initial == OpenDrawBatch8(30,corp,amount,FALSE,"Corp",7,"ability7")
     effective == [p \in corp |-> n]
     locked == [initial EXCEPT !.effective = effective, !.countsReady = TRUE]
     decks == [p \in SetupPlayers |-> IF p = "Corp" THEN <<1>> ELSE <<>>]
     objects == [id \in {1} |-> LocationCardFixture8("CorpA","CorpDeck","Asset","Corp",id)]
     empty == [id \in {} |-> id]
     succ == [id \in {1} |-> 2]
     aside == [id \in {2} |-> [objects[1] EXCEPT !.zone = "SetAside", !.loc = "SetAside"]]
     drawn == [locked EXCEPT !.stage = "Checkpoint", !.initialDrawn["Corp"] = {2}, !.actualCounts["Corp"] = 1]
     transits == DrawAsideTransits8(empty,objects,{1},succ,locked)
     moved == BeginDrawBatch8(locked,drawn,objects,aside,decks,[p \in SetupPlayers |-> <<>>],
                              empty,transits,succ,{1},DrawStartEvents8(drawn))
 IN /\ LockDrawCounts8(initial,locked,effective,TRUE)
    /\ DrawDeckoutWinner8(locked,decks) = expectedWinner
    /\ moved = canTransfer
OneCase == block8 = 4
ProbeSpec == OneCase /\ [][Next8]_block8
ProbeChecks == DrawChecks8 /\ Probe(1,"None",TRUE) /\ Probe(2,"Runner",FALSE)
=============================================================================
