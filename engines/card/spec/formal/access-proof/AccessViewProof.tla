--------------------------- MODULE AccessViewProof ---------------------------
EXTENDS TLAPS
SetupPlayers == {"Corp", "Runner"}

AccessTargetPresent7(a,objects) ==
    IF a.object \notin DOMAIN objects THEN FALSE
    ELSE objects[a.object].form = "Card" /\ objects[a.object].side = "Corp" /\ objects[a.object].loc = a.originLoc
StillAccessing7(a,objects) == a.active /\ ~a.complete /\ AccessTargetPresent7(a,objects)
AccessLookGrant7(a,objects,player) ==
    StillAccessing7(a,objects) /\ (player = "Runner" \/ (player = "Corp" /\ a.sourceZone # "CorpDeck"))
AccessViewers7(a,objects,otherLawfulViewers,actualRevealToBoth) ==
    otherLawfulViewers \cup
    {p \in SetupPlayers : AccessLookGrant7(a,objects,p)} \cup
    (IF StillAccessing7(a,objects) /\ actualRevealToBoth THEN SetupPlayers ELSE {})
AccessRevealRequired(zone, revealInRDAbility, accessInProgress) ==
    zone = "CorpDeck" /\ revealInRDAbility /\ accessInProgress

View(a,objs,others,hasText) ==
    AccessViewers7(a,objs,others,AccessRevealRequired(a.sourceZone,hasText,StillAccessing7(a,objs)))

THEOREM OrdinaryDeck ==
    ASSUME NEW a, NEW objs, NEW others, StillAccessing7(a,objs), a.sourceZone="CorpDeck"
    PROVE View(a,objs,others,FALSE) = others \cup {"Runner"}
    BY SMT DEF View,AccessRevealRequired,AccessViewers7,AccessLookGrant7,SetupPlayers

THEOREM StaticReveal ==
    ASSUME NEW a, NEW objs, NEW others, StillAccessing7(a,objs), a.sourceZone="CorpDeck"
    PROVE View(a,objs,others,TRUE) = others \cup SetupPlayers
    BY SMT DEF View,AccessRevealRequired,AccessViewers7,AccessLookGrant7,SetupPlayers

THEOREM IndependentPermissionsSurvive ==
    ASSUME NEW a, NEW objs, NEW others, NEW hasText, ~StillAccessing7(a,objs)
    PROVE View(a,objs,others,hasText) = others
    BY SMT DEF View,AccessRevealRequired,AccessViewers7,AccessLookGrant7

THEOREM OriginalObjectRequired ==
    ASSUME NEW a, NEW objs, NEW others, NEW hasText,
           a.object \notin DOMAIN objs \/ objs[a.object].loc # a.originLoc \/ a.complete
    PROVE View(a,objs,others,hasText) = others
    BY IndependentPermissionsSurvive, SMT DEF StillAccessing7,AccessTargetPresent7

THEOREM OtherLocation ==
    ASSUME NEW a, NEW objs, NEW others, NEW hasText,
           StillAccessing7(a,objs), a.sourceZone # "CorpDeck"
    PROVE View(a,objs,others,hasText) = others \cup SetupPlayers
    BY SMT DEF View,AccessRevealRequired,AccessViewers7,AccessLookGrant7,SetupPlayers
ActualAccessesInBreach7(history,breachId) ==
    IF breachId = 0 THEN {} ELSE {id \in DOMAIN history : history[id].breachId = breachId}
BreachSeenObjects7(b,history) == {history[id].object : id \in ActualAccessesInBreach7(history,b.id)}
BreachObjectVisible7(b,history,objects,object) ==
    b.active /\ ~b.complete /\ object \in DOMAIN objects /\ object \in BreachSeenObjects7(b,history)

BreachView(a,b,history,objs,others,hasText) ==
    LET seen == IF BreachObjectVisible7(b,history,objs,a.object) THEN {"Runner"} ELSE {}
    IN View(a,objs,others \cup seen,hasText)

THEOREM RetainedDuringBreach ==
    ASSUME NEW a, NEW b, NEW history, NEW objs, NEW others, NEW hasText,
           a.complete, b.active, ~b.complete, b.id # 0, a.id \in DOMAIN history,
           history[a.id].breachId = b.id, history[a.id].object = a.object, a.object \in DOMAIN objs
    PROVE BreachView(a,b,history,objs,others,hasText) = others \cup {"Runner"}
<1>1. a.id \in ActualAccessesInBreach7(history,b.id) BY SMT DEF ActualAccessesInBreach7
<1>2. a.object \in BreachSeenObjects7(b,history) BY <1>1, Zenon DEF BreachSeenObjects7
<1>3. QED BY <1>2, OriginalObjectRequired, SMT DEF BreachView,BreachObjectVisible7

THEOREM AfterBothEnd ==
    ASSUME NEW a, NEW b, NEW history, NEW objs, NEW others, NEW hasText,
           a.complete, b.complete
    PROVE BreachView(a,b,history,objs,others,hasText) = others
    BY OriginalObjectRequired, SMT DEF BreachView,BreachObjectVisible7

=============================================================================
