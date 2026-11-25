----------------------------- MODULE RepairMenuMC -----------------------------
EXTENDS Section10, RepairMenu
VARIABLES legalSets, owners, active
repairVars == <<legalSets,owners,active>>
Ids == {1,2,3}
MenuFor(family) == AppropriateTrashSets103(Ids,LAMBDA removed : removed \in family)
Menu == MenuFor(legalSets)
(* Generate a domination set from the supplied legal results. Remove every
   strict superset of each legal result; the survivors form an antichain. *)
Dominated == UNION {{candidate \in SUBSET Ids : small \subseteq candidate /\ small # candidate}
                    : small \in legalSets}
Expected == legalSets \ Dominated
Controllers(menu) == {owners[i] : i \in UNION menu}
ExpectedChooser(menu) == IF Cardinality(menu) < 2 THEN "None"
                   ELSE IF Controllers(menu) = {"Corp"} THEN "Corp"
                   ELSE IF Controllers(menu) = {"Runner"} THEN "Runner" ELSE active
TextMenu == OneObjectRepairChoices(Ids,legalSets)
(* Rebuild by growing each legal result by one object. Such a superset fails
   the text's one-object removal test, whether any other subsets are legal. *)
OneLarger == UNION {{s \cup {i} : i \in Ids \ s} : s \in legalSets}
UpwardClosed == \A s \in legalSets : \A t \in SUBSET Ids : s \subseteq t => t \in legalSets
RepairCheck ==
    /\ TextMenu = legalSets \ OneLarger
    /\ Menu \subseteq TextMenu
    /\ UpwardClosed => Menu=TextMenu
    /\ IF legalSets={{1},Ids} THEN Menu={{1}} /\ TextMenu={{1},Ids} ELSE TRUE
    /\ Menu = Expected
    /\ IllegalTrashChooser103(Menu,owners,active) = ExpectedChooser(Expected)
    /\ IllegalTrashChooser103(TextMenu,owners,active) = ExpectedChooser(TextMenu)
    /\ (Menu={}) = (legalSets={})
    /\ \A s \in legalSets : \E repair \in Menu : repair \subseteq s
RepairSpec ==
    /\ legalSets \in SUBSET (SUBSET Ids)
    /\ owners \in [Ids -> SetupPlayers]
    /\ active \in SetupPlayers
    /\ [][UNCHANGED repairVars]_repairVars
=============================================================================
