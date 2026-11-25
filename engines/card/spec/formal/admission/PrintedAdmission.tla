--------------------------- MODULE PrintedAdmission ---------------------------
EXTENDS Equipment, Section2

(* The cap tag comes from the printed face and its rules context.
   A JSON null can represent infinity or an omitted field. *)
FiniteCap(amount) == [kind |-> "Numeric", amount |-> amount]
InfinityCap == [kind |-> "Infinity", amount |-> 0]
FullRulesCap(cap) ==
    CASE cap.kind="Numeric" -> cap.amount \in Nat
      [] cap.kind="Infinity" -> cap.amount=0
      [] OTHER -> FALSE

FirstProgramCopy(deck,i) ==
    /\ deck[i].kind="Program"
    /\ \A j \in 1..(i-1) : deck[j].name#deck[i].name
ProfessorInfluence(deck,id) ==
    SumMap([i \in 1..Len(deck) |->
        IF OutOfFaction(deck[i],id) /\ deck[i].hasInfluence /\ ~FirstProgramCopy(deck,i)
        THEN deck[i].influence ELSE 0])

AllowedWithAmpere(deck,id) ==
    /\ \A i \in 1..Len(deck) :
         LET card == deck[i]
         IN /\ card.side=id.side /\ card.kind \notin {"Identity","PlayerAid"}
            /\ card.hasInfluence \/
               (card.kind="Agenda" /\ card.faction \in CorpFactions2)
    /\ \A faction \in CorpFactions2 :
         Cardinality({deck[i].name : i \in {j \in 1..Len(deck) :
                      deck[j].kind="Agenda" /\ deck[j].faction=faction}})<=2

Singleton(deck) == Cardinality({deck[i].name : i \in 1..Len(deck)})=Len(deck)

PrintedDeckPolicy(deck,id,checks) ==
    /\ checks.minimumSize /\ checks.copies /\ checks.agendaRangeDefined /\ checks.agendaPoints
    /\ IF id.policy="Ampere" THEN AllowedWithAmpere(deck,id) ELSE checks.allowedCards
    /\ IF id.policy \in {"Ampere","Singleton"} THEN Singleton(deck) ELSE TRUE
    /\ CASE id.cap.kind="Infinity" -> TRUE
         [] id.cap.kind="Numeric" ->
              IF id.policy="Professor"
              THEN ProfessorInfluence(deck,id)<=id.cap.amount
              ELSE checks.influence
         [] OTHER -> FALSE

EquipmentProfiles(profiles) ==
    [id \in DOMAIN profiles |->
        LET p == profiles[id]
        IN [side |-> p.side, faction |-> p.faction, minDeckSize |-> p.minDeckSize,
            fullRulesLegal |-> p.fullRulesLegal, cap |-> p.cap, policy |-> p.policy,
            influenceLimit |-> IF p.cap.kind="Numeric" THEN p.cap.amount ELSE 0]]

ReadyWithPrintedCaps(ids,decks,extras,faces,profiles,tokenAccess,
                     formatPolicy(_,_),extrasPolicy(_,_)) ==
    /\ SetupInitialIdentitiesLegal(ids,faces)
    /\ \A seat \in SetupPlayers :
        LET id == ids[seat] IN
        /\ id \in DOMAIN profiles
        /\ profiles[id].faction=faces[id].faction /\ FactionMetadataValid(faces[id])
        /\ FullRulesCap(profiles[id].cap)
    /\ ReadyForSetup(ids,decks,extras,faces,EquipmentProfiles(profiles),tokenAccess,
                     PrintedDeckPolicy,formatPolicy,extrasPolicy)
=============================================================================
