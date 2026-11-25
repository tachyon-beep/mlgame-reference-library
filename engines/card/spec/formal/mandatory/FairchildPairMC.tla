-------------------------- MODULE FairchildPairMC --------------------------
EXTENDS Section9MC

VARIABLE board
vars == <<board,block9>>
CardIds == {2,3}

Init ==
    /\ block9=12
    /\ \E cash \in 0..4, programs \in SUBSET CardIds :
        board=[initialCash |-> cash, initialPrograms |-> programs, cash |-> cash,
               paid |-> 0, installed |-> programs, heap |-> {}, history |-> <<>>,
               phase |-> "Choose", pending |-> "None", latest |-> {}]

Site == MustFairchildFixture912(board.cash,Len(board.history)+1,board.installed)
Menu == MustFullyResolvable912(Site.f.declaration,Site.f.world,Site.evaluation)
Expected(cash,installed) ==
    (IF cash>=2 THEN {"Pay2"} ELSE {}) \cup
    (IF installed#{} THEN {"TrashInstalled"} ELSE {})

Choose ==
    /\ board.phase="Choose"
    /\ \E option \in Menu \cup (IF Menu={} THEN {"None"} ELSE {}) :
        LET kind == IF option="None" THEN "NoEffect" ELSE "Choose"
            decision == MustDecisionFixture912(Site.f,kind,option)
        IN /\ MustChooseValid912(Site.f,Site.evaluation,decision)
           /\ board'=[board EXCEPT !.phase="Resolve",!.pending=option,!.latest=Menu]

Resolve(target) ==
    LET option == board.pending
        receipt == [option |-> option, target |-> target, offered |-> board.latest,
                    cash |-> board.cash, installed |-> board.installed]
    IN /\ board.phase="Resolve"
       /\ IF option="TrashInstalled" THEN {target} \in Site.evaluation.options[option].targetAlternatives ELSE target=0
       /\ board'=[board EXCEPT !.phase=IF Len(board.history)=0 THEN "Choose" ELSE "Complete",
                  !.history=Append(@,receipt),!.pending="None",!.latest={},
                  !.cash=IF option="Pay2" THEN @-2 ELSE @,
                  !.paid=IF option="Pay2" THEN @+2 ELSE @,
                  !.installed=@ \ {target},!.heap=IF target=0 THEN @ ELSE @ \cup {target}]

Move == /\ UNCHANGED block9
        /\ Choose \/ \E target \in CardIds \cup {0} : Resolve(target)
Next == Move \/ (board.phase="Complete" /\ UNCHANGED vars)
FairchildSpec == Init /\ [][Next]_vars /\ WF_vars(Move)

MenuAndInventory ==
    /\ board.cash \in Nat /\ board.cash+board.paid=board.initialCash
    /\ board.installed \cup board.heap=board.initialPrograms /\ board.installed \cap board.heap={}
    /\ board.phase="Choose" => Menu=Expected(board.cash,board.installed)
    /\ \A i \in 1..Len(board.history) :
          LET r == board.history[i]
          IN /\ r.offered=Expected(r.cash,r.installed)
             /\ (r.option="None")=(r.offered={})
             /\ IF r.option="None" THEN r.target=0 ELSE r.option \in r.offered
    /\ board.phase="Complete" => Len(board.history)=2
       /\ LET a == board.history[1]
              b == board.history[2]
          IN /\ b.cash=a.cash-(IF a.option="Pay2" THEN 2 ELSE 0)
             /\ b.installed=a.installed \ {a.target}
             /\ board.heap={r.target : r \in {a,b}} \ {0}
             /\ board.paid=2*Cardinality({i \in 1..2 : board.history[i].option="Pay2"})
Terminates == <> (board.phase="Complete")
=============================================================================
