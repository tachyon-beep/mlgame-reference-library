---------------------------- MODULE EquipmentMC ----------------------------
EXTENDS Equipment, TLC

(* Synthetic legal 40-card Corp deck (9 two-point agendas), two-card Runner
   deck and an identity with Adam's three-directive equipment requirement. *)
VARIABLE variation
CorpDeck == [i \in 1..40 |-> i]
RunnerDeck == <<41,42>>
Cards == 1..49
Face(i) ==
    LET side == IF i <= 40 \/ i \in {43,49} THEN "Corp" ELSE "Runner"
    IN [name |-> IF i=48 THEN "45" ELSE ToString(i),
        side |-> side, owner |-> side,
        kind |-> CASE i <= 9 -> "Agenda" [] i <= 40 \/ i = 49 -> "Operation"
                   [] i \in 43..44 -> "Identity" [] OTHER -> "Resource",
        faction |-> IF side="Corp" THEN "NBN" ELSE "Adam",
        hasInfluence |-> TRUE, influence |-> 0, copyLimit |-> 3,
        agendaPoints |-> IF i <= 9 THEN 2 ELSE 0,
        subtypes |-> IF i \in 45..48 THEN {"Directive"} ELSE {}]
Faces == [i \in Cards |-> Face(i)]
Profiles == [i \in 43..44 |->
    [side |-> Faces[i].side, faction |-> Faces[i].faction,
     minDeckSize |-> IF i=43 THEN 40 ELSE 2,
     influenceLimit |-> 15, fullRulesLegal |-> TRUE]]
IdentityPolicy(deck, id, checks) == AllStandardDeckChecks(checks)
FormatPolicy(deck, id) == TRUE
ExtrasPolicy(id, pool) ==
    IF id=44 THEN ExtraAdamProvision(pool, Faces) ELSE pool={}

Inputs == [corpDeck : {"Legal","Short"}, runnerDeck : {"Legal","OtherSide"},
           runnerId : {"Legal","WrongRole","Absent"}, extras : {"Three","SameName","Four"},
           tokens : {"SharedMarkers","Substitutes","CorpMissing","RunnerMissing"}]
Ids(v) == [p \in IF v.runnerId="Absent" THEN {"Corp"} ELSE SetupPlayers |->
             IF p="Corp" \/ v.runnerId="WrongRole" THEN 43 ELSE 44]
Decks(v) == [p \in SetupPlayers |->
    IF p="Corp" THEN IF v.corpDeck="Legal" THEN CorpDeck ELSE Tail(CorpDeck)
    ELSE IF v.runnerDeck="Legal" THEN RunnerDeck ELSE <<41,49>>]
Extras(v) == [p \in SetupPlayers |->
    IF p="Corp" THEN {} ELSE CASE v.extras="Three" -> {45,46,47}
        [] v.extras="SameName" -> {45,46,48} [] OTHER -> 45..48]
Tokens(v) == [p \in SetupPlayers |->
    v.tokens # (IF p="Corp" THEN "CorpMissing" ELSE "RunnerMissing")]

Admitted(v) == ReadyForSetup(Ids(v), Decks(v), Extras(v), Faces, Profiles,
                              Tokens(v), IdentityPolicy, FormatPolicy, ExtrasPolicy)
Expected(v) == /\ v.corpDeck="Legal" /\ v.runnerDeck="Legal"
                /\ v.runnerId="Legal" /\ v.extras # "SameName"
                /\ v.tokens \in {"SharedMarkers","Substitutes"}

Init == variation \in Inputs
Next == UNCHANGED variation
Spec == Init /\ [][Next]_variation
AdmissionAgrees == Admitted(variation) = Expected(variation)
=============================================================================
