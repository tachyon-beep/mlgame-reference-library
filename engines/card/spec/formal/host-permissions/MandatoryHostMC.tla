--------------------------- MODULE MandatoryHostMC ----------------------------
EXTENDS Section8

VARIABLE state
vars == <<state>>
Original == 1
Arrival == 4
Ice == {2,3}
Scenarios == {"Unavailable", "Stable", "EligibilityLost"}
NoServers == [id \in {} |-> id]
Rig == [NoInstallDestination8 EXCEPT !.area = "RunnerRig", !.loc = "Rig"]
Hosted(id) == [NoInstallDestination8 EXCEPT !.area = "Hosted", !.loc = id, !.host = id]
Candidates == {Rig} \cup {Hosted(id) : id \in Ice}
Board(scenario) ==
    [id \in {Original} \cup Ice |->
         LET rezzed == id = 2 /\ scenario # "Unavailable"
         IN [card |-> IF id = Original THEN "egret" ELSE id,
             form |-> "Card", kind |-> IF id = Original THEN "Program" ELSE "Ice",
             side |-> IF id = Original THEN "Runner" ELSE "Corp",
             zone |-> IF id = Original THEN "RunnerHand" ELSE "Play",
             loc |-> IF id = Original THEN "RunnerHand" ELSE id,
             area |-> IF id = Original THEN "None" ELSE "Protecting",
             server |-> "None", serverKind |-> "None", position |-> "None", host |-> 0,
             installed |-> id # Original, face |-> IF id = Original THEN "NA" ELSE IF rezzed THEN "Up" ELSE "Down",
             rezzed |-> rezzed, marks |-> {}]]
EgretHost(o, id) ==
    IF id \notin DOMAIN o THEN FALSE
    ELSE InstalledIce8(o[id]) /\ RezStatus8(o[id]) = "Rezzed"
Resolvable(o) == \E id \in DOMAIN o : EgretHost(o,id)
DestinationMatches(o, d) == EgretHost(o,d.host)

Init ==
    \E scenario \in Scenarios :
       state = [phase |-> "Begin", scenario |-> scenario, objects |-> Board(scenario),
                frame |-> OpenInstall8(5, Original, "Runner", "Up", "BasicInstall", "None")]
Stage ==
    LET f == state.frame
        o == state.objects
        g == [f EXCEPT !.object = Arrival, !.stage = "8.5.16b"]
        p == [id \in Ice \cup {Arrival} |-> IF id = Arrival THEN InstallStagingRow8(o[Original], "Up", TRUE) ELSE o[id]]
    IN /\ BeginInstall8(f, g, o, p, Arrival, DOMAIN o, TRUE, FALSE, Resolvable(o))
       /\ state' = [state EXCEPT !.frame = g, !.objects = p, !.phase = "UpdateEligibility"]

UpdateEligibility ==
    state' = [state EXCEPT !.phase = "Declare", !.objects[2] =
        IF state.scenario = "EligibilityLost" THEN [@ EXCEPT !.rezzed = FALSE, !.face = "Down"] ELSE @]

Declare(d) ==
    LET f == state.frame
        o == state.objects
        g == [f EXCEPT !.destination = d, !.stage = "8.5.16c"]
    IN /\ DeclareInstallDestination8(f, g, o, d, FALSE, NoServers, {},
                                      d.host \in Ice, DestinationMatches(o,d), {}, {})
       /\ state' = [state EXCEPT !.frame = g, !.phase = "Accepted"]

Choices == {d \in Candidates : ENABLED Declare(d)}
Progress ==
    CASE state.phase = "Begin" ->
         Stage \/ (~ENABLED Stage /\ state' = [state EXCEPT !.phase = "RejectedBeforeBegin"])
      [] state.phase = "UpdateEligibility" -> UpdateEligibility
      [] state.phase = "Declare" ->
           (\E d \in Candidates : Declare(d)) \/
           (Choices = {} /\ state' = [state EXCEPT !.phase = "RejectedAtDeclaration"])
      [] OTHER -> FALSE
Finished == state.phase \in {"Accepted", "RejectedBeforeBegin", "RejectedAtDeclaration"}
Next == Progress \/ (Finished /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Progress)
Completes == <>Finished

MandatoryAdmission ==
    /\ (state.phase = "Begin" => (ENABLED Stage) = (state.scenario # "Unavailable"))
    /\ (state.phase = "Declare" =>
          Choices = IF state.scenario = "Stable" THEN {Hosted(2)} ELSE {})
    /\ (state.phase = "RejectedBeforeBegin" =>
          state.scenario = "Unavailable" /\ state.objects = Board("Unavailable") /\ state.frame.object = Original)
    /\ (state.phase = "RejectedAtDeclaration" =>
          state.scenario = "EligibilityLost" /\ state.frame.stage = "8.5.16b" /\ state.frame.destination = NoInstallDestination8)
    /\ (state.phase = "Accepted" =>
          state.scenario = "Stable" /\ state.frame.stage = "8.5.16c" /\ state.frame.destination = Hosted(2))
    /\ (state.phase \in {"Declare", "RejectedAtDeclaration", "Accepted"} =>
          Arrival \in DOMAIN state.objects /\ ~state.objects[Arrival].installed /\ state.objects[Arrival].host = 0)

NoBeginRefusal == ~(state.phase = "RejectedBeforeBegin")
NoDeclarationRefusal == ~(state.phase = "RejectedAtDeclaration")
NoValidDeclaration == ~(state.phase = "Accepted")
=============================================================================
