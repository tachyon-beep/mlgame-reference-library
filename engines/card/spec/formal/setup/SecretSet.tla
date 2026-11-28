------------------------------ MODULE SecretSet ------------------------------
EXTENDS Section1Setup

(* Identity-only view of a supplied set of physical copies. The chosen copy
   is presented during setup. Presentation itself does not resolve an ability.
   A copy outside has no face in play; its physical back is in cardData. *)
MeliesPresentation(active, provided) ==
    [active |-> active, outside |-> provided \ {active},
     face |-> [c \in provided |-> IF c = active THEN "Up" ELSE "NA"],
     front |-> [c \in provided |-> TRUE], locked |-> FALSE, stage |-> "InGame"]

MeliesEligible(event, identity) ==
    /\ event = "CorpDiscardPhaseEnd"
    /\ identity.face[identity.active] = "Up"
    /\ identity.front[identity.active]

(* Menu contains just choices attributable to this instruction. The
   card-specific caller supplies this identity's family-validated inventory. *)
MeliesMenu(event, identity, viewer, provided) ==
    IF viewer = "Corp" /\ MeliesEligible(event, identity)
    THEN provided \intersect (identity.outside \cup {identity.active})
    ELSE {}

MeliesResolve(event, before, after, provided, chosen, cardData) ==
    /\ chosen \in MeliesMenu(event, before, "Corp", provided)
    /\ ExtraMeliesSet(before, after, provided, chosen, "Corp", cardData)

MeliesView(identity, viewer, cardData) ==
    LET c == identity.active IN
    [visibleFace |-> IF identity.face[c] # "Up" THEN "Facedown"
                     ELSE IF identity.front[c] THEN cardData[c].name ELSE cardData[c].back,
     outsideCount |-> IF viewer = "Corp" THEN Cardinality(identity.outside) ELSE "Private",
     ownerBack |-> IF viewer = "Corp" THEN cardData[c].back ELSE "Private"]

MeliesObservation(event, identity, viewer, provided, cardData) ==
    [event |-> event, identity |-> MeliesView(identity, viewer, cardData),
     menu |-> MeliesMenu(event, identity, viewer, provided)]

MeliesInitialPrivacy(provided, cardData) ==
    /\ provided # {}
    /\ ExtraFamilyProvision(provided, "Melies", "Corp", cardData)
    /\ \A a,b \in provided :
        LET first == MeliesPresentation(a, provided)
            other == MeliesPresentation(b, provided)
        IN /\ MeliesObservation("Setup", first, "Runner", provided, cardData)
                = MeliesObservation("Setup", other, "Runner", provided, cardData)
           /\ MeliesView(first, "Corp", cardData).ownerBack = cardData[a].back
           /\ MeliesMenu("Setup", first, "Corp", provided) = {}
=============================================================================
