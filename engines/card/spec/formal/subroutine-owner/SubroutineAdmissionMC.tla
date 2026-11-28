---- MODULE SubroutineAdmissionMC ----
EXTENDS SubroutineAdmission, Section9Cards


CONSTANT Validation
VARIABLE testCase

Ice == 1
Grantor == 2
NonIce == 3
NewIce == 4

Board ==
    [id \in {Ice, Grantor, NonIce} |->
        CASE id = Ice -> [card |-> "tithe", kind |-> "Ice", rezzed |-> TRUE, host |-> 0]
          [] id = Grantor -> [card |-> "sub_boost", kind |-> "Condition", rezzed |-> FALSE, host |-> Ice]
          [] OTHER -> [card |-> "the_supplier", kind |-> "Resource", rezzed |-> FALSE, host |-> 0]]

Reentered ==
    [id \in {NewIce, NonIce} |-> IF id = NewIce THEN Board[Ice] ELSE Board[id]]

Syntax(id, owner, kind, cardKind, units) ==
    [id |-> id, kind |-> kind, side |-> "Corp", controller |-> "Corp",
     cardKind |-> cardKind, source |-> ObjectAbilitySource9(owner), units |-> units,
     arrowAfterFlags |-> FALSE, subroutinePrefix |-> kind = "Subroutine",
     paidPrefix |-> [present |-> FALSE, bold |-> FALSE, colon |-> FALSE]]

Instruction == TextUnit93(1, "Instruction", "None", FALSE, 0)
Subroutine(id, owner, provider, body) ==
    LET syntax == Syntax(id, owner, "Subroutine", "Ice", <<Instruction>>)
    IN [syntax |-> syntax, activity |-> AbilityDefinition9(id, "Subroutine", syntax.source, provider),
        instructions |-> <<body>>]

Printed == Subroutine(1, Ice, "Printed", "NetDamage1")
Granted == Subroutine(3, Ice, "Granted", "EndRun")

Grant ==
    LET card == "sub_boost"
        sourceSHA == CardFacts9[card].sourceSHA
        declaration == TextUnit93(1, "Declaration", "None", FALSE, 0)
        syntax == Syntax(10, Grantor, "Static", "Operation", <<declaration>>)
    IN [tag |-> "NormalizedSubroutineGrant", id |-> 10, card |-> card, sourceSHA |-> sourceSHA,
        target |-> Ice, placement |-> "After", mode |-> "Default", specified |-> TRUE,
        templates |-> <<[definition |-> Granted, key |-> "EndRun"]>>,
        ability |-> [syntax |-> syntax, instructions |-> <<>>,
                     activity |-> AbilityDefinition9(10, "Static", syntax.source, "Printed")],
        origin |-> [tag |-> "NormalizedSubroutineGrantOrigin", ability |-> 10,
                    source |-> syntax.source, card |-> card, sourceSHA |-> sourceSHA, kind |-> "Ability"]]

OnNonIce == Subroutine(4, NonIce, "Granted", "EndRun")
MissingSymbol == [Printed EXCEPT !.syntax.subroutinePrefix = FALSE]
PaidAndSubroutine == [Printed EXCEPT !.syntax.paidPrefix.present = TRUE]

Candidate ==
    CASE testCase = "Printed" -> <<Board, Ice, Printed>>
      [] testCase = "Granted" -> <<Board, Ice, Granted>>
      [] testCase = "NonIce" -> <<Board, NonIce, OnNonIce>>
      [] testCase = "KindChanged" ->
           <<[Board EXCEPT ![Ice].kind = "Asset"], Ice, Printed>>
      [] testCase = "Gone" -> <<Reentered, Ice, Printed>>
      [] testCase = "OldIdentity" -> <<Reentered, NewIce, Printed>>
      [] testCase = "WrongGrantor" -> <<Board, Grantor, Granted>>
      [] testCase = "MissingSymbol" -> <<Board, Ice, MissingSymbol>>
      [] testCase = "PaidAndSubroutine" -> <<Board, Ice, PaidAndSubroutine>>

Validate(objects, owner, definition) ==
    CASE Validation = "SyntaxOnly" -> AbilityTextValid93(definition.syntax)
      [] Validation = "IgnoreIncarnation" ->
           /\ owner \in DOMAIN objects
           /\ AbilityTextValid93(definition.syntax)
           /\ SubroutineOwnerKindValid(objects[owner].kind, <<definition.syntax.id>>)
      [] OTHER -> SubroutineAdmission98(objects, owner, definition)

AdmissionMatchesOwner ==
    LET candidate == Candidate
    IN /\ Validate(candidate[1], candidate[2], candidate[3]) = (testCase \in {"Printed", "Granted"})
       /\ (testCase = "Granted" =>
              /\ SubroutineGrantValid98(Grant, Ice, Board, CardFacts9)
              /\ Grant.ability.syntax.source = ObjectAbilitySource9(Grantor)
              /\ Board[Grantor].kind = "Condition"
              /\ Granted.syntax.source = ObjectAbilitySource9(Ice))

InitOwner ==
    testCase \in {"Printed", "Granted", "NonIce", "KindChanged", "Gone", "OldIdentity",
                  "WrongGrantor", "MissingSymbol", "PaidAndSubroutine"}
NextOwner == UNCHANGED testCase
SpecOwner == InitOwner /\ [][NextOwner]_testCase

====
