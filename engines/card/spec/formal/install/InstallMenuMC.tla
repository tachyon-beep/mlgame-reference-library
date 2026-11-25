---------------------------- MODULE InstallMenuMC ----------------------------
EXTENDS Section8
VARIABLE kind, cap, restricted, frame
vars == <<kind,cap,restricted,frame>>
Live == CentralServers4 \cup {"Existing"}
Registry == [s \in Live |-> [kind |-> IF s="Existing" THEN "Remote" ELSE "Central"]]
Used == Live \cup {"Retired"}
ServerChoices == Live \cup {"Fresh","Retired"}
Areas == {"Root","Protecting"}
Destination(s,a) == [NoInstallDestination8 EXCEPT !.loc = <<a,s>>,!.area=a,!.server=s,
                         !.serverKind=IF s \in CentralServers4 THEN "Central" ELSE "Remote"]
Card == [kind |-> kind,side |-> "Corp",form |-> "Card"]
Objects == [i \in {1} |-> Card]
Initial == [OpenInstall8(9,1,"Corp","Down",<<"Action",3>>,"None") EXCEPT !.stage="8.5.16b"]
New(s) == s \notin Live
Limits == IF cap THEN {1} ELSE {}
UpgradeServers == IF restricted THEN {"HQ"} ELSE ServerChoices
Proposed(f,s,a) == [f EXCEPT !.destination=Destination(s,a),!.stage="8.5.16c",!.newRemote=New(s)]
MoveTo(s,a) == DeclareInstallDestination8(frame,Proposed(frame,s,a),Objects,Destination(s,a),
                    New(s),Registry,Used,FALSE,TRUE,UpgradeServers,Limits)
Legal(s,a) ==
    /\ (s \in Live \/ (s="Fresh" /\ ~cap))
    /\ CASE kind="Ice" -> a="Protecting"
         [] kind="Upgrade" -> a="Root" /\ (~restricted \/ s="HQ")
         [] OTHER -> a="Root" /\ s \notin CentralServers4
MenuInit == /\ kind \in {"Asset","Agenda","Ice","Upgrade"}
        /\ cap \in BOOLEAN /\ restricted \in BOOLEAN /\ frame=Initial
Declare(s,a) == MoveTo(s,a) /\ frame'=Proposed(frame,s,a) /\ UNCHANGED <<kind,cap,restricted>>
MenuNext == (\E s \in ServerChoices, a \in Areas : Declare(s,a))
        \/ (frame.stage="8.5.16c" /\ UNCHANGED vars)
MenuCheck ==
    IF frame.stage="8.5.16b"
    THEN \A s \in ServerChoices,a \in Areas : (ENABLED Declare(s,a)) = Legal(s,a)
    ELSE /\ frame.stage="8.5.16c" /\ Legal(frame.destination.server,frame.destination.area)
         /\ frame.newRemote = (frame.destination.server="Fresh")
MenuSpec == MenuInit /\ [][MenuNext]_vars
=============================================================================
