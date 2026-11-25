---- MODULE RunnerMenuMC ----
EXTENDS Section5

CONSTANT MenuMutation
VARIABLES board, selection

Runner == "Runner"
Contacts == CardActionKey5(1, "GainAndDraw")
Basic(id) == BasicActionKey5(Runner, id)

Turn(owner, phase) ==
    [OpenTurn5(owner, 2, [p \in SetupPlayers |-> 1]) EXCEPT
        !.phase = phase, !.formalBegun = TRUE]

Init ==
    /\ board \in [turn: {Turn(Runner, "Action"), Turn("Corp", "Action"), Turn(Runner, "Discard")},
                  clicks: 0..1, credits: {1, 2},
                  grip: {{}, {"Hardware", "Event"}}, active: {{}, {1}}]
    /\ selection = <<>>

TargetReady(id) ==
    IF id \in {"Install", "Play"}
    THEN \E kind \in board.grip : BasicCardTarget5(Runner, id, kind, "Grip", FALSE)
    ELSE TRUE

BasicReady(id) ==
    LET ability == BasicAction5(Runner, id)
    IN /\ board.clicks >= ability.clicks /\ board.credits >= ability.credits
       /\ TargetReady(id)

CardReady ==
    /\ 1 \in board.active /\ board.clicks >= 1
    /\ IsAction5(TRUE, <<[kind |-> "SpendClicks", amount |-> 1]>>)

Menu ==
    IF ~OwnActionPhase5(board.turn, Runner) THEN {}
    ELSE
        LET basic == {Basic(id) : id \in {entry \in BasicActionIds5(Runner) : BasicReady(entry)}}
        IN (IF MenuMutation = "OmitBasic" THEN {} ELSE basic)
           \cup (IF CardReady /\ MenuMutation # "OmitCard" THEN {Contacts} ELSE {})

ChooseAction ==
    /\ selection = <<>>
    /\ \E choice \in Menu :
        LET entry == IF choice[1] = "Basic" THEN BasicAction5(Runner, choice[3])
                     ELSE [clicks |-> 1, credits |-> 0]
            clickCost == [kind |-> "SpendClicks", amount |-> entry.clicks]
            creditCost == [kind |-> "SpendCredits", amount |-> entry.credits]
            cost == IF entry.credits = 0 THEN <<clickCost>> ELSE <<clickCost, creditCost>>
            payable == board.clicks >= entry.clicks /\ board.credits >= entry.credits
            first == NewAction5(1, Runner, choice)
        IN /\ ActionStart5(board.turn, Runner, TRUE, cost, TRUE, payable, TRUE, 1, choice, first)
           /\ selection' = choice
           /\ board' = [board EXCEPT !.clicks = @ - entry.clicks, !.credits = @ - entry.credits]

Next == ChooseAction \/ ((selection # <<>> \/ Menu = {}) /\ UNCHANGED <<board, selection>>)

(* Explicit expected identities independent of catalog, menu and target helpers.
   The stack is nonempty and one central is available. At zero tags only
   affordability limits removal in the recovered interpretation. *)
Expected ==
    IF board.turn.owner = "Runner" /\ board.turn.phase = "Action" /\ board.clicks = 1
    THEN {<<"Basic", "Runner", "GainCredit">>, <<"Basic", "Runner", "Draw">>,
          <<"Basic", "Runner", "Run">>}
       \cup (IF board.grip # {} THEN {<<"Basic", "Runner", "Install">>, <<"Basic", "Runner", "Play">>} ELSE {})
       \cup (IF board.credits = 2 THEN {<<"Basic", "Runner", "RemoveTag">>} ELSE {})
       \cup (IF board.active = {1} THEN {<<"Card", 1, "GainAndDraw">>} ELSE {})
    ELSE {}

BasicAndCardChoices ==
    /\ Menu = Expected
    /\ (selection # <<>> => board.clicks = 0)
    /\ (selection = Basic("RemoveTag") => board.credits = 0)

MenuDecisionTerminates == <>(selection # <<>> \/ Expected = {})
Spec == Init /\ [][Next]_<<board, selection>> /\ WF_<<board, selection>>(ChooseAction)
====
