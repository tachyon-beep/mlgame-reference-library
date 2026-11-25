------------------------------ MODULE RepairMenu ------------------------------
(* CR 10.3.1e. The caller supplies the eligible objects at an illegal position
   and computes legality of the remaining board after a simultaneous trash. *)
OneObjectRepairChoices(eligible,legalSets) ==
    {candidate \in legalSets \cap SUBSET eligible :
        \A object \in candidate : (candidate \ {object}) \notin legalSets}
=============================================================================
