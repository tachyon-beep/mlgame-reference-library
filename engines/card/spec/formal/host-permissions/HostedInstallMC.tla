--------------------------- MODULE HostedInstallMC ----------------------------
EXTENDS Section8, HostAdmission

VARIABLE state
vars == <<state>>
Host == 1
Original == 2
Arrival == 3
Destination == [NoInstallDestination8 EXCEPT !.loc = Host, !.area = "Hosted", !.host = Host]
NoServers == [id \in {} |-> id]
Row(name, side, kind, zone, face, installed, subtypes) ==
    [card |-> name, form |-> "Card", side |-> side, kind |-> kind,
     zone |-> zone, loc |-> zone, area |-> "None", server |-> "None", serverKind |-> "None",
     position |-> "None", face |-> face, installed |-> installed, rezzed |-> FALSE,
     host |-> 0, marks |-> {}, subtypes |-> subtypes, installCost |-> 0, installX |-> FALSE]
Board(side, orientation) ==
    [id \in {Host, Original} |->
         IF id = Host THEN
            IF side = "Runner" THEN
                Row(IF orientation = "Default" THEN "off_campus_apartment" ELSE "runner_host_fixture",
                    side, "Resource", "Play", "Up", TRUE, {"Location"})
            ELSE [Row("corp_host_fixture", side, "Asset", "Play", "Up", TRUE, {}) EXCEPT !.rezzed = TRUE]
         ELSE IF side = "Runner" THEN
                  Row("connection_fixture", side, "Resource", "RunnerHand", "NA", FALSE, {"Connection"})
              ELSE Row("asset_fixture", side, "Asset", "CorpHand", "NA", FALSE, {})]
Caller(orientation) ==
    [kind |-> IF orientation = "Default" THEN "BasicInstall" ELSE "InstallEffect",
     instruction |-> orientation]
Request == [kind |-> "Install", source |-> 0, ability |-> 0]
Eligible(o) ==
    LET host == o[Host]
        child == o[state.frame.object]
    IN /\ host.installed /\ host.face = "Up" /\ host.zone = "Play"
       /\ host.side = child.side
       /\ IF host.card = "off_campus_apartment" THEN "Connection" \in child.subtypes
          ELSE host.side = "Runner" \/ (host.rezzed /\ child.kind = "Asset")
HostAllowed(o) ==
    Eligible(o) /\ HostRoom(o, Host, {}) /\ HostRouteAllowed(Host, {}, Request)

Init ==
    \E side \in {"Corp", "Runner"} :
      \E orientation \in {"Default", IF side = "Corp" THEN "Up" ELSE "Down"} :
        LET caller == Caller(orientation)
            frame == OpenInstall8(10, Original, side, HostedInstallFace(side, caller.instruction), caller, "None")
        IN state = [frame |-> frame, objects |-> Board(side, orientation), events |-> {}, side |-> side,
                    orientation |-> orientation]

StageCard ==
    LET f == state.frame
        o == state.objects
        g == [f EXCEPT !.object = Arrival, !.stage = "8.5.16b"]
        p == [id \in {Host, Arrival} |->
                 IF id = Host THEN o[id] ELSE InstallStagingRow8(o[Original], f.face, TRUE)]
    IN /\ BeginInstall8(f, g, o, p, Arrival, DOMAIN o, TRUE,
                        f.caller.kind = "InstallEffect", TRUE)
       /\ state' = [state EXCEPT !.frame = g, !.objects = p]

DeclareHost ==
    LET f == state.frame
        g == [f EXCEPT !.destination = Destination, !.stage = "8.5.16c"]
    IN /\ DeclareInstallDestination8(f, g, state.objects, Destination, FALSE, NoServers, {},
                                      HostAllowed(state.objects), TRUE, {}, {})
       /\ state' = [state EXCEPT !.frame = g]

SkipTrash ==
    LET f == state.frame
        o == state.objects
        g == [f EXCEPT !.stage = "8.5.16d"]
        kinds == [id \in DOMAIN o |-> {o[id].kind}]
        controllers == [id \in DOMAIN o |-> o[id].side]
        TrivialMemory(removed) == removed = {}
    IN /\ FinishInstallLikeTrash8(f, g, o, {}, {}, kinds, controllers, TrivialMemory, TRUE)
       /\ state' = [state EXCEPT !.frame = g]

Pay ==
    LET f == state.frame
        base == InstallInherentPart8(state.objects[f.object], f.face, state.objects, Destination, 0)
        t == [id |-> 20, procedureId |-> f.id, object |-> f.object, basePart |-> base,
              allPaid |-> TRUE, paidSomething |-> base.exists, installCostIgnored |-> FALSE,
              checkpointRequired |-> base.exists]
        g == [f EXCEPT !.stage = "CostBarrier", !.transaction = t.id,
                       !.checkpointRequired = t.checkpointRequired]
    IN /\ PayInstallStep8(f, g, state.objects, t, 0, TRUE)
       /\ state' = [state EXCEPT !.frame = g]

Drain ==
    LET f == state.frame
        g == [f EXCEPT !.stage = "8.5.16e"]
    IN /\ DrainInstallCostBarrier8(f, g, 20, IF f.checkpointRequired THEN 21 ELSE 0, TRUE)
       /\ state' = [state EXCEPT !.frame = g]

Place ==
    LET f == state.frame
        o == state.objects
        g == [f EXCEPT !.stage = "8.5.16f"]
        p == [o EXCEPT ![f.object] =
                  [WithCardLocation8(o[f.object], f.destination) EXCEPT !.installed = TRUE,
                      !.rezzed = (f.actor = "Corp" /\ f.face = "Up")]]
    IN /\ InstallAtDestination8(f, g, o, p, NoServers, NoServers, {}, {}, HostAllowed(o))
       /\ state' = [state EXCEPT !.frame = g, !.objects = p]

Publish ==
    LET f == state.frame
        g == [f EXCEPT !.stage = "Complete", !.complete = TRUE, !.installedOccurred = TRUE]
        events == {InstallBeginEvent8(f)}
    IN /\ FinishInstall8(f, g, state.objects, events)
       /\ state' = [state EXCEPT !.frame = g, !.events = events]

Progress ==
    CASE state.frame.stage = "8.5.16a" -> StageCard
      [] state.frame.stage = "8.5.16b" -> DeclareHost
      [] state.frame.stage = "8.5.16c" -> SkipTrash
      [] state.frame.stage = "8.5.16d" -> Pay
      [] state.frame.stage = "CostBarrier" -> Drain
      [] state.frame.stage = "8.5.16e" -> Place
      [] state.frame.stage = "8.5.16f" -> Publish
      [] OTHER -> FALSE
Next == Progress \/ (state.frame.complete /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Progress)
Completes == <>state.frame.complete

ExpectedFace ==
    CASE state.side = "Runner" /\ state.orientation = "Default" -> "Up"
      [] state.side = "Runner" -> "Down"
      [] state.orientation = "Default" -> "Down"
      [] OTHER -> "Up"
BeforePlacement == {"8.5.16b", "8.5.16c", "8.5.16d", "CostBarrier", "8.5.16e"}
Orientation ==
    LET f == state.frame
        o == state.objects
    IN /\ f.face = ExpectedFace
       /\ o[Host] = Board(state.side, state.orientation)[Host]
       /\ (f.stage = "8.5.16a" => o = Board(state.side, state.orientation))
       /\ (f.stage # "8.5.16a" =>
              /\ DOMAIN o = {Host, Arrival}
              /\ o[Arrival].card = Board(state.side, state.orientation)[Original].card
              /\ o[Arrival].face = ExpectedFace)
       /\ (f.stage \in BeforePlacement =>
               ~o[Arrival].installed /\ o[Arrival].host = 0 /\ o[Arrival].loc = "InstallStaging")
       /\ (f.stage \in {"8.5.16f","Complete"} =>
              /\ o[Arrival].installed /\ CardLocation8(o[Arrival]) = Destination
              /\ o[Arrival].rezzed = (state.side = "Corp" /\ ExpectedFace = "Up"))
       /\ IF f.complete
          THEN state.events = {[tag |-> "Installed", object |-> Arrival, installId |-> 10,
                                 actor |-> state.side, face |-> ExpectedFace]}
          ELSE state.events = {}

NoRunnerDefault == ~(state.frame.complete /\ state.side = "Runner" /\ state.orientation = "Default")
NoRunnerOverride == ~(state.frame.complete /\ state.side = "Runner" /\ state.orientation = "Down")
NoCorpDefault == ~(state.frame.complete /\ state.side = "Corp" /\ state.orientation = "Default")
NoCorpOverride == ~(state.frame.complete /\ state.side = "Corp" /\ state.orientation = "Up")
=============================================================================
