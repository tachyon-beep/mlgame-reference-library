---------------------------- MODULE HostAdmission ----------------------------
EXTENDS FiniteSets, Naturals

HostedCards(objects, host) ==
    {id \in DOMAIN objects : objects[id].form = "Card" /\ objects[id].host = host}

HostRoom(objects, host, limits) ==
    \A cap \in limits : Cardinality(HostedCards(objects, host)) < cap

HostRouteAllowed(host, selfHostingKeys, request) ==
    IF selfHostingKeys = {}
    THEN request = [kind |-> "Install", source |-> 0, ability |-> 0]
    ELSE request.kind = "Host" /\ <<request.source, request.ability>> \in selfHostingKeys
         /\ request.source = host

HostedInstallFace(side, instruction) ==
    IF instruction # "Default" THEN instruction
    ELSE IF side = "Runner" THEN "Up" ELSE "Down"
=============================================================================
