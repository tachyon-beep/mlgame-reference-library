---------------------------- MODULE SetupProfiles ---------------------------
EXTENDS Equipment, TLC

(* Cards 1..90 are the two ordered decks. Both contain 45 cards. The Corp
   supplies ten two-point agendas. The Runner includes three deck copies of
   Always Be Running independently of Adam's outside copies (CR 1.5.3c).
   Ordinary identities and numbered filler cards are synthetic. Special card
   names, factions, limits and subtypes use NSG netrunner-cards-json revision
   92d6c9a4194844c77efdc3e1080ca7c76c23592b, v2/cards. For Melies the
   shared front uses the corpus stripped_title (ASCII transliteration). *)

OrdinaryCorpId == 91
OrdinaryRunnerId == 92
AdamId == 93
MeliesId == 94
MeliesCopies == 94..96
MeliesBackServer == [c \in MeliesCopies |->
    CASE c = MeliesId -> "HQ" [] c = 95 -> "R&D" [] OTHER -> "Archives"]
DirectiveCopies == 97..101
DeckDirectives == 46..48
ProfileNames == {"Ordinary", "Adam", "Melies", "Both"}

InitialIds(profile) ==
    [p \in SetupPlayers |->
        IF p = "Corp"
        THEN IF profile \in {"Melies", "Both"} THEN MeliesId ELSE OrdinaryCorpId
        ELSE IF profile \in {"Adam", "Both"} THEN AdamId ELSE OrdinaryRunnerId]

InitialDecks == [p \in SetupPlayers |->
    [i \in 1..45 |-> IF p = "Corp" THEN i ELSE 45 + i]]

InitialExtras(profile) ==
    [p \in SetupPlayers |->
        CASE InitialIds(profile)[p] = MeliesId -> MeliesCopies \ {MeliesId}
          [] InitialIds(profile)[p] = AdamId -> DirectiveCopies
          [] OTHER -> {}]

ProfileCard(c) ==
    LET corp == c \in 1..45 \cup {OrdinaryCorpId} \cup MeliesCopies
        identity == c \in 91..96
        directive == c \in DirectiveCopies \cup DeckDirectives
        side == IF corp THEN "Corp" ELSE "Runner"
        name == CASE c \in DeckDirectives \cup {97,101} -> "Always Be Running"
                  [] c = 98 -> "Neutralize All Threats"
                  [] c = 99 -> "Safety First"
                  [] c = 100 -> "Find the Truth"
                  [] c = AdamId -> "Adam: Compulsive Hacker"
                  [] c \in MeliesCopies -> "Melies U: Only the Brightest"
                  [] OTHER -> ToString(c)
    IN [name |-> name, side |-> side, owner |-> side,
        back |-> IF c \in MeliesCopies THEN MeliesBackServer[c] ELSE "None",
        kind |-> CASE identity -> "Identity" [] directive -> "Resource"
                   [] c \in 1..10 -> "Agenda" [] corp -> "Operation"
                   [] OTHER -> "Event",
        faction |-> CASE corp -> "Jinteki" [] directive \/ c = AdamId -> "Adam"
                      [] c = OrdinaryRunnerId -> "Shaper" [] OTHER -> "Neutral",
        hasInfluence |-> ~identity /\ c \notin 1..10,
        influence |-> IF directive THEN 3 ELSE 0,
        copyLimit |-> IF identity THEN 1 ELSE 3,
        agendaPoints |-> IF c \in 1..10 THEN 2 ELSE 0,
        subtypes |-> CASE directive -> {"Directive", "Virtual"}
                       [] c = AdamId -> {"Bioroid"}
                       [] c \in MeliesCopies -> {"Division"}
                       [] OTHER -> {},
        identityFamily |-> CASE c \in MeliesCopies -> "Melies"
                             [] c = AdamId -> "Adam" [] OTHER -> "Ordinary"]
CardFaces == [c \in 1..101 |-> ProfileCard(c)]

IdentityProfiles == [c \in 91..96 |->
    [side |-> CardFaces[c].side, faction |-> CardFaces[c].faction,
     minDeckSize |-> 45, influenceLimit |-> IF c = AdamId THEN 25 ELSE 15,
     fullRulesLegal |-> TRUE]]

IdentityPolicy(deck, id, checks) == AllStandardDeckChecks(checks)
FormatPolicy(deck, id) == TRUE  \* Casual full-rules fixture.
ExtrasPolicy(id, pool) ==
    CASE id = AdamId -> ExtraAdamProvision(pool, CardFaces)
      [] id \in MeliesCopies -> ExtraFamilyProvision(pool, "Melies", "Corp", CardFaces)
      [] OTHER -> pool = {}
=============================================================================
