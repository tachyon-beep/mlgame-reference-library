----------------------- MODULE RepeatDeckAccessMC -----------------------
EXTENDS Section7
VARIABLE promotion, repeatAllowed, position
vars == <<promotion, repeatAllowed, position>>

A == 1
B == 2
OldBreach == 10
CurrentRun == 5
Deck == IF position = "DeclinedPlacement" THEN <<A>> ELSE <<B, A>>
DeckObjects == [i \in {A,B} |-> [form |-> "Card", side |-> "Corp", zone |-> IF i=B /\ position="DeclinedPlacement" THEN "CorpDiscard" ELSE "CorpDeck"]]
History == [id \in {7} |-> [runId |-> CurrentRun, breachId |-> OldBreach, object |-> A]]
Breach == [OpenBreach7(11,"R&D","R&D",CurrentRun,"RulesRunBreach","Run",{},BreachPolicy7("Normal",0))
            EXCEPT !.step="7.5.4", !.active=TRUE, !.beginMet=TRUE, !.limitSet=TRUE]
Exclusions == OneCardRunProhibition7(Breach,History,DOMAIN DeckObjects,
                 position # "BothBroken",IF repeatAllowed THEN {A} ELSE {})
Memory == OpenCandidateMemory7(Breach,DeckObjects)
RecoveredMenu == BreachCandidates7(Breach,Memory,DeckObjects,Deck,Exclusions).central
InitialMenu == IF promotion THEN RecoveredMenu ELSE {Head(Deck)} \ Exclusions
Expected ==
    CASE position = "BothBroken" -> {B}
      [] ~repeatAllowed -> {}
      [] position = "DeclinedPlacement" -> {A}
      [] promotion -> {A}
      [] OTHER -> {}
Check ==
    /\ DeckOrderValid7(DeckObjects,Deck)
    /\ ActualAccessesInBreach7(History,Breach.id) = {}
    /\ ActualAccessesInRun7(History,CurrentRun) = {7}
    /\ InitialMenu = Expected
    /\ RecoveredMenu = IF position = "BothBroken" THEN {B}
                        ELSE IF repeatAllowed THEN {A} ELSE {}
Spec == /\ promotion \in BOOLEAN /\ repeatAllowed \in BOOLEAN
        /\ position \in {"Inserted","DeclinedPlacement","BothBroken"}
        /\ [][UNCHANGED vars]_vars
========================================================================
