-------------------------- MODULE PrintedAdmissionMC --------------------------
EXTENDS PrintedAdmission, PinnedDecks

CONSTANT InfinityAsZero
VARIABLES scenario, board
admissionVars == <<scenario,board>>
Cases == {"AmpereNova","AmpereProfessor","ThirdFactionAgenda","DuplicateAmpere","DuplicatePhysical",
          "NoBar","BelowMinimum","TooFewPoints","ProfessorExcess","SecondProfessorProgram",
          "DuplicateNova","LiteralDash","StarterAbsent","MissingLimit","NumericZero",
          "WrongAffiliation","MissingTokens","RejectedFormat"}
Expected == {"AmpereNova","AmpereProfessor"}
RunnerIdentity ==
    CASE scenario \in {"AmpereProfessor","ProfessorExcess","SecondProfessorProgram","NumericZero"} -> ProfessorIdentity
      [] scenario="StarterAbsent" -> CatalystIdentity
      [] OTHER -> NovaIdentity
TestIds == [Corp |-> AmpereIdentity, Runner |-> RunnerIdentity]
Replace(deck,slot,card) == [deck EXCEPT ![slot]=card]
CorpTestDeck ==
    CASE scenario="ThirdFactionAgenda" -> Replace(AmpereDeck,4,ExtraAgendaCopy)
      [] scenario="DuplicateAmpere" -> Replace(AmpereDeck,11,DuplicateBioticCopy)
      [] scenario="DuplicatePhysical" -> Replace(AmpereDeck,11,10)
      [] scenario="BelowMinimum" -> SubSeq(AmpereDeck,1,44)
      [] scenario="TooFewPoints" -> Replace(AmpereDeck,2,NonAgendaReplacementCopy)
      [] OTHER -> AmpereDeck
RunnerTestDeck ==
    CASE scenario="ProfessorExcess" -> Replace(ProfessorDeck,45,SecondInfluenceCopy)
      [] scenario="SecondProfessorProgram" -> Replace(ProfessorDeck,45,DuplicateCorroderCopy)
      [] scenario="DuplicateNova" -> Replace(NovaDeck,40,DuplicateCorroderCopy)
      [] RunnerIdentity=ProfessorIdentity -> ProfessorDeck
      [] OTHER -> NovaDeck
TestDecks == [Corp |-> CorpTestDeck, Runner |-> RunnerTestDeck]
TestExtras == [p \in SetupPlayers |-> {}]
TokenAccess == [p \in SetupPlayers |-> scenario#"MissingTokens" \/ p#"Corp"]
FormatForTest(deck,id) == scenario#"RejectedFormat"
ExtrasForTest(id,extras) == extras={}
TestFaces ==
    CASE scenario="NoBar" -> [PinnedFaces EXCEPT ![10].hasInfluence=FALSE, ![10].influence=0]
      [] scenario="WrongAffiliation" -> [PinnedFaces EXCEPT ![NovaIdentity].faction="Jinteki"]
      [] OTHER -> PinnedFaces
TestProfiles ==
    LET base == IF InfinityAsZero THEN [PinnedProfiles EXCEPT
                                         ![AmpereIdentity].cap=FiniteCap(0),
                                         ![NovaIdentity].cap=FiniteCap(0)]
                ELSE PinnedProfiles
    IN CASE scenario="LiteralDash" -> [base EXCEPT ![NovaIdentity].cap=[kind |-> "Dash",amount |-> 0]]
         [] scenario="MissingLimit" -> [base EXCEPT ![AmpereIdentity].cap=[kind |-> "Absent",amount |-> 0]]
         [] scenario="NumericZero" -> [base EXCEPT ![ProfessorIdentity].cap=FiniteCap(0)]
         [] scenario="WrongAffiliation" -> [base EXCEPT ![NovaIdentity].faction="Jinteki"]
         [] OTHER -> base

TestAdmission == ReadyWithPrintedCaps(TestIds,TestDecks,TestExtras,TestFaces,TestProfiles,
                                      TokenAccess,FormatForTest,ExtrasForTest)
AdmissionAgrees == TestAdmission=(scenario \in Expected)

OldIdentityFace(id) ==
    LET cap == PinnedProfiles[id].cap IN
    [front |-> TRUE, kind |-> "Identity", side |-> PinnedFaces[id].side,
     faction |-> PinnedFaces[id].faction,
     influenceLimit |-> IF cap.kind="Numeric" THEN NumberPart(TRUE,cap.amount) ELSE NoNumber]
OldNumericProfiles == EquipmentProfiles(PinnedProfiles)
OldAmpereDeck == DeckFaces(AmpereDeck,PinnedFaces)
OldProfessorDeck == DeckFaces(ProfessorDeck,PinnedFaces)
OldProfessor == OldNumericProfiles[ProfessorIdentity]

RecoveredComparators ==
    /\ \A id \in {AmpereIdentity,NovaIdentity} :
          /\ ~StandardIdentityFactionValid(OldIdentityFace(id))
          /\ ~InfluenceLimitMetadataValid(OldIdentityFace(id))
          /\ FactionMetadataValid(OldIdentityFace(id))
    /\ StandardIdentityFactionValid(OldIdentityFace(ProfessorIdentity))
    /\ InfluenceLimitMetadataValid(OldIdentityFace(ProfessorIdentity))
    /\ PinnedProfiles[CatalystIdentity].cap.kind="Absent"
    /\ ~FullRulesCap(PinnedProfiles[CatalystIdentity].cap)
    /\ ~FullRulesCap([kind |-> "Dash",amount |-> 0])
    /\ FullRulesCap(FiniteCap(0))
    /\ AgendaPointTotal(OldAmpereDeck)=20
    /\ InfluenceTotal(OldAmpereDeck,OldNumericProfiles[AmpereIdentity])>0
    /\ ~StandardDeckChecks(OldAmpereDeck,OldNumericProfiles[AmpereIdentity]).influence
    /\ ~StandardDeckChecks(OldAmpereDeck,OldNumericProfiles[AmpereIdentity]).allowedCards
    /\ InfluenceTotal(OldProfessorDeck,OldProfessor)=3
    /\ ProfessorInfluence(OldProfessorDeck,OldProfessor)=1
    /\ ProfessorInfluence(DeckFaces(Replace(ProfessorDeck,45,SecondInfluenceCopy),PinnedFaces),OldProfessor)=2
    /\ ProfessorInfluence(DeckFaces(Replace(ProfessorDeck,45,DuplicateCorroderCopy),PinnedFaces),OldProfessor)=3

ASSUME RecoveredComparators

AdmissionInit == scenario \in Cases /\ board= <<>>
StartAdmittedBoard ==
    /\ board= <<>> /\ TestAdmission
    /\ board'=SetupStart(TestIds,TestDecks,TestExtras)
    /\ UNCHANGED scenario
AdmissionNext == StartAdmittedBoard \/ UNCHANGED admissionVars
AdmissionSpec == AdmissionInit /\ [][AdmissionNext]_admissionVars /\ WF_admissionVars(StartAdmittedBoard)
AdmittedBoardsHandoff == TestAdmission ~> board # <<>>
SetupAuthority ==
    IF board= <<>> THEN TRUE ELSE
       /\ scenario \in Expected /\ board.identity=TestIds /\ board.deck=TestDecks
       /\ board.extras=TestExtras /\ board.stage="PlaceIdentities"
=============================================================================
