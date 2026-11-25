--------------------------- MODULE HushRepairMC ---------------------------
EXTENDS FiniteSets, Integers, RepairMenu
Programs == {"Torch", "Hush", "Chisel"}
Hosted == {"Hush", "Chisel"}
VARIABLES stage, removed
vars == <<stage,removed>>
Remaining(ids) == Programs \ ids
Capacity == IF stage="BeforeBadTimes" THEN 4 ELSE 2
CanHost(ids) == "Hush" \in Remaining(ids)
Legal(ids) ==
    /\ Cardinality(Remaining(ids)) <= Capacity
    /\ (CanHost(ids) \/ Remaining(ids) \cap Hosted = {})
LegalSets == {ids \in SUBSET Programs : Legal(ids)}
TextMenu == OneObjectRepairChoices(Programs,LegalSets)
HistoricalMenu == {ids \in LegalSets : \A s \in SUBSET ids : s # ids => ~Legal(s)}
Init == stage="BeforeBadTimes" /\ removed={}
Next ==
    \/ /\ stage="BeforeBadTimes" /\ stage'="Repair" /\ UNCHANGED removed
    \/ /\ stage="Repair" /\ stage'="Settled" /\ removed' \in TextMenu
    \/ /\ stage="Settled" /\ UNCHANGED vars
Spec == Init /\ [][Next]_vars
MenuAgreement ==
    IF stage="BeforeBadTimes" THEN Legal({}) ELSE
    /\ TextMenu = {{"Torch"},{"Chisel"}} /\ HistoricalMenu = TextMenu
    /\ Legal({"Torch"}) /\ ~Legal({"Torch","Hush"}) /\ Legal(Programs)
    /\ (stage="Settled" => Legal(removed) /\ removed \in TextMenu)
=============================================================================
