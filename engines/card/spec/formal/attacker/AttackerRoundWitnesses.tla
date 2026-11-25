--------------------------- MODULE AttackerRoundWitnesses ---------------------
EXTENDS AttackerRoundMC

CONSTANT WitnessCase
WitnessInit ==
    /\ RoundInit
    /\ mode=CASE WitnessCase="SecondDeckOut" -> "Last"
                [] WitnessCase="OpeningDeckOut" -> "Empty"
                [] OTHER -> "Plain"

CompletedWitness ==
    /\ RoundFinished
    /\ CASE WitnessCase="OpeningDeckOut" -> BeforeRunner /\ flow.winner=Runner
         [] WitnessCase="SecondDeckOut" ->
                round.handoff# <<>> /\ flow.winner=Runner /\ cursor.step="5.6.1e"
         [] OTHER ->
            /\ round.fixture=WitnessCase
            /\ CASE WitnessCase="Negative" ->
                     flow.winner=Corp /\ cursor.step="5.7.2a"
                     /\ round.checked /\ round.heap= <<>> /\ round.handoff= <<>>
                 [] OTHER ->
                      /\ flow.winner="None" /\ cursor.step="5.6.2a"
                      /\ round.windows= <<"5.7.1b","5.7.1e","5.7.1e","5.7.1e","5.7.1e","5.7.1e","5.7.2b">>
                      /\ cursor.turn.id=3 /\ cursor.turn.begunCounts= [Corp |-> 2,Runner |-> 1]
                      /\ CASE WitnessCase="Excess" -> round.checked /\ Cardinality(round.selected)=2
                                                   /\ DOMAIN RunnerObservation(Corp).publicHeap=round.selected
                           [] WitnessCase="Zero" -> round.checked /\ Len(round.heap)=5 /\ board.hand[Runner]= <<>>
                           [] WitnessCase="LateReturn" -> round.returned#0 /\ Len(board.hand[Runner])=4
                                                     /\ Len(round.heap)=1
                           [] WitnessCase \in {"SkipNegative","SkipExcess"} ->
                                 ~round.checked /\ Len(board.hand[Runner])=5 /\ round.heap= <<>>
                           [] OTHER -> round.checked /\ Len(board.hand[Runner])=5 /\ round.heap= <<>>

\* A failure of this invariant is a constructive reachability witness.
WitnessExcluded == ~CompletedWitness
=============================================================================
