----------------------------- MODULE HostRouteMC -----------------------------
EXTENDS Section1RuntimeMC, Section8, HostAdmission

VARIABLE profile, request
vars == <<s, pc, caseNo, profile, request>>
Host == 1
OwnAbility == [kind |-> "Host", source |-> Host, ability |-> 1]
OtherAbility == [OwnAbility EXCEPT !.source = 8]
WrongAbility == [OwnAbility EXCEPT !.ability = 2]
Independent == [kind |-> "Install", source |-> 0, ability |-> 0]
Requests == {OwnAbility, OtherAbility, WrongAbility, Independent}
Profiles == {"GlennStation", "NoCapControl", "PlaySelfHost", "PlayPassiveHost"}
RouteData ==
    [name \in DOMAIN Data \cup {"assetOne","assetTwo","glenn_station"} |->
        IF name \in DOMAIN Data THEN Data[name]
        ELSE [Data["ice"] EXCEPT !.kind = IF name = "glenn_station" THEN "Agenda" ELSE "Asset",
                                 !.name = name]]
HostCard(p) ==
    IF p \in {"GlennStation", "NoCapControl"} THEN [Card("agenda", "CorpScore", FALSE, "Up", 0) EXCEPT
              !.card = "glenn_station", !.agendaPoints = 2]
    ELSE [Card("ice", "Play", TRUE, "Up", 0) EXCEPT !.rezzed = TRUE]
Asset(name) == [Card("ice", "CorpHand", FALSE, "NA", 0) EXCEPT !.kind = "Asset", !.card = name]
Board(p) ==
    WithObjects([id \in {Host,2,3} |->
        CASE id = Host -> HostCard(p) [] id = 2 -> Asset("assetOne") [] OTHER -> Asset("assetTwo")])
Limits == IF profile = "GlennStation" THEN {1} ELSE {}
SelfHostingKeys == IF profile = "PlayPassiveHost" THEN {} ELSE {<<Host,1>>}
HasRoom(t) == HostRoom(t.obj, Host, Limits)
HasRoute == HostRouteAllowed(Host, SelfHostingKeys, request)

Candidate == 2 + pc
Command(t) ==
    [op |-> "Host", object |-> Candidate, host |-> Host, permission |-> HasRoute,
     capacityOK |-> HasRoom(t), requiredDestinationOK |-> TRUE,
     explicitRehost |-> FALSE, face |-> "Default", actor |-> "Corp"]
HostStep == request.kind = "Host" /\ DoHost(Command(s))

InstallOffered ==
    /\ request.kind = "Install"
    /\ InstallDestinationAllowed8(s.obj[Candidate], "Corp", "Down",
           [NoInstallDestination8 EXCEPT !.host = Host, !.area = "Hosted", !.loc = Host],
           FALSE, [id \in {} |-> id], {}, s.obj, HasRoute /\ HasRoom(s), TRUE, {}, {})

InitRoute ==
    /\ profile \in Profiles /\ request \in Requests
    /\ pc = 0 /\ caseNo = 0 /\ s = Board(profile)

Advance ==
    /\ pc \in 0..1
    /\ (HostStep \/ (~ENABLED HostStep /\ UNCHANGED s))
    /\ pc' = pc + 1 /\ UNCHANGED <<caseNo, profile, request>>

RouteNext == Advance \/ (pc = 2 /\ UNCHANGED vars)
RouteSpec == InitRoute /\ [][RouteNext]_vars /\ WF_vars(Advance)
RouteCompletes == <>(pc = 2)

ExpectedCount ==
    IF request # OwnAbility \/ profile = "PlayPassiveHost" THEN 0
    ELSE IF profile = "GlennStation" /\ pc = 2 THEN 1 ELSE pc

RouteAdmission ==
    pc \in 0..1 =>
    /\ (ENABLED HostStep) =
        (request = OwnAbility /\ profile # "PlayPassiveHost" /\ (profile # "GlennStation" \/ pc = 0))
    /\ InstallOffered = (request = Independent /\ profile = "PlayPassiveHost")

HostedResult ==
    LET ids == HostedCards(s.obj, Host)
    IN /\ Cardinality(ids) = ExpectedCount
       /\ s.obj[Host] = HostCard(profile)
       /\ \A id \in ids :
             /\ ~s.obj[id].installed /\ s.obj[id].zone = s.obj[Host].zone
             /\ s.obj[id].face = "Up" /\ s.obj[id].loc = Host
       /\ (ExpectedCount >= 1 => 2 \notin DOMAIN s.obj /\ s.obj[4].card = "assetOne")
       /\ IF ExpectedCount = 2 THEN 3 \notin DOMAIN s.obj /\ s.obj[5].card = "assetTwo"
          ELSE s.obj[3] = Asset("assetTwo")

NoFirstGlennPlacement == ~(pc = 1 /\ profile = "GlennStation" /\ HostedCards(s.obj, Host) = {4})
NoFullGlennRejection ==
    ~(pc = 2 /\ profile = "GlennStation" /\ request = OwnAbility /\
        HostedCards(s.obj, Host) = {4} /\ s.obj[3].card = "assetTwo")
NoUncappedSecondPlacement == ~(pc = 2 /\ profile = "NoCapControl" /\ HostedCards(s.obj, Host) = {4,5})
NoIndependentDestination == ~(pc = 0 /\ InstallOffered)
=============================================================================
