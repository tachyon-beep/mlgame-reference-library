---------------------------- MODULE HostedMintMC -----------------------------
EXTENDS HostedMint, Section1RuntimeMC
(* Structural controls. A host's ability authorizing a specific placement
   is outside this fixture. The score-area Condition has a real host. *)
Objects == [i \in 1..5 |->
    CASE i=1 -> Card("program","Play",TRUE,"Up",0)
      [] i=2 -> Token("Power","Play",1,"Runner",FALSE)
      [] i=3 -> Card("agenda","CorpScore",FALSE,"Up",0)
      [] i=4 -> Token("Condition","CorpScore",3,"Corp",FALSE)
      [] OTHER -> Card("ice","CorpDeck",FALSE,"NA",0)]
StartBoard == WithObjects(Objects)
Targets == 1..6
TestZones == {"Play","CorpScore","CorpDeck"}
Command(h,z) == [op |-> "Mint",kind |-> "Power",amount |-> 1,
                 zone |-> z,host |-> h,actor |-> "Runner",virtual |-> FALSE]
Expected == {<<1,"Play">>,<<3,"CorpScore">>,<<4,"CorpScore">>}
InitHost == s=StartBoard /\ caseNo=0 /\ pc=0
Place == /\ s.event="Initial"
         /\ \E h \in Targets,z \in TestZones : PlaceMint(Command(h,z))
HostNext == (Place \/ (s.event#"Initial" /\ UNCHANGED s)) /\ UNCHANGED <<caseNo,pc>>
HostSpec == InitHost /\ [][HostNext]_mcvars
Choices == s.event="Initial" => \A h \in Targets,z \in TestZones :
                 (ENABLED PlaceMint(Command(h,z)))=(<<h,z>> \in Expected)
Issued == s.event#"Initial" =>
    /\ s.next=7 /\ s.obj[6].kind="Power"
    /\ <<s.obj[6].host,s.obj[6].zone>> \in Expected
    /\ \A i \in DOMAIN Objects : s.obj[i]=Objects[i]
=============================================================================
