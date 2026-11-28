-------------------------- MODULE UpgradeDestinationMC -------------------------
EXTENDS Section4
VARIABLE attacked
Sites == {"HQ","R&D","Archives"}
ServersHere == [s \in Sites |-> [kind |-> "Central"]]
(* Scored source and installed rezzed upgrade. No other region occupies
   a destination root; the paid ability and its counter cost are available. *)
SourceAndUpgrade ==
    [i \in {1,2} |-> IF i=1 THEN [zone |-> "CorpScore",host |-> 0,area |-> "Score",
                                   server |-> "None",kind |-> "Agenda",rezzed |-> FALSE]
                           ELSE [zone |-> "Play",host |-> 0,area |-> "Root",
                                   server |-> "HQ",kind |-> "Upgrade",rezzed |-> TRUE]]
Origin == AssociatedServer4(SourceAndUpgrade,2)
SourceRef == ThisServerBinding4(AssociatedServer4(SourceAndUpgrade,1),FALSE,"None")
RunCase == IF attacked="None" THEN "None" ELSE "Run"
ListedRef == AnotherServerReference4(RunCase,SourceRef,"None",attacked)
MovedObjectMenu == AnotherServerCandidates4(ServersHere,Origin)
ListedMenu == AnotherServerCandidates4(ServersHere,ListedRef) \ {Origin}
Contexts ==
    /\ SourceRef.server="None" /\ ~SourceRef.frozen /\ Origin="HQ"
    /\ AnotherServerContextValid4(RunCase,FALSE,FALSE,attacked#"None")
    /\ MovedObjectMenu={"R&D","Archives"}
MenuWitness ==
    /\ CASE attacked="HQ" -> ListedMenu=MovedObjectMenu
         [] attacked="R&D" -> ListedMenu={"Archives"}
         [] OTHER -> ListedMenu={}
    /\ ("R&D" \in ListedMenu)=(attacked="HQ")
DestinationSpec == attacked \in {"None","HQ","R&D"} /\ [][UNCHANGED attacked]_attacked
=============================================================================
