---- MODULE ClickDisplayMC ----
EXTENDS Integers, Sequences, FiniteSets
CONSTANT InferFromAllotment
VARIABLES wallet, history
Empty == [i \in {} |-> i]
Native == INSTANCE Section1 WITH s <- wallet, InitialState <- Empty, CardData <- Empty,
    Commands <- LAMBDA state : {}, CardOverride <- LAMBDA state, cmd, key : FALSE,
    CheckpointOverrideAllowed <- LAMBDA state, key : FALSE

Initial == 3
Init ==
    /\ history = <<>>
    /\ \E active \in {"Runner","Corp"} :
         wallet=[turn |-> active, clicks |-> [p \in {"Corp","Runner"} |-> IF p=active THEN Initial ELSE 0],
                 spent |-> [p \in {"Corp","Runner"} |-> 0],checkpointDue |-> FALSE,event |-> "None"]
Change ==
    /\ Len(history)<3
    /\ \E op \in {"Gain","Lose","Spend"} :
        /\ (op="Gain" \/ wallet.clicks[wallet.turn]>0)
        /\ Native!DoClicks([player |-> wallet.turn,mode |-> op,amount |-> 1,announced |-> TRUE])
        /\ history'=Append(history,op)
Next == Change \/ (Len(history)=3 /\ UNCHANGED <<wallet,history>>)
Spec == Init /\ [][Next]_<<wallet,history>>
ClickMarkers(state,mode) ==
    IF mode="Remaining" THEN state.clicks[state.turn] ELSE
    IF InferFromAllotment THEN Initial-state.clicks[state.turn] ELSE state.spent[state.turn]
Occurrences(op) == Cardinality({i \in 1..Len(history):history[i]=op})
MarkerAgreement ==
    /\ ClickMarkers(wallet,"Spent")=Occurrences("Spend")
    /\ ClickMarkers(wallet,"Remaining")=Initial+Occurrences("Gain")-Occurrences("Lose")-Occurrences("Spend")
====
