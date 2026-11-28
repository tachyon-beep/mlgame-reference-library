--------------------------- MODULE ScoreBoundaryMC ---------------------------
EXTENDS Section10
VARIABLE totals
Object(kind,zone) == [form |-> "Card",kind |-> kind,zone |-> zone]
Objects == [i \in 1..6 |->
    CASE i \in {1,2} -> Object("Agenda","CorpScore")
      [] i \in {3,4} -> Object("Agenda","RunnerScore")
      [] i=5 -> Object("Agenda","Play")
      [] OTHER -> Object("Upgrade","CorpScore")]
Points == [i \in 1..6 |->
    CASE i=1 -> 2 [] i=2 -> totals["Corp"]-2 [] i=3 -> 1
      [] i=4 -> totals["Runner"]-1 [] OTHER -> 99]
Expected == IF totals["Corp"]<7 THEN IF totals["Runner"]<7 THEN "Playing" ELSE "Runner"
            ELSE IF totals["Runner"]<7 THEN "Corp" ELSE "Draw"
Before == [id |-> 1,phase |-> "Steps",returned |-> FALSE,owed |-> <<"10.3.1c","10.3.1d">>,
           point |-> "10.3.1c",snapshotId |-> 8,done |-> {"10.3.1a","10.3.1b"},outcome |-> "Playing"]
After == IF Expected="Playing"
         THEN [Before EXCEPT !.owed= <<"10.3.1d">>,!.point="10.3.1d",!.done=@ \cup {"10.3.1c"}]
         ELSE [Before EXCEPT !.phase="Terminal",!.point="GameEnded",!.outcome=Expected]
ScoreCheck ==
    /\ \A p \in SetupPlayers : ScoreAreaPoints4(Objects,p,Points)=totals[p]
    /\ CheckpointAgendaOutcome103(Objects,Points)=Expected
    /\ CheckpointVictory103(Before,After,Objects,Points,8)
    /\ ~CheckpointVictory103(Before,After,Objects,Points,7)
    /\ ~CheckpointVictory103([Before EXCEPT !.point="10.3.1b"],After,Objects,Points,8)
ScoreSpec == totals \in [SetupPlayers -> {-1,0,6,7,8}] /\ [][UNCHANGED totals]_totals
=============================================================================
