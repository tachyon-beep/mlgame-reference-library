---- MODULE JuliActionMC ----
EXTENDS Section5

CONSTANT LateReaction
VARIABLE state

Runner == "Runner"
Turn == [OpenTurn5(Runner, 2, [p \in SetupPlayers |-> 1]) EXCEPT !.formalBegun = TRUE]
BasicCredit == BasicActionKey5(Runner, "GainCredit")
Contacts == CardActionKey5(1, "GainAndDraw")
Cost == <<[kind |-> "SpendClicks", amount |-> 1]>>

Init ==
    /\ state = [stage |-> "Decision", action |-> NewAction5(0, Runner, BasicCredit),
                history |-> <<>>, clicks |-> 3, credits |-> 5, juliPower |-> 4,
                pending |-> FALSE, deck |-> <<10, 11, 12>>, hand |-> {}, log |-> <<>>]

PayTrigger ==
    /\ state.stage = "Decision"
    /\ LET id == Len(state.history) + 1
           choices == IF id = 1 THEN {BasicCredit, Contacts} ELSE {Contacts}
       IN \E key \in choices :
           LET action == NewAction5(id, Runner, key)
           IN /\ ActionStart5(Turn, Runner, TRUE, Cost, TRUE, state.clicks >= 1, TRUE,
                              id, key, action)
              /\ state' = [state EXCEPT !.stage = "CostCheckpoint", !.action = action,
                    !.clicks = @ - 1, !.log = Append(@, <<id, "TriggerPaid">>)]

CostCheckpoint ==
    /\ state.stage = "CostCheckpoint"
    /\ LET key == state.action.key
           priorResourceAction == Contacts \in {state.history[i] : i \in 1..Len(state.history)}
           trigger == key = Contacts /\ ~priorResourceAction /\ state.juliPower > 0
       IN state' = [state EXCEPT !.stage = "EffectsReady", !.pending = trigger,
                     !.log = Append(@, <<state.action.id, "Checkpoint">>)]

ResolveJuli ==
    /\ state.pending
    /\ IF LateReaction THEN state.stage = "Draw" ELSE state.stage = "EffectsReady"
    /\ state' = [state EXCEPT !.pending = FALSE, !.juliPower = @ - 1, !.clicks = @ + 1,
                             !.log = Append(@, <<state.action.id, "Juli">>)]

BeginEffects ==
    /\ state.stage = "EffectsReady"
    /\ LET action == [state.action EXCEPT !.status = "Effects"]
       IN /\ ActionEffectsBegin5(state.action, action, ~state.pending \/ LateReaction)
          /\ state' = [state EXCEPT !.stage = IF action.key = Contacts THEN "Draw" ELSE "Complete",
                       !.action = action, !.credits = @ + 1,
                       !.log = Append(@, <<action.id, "GainCredit">>)]

Draw ==
    /\ state.stage = "Draw" /\ ~state.pending /\ Len(state.deck) > 0
    /\ state' = [state EXCEPT !.stage = "Complete", !.deck = Tail(@),
                             !.hand = @ \cup {Head(state.deck)}]

Complete ==
    /\ state.stage = "Complete"
    /\ LET action == [state.action EXCEPT !.status = "Complete"]
       IN /\ ActionComplete5(state.action, action, TRUE)
          /\ state' = [state EXCEPT !.stage = IF action.id = 2 THEN "Done" ELSE "Decision",
                      !.action = action, !.history = Append(@, action.key)]

Next == PayTrigger \/ CostCheckpoint \/ ResolveJuli \/ BeginEffects \/ Draw \/ Complete
        \/ (state.stage = "Done" /\ UNCHANGED state)

(* Observe the first real credit effect and the independently recorded cost
   and resolution events. The counter and credit/click balances are live. *)
DirectReactionOrder ==
    LET id == state.action.id
        firstResourceAction == state.action.key = Contacts
                               /\ (id = 1 \/ state.history[1] = BasicCredit)
        gained == <<id, "GainCredit">> \in {state.log[i] : i \in 1..Len(state.log)}
    IN (firstResourceAction /\ gained) =>
        \E i \in 1..Len(state.log), j \in 1..Len(state.log), k \in 1..Len(state.log) :
             /\ i + 1 = j /\ j + 1 = k /\ k < Len(state.log)
             /\ state.log[i] = <<id, "TriggerPaid">>
             /\ state.log[j] = <<id, "Checkpoint">>
             /\ state.log[k] = <<id, "Juli">>
             /\ state.log[k + 1] = <<id, "GainCredit">>
             /\ state.juliPower = 3 /\ state.clicks = 4 - id

FinalBalances ==
    state.stage = "Done" =>
        /\ state.clicks = 2 /\ state.credits = 7 /\ state.juliPower = 3
        /\ state.hand = IF state.history[1] = Contacts THEN {10, 11} ELSE {10}

Finish == <>(state.stage = "Done")
Spec == Init /\ [][Next]_state /\ WF_state(Next)
====
