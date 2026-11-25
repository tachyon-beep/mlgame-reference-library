---------------------------- MODULE SetupHandoffMC ---------------------------
EXTENDS SetupProfiles, SecretSet, Section5
CONSTANT WorkedExample
VARIABLES profile, board, installed, decisions, cursor
vars == <<profile, board, installed, decisions, cursor>>

UsesAdam(p) == p \in {"Adam", "Both"}
UsesMelies(p) == p \in {"Melies", "Both"}
Fronts(p) == IF UsesMelies(p) THEN MeliesCopies ELSE {OrdinaryCorpId}
Ids(p,c) == [InitialIds(p) EXCEPT !["Corp"] = c]
Extras(p,c) == [InitialExtras(p) EXCEPT !["Corp"] = Fronts(p) \ {c}]
Admitted(p,c) ==
    ReadyForSetup(Ids(p,c), InitialDecks, Extras(p,c), CardFaces, IdentityProfiles,
        [seat \in SetupPlayers |-> TRUE], IdentityPolicy, FormatPolicy, ExtrasPolicy)
PendingCursor == [OpenCorpProcedure5(OpenTurn5("Corp",1,[p \in SetupPlayers |-> 0])) EXCEPT !.step = "Pending"]
Init ==
    /\ profile \in ProfileNames
    /\ \E c \in Fronts(profile) :
        /\ Admitted(profile,c)
        /\ board = SetupStart(Ids(profile,c), InitialDecks, Extras(profile,c))
    /\ installed = {} /\ decisions = <<>> /\ cursor = PendingCursor

\* Each supplied order is a witness to the recovered permutation predicate.
Orders(cards) == IF WorkedExample THEN {cards}
    ELSE {cards, [i \in 1..Len(cards) |-> cards[Len(cards)+1-i]]}
Standard(w) == SetupStandardNext(board,board',w)
DealShuffle ==
    \E c \in Orders(board.deck["Corp"]), r \in Orders(board.deck["Runner"]) :
        Standard([deck |-> [p \in SetupPlayers |-> IF p = "Corp" THEN c ELSE r]])
Redraw(p) ==
    \E m \in IF WorkedExample THEN {p = "Runner" /\ ~UsesAdam(profile)} ELSE BOOLEAN :
        /\ IF m THEN \E d \in Orders(board.deck[p] \o board.hand[p]) :
                         Standard([mulligan |-> TRUE, deck |-> d])
                ELSE Standard([mulligan |-> FALSE])
        /\ decisions' = Append(decisions,[seat |-> p, redraw |-> m])
InstallDirectives ==
    \E chosen \in IF WorkedExample THEN {{97,99,100}} ELSE SUBSET board.extras["Runner"] :
        /\ ExtraAdamSelection(board.extras["Runner"],chosen,CardFaces)
        /\ board' = [board EXCEPT !.extras["Runner"] = @ \ chosen, !.stage = "CreateBank"]
        /\ installed' = chosen
Progress ==
    /\ board.stage # "Done" /\ UNCHANGED profile
    /\ CASE board.stage = "IdentityEffectsRunner" /\ UsesAdam(profile) ->
                 InstallDirectives /\ UNCHANGED decisions
         [] board.stage \in {"MulliganCorp","MulliganRunner"} ->
                 Redraw(SetupStageActor(board.stage)) /\ UNCHANGED installed
         [] OTHER -> /\ IF board.stage = "Shuffle" THEN DealShuffle ELSE Standard(0)
                     /\ UNCHANGED <<installed,decisions>>
    /\ IF board.stage = "BeginGame"
       THEN cursor' = OpenCorpProcedure5(OpenTurn5(board'.activePlayer,1,
                                          [p \in SetupPlayers |-> 0]))
       ELSE UNCHANGED cursor
Next == Progress \/ (board.stage = "Done" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Progress)
HandoffReached == <>(board.stage = "Done")

PhysicalInventory ==
    \A p \in SetupPlayers :
        LET pile == board.deck[p] \o board.hand[p]
            extra == board.extras[p]
            live == IF p = "Runner" THEN installed ELSE {}
            total == SetupRange(pile) \cup extra \cup live \cup {board.identity[p]}
        IN /\ total = SetupRange(InitialDecks[p]) \cup InitialExtras(profile)[p]
                         \cup {InitialIds(profile)[p]}
           /\ Cardinality(total) = Len(pile) + Cardinality(extra) + Cardinality(live) + 1
           /\ SetupRange(pile) = SetupRange(InitialDecks[p])
AdamTiming ==
    IF UsesAdam(profile) /\ board.stage \notin
       {"PlaceIdentities","IdentityEffectsCorp","IdentityEffectsRunner"}
    THEN /\ ExtraAdamSelection(DirectiveCopies,installed,CardFaces)
         /\ board.extras["Runner"] = DirectiveCopies \ installed
    ELSE installed = {}
DecisionOrder ==
    /\ Len(decisions) = CASE board.stage = "MulliganRunner" -> 1
                           [] board.stage \in {"BeforeCorpFirstTurn","BeginGame","Done"} -> 2
                           [] OTHER -> 0
    /\ \A i \in 1..Len(decisions) : decisions[i].seat = IF i=1 THEN "Corp" ELSE "Runner"
    /\ board.mulliganed = {decisions[i].seat : i \in {j \in 1..Len(decisions) : decisions[j].redraw}}

RunnerView(b) ==
    [stage |-> b.stage, actor |-> SetupStageActor(b.stage),
     ownHand |-> b.hand["Runner"], pool |-> b.pool, decisions |-> decisions,
     deckCounts |-> [p \in SetupPlayers |-> Len(b.deck[p])],
     corpHandCount |-> Len(b.hand["Corp"]),
     directives |-> {CardFaces[c].name : c \in installed},
     defender |-> MeliesObservation(IF b.gameStarted THEN "CorpDrawPhaseOpens" ELSE "Setup",
         MeliesPresentation(b.identity["Corp"],b.extras["Corp"] \cup {b.identity["Corp"]}),
         "Runner",MeliesCopies,CardFaces)]
PrivateFront ==
    IF UsesMelies(profile) THEN
        /\ board.identityFace["Corp"] = "Up" /\ board.identityFront["Corp"]
        /\ board.extras["Corp"] = MeliesCopies \ {board.identity["Corp"]}
        /\ LET id == MeliesPresentation(board.identity["Corp"],MeliesCopies)
               e == IF board.gameStarted THEN "CorpDrawPhaseOpens" ELSE "Setup"
           IN /\ MeliesMenu(e,id,"Corp",MeliesCopies) = {}
              /\ MeliesView(id,"Corp",CardFaces).ownerBack = MeliesBackServer[board.identity["Corp"]]
        /\ \A c \in MeliesCopies :
            RunnerView(board) = RunnerView([board EXCEPT !.identity["Corp"] = c,
                                                 !.extras["Corp"] = MeliesCopies \ {c}])
    ELSE TRUE

Opening ==
    /\ board.bankReady = (board.stage \notin {"PlaceIdentities","IdentityEffectsCorp",
                                      "IdentityEffectsRunner","CreateBank"})
    /\ \A p \in SetupPlayers :
        /\ board.pool[p] = IF board.bankReady /\ board.stage # "TakeCredits" THEN 5 ELSE 0
        /\ Len(board.hand[p]) = IF board.stage \in {"MulliganCorp","MulliganRunner",
                                        "BeforeCorpFirstTurn","BeginGame","Done"} THEN 5 ELSE 0
    /\ board.gameStarted = (board.stage = "Done")
    /\ IF board.gameStarted THEN
           /\ board.activePlayer = "Corp" /\ CorpProcedureValid5(cursor)
           /\ cursor.step = "5.6.1a" /\ cursor.turn.phase = "Draw"
           /\ ~cursor.turn.formalBegun /\ cursor.turn.id = 1
           /\ \A p \in SetupPlayers : cursor.turn.begunCounts[p] = 0
       ELSE cursor = PendingCursor /\ board.activePlayer = SetupNoPlayer
ExampleResult ==
    (WorkedExample /\ board.gameStarted) =>
        /\ board.hand["Corp"] = <<1,2,3,4,5>>
        /\ board.hand["Runner"] = IF UsesAdam(profile) THEN <<46,47,48,49,50>>
                                  ELSE <<51,52,53,54,55>>
        /\ installed = IF UsesAdam(profile) THEN {97,99,100} ELSE {}
        /\ board.mulliganed = IF UsesAdam(profile) THEN {} ELSE {"Runner"}
AllStarts == \A p \in ProfileNames : \A c \in Fronts(p) : Admitted(p,c)
=============================================================================
